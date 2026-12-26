"""Vincular una tarea con tickets y equipos, y crear tareas desde equipos (docs/06, RN-196).

Cuelgan del mismo blueprint que las demás rutas de una tarea.
"""

from flask import abort, flash, redirect, render_template, request, url_for
from flask_login import current_user
from flask_wtf import FlaskForm

from ..assets.lifecycle import CYCLE_FILTERS
from ..assets.queries import AssetFilters, list_assets
from ..extensions import db
from ..models import TareaActivo, TareaTicket
from ..models.tarea import MAX_TASK_TITLE_LENGTH
from ..projects.access import staff_only, visible_project
from ..projects.base import ProjectDataError, ProjectRuleError
from ..query_params import int_arg
from ..security import can_create_task, can_view_ticket, current_actor
from ..tickets.service import get_ticket_by_public_id
from .access import (
    READ_ONLY_MESSAGE,
    confirm_page,
    editable_task,
    run_operation,
    task_url,
)
from .field_routes import bp
from .forms import AssetTasksForm
from .links import (
    MAX_SEARCH_LENGTH,
    MAX_TASKS_FROM_ASSETS,
    create_tasks_from_assets,
    find_tickets_to_link,
    get_link,
    link_asset,
    link_ticket,
    list_asset_links,
    list_ticket_links,
    unlink,
)
from .routes import assignable_people

LINKS = {"tickets": TareaTicket, "assets": TareaActivo}


def _links_url(task) -> str:
    return url_for("tasks.links_page", public_id=task.public_id)


@bp.get("/tasks/<int:public_id>/links")
@staff_only
def links_page(public_id: int):
    task = editable_task(public_id)

    if task.proyecto.solo_lectura:
        flash(READ_ONLY_MESSAGE, "error")

        return redirect(task_url(task))

    query = request.args.get("q", "").strip()[:MAX_SEARCH_LENGTH]
    asset_links = list_asset_links(task)
    linked = {link.activo_id for link in asset_links}

    return render_template(
        "tasks/links.html",
        task=task,
        project=task.proyecto,
        ticket_links=list_ticket_links(task),
        asset_links=asset_links,
        query=query,
        query_max=MAX_SEARCH_LENGTH,
        tickets=find_tickets_to_link(task, query),
        assets=(
            [a for a in list_assets(AssetFilters(text=query)).items if a.id not in linked]
            if query
            else []
        ),
    )


@bp.post("/tasks/<int:public_id>/links/<kind>/add")
@staff_only
def link_add(public_id: int, kind: str):
    task = editable_task(public_id)
    number = int_arg("valor", request.form)

    if kind not in LINKS:
        abort(404)

    if kind == "assets":

        def operation():
            link_asset(task, number or 0, actor=current_actor())

            return "Equipo vinculado a la tarea."

    else:
        ticket = get_ticket_by_public_id(str(number)) if number else None

        if ticket is None or not can_view_ticket(current_user, ticket):
            flash("Ese ticket no existe.", "error")

            return redirect(_links_url(task))

        def operation():
            link_ticket(task, ticket, actor=current_actor())

            return f"Ticket #{number} vinculado a la tarea."

    return run_operation(task, operation, back=_links_url(task))


@bp.route("/tasks/<int:public_id>/links/<kind>/<int:link_id>/remove", methods=["GET", "POST"])
@staff_only
def link_remove(public_id: int, kind: str, link_id: int):
    task = editable_task(public_id)

    if kind not in LINKS:
        abort(404)

    model = LINKS[kind]
    link = get_link(model, link_id, model.tarea_id == task.id)

    if link is None:
        abort(404)

    form = FlaskForm()
    name = (
        f"El ticket #{link.ticket.public_id}"
        if kind == "tickets"
        else f"El equipo {link.activo.codigo}"
    )

    if form.validate_on_submit():
        return run_operation(
            task,
            lambda: unlink(link, actor=current_actor()) or f"{name} ya no está vinculado.",
            back=_links_url(task),
        )

    return confirm_page(
        task,
        form,
        back=_links_url(task),
        heading="Quitar vínculo",
        message=f"{name} dejará de aparecer en la tarea. Ninguno de los dos cambia.",
        button="Quitar vínculo",
        danger=True,
    )


# --- Una tarea por equipo --------------------------------------------------------------------


@bp.route("/projects/<int:public_id>/tasks/from-assets", methods=["GET", "POST"])
@staff_only
def tasks_from_assets(public_id: int):
    """Crea de una vez una tarea por cada equipo elegido, vinculada a él."""
    project = visible_project(public_id)

    if not can_create_task(current_user, project):
        abort(403)

    back = url_for("projects.detail", public_id=public_id)

    if project.solo_lectura:
        flash(READ_ONLY_MESSAGE, "error")

        return redirect(back)

    cycle = request.args.get("ciclo", "")
    filters = AssetFilters(
        text=request.args.get("q", "").strip()[:MAX_SEARCH_LENGTH],
        cycle=cycle if cycle in CYCLE_FILTERS else "",
    )
    found = list_assets(filters, per_page=MAX_TASKS_FROM_ASSETS)
    form = AssetTasksForm()

    if form.validate_on_submit():
        chosen = form.mostrados.data if form.todos.data == "si" else form.equipos.data

        try:
            tasks = create_tasks_from_assets(
                project,
                form.titulo.data,
                chosen,
                due=form.fecha_fin.data,
                assignee_ids=form.responsables.data,
                actor=current_actor(),
            )
            db.session.commit()
        except ProjectDataError as error:
            db.session.rollback()
            form.add_problems(error)
        except ProjectRuleError as error:
            db.session.rollback()
            flash(str(error), "error")

            return redirect(back)
        else:
            flash(
                f"La tarea {tasks[0].codigo} fue creada."
                if len(tasks) == 1
                else f"Se crearon {len(tasks)} tareas, una por equipo.",
                "success",
            )

            return redirect(url_for("projects.list_page", public_id=public_id))

    return render_template(
        "tasks/from_assets.html",
        project=project,
        form=form,
        filters=filters,
        cycles=CYCLE_FILTERS,
        assets=found.items,
        total=found.total,
        people=assignable_people(project),
        max_title=MAX_TASK_TITLE_LENGTH // 2,
        query_max=MAX_SEARCH_LENGTH,
        back=back,
    )
