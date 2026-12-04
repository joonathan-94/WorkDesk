"""La huella de la sesión no se deja engañar por una cabecera que escribe cualquiera.

Con `session_protection = "strong"`, la sesión queda atada a la IP y al navegador con los
que se inició. Flask-Login toma la IP de `X-Forwarded-For` si viene, y esa cabecera la
escribe quien quiera: con ella, quien robara una cookie podía imitar la huella de la
víctima. WorkDesk usa la dirección de la conexión (`auth/session.py`, `session_identifier`).
"""

import pytest

from src.workdesk.auth.session import session_identifier
from src.workdesk.extensions import login_manager
from tests.ticket_helpers import login

VICTIM = {"REMOTE_ADDR": "10.0.0.5"}
ATTACKER = {"REMOTE_ADDR": "10.0.0.99"}
SAME_BROWSER = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0) Chrome/131.0"}


@pytest.fixture()
def signed_in(client, make_user):
    """Un Administrador con la sesión iniciada desde la IP de la víctima."""
    user = make_user("ADMINISTRADOR")
    client.post(
        "/login",
        data={"username": user["username"], "password": user["password"]},
        headers=SAME_BROWSER,
        environ_overrides=VICTIM,
    )
    assert client.get("/admin", headers=SAME_BROWSER, environ_overrides=VICTIM).status_code == 200

    return client


def test_flask_login_still_uses_the_hook_we_replace(app):
    # `_session_identifier_generator` no es API pública: si una versión nueva de
    # Flask-Login lo quita o lo renombra, la protección volvería a la huella con
    # `X-Forwarded-For` sin que nada se notara. Este test hace ruido.
    assert login_manager._session_identifier_generator is session_identifier


def test_a_stolen_cookie_cannot_pretend_to_come_from_the_victims_address(signed_in):
    # El atacante copió la cookie y escribe la IP de la víctima en la cabecera.
    response = signed_in.get(
        "/admin",
        headers={**SAME_BROWSER, "X-Forwarded-For": "10.0.0.5"},
        environ_overrides=ATTACKER,
    )

    assert response.status_code == 302
    assert "/login" in response.location


def test_the_forwarded_header_does_not_change_the_fingerprint(signed_in):
    # Quien sí es la víctima no pierde su sesión porque llegue (o no) esa cabecera.
    response = signed_in.get(
        "/admin",
        headers={**SAME_BROWSER, "X-Forwarded-For": "203.0.113.7, 10.0.0.1"},
        environ_overrides=VICTIM,
    )

    assert response.status_code == 200


def test_a_change_of_real_address_still_ends_the_session(signed_in):
    response = signed_in.get("/admin", headers=SAME_BROWSER, environ_overrides=ATTACKER)

    assert response.status_code == 302
    assert "/login" in response.location


def test_a_change_of_browser_still_ends_the_session(signed_in):
    response = signed_in.get(
        "/admin", headers={"User-Agent": "otro navegador"}, environ_overrides=VICTIM
    )

    assert response.status_code == 302
    assert "/login" in response.location


def test_the_fingerprint_is_a_digest_not_the_address(app):
    with app.test_request_context(
        "/", environ_overrides=VICTIM, headers={"User-Agent": "navegador-de-prueba"}
    ):
        fingerprint = session_identifier()

    assert "10.0.0.5" not in fingerprint
    assert "navegador-de-prueba" not in fingerprint
    assert len(fingerprint) == 128


def test_signing_in_still_works_without_any_special_header(client, make_user):
    user = make_user("TECNICO")

    assert login(client, user).status_code == 302
    assert client.get("/dashboard").status_code == 200
