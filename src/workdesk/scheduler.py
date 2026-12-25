"""Planificador de tareas periódicas (docs/10, secciones 84 a 87; docs/06, RN-58, RN-59
y RN-170).

WorkDesk no necesita un programador de tareas externo (ni APScheduler ni Celery): las
tareas de esta fase son consultas a la base de datos que se pueden repetir sin riesgo.
`run-scheduler` las ejecuta una vez (para el Programador de tareas de Windows o `cron`)
o en un bucle simple que se deja en un proceso aparte, con el mismo código que la
aplicación web y la misma base de datos.

Hay cuatro tareas:

- **Avisos de SLA** (`run_sla_notices`): cuando un período de SLA en marcha alcanza su
  umbral de aviso o vence, avisa **una sola vez** a quien corresponde
  (`notifications/events.py`) y, al vencer, deja el incumplimiento registrado en el
  historial del ticket (`SLA_VENCIDO`, RN-91). La marca de «ya avisado» está en el propio
  período (`fecha_aviso_umbral_enviado` y `fecha_aviso_vencimiento_enviado`).
- **Cierre automático** (`run_auto_close`): cierra los tickets `Resuelto` que nadie
  validó en `AUTO_CLOSE_HOURS` horas (`tickets/lifecycle.py`, `close_automatically`).
- **Avisos de activos** (`run_asset_notices`): la vida útil cumplida y la garantía por vencer
  (`assets/lifecycle.py`, RN-189), en un solo aviso aunque sean muchos. Aquí la unidad no es
  el elemento sino el aviso: los activos que nombra y sus marcas van en una transacción.
- **Avisos de tareas** (`run_task_notices`): las que vencen el próximo día laboral y las que
  vencieron sin terminar (`tasks/due.py`, RN-197), con un resumen por persona, igual que los de
  activos.

**Idempotencia.** Ejecutar una tarea dos veces, o dos planificadores a la vez, no
duplica nada. Cada elemento se procesa en **su propia transacción**: se bloquea el
ticket, se **vuelve a comprobar** que sigue correspondiendo (otra transacción pudo
cambiarlo desde que se lo encontró) y solo entonces se actúa y se confirma. Si un
elemento falla se deshace solo ese y se sigue con los demás. Se bloquea siempre **el
ticket primero**, como los cambios de estado y de prioridad, para no bloquearse con la
gente que está trabajando.

Aquí sí se hace commit: este módulo es el que inicia las transacciones, no un servicio
que otros llaman.
"""

import logging
import time
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path

from flask import current_app
from sqlalchemy import and_, or_

from . import settings
from .assets.lifecycle import claim_life_over, claim_warranty_due
from .configuration import forget_cached_settings, initial_value, value_of
from .extensions import db
from .formatting import local_day
from .models import Estado, PeriodoSla, Ticket, TicketEvent
from .notifications.events import (
    notify_assets_life_over,
    notify_assets_warranty_due,
    notify_sla_breach,
    notify_sla_warning,
    notify_tasks_due,
)
from .retention import run_retention
from .security.authorization import RESOLVED_STATE
from .sla.periods import current_time, sla_enabled
from .system.heartbeat import record_heartbeat
from .tasks.due import claim_due_soon, claim_overdue
from .tickets.lifecycle import close_automatically
from .tickets.service import record_ticket_event
from .tickets.storage import remove_stale_temp_files
from .tickets.versioning import lock_ticket

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class SlaNoticeResult:
    """Cuántos avisos de SLA envió una ejecución."""

    warnings: int = 0
    breaches: int = 0


@dataclass(frozen=True)
class SchedulerResult:
    """Lo que hizo una ejecución completa del planificador."""

    warnings: int = 0
    breaches: int = 0
    closed: int = 0
    failures: int = 0
    # Activos avisados por su vida útil o su garantía.
    assets: int = 0
    # Tareas avisadas porque vencen o vencieron.
    tasks: int = 0
    # Lo que borró la retención (`retention.py`), sumando todas sus políticas.
    retained: int = 0


# --- Avisos de SLA ----------------------------------------------------------------


def _warning_reached(period: PeriodoSla, now: datetime) -> bool:
    return (
        period.fecha_umbral_aviso is not None
        and period.fecha_umbral_aviso <= now
        and period.fecha_aviso_umbral_enviado is None
    )


def _breach_reached(period: PeriodoSla, now: datetime) -> bool:
    return (
        period.fecha_vencimiento_resolucion is not None
        and period.fecha_vencimiento_resolucion <= now
        and period.fecha_aviso_vencimiento_enviado is None
    )


def _pending_notice_ids(now: datetime) -> list[int]:
    """Los períodos en marcha con un aviso por enviar. Es solo la lista de candidatos:
    cada uno se vuelve a comprobar bloqueado."""
    return list(
        db.session.scalars(
            db.select(PeriodoSla.id)
            .where(
                PeriodoSla.fecha_fin.is_(None),
                or_(
                    and_(
                        PeriodoSla.fecha_umbral_aviso <= now,
                        PeriodoSla.fecha_aviso_umbral_enviado.is_(None),
                    ),
                    and_(
                        PeriodoSla.fecha_vencimiento_resolucion <= now,
                        PeriodoSla.fecha_aviso_vencimiento_enviado.is_(None),
                    ),
                ),
            )
            .order_by(PeriodoSla.id)
        )
    )


def _send_notice(period_id: int, now: datetime) -> str | None:
    """Avisa del período si todavía corresponde y deja la marca. Devuelve «breach»,
    «warning» o None si ya no había nada que avisar. No hace commit."""
    ticket_id = db.session.scalar(
        db.select(PeriodoSla.ticket_id).where(PeriodoSla.id == period_id)
    )

    if ticket_id is None:
        return None

    ticket = db.session.get(Ticket, ticket_id)

    # Primero se bloquea el ticket y después se lee su período: es el orden de los
    # cambios de estado y de prioridad, que bloquean el ticket y luego tocan sus
    # períodos. En el orden contrario, si alguien cambiara el estado justo ahora, cada
    # uno esperaría al otro (guardar el aviso pide el ticket por su clave foránea) y
    # PostgreSQL abortaría a uno de los dos: un error para quien estaba trabajando. Con
    # el ticket bloqueado también se serializan dos planificadores a la vez.
    lock_ticket(ticket)

    period = db.session.scalar(
        db.select(PeriodoSla)
        .where(PeriodoSla.id == period_id)
        .execution_options(populate_existing=True)
    )

    # Bajo el bloqueo: pudo cerrarse (cambio de estado o de prioridad) o avisarlo
    # otro planificador mientras tanto.
    if period is None or period.fecha_fin is not None:
        return None

    breach = _breach_reached(period, now)

    if not breach and not _warning_reached(period, now):
        return None

    if breach:
        notify_sla_breach(ticket)
        # RN-91: además de avisar, el incumplimiento queda registrado en el historial
        # (interno: el SLA es solo del personal), en la misma transacción que el aviso.
        record_ticket_event(
            ticket,
            TicketEvent.SLA_VENCIDO,
            actor=None,
            detail="El SLA del ticket venció.",
            context={
                "periodo_id": period.id,
                "objetivo_minutos": period.tiempo_objetivo_resolucion_minutos,
                "vencimiento": period.fecha_vencimiento_resolucion.isoformat(),
            },
        )
        period.fecha_aviso_vencimiento_enviado = now
        # Si venció, el aviso de «próximo a vencer» ya no tiene sentido.
        if period.fecha_aviso_umbral_enviado is None:
            period.fecha_aviso_umbral_enviado = now

        return "breach"

    notify_sla_warning(ticket)
    period.fecha_aviso_umbral_enviado = now

    return "warning"


def run_sla_notices(now: datetime | None = None) -> tuple[SlaNoticeResult, int]:
    """Envía los avisos de SLA pendientes. Devuelve lo enviado y cuántos elementos
    fallaron. Cada período se procesa y confirma por separado."""
    if not sla_enabled():
        # Apagado no se avisa ni se registra nada: al encenderlo, lo que siga pendiente
        # (también lo vencido mientras tanto) se avisa en la siguiente pasada.
        return SlaNoticeResult(), 0

    now = now or current_time()
    warnings = breaches = failures = 0

    for period_id in _pending_notice_ids(now):
        try:
            outcome = _send_notice(period_id, now)
            db.session.commit()
        except Exception:
            db.session.rollback()
            failures += 1
            logger.exception("No se pudo avisar del SLA del período %s.", period_id)
            continue

        if outcome == "breach":
            breaches += 1
        elif outcome == "warning":
            warnings += 1

    return SlaNoticeResult(warnings, breaches), failures


# --- Cierre automático ----------------------------------------------------------


def _pending_close_ids(cutoff: datetime) -> list[int]:
    """Los tickets `Resuelto` cuya resolución es anterior al límite."""
    return list(
        db.session.scalars(
            db.select(Ticket.id)
            .join(Estado, Estado.id == Ticket.estado_id)
            .where(
                Estado.codigo == RESOLVED_STATE,
                Ticket.fecha_resolucion <= cutoff,
            )
            .order_by(Ticket.id)
        )
    )


def run_auto_close(now: datetime | None = None) -> tuple[int, int]:
    """Cierra los tickets `Resuelto` que nadie validó en `AUTO_CLOSE_HOURS` horas.

    Devuelve cuántos cerró y cuántos fallaron. Cada ticket se cierra en su propia
    transacción y `close_automatically` comprueba el plazo con el ticket bloqueado.
    """
    if not value_of(settings.AUTO_CLOSE_ENABLED):
        return 0, 0

    now = now or current_time()
    cutoff = now - timedelta(hours=value_of(settings.AUTO_CLOSE_HOURS))
    closed = failures = 0

    for ticket_id in _pending_close_ids(cutoff):
        try:
            ticket = db.session.get(Ticket, ticket_id)
            did_close = close_automatically(ticket, resolved_before=cutoff)
            db.session.commit()
        except Exception:
            db.session.rollback()
            failures += 1
            logger.exception("No se pudo cerrar automáticamente el ticket %s.", ticket_id)
            continue

        closed += int(did_close)

    return closed, failures


# --- Avisos de activos --------------------------------------------------------


def run_asset_notices(now: datetime | None = None) -> tuple[int, int]:
    """Avisa de los activos que cumplieron su vida útil y de las garantías por vencer.
    Devuelve de cuántos avisó y cuántos avisos fallaron."""
    today = local_day(now or current_time())
    announced = failures = 0

    for claim, notify in (
        (claim_life_over, notify_assets_life_over),
        (claim_warranty_due, notify_assets_warranty_due),
    ):
        try:
            assets = claim(today)

            if assets:
                notify(assets)

            db.session.commit()
        except Exception:
            db.session.rollback()
            failures += 1
            logger.exception("No se pudo avisar de los activos (%s).", claim.__name__)
            continue

        announced += len(assets)

    return announced, failures


# --- Avisos de tareas ---------------------------------------------------------


def run_task_notices(now: datetime | None = None) -> tuple[int, int]:
    """Avisa de las tareas que vencen y de las que vencieron. Devuelve de cuántas avisó y
    cuántos avisos fallaron. Con el módulo apagado no avisa: nadie podría abrirlas."""
    if not value_of(settings.PROJECTS_ENABLED):
        return 0, 0

    today = local_day(now or current_time())
    announced = failures = 0

    for claim, overdue in ((claim_due_soon, False), (claim_overdue, True)):
        try:
            tasks = claim(today)
            notify_tasks_due(tasks, overdue=overdue)
            db.session.commit()
        except Exception:
            db.session.rollback()
            failures += 1
            logger.exception("No se pudo avisar de las tareas (%s).", claim.__name__)
            continue

        announced += len(tasks)

    return announced, failures


# --- Ejecución ----------------------------------------------------------------


def run_once(now: datetime | None = None) -> SchedulerResult:
    """Ejecuta las tareas una vez. `now` es el instante de referencia (por defecto,
    el de la base de datos); lo usan los tests."""
    # Lo que un pase anterior leyó de la configuración puede haber cambiado: el planificador
    # vive más que una petición, así que no hay nada que lo renueve solo.
    forget_cached_settings()
    now = now or current_time()
    notices, notice_failures = run_sla_notices(now)
    closed, close_failures = run_auto_close(now)
    assets, asset_failures = run_asset_notices(now)
    tasks, task_failures = run_task_notices(now)
    _remove_stale_uploads()
    retention = run_retention(now)
    result = SchedulerResult(
        warnings=notices.warnings,
        breaches=notices.breaches,
        closed=closed,
        failures=sum(
            (notice_failures, close_failures, asset_failures, task_failures, retention.failures)
        ),
        assets=assets,
        tasks=tasks,
        retained=retention.removed,
    )
    _beat(result)

    return result


def _beat(result: SchedulerResult) -> None:
    """Deja constancia de la pasada para la pantalla de estado del sistema (ver
    `system/heartbeat.py`). Un fallo del disco se registra y no detiene nada."""
    try:
        record_heartbeat(Path(current_app.config["SCHEDULER_HEARTBEAT_FILE"]), failures=result.failures)
    except OSError:
        logger.exception("No se pudo escribir el latido del planificador.")


def _remove_stale_uploads() -> None:
    """Limpia los restos de subidas cortadas (ver `remove_stale_temp_files`).

    Es un mantenimiento del disco, no de los tickets: un fallo (permisos, disco) se
    registra y no impide las demás tareas ni cuenta como error de un elemento.
    """
    try:
        removed = remove_stale_temp_files(current_app.config["UPLOADS_DIR"])
    except OSError:
        logger.exception("No se pudieron limpiar los archivos temporales de subidas.")
        return

    if removed:
        logger.info("Archivos temporales de subidas eliminados: %s", removed)


def _wait_seconds(interval: int | Callable[[], int]) -> int:
    """Cuánto esperar hasta la próxima pasada.

    Si el intervalo es una función (el de la configuración) se lee antes de cada espera,
    de modo que un cambio del Administrador se aplica sin reiniciar el planificador. Si no
    se puede leer (la base de datos no responde) se usa el valor inicial: el planificador
    debe seguir vivo.
    """
    if not callable(interval):
        return interval

    try:
        forget_cached_settings()
        return interval()
    except Exception:
        logger.exception("No se pudo leer el intervalo del planificador.")
        db.session.rollback()
        return initial_value(settings.SCHEDULER_INTERVAL_SECONDS)
    finally:
        db.session.remove()


def run_loop(
    interval_seconds: int | Callable[[], int],
    *,
    should_stop: Callable[[], bool] = lambda: False,
    sleep: Callable[[float], None] = time.sleep,
    on_result: Callable[[SchedulerResult], None] | None = None,
) -> None:
    """Ejecuta `run_once` cada `interval_seconds` hasta que `should_stop` lo pida.

    `interval_seconds` es un número o una función que lo devuelve (ver `_wait_seconds`).

    Un error inesperado de una pasada se registra y no detiene el bucle: el planificador
    debe seguir vivo para la siguiente. Después de cada pasada se descarta la sesión
    para que la siguiente empiece con una transacción nueva (y un `now()` nuevo).
    """
    while not should_stop():
        try:
            result = run_once()

            if on_result is not None:
                on_result(result)
        except Exception:
            db.session.rollback()
            logger.exception("Falló una pasada del planificador.")
        finally:
            db.session.remove()

        if should_stop():
            break

        sleep(_wait_seconds(interval_seconds))
