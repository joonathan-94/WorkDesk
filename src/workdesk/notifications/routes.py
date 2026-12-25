"""Pantallas del centro de notificaciones (docs/11, UI-008). Las reglas están en
`notifications/service.py`; aquí solo se orquesta.

Las ven los cuatro roles, cada uno las suyas: todas las consultas filtran por el
usuario de la sesión y la notificación de otra persona responde 404, igual que una
que no existe. Todo lo que cambia algo es POST con CSRF (también «abrir», que marca
como leída: un GET no debe cambiar nada).
"""

from flask import abort, jsonify, redirect, render_template, request, url_for
from flask_login import login_required

from ..assets.lifecycle import CYCLE_REVIEW, CYCLE_WARRANTY
from ..extensions import db
from ..models import Notificacion, NotificationEvent
from ..models.notificacion import TASK_NOTIFICATION_EVENTS
from ..query_params import page_arg
from ..security import current_actor
from . import bp
from .service import (
    VALID_VIEWS,
    VIEW_ALL,
    count_notifications,
    count_unread,
    list_notifications,
    mark_all_as_read,
    mark_as_read,
)

LIST_ENDPOINT = "notifications.list_notifications_page"

_ASSET_LISTS = {
    NotificationEvent.ACTIVO_VIDA_UTIL_CUMPLIDA: CYCLE_REVIEW,
    NotificationEvent.ACTIVO_GARANTIA_POR_VENCER: CYCLE_WARRANTY,
}


@bp.get("")
@login_required
def list_notifications_page():
    user = current_actor()
    view = _view()
    pagination = list_notifications(user, view=view, page=_page())

    return render_template(
        "notifications/list.html",
        pagination=pagination,
        view=view,
        counts=count_notifications(user),
    )


@bp.post("/<int:notification_id>/read")
@login_required
def read_notification(notification_id: int):
    """Marca una notificación como leída y vuelve al listado donde estaba."""
    if mark_as_read(current_actor(), notification_id) is None:
        abort(404)

    db.session.commit()

    return _back_to_list()


@bp.post("/<int:notification_id>/open")
@login_required
def open_notification(notification_id: int):
    """Marca la notificación como leída y abre su ticket, su activo o su tarea (o vuelve al
    listado si es un aviso general). Si el usuario ya no puede verlo, lo rechaza la propia pantalla:
    abrirlo no es un permiso."""
    notification = mark_as_read(current_actor(), notification_id)

    if notification is None:
        abort(404)

    target = _target(notification)
    db.session.commit()

    return _back_to_list() if target is None else redirect(target)


def _target(notification: Notificacion) -> str | None:
    if notification.ticket is not None:
        return url_for(
            "tickets.detail",
            public_id=notification.ticket.public_id,
            _anchor=None if notification.tarea_id is None else "tareas",
        )

    if notification.activo_id is not None:
        return url_for("assets.detail", asset_id=notification.activo_id)

    if notification.tarea is not None:
        return url_for("tasks.detail", public_id=notification.tarea.public_id)

    if notification.tipo_evento in TASK_NOTIFICATION_EVENTS:
        return url_for("projects.index")

    # Un aviso de varios activos abre el inventario ya filtrado.
    cycle = _ASSET_LISTS.get(notification.tipo_evento)

    return url_for("assets.list_assets_page", ciclo=cycle) if cycle else None


@bp.post("/read-all")
@login_required
def read_all_notifications():
    mark_all_as_read(current_actor())
    db.session.commit()

    return _back_to_list()


@bp.get("/unread-count")
@login_required
def unread_count():
    """El número de notificaciones sin leer, en JSON, para la campana.

    La consulta el navegador cada 30 segundos (docs/10, sección 89); además, el
    contador se actualiza al navegar entre páginas. No se guarda en caché.
    """
    response = jsonify(unread=count_unread(current_actor()))
    response.headers["Cache-Control"] = "no-store"

    return response


# --- Piezas comunes -----------------------------------------------------------


def _view() -> str:
    view = request.values.get("vista", VIEW_ALL)

    return view if view in VALID_VIEWS else VIEW_ALL


def _page() -> int:
    # Los botones de la lista mandan la página en el formulario; la lista, en la URL.
    return page_arg(source=request.values)


def _back_to_list():
    """Vuelve al listado, con el filtro y la página en que estaba la persona."""
    return redirect(
        url_for(
            LIST_ENDPOINT,
            vista=_view() if _view() != VIEW_ALL else None,
            page=_page() if _page() > 1 else None,
        )
    )
