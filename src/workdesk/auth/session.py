import hashlib
from datetime import datetime

from flask import current_app, g, request, session
from sqlalchemy.orm import joinedload

from .. import settings
from ..configuration import value_of
from ..extensions import db
from ..models import User

SESSION_STARTED_KEY = "session_started_at"
SESSION_ACTIVITY_KEY = "session_last_activity"

# Rutas técnicas que no cuentan como actividad del usuario
# ni deben provocar la expiración de su sesión.
EXEMPT_ENDPOINTS = frozenset({"static", "system.health"})


def is_sessionless_request() -> bool:
    """Una petición que no necesita saber quién es la persona: un archivo estático,
    `/health` o una URL que no corresponde a ninguna ruta (`endpoint` es `None`).

    En ellas nada lee `current_user`, porque leerlo carga al usuario y con él la
    protección de la sesión (`session_protection = "strong"`): las herramientas del
    navegador piden sus propios archivos (`/.well-known/appspecific/...`, los `.map`) con el
    User-Agent real aunque emulen un celular, y con la cookie de la página. Si esas peticiones
    cargaran al usuario, cerrarían la sesión de quien está probando la vista móvil. Además,
    un archivo estático no consulta la base de datos.
    """
    return request.endpoint is None or request.endpoint in EXEMPT_ENDPOINTS

# Consultas que el navegador hace solo, sin que la persona haga nada (hoy, el contador de
# la campana de notificaciones, cada 30 segundos). Se comprueban como cualquier petición:
# una sesión expirada no recibe datos. Pero no cuentan como actividad: si contaran, una
# pestaña abandonada renovaría la sesión sin parar y el límite de inactividad nunca se
# aplicaría (RNF-013).
PASSIVE_ENDPOINTS = frozenset(
    {"notifications.unread_count", "tasks.project_news", "tasks.task_news"}
)

# Pantalla donde se cambia la contraseña. Un usuario con cambio obligatorio
# pendiente solo puede acceder a ella, cerrar sesión y a las rutas técnicas.
PASSWORD_CHANGE_ENDPOINT = "account.change_password"
PASSWORD_CHANGE_ALLOWED_ENDPOINTS = EXEMPT_ENDPOINTS | {
    PASSWORD_CHANGE_ENDPOINT,
    "auth.logout",
}

# La sesión queda atada al navegador y a la conexión que iniciaron sesión
# (`session_protection = "strong"`): si cambian, Flask-Login la descarta, así una cookie
# robada no sirve desde otro equipo. «Debes iniciar sesión» confundiría a quien estaba
# dentro hace un momento (por ejemplo, al emular un celular en las herramientas del
# navegador, que cambia el User-Agent): el login le dice qué pasó.
SESSION_PROTECTED_MESSAGE = (
    "Tu sesión se cerró porque cambió el navegador o la conexión desde la que entraste. "
    "Inicia sesión nuevamente."
)


def note_session_protected(sender, **extra) -> None:
    """Receptor de la señal `session_protected` de Flask-Login: anota que esta petición
    perdió una sesión iniciada por haber cambiado de navegador o de conexión.

    Flask-Login también la emite con una sesión anónima que guarda algo (el token CSRF del
    formulario de login, un aviso pendiente): eso no es una sesión perdida y no se anota.
    Como al emitirla ya borró la identidad de la sesión, se mira la cookie tal como llegó.

    Deja en el log qué petición fue y con qué navegador llegó, para saber cuál trajo otra
    huella. Nunca la cookie."""
    sent = current_app.session_interface.open_session(current_app, request)

    if not sent or "_user_id" not in sent:
        return

    g.session_protection_tripped = True
    current_app.logger.warning(
        "Sesión descartada por cambio de navegador o conexión: %s %r, ip=%s, navegador=%r",
        request.method,
        request.path,
        request.remote_addr,
        request.user_agent.string[:255],
    )


def session_identifier() -> str:
    """La huella de la sesión (`session_protection = "strong"`): la IP de la conexión y el
    navegador con los que se inició sesión.

    Sustituye a la de Flask-Login, que toma la IP de la cabecera `X-Forwarded-For` si
    viene: la escribe cualquiera, así que quien robara una cookie podía imitar la huella
    de la víctima con solo copiar su IP en esa cabecera. WorkDesk no se sirve detrás de un
    proxy (es local o de intranet): la dirección fiable es la de la conexión, la misma que
    guarda el registro de accesos (`auth/events.py`). Nunca se guarda en claro: la cookie
    lleva solo el resumen."""
    address = request.remote_addr or ""
    browser = request.headers.get("User-Agent", "")

    return hashlib.sha512(f"{address}|{browser}".encode()).hexdigest()


def login_message(message: str) -> str:
    """El aviso del login (`localize_callback` de Flask-Login)."""
    return SESSION_PROTECTED_MESSAGE if g.get("session_protection_tripped") else message


def load_user(session_id: str) -> User | None:
    user_id, separator, token_version = session_id.partition(":")

    if not separator:
        return None

    try:
        user_pk = int(user_id)
        session_token_version = int(token_version)
    except (TypeError, ValueError):
        return None

    # El rol se trae en la misma consulta: casi toda pantalla lo consulta (menú, políticas)
    # y cargarlo aparte costaba una consulta más en cada petición. Solo aquí y no en el
    # modelo, para no cambiar las consultas de usuarios que bloquean filas o filtran por rol.
    user = db.session.get(User, user_pk, options=[joinedload(User.rol)])

    if user is None or not user.activo:
        return None

    if user.token_version != session_token_version:
        return None

    return user


def start_session_clock(now: datetime) -> None:
    """Registra el inicio de la sesión y su primera actividad."""
    timestamp = now.timestamp()

    session[SESSION_STARTED_KEY] = timestamp
    session[SESSION_ACTIVITY_KEY] = timestamp


def touch_session(now: datetime) -> None:
    session[SESSION_ACTIVITY_KEY] = now.timestamp()


def session_has_expired(now: datetime) -> bool:
    """Indica si la sesión superó la inactividad o la duración máxima.

    Una sesión autenticada sin marcas de tiempo válidas se considera
    expirada: se prefiere pedir un nuevo login a aceptar una sesión
    cuya antigüedad no se puede comprobar.
    """
    started_at = session.get(SESSION_STARTED_KEY)
    last_activity = session.get(SESSION_ACTIVITY_KEY)

    if not isinstance(started_at, (int, float)):
        return True

    if not isinstance(last_activity, (int, float)):
        return True

    idle_limit = value_of(settings.SESSION_IDLE_MINUTES) * 60
    max_limit = value_of(settings.SESSION_MAX_HOURS) * 3600

    current = now.timestamp()

    return (
        current - last_activity > idle_limit
        or current - started_at > max_limit
    )
