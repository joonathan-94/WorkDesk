"""«Mis tareas»: lo que una persona tiene asignado, en proyectos y en tickets (docs/06, RN-197)."""

from dataclasses import dataclass
from datetime import date, timedelta

from sqlalchemy import and_, func, or_
from sqlalchemy.orm import contains_eager, joinedload

from ..extensions import db
from ..models import EstadoTareaProyecto, Proyecto, Tarea, TaskCategory, Ticket, User
from ..projects.queries import visible_projects_condition
from .due import join_containers, pending_condition
from .queries import assigned_to

PENDING = "pendientes"
DONE = "hechas"
PROJECTS = "proyectos"
TICKETS = "tickets"

# Lo que se muestra de una vez. Nadie trabaja con más; la página lo dice si queda algo fuera.
MAX_SHOWN = 200
DONE_SHOWN = 50


@dataclass(frozen=True)
class Section:
    label: str
    icon: str
    tasks: list[Tarea]
    late: bool = False


@dataclass(frozen=True)
class Totals:
    pending: int
    projects: int
    tickets: int


def _assigned(user: User, statement):
    """Las asignadas a `user`, unidas a su proyecto o su ticket. El personal ve todos los tickets;
    de los proyectos, solo los suyos."""
    return join_containers(statement).where(
        assigned_to(user),
        or_(Tarea.ticket_id.is_not(None), visible_projects_condition(user)),
    )


def _source(only: str):
    return {
        PROJECTS: Tarea.proyecto_id.is_not(None),
        TICKETS: Tarea.ticket_id.is_not(None),
    }.get(only)


def _rows(statement, only: str, count: int, *order) -> list[Tarea]:
    condition = _source(only)

    if condition is not None:
        statement = statement.where(condition)

    return list(
        db.session.scalars(
            statement.options(
                contains_eager(Tarea.proyecto),
                contains_eager(Tarea.estado),
                contains_eager(Tarea.ticket).contains_eager(Ticket.estado),
                joinedload(Tarea.tipo),
            )
            .order_by(*order)
            .limit(count)
        )
    )


def pending_tasks(user: User, only: str = PENDING, count: int = MAX_SHOWN) -> list[Tarea]:
    """Las que le quedan por hacer, primero las que vencen antes; sin fecha, al final."""
    return _rows(
        _assigned(user, db.select(Tarea)).where(pending_condition()),
        only,
        count,
        Tarea.fecha_fin.asc().nulls_last(),
        Tarea.id,
    )


def done_tasks(user: User) -> list[Tarea]:
    """Las que terminó, de la más reciente a la más antigua. Una cancelada no cuenta."""
    done = or_(
        EstadoTareaProyecto.categoria == TaskCategory.HECHA.value,
        and_(Tarea.hecha.is_(True), Tarea.activo.is_(True)),
    )

    return _rows(
        _assigned(user, db.select(Tarea)).where(done),
        DONE,
        DONE_SHOWN,
        Tarea.fecha_fin_real.desc().nulls_last(),
        Tarea.id.desc(),
    )


def totals(user: User) -> Totals:
    row = db.session.execute(
        _assigned(
            user,
            db.select(
                func.count(Tarea.id),
                func.count(Tarea.proyecto_id),
                func.count(Tarea.ticket_id),
            ),
        ).where(pending_condition())
    ).one()

    return Totals(*row)


def sections(tasks: list[Tarea], today: date) -> list[Section]:
    """Vencidas, Hoy, Próximos 7 días y Más adelante. Las vacías no aparecen."""
    week = today + timedelta(days=7)
    late, now, soon, later = [], [], [], []

    for task in tasks:
        due = task.fecha_fin

        if due is None or due > week:
            later.append(task)
        elif due < today:
            late.append(task)
        elif due == today:
            now.append(task)
        else:
            soon.append(task)

    return [
        section
        for section in (
            Section("Vencidas", "exclamation-triangle", late, late=True),
            Section("Hoy", "sun", now),
            Section("Próximos 7 días", "calendar-week", soon),
            Section("Más adelante", "calendar3", later),
        )
        if section.tasks
    ]


def finish_states(tasks: list[Tarea]) -> dict[int, int]:
    """El estado «hecha» de cada proyecto, por id de proyecto: a dónde pasa una tarea al
    marcarla."""
    projects = {task.proyecto_id for task in tasks if task.proyecto_id is not None}

    if not projects:
        return {}

    rows = db.session.execute(
        db.select(EstadoTareaProyecto.proyecto_id, EstadoTareaProyecto.id)
        .join(Proyecto, Proyecto.id == EstadoTareaProyecto.proyecto_id)
        .where(
            EstadoTareaProyecto.proyecto_id.in_(projects),
            EstadoTareaProyecto.categoria == TaskCategory.HECHA.value,
            EstadoTareaProyecto.activo.is_(True),
        )
        .order_by(EstadoTareaProyecto.orden.desc(), EstadoTareaProyecto.id.desc())
    )

    # Recorridos de atrás hacia delante, queda el primero de cada proyecto.
    return dict(rows.all())
