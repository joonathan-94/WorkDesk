"""Los archivos de un proyecto y de sus tareas (docs/06, RN-197).

Comparten con los tickets la tabla `archivos`, los tipos permitidos y los límites
(`attached_files.py`). Cada archivo es de una tarea (quizás bajo un comentario) o del proyecto.
"""

from collections.abc import Iterable

from sqlalchemy import func, or_
from sqlalchemy.orm import joinedload

from ..attached_files import build_zip, chosen_files, save_uploads
from ..extensions import db
from ..models import Attachment, Comment, ProjectEvent, Proyecto, Tarea, User
from ..projects.base import ProjectRuleError
from ..projects.history import record_event
from .service import open_project, open_task


def _visible():
    """Los activos; los de un comentario eliminado dejan de verse con él."""
    return Attachment.activo.is_(True) & or_(
        Attachment.comentario_id.is_(None),
        db.exists().where(Comment.id == Attachment.comentario_id, Comment.activo.is_(True)),
    )


def _of_project(project: Proyecto):
    return or_(
        Attachment.proyecto_id == project.id,
        Attachment.tarea_id.in_(db.select(Tarea.id).where(Tarea.proyecto_id == project.id)),
    )


def _select(*conditions):
    return (
        db.select(Attachment)
        .where(_visible(), *conditions)
        .options(
            joinedload(Attachment.subido_por),
            joinedload(Attachment.tarea),
            joinedload(Attachment.comentario),
        )
        .order_by(Attachment.fecha_subida.desc(), Attachment.id.desc())
    )


def list_task_files(task: Tarea) -> list[Attachment]:
    return list(db.session.scalars(_select(Attachment.tarea_id == task.id)))


def list_project_files(project: Proyecto) -> list[Attachment]:
    """Los del proyecto y los de todas sus tareas."""
    return list(db.session.scalars(_select(_of_project(project))))


def get_file(project: Proyecto, file_id: int) -> Attachment | None:
    return db.session.scalar(_select(_of_project(project), Attachment.id == file_id))


def project_archive(project: Proyecto):
    return build_zip(
        list_project_files(project), place="este proyecto", error=ProjectRuleError
    )


def add_task_files(
    task: Tarea, uploads: Iterable, *, actor: User, comment: Comment | None = None
) -> list[Attachment]:
    open_task(task)

    return _add(
        task.proyecto,
        uploads,
        actor=actor,
        task=task,
        owner={"tarea_id": task.id, "comentario_id": None if comment is None else comment.id},
        full_message="Una tarea admite hasta {max} archivos y esta ya tiene {current}.",
    )


def add_project_files(project: Proyecto, uploads: Iterable, *, actor: User) -> list[Attachment]:
    open_project(project)

    return _add(
        project,
        uploads,
        actor=actor,
        owner={"proyecto_id": project.id},
        full_message=(
            "Un proyecto admite hasta {max} archivos propios y este ya tiene {current}: agrega "
            "los demás a sus tareas."
        ),
    )


def _add(project, uploads, *, actor, owner: dict, full_message: str, task=None):
    files = chosen_files(uploads)

    if not files:
        return []

    column = Attachment.proyecto_id if task is None else Attachment.tarea_id
    attachments = save_uploads(
        files,
        actor=actor,
        owner=owner,
        already=db.session.scalar(
            db.select(func.count(Attachment.id)).where(
                column == (project.id if task is None else task.id), Attachment.activo.is_(True)
            )
        ),
        full_message=full_message,
        error=ProjectRuleError,
    )

    for attachment in attachments:
        record_event(
            ProjectEvent.ARCHIVO_ADJUNTADO,
            project=project,
            task=task,
            actor=actor,
            new={"archivo": attachment.nombre_original},
            context={"archivo_id": attachment.id},
        )

    return attachments


def delete_file(project: Proyecto, file_id: int, *, actor: User) -> None:
    """Eliminación lógica: deja de mostrarse, pero el registro y el archivo se conservan."""
    open_project(project)
    attachment = db.session.scalar(
        _select(_of_project(project), Attachment.id == file_id).execution_options(
            populate_existing=True
        )
    )

    if attachment is None:
        raise ProjectRuleError("Ese archivo ya no existe.")

    attachment.activo = False
    attachment.fecha_eliminacion = func.now()
    attachment.usuario_eliminacion_id = actor.id
    record_event(
        ProjectEvent.ARCHIVO_ELIMINADO,
        project=project,
        task=attachment.tarea,
        actor=actor,
        old={"archivo": attachment.nombre_original},
        context={"archivo_id": attachment.id},
    )
    db.session.flush()
