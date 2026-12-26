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
from ..security import can_edit_task, current_actor
from . import service
from .access import (
    READ_ONLY_MESSAGE,
    back_url,
    editable_task,
    run_operation,
    visible_task,
)
from .changes import FIELDS, change_field, undo_change
from .custom import custom_field, raw_custom, shown_custom
from .forms import FieldForm, with_custom_fields
from .queries import list_priorities, list_task_types
from .routes import assignable_people, bp, custom_inputs
from .upkeep import person_name

# Dónde se guarda el último cambio, para poder deshacerlo. La sesión va firmada: nadie puede
# escribir ahí otra cosa.
UNDO_KEY = "deshacer"

# Los campos del formulario que lleva cada dato.
_FIELD_INPUTS = {
    "title": ("titulo",),
    "status": ("valor",),
    "assignees": ("responsables",),
    "dates": ("fecha_inicio", "fecha_fin"),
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

    blocker = None

    if field == "progress":
        blocker = service.progress_blocker(task, with_subtasks=service.has_subtasks(task))
    elif field == "dates":
        blocker = service.dates_blocker(task)

    if blocker is not None:
        flash(blocker, "error")

        return redirect(back_url(task))

    form_class = with_custom_fields(FieldForm, [custom] if custom else [])

    if request.method == "POST":
        form = form_class()
        # El token CSRF ya se comprobó; los valores los valida el servicio.
        form.validate()

        try:
            change = change_field(
                task,
                field,
                {name: form[name].data for name in _FIELD_INPUTS.get(field, (field,))},
                actor=current_actor(),
                version=form.version.data,
            )
            db.session.commit()
        except ProjectDataError as error:
            db.session.rollback()
            form.add_problems(error)
        except ProjectRuleError as error:
            db.session.rollback()
            flash(str(error), "error")

            return redirect(back_url(task))
        else:
            if change.undo is not None:
                session[UNDO_KEY] = change.undo
                flash(_change_message(task, field, custom), "undo")

            if change.warning:
                flash(change.warning, "warning")

            return redirect(back_url(task))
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

    if field == "dates":
        return f"{code} cambió de fecha."

    if field == "priority":
        level = task.prioridad

        return f"{code} quedó " + (
            "sin prioridad." if level is None else f"con prioridad {level.nombre}."
        )

    return f"{code} quedó en {task.avance} %."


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
    if last["campo"] != "assignees" and not can_edit_task(current_user, task):
        abort(403)

    return run_operation(
        task,
        lambda: undo_change(task, last, actor=current_actor())
        or f"Se deshizo el cambio de {task.codigo}.",
    )
