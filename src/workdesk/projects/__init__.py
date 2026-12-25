from flask import Blueprint

from .access import require_module_on

# Proyectos del personal (docs/06, RN-190 a RN-192). Un proyecto no cambia nada de los tickets.
bp = Blueprint("projects", __name__, url_prefix="/projects")
bp.before_request(require_module_on)


from . import content_routes as content_routes
from . import data_routes as data_routes
from . import routes as routes
from . import saved_view_routes as saved_view_routes
from . import settings_routes as settings_routes
from . import view_routes as view_routes
