"""Qué proyecto pide cada ruta y si la persona puede verlo o gestionarlo.

Quien no puede verlo recibe un 404, como si no existiera; quien lo ve y no puede hacer esa
acción, un 403 (docs/03, sección 17 bis).
"""

from flask import abort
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
