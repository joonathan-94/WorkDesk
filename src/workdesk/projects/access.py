"""Qué proyecto pide cada ruta y si la persona puede verlo o gestionarlo.

Quien no puede verlo recibe un 404, como si no existiera; quien lo ve y no puede hacer esa
acción, un 403 (docs/03, sección 17 bis).
"""

import re
from urllib.parse import urlsplit

from flask import abort, request, url_for
from flask_login import current_user

from .. import settings
from ..configuration import value_of
from ..models import Proyecto
from ..security import STAFF_ROLES, can_manage_project, can_view_project, roles_required
from .queries import get_project

staff_only = roles_required(*STAFF_ROLES)


def require_module_on() -> None:
    """Con el módulo apagado sus pantallas no existen; los datos se conservan."""
    if not value_of(settings.PROJECTS_ENABLED):
        abort(404)


def visible_project(public_id: int) -> Proyecto:
    project = get_project(public_id)

    if project is None or not can_view_project(current_user, project):
        abort(404)

    return project


def managed_project(public_id: int) -> Proyecto:
    project = visible_project(public_id)

    if not can_manage_project(current_user, project):
        abort(403)

    return project


def return_url(project: Proyecto | None) -> str | None:
    """La vista desde la que se pidió la acción (`volver`), con sus filtros, o None: una de este
    mismo proyecto o «Mis tareas», que es la única para la tarea de un ticket (sin proyecto).

    No se acepta ninguna otra dirección: `volver` llega del
    navegador y no puede llevar a otro sitio. Con `#tarea-12` se conserva la tarea abierta en el
    panel lateral.
    """
    try:
        target = urlsplit(request.values.get("volver", ""))
    except ValueError:
        return None

    views = {url_for("my_tasks.index")}

    if project is not None:
        views |= {
            url_for(endpoint, public_id=project.public_id)
            for endpoint in (
                "projects.list_page",
                "projects.board_page",
                "projects.table_page",
                "projects.gantt_page",
            )
        }

    if target.scheme or target.netloc or target.path not in views:
        return None

    return (
        target.path
        + (f"?{target.query}" if target.query else "")
        + (f"#{target.fragment}" if re.fullmatch(r"tarea-\d{1,19}", target.fragment) else "")
    )
