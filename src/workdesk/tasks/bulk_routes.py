"""Cambiar varias tareas a la vez y saber si hay algo nuevo (docs/06, RN-200 y RN-201).

Cuelgan del mismo blueprint que las demás rutas de una tarea.
"""

from flask import abort, flash, jsonify, redirect, render_template, request, url_for

from ..cleaning import parse_int
from ..extensions import db
from ..projects.access import return_url, staff_only, visible_project
from ..projects.base import ProjectRuleError
from ..projects.labels import active_labels
from ..projects.queries import latest_event_id
from ..projects.states import active_states
from ..security import current_actor
from .access import READ_ONLY_MESSAGE, visible_task
from .bulk import ADD, BULK_FIELDS, REMOVE, REPLACE, BulkResult, change_tasks
from .changes import FIELDS
from .forms import BulkForm
from .link_routes import bp
from .queries import list_priorities
from .routes import assignable_people

# Cuántos códigos se nombran al decir qué no cambió, y cuántos motivos.
NAMED_TASKS = 5
SHOWN_REASONS = 3


@bp.route("/projects/<int:public_id>/tasks/bulk/<field>", methods=["GET", "POST"])
@staff_only
def change_many(public_id: int, field: str):
    """Elige el valor nuevo y lo pone en las tareas marcadas (`tarea=<número>-<versión>`)."""
    project = visible_project(public_id)

    if field not in BULK_FIELDS:
        abort(404)

    back = return_url(project) or url_for("projects.list_page", public_id=public_id)

    if project.solo_lectura:
        flash(READ_ONLY_MESSAGE, "error")

        return redirect(back)

    marked = _marked(request.form if request.method == "POST" else request.args)
    form = BulkForm()

    if request.method == "GET" and marked:
        return render_template(
            "tasks/bulk.html",
            project=project,
            form=form,
            field=field,
            label=FIELDS[field],
            marked=[f"{number}-{version or ''}" for number, version in marked.items()],
            back=back,
            states=active_states(project) if field == "status" else (),
            priorities=list_priorities(None) if field == "priority" else (),
            people=assignable_people(project) if field == "assignees" else (),
            labels=active_labels(project) if field == "labels" else (),
        )

    # El token CSRF ya se comprobó; los valores los valida el servicio.
    form.validate()
    value = {
        "status": form.valor.data,
        "priority": form.prioridad_id.data,
        "assignees": form.responsables.data,
        "labels": form.etiquetas.data,
    }[field]
    mode = form.modo.data if form.modo.data in (ADD, REMOVE) else REPLACE

    try:
        result = change_tasks(project, marked, field, value, actor=current_actor(), mode=mode)
        db.session.commit()
    except ProjectRuleError as error:
        db.session.rollback()
        flash(str(error), "error")
    else:
        _tell(result, field)

    return redirect(back)


def _marked(source) -> dict[int, int | None]:
    """El número de cada tarea marcada y la versión que se veía."""
    found = {}

    for text in source.getlist("tarea"):
        number, _dash, version = text.partition("-")

        if parse_int(number):
            found[parse_int(number)] = parse_int(version)

    return found


def _tell(result: BulkResult, field: str) -> None:
    changed = len(result.changed)

    if changed:
        what = FIELDS[field].lower()
        verb = "1 tarea cambió" if changed == 1 else f"{changed} tareas cambiaron"

        if field == "status":
            state = result.changed[0].estado.nombre
            verb = "1 tarea pasó" if changed == 1 else f"{changed} tareas pasaron"
            flash(f"{verb} a «{state}».", "success")
        else:
            flash(f"{verb} de {what}.", "success")
    elif not result.skipped:
        flash("No había nada que cambiar: ya estaban así.", "warning")

    if result.warning:
        flash(result.warning, "warning")

    for reason, codes in list(result.skipped.items())[:SHOWN_REASONS]:
        shown = ", ".join(codes[:NAMED_TASKS])
        rest = len(codes) - NAMED_TASKS
        flash(
            f"Sin cambiar: {shown}{f' y {rest} más' if rest > 0 else ''}. {reason}.", "warning"
        )

    hidden = sum(len(codes) for codes in list(result.skipped.values())[SHOWN_REASONS:])

    if hidden:
        flash(f"Tampoco cambiaron otras {hidden}, por otros motivos.", "warning")


# --- Novedades -------------------------------------------------------------------------------


@bp.get("/projects/<int:public_id>/news")
@staff_only
def project_news(public_id: int):
    """El último cambio del proyecto. Lo consulta `projects/news.js`; no cuenta como actividad de
    la persona (`auth/session.py`)."""
    return _latest(latest_event_id(visible_project(public_id)))


@bp.get("/tasks/<int:public_id>/news")
@staff_only
def task_news(public_id: int):
    task = visible_task(public_id)

    return _latest(latest_event_id(task.proyecto, task))


def _latest(event_id: int):
    response = jsonify(latest=event_id)
    response.headers["Cache-Control"] = "no-store"

    return response
