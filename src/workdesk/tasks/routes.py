"""Las pantallas de una tarea (docs/11, 41.1 ter).

Todo se puede hacer sin JavaScript: cada acción es un formulario o una página. Quien no ve el
proyecto recibe un 404; quien lo ve y no puede cambiar la tarea, un 403.
"""

from datetime import UTC, datetime

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user
from flask_wtf import FlaskForm

from ..attached_files import discard_files
from ..extensions import db
from ..formatting import local_day
from ..models import TaskCategory
from ..models.comment import MAX_COMMENT_LENGTH
from ..models.tarea import (
    MAX_STEP_LENGTH,
    MAX_TASK_DESCRIPTION_LENGTH,
    MAX_TASK_TITLE_LENGTH,
)
from ..projects.access import require_module_on, staff_only, visible_project
from ..projects.base import ProjectDataError, ProjectRuleError, full_name
from ..projects.content_routes import file_rows, save_files, upload_context
from ..projects.forms import ActionForm, RowForm
from ..projects.history import shown_event, task_events
from ..projects.queries import list_staff
from ..projects.states import active_states
from ..query_params import int_arg
from ..security import (
    can_create_task,
    can_delete_comment,
    can_edit_comment,
    can_edit_task,
    can_manage_project,
    can_view_project,
    current_actor,
)
from ..sla.periods import current_time
from . import service
from .comments import (
    add_comment,
    delete_comment,
    edit_comment,
    get_comment,
    list_comments,
)
from .files import add_task_files, list_task_files
from .forms import NumberForm, TaskCommentForm, TaskForm, TextForm
from .mentions import highlight, mentioned_names
from .progress import project_progress
from .queries import (
    get_task,
    is_following,
    list_priorities,
    list_subtasks,
    list_task_types,
)
from .validation import shown_estimate

bp = Blueprint("tasks", __name__)
bp.before_request(require_module_on)

READ_ONLY_MESSAGE = (
    "El proyecto está terminado o archivado: sus tareas se pueden consultar, pero no cambiar."
)


# --- Qué tarea y con qué permiso -------------------------------------------------------------


def _visible_task(public_id: int):
    task = get_task(public_id)

    if task is None or not can_view_project(current_user, task.proyecto):
        abort(404)

    return task


def _editable_task(public_id: int):
    task = _visible_task(public_id)

    if not can_edit_task(current_user, task):
        abort(403)

    return task


def _url(task, anchor: str | None = None) -> str:
    return url_for("tasks.detail", public_id=task.public_id, _anchor=anchor)


# --- La página de una tarea ------------------------------------------------------------------


@bp.get("/tasks/<int:public_id>")
@staff_only
def detail(public_id: int):
    return _render_detail(_visible_task(public_id), TaskCommentForm())


def _render_detail(task, comment_form):
    project = task.proyecto
    open_project = not project.solo_lectura
    can_edit = open_project and can_edit_task(current_user, task)
    subtasks = list_subtasks(task)
    files = file_rows(list_task_files(task), project)

    return render_template(
        "tasks/detail.html",
        task=task,
        project=project,
        parent_links=[(parent.codigo, _url(parent)) for parent in _ancestors(task)],
        today=local_day(current_time()),
        can_edit=can_edit,
        can_comment=open_project,
        can_add_subtask=open_project
        and can_create_task(current_user, project)
        and service.subtask_blocker(task) is None,
        progress=project_progress(project),
        progress_blocker=service.progress_blocker(task, with_subtasks=bool(subtasks)),
        estimate=None if task.estimacion is None else shown_estimate(task.estimacion),
        states=[state for state in active_states(project) if state.id != task.estado_id],
        subtasks=subtasks,
        # Todo lo de dentro está terminado y la tarea no: se sugiere, no se hace solo.
        finish_state=_suggested_finish(task, subtasks) if can_edit else None,
        following=is_following(current_user, task),
        comments=_comment_rows(task),
        comment_form=comment_form,
        max_comment=MAX_COMMENT_LENGTH,
        max_step=MAX_STEP_LENGTH,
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


def _suggested_finish(task, subtasks):
    if task.terminada or not subtasks or not all(child.terminada for child in subtasks):
        return None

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
    """Con `?en=<número>` crea una subtarea de esa tarea."""
    project = visible_project(public_id)

    if not can_create_task(current_user, project):
        abort(403)

    parent = _parent_or_404(project)
    back = url_for("projects.detail", public_id=public_id) if parent is None else _url(parent)

    if project.solo_lectura:
        flash(READ_ONLY_MESSAGE, "error")

        return redirect(back)

    blocker = None if parent is None else service.subtask_blocker(parent)

    if blocker is not None:
        flash(blocker, "error")

        return redirect(back)

    form = TaskForm()

    if request.method == "GET":
        form.estado.data = service.default_state(project).id

    if form.validate_on_submit():
        try:
            task = service.create_task(
                project,
                form.raw(),
                actor=current_actor(),
                assignee_ids=form.responsables.data,
                state_id=form.estado.data,
                parent=parent,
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
                    )
                )

            return redirect(_url(task))

    return _form_page(form, project, back, parent=parent)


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
    task = _editable_task(public_id)
    assigned = [assignment.usuario_id for assignment in task.responsables_vigentes]

    if task.proyecto.solo_lectura:
        flash(READ_ONLY_MESSAGE, "error")

        return redirect(_url(task))

    form = TaskForm(obj=task, responsables=assigned)
    del form.estado

    if request.method == "GET" and task.estimacion is not None:
        form.estimacion.data = shown_estimate(task.estimacion)

    if form.validate_on_submit():
        try:
            changed = service.update_task(
                task,
                form.raw(),
                actor=current_actor(),
                assignee_ids=form.responsables.data,
                expected_version=form.version.data,
            )
            db.session.commit()
        except ProjectDataError as error:
            db.session.rollback()
            form.add_problems(error)
        except ProjectRuleError as error:
            db.session.rollback()
            flash(str(error), "error")

            return redirect(_url(task))
        else:
            if changed:
                flash("La tarea se actualizó.", "success")
            else:
                flash("No había cambios que guardar.", "warning")

            return redirect(_url(task))

    return _form_page(form, task.proyecto, _url(task), task=task)


def _form_page(form: TaskForm, project, back: str, *, task=None, parent=None):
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
        back=back,
        types=options(list_task_types(task.tipo_id if task else None)),
        priorities=options(list_priorities(task.prioridad_id if task else None)),
        states=[(state.id, state.nombre) for state in service.starting_states(project)],
        people=_assignable_people(project, task),
        max_title=MAX_TASK_TITLE_LENGTH,
        max_description=MAX_TASK_DESCRIPTION_LENGTH,
    )


def _assignable_people(project, task) -> list[tuple[int, str]]:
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


# --- Estado, avance, bloqueo y seguimiento ---------------------------------------------------


@bp.post("/tasks/<int:public_id>/status")
@staff_only
def change_status(public_id: int):
    task = _editable_task(public_id)
    form = _number_form()

    def operation():
        warning = service.change_state(task, form.valor.data, actor=current_actor())

        if warning:
            flash(warning, "warning")

        return f"La tarea pasó a «{task.estado.nombre}»."

    return _run(task, operation)


@bp.post("/tasks/<int:public_id>/progress")
@staff_only
def change_progress(public_id: int):
    task = _editable_task(public_id)
    form = _number_form()

    def operation():
        changed = service.set_progress(task, form.valor.data, actor=current_actor())

        return f"El avance quedó en {task.avance} %." if changed else None

    return _run(task, operation)


@bp.route("/tasks/<int:public_id>/block", methods=["GET", "POST"])
@staff_only
def block(public_id: int):
    task = _editable_task(public_id)
    form = ActionForm()

    if form.validate_on_submit():
        if form.motivo.data:
            return _run(
                task,
                lambda: service.block_task(task, form.motivo.data, actor=current_actor())
                or "La tarea quedó bloqueada.",
            )

        form.motivo.errors = ["Escribe qué la bloquea."]

    return _confirm(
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
    task = _editable_task(public_id)
    RowForm().validate()

    return _run(
        task,
        lambda: service.unblock_task(task, actor=current_actor())
        or "La tarea ya no está bloqueada.",
    )


@bp.post("/tasks/<int:public_id>/follow")
@staff_only
def follow(public_id: int):
    task = _visible_task(public_id)
    form = RowForm()
    form.validate()
    service.set_following(task, form.valor.data == "si", user=current_actor())
    db.session.commit()

    return redirect(_url(task))


# --- Lista de verificación -------------------------------------------------------------------


@bp.post("/tasks/<int:public_id>/steps/add")
@staff_only
def step_add(public_id: int):
    task = _editable_task(public_id)
    form = TextForm()
    form.validate()

    def operation():
        service.add_step(task, form.texto.data, actor=current_actor())

    return _run(task, operation, anchor="verificacion")


@bp.post("/tasks/<int:public_id>/steps/<int:step_id>/toggle")
@staff_only
def step_toggle(public_id: int, step_id: int):
    task = _editable_task(public_id)
    form = RowForm()
    form.validate()

    def operation():
        service.set_step(task, step_id, form.valor.data == "si", actor=current_actor())

    return _run(task, operation, anchor="verificacion")


@bp.post("/tasks/<int:public_id>/steps/<int:step_id>/remove")
@staff_only
def step_remove(public_id: int, step_id: int):
    task = _editable_task(public_id)
    RowForm().validate()

    def operation():
        service.remove_step(task, step_id, actor=current_actor())

    return _run(task, operation, anchor="verificacion")


# --- Comentarios y archivos ------------------------------------------------------------------


@bp.post("/tasks/<int:public_id>/comments")
@staff_only
def comment_add(public_id: int):
    """Comenta quien ve el proyecto. Los archivos del mismo envío cuelgan del comentario: si
    alguno falla, no se guarda ni el comentario."""
    task = _visible_task(public_id)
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

            return redirect(_url(task))

        # Se vuelve a la página con lo que ya se había escrito.
        form.contenido.errors = [str(error)]

        return _render_detail(task, form)
    except Exception:
        db.session.rollback()
        discard_files(paths)

        raise

    flash("Comentario publicado.", "success")

    return redirect(_url(task, f"comentario-{comment.id}"))


@bp.route("/tasks/<int:public_id>/comments/<int:comment_id>/edit", methods=["GET", "POST"])
@staff_only
def comment_edit(public_id: int, comment_id: int):
    task = _visible_task(public_id)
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

            return redirect(_url(task, f"comentario-{comment_id}"))

    return render_template(
        "tasks/comment_edit.html",
        task=task,
        project=task.proyecto,
        form=form,
        max_comment=MAX_COMMENT_LENGTH,
        back=_url(task, f"comentario-{comment_id}"),
    )


@bp.route("/tasks/<int:public_id>/comments/<int:comment_id>/delete", methods=["GET", "POST"])
@staff_only
def comment_delete(public_id: int, comment_id: int):
    task = _visible_task(public_id)
    comment = _comment_or_404(task, comment_id)

    if not can_delete_comment(current_user, comment):
        abort(403)

    form = FlaskForm()

    if form.validate_on_submit():
        return _run(
            task,
            lambda: delete_comment(task, comment_id, actor=current_actor())
            or "Comentario eliminado.",
            anchor="actividad",
        )

    return _confirm(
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
    task = _visible_task(public_id)

    return save_files(
        lambda: add_task_files(
            task, request.files.getlist("archivos"), actor=current_actor()
        ),
        _url(task, "archivos"),
    )


# --- Piezas comunes --------------------------------------------------------------------------


def _number_form() -> NumberForm:
    """El token CSRF ya se comprobó; el valor lo valida el servicio."""
    form = NumberForm()
    form.validate()

    return form


def _run(task, operation, *, anchor: str | None = None):
    """Ejecuta una acción y vuelve a la tarea."""
    try:
        message = operation()
        db.session.commit()
    except ProjectRuleError as error:
        db.session.rollback()
        flash(str(error), "error")
    else:
        if message:
            flash(message, "success")

    return redirect(_url(task, anchor))


def _confirm(task, form, *, anchor: str | None = None, **texts):
    return render_template(
        "projects/confirm.html",
        project=task.proyecto,
        task=task,
        form=form,
        back=_url(task, anchor),
        **texts,
    )
