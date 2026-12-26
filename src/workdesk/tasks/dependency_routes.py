"""Las dependencias de una tarea (docs/06, RN-203). Las gestiona quien gestiona el proyecto.

Cuelgan del mismo blueprint que las demás rutas de una tarea.
"""

from flask import abort, flash, redirect, render_template
from flask_login import current_user
from flask_wtf import FlaskForm

from ..models.dependencia import MAX_WAIT_DAYS, MIN_WAIT_DAYS
from ..projects.access import staff_only
from ..projects.base import ProjectRuleError
from ..security import can_manage_project, current_actor
from .access import (
    READ_ONLY_MESSAGE,
    confirm_page,
    run_operation,
    task_url,
    visible_task,
)
from .bulk_routes import bp
from .dependencies import CHOICES, get_dependency, told
from .dependency_changes import (
    MATCHES,
    add_dependency,
    clean_terms,
    find_tasks,
    remove_dependency,
    update_dependency,
)
from .forms import DependencyForm

ANCHOR = "dependencias"


def _managed_task(public_id: int):
    task = visible_task(public_id)

    if not can_manage_project(current_user, task.proyecto):
        abort(403)

    return task


def _back(task) -> str:
    return task_url(task, ANCHOR)


def _stop(task, message: str):
    flash(message, "error")

    return redirect(_back(task))


@bp.post("/tasks/<int:public_id>/dependencies/add")
@staff_only
def dependency_add(public_id: int):
    """La otra tarea llega escrita: su código o parte de su título. Si coincide con varias, se
    pregunta cuál."""
    task = _managed_task(public_id)
    form = DependencyForm()
    form.validate()

    try:
        clean_terms(form.tipo.data, form.dias.data)
    except ProjectRuleError as error:
        return _stop(task, str(error))

    found = find_tasks(task, form.otra.data)

    if not found:
        return _stop(
            task,
            "Escribe el código o parte del título de la otra tarea."
            if not (form.otra.data or "").strip()
            else f"Ninguna tarea del proyecto coincide con «{form.otra.data.strip()[:100]}».",
        )

    if len(found) > 1 and not task.proyecto.solo_lectura:
        return render_template(
            "tasks/dependency_choose.html",
            task=task,
            project=task.proyecto,
            form=form,
            choices=dict(CHOICES),
            found=found,
            more=len(found) == MATCHES,
            back=_back(task),
        )

    def operation():
        add_dependency(task, found[0], form.tipo.data, form.dias.data, actor=current_actor())

        return f"{task.codigo} ahora depende de {found[0].codigo}."

    return run_operation(task, operation, back=_back(task))


def _dependency_or_404(task, dependency_id: int):
    dependency = get_dependency(task, dependency_id)

    if dependency is None:
        abort(404)

    return dependency


@bp.route(
    "/tasks/<int:public_id>/dependencies/<int:dependency_id>/edit", methods=["GET", "POST"]
)
@staff_only
def dependency_edit(public_id: int, dependency_id: int):
    task = _managed_task(public_id)
    dependency = _dependency_or_404(task, dependency_id)

    if task.proyecto.solo_lectura:
        return _stop(task, READ_ONLY_MESSAGE)

    form = DependencyForm(tipo=dependency.tipo, dias=str(dependency.dias_espera))

    if form.validate_on_submit():

        def operation():
            changed = update_dependency(
                dependency, form.tipo.data, form.dias.data, actor=current_actor()
            )

            return "La dependencia se actualizó." if changed else None

        return run_operation(task, operation, back=_back(task))

    return render_template(
        "tasks/dependency_edit.html",
        task=task,
        project=task.proyecto,
        dependency=dependency,
        form=form,
        choices=CHOICES,
        min_days=MIN_WAIT_DAYS,
        max_days=MAX_WAIT_DAYS,
        back=_back(task),
    )


@bp.route(
    "/tasks/<int:public_id>/dependencies/<int:dependency_id>/remove", methods=["GET", "POST"]
)
@staff_only
def dependency_remove(public_id: int, dependency_id: int):
    task = _managed_task(public_id)
    dependency = _dependency_or_404(task, dependency_id)
    form = FlaskForm()

    if form.validate_on_submit():
        return run_operation(
            task,
            lambda: remove_dependency(dependency, actor=current_actor())
            or "La dependencia se quitó.",
            back=_back(task),
        )

    waiting = dependency.sucesora
    text = told(dependency.tipo, dependency.dias_espera, dependency.predecesora)

    return confirm_page(
        task,
        form,
        back=_back(task),
        heading="Quitar dependencia",
        message=f"{waiting.codigo} {waiting.titulo}: «{text}». Las fechas no cambian.",
        button="Quitar dependencia",
        danger=True,
    )
