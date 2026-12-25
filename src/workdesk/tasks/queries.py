"""Lecturas de las tareas."""

from datetime import date

from sqlalchemy import func, or_
from sqlalchemy.orm import joinedload, selectinload

from ..extensions import db
from ..models import (
    EstadoTareaProyecto,
    Prioridad,
    Proyecto,
    ProyectoMiembro,
    Tarea,
    TareaObservador,
    TareaResponsable,
    TipoTarea,
    User,
)
from ..models.tarea import FINISHED_CATEGORIES

# Lo que muestra una fila de tarea sin lanzar una consulta más por cada una.
ROW_OPTIONS = (
    joinedload(Tarea.estado),
    joinedload(Tarea.tipo),
    selectinload(Tarea.responsables_vigentes).joinedload(TareaResponsable.usuario),
)


def get_task(public_id: int) -> Tarea | None:
    """Una tarea con su proyecto y con lo que deciden sus permisos. No los comprueba."""
    project = joinedload(Tarea.proyecto)

    return db.session.scalar(
        db.select(Tarea)
        .where(Tarea.public_id == public_id)
        .options(
            *ROW_OPTIONS,
            joinedload(Tarea.prioridad),
            joinedload(Tarea.creador),
            joinedload(Tarea.padre).joinedload(Tarea.padre),
            selectinload(Tarea.pasos),
            project.joinedload(Proyecto.grupo),
            project.selectinload(Proyecto.miembros_vigentes).joinedload(ProyectoMiembro.usuario),
            project.selectinload(Proyecto.estados_tarea),
        )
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
