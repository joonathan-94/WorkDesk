"""La configuración de un proyecto: sus miembros y sus estados de tarea. Las etiquetas y los
campos están en `data_routes.py`."""

from flask import abort, flash, redirect, render_template, url_for

from ..extensions import db
from ..models import ProjectRole
from ..models.proyecto import (
    MAX_TASK_STATE_NAME_LENGTH,
    MAX_WORK_LIMIT,
    PROJECT_ROLE_LABELS,
    TASK_CATEGORY_LABELS,
)
from ..models.tone import STATE_TONES, TONE_LABELS
from ..security import current_actor
from ..tasks.upkeep import tasks_per_state, unfinished_tasks_of
from . import bp, queries
from .access import managed_project, staff_only
from .base import ProjectDataError, ProjectRuleError, full_name
from .fields import tasks_per_field
from .forms import MemberForm, RowForm, StateForm
from .labels import tasks_per_label
from .members import (
    add_member,
    can_be_lead,
    change_member_role,
    removal_blocker,
    remove_member,
    successors,
)
from .routes import after_change, confirm_page, page_context
from .states import (
    activate_state,
    add_state,
    deactivate_state,
    deactivation_blocker,
    move_state,
    replacement_states,
    update_state,
)

SETTINGS = "projects.settings_page"


@bp.get("/<int:public_id>/settings")
@staff_only
def settings_page(public_id: int):
    project = managed_project(public_id)
    editable = not project.solo_lectura
    current = {member.usuario_id for member in project.miembros_vigentes}
    tasks = tasks_per_state(project)

    return render_template(
        "projects/settings.html",
        **page_context(project),
        editable=editable,
        roles=[(role.value, label) for role, label in PROJECT_ROLE_LABELS.items()],
        member_form=MemberForm(formdata=None, papel=ProjectRole.MIEMBRO.value),
        people=[
            (person.id, f"{full_name(person)} ({person.rol.nombre})")
            for person in queries.list_staff()
            if person.id not in current
        ]
        if editable
        else [],
        # A quién se le puede ofrecer el otro papel.
        switchable={
            m.id
            for m in project.miembros_vigentes
            if m.es_responsable or (m.usuario.activo and can_be_lead(project, m.usuario))
        },
        member_blockers={m.id: removal_blocker(project, m) for m in project.miembros_vigentes},
        state_tasks=tasks,
        state_blockers={
            s.id: deactivation_blocker(project, s, tasks=tasks.get(s.id, 0))
            for s in project.estados_tarea
        },
        label_tasks=tasks_per_label(project),
        field_tasks=tasks_per_field(project),
    )


# --- Miembros -------------------------------------------------------------------------------


@bp.post("/<int:public_id>/members/add")
@staff_only
def member_add(public_id: int):
    project = managed_project(public_id)
    form = MemberForm()
    # El token CSRF ya se comprobó; la persona y el papel los valida el servicio.
    form.validate()

    def operation():
        user = add_member(project, form.usuario.data, form.papel.data, actor=current_actor())

        return f"{full_name(user)} participa en el proyecto."

    return run_setting(public_id, operation)


@bp.post("/<int:public_id>/members/<int:member_id>/role")
@staff_only
def member_role(public_id: int, member_id: int):
    project = managed_project(public_id)
    member = _member_or_404(project, member_id)
    name = full_name(member.usuario)
    form = RowForm()
    form.validate()

    def operation():
        changed = change_member_role(project, member, form.valor.data, actor=current_actor())

        return f"Se cambió el papel de {name}." if changed else None

    return run_setting(public_id, operation)


@bp.route("/<int:public_id>/members/<int:member_id>/remove", methods=["GET", "POST"])
@staff_only
def member_remove(public_id: int, member_id: int):
    project = managed_project(public_id)
    member = _member_or_404(project, member_id)
    name = full_name(member.usuario)
    message = f"{name} deja de participar en el proyecto. Lo que hizo se conserva."
    tasks = unfinished_tasks_of(project, member.usuario)
    choice = None

    if tasks:
        count = "una tarea" if len(tasks) == 1 else f"{len(tasks)} tareas"
        message += f" Tiene {count} sin terminar: elige quién sigue con ese trabajo."
        choice = {
            "label": "Pasar sus tareas a",
            "options": [(user.id, full_name(user)) for user in successors(project, member)],
            "names": [f"{task.codigo} {task.titulo}" for task in tasks],
        }

    return confirm_page(
        project,
        heading="Quitar persona",
        message=message,
        button="Quitar",
        danger=True,
        choice=choice,
        operation=lambda reason, reassign_to=None: remove_member(
            project, member, actor=current_actor(), reason=reason, reassign_to=reassign_to
        ),
        success=f"{name} ya no participa en el proyecto.",
        back=SETTINGS,
    )


def _member_or_404(project, member_id: int):
    for member in project.miembros_vigentes:
        if member.id == member_id:
            return member

    abort(404)


# --- Estados de las tareas ------------------------------------------------------------------


@bp.route("/<int:public_id>/states/new", methods=["GET", "POST"])
@staff_only
def state_new(public_id: int):
    project = managed_project(public_id)
    form = StateForm()

    if not form.is_submitted():
        form.tono.data = "blue"

    return _state_page(
        project,
        form,
        None,
        lambda: add_state(project, form.raw(), actor=current_actor()),
        "El estado fue creado.",
    )


@bp.route("/<int:public_id>/states/<int:state_id>/edit", methods=["GET", "POST"])
@staff_only
def state_edit(public_id: int, state_id: int):
    project = managed_project(public_id)
    state = _state_or_404(project, state_id)
    form = StateForm(obj=state)

    return _state_page(
        project,
        form,
        state,
        lambda: update_state(project, state, form.raw(), actor=current_actor()),
        "El estado se actualizó.",
    )


def _state_page(project, form: StateForm, state, save, success: str):
    return item_page(
        project,
        form,
        save,
        success,
        "projects/state_form.html",
        anchor="estados",
        state=state,
        categories=[(code.value, label) for code, label in TASK_CATEGORY_LABELS.items()],
        tones=tone_choices(),
        max_name=MAX_TASK_STATE_NAME_LENGTH,
        max_limit=MAX_WORK_LIMIT,
    )


def tone_choices() -> list[tuple[str, str]]:
    return [(tone.value, TONE_LABELS[tone]) for tone in STATE_TONES]


def item_page(project, form, save, success: str, template: str, *, anchor: str, **context):
    """Crear o editar algo de la configuración: `save` lo guarda y dice si cambió."""
    back = url_for(SETTINGS, public_id=project.public_id, _anchor=anchor)

    if project.solo_lectura:
        flash("Este proyecto no admite cambios mientras esté terminado o archivado.", "error")

        return redirect(back)

    # `validate_on_submit` solo rechaza un número que no lo es: el resto lo dice el servicio.
    if form.validate_on_submit():
        try:
            changed = save()
            db.session.commit()
        except ProjectDataError as error:
            db.session.rollback()
            form.add_problems(error)
        except ProjectRuleError as error:
            db.session.rollback()
            flash(str(error), "error")

            return redirect(back)
        else:
            if changed:
                flash(success, "success")
            else:
                flash("No había cambios que guardar.", "warning")

            return redirect(back)

    return render_template(template, project=project, form=form, back=back, **context)


@bp.post("/<int:public_id>/states/<int:state_id>/move")
@staff_only
def state_move(public_id: int, state_id: int):
    project = managed_project(public_id)
    state = _state_or_404(project, state_id)
    form = RowForm()
    form.validate()

    def operation():
        # El orden nuevo se ve en la lista: no hace falta un aviso.
        move_state(project, state, up=form.valor.data == "arriba", actor=current_actor())

    return run_setting(public_id, operation, anchor="estados")


@bp.route("/<int:public_id>/states/<int:state_id>/deactivate", methods=["GET", "POST"])
@staff_only
def state_deactivate(public_id: int, state_id: int):
    project = managed_project(public_id)
    state = _state_or_404(project, state_id)
    message = f"«{state.nombre}» deja de usarse en el proyecto. Se puede reactivar."
    tasks = tasks_per_state(project).get(state.id, 0)
    options = [(other.id, other.nombre) for other in replacement_states(project, state)]
    choice = None

    if tasks and options:
        count = "Tiene una tarea" if tasks == 1 else f"Tiene {tasks} tareas"
        message += f" {count}: elige a qué estado de la misma categoría pasan."
        choice = {"label": "Pasar sus tareas a", "options": options}

    return confirm_page(
        project,
        heading="Desactivar estado",
        message=message,
        button="Desactivar",
        choice=choice,
        operation=lambda reason, move_to=None: deactivate_state(
            project, state, actor=current_actor(), reason=reason, move_to=move_to
        ),
        success=f"El estado «{state.nombre}» quedó desactivado.",
        back=SETTINGS,
    )


@bp.post("/<int:public_id>/states/<int:state_id>/activate")
@staff_only
def state_activate(public_id: int, state_id: int):
    project = managed_project(public_id)
    state = _state_or_404(project, state_id)
    RowForm().validate()

    def operation():
        activate_state(project, state, actor=current_actor())

        return f"El estado «{state.nombre}» volvió a estar en uso."

    return run_setting(public_id, operation, anchor="estados")


def _state_or_404(project, state_id: int):
    for state in project.estados_tarea:
        if state.id == state_id:
            return state

    abort(404)


def run_setting(public_id: int, operation, *, anchor: str | None = None):
    """Ejecuta una acción de un solo botón y vuelve a la configuración."""
    try:
        message = operation()
        db.session.commit()
    except ProjectRuleError as error:
        db.session.rollback()
        flash(str(error), "error")
    else:
        if message:
            flash(message, "success")

    if anchor:
        return redirect(url_for(SETTINGS, public_id=public_id, _anchor=anchor))

    return after_change(public_id, SETTINGS)
