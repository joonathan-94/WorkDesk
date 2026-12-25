from flask import Blueprint

# Los activos tecnológicos (EVO-17). El personal los gestiona; cada persona ve los suyos en
# «Mi cuenta» (docs/06, RN-186).
bp = Blueprint("assets", __name__, url_prefix="/assets")

from . import routes as routes
