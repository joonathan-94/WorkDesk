"""El tema que elige cada persona (`v1.1.0`, entrega 6): se guarda en la cuenta
(`usuarios.preferencia_tema`) y el layout lo escribe en `<html>` para que el navegador lo
aplique antes de pintar. Lo que hace el navegador con él está en `test_browser.py`."""

import re

import pytest
from sqlalchemy.exc import IntegrityError

from src.workdesk.account.service import set_theme_preference
from src.workdesk.extensions import db
from src.workdesk.models import AdminAuditLog, ThemePreference, User
from tests.ticket_helpers import login

FETCH = {"X-WorkDesk-Fetch": "1"}


def preference(app, user_data) -> str:
    with app.app_context():
        return db.session.get(User, user_data["id"]).preferencia_tema


def html_tag(response) -> str:
    return re.search(r"<html[^>]*>", response.get_data(as_text=True)).group(0)


# --- El dato --------------------------------------------------------------------------------


def test_a_new_account_follows_the_system(app, make_user):
    user = make_user("TECNICO")

    assert preference(app, user) == ThemePreference.SISTEMA


def test_the_database_only_accepts_the_three_choices(app, make_user):
    user = make_user("TECNICO")

    with app.app_context():
        with pytest.raises(IntegrityError, match="ck_usuarios_preferencia_tema"):
            db.session.execute(
                db.update(User).where(User.id == user["id"]).values(preferencia_tema="AZUL")
            )

        db.session.rollback()


def test_saving_the_same_choice_reports_no_change_and_an_unknown_one_fails(app, make_user):
    user_data = make_user("TECNICO")

    with app.app_context():
        user = db.session.get(User, user_data["id"])

        assert set_theme_preference(user, "OSCURO") is True
        assert set_theme_preference(user, "OSCURO") is False

        with pytest.raises(ValueError):
            set_theme_preference(user, "AZUL")


# --- La ruta --------------------------------------------------------------------------------


def test_without_a_session_the_route_leads_to_the_login(client):
    response = client.post("/account/theme", data={"preferencia_tema": "OSCURO"})

    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


@pytest.mark.parametrize("role", ["SOLICITANTE", "TECNICO", "SUPERVISOR", "ADMINISTRADOR"])
def test_anyone_saves_their_own_theme_and_returns_to_my_account(app, client, make_user, role):
    user = make_user(role)
    login(client, user)

    response = client.post("/account/theme", data={"preferencia_tema": "OSCURO"})

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/account")
    assert preference(app, user) == "OSCURO"

    page = client.get("/account").get_data(as_text=True)

    assert "Tu tema se guardó." in page


def test_the_switch_of_the_page_gets_an_empty_answer_and_no_notice(app, client, make_user):
    """El selector ya cambió el tema en la página: no navega, y un aviso pendiente aparecería
    en la pantalla siguiente sin venir a cuento."""
    user = make_user("TECNICO")
    login(client, user)

    response = client.post("/account/theme", data={"preferencia_tema": "CLARO"}, headers=FETCH)

    assert response.status_code == 204
    assert preference(app, user) == "CLARO"
    assert "Tu tema se guardó." not in client.get("/account").get_data(as_text=True)


@pytest.mark.parametrize("data", [{}, {"preferencia_tema": "AZUL"}, {"preferencia_tema": ""}])
def test_an_invalid_choice_is_rejected_and_changes_nothing(app, client, make_user, data):
    user = make_user("TECNICO")
    login(client, user)

    assert client.post("/account/theme", data=data).status_code == 400
    assert preference(app, user) == "SISTEMA"


def test_the_route_does_not_accept_get(client, make_user):
    login(client, make_user("TECNICO"))

    assert client.get("/account/theme").status_code == 405


def test_it_only_changes_the_own_account_and_leaves_no_audit_trail(app, client, make_user):
    """Una preferencia propia, como el idioma de un programa: ni la auditoría administrativa
    ni la fecha de modificación (que registran lo que administra el Administrador)."""
    user = make_user("TECNICO")
    other = make_user("TECNICO", username="otro_tecnico")
    login(client, user)

    client.post("/account/theme", data={"preferencia_tema": "OSCURO", "id": other["id"]})

    assert preference(app, other) == "SISTEMA"

    with app.app_context():
        assert db.session.scalar(db.select(db.func.count(AdminAuditLog.id))) == 0
        assert db.session.get(User, user["id"]).fecha_modificacion is None


def test_with_a_pending_password_change_the_theme_waits(app, client, make_user):
    user = make_user("TECNICO", debe_cambiar_password=True)
    login(client, user)

    response = client.post("/account/theme", data={"preferencia_tema": "OSCURO"})

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/account/password")
    assert preference(app, user) == "SISTEMA"


# --- Lo que escribe el layout ---------------------------------------------------------------


@pytest.mark.parametrize(
    ("stored", "attributes"),
    [
        ("SISTEMA", ['data-wd-theme-choice="system"']),
        ("CLARO", ['data-wd-theme-choice="light"', 'data-wd-theme="light"', 'data-bs-theme="light"']),
        ("OSCURO", ['data-wd-theme-choice="dark"', 'data-wd-theme="dark"', 'data-bs-theme="dark"']),
    ],
)
def test_the_layout_writes_the_choice_of_the_account(app, client, make_user, stored, attributes):
    """«Claro» y «Oscuro» quedan puestos desde el servidor (también sin JavaScript); «Según el
    sistema» lo resuelve el navegador."""
    user = make_user("TECNICO")
    login(client, user)
    client.post("/account/theme", data={"preferencia_tema": stored})

    for path in ("/dashboard", "/account"):
        tag = html_tag(client.get(path))

        assert all(attribute in tag for attribute in attributes), (path, tag)

        if stored == "SISTEMA":
            assert "data-wd-theme=" not in tag


def test_the_forced_password_change_also_has_the_choice(app, client, make_user):
    user = make_user("TECNICO", debe_cambiar_password=True)

    with app.app_context():
        db.session.get(User, user["id"]).preferencia_tema = "OSCURO"
        db.session.commit()

    login(client, user)

    assert 'data-wd-theme="dark"' in html_tag(client.get("/account/password"))


def test_without_a_session_the_page_carries_no_choice(client):
    """El Login y las páginas de error toman la del navegador."""
    for path in ("/login", "/no-existe"):
        assert "data-wd-theme" not in html_tag(client.get(path))


# --- Las pantallas --------------------------------------------------------------------------


def test_my_account_shows_the_three_choices_with_the_current_one_marked(app, client, make_user):
    user = make_user("TECNICO")
    login(client, user)
    client.post("/account/theme", data={"preferencia_tema": "CLARO"})

    page = client.get("/account").get_data(as_text=True)
    form = page[page.index('action="/account/theme"'):]

    assert "Apariencia" in page
    assert re.search(r'value="CLARO"\s+aria-describedby="tema-claro-ayuda"\s+checked', form)
    assert len(re.findall(r'type="radio"\s+name="preferencia_tema"', form)) == 3
    assert all(label in form for label in ("Según el sistema", "Claro", "Oscuro"))


def test_the_user_menu_marks_the_current_choice(app, client, make_user):
    user = make_user("SOLICITANTE")
    login(client, user)
    client.post("/account/theme", data={"preferencia_tema": "OSCURO"})

    page = client.get("/dashboard").get_data(as_text=True)
    pressed = re.findall(r'value="(\w+)"\s+aria-pressed="true"', page)

    assert pressed == ["OSCURO"]
    assert page.count('name="preferencia_tema"') == 3
