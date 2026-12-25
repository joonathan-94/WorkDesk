"""Carga de los activos de demostración (solo desarrollo).

Usa los servicios reales (así valida y audita como la aplicación) y reconoce cada activo por su
código: volver a ejecutarlo no duplica ni toca lo que ya existe. Si están los tickets de
demostración, vincula cada equipo con los suyos (también los cargados antes). Las fechas de las
entregas se escriben aparte, porque los servicios sellan la hora actual y un inventario tiene años.
"""

from dataclasses import dataclass, field
from datetime import date, datetime, timedelta

from sqlalchemy import func, update

from ..assets.lifecycle import local_day
from ..assets.service import (
    assign_asset,
    create_asset,
    retire_asset,
    return_asset,
    update_asset,
)
from ..assets.validation import AssetRuleError
from ..extensions import db
from ..formatting import start_of_local_day
from ..models import Activo, ActivoAsignacion, TicketAsset, Ubicacion, User
from ..sla.periods import current_time
from ..tickets.asset_links import link_asset
from .demo_assets_data import DEMO_ASSETS, DemoAsset
from .demo_tickets.loader import find_demo_tickets

# Quién registra el inventario: dar de baja es cosa de la supervisión.
KEEPER = "marcela.rojas"
# Las entregas y devoluciones quedan a esta hora de un día hábil.
HANDOVER_HOUR = timedelta(hours=10)


class DemoAssetsError(RuntimeError):
    """No se pudo cargar la demostración; el mensaje dice por qué."""


@dataclass
class DemoAssetsResult:
    created: int = 0
    skipped: int = 0
    linked: int = 0
    warnings: list[str] = field(default_factory=list)


def seed_demo_assets(now: datetime | None = None) -> DemoAssetsResult:
    """Crea los activos que falten, en una sola transacción. `now` lo fijan las pruebas."""
    result = DemoAssetsResult()
    today = local_day(now or current_time())

    try:
        users = _users()
        locations = _locations(result)
        existing = set(db.session.scalars(db.select(func.lower(Activo.codigo))))

        for item in DEMO_ASSETS:
            if item.code.lower() in existing:
                result.skipped += 1
                continue

            _create(item, users, locations, today)
            result.created += 1

        result.linked = _link_to_demo_tickets(users[KEEPER])
        db.session.commit()
    except AssetRuleError as error:
        db.session.rollback()
        raise DemoAssetsError(f"No se cargó ningún activo. {error}") from error
    except Exception:
        db.session.rollback()
        raise

    return result


def _users() -> dict[str, User]:
    wanted = {holder.username for item in DEMO_ASSETS for holder in item.holders} | {KEEPER}
    found = {
        user.username: user
        for user in db.session.scalars(db.select(User).where(User.username.in_(wanted)))
        if user.activo
    }

    if missing := sorted(wanted - set(found)):
        raise DemoAssetsError(
            f"Faltan usuarios de demostración activos ({', '.join(missing)}): "
            "ejecuta antes seed-demo."
        )

    return found


def _locations(result: DemoAssetsResult) -> dict[str, int]:
    """El id de cada ubicación de la demostración que se pueda usar."""
    wanted = sorted({item.location for item in DEMO_ASSETS if item.location})
    found = {
        name: location_id
        for name, location_id in db.session.execute(
            db.select(Ubicacion.nombre, Ubicacion.id).where(
                Ubicacion.nombre.in_(wanted), Ubicacion.activo.is_(True)
            )
        )
    }

    for name in wanted:
        if name not in found:
            result.warnings.append(
                f"No existe la ubicación activa «{name}»: sus activos quedan sin ubicación. "
                "La crea seed-demo-tickets."
            )

    return found


# --- Un activo con su historia ----------------------------------------------------------------


def _create(item: DemoAsset, users: dict[str, User], locations: dict, today: date) -> None:
    keeper = users[KEEPER]
    raw = _raw(item, locations, today)
    asset = create_asset(raw, actor=keeper)

    for holder in item.holders:
        assignment = assign_asset(
            asset, users[holder.username].id, actor=keeper, seen_assignment_id=None
        )
        dates = {"fecha_inicio": _handover(today, holder.since)}

        if holder.until is not None:
            return_asset(
                asset, actor=keeper, seen_assignment_id=assignment.id, reason=holder.reason
            )
            dates["fecha_fin"] = _handover(today, holder.until)

        _write_dates(ActivoAsignacion, assignment.id, dates)

    # Solo se entrega un equipo operativo: la condición se cambia al final, como en la vida real.
    if item.condition != raw["estado"]:
        update_asset(
            asset,
            {**raw, "estado": item.condition},
            actor=keeper,
            expected_version=asset.version,
        )

    if item.retired is not None:
        retire_asset(asset, actor=keeper, reason=item.retired_reason)
        _write_dates(Activo, asset.id, {"fecha_baja": _handover(today, item.retired)})


def _raw(item: DemoAsset, locations: dict, today: date) -> dict:
    """La ficha con los textos que llegarían del formulario."""
    delivered = _months_after(today, -item.delivered)

    if item.warranty_in_days is not None:
        warranty = today + timedelta(days=item.warranty_in_days)
    elif item.warranty is not None:
        warranty = _months_after(delivered, item.warranty)
    else:
        warranty = None

    return {
        "codigo": item.code,
        "tipo": item.kind,
        "estado": "OPERATIVO",
        "marca": item.brand,
        "modelo": item.model,
        "numero_serie": item.serial,
        "sistema_operativo": item.system,
        "procesador": item.processor,
        "memoria": item.memory,
        "direccion_ip": item.ip,
        "ubicacion_id": locations.get(item.location),
        "fecha_entrega": delivered.isoformat(),
        "vida_util_meses": item.life,
        "fecha_fin_garantia": warranty.isoformat() if warranty else None,
        "observaciones": item.notes,
    }


def _months_after(day: date, months: int) -> date:
    """El mismo día de otro mes; del 29 al 31 pasa al 28, que existe en todos."""
    years, month = divmod(day.month - 1 + months, 12)

    return date(day.year + years, month + 1, min(day.day, 28))


def _handover(today: date, days_ago: int) -> datetime:
    """Una hora de oficina de hace `days_ago` días; un fin de semana retrocede al viernes."""
    day = today - timedelta(days=days_ago)
    day -= timedelta(days=max(0, day.weekday() - 4))

    return start_of_local_day(day) + HANDOVER_HOUR


def _write_dates(model, row_id: int, values: dict) -> None:
    db.session.execute(
        update(model)
        .where(model.id == row_id)
        .values(values)
        .execution_options(synchronize_session=False)
    )


# --- Los tickets de cada equipo ---------------------------------------------------------------


def _link_to_demo_tickets(actor: User) -> int:
    """Vincula cada activo en servicio con sus tickets; devuelve cuántos vínculos nuevos hizo."""
    tickets = find_demo_tickets([key for item in DEMO_ASSETS for key in item.tickets])
    assets = {
        asset.codigo: asset
        for asset in db.session.scalars(
            db.select(Activo).where(
                Activo.codigo.in_([item.code for item in DEMO_ASSETS]), Activo.activo.is_(True)
            )
        )
    }
    pairs = db.session.execute(db.select(TicketAsset.ticket_id, TicketAsset.activo_id))
    existing = {tuple(pair) for pair in pairs}
    linked = 0

    for item in DEMO_ASSETS:
        for key in item.tickets:
            asset, ticket = assets.get(item.code), tickets.get(key)

            if asset is None or ticket is None or (ticket.id, asset.id) in existing:
                continue

            link_asset(ticket, asset.id, actor=actor)
            linked += 1

    return linked
