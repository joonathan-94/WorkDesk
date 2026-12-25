"""Las tareas que vencen y todavía no se avisaron (docs/06, RN-197).

Como los activos (`assets/lifecycle.py`): la marca guarda la fecha de la que se avisó, así que
cambiar el término vuelve a avisar y repetir la pasada no. No hace commit.
"""

from datetime import date, timedelta

from sqlalchemy import and_, or_, update
from sqlalchemy.orm import joinedload, selectinload

from ..extensions import db
from ..models import (
    Estado,
    EstadoTareaProyecto,
    Proyecto,
    ProyectoMiembro,
    Tarea,
    TareaResponsable,
    Ticket,
    TicketTechnician,
    User,
)
from ..models.proyecto import FINISHED_PROJECT_STATES
from ..models.tarea import FINISHED_CATEGORIES
from ..security import CLOSED_STATE, RESOLVED_STATE
from ..sla.work_calendar import resolve_work_calendar


def pending_condition():
    """Las tareas en las que queda algo por hacer. Una de un proyecto terminado o archivado, o de
    un ticket resuelto o cerrado, ya no lo está. Necesita `join_containers`."""
    return or_(
        and_(
            EstadoTareaProyecto.categoria.not_in([c.value for c in FINISHED_CATEGORIES]),
            Proyecto.fecha_archivado.is_(None),
            Proyecto.estado.not_in([s.value for s in FINISHED_PROJECT_STATES]),
        ),
        and_(
            Tarea.activo.is_(True),
            Tarea.hecha.is_(False),
            Estado.codigo.not_in([RESOLVED_STATE, CLOSED_STATE]),
        ),
    )


def join_containers(statement):
    """Une cada tarea con su proyecto o con su ticket: solo uno de los dos existe."""
    return (
        statement.outerjoin(EstadoTareaProyecto, EstadoTareaProyecto.id == Tarea.estado_id)
        .outerjoin(Proyecto, Proyecto.id == Tarea.proyecto_id)
        .outerjoin(Ticket, Ticket.id == Tarea.ticket_id)
        .outerjoin(Estado, Estado.id == Ticket.estado_id)
    )


def claim_due_soon(today: date) -> list[Tarea]:
    """Las que vencen desde hoy hasta el próximo día laboral, ese incluido: un viernes, también
    las del fin de semana y las del lunes."""
    return _claim(Tarea.fecha_fin.between(today, _next_workday(today)), Tarea.proximidad_avisada)


def claim_overdue(today: date) -> list[Tarea]:
    return _claim(Tarea.fecha_fin < today, Tarea.vencimiento_avisado)


def _claim(condition, mark) -> list[Tarea]:
    tasks = list(
        db.session.scalars(
            join_containers(db.select(Tarea))
            .where(condition, mark.is_distinct_from(Tarea.fecha_fin), pending_condition())
            .options(
                selectinload(Tarea.responsables_vigentes)
                .joinedload(TareaResponsable.usuario)
                .joinedload(User.rol),
                selectinload(Tarea.proyecto).options(
                    joinedload(Proyecto.grupo),
                    selectinload(Proyecto.miembros_vigentes)
                    .joinedload(ProyectoMiembro.usuario)
                    .joinedload(User.rol),
                ),
                selectinload(Tarea.ticket)
                .selectinload(Ticket.tecnicos)
                .joinedload(TicketTechnician.tecnico)
                .joinedload(User.rol),
            )
            .order_by(Tarea.fecha_fin, Tarea.id)
            # Una que alguien está cambiando la recoge la siguiente pasada.
            .with_for_update(skip_locked=True, key_share=True, of=Tarea)
            .execution_options(populate_existing=True)
        )
    )

    # No es un cambio de la tarea: ni la versión ni «Modificada» se tocan.
    if tasks:
        db.session.execute(
            update(Tarea)
            .where(Tarea.id.in_([task.id for task in tasks]))
            .values({mark: Tarea.fecha_fin})
            .execution_options(synchronize_session=False)
        )

    return tasks


def _next_workday(today: date) -> date:
    clock = resolve_work_calendar().clock
    # Un calendario sin días laborales no puede dejar esto dando vueltas.
    days = (today + timedelta(days=offset) for offset in range(1, 31))

    return next(filter(clock.is_workday, days), today + timedelta(days=1))
