"""Cambiar un solo dato de una tarea y deshacerlo (docs/06, RN-198).

Cuelgan del mismo blueprint que las demás rutas de una tarea.
"""

from flask import abort, flash, redirect, render_template, request, session
from flask_login import current_user

from ..extensions import db
from ..formatting import format_number
from ..models.tarea import MAX_TASK_TITLE_LENGTH
from ..projects.access import staff_only
from ..projects.base import ProjectDataError, ProjectRuleError
from ..projects.labels import active_labels
from ..projects.states import active_states
from ..security import can_edit_task, can_manage_project, current_actor
from . import service
from .access import (
    READ_ONLY_MESSAGE,
    back_url,
    editable_task,
    run_operation,
    visible_task,
)
from .changes import DEPENDENCY, FIELDS, change_field, undo_change
from .custom import custom_field, raw_custom, shown_custom
from .forms import FieldForm, with_custom_fields
from .queries import list_priorities, list_task_types
from .routes import assignable_people, bp, custom_inputs
from .scheduling import Applied, ShiftsToConfirm, with_shifts
from .shift_page import UNDO_KEY, confirmed, moved_text, shifts_page
from .upkeep import person_name

# Los campos del formulario que lleva cada dato.
_FIELD_INPUTS = {
    "title": ("titulo",),
    "status": ("valor",),
    "assignees": ("responsables",),
    "dates": ("fecha_inicio", "fecha_fin", "fecha_fija"),
    "priority": ("prioridad_id",),
    "progress": ("valor",),
    "labels": ("etiquetas",),
    "type": ("tipo_id",),
    "estimate": ("estimacion",),
}


@bp.route("/tasks/<int:public_id>/fields/<field>", methods=["GET", "POST"])
@staff_only
def change_task_field(public_id: int, field: str):
    """Cambia un solo dato: uno de `FIELDS` o un campo personalizado («custom-12»). La página es
    pequeña; con JavaScript se abre junto al dato."""
    task = editable_task(public_id)
    custom = custom_field(task.proyecto, field)

    if field not in FIELDS and custom is None:
        abort(404)

    if task.proyecto.solo_lectura:
        flash(READ_ONLY_MESSAGE, "error")

        return redirect(back_url(task))

    blocker = _blocker(task, field)

    if blocker is not None:
        flash(blocker, "error")

        return redirect(back_url(task))

    form_class = with_custom_fields(FieldForm, [custom] if custom else [])

    if request.method == "POST":
        form = form_class()
        # El token CSRF ya se comprobó; los valores los valida el servicio.
        form.validate()

        if (done := _save(task, field, custom, form)) is not None:
            return done
    else:
        form = form_class(
            obj=task,
            valor=task.avance,
            responsables=[assignment.usuario_id for assignment in task.responsables_vigentes],
            **({field: raw_custom(task, custom)} if custom else {}),
        )
        form.etiquetas.data = [label.id for label in task.etiquetas]
        form.estimacion.data = (
            "" if task.estimacion is None else format_number(task.estimacion)
        )

    return render_template(
        "tasks/field.html",
        task=task,
        project=task.proyecto,
        form=form,
        field=field,
        custom=custom,
        label=custom.nombre if custom else FIELDS[field],
        back=back_url(task),
        states=active_states(task.proyecto) if field == "status" else (),
        priorities=list_priorities(task.prioridad_id) if field == "priority" else (),
        people=assignable_people(task.proyecto, task) if field == "assignees" else (),
        labels=active_labels(task.proyecto) if field == "labels" else (),
        types=list_task_types(task.tipo_id) if field == "type" else (),
        max_title=MAX_TASK_TITLE_LENGTH,
        **custom_inputs([custom] if custom else [], task),
    )


def _blocker(task, field: str) -> str | None:
    """Por qué ese dato no se escribe a mano, o None si se puede."""
    if field == "progress":
        return service.progress_blocker(task, with_subtasks=service.has_subtasks(task))

    return service.dates_blocker(task) if field == "dates" else None


def _save(task, field: str, custom, form: FieldForm):
    """Guarda el dato. None si hay que volver a mostrar el formulario con lo que está mal."""

    def operation():
        return change_field(
            task,
            field,
            {name: form[name].data for name in _FIELD_INPUTS.get(field, (field,))},
            actor=current_actor(),
            version=form.version.data,
        )

    try:
        if field == "dates":
            applied = with_shifts(
                task, operation, actor=current_actor(), confirmed=confirmed()
            )
        else:
            applied = Applied(operation())

        db.session.commit()
    except ShiftsToConfirm as asked:
        db.session.rollback()

        return shifts_page(task, asked, back=back_url(task))
    except ProjectDataError as error:
        db.session.rollback()
        form.add_problems(error)
    except ProjectRuleError as error:
        db.session.rollback()
        flash(str(error), "error")

        return redirect(back_url(task))
    else:
        change = applied.result

        if change:
            session[UNDO_KEY] = {**change.undo, "movidas": applied.events}
            message = (
                _dates_message(task, change.undo["antes"])
                if field == "dates"
                else _change_message(task, field, custom)
            )
            flash(message + moved_text(applied.moved), "undo")

        if warning := change.warning or applied.warning:
            flash(warning, "warning")

        return redirect(back_url(task))

    return None


def _change_message(task, field: str, custom=None) -> str:
    code = task.codigo

    if custom is not None:
        value = shown_custom(task, custom)

        return f"{code}: «{custom.nombre}» " + (
            "quedó sin valor." if value is None else f"ahora es {value}."
        )

    if field in ("labels", "type", "estimate"):
        return f"{code} cambió de {FIELDS[field].lower()}."

    if field == "title":
        return f"{code} ahora se llama «{task.titulo}»."

    if field == "status":
        return f"{code} pasó a «{task.estado.nombre}»."

    if field == "assignees":
        names = [person_name(a.usuario) for a in task.responsables_vigentes]

        return f"{code} quedó a cargo de {' y '.join(names)}." if names else (
            f"{code} quedó sin responsable."
        )

    if field == "priority":
        level = task.prioridad

        return f"{code} quedó " + (
            "sin prioridad." if level is None else f"con prioridad {level.nombre}."
        )

    return f"{code} quedó en {task.avance} %."


def _dates_message(task, before: dict) -> str:
    now = (str(task.fecha_inicio or ""), str(task.fecha_fin or ""))

    if now != (before["fecha_inicio"], before["fecha_fin"]):
        return f"{task.codigo} cambió de fecha."

    return f"{task.codigo} " + (
        "quedó con fecha fija." if task.fecha_fija else "ya no tiene fecha fija."
    )


@bp.post("/tasks/<int:public_id>/undo")
@staff_only
def undo(public_id: int):
    """Deshace el último cambio que hizo la persona, si es el del aviso que pulsó y nadie cambió
    la tarea después."""
    task = visible_task(public_id)
    last = session.pop(UNDO_KEY, None)

    if (
        last is None
        or last["tarea"] != public_id
        or str(last["version"]) != request.form.get("version")
    ):
        flash("Ese cambio ya no se puede deshacer.", "warning")

        return redirect(back_url(task))

    # Quien se quitó de la tarea puede haber perdido el permiso con ese mismo cambio.
    if last["campo"] != "assignees" and not (
        can_manage_project(current_user, task.proyecto)
        if last["campo"] == DEPENDENCY
        else can_edit_task(current_user, task)
    ):
        abort(403)

    return run_operation(
        task,
        lambda: undo_change(task, last, actor=current_actor())
        or f"Se deshizo el cambio de {task.codigo}.",
    )
