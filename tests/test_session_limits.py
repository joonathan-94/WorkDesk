from datetime import UTC, datetime, timedelta

import pytest

from src.workdesk import create_app
from src.workdesk.auth import routes as auth_routes

STARTED_KEY = "session_started_at"
ACTIVITY_KEY = "session_last_activity"

# La consulta que la campana de notificaciones hace sola, cada 30 segundos.
BELL_POLL = "/notifications/unread-count"


def now_timestamp() -> float:
    return datetime.now(UTC).timestamp()


def login(client, admin_user):
    return client.post(
        "/login",
        data={
            "username": admin_user["username"],
            "password": admin_user["password"],
        },
    )


def set_session_times(client, *, started_ago, activity_ago):
    """Retrocede las marcas de tiempo de la sesión (en segundos)."""
    now = now_timestamp()

    with client.session_transaction() as client_session:
        client_session[STARTED_KEY] = now - started_ago
        client_session[ACTIVITY_KEY] = now - activity_ago


def assert_redirected_to_login(response):
    assert response.status_code == 302
    assert "/login" in response.location


def test_login_starts_the_session_clock(client, admin_user):
    login(client, admin_user)

    with client.session_transaction() as client_session:
        assert STARTED_KEY in client_session
        assert ACTIVITY_KEY in client_session


def test_active_session_within_limits_is_accepted_and_renewed(
    client,
    admin_user,
):
    login(client, admin_user)
    set_session_times(client, started_ago=600, activity_ago=600)

    with client.session_transaction() as client_session:
        previous_activity = client_session[ACTIVITY_KEY]

    response = client.get("/dashboard")

    assert response.status_code == 200

    with client.session_transaction() as client_session:
        assert client_session[ACTIVITY_KEY] > previous_activity


def test_session_expires_after_idle_limit(client, app, admin_user):
    login(client, admin_user)

    idle_seconds = app.config["SESSION_IDLE_MINUTES"] * 60
    set_session_times(
        client,
        started_ago=idle_seconds + 60,
        activity_ago=idle_seconds + 60,
    )

    response = client.get("/dashboard")

    assert_redirected_to_login(response)

    # La sesión quedó cerrada: ya no se puede volver a entrar.
    assert_redirected_to_login(client.get("/dashboard"))


def test_expired_session_shows_message_on_login(
    client,
    app,
    admin_user,
):
    login(client, admin_user)

    idle_seconds = app.config["SESSION_IDLE_MINUTES"] * 60
    set_session_times(
        client,
        started_ago=idle_seconds + 60,
        activity_ago=idle_seconds + 60,
    )

    response = client.get("/dashboard", follow_redirects=True)

    assert response.status_code == 200
    assert "Tu sesión expiró" in response.get_data(as_text=True)


def test_session_expires_after_max_duration_even_if_active(
    client,
    app,
    admin_user,
):
    login(client, admin_user)

    max_seconds = app.config["SESSION_MAX_HOURS"] * 3600
    set_session_times(
        client,
        started_ago=max_seconds + 60,
        activity_ago=5,
    )

    response = client.get("/dashboard")

    assert_redirected_to_login(response)


def test_authenticated_session_without_clock_is_rejected(
    client,
    admin_user,
):
    login(client, admin_user)

    with client.session_transaction() as client_session:
        client_session.pop(STARTED_KEY)
        client_session.pop(ACTIVITY_KEY)

    response = client.get("/dashboard")

    assert_redirected_to_login(response)


def test_limits_are_read_from_configuration(client, app, admin_user):
    app.config["SESSION_IDLE_MINUTES"] = 1

    login(client, admin_user)

    set_session_times(client, started_ago=30, activity_ago=30)
    assert client.get("/dashboard").status_code == 200

    set_session_times(client, started_ago=120, activity_ago=120)
    assert_redirected_to_login(client.get("/dashboard"))


def test_health_does_not_renew_or_expire_the_session(
    client,
    app,
    admin_user,
):
    login(client, admin_user)

    idle_seconds = app.config["SESSION_IDLE_MINUTES"] * 60
    set_session_times(
        client,
        started_ago=idle_seconds + 60,
        activity_ago=idle_seconds + 60,
    )

    with client.session_transaction() as client_session:
        previous_activity = client_session[ACTIVITY_KEY]

    response = client.get("/health")

    assert response.status_code == 200

    with client.session_transaction() as client_session:
        assert client_session[ACTIVITY_KEY] == previous_activity


@pytest.fixture()
def moving_clock(monkeypatch):
    """La hora que ven los límites de sesión, que se mueve a mano.

    El login y `enforce_session_limits` leen `datetime.now` de `auth.routes`: con este
    reloj una prueba deja pasar los minutos sin esperarlos.
    """
    state = {"now": datetime.now(UTC)}

    class MovingDatetime(datetime):
        @classmethod
        def now(cls, tz=None):
            return state["now"]

    monkeypatch.setattr(auth_routes, "datetime", MovingDatetime)

    return state


def test_the_bell_poll_does_not_count_as_activity(client, admin_user):
    login(client, admin_user)
    set_session_times(client, started_ago=600, activity_ago=600)

    with client.session_transaction() as client_session:
        previous_activity = client_session[ACTIVITY_KEY]

    response = client.get(BELL_POLL)

    assert response.status_code == 200
    assert response.get_json() == {"unread": 0}

    with client.session_transaction() as client_session:
        assert client_session[ACTIVITY_KEY] == previous_activity


def test_a_tab_left_open_cannot_keep_the_session_alive_with_the_bell(
    client,
    app,
    admin_user,
    moving_clock,
):
    """La campana consulta cada 30 segundos. Si esa consulta renovara la sesión, una
    pestaña abandonada nunca expiraría por inactividad."""
    idle_seconds = app.config["SESSION_IDLE_MINUTES"] * 60

    login(client, admin_user)

    # Casi al límite de inactividad, la campana todavía recibe su respuesta...
    moving_clock["now"] += timedelta(seconds=idle_seconds - 60)

    assert client.get(BELL_POLL).status_code == 200

    # ...pero no ganó tiempo: dos minutos después ya pasó el límite desde la última
    # acción de la persona. Si la consulta hubiera renovado la sesión, seguiría viva.
    moving_clock["now"] += timedelta(seconds=120)
    expired = client.get(BELL_POLL)

    assert expired.status_code == 401
    assert expired.get_json() == {
        "ok": False,
        "error": "session_expired",
        "message": "Tu sesión expiró. Inicia sesión nuevamente.",
    }
    assert expired.headers["Cache-Control"] == "no-store"

    # La consulta automática no cerró la sesión ni gastó el aviso: la siguiente acción
    # de la persona sí, y con su mensaje.
    page = client.get("/dashboard", follow_redirects=True)

    assert "Tu sesión expiró" in page.get_data(as_text=True)


def test_a_session_past_its_maximum_duration_gets_nothing_from_the_bell(
    client,
    app,
    admin_user,
):
    login(client, admin_user)

    max_seconds = app.config["SESSION_MAX_HOURS"] * 3600
    set_session_times(client, started_ago=max_seconds + 60, activity_ago=5)

    response = client.get(BELL_POLL)

    assert response.status_code == 401


def test_logout_clears_the_session_clock(client, admin_user):
    login(client, admin_user)

    client.post("/logout")

    with client.session_transaction() as client_session:
        assert STARTED_KEY not in client_session
        assert ACTIVITY_KEY not in client_session


def test_user_can_login_again_after_expiration(
    client,
    app,
    admin_user,
):
    login(client, admin_user)

    idle_seconds = app.config["SESSION_IDLE_MINUTES"] * 60
    set_session_times(
        client,
        started_ago=idle_seconds + 60,
        activity_ago=idle_seconds + 60,
    )
    client.get("/dashboard")

    login(client, admin_user)

    assert client.get("/dashboard").status_code == 200


DESKTOP = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0"}
PHONE = {"User-Agent": "Mozilla/5.0 (Linux; Android 10; K) Chrome/131.0 Mobile"}


def test_someone_who_never_signed_in_is_asked_to_sign_in(client):
    # Ver el login deja en la sesión el token CSRF: una sesión anónima con algo dentro,
    # que Flask-Login también «protege». No es una sesión perdida.
    client.get("/login")
    response = client.get("/workload")

    assert_redirected_to_login(response)
    page = client.get(response.location).get_data(as_text=True)
    assert "Debes iniciar sesión para acceder." in page
    assert "cambió el navegador" not in page


def test_a_session_does_not_survive_a_change_of_browser(client, admin_user):
    """La sesión queda atada al navegador que inició sesión (`session_protection = "strong"`).

    Una cookie robada y usada desde otro navegador no sirve: Flask-Login la descarta. Por eso
    activar la emulación de un celular en las herramientas del navegador (que cambia el
    User-Agent) cierra la sesión, y basta con volver a entrar con el navegador nuevo. El login
    explica qué pasó: «Debes iniciar sesión» confundiría a quien estaba dentro.
    """
    client.post(
        "/login",
        data={"username": admin_user["username"], "password": admin_user["password"]},
        headers=DESKTOP,
    )
    assert client.get("/workload", headers=DESKTOP).status_code == 200

    response = client.get("/workload", headers=PHONE)

    assert_redirected_to_login(response)
    page = client.get(response.location, headers=PHONE).get_data(as_text=True)
    assert "cambió el navegador o la conexión" in page
    assert "Debes iniciar sesión" not in page
    assert client.get("/workload", headers=DESKTOP).status_code == 302

    client.post(
        "/login",
        data={"username": admin_user["username"], "password": admin_user["password"]},
        headers=PHONE,
    )
    assert client.get("/workload", headers=PHONE).status_code == 200


# Lo que piden las herramientas del navegador por su cuenta mientras se emula un celular,
# con el User-Agent real y la cookie de la página (visto en el log de quien probaba).
DEVTOOLS_REQUESTS = [
    "/.well-known/appspecific/com.chrome.devtools.json",
    "/static/vendor/bootstrap/css/bootstrap.min.css.map",
    "/static/css/app.css",
]


def test_the_browser_tools_do_not_close_a_session_started_on_an_emulated_phone(
    client, admin_user
):
    """Con el modo celular, el navegador pide sus propios archivos con el User-Agent de
    escritorio. Esas peticiones no necesitan saber quién es la persona, así que no cargan
    al usuario ni pasan por la protección de la sesión: no la cierran."""
    client.post(
        "/login",
        data={"username": admin_user["username"], "password": admin_user["password"]},
        headers=PHONE,
    )

    for path in DEVTOOLS_REQUESTS:
        client.get(path, headers=DESKTOP)

    assert client.get("/workload", headers=PHONE).status_code == 200


@pytest.mark.parametrize(
    ("config_key", "invalid_value"),
    [
        ("SESSION_IDLE_MINUTES", 0),
        ("SESSION_MAX_HOURS", 0),
        ("SESSION_IDLE_MINUTES", -5),
    ],
)
def test_app_rejects_non_positive_session_limits(
    config_key,
    invalid_value,
):
    config = {
        "TESTING": True,
        "SECRET_KEY": "test-secret-key",
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        config_key: invalid_value,
    }

    with pytest.raises(RuntimeError, match=config_key):
        create_app(config)
