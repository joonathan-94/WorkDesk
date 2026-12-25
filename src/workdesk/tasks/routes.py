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
    session,
    url_for,
)
from flask_login import current_user
from flask_wtf import FlaskForm

from ..attached_files import discard_files
from ..extensions import db
from ..formatting import format_number, local_day
from ..models import FieldType, TaskCategory
from ..models.comment import MAX_COMMENT_LENGTH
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
from .changes import FIELDS, change_field, undo_change
from .comments import (
    add_comment,
    delete_comment,
    edit_comment,
    get_comment,
    list_comments,
)
from .custom import (
    custom_field,
    field_options,
    field_people,
    raw_custom,
    shown_custom,
)
from .files import add_task_files, list_task_files
from .forms import (
    FieldForm,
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
from .upkeep import person_name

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

    return {
        "task": task,
        "project": project,
        "latest_event": latest_event,
        "today": local_day(current_time()),
        "can_edit": can_edit,
        "can_comment": open_project,
        "can_add_subtask": open_project
        and can_create_task(current_user, project)
        and service.subtask_blocker(task) is None,
        "progress": project_progress(project),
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

    return render_template(
        "tasks/detail.html",
        **_task_context(task),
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

    if form.validate_on_submit():
        try:
            changed = service.update_task(
                task,
                form.raw(),
                actor=current_actor(),
                assignee_ids=form.responsables.data,
                expected_version=form.version.data,
                label_ids=form.etiquetas.data,
                custom={field.clave: form[field.clave].data for field in fields},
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
            if changed:
                flash("La tarea se actualizó.", "success")
            else:
                flash("No había cambios que guardar.", "warning")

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
        people=assignable_people(project, task),
        labels=[(label.id, label.nombre) for label in active_labels(project)],
        max_title=MAX_TASK_TITLE_LENGTH,
        max_description=MAX_TASK_DESCRIPTION_LENGTH,
        **_custom_inputs(active_fields(project), task),
    )


def _custom_inputs(fields, task=None) -> dict:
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


# --- Un solo dato, y deshacerlo --------------------------------------------------------------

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

    blocker = (
        service.progress_blocker(task, with_subtasks=service.has_subtasks(task))
        if field == "progress"
        else None
    )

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
        **_custom_inputs([custom] if custom else [], task),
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
