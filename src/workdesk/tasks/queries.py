"""Lecturas de las tareas."""

from datetime import date, timedelta

from sqlalchemy import and_, false, func, or_
from sqlalchemy.orm import contains_eager, joinedload, selectinload

from ..extensions import db
from ..models import (
    CampoPersonalizado,
    EstadoTareaProyecto,
    Prioridad,
    Proyecto,
    ProyectoMiembro,
    Tarea,
    TareaObservador,
    TareaResponsable,
    Ticket,
    TipoTarea,
    User,
    ValorCampo,
)
from ..models.tarea import FINISHED_CATEGORIES
from ..models.tipo_tarea import MILESTONE_CODE
from ..projects.queries import (
    editable_project_condition,
    managed_projects_condition,
    visible_projects_condition,
)
from ..security import can_use_projects
from .custom import CUSTOM_OPTIONS

# Lo que muestra una fila de tarea sin lanzar una consulta más por cada una.
ROW_OPTIONS = (
    joinedload(Tarea.estado),
    joinedload(Tarea.tipo),
    selectinload(Tarea.responsables_vigentes).joinedload(TareaResponsable.usuario),
)


def get_task(public_id: int) -> Tarea | None:
    """Una tarea de un proyecto, con él y con lo que deciden sus permisos. No los comprueba."""
    project = joinedload(Tarea.proyecto)

    return db.session.scalar(
        db.select(Tarea)
        .where(Tarea.public_id == public_id, Tarea.proyecto_id.is_not(None))
        .options(
            *ROW_OPTIONS,
            joinedload(Tarea.prioridad),
            joinedload(Tarea.creador),
            joinedload(Tarea.padre).joinedload(Tarea.padre),
            selectinload(Tarea.pasos),
            *CUSTOM_OPTIONS,
            project.joinedload(Proyecto.grupo),
            project.selectinload(Proyecto.miembros_vigentes).joinedload(ProyectoMiembro.usuario),
            project.selectinload(Proyecto.estados_tarea),
            project.selectinload(Proyecto.campos).selectinload(CampoPersonalizado.opciones),
        )
    )


def ticket_number_of(task_public_id: int) -> int | None:
    """El número del ticket de una tarea de ticket, que no tiene página propia."""
    return db.session.scalar(
        db.select(Ticket.public_id)
        .join(Tarea, Tarea.ticket_id == Ticket.id)
        .where(Tarea.public_id == task_public_id, Tarea.activo.is_(True))
    )


def list_subtasks(task: Tarea) -> list[Tarea]:
    return _rows(Tarea.proyecto_id == task.proyecto_id, Tarea.tarea_padre_id == task.id)


def top_level_tasks(project: Proyecto) -> list[Tarea]:
    return _rows(Tarea.proyecto_id == project.id, Tarea.tarea_padre_id.is_(None))


def _rows(*conditions) -> list[Tarea]:
    return list(
        db.session.scalars(
            db.select(Tarea)
            .where(*conditions)
            .options(*ROW_OPTIONS)
            .order_by(Tarea.posicion, Tarea.id)
        )
    )


def tasks_needing_attention(project: Proyecto, today: date) -> list[Tarea]:
    """Las tareas sin terminar que están bloqueadas, vencen hoy o ya vencieron."""
    return list(
        db.session.scalars(
            db.select(Tarea)
            .join(EstadoTareaProyecto, EstadoTareaProyecto.id == Tarea.estado_id)
            .where(
                Tarea.proyecto_id == project.id,
                EstadoTareaProyecto.categoria.not_in([c.value for c in FINISHED_CATEGORIES]),
                or_(Tarea.motivo_bloqueo.is_not(None), Tarea.fecha_fin <= today),
            )
            .options(*ROW_OPTIONS)
            .order_by(Tarea.fecha_fin.asc().nulls_last(), Tarea.id)
        )
    )


def is_following(user: User, task: Tarea) -> bool:
    return db.session.get(TareaObservador, (task.id, user.id)) is not None


def followers(task: Tarea) -> list[User]:
    return list(
        db.session.scalars(
            db.select(User)
            .join(TareaObservador, TareaObservador.usuario_id == User.id)
            .where(TareaObservador.tarea_id == task.id, User.activo.is_(True))
            .options(joinedload(User.rol))
            .order_by(User.id)
        )
    )


def followed_by_person(tasks: list[Tarea]) -> dict[User, list[Tarea]]:
    """Cuáles de esas tareas sigue cada persona activa."""
    by_id = {task.id: task for task in tasks}
    found: dict[User, list[Tarea]] = {}

    for task_id, person in db.session.execute(
        db.select(TareaObservador.tarea_id, User)
        .join(User, User.id == TareaObservador.usuario_id)
        .where(TareaObservador.tarea_id.in_(by_id), User.activo.is_(True))
        .options(joinedload(User.rol))
        .order_by(User.id, TareaObservador.tarea_id)
    ):
        found.setdefault(person, []).append(by_id[task_id])

    return found


def editable_tasks_condition(user):
    """Las tareas que `user` puede cambiar: el equivalente de `can_edit_task`. Necesita la unión
    con `Proyecto`."""
    if not can_use_projects(user):
        return false()

    return or_(
        managed_projects_condition(user),
        and_(
            visible_projects_condition(user),
            db.exists().where(
                ProyectoMiembro.proyecto_id == Tarea.proyecto_id,
                ProyectoMiembro.usuario_id == user.id,
                ProyectoMiembro.fecha_fin.is_(None),
            ),
            or_(Tarea.usuario_creacion_id == user.id, assigned_to(user)),
        ),
    )


def assigned_to(user):
    return (
        db.exists()
        .where(
            TareaResponsable.tarea_id == Tarea.id,
            TareaResponsable.usuario_id == user.id,
            TareaResponsable.fecha_desasignacion.is_(None),
        )
        .correlate(Tarea)
    )


def upcoming_milestones(user, today: date, *, days: int, count: int) -> list[Tarea]:
    """Los próximos hitos sin cumplir de los proyectos que ve esa persona."""
    return list(
        db.session.scalars(
            db.select(Tarea)
            .join(Proyecto, Proyecto.id == Tarea.proyecto_id)
            .join(EstadoTareaProyecto, EstadoTareaProyecto.id == Tarea.estado_id)
            .join(TipoTarea, TipoTarea.id == Tarea.tipo_id)
            .where(
                TipoTarea.codigo == MILESTONE_CODE,
                Tarea.fecha_fin.between(today, today + timedelta(days=days)),
                EstadoTareaProyecto.categoria.not_in([c.value for c in FINISHED_CATEGORIES]),
                editable_project_condition(),
                visible_projects_condition(user),
            )
            .options(contains_eager(Tarea.proyecto))
            .order_by(Tarea.fecha_fin, Tarea.id)
            .limit(count)
        )
    )


def people_in_fields(field_ids: list[int]) -> dict[int, list[User]]:
    """Quiénes están en esos campos de persona, por el id de cada campo."""
    found: dict[int, list[User]] = {}

    for field_id, user in db.session.execute(
        db.select(ValorCampo.campo_id, User)
        .join(User, User.id == ValorCampo.valor_usuario_id)
        .where(ValorCampo.campo_id.in_(field_ids))
        .distinct()
        .order_by(ValorCampo.campo_id, User.nombre, User.apellido, User.id)
    ):
        found.setdefault(field_id, []).append(user)

    return found


# --- Opciones de los formularios -------------------------------------------------------------


def _choices(model, current_id: int | None, *order):
    """Lo activo de un catálogo, y lo que la tarea ya tiene aunque se haya desactivado."""
    condition = model.activo.is_(True)

    if current_id is not None:
        condition = or_(condition, model.id == current_id)

    return list(db.session.scalars(db.select(model).where(condition).order_by(*order)))


def list_task_types(current_id: int | None = None) -> list[TipoTarea]:
    return _choices(
        TipoTarea, current_id, TipoTarea.orden.asc().nulls_last(), func.lower(TipoTarea.nombre)
    )


def list_priorities(current_id: int | None = None) -> list[Prioridad]:
    return _choices(Prioridad, current_id, Prioridad.nivel)
