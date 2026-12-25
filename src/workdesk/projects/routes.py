from flask import abort, flash, redirect, render_template, request, url_for
from flask_login import current_user

from ..extensions import db
from ..formatting import local_day
from ..models import ProjectMethod, ProjectVisibility
from ..models.proyecto import (
    FINISHED_PROJECT_STATES,
    MAX_PROJECT_GOAL_LENGTH,
    MAX_PROJECT_NAME_LENGTH,
    PROJECT_METHOD_LABELS,
    PROJECT_STATE_LABELS,
    PROJECT_VISIBILITY_LABELS,
)
from ..query_params import choice_arg, page_arg
from ..security import (
    RoleCode,
    can_create_task,
    can_delete_projects,
    can_lead_team_projects,
    can_manage_project,
    can_view_project,
    current_actor,
    has_any_role,
    roles_required,
)
from ..sla.periods import current_time
from ..tasks.links import linked_to_project
from ..tasks.mine import pending_tasks
from ..tasks.progress import progress_of, project_progress
from ..tasks.queries import (
    tasks_needing_attention,
    top_level_tasks,
    upcoming_milestones,
)
from ..tasks.upkeep import count_unfinished
from . import bp, queries
from .access import managed_project, staff_only, visible_project
from .base import ProjectDataError, ProjectRuleError, full_name
from .forms import ActionForm, ProjectForm, RowForm
from .history import has_content, recent_events, shown_event
from .queries import DEFAULT_VIEW, VIEWS, ProjectFilters
from .service import (
    ACTIONS,
    HAS_CONTENT_MESSAGE,
    available_actions,
    change_state,
    create_project,
    delete_project,
    set_archived,
    set_favorite,
    update_project,
)

# Cuántos eventos muestra «Actividad reciente».
RECENT_EVENTS = 6
# Lo que muestran los bloques de la portada.
HOME_TASKS = 3
HOME_MILESTONES = 4
MILESTONE_DAYS = 30

# --- Portada y resumen ----------------------------------------------------------------------


@bp.get("")
@staff_only
def index():
    types = queries.list_types()
    leads = queries.list_leads(current_user)
    filters = _read_filters(types, leads)
    today = local_day(current_time())
    pagination = queries.list_projects(current_user, filters, page_arg(), today=today)

    return render_template(
        "projects/index.html",
        pagination=pagination,
        totals=queries.project_totals(current_user, today=today),
        favorites=queries.favorite_ids(current_user, pagination.items),
        progress=progress_of(pagination.items),
        filters=filters,
        views=VIEWS,
        states=PROJECT_STATE_LABELS,
        methods=PROJECT_METHOD_LABELS,
        visibilities=PROJECT_VISIBILITY_LABELS,
        type_options=[(kind.id, kind.nombre) for kind in types],
        lead_options=[(person.id, full_name(person)) for person in leads],
        today=today,
        # Lo próximo de esta persona, en todos los proyectos y tickets.
        next_tasks=pending_tasks(current_user, count=HOME_TASKS),
        milestones=upcoming_milestones(
            current_user, today, days=MILESTONE_DAYS, count=HOME_MILESTONES
        ),
        sees_all=has_any_role(current_user, RoleCode.ADMINISTRADOR),
    )


def _read_filters(types, leads) -> ProjectFilters:
    """Los filtros de la URL; un valor que no corresponde se ignora."""

    def option(name: str, valid) -> str:
        value = request.args.get(name, "")

        return value if value in valid else ""

    return ProjectFilters(
        view=option("vista", VIEWS) or DEFAULT_VIEW,
        text=request.args.get("q", "").strip(),
        state=option("estado", PROJECT_STATE_LABELS),
        method=option("metodologia", PROJECT_METHOD_LABELS),
        visibility=option("visibilidad", PROJECT_VISIBILITY_LABELS),
        type_id=choice_arg("tipo", types),
        lead_id=choice_arg("responsable", leads),
    )


@bp.get("/<int:public_id>")
@staff_only
def detail(public_id: int):
    project = visible_project(public_id)
    context = page_context(project)
    attention = tasks_needing_attention(project, context["today"])
    tickets, assets = linked_to_project(project)

    return render_template(
        "projects/detail.html",
        **context,
        progress=project_progress(project),
        tasks=top_level_tasks(project),
        attention=attention,
        linked_tickets=tickets,
        linked_assets=assets,
        due_today=[task for task in attention if task.fecha_fin == context["today"]],
        overdue=[t for t in attention if t.fecha_fin and t.fecha_fin < context["today"]],
        blocked=[task for task in attention if task.bloqueada],
        events=[shown_event(entry) for entry in recent_events(project, RECENT_EVENTS)],
    )


def page_context(project) -> dict:
    """Lo que necesita la cabecera común de las pantallas de un proyecto."""
    can_manage = can_manage_project(current_user, project)

    return {
        "project": project,
        "today": local_day(current_time()),
        "is_favorite": project.id in queries.favorite_ids(current_user, [project]),
        "can_manage": can_manage,
        "can_delete": can_delete_projects(current_user) and not has_content(project),
        "can_add_task": can_create_task(current_user, project) and not project.solo_lectura,
        "actions": available_actions(project) if can_manage else [],
    }


# --- Alta y edición -------------------------------------------------------------------------


@bp.route("/new", methods=["GET", "POST"])
@staff_only
def new_project():
    form = ProjectForm()

    if request.method == "GET":
        form.metodologia.data = ProjectMethod.CLASICO.value
        form.visibilidad.data = ProjectVisibility.PRIVADO.value

    if form.validate_on_submit():
        try:
            project = create_project(
                form.raw(), actor=current_actor(), member_ids=form.miembros.data
            )
            db.session.commit()
        except ProjectDataError as error:
            db.session.rollback()
            form.add_problems(error)
        else:
            flash(f"El proyecto «{project.nombre}» fue creado.", "success")

            return _to_detail(project.public_id)

    return _form_page(form)


@bp.route("/<int:public_id>/edit", methods=["GET", "POST"])
@staff_only
def edit_project(public_id: int):
    project = managed_project(public_id)

    if project.solo_lectura:
        flash("Este proyecto no admite cambios mientras esté terminado o archivado.", "error")

        return _to_detail(public_id)

    form = ProjectForm(obj=project)

    if form.validate_on_submit():
        try:
            changed = update_project(
                project, form.raw(), actor=current_actor(), expected_version=form.version.data
            )
            db.session.commit()
        except ProjectDataError as error:
            db.session.rollback()
            form.add_problems(error)
        except ProjectRuleError as error:
            db.session.rollback()
            flash(str(error), "error")

            return _to_detail(public_id)
        else:
            if changed:
                flash("Los datos del proyecto se actualizaron.", "success")
            else:
                flash("No había cambios que guardar.", "warning")

            return after_change(public_id)

    return _form_page(form, project)


def _form_page(form: ProjectForm, project=None):
    def options(items):
        return [
            (str(item.id), item.nombre + ("" if item.activo else " (desactivado)"))
            for item in items
        ]

    team = can_lead_team_projects(current_user)

    return render_template(
        "projects/form.html",
        form=form,
        project=project,
        methods=PROJECT_METHOD_LABELS,
        types=options(queries.list_types(project.tipo_id if project else None)),
        priorities=options(queries.list_priorities(project.prioridad_id if project else None)),
        # Un Técnico solo tiene proyectos privados: ni la visibilidad ni el grupo se le piden.
        can_team=team,
        visibilities=[(code.value, label) for code, label in PROJECT_VISIBILITY_LABELS.items()],
        groups=options(queries.list_groups(project.grupo_id if project else None)) if team else [],
        people=[
            (person.id, f"{full_name(person)} ({person.username})")
            for person in queries.list_staff()
            if person.id != current_user.id
        ]
        if project is None
        else [],
        max_name=MAX_PROJECT_NAME_LENGTH,
        max_goal=MAX_PROJECT_GOAL_LENGTH,
    )


# --- Estado, archivo y eliminación ----------------------------------------------------------


@bp.route("/<int:public_id>/status/<slug>", methods=["GET", "POST"])
@staff_only
def change_status(public_id: int, slug: str):
    project = managed_project(public_id)
    action = ACTIONS.get(slug)

    if action is None:
        abort(404)

    if action not in available_actions(project):
        flash("Esa acción no corresponde al estado actual del proyecto.", "error")

        return _to_detail(public_id)

    message = action.message

    if action.target in FINISHED_PROJECT_STATES:
        pending = count_unfinished(project)

        if pending:
            message += (
                " Tiene una tarea sin terminar, que quedará como está."
                if pending == 1
                else f" Tiene {pending} tareas sin terminar, que quedarán como están."
            )

    return confirm_page(
        project,
        heading=action.label,
        message=message,
        button=action.label,
        danger=action.needs_reason,
        reason_required=action.needs_reason,
        operation=lambda reason: change_state(
            project, action, actor=current_actor(), reason=reason
        ),
        success=action.done,
    )


@bp.route("/<int:public_id>/archive", methods=["GET", "POST"])
@staff_only
def archive(public_id: int):
    project = managed_project(public_id)

    if project.archivado:
        flash("El proyecto ya está archivado.", "error")

        return _to_detail(public_id)

    return confirm_page(
        project,
        heading="Archivar proyecto",
        message=(
            "El proyecto sale de los listados normales y no admite cambios. No se borra nada: "
            "se encuentra en «Archivados» y se puede desarchivar."
        ),
        button="Archivar",
        operation=lambda reason: set_archived(project, True, actor=current_actor(), reason=reason),
        success="El proyecto quedó archivado.",
    )


@bp.route("/<int:public_id>/unarchive", methods=["GET", "POST"])
@staff_only
def unarchive(public_id: int):
    project = managed_project(public_id)

    if not project.archivado:
        flash("El proyecto no está archivado.", "error")

        return _to_detail(public_id)

    return confirm_page(
        project,
        heading="Desarchivar proyecto",
        message=f"El proyecto vuelve a los listados, con el estado «{project.estado_nombre}».",
        button="Desarchivar",
        operation=lambda reason: set_archived(
            project, False, actor=current_actor(), reason=reason
        ),
        success="El proyecto volvió a los listados.",
    )


@bp.route("/<int:public_id>/delete", methods=["GET", "POST"])
@roles_required(RoleCode.ADMINISTRADOR)
def delete(public_id: int):
    project = visible_project(public_id)

    if has_content(project):
        flash(HAS_CONTENT_MESSAGE, "error")

        return _to_detail(public_id)

    return confirm_page(
        project,
        heading="Eliminar proyecto",
        message=(
            "El proyecto se borra por completo y no se puede recuperar. Solo es posible porque "
            "todavía no tiene contenido; queda anotado en la auditoría."
        ),
        button="Eliminar proyecto",
        danger=True,
        operation=lambda reason: delete_project(project, actor=current_actor(), reason=reason),
        success=f"El proyecto {project.codigo} se eliminó.",
    )


# --- Favoritos ------------------------------------------------------------------------------


@bp.post("/<int:public_id>/favorite")
@staff_only
def favorite(public_id: int):
    project = visible_project(public_id)
    form = RowForm()
    form.validate()
    set_favorite(project, form.valor.data == "si", user=current_actor())
    db.session.commit()

    return _to_detail(public_id)


# --- Piezas comunes -------------------------------------------------------------------------


def confirm_page(
    project,
    *,
    heading,
    message,
    button,
    operation,
    success,
    danger=False,
    reason_required=False,
    choice=None,
    back="projects.detail",
):
    """Confirmación con motivo y ejecución de la acción.

    Con `choice` (`label`, `options` y, si se nombran las tareas, `names`) pide además elegir, y
    `operation` recibe también lo elegido: a quién o a dónde pasan las tareas.
    """
    form = ActionForm()
    public_id = project.public_id

    if form.validate_on_submit():
        if reason_required and not form.motivo.data:
            form.motivo.errors = ["Escribe el motivo."]
        elif choice and form.destino.data is None:
            form.destino.errors = ["Elige una opción."]
        else:
            try:
                operation(form.motivo.data, *([form.destino.data] if choice else []))
                db.session.commit()
            except ProjectRuleError as error:
                db.session.rollback()
                flash(str(error), "error")
            else:
                flash(success, "success")

            return after_change(public_id, back)

    return render_template(
        "projects/confirm.html",
        project=project,
        form=form,
        heading=heading,
        message=message,
        button=button,
        danger=danger,
        ask_reason=True,
        reason_required=reason_required,
        choice=choice,
        back=url_for(back, public_id=public_id),
    )


def after_change(public_id: int, endpoint: str = "projects.detail"):
    """Vuelve al proyecto, o a la portada si la persona ya no lo ve (lo eliminó, salió de él o
    lo pasó a otro grupo)."""
    project = queries.get_project(public_id)

    if project is None or not can_view_project(current_user, project):
        return redirect(url_for("projects.index"))

    if endpoint != "projects.detail" and not can_manage_project(current_user, project):
        endpoint = "projects.detail"

    return redirect(url_for(endpoint, public_id=public_id))


def _to_detail(public_id: int):
    return redirect(url_for("projects.detail", public_id=public_id))
