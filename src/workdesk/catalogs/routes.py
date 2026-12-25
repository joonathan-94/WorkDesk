from flask import abort, flash, redirect, render_template, request, url_for

from ..extensions import db
from ..models import (
    Categoria,
    MotivoEspera,
    Prioridad,
    TipoProyecto,
    TipoTarea,
    Ubicacion,
)
from ..models.tipo_tarea import TASK_ICONS
from ..models.tone import STATE_TONES, TONE_LABELS
from ..models.ubicacion import LOCATION_TYPE_LABELS, LocationType
from ..security import admin_only, current_actor
from ..status_filter import VALID_STATUSES
from ..users.forms import ReasonForm
from . import bp
from .forms import (
    CategoryForm,
    LocationForm,
    PriorityForm,
    ProjectTypeForm,
    TaskTypeForm,
    WaitReasonForm,
)
from .screens import (
    CATEGORIES,
    LOCATIONS,
    PRIORITIES,
    PROJECT_TYPES,
    TASK_TYPES,
    WAIT_REASONS,
    CatalogScreen,
)
from .service import (
    CatalogRuleError,
    DuplicateNameError,
    activate_item,
    create_category,
    create_location,
    create_project_type,
    create_task_type,
    create_wait_reason,
    deactivate_item,
    deactivation_blocker,
    get_item,
    list_categories,
    list_locations,
    list_priorities,
    list_project_types,
    list_task_types,
    list_wait_reasons,
    update_category,
    update_location,
    update_priority,
    update_project_type,
    update_task_type,
    update_wait_reason,
)

LOCATION_TYPE_CHOICES = [
    (location_type.value, LOCATION_TYPE_LABELS[location_type])
    for location_type in LocationType
]


# --- Categorías -------------------------------------------------------


@bp.get("/categories")
@admin_only
def categories_list():
    status = _status_filter()

    return _list_page(CATEGORIES, list_categories(status), status)


@bp.route("/categories/new", methods=["GET", "POST"])
@admin_only
def category_new():
    form = CategoryForm()

    def save():
        category = create_category(
            actor=current_actor(),
            nombre=form.nombre.data,
            descripcion=form.descripcion.data,
            orden=form.orden.data,
        )

        return category.nombre, True

    return _form_page(CATEGORIES, form, item=None, save=save)


@bp.route("/categories/<int:item_id>/edit", methods=["GET", "POST"])
@admin_only
def category_edit(item_id: int):
    category = _get_or_404(Categoria, item_id)

    # En GET rellena el formulario con los datos actuales; en POST manda
    # lo enviado.
    form = CategoryForm(obj=category)

    def save():
        changed = update_category(
            category,
            actor=current_actor(),
            nombre=form.nombre.data,
            descripcion=form.descripcion.data,
            orden=form.orden.data,
        )

        return category.nombre, changed

    return _form_page(CATEGORIES, form, item=category, save=save)


@bp.route("/categories/<int:item_id>/deactivate", methods=["GET", "POST"])
@admin_only
def category_deactivate(item_id: int):
    return _status_page(CATEGORIES, Categoria, item_id, deactivate=True)


@bp.route("/categories/<int:item_id>/activate", methods=["GET", "POST"])
@admin_only
def category_activate(item_id: int):
    return _status_page(CATEGORIES, Categoria, item_id, deactivate=False)


# --- Prioridades ------------------------------------------------------
# No hay alta: son exactamente cuatro (docs/11, UI-019).


@bp.get("/priorities")
@admin_only
def priorities_list():
    status = _status_filter()

    return _list_page(PRIORITIES, list_priorities(status), status)


@bp.route("/priorities/<int:item_id>/edit", methods=["GET", "POST"])
@admin_only
def priority_edit(item_id: int):
    priority = _get_or_404(Prioridad, item_id)
    form = PriorityForm(obj=priority)

    def save():
        changed = update_priority(
            priority,
            actor=current_actor(),
            nombre=form.nombre.data,
            descripcion=form.descripcion.data,
        )

        return priority.nombre, changed

    return _form_page(PRIORITIES, form, item=priority, save=save)


@bp.route("/priorities/<int:item_id>/deactivate", methods=["GET", "POST"])
@admin_only
def priority_deactivate(item_id: int):
    return _status_page(PRIORITIES, Prioridad, item_id, deactivate=True)


@bp.route("/priorities/<int:item_id>/activate", methods=["GET", "POST"])
@admin_only
def priority_activate(item_id: int):
    return _status_page(PRIORITIES, Prioridad, item_id, deactivate=False)


# --- Ubicaciones ------------------------------------------------------


@bp.get("/locations")
@admin_only
def locations_list():
    status = _status_filter()

    return _list_page(LOCATIONS, list_locations(status), status)


@bp.route("/locations/new", methods=["GET", "POST"])
@admin_only
def location_new():
    form = LocationForm()

    def save():
        location = create_location(
            actor=current_actor(),
            nombre=form.nombre.data,
            descripcion=form.descripcion.data,
            tipo=form.tipo.data,
        )

        return location.nombre, True

    return _form_page(LOCATIONS, form, item=None, save=save)


@bp.route("/locations/<int:item_id>/edit", methods=["GET", "POST"])
@admin_only
def location_edit(item_id: int):
    location = _get_or_404(Ubicacion, item_id)
    form = LocationForm(obj=location)

    def save():
        changed = update_location(
            location,
            actor=current_actor(),
            nombre=form.nombre.data,
            descripcion=form.descripcion.data,
            tipo=form.tipo.data,
        )

        return location.nombre, changed

    return _form_page(LOCATIONS, form, item=location, save=save)


@bp.route("/locations/<int:item_id>/deactivate", methods=["GET", "POST"])
@admin_only
def location_deactivate(item_id: int):
    return _status_page(LOCATIONS, Ubicacion, item_id, deactivate=True)


@bp.route("/locations/<int:item_id>/activate", methods=["GET", "POST"])
@admin_only
def location_activate(item_id: int):
    return _status_page(LOCATIONS, Ubicacion, item_id, deactivate=False)


# --- Motivos de espera ------------------------------------------------


@bp.get("/wait-reasons")
@admin_only
def wait_reasons_list():
    status = _status_filter()

    return _list_page(WAIT_REASONS, list_wait_reasons(status), status)


@bp.route("/wait-reasons/new", methods=["GET", "POST"])
@admin_only
def wait_reason_new():
    form = WaitReasonForm()

    def save():
        reason = create_wait_reason(
            actor=current_actor(),
            nombre=form.nombre.data,
            descripcion=form.descripcion.data,
            orden=form.orden.data,
            permite_texto_otro=form.permite_texto_otro.data,
        )

        return reason.nombre, True

    return _form_page(WAIT_REASONS, form, item=None, save=save)


@bp.route("/wait-reasons/<int:item_id>/edit", methods=["GET", "POST"])
@admin_only
def wait_reason_edit(item_id: int):
    reason = _get_or_404(MotivoEspera, item_id)
    form = WaitReasonForm(obj=reason)

    def save():
        changed = update_wait_reason(
            reason,
            actor=current_actor(),
            nombre=form.nombre.data,
            descripcion=form.descripcion.data,
            orden=form.orden.data,
            permite_texto_otro=form.permite_texto_otro.data,
        )

        return reason.nombre, changed

    return _form_page(WAIT_REASONS, form, item=reason, save=save)


@bp.route("/wait-reasons/<int:item_id>/deactivate", methods=["GET", "POST"])
@admin_only
def wait_reason_deactivate(item_id: int):
    return _status_page(WAIT_REASONS, MotivoEspera, item_id, deactivate=True)


@bp.route("/wait-reasons/<int:item_id>/activate", methods=["GET", "POST"])
@admin_only
def wait_reason_activate(item_id: int):
    return _status_page(WAIT_REASONS, MotivoEspera, item_id, deactivate=False)


# --- Tipos de proyecto ------------------------------------------------


@bp.get("/project-types")
@admin_only
def project_types_list():
    status = _status_filter()

    return _list_page(PROJECT_TYPES, list_project_types(status), status)


@bp.route("/project-types/new", methods=["GET", "POST"])
@admin_only
def project_type_new():
    form = ProjectTypeForm()

    def save():
        kind = create_project_type(
            actor=current_actor(),
            nombre=form.nombre.data,
            descripcion=form.descripcion.data,
            orden=form.orden.data,
        )

        return kind.nombre, True

    return _form_page(PROJECT_TYPES, form, item=None, save=save)


@bp.route("/project-types/<int:item_id>/edit", methods=["GET", "POST"])
@admin_only
def project_type_edit(item_id: int):
    kind = _get_or_404(TipoProyecto, item_id)
    form = ProjectTypeForm(obj=kind)

    def save():
        changed = update_project_type(
            kind,
            actor=current_actor(),
            nombre=form.nombre.data,
            descripcion=form.descripcion.data,
            orden=form.orden.data,
        )

        return kind.nombre, changed

    return _form_page(PROJECT_TYPES, form, item=kind, save=save)


@bp.route("/project-types/<int:item_id>/deactivate", methods=["GET", "POST"])
@admin_only
def project_type_deactivate(item_id: int):
    return _status_page(PROJECT_TYPES, TipoProyecto, item_id, deactivate=True)


@bp.route("/project-types/<int:item_id>/activate", methods=["GET", "POST"])
@admin_only
def project_type_activate(item_id: int):
    return _status_page(PROJECT_TYPES, TipoProyecto, item_id, deactivate=False)


# --- Tipos de tarea ---------------------------------------------------


@bp.get("/task-types")
@admin_only
def task_types_list():
    status = _status_filter()

    return _list_page(TASK_TYPES, list_task_types(status), status)


@bp.route("/task-types/new", methods=["GET", "POST"])
@admin_only
def task_type_new():
    form = TaskTypeForm()

    def save():
        kind = create_task_type(
            actor=current_actor(),
            nombre=form.nombre.data,
            descripcion=form.descripcion.data,
            icono=form.icono.data,
            tono=form.tono.data,
            orden=form.orden.data,
        )

        return kind.nombre, True

    return _form_page(TASK_TYPES, form, item=None, save=save)


@bp.route("/task-types/<int:item_id>/edit", methods=["GET", "POST"])
@admin_only
def task_type_edit(item_id: int):
    kind = _get_or_404(TipoTarea, item_id)
    form = TaskTypeForm(obj=kind)

    def save():
        changed = update_task_type(
            kind,
            actor=current_actor(),
            nombre=form.nombre.data,
            descripcion=form.descripcion.data,
            icono=form.icono.data,
            tono=form.tono.data,
            orden=form.orden.data,
        )

        return kind.nombre, changed

    return _form_page(TASK_TYPES, form, item=kind, save=save)


@bp.route("/task-types/<int:item_id>/deactivate", methods=["GET", "POST"])
@admin_only
def task_type_deactivate(item_id: int):
    return _status_page(TASK_TYPES, TipoTarea, item_id, deactivate=True)


@bp.route("/task-types/<int:item_id>/activate", methods=["GET", "POST"])
@admin_only
def task_type_activate(item_id: int):
    return _status_page(TASK_TYPES, TipoTarea, item_id, deactivate=False)


# --- Piezas comunes ---------------------------------------------------


def _list_page(screen: CatalogScreen, items: list, status: str):
    # Qué registros no pueden desactivarse, para no ofrecer esa acción.
    blockers = {
        item.id: deactivation_blocker(item) for item in items if item.activo
    }

    return render_template(
        "catalogs/list.html",
        screen=screen,
        items=items,
        status=status,
        blockers=blockers,
        task_icons=TASK_ICONS,
    )


def _form_page(screen: CatalogScreen, form, *, item, save):
    """Muestra el formulario y, si es válido, ejecuta `save`.

    `save()` devuelve el nombre del registro y si hubo cambios (un alta
    siempre los tiene). `item` es None al crear.
    """
    if form.validate_on_submit():
        try:
            name, changed = save()
            db.session.commit()
        except DuplicateNameError:
            db.session.rollback()
            form.nombre.errors.append(screen.duplicate_message)
        except CatalogRuleError as error:
            db.session.rollback()
            flash(str(error), "error")
        else:
            if item is None:
                flash(screen.created_message.format(name=name), "success")
            elif changed:
                flash(screen.updated_message.format(name=name), "success")
            else:
                flash("No había cambios que guardar.", "warning")

            return redirect(url_for(screen.list_endpoint))

    return render_template(
        "catalogs/form.html",
        screen=screen,
        form=form,
        item=item,
        location_types=LOCATION_TYPE_CHOICES,
        task_icons=TASK_ICONS,
        tones=[(tone.value, TONE_LABELS[tone]) for tone in STATE_TONES],
    )


def _status_page(screen: CatalogScreen, model, item_id: int, *, deactivate):
    """Confirmación y ejecución de desactivar o reactivar un registro."""
    item = _get_or_404(model, item_id)

    # Se comprueba también en GET para no mostrar una confirmación de algo
    # que no se puede hacer.
    if deactivate:
        if not item.activo:
            return _blocked(screen, "Este elemento ya está desactivado.")

        blocker = deactivation_blocker(item)

        if blocker is not None:
            return _blocked(screen, blocker)
    elif item.activo:
        return _blocked(screen, "Este elemento ya está activo.")

    form = ReasonForm()

    if form.validate_on_submit():
        name = item.nombre
        operation = deactivate_item if deactivate else activate_item

        try:
            operation(item, actor=current_actor(), reason=form.motivo.data)
            db.session.commit()
        except CatalogRuleError as error:
            return _blocked(screen, str(error))

        message = (
            screen.deactivated_message
            if deactivate
            else screen.activated_message
        )
        flash(message.format(name=name), "success")

        return redirect(url_for(screen.list_endpoint))

    return render_template(
        "catalogs/status_confirm.html",
        screen=screen,
        item=item,
        form=form,
        deactivating=deactivate,
    )


def _blocked(screen: CatalogScreen, message: str):
    """Una regla impide la acción: avisa y vuelve al listado."""
    db.session.rollback()
    flash(message, "error")

    return redirect(url_for(screen.list_endpoint))


def _status_filter() -> str:
    # Un filtro inválido se ignora en lugar de producir un error.
    status = request.args.get("estado", "")

    return status if status in VALID_STATUSES else ""


def _get_or_404(model, item_id: int):
    item = get_item(model, item_id)

    if item is None:
        abort(404)

    return item
