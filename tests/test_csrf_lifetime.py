"""El token CSRF dura lo que la sesión, no una hora (`config.py`, `WTF_CSRF_TIME_LIMIT`).

Va atado a la sesión: su secreto vive en la cookie firmada, así que el token de otra sesión
nunca sirve, y la sesión ya caduca por inactividad o a las 8 horas. Con el límite por
defecto de Flask-WTF (una hora), una pantalla de edición abierta más tiempo (el latido del
bloqueo mantiene viva la sesión) fallaba con un 400 al guardar y se perdía lo escrito.
"""

import re
import time

import pytest
from flask_wtf.csrf import generate_csrf, validate_csrf
from itsdangerous import TimestampSigner
from wtforms import ValidationError

EIGHT_HOURS = 8 * 3600


@pytest.fixture()
def csrf_on(app):
    app.config["WTF_CSRF_ENABLED"] = True


def later_by(monkeypatch, seconds):
    """Hace que todo token firmado hasta ahora parezca de hace `seconds` segundos."""
    monkeypatch.setattr(TimestampSigner, "get_timestamp", lambda self: int(time.time()) + seconds)


def test_the_token_has_no_time_limit_of_its_own(app):
    assert app.config["WTF_CSRF_TIME_LIMIT"] is None


def test_a_token_is_still_valid_hours_later_in_the_same_session(app, csrf_on, monkeypatch):
    with app.test_request_context("/"):
        token = generate_csrf()
        later_by(monkeypatch, EIGHT_HOURS)

        validate_csrf(token)


def test_the_token_of_another_session_is_never_valid(app, csrf_on):
    with app.test_request_context("/"):
        token = generate_csrf()

    with app.test_request_context("/"):
        generate_csrf()

        with pytest.raises(ValidationError):
            validate_csrf(token)


def test_a_tampered_token_is_refused(app, csrf_on):
    with app.test_request_context("/"):
        token = generate_csrf()

        with pytest.raises(ValidationError):
            validate_csrf(token[:-3] + "abc")


def test_a_form_opened_hours_ago_is_still_accepted_by_the_real_route(
    app, client, csrf_on, monkeypatch
):
    page = client.get("/login").get_data(as_text=True)
    token = re.search(r'name="csrf_token"[^>]*value="([^"]+)"', page).group(1)
    later_by(monkeypatch, EIGHT_HOURS)

    response = client.post(
        "/login", data={"username": "nadie", "password": "x", "csrf_token": token}
    )

    # Un 400 sería el token vencido; credenciales malas vuelven a mostrar el login.
    assert response.status_code == 200
    assert "Usuario o contraseña" in response.get_data(as_text=True)
