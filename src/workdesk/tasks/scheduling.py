"""Desplazar lo que espera por una tarea cuando sus fechas cambian (EVO-25; docs/06, RN-204).

`with_shifts` hace el cambio y calcula qué más se mueve (`schedule.py`). Si algo se mueve y la
persona todavía no lo confirmó, lanza `ShiftsToConfirm`: la ruta deshace la transacción y muestra la
vista previa. Al confirmar se repite todo desde el principio con el proyecto bloqueado, y solo se
aplica si el resultado es el mismo que la persona vio. Nada hace commit.
"""

import hashlib
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date

from ..extensions import db
from ..models import (
    ProjectEvent,
    ProjectHistory,
    Proyecto,
    Tarea,
    TareaDependencia,
    User,
)
from ..models.dependencia import DependencyType
from ..projects.base import ProjectRuleError
from ..projects.history import record_event
from ..security import can_edit_task
from . import service
from .dates import update_all_containers
from .dependencies import is_current
from .progress import ProjectProgress, project_progress
from .queries import ROW_OPTIONS
from .schedule import Link, Schedule, Span, Stuck
from .upkeep import person_name
from .validation import LAST_YEAR
from .workdays import Workdays

# Con qué tarea se movió otra. Distingue estos eventos de una edición a mano.
CAUSE = "movida_con"


def load_schedule(
    project: Proyecto, workdays: Workdays, progress: ProjectProgress | None = None
) -> Schedule:
    """Con `progress`, si quien llama ya lo leyó, es una sola consulta."""
    progress = progress or project_progress(project, workdays)
    rows = db.session.execute(
        db.select(
            TareaDependencia.id,
            TareaDependencia.predecesora_id,
            TareaDependencia.sucesora_id,
            TareaDependencia.tipo,
            TareaDependencia.dias_espera,
        ).where(TareaDependencia.proyecto_id == project.id, is_current())
    )

    return Schedule(
        progress.nodes,
        [
            Link(link_id, before, after, DependencyType(kind), wait)
            for link_id, before, after, kind, wait in rows
        ],
        workdays,
    )


# --- La propuesta ----------------------------------------------------------------------------


@dataclass(frozen=True)
class Shift:
    """Una tarea que se mueve. Lleva sus textos: la vista previa se muestra con la transacción ya
    deshecha."""

    task: Tarea
    number: int
    title: str
    before: Span
    after: Span
    # Cuántos días laborales se posterga.
    days: int
    can_edit: bool


@dataclass(frozen=True)
class Plan:
    # Las fechas nuevas de la tarea que cambió la persona. None si lo que cambió fue otra cosa.
    own: Span | None
    shifts: list[Shift]
    # Las que deberían moverse y no se mueven solas.
    warnings: list[str]
    end_before: date | None
    end_after: date | None
    # Quiénes pueden aplicarlo, si la persona no.
    managers: list[str]
    # Cambia si cambia cualquier cosa de lo que se muestra.
    token: str

    @property
    def allowed(self) -> bool:
        return all(shift.can_edit for shift in self.shifts)


class ShiftsToConfirm(Exception):
    """Falta que la persona vea qué se mueve."""

    def __init__(self, plan: Plan, *, changed: bool) -> None:
        super().__init__()
        self.plan = plan
        # Si ya había confirmado, pero otra cosa.
        self.changed = changed


@dataclass(frozen=True)
class Applied:
    # Lo que devolvió el cambio.
    result: object
    moved: int = 0
    warning: str | None = None
    # El primer y el último evento del historial de lo que se movió, para deshacerlo.
    events: list[int] | None = None


def with_shifts(
    task: Tarea,
    change: Callable[[], object],
    *,
    actor: User,
    confirmed: str | None,
    moves_itself: bool = False,
) -> Applied:
    """Hace `change` y mueve lo que espera por `task`.

    Con `moves_itself` también se mueve ella: es lo que pasa al ponerle una dependencia. Si no, sus
    fechas las eligió la persona y no se tocan. `confirmed` es el `token` de la vista previa que
    aceptó.
    """
    project = service.open_project(task.proyecto)
    workdays = Workdays()
    earlier = load_schedule(project, workdays)
    result = change()

    if not result or not (moves_itself or Span.of(task) != earlier.span_of(task.id)):
        return Applied(result)

    plan = _plan(task, earlier, load_schedule(project, workdays), workdays, actor, moves_itself)

    seen = confirmed == plan.token

    if (confirmed or plan.shifts) and not (seen and plan.allowed):
        raise ShiftsToConfirm(plan, changed=bool(confirmed) and not seen)

    entries = _move(
        [(shift.task, shift.after) for shift in plan.shifts],
        actor,
        f"{task.codigo} {task.titulo}",
    )
    ids = [entry.id for entry in entries]

    return Applied(
        result,
        len(entries),
        " ".join(plan.warnings) or None,
        [min(ids), max(ids)] if ids else None,
    )


def _plan(
    task: Tarea,
    earlier: Schedule,
    schedule: Schedule,
    workdays: Workdays,
    actor: User,
    moves_itself: bool,
) -> Plan:
    late = schedule.stuck(task.id)
    spans: dict[int, Span] = {}
    stuck = []

    if not moves_itself:
        moves = schedule.moves_after(task.id)
        spans, stuck = moves.spans, moves.stuck
    elif late is not None and schedule.moves_alone(task.id):
        own, late = schedule.fitted(task.id), None
        moves = schedule.moves_after(task.id, own)
        spans, stuck = {task.id: own} | moves.spans, moves.stuck

    tasks = {
        found.id: found
        for found in db.session.scalars(
            db.select(Tarea)
            .where(Tarea.id.in_([*spans, *(each.task_id for each in stuck)]))
            .options(*ROW_OPTIONS)
        )
    }
    shifts = [
        Shift(
            tasks[task_id],
            tasks[task_id].public_id,
            tasks[task_id].titulo,
            before := schedule.span_of(task_id),
            after,
            workdays.between(*((s.end or s.start) for s in (before, after))),
            can_edit_task(actor, tasks[task_id]),
        )
        for task_id, after in spans.items()
    ]
    shifts.sort(key=lambda shift: (shift.after.start or shift.after.end, shift.number))

    if any(day.year > LAST_YEAR for s in shifts for day in s.after[:2] if day):
        raise ProjectRuleError(f"Las tareas que siguen pasarían del año {LAST_YEAR}.")

    warnings = [_told_stuck(tasks[each.task_id], each) for each in stuck]

    if late is not None:
        warnings.insert(0, _told_stuck(task, late, chosen=not moves_itself))

    ends = earlier.end(), schedule.end(spans)
    shown = (
        [(s.number, s.task.version, s.before, s.after, s.can_edit) for s in shifts],
        warnings,
        ends,
    )

    return Plan(
        None if moves_itself else schedule.span_of(task.id),
        shifts,
        warnings,
        *ends,
        [
            person_name(member.usuario)
            for member in task.proyecto.miembros_vigentes
            if member.es_responsable and member.usuario.activo
        ],
        hashlib.sha256(repr(shown).encode()).hexdigest()[:32],
    )


def _told_stuck(task: Tarea, stuck: Stuck, *, chosen: bool = False) -> str:
    """`chosen`: sus fechas son las que la persona acaba de escribir."""
    if chosen:
        why = "queda antes de lo que permiten sus dependencias"
    elif task.fecha_fija:
        why = "tiene fecha fija y no se mueve"
    else:
        why = "ya está en curso y no se mueve"

    verb = "ser" if task.es_hito else "empezar" if stuck.by_start else "terminar"

    return (
        f"{task.codigo} {task.titulo} {why}: debería {verb} el "
        f"{stuck.day.strftime('%d-%m-%Y')} o después."
    )


# --- Aplicar y deshacer ----------------------------------------------------------------------


def undo_shifts(project: Proyecto, events: list[int], *, actor: User) -> None:
    """Devuelve a su lugar todo lo que se movió junto, o nada."""
    moved = {
        event.tarea_id: event
        for event in db.session.scalars(
            db.select(ProjectHistory).where(
                ProjectHistory.proyecto_id == project.id,
                ProjectHistory.id.between(*events),
                ProjectHistory.valor_nuevo.has_key(CAUSE),
            )
        )
    }
    tasks = db.session.scalars(
        db.select(Tarea)
        .where(Tarea.id.in_(moved))
        .options(*ROW_OPTIONS)
        .execution_options(populate_existing=True)
    ).all()

    for task in tasks:
        if task.version != moved[task.id].contexto["version"]:
            raise ProjectRuleError(
                f"{task.codigo} cambió después: ese cambio ya no se puede deshacer."
            )

        if not can_edit_task(actor, task):
            raise ProjectRuleError(f"Ya no puedes editar {task.codigo}: no se deshizo nada.")

    _move([(task, _old_span(moved[task.id], task)) for task in tasks], actor)


def _old_span(event: ProjectHistory, task: Tarea) -> Span:
    old = event.valor_anterior

    return Span(
        *(
            None if old[name] is None else date.fromisoformat(old[name])
            for name in ("fecha_inicio", "fecha_fin")
        ),
        task.es_hito,
    )


def _move(
    moves: list[tuple[Tarea, Span]], actor: User, cause: str | None = None
) -> list[ProjectHistory]:
    """Pone las fechas nuevas, con su historial, y recalcula las tareas que las contienen."""
    entries = []

    for task, span in moves:
        old = _dates(Span.of(task))
        task.fecha_inicio, task.fecha_fin = span.start, span.end
        task.version += 1
        task.mark_modified(actor)
        entries.append(
            record_event(
                ProjectEvent.TAREA_MODIFICADA,
                project=task.proyecto,
                task=task,
                actor=actor,
                old=old,
                new=_dates(span) | ({CAUSE: cause} if cause else {}),
                context={"version": task.version},
            )
        )

    db.session.flush()
    update_all_containers([task for task, _span in moves])

    return entries


def _dates(span: Span) -> dict:
    return {
        "fecha_inicio": None if span.start is None else span.start.isoformat(),
        "fecha_fin": None if span.end is None else span.end.isoformat(),
    }
