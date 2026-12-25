"""Lo que comparten las rutas de una tarea: cuál es, con qué permiso y a dónde se vuelve.

Quien no ve el proyecto recibe un 404; quien lo ve y no puede cambiar la tarea, un 403.
"""

from flask import abort, flash, redirect, render_template, url_for
from flask_login import current_user

from ..extensions import db
from ..projects.access import return_url
from ..projects.base import ProjectRuleError
from ..security import can_edit_task, can_view_project
from .queries import get_task

READ_ONLY_MESSAGE = (
    "El proyecto está terminado o archivado: sus tareas se pueden consultar, pero no cambiar."
)


def visible_task(public_id: int):
    task = get_task(public_id)

    if task is None or not can_view_project(current_user, task.proyecto):
        abort(404)

    return task


def editable_task(public_id: int):
    task = visible_task(public_id)

    if not can_edit_task(current_user, task):
        abort(403)

    return task


def task_url(task, anchor: str | None = None) -> str:
    return url_for("tasks.detail", public_id=task.public_id, _anchor=anchor)


def back_url(task, anchor: str | None = None) -> str:
    """A dónde se vuelve después de una acción: a la vista desde la que se pidió o, si no, a la
    página de la tarea."""
    return return_url(task.proyecto) or task_url(task, anchor)


def run_operation(task, operation, *, anchor: str | None = None, back: str | None = None):
    """Ejecuta una acción y vuelve a `back`, a la vista de la que se pidió o a la tarea."""
    try:
        message = operation()
        db.session.commit()
    except ProjectRuleError as error:
        db.session.rollback()
        flash(str(error), "error")
    else:
        if message:
            flash(message, "success")

    return redirect(back or back_url(task, anchor))


def confirm_page(task, form, *, anchor: str | None = None, back: str | None = None, **texts):
    return render_template(
        "projects/confirm.html",
        project=task.proyecto,
        task=task,
        form=form,
        back=back or back_url(task, anchor),
        **texts,
    )
