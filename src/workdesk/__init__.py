import os

from flask import Flask, request
from flask_login.signals import session_protected

from .account import bp as account_bp
from .account.service import theme_context
from .admin import bp as admin_bp
from .assets import bp as assets_bp
from .auth import bp as auth_bp
from .auth.session import (
    load_user,
    login_message,
    note_session_protected,
    session_identifier,
)
from .catalogs import bp as catalogs_bp
from .cli import register_commands
from .config import Config
from .configuration import forget_cached_settings
from .database import configure_database
from .errors import register_error_handlers
from .extensions import csrf, db, login_manager, migrate
from .formatting import (
    format_duration,
    format_elapsed,
    format_size,
    local_datetime,
    percent_step,
    reading_time,
)
from .groups import bp as groups_bp
from .knowledge import bp as knowledge_bp
from .logging_config import assign_request_id, configure_logging
from .main import bp as main_bp
from .navigation import layout_context, user_initials
from .notifications import bp as notifications_bp
from .projects import bp as projects_bp
from .query_params import IdConverter
from .reassignment import bp as reassignment_bp
from .reports import bp as reports_bp
from .responses import register_fetch_redirects
from .security import can_manage_users
from .security.headers import register_security_headers
from .security.request_checks import register_request_checks
from .security.startup import (
    session_cookie_name,
    startup_problems,
    startup_warnings,
    storage_problems,
)
from .settings import validate_settings
from .sla import bp as sla_bp
from .sla.periods import sla_enabled
from .static_assets import register_static_caching
from .system import bp as system_bp
from .tickets import bp as tickets_bp
from .tickets.attachments import upload_request_limit
from .tickets.storage import MAX_FILES_PER_REQUEST
from .users import bp as users_bp
from .workload import bp as workload_bp


def create_app(
    config_overrides: dict[str, object] | None = None,
) -> Flask:
    app = Flask(__name__)
    # Antes de registrar ninguna ruta: el `<int:...>` de todas ellas queda acotado a lo que
    # cabe en un id de PostgreSQL (`query_params.py`); fuera de rango, 404.
    app.url_map.converters["int"] = IdConverter
    app.config.from_object(Config)

    if config_overrides:
        app.config.update(config_overrides)

    _validate_required_config(app)
    _check_startup_safety(app, config_overrides or {})
    validate_settings(app.config)
    _configure_storage(app)
    configure_logging(app)
    _warn_about_risky_config(app)

    # El motor de la base con su reserva de conexiones y sus tiempos máximos (`database.py`).
    configure_database(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    # El primer gancho: todo lo que cualquier otro escriba en el log ya lleva el identificador.
    app.before_request(assign_request_id)
    # Cada petición empieza sin lo que otra leyó de la configuración. Con un app context por
    # petición (producción) no haría falta, pero `g` pertenece al app context: si hay uno
    # abierto durante varias peticiones (los tests, un proceso largo), la caché sobreviviría.
    app.before_request(forget_cached_settings)
    # Antes que la protección CSRF: ella lee el formulario, y con él el cuerpo entero, así
    # que el tope de la subida debe estar puesto antes de que llegue.
    _limit_upload_requests(app)
    # Después del tope (también lee el formulario): una petición con un carácter que
    # PostgreSQL no admite se rechaza antes de que nada la lea (`security/request_checks.py`).
    register_request_checks(app)
    csrf.init_app(app)

    login_manager.session_protection = "strong"
    # Flask-Login no ofrece una forma pública de cambiar la huella; el atributo existe desde
    # la 0.6 y `tests/test_session_fingerprint.py` falla si una versión nueva lo quita.
    login_manager._session_identifier_generator = session_identifier
    login_manager.user_loader(load_user)
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Debes iniciar sesión para acceder."
    login_manager.login_message_category = "warning"
    login_manager.localize_callback = login_message
    session_protected.connect(note_session_protected)

    register_commands(app)
    register_error_handlers(app)
    register_security_headers(app)
    # Lo que el JavaScript propio envía por su cuenta recibe la redirección como dato.
    register_fetch_redirects(app)
    # Los estáticos llevan la huella de su contenido y se guardan un año (`static_assets.py`).
    register_static_caching(app)

    app.register_blueprint(auth_bp)
    app.register_blueprint(account_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(assets_bp)
    app.register_blueprint(catalogs_bp)
    app.register_blueprint(groups_bp)
    app.register_blueprint(knowledge_bp)
    app.register_blueprint(workload_bp)
    app.register_blueprint(reassignment_bp)
    app.register_blueprint(reports_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(notifications_bp)
    app.register_blueprint(projects_bp)
    app.register_blueprint(sla_bp)
    app.register_blueprint(system_bp)
    app.register_blueprint(tickets_bp)
    app.register_blueprint(users_bp)

    _register_template_helpers(app)

    return app


def _register_template_helpers(app: Flask) -> None:
    """Los filtros y los valores que reciben todas las plantillas."""
    app.add_template_filter(local_datetime, "local_datetime")
    # Minutos como «1 h 30 min» (los objetivos de SLA).
    app.add_template_filter(format_duration, "duration")
    # Segundos de reloj como «3 h 42 min» o «2 d 19 h» (los reportes).
    app.add_template_filter(format_elapsed, "elapsed")
    app.add_template_filter(format_size, "filesize")
    app.add_template_filter(reading_time, "reading_time")
    # El largo de una barra como clase de `static/css/sizes.css` (sin estilos en línea).
    app.add_template_filter(percent_step, "pct")
    # Iniciales de una persona para el avatar de un comentario.
    app.add_template_filter(user_initials, "initials")

    # Las plantillas consultan las políticas para decidir qué mostrar. Eso
    # es solo presentación: la autorización real se aplica en las rutas.
    app.context_processor(lambda: {"can_manage_users": can_manage_users})
    # Como función y no como valor: solo las pantallas que muestran el SLA consultan
    # la configuración (el inicio de sesión o una página de error, no).
    app.context_processor(lambda: {"sla_enabled": sla_enabled})
    app.context_processor(layout_context)
    app.context_processor(theme_context)


def _validate_required_config(app: Flask) -> None:
    required_config = (
        "SECRET_KEY",
        "SQLALCHEMY_DATABASE_URI",
    )

    missing_config = [
        key
        for key in required_config
        if not app.config.get(key)
    ]

    if missing_config:
        missing_names = ", ".join(missing_config)

        raise RuntimeError(
            f"Falta configuración obligatoria: {missing_names}"
        )


def _check_startup_safety(app: Flask, overrides: dict) -> None:
    """No arranca con una configuración insegura (ver `security/startup.py`)."""
    problems = startup_problems(app.config, debug=app.debug)

    if problems:
        raise RuntimeError(" ".join(problems))

    if "SESSION_COOKIE_NAME" not in overrides:
        app.config["SESSION_COOKIE_NAME"] = session_cookie_name(
            bool(app.config.get("SESSION_COOKIE_SECURE"))
        )


def _warn_about_risky_config(app: Flask) -> None:
    if app.config.get("TESTING"):
        return

    for warning in startup_warnings(app.config):
        app.logger.warning(warning)


def _configure_storage(app: Flask) -> None:
    if not app.config.get("UPLOADS_DIR"):
        app.config["UPLOADS_DIR"] = os.path.join(app.instance_path, "uploads")

    if not app.config.get("BACKUPS_DIR"):
        app.config["BACKUPS_DIR"] = os.path.join(app.instance_path, "backups")

    # La última pasada del planificador, para la pantalla de estado (`system/heartbeat.py`).
    if not app.config.get("SCHEDULER_HEARTBEAT_FILE"):
        app.config["SCHEDULER_HEARTBEAT_FILE"] = os.path.join(app.instance_path, "scheduler-heartbeat.json")

    problems = storage_problems(
        uploads_dir=app.config["UPLOADS_DIR"],
        backups_dir=app.config["BACKUPS_DIR"],
        static_dir=app.static_folder,
    )

    if problems:
        raise RuntimeError(" ".join(problems))

    # Tope general de cualquier petición, calculado con el valor inicial. Las que suben
    # archivos usan el valor vigente de la configuración (`_limit_upload_requests`).
    app.config["MAX_CONTENT_LENGTH"] = (
        app.config["UPLOAD_MAX_BYTES"] * MAX_FILES_PER_REQUEST + 1024 * 1024
    )


def _limit_upload_requests(app: Flask) -> None:
    """Pone a las peticiones que suben archivos el tope del tamaño vigente.

    El Administrador puede cambiar el tamaño máximo de un archivo sin reiniciar la
    aplicación, así que el tope de Flask (que se fija al iniciar) no basta: un máximo bajado
    de 10 MB a 2 MB seguiría dejando entrar cuerpos de 51 MB. Solo se consulta la
    configuración en las peticiones `multipart`, las únicas que llevan archivos.
    """

    @app.before_request
    def limit_upload_size():
        if request.method == "POST" and request.mimetype == "multipart/form-data":
            request.max_content_length = upload_request_limit()
