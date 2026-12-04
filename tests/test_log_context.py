"""Cada línea del log dice a qué petición y a qué cuenta pertenece, y nada secreto llega a él.

RNF-032 (las excepciones se registran) y RNF-035 (el contexto de los logs). El formato lo
define `src/workdesk/logging_config.py`: `req=` es un identificador que se genera al empezar
cada petición y `user=` el número de la cuenta de la sesión, sin nombres ni correos.
"""

import logging
import re

import pytest

from src.workdesk.logging_config import (
    APP_LOG_FILE,
    NO_CONTEXT,
    RequestContextFilter,
    configure_logging,
)
from tests.conftest import TEST_PASSWORD
from tests.ticket_helpers import login

LINE = re.compile(r"\| req=(?P<req>\S+) user=(?P<user>\S+) \|")
FORGED = "forjado-0123456789ab"


@pytest.fixture()
def logged(app, tmp_path):
    """La aplicación con su log a archivo (como fuera de los tests), en una carpeta
    temporal, y una ruta que falla a propósito. `app.logger` es global por nombre: al
    terminar se retiran los manejadores para no tocar a los demás tests."""
    app.config["TESTING"] = False
    app.instance_path = str(tmp_path)

    @app.route("/_prueba/falla", methods=["GET", "POST"])
    def _fails():
        app.logger.warning("antes de fallar")
        raise RuntimeError("detalle-interno-que-no-se-muestra")

    configure_logging(app)

    yield app

    from logging.handlers import RotatingFileHandler

    for handler in [h for h in app.logger.handlers if isinstance(h, RotatingFileHandler)]:
        app.logger.removeHandler(handler)
        handler.close()

    app.config["TESTING"] = True


def read_log(app, tmp_path):
    for handler in app.logger.handlers:
        handler.flush()

    return (tmp_path / "logs" / APP_LOG_FILE).read_text(encoding="utf-8")


def lines_with(text, fragment):
    return [line for line in text.splitlines() if fragment in line]


def test_a_line_written_during_a_request_has_its_request_id_and_account(
    logged, client, make_user, tmp_path
):
    technician = make_user("TECNICO", username="tecnico-log")
    login(client, technician)

    assert client.get("/admin").status_code == 403  # «Acceso denegado» deja un aviso

    (line,) = lines_with(read_log(logged, tmp_path), "Acceso denegado")
    context = LINE.search(line)

    assert re.fullmatch(r"[0-9a-f]{12}", context["req"])
    assert context["user"] == str(technician["id"])


def test_a_request_without_a_session_has_no_account(logged, client, tmp_path):
    client.get("/_prueba/falla")

    (line,) = lines_with(read_log(logged, tmp_path), "antes de fallar")

    assert LINE.search(line)["user"] == NO_CONTEXT
    assert re.fullmatch(r"[0-9a-f]{12}", LINE.search(line)["req"])


def test_everything_a_request_writes_shares_its_id_and_each_request_has_its_own(
    logged, client, tmp_path
):
    client.get("/_prueba/falla")
    client.get("/_prueba/falla")

    text = read_log(logged, tmp_path)
    before = [LINE.search(line)["req"] for line in lines_with(text, "antes de fallar")]
    failures = [LINE.search(line)["req"] for line in lines_with(text, "Exception on /_prueba/falla")]

    assert len(before) == len(failures) == 2
    assert before == failures  # el aviso y la traza de la misma petición se agrupan
    assert before[0] != before[1]


def test_a_line_written_outside_a_request_has_no_context(logged, tmp_path):
    logged.logger.warning("fuera de una petición")

    (line,) = lines_with(read_log(logged, tmp_path), "fuera de una petición")

    assert LINE.search(line)["req"] == NO_CONTEXT
    assert LINE.search(line)["user"] == NO_CONTEXT


def test_an_id_sent_by_the_browser_is_never_used(logged, client, tmp_path):
    # Un identificador de la cabecera lo escribe cualquiera: si se usara, quien quisiera
    # podría hacerse pasar por otra petición (o, con un salto de línea, falsificar líneas).
    client.get("/_prueba/falla", headers={"X-Request-ID": FORGED})

    text = read_log(logged, tmp_path)

    assert FORGED not in text


def test_an_unhandled_exception_is_logged_with_its_traceback_and_not_shown(
    logged, client, tmp_path
):
    # RNF-032: la traza queda en el log; RNF-033: la pantalla no dice nada técnico.
    response = client.get("/_prueba/falla")
    page = response.get_data(as_text=True)
    text = read_log(logged, tmp_path)

    assert response.status_code == 500
    assert "Traceback (most recent call last)" in text
    assert "RuntimeError: detalle-interno-que-no-se-muestra" in text
    assert "RuntimeError" not in page
    assert "detalle-interno" not in page
    assert "Traceback" not in page


def test_no_secret_reaches_the_log(logged, client, make_user, tmp_path):
    user = make_user("TECNICO", username="tecnico-secreto")
    secrets_sent = {
        "contraseña mala": "ClaveEquivocadaDeEjemplo-987",
        "contraseña de prueba": TEST_PASSWORD,
    }

    # Un inicio de sesión fallido, uno correcto, un cambio de contraseña equivocado, un
    # acceso denegado y un fallo del servidor con la contraseña en el cuerpo de la petición.
    login(client, user, password=secrets_sent["contraseña mala"])
    login(client, user)
    cookie = client.get_cookie("workdesk_session").value
    client.post(
        "/account/password",
        data={
            "current_password": "OtraClaveActualMala-555",
            "new_password": "NuevaClaveDeEjemplo-321",
            "confirm_password": "NuevaClaveDeEjemplo-321",
        },
    )
    client.get("/admin")
    client.post(
        "/_prueba/falla",
        data={"password": "ClaveEnElCuerpo-654", "csrf_token": "token-csrf-de-ejemplo"},
    )
    text = read_log(logged, tmp_path)

    for secret in (
        *secrets_sent.values(),
        "OtraClaveActualMala-555",
        "NuevaClaveDeEjemplo-321",
        "ClaveEnElCuerpo-654",
        "token-csrf-de-ejemplo",
        logged.config["SECRET_KEY"],
        cookie,
        "$argon2",
    ):
        assert secret not in text, f"el log contiene un secreto: {secret[:12]}..."


def test_the_filter_never_makes_a_log_call_fail(logged, monkeypatch):
    def broken():
        raise RuntimeError("la sesión no se pudo leer")

    monkeypatch.setattr("src.workdesk.logging_config.session_user_id", broken)
    record = logging.LogRecord("x", logging.WARNING, __file__, 1, "mensaje", None, None)

    with logged.test_request_context("/"):
        assert RequestContextFilter().filter(record) is True

    assert record.user_id == NO_CONTEXT
