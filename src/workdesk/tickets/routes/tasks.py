"""Las tareas de un ticket (docs/06, RN-195) y sus vínculos con tareas de proyectos (RN-196).

Solo para el personal y con el módulo de proyectos encendido.
"""

from flask import abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from flask_wtf import FlaskForm

from ...extensions import db
from ...models import TareaTicket
from ...models.tarea import MAX_TASK_TITLE_LENGTH
from ...projects.access import require_module_on, return_url
from ...projects.base import ProjectDataError, ProjectRuleError, full_name
from ...projects.queries import list_staff, projects_for_new_tasks
from ...query_params import int_arg
from ...security import can_edit_task, can_manage_ticket_tasks, current_actor
from ...tasks.links import (
    MAX_SEARCH_LENGTH,
    find_tasks_to_link,
    get_link,
    link_ticket,
    tasks_of_ticket,
    unlink,
)
from ...tasks.queries import get_task
from .. import bp
from ..forms import TicketTaskForm
from ..service import TicketRuleError
from ..tasks import add_task, edit_task, get_ticket_task, remove_task, set_done
from .common import visible_ticket_or_404


def _staff_ticket(public_id: str):
    ticket = visible_ticket_or_404(public_id)

    if not can_manage_ticket_tasks(current_user):
        abort(403)

    require_module_on()

    return ticket


def _ticket_url(ticket, anchor: str = "tareas") -> str:
    return url_for("tickets.detail", public_id=ticket.public_id, _anchor=anchor)


def _run(operation, success: str | None, back: str):
    try:
        operation()
        db.session.commit()
    except (TicketRuleError, ProjectRuleError) as error:
        db.session.rollback()
        flash(str(error), "error")
    else:
        if success:
            flash(success, "success")

    return redirect(back)


# --- Las tareas del ticket -------------------------------------------------------------------


@bp.route("/<public_id>/tasks/new", methods=["GET", "POST"])
@login_required
def new_ticket_task(public_id: str):
    ticket = _staff_ticket(public_id)

    return _task_form(
        ticket,
        TicketTaskForm(),
        lambda form: add_task(
            ticket, form.raw(), assignee_id=form.responsable.data, actor=current_actor()
        ),
        "Tarea agregada.",
    )


@bp.route("/<public_id>/tasks/<int:task_number>/edit", methods=["GET", "POST"])
@login_required
def edit_ticket_task(public_id: str, task_number: int):
    ticket = _staff_ticket(public_id)
    task = _task_or_404(ticket, task_number)
    assigned = next((a.usuario for a in task.responsables_vigentes), None)

    return _task_form(
        ticket,
        TicketTaskForm(obj=task, responsable=None if assigned is None else assigned.id),
        lambda form: edit_task(
            ticket,
            task_number,
            form.raw(),
            assignee_id=form.responsable.data,
            actor=current_actor(),
            expected_version=form.version.data,
        ),
        "La tarea se actualizó.",
        task=task,
        assigned=assigned,
    )


def _task_form(ticket, form, save, message: str, *, task=None, assigned=None):
    if form.validate_on_submit():
        try:
            save(form)
            db.session.commit()
        except ProjectDataError as error:
            db.session.rollback()
            form.add_problems(error)
        except TicketRuleError as error:
            db.session.rollback()
            flash(str(error), "error")

            return redirect(_ticket_url(ticket))
        else:
            flash(message, "success")

            return redirect(_ticket_url(ticket))

    people = [(person.id, full_name(person)) for person in list_staff()]

    if assigned is not None and all(assigned.id != value for value, _name in people):
        # Guardar no debe quitársela sin querer.
        people.append((assigned.id, f"{full_name(assigned)} (cuenta inactiva)"))

    return render_template(
        "tickets/task_form.html",
        ticket=ticket,
        task=task,
        form=form,
        people=people,
        max_title=MAX_TASK_TITLE_LENGTH,
        back=_ticket_url(ticket),
    )


def _task_or_404(ticket, task_number: int):
    task = get_ticket_task(ticket, task_number)

    if task is None:
        abort(404)

    return task


@bp.post("/<public_id>/tasks/<int:task_number>/done")
@login_required
def finish_ticket_task(public_id: str, task_number: int):
    """`valor=si` la marca como hecha y cualquier otro la deja pendiente."""
    ticket = _staff_ticket(public_id)
    task = _task_or_404(ticket, task_number)
    done = request.form.get("valor") == "si"
    mine = return_url(None)

    return _run(
        lambda: set_done(ticket, task_number, done, actor=current_actor()),
        f"{task.codigo} quedó {'hecha' if done else 'pendiente'}." if mine else None,
        mine or _ticket_url(ticket),
    )


@bp.route("/<public_id>/tasks/<int:task_number>/remove", methods=["GET", "POST"])
@login_required
def remove_ticket_task(public_id: str, task_number: int):
    ticket = _staff_ticket(public_id)
    task = _task_or_404(ticket, task_number)
    form = FlaskForm()

    if form.validate_on_submit():
        return _run(
            lambda: remove_task(ticket, task_number, actor=current_actor()),
            "Tarea quitada del ticket.",
            _ticket_url(ticket),
        )

    return render_template(
        "tickets/task_confirm.html",
        ticket=ticket,
        form=form,
        heading="Quitar tarea",
        message=f"«{task.titulo}» dejará de mostrarse en el ticket. Queda en su historial.",
        button="Quitar tarea",
        back=_ticket_url(ticket),
    )


# --- Sus tareas de proyecto ------------------------------------------------------------------


def _links_url(ticket) -> str:
    return url_for("tickets.project_tasks_page", public_id=ticket.public_id)


@bp.get("/<public_id>/project-tasks")
@login_required
def project_tasks_page(public_id: str):
    ticket = _staff_ticket(public_id)
    query = request.args.get("q", "").strip()[:MAX_SEARCH_LENGTH]

    return render_template(
        "tickets/project_tasks.html",
        ticket=ticket,
        rows=[
            {
                "link": link,
                "can_unlink": can_edit_task(current_user, link.tarea)
                and not link.tarea.proyecto.solo_lectura,
            }
            for link in tasks_of_ticket(ticket, current_user)
        ],
        query=query,
        query_max=MAX_SEARCH_LENGTH,
        results=find_tasks_to_link(ticket, current_user, query),
        projects=projects_for_new_tasks(current_user),
    )


@bp.post("/<public_id>/project-tasks/add")
@login_required
def add_ticket_project_task(public_id: str):
    ticket = _staff_ticket(public_id)
    number = int_arg("tarea", request.form)
    task = get_task(number) if number else None

    # Una tarea que no puede cambiar se responde igual que una que no existe.
    if task is None or not can_edit_task(current_user, task):
        flash("Esa tarea no existe o no la puedes cambiar.", "error")

        return redirect(_links_url(ticket))

    return _run(
        lambda: link_ticket(task, ticket, actor=current_actor()),
        f"Ticket vinculado a {task.codigo}.",
        _links_url(ticket),
    )


@bp.get("/<public_id>/project-tasks/new")
@login_required
def new_ticket_project_task(public_id: str):
    """Lleva a «Nueva tarea» del proyecto elegido, que la dejará vinculada a este ticket."""
    ticket = _staff_ticket(public_id)
    project = int_arg("proyecto")

    if project is None:
        flash("Elige el proyecto de la tarea.", "error")

        return redirect(_links_url(ticket))

    return redirect(url_for("tasks.new_task", public_id=project, ticket=ticket.public_id))


@bp.route("/<public_id>/project-tasks/<int:link_id>/remove", methods=["GET", "POST"])
@login_required
def remove_ticket_project_task(public_id: str, link_id: int):
    ticket = _staff_ticket(public_id)
    link = get_link(TareaTicket, link_id, TareaTicket.ticket_id == ticket.id)

    if link is None or not can_edit_task(current_user, link.tarea):
        abort(404)

    form = FlaskForm()

    if form.validate_on_submit():
        return _run(
            lambda: unlink(link, actor=current_actor()), "Vínculo quitado.", _links_url(ticket)
        )

    return render_template(
        "tickets/task_confirm.html",
        ticket=ticket,
        form=form,
        heading="Quitar vínculo",
        message=(
            f"{link.tarea.codigo} «{link.tarea.titulo}» dejará de aparecer en este ticket. "
            "Ninguno de los dos cambia."
        ),
        button="Quitar vínculo",
        back=_links_url(ticket),
    )
