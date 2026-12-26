"""Los vínculos de una tarea de proyecto con tickets y con activos (EVO-24; docs/06, RN-196).

Un vínculo dice «esto tiene que ver con aquello» y no cambia ni la tarea ni el ticket ni el
activo. Quitarlo conserva el registro. Queda en el historial de la tarea y, como evento interno,
en el del ticket: allí solo con el número de la tarea, porque quien lo lee puede no ver el
proyecto.

**Orden de los bloqueos:** primero el ticket y después el proyecto. Nada hace commit.
"""

from sqlalchemy import func
from sqlalchemy.orm import contains_eager, joinedload

from ..database import closing_time
from ..extensions import db
from ..models import (
    Activo,
    Estado,
    ProjectEvent,
    Proyecto,
    Tarea,
    TareaActivo,
    TareaTicket,
    Ticket,
    TicketEvent,
    User,
)
from ..models.tarea import MAX_TASK_TITLE_LENGTH
from ..notifications.events import notify_tasks_assigned
from ..projects.base import ProjectDataError, ProjectRuleError
from ..projects.history import record_event
from ..projects.queries import editable_project_condition, visible_projects_condition
from ..search import escape_like
from ..security import CLOSED_STATE
from ..tickets.service import record_ticket_event
from ..tickets.versioning import lock_ticket
from . import service
from .queries import ROW_OPTIONS, editable_tasks_condition

E = ProjectEvent

MAX_SEARCH_LENGTH = 100
SEARCH_RESULTS = 10
# Cuántas tareas se crean de una vez a partir de equipos.
MAX_TASKS_FROM_ASSETS = 50


# --- Leer ------------------------------------------------------------------------------------


def _current(model):
    return model.fecha_desvinculo.is_(None)


def list_ticket_links(task: Tarea) -> list[TareaTicket]:
    return list(
        db.session.scalars(
            db.select(TareaTicket)
            .where(TareaTicket.tarea_id == task.id, _current(TareaTicket))
            .options(joinedload(TareaTicket.ticket).joinedload(Ticket.estado))
            .order_by(TareaTicket.id)
        )
    )


def list_asset_links(task: Tarea) -> list[TareaActivo]:
    return list(
        db.session.scalars(
            db.select(TareaActivo)
            .where(TareaActivo.tarea_id == task.id, _current(TareaActivo))
            .options(joinedload(TareaActivo.activo))
            .order_by(TareaActivo.id)
        )
    )


def all_tickets_closed(links: list[TareaTicket]) -> bool:
    """Si la tarea tiene tickets y todos terminaron: se sugiere marcarla como hecha."""
    return bool(links) and all(link.ticket.estado.codigo == CLOSED_STATE for link in links)


def linked_to_project(project: Proyecto) -> tuple[list[Ticket], list[Activo]]:
    """Los tickets y los activos vinculados a alguna tarea del proyecto, sin repetir."""

    def linked(model, target, column):
        return (
            db.select(target)
            .where(
                target.id.in_(
                    db.select(column)
                    .join(Tarea, Tarea.id == model.tarea_id)
                    .where(Tarea.proyecto_id == project.id, _current(model))
                )
            )
        )

    tickets = db.session.scalars(
        linked(TareaTicket, Ticket, TareaTicket.ticket_id)
        .options(joinedload(Ticket.estado))
        .order_by(Ticket.id.desc())
    )
    assets = db.session.scalars(
        linked(TareaActivo, Activo, TareaActivo.activo_id).order_by(func.lower(Activo.codigo))
    )

    return list(tickets), list(assets)


def _visible_links(model, condition, user):
    """Los vínculos con las tareas de los proyectos que ve `user`. Las de los demás no se nombran
    ni se cuentan."""
    return list(
        db.session.scalars(
            db.select(model)
            .join(model.tarea)
            .join(Tarea.proyecto)
            .where(condition, _current(model), visible_projects_condition(user))
            .options(
                contains_eager(model.tarea).options(
                    contains_eager(Tarea.proyecto).selectinload(Proyecto.miembros_vigentes),
                    *ROW_OPTIONS,
                )
            )
            .order_by(model.id)
        )
    )


def tasks_of_ticket(ticket: Ticket, user) -> list[TareaTicket]:
    return _visible_links(TareaTicket, TareaTicket.ticket_id == ticket.id, user)


def tasks_of_asset(asset: Activo, user) -> list[TareaActivo]:
    return _visible_links(TareaActivo, TareaActivo.activo_id == asset.id, user)


def find_tasks_to_link(ticket: Ticket, user, text: str) -> list[Tarea]:
    """Las tareas que `user` puede cambiar y todavía no están vinculadas a ese ticket."""
    text = text.strip()[:MAX_SEARCH_LENGTH]

    if not text:
        return []

    pattern = f"%{escape_like(text)}%"

    return list(
        db.session.scalars(
            db.select(Tarea)
            .join(Tarea.proyecto)
            .where(
                editable_project_condition(),
                editable_tasks_condition(user),
                db.or_(
                    Tarea.titulo.ilike(pattern, escape="\\"),
                    Proyecto.nombre.ilike(pattern, escape="\\"),
                    func.concat("T-", Tarea.public_id).ilike(escape_like(text), escape="\\"),
                    func.concat("P-", Proyecto.public_id).ilike(escape_like(text), escape="\\"),
                ),
                ~db.exists().where(
                    TareaTicket.tarea_id == Tarea.id,
                    TareaTicket.ticket_id == ticket.id,
                    _current(TareaTicket),
                ),
            )
            .options(contains_eager(Tarea.proyecto), joinedload(Tarea.estado))
            .order_by(Tarea.id.desc())
            .limit(SEARCH_RESULTS)
        )
    )


def find_tickets_to_link(task: Tarea, text: str) -> list[Ticket]:
    """Por número o por título. Es solo del personal, que ve todos los tickets."""
    text = text.strip()[:MAX_SEARCH_LENGTH]

    if not text:
        return []

    number = text.removeprefix("#")
    pattern = f"%{escape_like(text)}%"

    return list(
        db.session.scalars(
            db.select(Ticket)
            .join(Ticket.estado)
            .where(
                db.or_(
                    Ticket.titulo.ilike(pattern, escape="\\"),
                    func.concat("", Ticket.public_id) == number,
                ),
                ~db.exists().where(
                    TareaTicket.tarea_id == task.id,
                    TareaTicket.ticket_id == Ticket.id,
                    _current(TareaTicket),
                ),
            )
            .options(contains_eager(Ticket.estado))
            # Primero el del número escrito, y después los que siguen abiertos.
            .order_by(
                (func.concat("", Ticket.public_id) == number).desc(),
                (Estado.codigo == CLOSED_STATE),
                Ticket.id.desc(),
            )
            .limit(SEARCH_RESULTS)
        )
    )


# --- Vincular --------------------------------------------------------------------------------


def _ticket_label(ticket: Ticket) -> str:
    return f"#{ticket.public_id} {ticket.titulo}"


def _asset_label(asset: Activo) -> str:
    return f"{asset.codigo} ({asset.descripcion_corta})"


def _is_linked(model, task: Tarea, condition) -> bool:
    return db.session.scalar(
        db.select(db.exists().where(model.tarea_id == task.id, condition, _current(model)))
    )


def link_ticket(task: Tarea, ticket: Ticket, *, actor: User) -> TareaTicket:
    lock_ticket(ticket)
    service.open_task(task)

    if _is_linked(TareaTicket, task, TareaTicket.ticket_id == ticket.id):
        raise ProjectRuleError(f"{task.codigo} ya está vinculada al ticket #{ticket.public_id}.")

    link = TareaTicket(
        tarea_id=task.id, ticket_id=ticket.id, vinculado_por_usuario_id=actor.id
    )
    db.session.add(link)
    db.session.flush()
    _record(E.TICKET_VINCULADO, task, actor, new={"ticket": _ticket_label(ticket)})
    record_ticket_event(
        ticket,
        TicketEvent.TAREA_PROYECTO_VINCULADA,
        actor=actor,
        new_value={"codigo": task.codigo},
        context={"vinculo_id": link.id},
    )

    return link


def link_asset(task: Tarea, asset_id: int, *, actor: User) -> TareaActivo:
    """Solo un activo en servicio."""
    service.open_task(task)
    asset = db.session.get(Activo, asset_id)

    if asset is None or not asset.activo:
        raise ProjectRuleError("Ese equipo no está disponible.")

    if _is_linked(TareaActivo, task, TareaActivo.activo_id == asset.id):
        raise ProjectRuleError(f"{asset.codigo} ya está vinculado a {task.codigo}.")

    link = TareaActivo(tarea_id=task.id, activo_id=asset.id, vinculado_por_usuario_id=actor.id)
    db.session.add(link)
    db.session.flush()
    _record(E.ACTIVO_VINCULADO, task, actor, new={"equipo": _asset_label(asset)})

    return link


def get_link(model, link_id: int, condition):
    """Un vínculo vigente de esa tarea o de ese ticket, o None."""
    return db.session.scalar(
        db.select(model).where(model.id == link_id, condition, _current(model))
    )


def unlink(link: TareaTicket | TareaActivo, *, actor: User) -> None:
    ticket = link.ticket if isinstance(link, TareaTicket) else None
    task = link.tarea

    if ticket is not None:
        lock_ticket(ticket)

    service.open_task(task)
    db.session.refresh(link)

    if link.fecha_desvinculo is not None:
        raise ProjectRuleError("Ese vínculo ya no existe.")

    link.fecha_desvinculo = closing_time(type(link).fecha_vinculo)
    link.desvinculado_por_usuario_id = actor.id
    db.session.flush()

    if ticket is None:
        _record(E.ACTIVO_DESVINCULADO, task, actor, old={"equipo": _asset_label(link.activo)})
        return

    _record(E.TICKET_DESVINCULADO, task, actor, old={"ticket": _ticket_label(ticket)})
    record_ticket_event(
        ticket,
        TicketEvent.TAREA_PROYECTO_DESVINCULADA,
        actor=actor,
        old_value={"codigo": task.codigo},
        context={"vinculo_id": link.id},
    )


def _record(event: ProjectEvent, task: Tarea, actor: User, *, old=None, new=None) -> None:
    record_event(event, project=task.proyecto, task=task, actor=actor, old=old, new=new)


# --- Crear ya vinculado ----------------------------------------------------------------------


def create_task_for_ticket(project: Proyecto, raw: dict, ticket: Ticket, *, actor, **data) -> Tarea:
    """Una tarea nueva que queda vinculada al ticket desde el que se pidió."""
    lock_ticket(ticket)
    task = service.create_task(project, raw, actor=actor, **data)
    link_ticket(task, ticket, actor=actor)

    return task


def create_tasks_from_assets(
    project: Proyecto,
    what: str | None,
    asset_ids: list[int],
    *,
    due: str | None,
    assignee_ids: list[int],
    actor: User,
) -> list[Tarea]:
    """Una tarea por equipo, vinculada a él: «Renovar NB-014 (Dell Latitude 5440)». Quien las
    recibe se entera con un solo aviso."""
    what = " ".join((what or "").split())
    problems = {}

    if not what:
        problems["titulo"] = "Escribe qué hay que hacer con cada equipo."
    elif len(what) > MAX_TASK_TITLE_LENGTH // 2:
        problems["titulo"] = f"Máximo {MAX_TASK_TITLE_LENGTH // 2} caracteres."

    if not asset_ids:
        problems["equipos"] = "Elige al menos un equipo."
    elif len(asset_ids) > MAX_TASKS_FROM_ASSETS:
        problems["equipos"] = f"Elige hasta {MAX_TASKS_FROM_ASSETS} equipos a la vez."

    if problems:
        raise ProjectDataError(problems)

    service.open_project(project)
    assets = db.session.scalars(
        db.select(Activo)
        .where(Activo.id.in_(asset_ids), Activo.activo.is_(True))
        .order_by(func.lower(Activo.codigo))
    ).all()

    if len(assets) != len(set(asset_ids)):
        raise ProjectDataError({"equipos": "Alguno de los equipos ya no está en servicio."})

    tasks = []

    for asset in assets:
        title = f"{what} {_asset_label(asset)}"[:MAX_TASK_TITLE_LENGTH]
        task = service.create_task(
            project,
            {"titulo": title, "fecha_fin": due},
            actor=actor,
            assignee_ids=assignee_ids,
            notify=False,
        )
        link_asset(task, asset.id, actor=actor)
        tasks.append(task)

    for assignment in tasks[0].responsables_vigentes:
        notify_tasks_assigned(tasks, actor, assignment.usuario)

    return tasks
