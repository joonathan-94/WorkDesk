"""Los comentarios de una tarea (docs/06, RN-197).

Son los mismos `comentarios` de los tickets, con las mismas reglas: siempre internos, con
eliminación lógica y con el texto anterior guardado en el historial, que nunca lo muestra. Quién
puede editar o eliminar lo deciden `can_edit_comment` y `can_delete_comment`.
"""

from sqlalchemy import func
from sqlalchemy.orm import joinedload

from ..cleaning import clean_long_text
from ..extensions import db
from ..models import Comment, CommentType, ProjectEvent, Tarea, User
from ..models.comment import MAX_COMMENT_LENGTH
from ..notifications.events import notify_task_comment, notify_task_mention
from ..projects.base import ProjectRuleError
from ..projects.history import record_event
from .mentions import mentioned_people, save_mentions
from .queries import followers
from .service import open_task


def list_comments(task: Tarea) -> list[Comment]:
    return list(
        db.session.scalars(
            db.select(Comment)
            .where(Comment.tarea_id == task.id, Comment.activo.is_(True))
            .options(joinedload(Comment.autor).joinedload(User.rol))
            .order_by(Comment.fecha_creacion, Comment.id)
        )
    )


def get_comment(task: Tarea, comment_id: int) -> Comment | None:
    return db.session.scalar(
        db.select(Comment)
        .where(
            Comment.id == comment_id, Comment.tarea_id == task.id, Comment.activo.is_(True)
        )
        .options(joinedload(Comment.autor))
    )


def add_comment(task: Tarea, content: str | None, *, actor: User) -> Comment:
    content = _clean(content)
    open_task(task)
    comment = Comment(
        tarea_id=task.id,
        autor_usuario_id=actor.id,
        tipo=CommentType.INTERNO.value,
        contenido=content,
    )
    db.session.add(comment)
    db.session.flush()
    _record(ProjectEvent.COMENTARIO_AGREGADO, task, comment, actor)
    mentioned = save_mentions(comment, mentioned_people(content, task.proyecto))
    notify_task_mention(task, actor, mentioned)
    # A quien se nombró ya le llegó el aviso de la mención.
    named = {user.id for user in mentioned}
    notify_task_comment(task, actor, [u for u in followers(task) if u.id not in named])

    return comment


def edit_comment(task: Tarea, comment_id: int, content: str | None, *, actor: User) -> bool:
    """Cambia el texto. `False` si es el mismo. Solo avisa a quienes se suman a las menciones."""
    content = _clean(content)
    open_task(task)
    comment = _current(task, comment_id)

    if comment.contenido == content:
        return False

    old = comment.contenido
    comment.contenido = content
    comment.editado = True
    comment.fecha_modificacion = func.now()
    comment.usuario_modificacion_id = actor.id
    db.session.flush()
    _record(
        ProjectEvent.COMENTARIO_EDITADO,
        task,
        comment,
        actor,
        old={"contenido": old},
        new={"contenido": content},
    )
    notify_task_mention(
        task, actor, save_mentions(comment, mentioned_people(content, task.proyecto))
    )

    return True


def delete_comment(task: Tarea, comment_id: int, *, actor: User) -> None:
    open_task(task)
    comment = _current(task, comment_id)
    comment.activo = False
    comment.fecha_eliminacion = func.now()
    comment.usuario_eliminacion_id = actor.id
    db.session.flush()
    _record(
        ProjectEvent.COMENTARIO_ELIMINADO,
        task,
        comment,
        actor,
        old={"contenido": comment.contenido},
    )


def _clean(content: str | None) -> str:
    return clean_long_text(
        content, ProjectRuleError, what="el comentario", maximum=MAX_COMMENT_LENGTH
    )


def _current(task: Tarea, comment_id: int) -> Comment:
    """El comentario, releído con el proyecto ya bloqueado."""
    comment = db.session.scalar(
        db.select(Comment)
        .where(Comment.id == comment_id, Comment.tarea_id == task.id)
        .execution_options(populate_existing=True)
    )

    if comment is None or not comment.activo:
        raise ProjectRuleError("Ese comentario ya no existe.")

    return comment


def _record(event, task, comment, actor, *, old=None, new=None) -> None:
    record_event(
        event,
        project=task.proyecto,
        task=task,
        actor=actor,
        old=old,
        new=new,
        context={"comentario_id": comment.id},
    )
