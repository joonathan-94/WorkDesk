"""El log técnico de WorkDesk (`instance/logs`), con rotación por tamaño.

**Un archivo por proceso.** El servidor web y el planificador (`run-scheduler`) son dos
procesos que viven a la vez. Si escribieran el mismo archivo, en Windows la rotación
fallaría: renombrar un archivo que otro proceso tiene abierto da `PermissionError`, el
log seguiría creciendo sin límite (RNF-036) y se perderían archivos de la rotación
(reproducido: dos procesos escribiendo a la vez provocaron 16 rotaciones fallidas). Por
eso el servidor web escribe `workdesk.log` y el planificador `scheduler.log`.

**El archivo se abre al escribir, no al arrancar** (`delay=True`). Los comandos de un
momento (`seed-roles`, `sla-status`...) crean la aplicación y casi nunca escriben en el
log: así no lo mantienen abierto mientras el servidor web intenta rotarlo.

**Cada línea dice a qué petición y a qué cuenta pertenece** (RNF-035): `req=` es un
identificador corto que se genera al empezar cada petición y `user=` el número de la cuenta
que tiene la sesión abierta. Con el identificador se agrupa lo que una misma petición
escribió (el aviso previo y la traza de un error) y con el número se sabe quién la hizo, sin
nombres ni correos: son datos personales que el log no necesita. Fuera de una petición (el
planificador, un comando) ambos valen `-`.
"""

import logging
import secrets
from contextlib import suppress
from logging.handlers import RotatingFileHandler
from pathlib import Path

from flask import Flask, g, has_request_context, session

APP_LOG_FILE = "workdesk.log"
SCHEDULER_LOG_FILE = "scheduler.log"

LOG_FORMAT = (
    "%(asctime)s | %(levelname)s | %(name)s | req=%(request_id)s user=%(user_id)s | %(message)s"
)

NO_CONTEXT = "-"


def assign_request_id() -> None:
    """Le da a la petición su identificador (`before_request`).

    Siempre se genera aquí: uno que llegara en una cabecera lo escribe cualquiera, y con un
    salto de línea podría falsificar líneas del log."""
    g.request_id = secrets.token_hex(6)


def session_user_id() -> str:
    """El número de la cuenta de la sesión, leído de la cookie sin tocar la base de datos.

    Un log no puede consultar nada: si lo que se anota es justo un fallo de la base, la
    consulta volvería a fallar dentro del propio registro. La sesión guarda `id:versión`."""
    user_id = str(session.get("_user_id", "")).partition(":")[0]

    return user_id if user_id.isascii() and user_id.isdigit() else NO_CONTEXT


class RequestContextFilter(logging.Filter):
    """Añade a cada registro el identificador de la petición y la cuenta de la sesión."""

    def filter(self, record: logging.LogRecord) -> bool:
        record.request_id = record.user_id = NO_CONTEXT

        # Registrar nunca puede fallar por el contexto: si algo no se puede leer, queda «-».
        if has_request_context():
            with suppress(Exception):
                record.request_id = g.get("request_id", NO_CONTEXT)
                record.user_id = session_user_id()

        return True


def configure_logging(app: Flask) -> None:
    """Envía el log de la aplicación a `instance/logs/workdesk.log`."""
    use_log_file(app, APP_LOG_FILE)


def use_log_file(app: Flask, file_name: str) -> None:
    """Hace que este proceso escriba su log en `instance/logs/<file_name>`.

    Reemplaza el archivo anterior (si lo había) y es idempotente. En los tests no hace
    nada: la suite no escribe en `instance/`.
    """
    if app.config.get("TESTING"):
        return

    log_file = (log_directory(app) / file_name).resolve()

    for handler in list(app.logger.handlers):
        if not isinstance(handler, RotatingFileHandler):
            continue

        if Path(handler.baseFilename) == log_file:
            return

        app.logger.removeHandler(handler)
        handler.close()

    log_level = getattr(logging, app.config["LOG_LEVEL"], logging.INFO)

    file_handler = RotatingFileHandler(
        log_file,
        maxBytes=app.config["LOG_MAX_BYTES"],
        backupCount=app.config["LOG_BACKUP_COUNT"],
        encoding="utf-8",
        delay=True,
    )
    file_handler.setLevel(log_level)
    file_handler.setFormatter(logging.Formatter(LOG_FORMAT))
    file_handler.addFilter(RequestContextFilter())

    app.logger.setLevel(log_level)
    app.logger.addHandler(file_handler)


def log_directory(app: Flask) -> Path:
    """`instance/logs`, salvo que la configuración diga otra (`LOG_DIR`, la usan los tests)."""
    directory = Path(app.config.get("LOG_DIR") or Path(app.instance_path) / "logs")
    directory.mkdir(parents=True, exist_ok=True)

    return directory
