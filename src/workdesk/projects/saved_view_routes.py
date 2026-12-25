"""Guardar una vista de un proyecto con sus filtros, y cambiarla o eliminarla (docs/06, RN-197).

Lo que se guarda son los filtros de `volver`, la dirección desde la que se pidió: `return_url` ya
comprueba que sea una vista de este mismo proyecto.
"""

from urllib.parse import parse_qsl, urlsplit

from flask import abort, flash, redirect, render_template, url_for
from flask_login import current_user
from flask_wtf import FlaskForm
from werkzeug.datastructures import MultiDict

from ..extensions import db
from ..models import ViewKind
from ..models.vista_guardada import MAX_VIEW_NAME_LENGTH
from ..security import can_change_saved_view, can_manage_project, current_actor
from . import bp
from .access import return_url, staff_only, visible_project
from .base import ProjectDataError, ProjectRuleError
from .forms import RowForm, SavedViewForm
from .saved_views import (
    ENDPOINTS,
    delete_view,
    get_saved_view,
    rename_view,
    replace_params,
    save_view,
    saved_view_url,
    view_params,
)


@bp.route("/<int:public_id>/views/new", methods=["GET", "POST"])
@staff_only
def view_new(public_id: int):
    project = visible_project(public_id)
    kind, params = _asked_view(project)
    form = SavedViewForm()
    can_share = can_manage_project(current_user, project) and not project.solo_lectura

    return _view_page(
        project,
        form,
        lambda: save_view(
            project,
            form.nombre.data,
            kind=kind,
            params=params,
            shared=can_share and form.compartida.data,
            actor=current_actor(),
        ),
        "guardada",
        heading="Guardar vista",
        hint="Con los filtros, el orden y las columnas que se ven ahora.",
        can_share=can_share,
    )


@bp.route("/<int:public_id>/views/<int:view_id>/edit", methods=["GET", "POST"])
@staff_only
def view_edit(public_id: int, view_id: int):
    project = visible_project(public_id)
    view = _changeable_view(project, view_id)
    form = SavedViewForm(obj=view)

    return _view_page(
        project,
        form,
        lambda: rename_view(project, view, form.nombre.data) or view,
        "actualizada",
        heading="Cambiar el nombre",
        hint=view.nombre,
        can_share=False,
    )


def _view_page(project, form: SavedViewForm, save, done: str, **context):
    back = return_url(project) or url_for("projects.list_page", public_id=project.public_id)

    if form.validate_on_submit():
        try:
            view = save()
            db.session.commit()
        except ProjectDataError as error:
            db.session.rollback()
            form.add_problems(error)
        except ProjectRuleError as error:
            db.session.rollback()
            flash(str(error), "error")

            return redirect(back)
        else:
            flash(f"Vista «{view.nombre}» {done}.", "success")

            return redirect(saved_view_url(project, view))

    return render_template(
        "projects/saved_view_form.html",
        project=project,
        form=form,
        back=back,
        max_name=MAX_VIEW_NAME_LENGTH,
        **context,
    )


@bp.post("/<int:public_id>/views/<int:view_id>/update")
@staff_only
def view_update(public_id: int, view_id: int):
    """Guarda en la vista los filtros que se ven ahora."""
    project = visible_project(public_id)
    view = _changeable_view(project, view_id)
    RowForm().validate()
    kind, params = _asked_view(project)

    if kind != view.vista:
        abort(400)

    try:
        replace_params(project, view, params)
        db.session.commit()
    except ProjectRuleError as error:
        db.session.rollback()
        flash(str(error), "error")

        return redirect(return_url(project))

    flash(f"Vista «{view.nombre}» actualizada.", "success")

    return redirect(saved_view_url(project, view))


@bp.route("/<int:public_id>/views/<int:view_id>/delete", methods=["GET", "POST"])
@staff_only
def view_delete(public_id: int, view_id: int):
    project = visible_project(public_id)
    view = _changeable_view(project, view_id)
    form = FlaskForm()
    back = url_for(ENDPOINTS[view.vista], public_id=public_id)

    if form.validate_on_submit():
        try:
            delete_view(project, view)
            db.session.commit()
        except ProjectRuleError as error:
            db.session.rollback()
            flash(str(error), "error")
        else:
            flash(f"Vista «{view.nombre}» eliminada.", "success")

        return redirect(back)

    return render_template(
        "projects/confirm.html",
        project=project,
        form=form,
        back=return_url(project) or back,
        heading="Eliminar vista",
        message=f"«{view.nombre}» deja de estar en la lista"
        + (" para todo el proyecto" if view.compartida else "")
        + ". Las tareas no cambian.",
        button="Eliminar vista",
        danger=True,
    )


def _asked_view(project) -> tuple[ViewKind, dict]:
    """Qué vista y con qué filtros se pidió guardar."""
    target = urlsplit(return_url(project) or "")

    for kind, endpoint in ENDPOINTS.items():
        if target.path == url_for(endpoint, public_id=project.public_id):
            return kind, view_params(project, kind, MultiDict(parse_qsl(target.query)))

    abort(400)


def _changeable_view(project, view_id: int):
    view = get_saved_view(project, view_id, current_actor())

    if view is None:
        abort(404)

    if not can_change_saved_view(current_user, view, project):
        abort(403)

    return view
