from flask import abort, flash, redirect, render_template, request, url_for
from flask_login import current_user

from .. import settings
from ..cleaning import parse_int
from ..configuration import value_of
from ..extensions import db
from ..formatting import local_day
from ..imports.views import import_page, template_response
from ..models.activo import (
    ASSET_CONDITION_LABELS,
    ASSET_TYPE_LABELS,
    AssetCondition,
)
from ..query_params import choice_arg, page_arg
from ..security import (
    STAFF_ROLES,
    RoleCode,
    can_retire_assets,
    current_actor,
    roles_required,
)
from ..sla.periods import current_time
from ..status_filter import STATUS_ACTIVE, VALID_STATUSES
from ..tasks.links import tasks_of_asset
from ..users.forms import ReasonForm
from . import bp
from .forms import AssetForm, AssignForm
from .importer import ASSET_IMPORT, build_context
from .lifecycle import CYCLE_FILTERS, cycles_of, list_asset_tickets
from .queries import (
    ASSIGNMENT_FILTERS,
    AssetFilters,
    get_asset,
    list_assets,
    list_locations,
    list_people,
)
from .service import (
    assign_asset,
    create_asset,
    restore_asset,
    retire_asset,
    return_asset,
    update_asset,
)
from .validation import AssetDataError, AssetRuleError

staff_only = roles_required(*STAFF_ROLES)
supervision_only = roles_required(RoleCode.SUPERVISOR, RoleCode.ADMINISTRADOR)

# «Todos» en el filtro de vigencia: el listado empieza por los que están en servicio.
ALL_STATUSES = "todos"


# --- Listado y ficha ------------------------------------------------------------------------


@bp.get("")
@staff_only
def list_assets_page():
    locations = list_locations()
    filters = _read_filters(locations)
    today = local_day(current_time())
    pagination = list_assets(filters, page_arg(), today=today)

    return render_template(
        "assets/list.html",
        pagination=pagination,
        cycles=cycles_of(pagination.items, today),
        cycle_options=CYCLE_FILTERS,
        filters=filters,
        filtered=filters != AssetFilters(),
        types=ASSET_TYPE_LABELS,
        conditions=ASSET_CONDITION_LABELS,
        location_options=[(location.id, location.nombre) for location in locations],
    )


def _read_filters(locations) -> AssetFilters:
    """Los filtros de la URL; un valor que no corresponde se ignora."""

    def option(name: str, valid) -> str:
        value = request.args.get(name, "")

        return value if value in valid else ""

    return AssetFilters(
        text=request.args.get("q", "").strip(),
        kind=option("tipo", ASSET_TYPE_LABELS),
        condition=option("condicion", ASSET_CONDITION_LABELS),
        assignment=option("asignacion", ASSIGNMENT_FILTERS),
        location_id=choice_arg("ubicacion", locations),
        cycle=option("ciclo", CYCLE_FILTERS),
        status=option("estado", VALID_STATUSES | {ALL_STATUSES}) or STATUS_ACTIVE,
    )


@bp.get("/<int:asset_id>")
@staff_only
def detail(asset_id: int):
    asset = _asset_or_404(asset_id)
    can_assign = asset.activo and asset.estado == AssetCondition.OPERATIVO
    current = asset.asignacion_vigente
    today = local_day(current_time())

    return render_template(
        "assets/detail.html",
        asset=asset,
        cycle=cycles_of([asset], today)[asset.id],
        tickets=list_asset_tickets(asset, page_arg()),
        task_links=(
            tasks_of_asset(asset, current_user) if value_of(settings.PROJECTS_ENABLED) else []
        ),
        current=current,
        can_retire=can_retire_assets(current_user),
        assign_form=(
            AssignForm(formdata=None, asignacion=current.id if current else "")
            if can_assign
            else None
        ),
        # Solo hacen falta las personas si se va a mostrar el formulario.
        people=_people_choices(current) if can_assign else [],
    )


# --- Alta y edición -------------------------------------------------------------------------


@bp.route("/new", methods=["GET", "POST"])
@staff_only
def new_asset():
    form = AssetForm()

    if request.method == "GET":
        form.estado.data = AssetCondition.OPERATIVO.value

    if form.validate_on_submit():
        try:
            asset = create_asset(form.raw(), actor=current_actor())
            db.session.commit()
        except AssetDataError as error:
            db.session.rollback()
            form.add_problems(error)
        else:
            flash(f"El activo «{asset.codigo}» fue creado.", "success")

            return redirect(url_for("assets.detail", asset_id=asset.id))

    return _form_page(form)


@bp.route("/<int:asset_id>/edit", methods=["GET", "POST"])
@staff_only
def edit_asset(asset_id: int):
    asset = _asset_or_404(asset_id)
    form = AssetForm(obj=asset)

    if not asset.activo:
        flash("Este activo está dado de baja: primero hay que reactivarlo.", "error")

        return redirect(url_for("assets.detail", asset_id=asset.id))

    if form.validate_on_submit():
        try:
            changed = update_asset(
                asset, form.raw(), actor=current_actor(), expected_version=form.version.data
            )
            db.session.commit()
        except AssetDataError as error:
            db.session.rollback()
            form.add_problems(error)
        except AssetRuleError as error:
            db.session.rollback()
            flash(str(error), "error")

            return redirect(url_for("assets.detail", asset_id=asset_id))
        else:
            if changed:
                flash(f"El activo «{asset.codigo}» se actualizó.", "success")
            else:
                flash("No había cambios que guardar.", "warning")

            return redirect(url_for("assets.detail", asset_id=asset.id))

    return _form_page(form, asset)


def _form_page(form: AssetForm, asset=None):
    return render_template(
        "assets/form.html",
        form=form,
        asset=asset,
        types=[(kind.value, label) for kind, label in ASSET_TYPE_LABELS.items()],
        conditions=[(c.value, label) for c, label in ASSET_CONDITION_LABELS.items()],
        # El valor enviado es un texto: se compara como texto para marcar la opción.
        locations=[
            (str(location.id), location.nombre + ("" if location.activo else " (inactiva)"))
            for location in list_locations(asset)
        ],
    )


# --- Importar desde un CSV (EVO-48) ---------------------------------------------------------


@bp.route("/import", methods=["GET", "POST"])
@staff_only
def import_assets():
    def done(outcome, _context):
        total = len(outcome.created)
        flash("Se importó 1 activo." if total == 1 else f"Se importaron {total} activos.", "success")

        return redirect(url_for("assets.list_assets_page"))

    return import_page(
        ASSET_IMPORT,
        crumbs=[("Activos", url_for("assets.list_assets_page")), ("Importar", None)],
        template_url=url_for("assets.import_assets_template"),
        dry_context=build_context,
        real_context=build_context,
        done=done,
    )


@bp.get("/import/template")
@staff_only
def import_assets_template():
    return template_response(ASSET_IMPORT)


# --- Asignación -----------------------------------------------------------------------------


@bp.post("/<int:asset_id>/assign")
@staff_only
def assign(asset_id: int):
    asset = _asset_or_404(asset_id)
    form = AssignForm()

    # El token CSRF ya se comprobó; la persona la valida el servicio.
    form.validate()

    try:
        assignment = assign_asset(
            asset,
            form.usuario.data,
            actor=current_actor(),
            seen_assignment_id=parse_int(form.asignacion.data),
        )
        db.session.commit()
    except AssetRuleError as error:
        db.session.rollback()
        flash(str(error), "error")
    else:
        flash(f"El activo quedó asignado a {_full_name(assignment.usuario)}.", "success")

    return redirect(url_for("assets.detail", asset_id=asset_id))


@bp.route("/<int:asset_id>/return", methods=["GET", "POST"])
@staff_only
def give_back(asset_id: int):
    asset = _asset_or_404(asset_id)
    current = asset.asignacion_vigente

    if current is None:
        flash("Este activo no está asignado a nadie.", "error")

        return redirect(url_for("assets.detail", asset_id=asset.id))

    # En el envío manda lo que mostraba la confirmación, no lo que haya ahora.
    seen = parse_int(request.form.get("asignacion")) if request.method == "POST" else current.id

    return _confirm_page(
        asset,
        heading="Registrar devolución",
        message=(
            f"{_full_name(current.usuario)} deja de tener este activo, que queda disponible. "
            "La asignación se conserva en el historial."
        ),
        button="Registrar devolución",
        operation=lambda reason: return_asset(
            asset, actor=current_actor(), seen_assignment_id=seen, reason=reason
        ),
        success="Se registró la devolución: el activo está disponible.",
        assignment_id=seen,
    )


# --- Baja -----------------------------------------------------------------------------------


@bp.route("/<int:asset_id>/retire", methods=["GET", "POST"])
@supervision_only
def retire(asset_id: int):
    asset = _asset_or_404(asset_id)

    if not asset.activo:
        flash("Este activo ya está dado de baja.", "error")

        return redirect(url_for("assets.detail", asset_id=asset.id))

    current = asset.asignacion_vigente
    message = (
        "El activo sale del inventario en uso, pero no se borra: conserva su ficha y su "
        "historial, y se puede reactivar."
    )

    if current is not None:
        message += f" Ahora lo tiene {_full_name(current.usuario)}: su asignación se cierra."

    return _confirm_page(
        asset,
        heading="Dar de baja",
        message=message,
        button="Dar de baja",
        danger=True,
        operation=lambda reason: retire_asset(asset, actor=current_actor(), reason=reason),
        success=f"El activo «{asset.codigo}» se dio de baja.",
    )


@bp.route("/<int:asset_id>/restore", methods=["GET", "POST"])
@supervision_only
def restore(asset_id: int):
    asset = _asset_or_404(asset_id)

    if asset.activo:
        flash("Este activo ya está en servicio.", "error")

        return redirect(url_for("assets.detail", asset_id=asset.id))

    return _confirm_page(
        asset,
        heading="Reactivar activo",
        message="El activo vuelve al inventario en uso y queda disponible para asignarlo.",
        button="Reactivar",
        operation=lambda reason: restore_asset(asset, actor=current_actor(), reason=reason),
        success=f"El activo «{asset.codigo}» volvió a estar en servicio.",
    )


# --- Piezas comunes -------------------------------------------------------------------------


def _confirm_page(
    asset, *, heading, message, button, operation, success, danger=False, assignment_id=None
):
    """Confirmación con motivo opcional y ejecución de la acción."""
    form = ReasonForm()
    asset_id = asset.id

    if form.validate_on_submit():
        try:
            operation(form.motivo.data)
            db.session.commit()
        except AssetRuleError as error:
            db.session.rollback()
            flash(str(error), "error")
        else:
            flash(success, "success")

        return redirect(url_for("assets.detail", asset_id=asset_id))

    return render_template(
        "assets/confirm.html",
        asset=asset,
        form=form,
        heading=heading,
        message=message,
        button=button,
        danger=danger,
        assignment_id=assignment_id,
    )


def _asset_or_404(asset_id: int):
    asset = get_asset(asset_id)

    if asset is None:
        abort(404)

    return asset


def _people_choices(current) -> list[tuple[int, str]]:
    """Las personas activas, salvo quien ya tiene el activo."""
    holder = current.usuario_id if current is not None else None

    return [
        (person.id, f"{person.apellido}, {person.nombre} ({person.username})")
        for person in list_people()
        if person.id != holder
    ]


def _full_name(user) -> str:
    return f"{user.nombre} {user.apellido}"
