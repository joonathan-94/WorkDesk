from flask import Blueprint, abort

from .. import settings
from ..configuration import value_of

# Proyectos del personal (docs/06, RN-190 a RN-192). Un proyecto no cambia nada de los tickets.
bp = Blueprint("projects", __name__, url_prefix="/projects")


@bp.before_request
def _require_module_on() -> None:
    """Con el módulo apagado sus pantallas no existen; los datos se conservan."""
    if not value_of(settings.PROJECTS_ENABLED):
        abort(404)


from . import routes as routes
from . import settings_routes as settings_routes
