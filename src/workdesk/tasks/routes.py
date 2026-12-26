"""Las pantallas de una tarea (docs/11, 41.1 ter).

Todo se puede hacer sin JavaScript: cada acción es un formulario o una página. Quien no ve el
proyecto recibe un 404; quien lo ve y no puede cambiar la tarea, un 403.
"""

from datetime import UTC, datetime

from flask import (
    Blueprint,
    abort,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)
from flask_login import current_user
from flask_wtf import FlaskForm

from ..attached_files import discard_files
from ..extensions import db
from ..formatting import format_number, local_day
from ..models import FieldType, TaskCategory
from ..models.comment import MAX_COMMENT_LENGTH
from ..models.dependencia import MAX_WAIT_DAYS, MIN_WAIT_DAYS
from ..models.tarea import (
    MAX_STEP_LENGTH,
    MAX_TASK_DESCRIPTION_LENGTH,
    MAX_TASK_TITLE_LENGTH,
)
from ..projects.access import require_module_on, return_url, staff_only, visible_project
from ..projects.base import ProjectDataError, ProjectRuleError, full_name
from ..projects.content_routes import file_rows, save_files, upload_context
from ..projects.fields import active_fields
from ..projects.forms import ActionForm, RowForm
from ..projects.history import shown_event, task_events
from ..projects.labels import active_labels
from ..projects.queries import latest_event_id, list_staff
from ..projects.states import active_states
from ..query_params import int_arg
from ..responses import FETCH_HEADER
from ..security import (
    can_create_task,
    can_delete_comment,
    can_edit_comment,
    can_edit_task,
    can_manage_project,
    can_view_ticket,
    current_actor,
)
from ..sla.periods import current_time
from ..tickets.service import get_ticket_by_public_id
from . import service
from .access import (
    READ_ONLY_MESSAGE,
    back_url,
    confirm_page,
    editable_task,
    run_operation,
    task_url,
    visible_task,
)
from .comments import (
    add_comment,
    delete_comment,
    edit_comment,
    get_comment,
    list_comments,
)
from .custom import (
    field_options,
    field_people,
    raw_custom,
)
from .dependencies import CHOICES, list_dependencies
from .dependency_changes import MAX_TEXT, suggestions
from .files import add_task_files, list_task_files
from .forms import (
    TaskCommentForm,
    TaskForm,
    TextForm,
    with_custom_fields,
)
from .links import (
    all_tickets_closed,
    create_task_for_ticket,
    list_asset_links,
    list_ticket_links,
)
from .mentions import highlight, mentioned_names
from .progress import project_progress
from .queries import (
    get_task,
    is_following,
    list_priorities,
    list_subtasks,
    list_task_types,
    ticket_number_of,
)
from .scheduling import ShiftsToConfirm, load_schedule, with_shifts
from .shift_page import REVISE, confirmed, moved_text, remember_undo, shifts_page
from .validation import current_raw
from .workdays import Workdays

bp = Blueprint("tasks", __name__)
bp.before_request(require_module_on)

# --- La página de una tarea ------------------------------------------------------------------


@bp.get("/tasks/<int:public_id>")
@staff_only
def detail(public_id: int):
    ticket_number = ticket_number_of(public_id)

    if ticket_number is not None:
        # Una tarea de un ticket no tiene página propia: está en la suya.
        return redirect(url_for("tickets.detail", public_id=ticket_number, _anchor="tareas"))

    return _render_detail(visible_task(public_id), TaskCommentForm())


@bp.get("/tasks/<int:public_id>/panel")
@staff_only
def panel(public_id: int):
    """La tarea para el panel lateral: un trozo de página que pide `projects/task-panel.js`.

    Abierta a mano, lleva a la página completa.
    """
    task = visible_task(public_id)

    if request.headers.get(FETCH_HEADER) != "1":
        return redirect(task_url(task))

    view = return_url(task.proyecto)

    return render_template(
        "tasks/panel.html",
        **_task_context(task),
        parent=task.padre,
        # Las acciones del panel vuelven a la vista, con el panel abierto en esta tarea.
        volver=None if view is None else f"{view.split('#')[0]}#tarea-{public_id}",
    )


def _task_context(task) -> dict:
    """Lo que comparten la página de una tarea y su panel."""
    project = task.proyecto
    # Antes que lo demás: lo que cambie mientras tanto se avisará.
    latest_event = latest_event_id(project, task)
    open_project = not project.solo_lectura
    can_edit = open_project and can_edit_task(current_user, task)
    subtasks = list_subtasks(task)
    ticket_links = list_ticket_links(task)
    workdays = Workdays()
    progress = project_progress(project, workdays)
    before, after = list_dependencies(task, workdays)
    slack = load_schedule(project, workdays, progress).slack(task.id)

    return {
        "task": task,
        "project": project,
        "latest_event": latest_event,
        "today": local_day(current_time()),
        "can_edit": can_edit,
        "can_comment": open_project,
        "can_add_subtask": open_project
        and can_create_task(current_user, project)
        and service.subtask_blocker(task, linked=bool(before or after)) is None,
        "progress": progress,
        "duration": _duration(task, workdays),
        "slack": slack,
        "dates_calculated": progress.dates_calculated(task.id),
        "waits_for": before,
        "waited_by": after,
        "can_manage_dependencies": open_project and can_manage_project(current_user, project),
        "progress_blocker": service.progress_blocker(task, with_subtasks=bool(subtasks)),
        "custom_fields": active_fields(project),
        "estimate": None if task.estimacion is None else format_number(task.estimacion),
        "subtasks": subtasks,
        "ticket_links": ticket_links,
        "asset_links": list_asset_links(task),
        # Todo lo de dentro, o todos sus tickets, están terminados y la tarea no: se sugiere, no
        # se hace solo.
        "finish_hint": _finish_hint(task, subtasks, ticket_links) if can_edit else None,
        "finish_state": _done_state(task),
        "following": is_following(current_user, task),
        "comments": _comment_rows(task),
        "max_comment": MAX_COMMENT_LENGTH,
        "max_step": MAX_STEP_LENGTH,
    }


def _render_detail(task, comment_form):
    project = task.proyecto
    files = file_rows(list_task_files(task), project)
    context = _task_context(task)
    # Una tarea con subtareas no lleva dependencias, y en una terminada ya no hay qué esperar.
    can_add = (
        context["can_manage_dependencies"] and not context["subtasks"] and not task.terminada
    )

    return render_template(
        "tasks/detail.html",
        **context,
        can_add_dependency=can_add,
        dependency_choices=CHOICES,
        dependency_suggestions=suggestions(task) if can_add else (),
        dependency_max=MAX_TEXT,
        min_days=MIN_WAIT_DAYS,
        max_days=MAX_WAIT_DAYS,
        volver=None,
        parent_links=[(parent.codigo, task_url(parent)) for parent in _ancestors(task)],
        states=[state for state in active_states(project) if state.id != task.estado_id],
        comment_form=comment_form,
        mentionable=[
            member.usuario
            for member in project.miembros_vigentes
            if member.usuario.activo and member.usuario_id != current_user.id
        ],
        all_files=files,
        files_by_comment=_by_comment(files),
        events=[shown_event(entry) for entry in task_events(task)],
        **upload_context(),
    )


def _duration(task, workdays: Workdays) -> int | None:
    """Los días laborales que dura; un hito, o una tarea sin sus dos fechas, no tiene."""
    if task.fecha_inicio is None or task.fecha_fin is None:
        return None

    return workdays.length(task.fecha_inicio, task.fecha_fin)


def _ancestors(task) -> list:
    """Las tareas que la contienen, de fuera hacia dentro."""
    found = []

    while task.padre is not None:
        task = task.padre
        found.insert(0, task)

    return found


def _finish_hint(task, subtasks, ticket_links) -> str | None:
    if task.terminada:
        return None

    if not all(child.terminada for child in subtasks):
        return None

    if all_tickets_closed(ticket_links):
        return (
            "Su ticket está cerrado. ¿Está lista la tarea?"
            if len(ticket_links) == 1
            else "Todos sus tickets están cerrados. ¿Está lista la tarea?"
        )

    return "Todas sus subtareas están terminadas. ¿Está lista esta también?" if subtasks else None


def _done_state(task):
    return next(s for s in active_states(task.proyecto) if s.categoria == TaskCategory.HECHA)


def _comment_rows(task) -> list[dict]:
    now = datetime.now(UTC)
    comments = list_comments(task)
    names = mentioned_names(comment.id for comment in comments)
    open_project = not task.proyecto.solo_lectura

    return [
        {
            "comment": comment,
            "text": highlight(comment.contenido, names.get(comment.id, set())),
            "can_edit": open_project and can_edit_comment(current_user, comment, now=now),
            "can_delete": open_project and can_delete_comment(current_user, comment, now=now),
        }
        for comment in comments
    ]


def _by_comment(files: list[dict]) -> dict:
    grouped: dict = {}

    for row in files:
        grouped.setdefault(row["file"].comentario_id, []).append(row)

    return grouped


# --- Alta y edición --------------------------------------------------------------------------


@bp.route("/projects/<int:public_id>/tasks/new", methods=["GET", "POST"])
@staff_only
def new_task(public_id: int):
    """Con `?en=<número>` crea una subtarea de esa tarea; con `?ticket=<número>`, una vinculada
    a ese ticket."""
    project = visible_project(public_id)

    if not can_create_task(current_user, project):
        abort(403)

    parent = _parent_or_404(project)
    ticket = _ticket_or_404()
    view = return_url(project)
    back = view or (
        url_for("tickets.detail", public_id=ticket.public_id, _anchor="proyecto")
        if ticket is not None
        else url_for("projects.detail", public_id=public_id)
        if parent is None
        else task_url(parent)
    )

    if project.solo_lectura:
        flash(READ_ONLY_MESSAGE, "error")

        return redirect(back)

    blocker = None if parent is None else service.subtask_blocker(parent)

    if blocker is not None:
        flash(blocker, "error")

        return redirect(back)

    fields = active_fields(project)
    form = with_custom_fields(TaskForm, fields)()

    if request.method == "GET":
        form.estado.data = service.default_state(project).id

        if ticket is not None:
            form.titulo.data = ticket.titulo

    if form.validate_on_submit():
        data = {
            "actor": current_actor(),
            "assignee_ids": form.responsables.data,
            "state_id": form.estado.data,
            "parent": parent,
            "label_ids": form.etiquetas.data,
            "custom": {field.clave: form[field.clave].data for field in fields},
        }

        try:
            task = (
                service.create_task(project, form.raw(), **data)
                if ticket is None
                else create_task_for_ticket(project, form.raw(), ticket, **data)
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
            flash(f"La tarea {task.codigo} fue creada.", "success")

            if "otra" in request.form:
                return redirect(
                    url_for(
                        "tasks.new_task",
                        public_id=public_id,
                        en=None if parent is None else parent.public_id,
                        ticket=None if ticket is None else ticket.public_id,
                        volver=view,
                    )
                )

            return redirect(view or (task_url(task) if ticket is None else back))

    return _form_page(form, project, back, parent=parent, ticket=ticket)


def _ticket_or_404():
    if not request.args.get("ticket"):
        return None

    number = int_arg("ticket")
    ticket = get_ticket_by_public_id(str(number)) if number else None

    if ticket is None or not can_view_ticket(current_user, ticket):
        abort(404)

    return ticket


def _parent_or_404(project):
    number = int_arg("en")

    if number is None and not request.args.get("en"):
        return None

    parent = get_task(number) if number else None

    if parent is None or parent.proyecto_id != project.id:
        abort(404)

    return parent


@bp.route("/tasks/<int:public_id>/edit", methods=["GET", "POST"])
@staff_only
def edit_task(public_id: int):
    task = editable_task(public_id)
    assigned = [assignment.usuario_id for assignment in task.responsables_vigentes]

    if task.proyecto.solo_lectura:
        flash(READ_ONLY_MESSAGE, "error")

        return redirect(back_url(task))

    fields = active_fields(task.proyecto)
    form = with_custom_fields(TaskForm, fields)(
        obj=task,
        responsables=assigned,
        **{field.clave: raw_custom(task, field) for field in fields},
    )
    del form.estado

    if request.method == "GET":
        form.etiquetas.data = [label.id for label in task.etiquetas]

    if request.method == "GET" and task.estimacion is not None:
        form.estimacion.data = format_number(task.estimacion)

    if form.validate_on_submit() and REVISE not in request.form:
        raw = current_raw(task)
        before = {name: raw[name] for name in ("fecha_inicio", "fecha_fin", "fecha_fija")}

        try:
            applied = with_shifts(
                task,
                lambda: service.update_task(
                    task,
                    form.raw(),
                    actor=current_actor(),
                    assignee_ids=form.responsables.data,
                    expected_version=form.version.data,
                    label_ids=form.etiquetas.data,
                    custom={field.clave: form[field.clave].data for field in fields},
                ),
                actor=current_actor(),
                confirmed=confirmed(),
            )
            db.session.commit()
        except ShiftsToConfirm as asked:
            db.session.rollback()

            return shifts_page(task, asked, back=back_url(task), revise=True)
        except ProjectDataError as error:
            db.session.rollback()
            form.add_problems(error)
        except ProjectRuleError as error:
            db.session.rollback()
            flash(str(error), "error")

            return redirect(back_url(task))
        else:
            if applied.moved:
                # Lo que se puede deshacer son las fechas: las suyas y las de las demás.
                remember_undo(task, "dates", before, applied.events)
                flash("La tarea se actualizó.", "success")
                flash(f"{task.codigo} cambió de fecha.{moved_text(applied.moved)}", "undo")
            elif applied.result:
                flash("La tarea se actualizó.", "success")
            else:
                flash("No había cambios que guardar.", "warning")

            if applied.warning:
                flash(applied.warning, "warning")

            return redirect(back_url(task))

    return _form_page(form, task.proyecto, back_url(task), task=task)


def _form_page(form: TaskForm, project, back: str, *, task=None, parent=None, ticket=None):
    def options(items):
        return [
            (str(item.id), item.nombre + ("" if item.activo else " (desactivado)"))
            for item in items
        ]

    return render_template(
        "tasks/form.html",
        form=form,
        project=project,
        task=task,
        parent=parent,
        ticket=ticket,
        back=back,
        types=options(list_task_types(task.tipo_id if task else None)),
        priorities=options(list_priorities(task.prioridad_id if task else None)),
        states=[(state.id, state.nombre) for state in service.starting_states(project)],
        dates_calculated=task is not None and service.dates_blocker(task) is not None,
        people=assignable_people(project, task),
        labels=[(label.id, label.nombre) for label in active_labels(project)],
        max_title=MAX_TASK_TITLE_LENGTH,
        max_description=MAX_TASK_DESCRIPTION_LENGTH,
        **custom_inputs(active_fields(project), task),
    )


def custom_inputs(fields, task=None) -> dict:
    """Lo que necesitan los campos personalizados para escribirse (`tasks/_custom.html`)."""
    has_person = any(field.tipo == FieldType.PERSONA for field in fields)

    return {
        "custom_fields": fields,
        "custom_options": {
            field.id: [(str(o.id), o.nombre) for o in field_options(field, task)]
            for field in fields
            if field.tipo == FieldType.LISTA
        },
        "custom_people": [
            (str(user_id), name)
            for user_id, name in field_people(
                list_staff(), task.valores.values() if task is not None else ()
            )
        ]
        if has_person
        else [],
    }


def assignable_people(project, task=None) -> list[tuple[int, str]]:
    """Quienes participan; para quien gestiona el proyecto, también el resto del personal; y
    quien ya la tiene, aunque su cuenta esté inactiva: guardar no debe quitarlo sin querer."""
    people = {
        member.usuario_id: full_name(member.usuario)
        for member in project.miembros_vigentes
        if member.usuario.activo
    }

    if can_manage_project(current_user, project):
        for user in list_staff():
            people.setdefault(user.id, f"{full_name(user)} (se agrega al proyecto)")

    for assignment in task.responsables_vigentes if task else []:
        user = assignment.usuario

        if not user.activo:
            people[user.id] = f"{full_name(user)} (cuenta inactiva)"

    return list(people.items())


# --- Bloqueo y seguimiento -------------------------------------------------------------------


@bp.route("/tasks/<int:public_id>/block", methods=["GET", "POST"])
@staff_only
def block(public_id: int):
    task = editable_task(public_id)
    form = ActionForm()

    if form.validate_on_submit():
        if form.motivo.data:
            return run_operation(
                task,
                lambda: service.block_task(task, form.motivo.data, actor=current_actor())
                or "La tarea quedó bloqueada.",
            )

        form.motivo.errors = ["Escribe qué la bloquea."]

    return confirm_page(
        task,
        form,
        heading="Bloquear tarea",
        message=(
            "La tarea sigue en su estado, pero queda marcada para que se vea que no puede "
            "avanzar."
        ),
        button="Bloquear",
        ask_reason=True,
        reason_label="Qué la bloquea",
        reason_hint="Se muestra en la tarea.",
        reason_required=True,
    )


@bp.post("/tasks/<int:public_id>/unblock")
@staff_only
def unblock(public_id: int):
    task = editable_task(public_id)
    RowForm().validate()

    return run_operation(
        task,
        lambda: service.unblock_task(task, actor=current_actor())
        or "La tarea ya no está bloqueada.",
    )


@bp.post("/tasks/<int:public_id>/follow")
@staff_only
def follow(public_id: int):
    task = visible_task(public_id)
    form = RowForm()
    form.validate()
    service.set_following(task, form.valor.data == "si", user=current_actor())
    db.session.commit()

    return redirect(back_url(task))


# --- Lista de verificación -------------------------------------------------------------------


@bp.post("/tasks/<int:public_id>/steps/add")
@staff_only
def step_add(public_id: int):
    task = editable_task(public_id)
    form = TextForm()
    form.validate()

    def operation():
        service.add_step(task, form.texto.data, actor=current_actor())

    return run_operation(task, operation, anchor="verificacion")


@bp.post("/tasks/<int:public_id>/steps/<int:step_id>/toggle")
@staff_only
def step_toggle(public_id: int, step_id: int):
    task = editable_task(public_id)
    form = RowForm()
    form.validate()

    def operation():
        service.set_step(task, step_id, form.valor.data == "si", actor=current_actor())

    return run_operation(task, operation, anchor="verificacion")


@bp.post("/tasks/<int:public_id>/steps/<int:step_id>/remove")
@staff_only
def step_remove(public_id: int, step_id: int):
    task = editable_task(public_id)
    RowForm().validate()

    def operation():
        service.remove_step(task, step_id, actor=current_actor())

    return run_operation(task, operation, anchor="verificacion")


# --- Comentarios y archivos ------------------------------------------------------------------


@bp.post("/tasks/<int:public_id>/comments")
@staff_only
def comment_add(public_id: int):
    """Comenta quien ve el proyecto. Los archivos del mismo envío cuelgan del comentario: si
    alguno falla, no se guarda ni el comentario."""
    task = visible_task(public_id)
    form = TaskCommentForm()
    form.validate()
    paths: list[str] = []

    try:
        comment = add_comment(task, form.contenido.data, actor=current_actor())
        files = add_task_files(
            task, request.files.getlist("archivos"), actor=current_actor(), comment=comment
        )
        paths = [file.ruta_archivo for file in files]
        db.session.commit()
    except ProjectRuleError as error:
        db.session.rollback()

        if task.proyecto.solo_lectura:
            flash(str(error), "error")

            return redirect(back_url(task))

        # Se vuelve a la página con lo que ya se había escrito.
        form.contenido.errors = [str(error)]

        return _render_detail(task, form)
    except Exception:
        db.session.rollback()
        discard_files(paths)

        raise

    flash("Comentario publicado.", "success")

    return redirect(back_url(task, f"comentario-{comment.id}"))


@bp.route("/tasks/<int:public_id>/comments/<int:comment_id>/edit", methods=["GET", "POST"])
@staff_only
def comment_edit(public_id: int, comment_id: int):
    task = visible_task(public_id)
    comment = _comment_or_404(task, comment_id)

    if not can_edit_comment(current_user, comment):
        abort(403)

    form = TaskCommentForm(obj=comment)

    if form.validate_on_submit():
        try:
            changed = edit_comment(task, comment_id, form.contenido.data, actor=current_actor())
            db.session.commit()
        except ProjectRuleError as error:
            db.session.rollback()
            form.contenido.errors = [str(error)]
        else:
            if changed:
                flash("Comentario actualizado.", "success")
            else:
                flash("No había cambios que guardar.", "warning")

            return redirect(back_url(task, f"comentario-{comment_id}"))

    return render_template(
        "tasks/comment_edit.html",
        task=task,
        project=task.proyecto,
        form=form,
        max_comment=MAX_COMMENT_LENGTH,
        back=back_url(task, f"comentario-{comment_id}"),
    )


@bp.route("/tasks/<int:public_id>/comments/<int:comment_id>/delete", methods=["GET", "POST"])
@staff_only
def comment_delete(public_id: int, comment_id: int):
    task = visible_task(public_id)
    comment = _comment_or_404(task, comment_id)

    if not can_delete_comment(current_user, comment):
        abort(403)

    form = FlaskForm()

    if form.validate_on_submit():
        return run_operation(
            task,
            lambda: delete_comment(task, comment_id, actor=current_actor())
            or "Comentario eliminado.",
            anchor="actividad",
        )

    return confirm_page(
        task,
        form,
        heading="Eliminar comentario",
        message=(
            "El comentario y sus archivos dejarán de mostrarse. Se conservan, junto con quién "
            "lo eliminó y cuándo."
        ),
        button="Eliminar comentario",
        danger=True,
        anchor="actividad",
    )


def _comment_or_404(task, comment_id: int):
    comment = get_comment(task, comment_id)

    if comment is None:
        abort(404)

    return comment


@bp.post("/tasks/<int:public_id>/files")
@staff_only
def files_add(public_id: int):
    task = visible_task(public_id)

    return save_files(
        lambda: add_task_files(
            task, request.files.getlist("archivos"), actor=current_actor()
        ),
        task_url(task, "archivos"),
    )
