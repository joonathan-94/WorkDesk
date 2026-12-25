"""Los archivos y el historial de un proyecto. Los archivos de sus tareas también se sirven
desde aquí."""

from datetime import UTC, datetime

from flask import abort, flash, redirect, render_template, request, url_for
from flask_login import current_user
from flask_wtf import FlaskForm

from .. import settings
from ..attached_files import (
    discard_files,
    download_response,
    preview_response,
    shown_file,
    zip_response,
)
from ..configuration import value_of
from ..extensions import db
from ..query_params import page_arg
from ..security import can_delete_attachment, current_actor
from ..tasks.files import (
    add_project_files,
    delete_file,
    get_file,
    list_project_files,
    project_archive,
)
from ..tickets.storage import MAX_FILES_PER_REQUEST, allowed_extensions, file_kinds
from . import bp
from .access import staff_only, visible_project
from .base import ProjectRuleError, full_name
from .history import project_events, shown_event
from .routes import page_context

FILES = "projects.files_page"


@bp.get("/<int:public_id>/files")
@staff_only
def files_page(public_id: int):
    project = visible_project(public_id)

    return render_template(
        "projects/files.html",
        **page_context(project),
        files=file_rows(list_project_files(project), project),
        form=FlaskForm(),
        **upload_context(),
    )


@bp.post("/<int:public_id>/files/add")
@staff_only
def file_add(public_id: int):
    """Quien ve el proyecto puede adjuntar, como quien ve un ticket."""
    project = visible_project(public_id)

    return save_files(
        lambda: add_project_files(
            project, request.files.getlist("archivos"), actor=current_actor()
        ),
        url_for(FILES, public_id=public_id),
    )


@bp.get("/<int:public_id>/files/archive")
@staff_only
def files_archive(public_id: int):
    project = visible_project(public_id)

    try:
        archive, _count = project_archive(project)
    except ProjectRuleError as error:
        flash(str(error), "warning")

        return redirect(url_for(FILES, public_id=public_id))

    return zip_response(archive, f"{project.codigo}-archivos.zip")


@bp.get("/<int:public_id>/files/<int:file_id>/download")
@staff_only
def file_download(public_id: int, file_id: int):
    return download_response(_file_or_404(visible_project(public_id), file_id))


@bp.get("/<int:public_id>/files/<int:file_id>/preview")
@staff_only
def file_preview(public_id: int, file_id: int):
    return preview_response(_file_or_404(visible_project(public_id), file_id))


@bp.route("/<int:public_id>/files/<int:file_id>/delete", methods=["GET", "POST"])
@staff_only
def file_delete(public_id: int, file_id: int):
    project = visible_project(public_id)
    file = _file_or_404(project, file_id)

    if not can_delete_attachment(current_user, file):
        abort(403)

    if file.tarea is None:
        back = url_for(FILES, public_id=public_id)
    else:
        back = url_for("tasks.detail", public_id=file.tarea.public_id, _anchor="archivos")

    form = FlaskForm()

    if form.validate_on_submit():
        try:
            delete_file(project, file_id, actor=current_actor())
            db.session.commit()
        except ProjectRuleError as error:
            db.session.rollback()
            flash(str(error), "error")
        else:
            flash("Archivo eliminado.", "success")

        return redirect(back)

    return render_template(
        "projects/confirm.html",
        project=project,
        form=form,
        heading="Eliminar archivo",
        message=(
            f"«{file.nombre_original}» dejará de mostrarse y de poder descargarse. Se conserva, "
            "junto con quién lo eliminó y cuándo."
        ),
        button="Eliminar archivo",
        danger=True,
        back=back,
    )


@bp.get("/<int:public_id>/history")
@staff_only
def history_page(public_id: int):
    project = visible_project(public_id)
    pagination = project_events(project, page_arg())

    return render_template(
        "projects/history.html",
        **page_context(project),
        pagination=pagination,
        events=[shown_event(entry) for entry in pagination.items],
    )


# --- Piezas que también usa la página de una tarea ------------------------------------------


def upload_context() -> dict:
    """Lo que necesita el campo para adjuntar."""
    return {
        "file_kinds": file_kinds(),
        "max_files": MAX_FILES_PER_REQUEST,
        "max_upload": value_of(settings.UPLOAD_MAX_BYTES),
        "allowed_extensions": allowed_extensions(),
    }


def file_rows(files, project) -> list[dict]:
    """Cada archivo con cómo mostrarlo, de dónde viene y sus enlaces."""
    now = datetime.now(UTC)

    def url(action: str, file) -> str:
        return url_for(f"projects.file_{action}", public_id=project.public_id, file_id=file.id)

    return [
        {
            **shown_file(file),
            "download": url("download", file),
            "preview": url("preview", file),
            "delete": url("delete", file)
            if not project.solo_lectura and can_delete_attachment(current_user, file, now=now)
            else None,
            "origin": _origin(file),
        }
        for file in files
    ]


def _origin(file) -> str:
    if file.tarea is None:
        return "Del proyecto"

    if file.comentario is None:
        return f"De {file.tarea.codigo}"

    return f"Comentario de {full_name(file.subido_por)} en {file.tarea.codigo}"


def save_files(operation, back: str):
    """Guarda los archivos que adjunta `operation` y vuelve a `back`."""
    if not FlaskForm().validate_on_submit():
        abort(400)

    paths: list[str] = []

    try:
        files = operation()
        paths = [file.ruta_archivo for file in files]
        db.session.commit()
    except ProjectRuleError as error:
        db.session.rollback()
        flash(str(error), "error")
    except Exception:
        # Si la base de datos falla tras guardar los archivos, se borran.
        db.session.rollback()
        discard_files(paths)

        raise
    else:
        if not files:
            flash("Elige al menos un archivo.", "warning")
        elif len(files) == 1:
            flash("Archivo adjuntado.", "success")
        else:
            flash(f"{len(files)} archivos adjuntados.", "success")

    return redirect(back)


def _file_or_404(project, file_id: int):
    file = get_file(project, file_id)

    if file is None:
        abort(404)

    return file
