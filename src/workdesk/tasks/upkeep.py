"""Lo que un proyecto hace con sus tareas cuando cambian sus personas o sus estados.

`projects` lo usa al quitar a una persona, al cambiar su rol, al desactivar un estado y al
completar el proyecto. Quien llama ya bloqueó el proyecto. Nada hace commit.
"""

from collections.abc import Iterable

from sqlalchemy import func, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import joinedload

from ..database import closing_time
from ..extensions import db
from ..models import (
    EstadoTareaProyecto,
    ProjectEvent,
    Proyecto,
    Tarea,
    TareaObservador,
    TareaResponsable,
    User,
)
from ..models.tarea import FINISHED_CATEGORIES
from ..notifications.events import notify_tasks_assigned
from ..projects.history import record_event

_FINISHED = [category.value for category in FINISHED_CATEGORIES]


def person_name(user: User) -> str:
    return f"{user.nombre} {user.apellido}"


# --- Personas --------------------------------------------------------------------------------


def _open_assignments(user: User):
    """Las asignaciones vigentes de `user` en tareas sin terminar."""
    return (
        db.select(TareaResponsable)
        .join(TareaResponsable.tarea)
        .join(EstadoTareaProyecto, EstadoTareaProyecto.id == Tarea.estado_id)
        .where(
            TareaResponsable.usuario_id == user.id,
            TareaResponsable.fecha_desasignacion.is_(None),
            EstadoTareaProyecto.categoria.not_in(_FINISHED),
        )
        .options(joinedload(TareaResponsable.tarea).joinedload(Tarea.proyecto))
        .order_by(TareaResponsable.tarea_id)
    )


def unfinished_tasks_of(project: Proyecto, user: User) -> list[Tarea]:
    """Las tareas del proyecto que `user` tiene asignadas y sin terminar."""
    statement = _open_assignments(user).where(Tarea.proyecto_id == project.id)

    return [assignment.tarea for assignment in db.session.scalars(statement)]


def hand_over(project: Proyecto, user: User, to: User, *, actor: User) -> None:
    """Pasa a `to` las tareas sin terminar de `user` y le avisa una sola vez."""
    tasks = unfinished_tasks_of(project, user)
    received = []

    for task in tasks:
        added = to.id not in {a.usuario_id for a in task.responsables_vigentes}
        close_assignments(task, [user.id], actor=actor)

        if added:
            open_assignments(task, [to.id], actor=actor)
            received.append(task)

        _record_people(task, added=[to] if added else [], removed=[user], actor=actor)

    notify_tasks_assigned(received, actor, to)


def release_tasks(user: User, *, actor: User) -> None:
    """Quita a `user` de sus tareas sin terminar de todos los proyectos (dejó de ser del
    personal). Quedan sin responsable, a la vista de quien gestiona cada proyecto."""
    for assignment in db.session.scalars(_open_assignments(user)).all():
        close_assignments(assignment.tarea, [user.id], actor=actor)
        _record_people(assignment.tarea, added=[], removed=[user], actor=actor)


def open_assignments(
    task: Tarea, user_ids: Iterable[int], *, actor: User, following: bool = True
) -> None:
    """Asigna la tarea a esas personas, que además empiezan a seguirla."""
    for user_id in user_ids:
        db.session.add(
            TareaResponsable(
                tarea_id=task.id, usuario_id=user_id, asignado_por_usuario_id=actor.id
            )
        )

        if following:
            follow(task, user_id)

    db.session.flush()
    db.session.expire(task, ["responsables_vigentes"])


def close_assignments(task: Tarea, user_ids: Iterable[int], *, actor: User) -> None:
    db.session.execute(
        update(TareaResponsable)
        .where(
            TareaResponsable.tarea_id == task.id,
            TareaResponsable.usuario_id.in_(list(user_ids)),
            TareaResponsable.fecha_desasignacion.is_(None),
        )
        .values(
            fecha_desasignacion=closing_time(TareaResponsable.fecha_asignacion),
            desasignado_por_usuario_id=actor.id,
        )
        .execution_options(synchronize_session=False)
    )
    db.session.expire(task, ["responsables_vigentes"])


def follow(task: Tarea, user_id: int) -> None:
    db.session.execute(
        insert(TareaObservador)
        .values(tarea_id=task.id, usuario_id=user_id)
        .on_conflict_do_nothing()
    )


def _record_people(task: Tarea, *, added: list[User], removed: list[User], actor: User) -> None:
    task.version += 1
    task.mark_modified(actor)
    record_event(
        ProjectEvent.TAREA_RESPONSABLES_CAMBIADOS,
        project=task.proyecto,
        task=task,
        actor=actor,
        old={"quitados": [person_name(user) for user in removed]} if removed else None,
        new={"agregados": [person_name(user) for user in added]} if added else None,
    )


# --- Estados ---------------------------------------------------------------------------------


def tasks_per_state(project: Proyecto) -> dict[int, int]:
    """Cuántas tareas tiene cada estado, por id. Un estado sin tareas no aparece."""
    return dict(
        db.session.execute(
            db.select(Tarea.estado_id, func.count(Tarea.id))
            .where(Tarea.proyecto_id == project.id)
            .group_by(Tarea.estado_id)
        ).all()
    )


def move_tasks(
    project: Proyecto, state: EstadoTareaProyecto, target: EstadoTareaProyecto, *, actor: User
) -> int:
    """Pasa todas las tareas de un estado a otro de la misma categoría: para el avance, las
    fechas y los avisos no cambia nada."""
    tasks = db.session.scalars(
        db.select(Tarea).where(Tarea.proyecto_id == project.id, Tarea.estado_id == state.id)
    ).all()

    for task in tasks:
        task.estado_id = target.id
        task.version += 1
        task.mark_modified(actor)
        record_event(
            ProjectEvent.TAREA_ESTADO_CAMBIADO,
            project=project,
            task=task,
            actor=actor,
            old={"estado": state.nombre},
            new={"estado": target.nombre},
        )

    db.session.flush()

    return len(tasks)


# --- El proyecto -----------------------------------------------------------------------------


def count_unfinished(project: Proyecto) -> int:
    return db.session.scalar(
        db.select(func.count(Tarea.id))
        .join(EstadoTareaProyecto, EstadoTareaProyecto.id == Tarea.estado_id)
        .where(
            Tarea.proyecto_id == project.id,
            EstadoTareaProyecto.categoria.not_in(_FINISHED),
        )
    )
