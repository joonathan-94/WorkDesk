"""Las tareas de un ticket (EVO-10; docs/06, RN-195).

Son una lista de cosas por hacer para resolverlo: un título, una persona y una fecha. Están
pendientes o hechas, y una que no corresponde se quita. Usan la tabla `tareas`, pero nada de los
proyectos, y son solo del personal.

**Un ticket con tareas pendientes no se resuelve** (`check_pending_tasks`, que llama
`lifecycle.py`). Tanto eso como agregar una tarea se decide con el ticket bloqueado, así que nadie
puede resolverlo mientras otra persona le agrega una.

**Orden de los bloqueos:** primero la cuenta de quien recibe la tarea y después el ticket, igual
que `release_ticket_tasks` cuando esa cuenta deja de ser del personal.

No suben la versión del ticket: son aditivas, como los comentarios. Nada hace commit.
"""

from sqlalchemy import func
from sqlalchemy.orm import joinedload, selectinload

from .. import settings
from ..configuration import value_of
from ..extensions import db
from ..formatting import local_day
from ..models import Tarea, TareaResponsable, Ticket, TicketEvent, User
from ..notifications.events import notify_task_assigned
from ..projects.base import ProjectDataError, lock_staff
from ..security import RESOLVED_STATE
from ..sla.periods import current_time
from ..tasks.upkeep import close_assignments, open_assignments, person_name
from ..tasks.validation import clean_ticket_task
from .service import TicketRuleError, record_ticket_event
from .versioning import begin_ticket_operation, lock_ticket

E = TicketEvent

MAX_TICKET_TASKS = 50

# Cuántas tareas nombra el mensaje que impide resolver.
_NAMED = 3


class PendingTasksError(TicketRuleError):
    """El ticket tiene tareas pendientes: todavía no se puede resolver."""


# --- Leer ------------------------------------------------------------------------------------


def _of(ticket: Ticket):
    return (
        db.select(Tarea)
        .where(Tarea.ticket_id == ticket.id, Tarea.activo.is_(True))
        .order_by(Tarea.posicion, Tarea.id)
    )


def list_ticket_tasks(ticket: Ticket) -> list[Tarea]:
    """Sus tareas con quién hace cada una. Quien llama comprueba antes que sea del personal."""
    return list(
        db.session.scalars(
            _of(ticket).options(
                selectinload(Tarea.responsables_vigentes).joinedload(TareaResponsable.usuario)
            )
        )
    )


def get_ticket_task(ticket: Ticket, task_number: int) -> Tarea | None:
    return db.session.scalar(_of(ticket).where(Tarea.public_id == task_number))


def check_pending_tasks(ticket: Ticket, verb: str = "resolver") -> None:
    """Lanza `PendingTasksError` si queda alguna sin terminar.

    Con el módulo apagado no se exige: nadie podría verlas para terminarlas (RN-190)."""
    if not value_of(settings.PROJECTS_ENABLED):
        return

    titles = db.session.scalars(
        _of(ticket).where(Tarea.hecha.is_(False)).with_only_columns(Tarea.titulo)
    ).all()

    if not titles:
        return

    named = ", ".join(f"«{title}»" for title in titles[:_NAMED])

    if len(titles) > _NAMED:
        named += f" y {len(titles) - _NAMED} más"

    if len(titles) == 1:
        detail = f"Queda 1 tarea pendiente: {named}. Termínala o quítala e inténtalo de nuevo."
    else:
        detail = (
            f"Quedan {len(titles)} tareas pendientes: {named}. Termínalas o quítalas e "
            "inténtalo de nuevo."
        )

    raise PendingTasksError(f"Este ticket todavía no se puede {verb}. {detail}")


# --- Cambiar ---------------------------------------------------------------------------------


def add_task(ticket: Ticket, raw: dict, *, assignee_id: int | None, actor: User) -> Tarea:
    values = clean_ticket_task(raw)
    person = _staff_member(assignee_id)
    _open(ticket, actor)
    count, last = db.session.execute(
        db.select(func.count(Tarea.id), func.coalesce(func.max(Tarea.posicion), 0)).where(
            Tarea.ticket_id == ticket.id, Tarea.activo.is_(True)
        )
    ).one()

    if count >= MAX_TICKET_TASKS:
        raise TicketRuleError(f"Un ticket admite hasta {MAX_TICKET_TASKS} tareas.")

    task = Tarea(
        **values, ticket_id=ticket.id, posicion=last + 1, usuario_creacion_id=actor.id
    )
    db.session.add(task)
    db.session.flush()

    if person is not None:
        open_assignments(task, [person.id], actor=actor, following=False)

    _record(E.TAREA_AGREGADA, ticket, task, actor, new=_shown(values["fecha_fin"], person))

    if person is not None:
        notify_task_assigned(task, actor, [person])

    return task


def edit_task(
    ticket: Ticket,
    task_number: int,
    raw: dict,
    *,
    assignee_id: int | None,
    actor: User,
    expected_version: int | None,
) -> bool:
    """`False`, sin historial, si nada cambió."""
    values = clean_ticket_task(raw)
    current = _assignee(_task(ticket, task_number))
    # Quien ya la tiene se conserva aunque su cuenta esté inactiva.
    person = (
        current
        if current is not None and current.id == assignee_id
        else _staff_member(assignee_id)
    )
    _open(ticket, actor)
    task = _task(ticket, task_number)
    current = _assignee(task)

    if task.version != expected_version:
        raise TicketRuleError(
            "Otra persona cambió esta tarea mientras la editabas. No se guardó nada: revisa los "
            "datos actuales y vuelve a intentarlo."
        )

    before = {"titulo": task.titulo} | _shown(task.fecha_fin, current)
    after = {"titulo": values["titulo"]} | _shown(values["fecha_fin"], person)
    changed = [field for field in before if before[field] != after[field]]
    handed_over = current != person

    if not changed and not handed_over:
        return False

    task.titulo, task.fecha_fin = values["titulo"], values["fecha_fin"]

    if handed_over:
        if current is not None:
            close_assignments(task, [current.id], actor=actor)

        if person is not None:
            open_assignments(task, [person.id], actor=actor, following=False)

    _touch(task, actor)
    _record(
        E.TAREA_MODIFICADA,
        ticket,
        task,
        actor,
        old={field: before[field] for field in changed},
        new={field: after[field] for field in changed},
    )

    if handed_over and person is not None:
        notify_task_assigned(task, actor, [person])

    return True


def set_done(ticket: Ticket, task_number: int, done: bool, *, actor: User) -> Tarea:
    """La marca como hecha o la deja pendiente otra vez. Si ya estaba así, no cambia nada."""
    _open(ticket, actor)
    task = _task(ticket, task_number)

    if task.hecha != done:
        task.hecha = done
        task.fecha_fin_real = local_day(current_time()) if done else None
        _touch(task, actor)
        _record(E.TAREA_TERMINADA if done else E.TAREA_REABIERTA, ticket, task, actor)

    return task


def remove_task(ticket: Ticket, task_number: int, *, actor: User) -> None:
    _open(ticket, actor)
    task = _task(ticket, task_number)
    task.activo = False
    _touch(task, actor)
    _record(E.TAREA_QUITADA, ticket, task, actor)


def release_ticket_tasks(user: User, *, actor: User) -> None:
    """Deja sin responsable las tareas pendientes de `user`, que ya no es del personal. Quien
    llama ya escribió el cambio de rol, así que su cuenta está bloqueada."""
    tasks = db.session.scalars(
        db.select(Tarea)
        .join(TareaResponsable, TareaResponsable.tarea_id == Tarea.id)
        .where(
            TareaResponsable.usuario_id == user.id,
            TareaResponsable.fecha_desasignacion.is_(None),
            Tarea.ticket_id.is_not(None),
            Tarea.activo.is_(True),
            Tarea.hecha.is_(False),
        )
        .options(joinedload(Tarea.ticket))
        .order_by(Tarea.ticket_id, Tarea.id)
    ).all()

    for task in tasks:
        lock_ticket(task.ticket)
        db.session.refresh(task)

        # Otra persona pudo terminarla o quitarla antes de este bloqueo.
        if task.hecha or not task.activo:
            continue

        close_assignments(task, [user.id], actor=actor)
        _touch(task, actor)
        _record(
            E.TAREA_MODIFICADA,
            task.ticket,
            task,
            actor,
            old={"responsable": person_name(user)},
            new={"responsable": None},
        )


# --- Piezas ----------------------------------------------------------------------------------


def _open(ticket: Ticket, actor: User) -> None:
    """Bloquea el ticket. Resuelto o cerrado, sus tareas ya no cambian."""
    begin_ticket_operation(ticket, actor)

    if ticket.estado.codigo == RESOLVED_STATE:
        raise TicketRuleError(
            "El ticket está resuelto: sus tareas ya no cambian. Si queda trabajo, primero hay "
            "que reabrirlo."
        )


def _task(ticket: Ticket, task_number: int) -> Tarea:
    task = db.session.scalar(
        _of(ticket)
        .where(Tarea.public_id == task_number)
        .execution_options(populate_existing=True)
    )

    if task is None:
        raise TicketRuleError("Esa tarea ya no está en el ticket.")

    return task


def _staff_member(user_id: int | None) -> User | None:
    if user_id is None:
        return None

    person = lock_staff([user_id]).get(user_id)

    if person is None:
        raise ProjectDataError({"responsable": "Elige a una persona de la lista."})

    return person


def _assignee(task: Tarea) -> User | None:
    return next((a.usuario for a in task.responsables_vigentes), None)


def _touch(task: Tarea, actor: User) -> None:
    task.version += 1
    task.mark_modified(actor)
    db.session.flush()


def _shown(due, person: User | None) -> dict:
    """La persona y la fecha como quedan en el historial: con palabras."""
    return {
        "responsable": None if person is None else person_name(person),
        "fecha": None if due is None else due.strftime("%d-%m-%Y"),
    }


def _record(event: TicketEvent, ticket: Ticket, task: Tarea, actor, *, old=None, new=None) -> None:
    record_ticket_event(
        ticket,
        event,
        actor=actor,
        old_value=old,
        new_value=new,
        context={"tarea_id": task.id, "tarea": task.titulo},
    )
