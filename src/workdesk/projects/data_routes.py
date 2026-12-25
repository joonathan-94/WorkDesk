"""Las etiquetas y los campos personalizados de un proyecto, en su configuración."""

from flask import abort, request

from ..cleaning import parse_int
from ..models import FieldType
from ..models.campo import (
    FIELD_TYPE_LABELS,
    MAX_FIELD_NAME_LENGTH,
    MAX_OPTION_NAME_LENGTH,
)
from ..models.etiqueta import MAX_LABEL_NAME_LENGTH
from ..security import current_actor
from . import bp
from .access import managed_project, staff_only
from .fields import (
    add_field,
    archive_field,
    move_field,
    restore_field,
    tasks_per_field,
    update_field,
)
from .forms import CustomFieldForm, LabelForm, RowForm
from .labels import (
    add_label,
    archive_label,
    restore_label,
    tasks_per_label,
    update_label,
)
from .routes import confirm_page
from .settings_routes import SETTINGS, item_page, run_setting, tone_choices

OPTION_PREFIX = "opcion-"

# --- Etiquetas ------------------------------------------------------------------------------


@bp.route("/<int:public_id>/labels/new", methods=["GET", "POST"])
@staff_only
def label_new(public_id: int):
    project = managed_project(public_id)
    form = LabelForm()

    if not form.is_submitted():
        form.tono.data = "blue"

    return _label_page(
        project,
        form,
        None,
        lambda: add_label(project, form.raw(), actor=current_actor()),
        "La etiqueta fue creada.",
    )


@bp.route("/<int:public_id>/labels/<int:label_id>/edit", methods=["GET", "POST"])
@staff_only
def label_edit(public_id: int, label_id: int):
    project = managed_project(public_id)
    label = _item_or_404(project.etiquetas, label_id)
    form = LabelForm(obj=label)

    return _label_page(
        project,
        form,
        label,
        lambda: update_label(project, label, form.raw(), actor=current_actor()),
        "La etiqueta se actualizó.",
    )


def _label_page(project, form: LabelForm, label, save, success: str):
    return item_page(
        project,
        form,
        save,
        success,
        "projects/label_form.html",
        anchor="etiquetas",
        label=label,
        tones=tone_choices(),
        max_name=MAX_LABEL_NAME_LENGTH,
    )


@bp.route("/<int:public_id>/labels/<int:label_id>/archive", methods=["GET", "POST"])
@staff_only
def label_archive(public_id: int, label_id: int):
    project = managed_project(public_id)
    label = _item_or_404(project.etiquetas, label_id)

    return _archive_page(
        project,
        "Archivar etiqueta",
        f"«{label.nombre}» deja de verse en las tareas y de ofrecerse."
        + _used_by(tasks_per_label(project).get(label_id, 0))
        + " Al restaurarla, vuelve a estar donde estaba.",
        lambda reason: archive_label(project, label, actor=current_actor(), reason=reason),
        f"La etiqueta «{label.nombre}» quedó archivada.",
    )


@bp.post("/<int:public_id>/labels/<int:label_id>/restore")
@staff_only
def label_restore(public_id: int, label_id: int):
    project = managed_project(public_id)
    label = _item_or_404(project.etiquetas, label_id)
    RowForm().validate()

    def operation():
        restore_label(project, label, actor=current_actor())

        return f"La etiqueta «{label.nombre}» volvió a estar en uso."

    return run_setting(public_id, operation, anchor="etiquetas")


# --- Campos personalizados ------------------------------------------------------------------


@bp.route("/<int:public_id>/fields/new", methods=["GET", "POST"])
@staff_only
def field_new(public_id: int):
    project = managed_project(public_id)
    form = CustomFieldForm()

    return _field_page(
        project,
        form,
        None,
        lambda: add_field(
            project,
            form.nombre.data,
            form.tipo.data,
            form.nuevas.data,
            actor=current_actor(),
        ),
        "El campo fue creado.",
    )


@bp.route("/<int:public_id>/fields/<int:field_id>/edit", methods=["GET", "POST"])
@staff_only
def field_edit(public_id: int, field_id: int):
    project = managed_project(public_id)
    field = _item_or_404(project.campos, field_id)
    form = CustomFieldForm(obj=field)

    return _field_page(
        project,
        form,
        field,
        lambda: update_field(
            project,
            field,
            form.nombre.data,
            _renamed_options(),
            form.nuevas.data,
            actor=current_actor(),
        ),
        "El campo se actualizó.",
    )


def _renamed_options() -> dict[int, str]:
    """El texto que llegó para cada opción, por su id."""
    return {
        number: text
        for name, text in request.form.items()
        if name.startswith(OPTION_PREFIX)
        and (number := parse_int(name.removeprefix(OPTION_PREFIX)))
    }


def _field_page(project, form: CustomFieldForm, field, save, success: str):
    texts = _renamed_options()
    is_list = field is not None and field.tipo == FieldType.LISTA

    return item_page(
        project,
        form,
        save,
        success,
        "projects/field_form.html",
        anchor="campos",
        field=field,
        types=[(code.value, label) for code, label in FIELD_TYPE_LABELS.items()],
        # Si el formulario vuelve con un error, lo que se había escrito.
        options=[
            (f"{OPTION_PREFIX}{option.id}", texts.get(option.id, option.nombre))
            for option in (field.opciones_vigentes if is_list else ())
        ],
        is_list=is_list,
        max_name=MAX_FIELD_NAME_LENGTH,
        max_option=MAX_OPTION_NAME_LENGTH,
    )


@bp.post("/<int:public_id>/fields/<int:field_id>/move")
@staff_only
def field_move(public_id: int, field_id: int):
    project = managed_project(public_id)
    field = _item_or_404(project.campos, field_id)
    form = RowForm()
    form.validate()

    def operation():
        move_field(project, field, up=form.valor.data == "arriba", actor=current_actor())

    return run_setting(public_id, operation, anchor="campos")


@bp.route("/<int:public_id>/fields/<int:field_id>/archive", methods=["GET", "POST"])
@staff_only
def field_archive(public_id: int, field_id: int):
    project = managed_project(public_id)
    field = _item_or_404(project.campos, field_id)

    return _archive_page(
        project,
        "Archivar campo",
        f"«{field.nombre}» deja de verse en las tareas y en la Tabla."
        + _used_by(tasks_per_field(project).get(field_id, 0))
        + " Sus valores se conservan y vuelven al restaurarlo.",
        lambda reason: archive_field(project, field, actor=current_actor(), reason=reason),
        f"El campo «{field.nombre}» quedó archivado.",
    )


@bp.post("/<int:public_id>/fields/<int:field_id>/restore")
@staff_only
def field_restore(public_id: int, field_id: int):
    project = managed_project(public_id)
    field = _item_or_404(project.campos, field_id)
    RowForm().validate()

    def operation():
        restore_field(project, field, actor=current_actor())

        return f"El campo «{field.nombre}» volvió a estar en uso."

    return run_setting(public_id, operation, anchor="campos")


# --- Piezas comunes -------------------------------------------------------------------------


def _item_or_404(items, item_id: int):
    for item in items:
        if item.id == item_id:
            return item

    abort(404)


def _used_by(tasks: int) -> str:
    if not tasks:
        return ""

    return " Lo tiene una tarea." if tasks == 1 else f" Lo tienen {tasks} tareas."


def _archive_page(project, heading: str, message: str, operation, success: str):
    return confirm_page(
        project,
        heading=heading,
        message=message,
        button="Archivar",
        operation=operation,
        success=success,
        back=SETTINGS,
    )
