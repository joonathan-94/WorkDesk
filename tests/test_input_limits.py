"""Lo que llega del navegador nunca hace fallar una consulta (revisión previa a `v0.9.0`).

Un sondeo con valores extremos encontró errores 500 en unas veinte pantallas: un número que
no cabe en un `bigint` (`/users/99999999999999999999`, `?page=...`), el carácter nulo
(`?q=%00`, que PostgreSQL no admite en un texto, también en el inicio de sesión) y una fecha
en el límite del calendario (`hasta=9999-12-31`: el día siguiente no existe). Ahora:

- los números de las rutas están acotados a `bigint` (`IdConverter`): uno más es un 404;
- los ids, las páginas y las fechas de la URL se leen acotados (`query_params.py`) y un valor
  que no corresponde se ignora, como cualquier filtro inválido;
- los números de los formularios caben en un `integer` (`OptionalIntegerField`);
- una petición con el carácter nulo se rechaza con 400 antes de que nada la lea
  (`security/request_checks.py`), y el navegador se guarda sin caracteres de control.
"""

from datetime import date

import pytest
from wtforms import Form

from src.workdesk.catalogs.forms import OptionalIntegerField
from src.workdesk.cleaning import BIGINT_MAX, INTEGER_MAX, parse_int
from src.workdesk.extensions import db
from src.workdesk.models import AuthEvent
from src.workdesk.query_params import (
    FIRST_DATE,
    LAST_DATE,
    MAX_PAGE,
    date_arg,
    int_arg,
    page_arg,
)
from src.workdesk.tickets.forms import IntegerListField
from tests.ticket_helpers import login

TOO_BIG = str(BIGINT_MAX + 1)


# --- Las piezas ------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("1", 1),
        (" 42 ", 42),
        (str(BIGINT_MAX), BIGINT_MAX),
        (TOO_BIG, None),
        ("0", None),
        ("-3", None),
        ("", None),
        (None, None),
        ("1_000", None),
        ("٣", None),
        ("12abc", None),
        ("9" * 5000, None),
    ],
)
def test_an_id_is_a_positive_number_that_fits_in_a_bigint(text, expected):
    assert parse_int(text) == expected


def test_the_range_can_be_chosen():
    assert parse_int("-5", minimum=-10, maximum=10) == -5
    assert parse_int("11", minimum=-10, maximum=10) is None


class _Numbers(Form):
    value = OptionalIntegerField("Valor")
    free = OptionalIntegerField("Libre", maximum=None)
    ids = IntegerListField("Ids")


def _form(**data):
    from werkzeug.datastructures import MultiDict

    form = _Numbers(MultiDict(data))
    form.validate()

    return form


def test_a_form_number_must_fit_in_an_integer():
    assert _form(value=str(INTEGER_MAX)).value.data == INTEGER_MAX
    assert _form(value=str(-INTEGER_MAX - 1)).value.data == -INTEGER_MAX - 1

    form = _form(value=str(INTEGER_MAX + 1))

    assert form.value.data is None
    assert form.value.errors == ["El número es demasiado grande."]
    assert _form(value="doce").value.errors == ["Ingresa un número entero."]
    assert _form(value="").value.data is None


def test_a_form_that_checks_its_own_range_keeps_the_number():
    form = _form(free="999999999999")

    assert form.free.data == 999999999999
    assert form.free.errors == []
    assert _form(free="1" * 200).free.errors == ["El número es demasiado grande."]


def test_a_list_of_ids_rejects_one_that_is_not_an_id():
    assert _form(ids=["3", "5"]).ids.data == [3, 5]

    form = _form(ids=["3", TOO_BIG])

    assert form.ids.data == []
    assert form.ids.errors == ["La selección no es válida."]


def test_the_url_values_are_read_within_their_range(app):
    with app.test_request_context(
        f"/?a=7&b={TOO_BIG}&page={MAX_PAGE + 1}&good=2026-11-01&low=1899-12-31&high=9999-12-31"
    ):
        assert int_arg("a") == 7
        assert int_arg("b") is None
        assert page_arg() == 1
        assert date_arg("good") == date(2026, 11, 1)
        assert date_arg("low") is None
        assert date_arg("high") is None

    with app.test_request_context(f"/?page={MAX_PAGE}&first={FIRST_DATE}&last={LAST_DATE}"):
        assert page_arg() == MAX_PAGE
        assert date_arg("first") == FIRST_DATE
        assert date_arg("last") == LAST_DATE


# --- Los números de las rutas --------------------------------------------------------------


def _rules_with_numbers(app):
    for rule in app.url_map.iter_rules():
        names = [name for name, converter in rule._converters.items() if converter.__class__.__name__ == "IdConverter"]

        if names:
            yield rule, names


def _url(rule, names, number):
    values = {argument: "1" for argument in rule.arguments}
    values.update({name: number for name in names})
    url = rule.rule

    for argument, value in values.items():
        url = url.replace(f"<int:{argument}>", str(value)).replace(f"<{argument}>", str(value))

    return url


def test_every_number_in_a_route_must_fit_in_a_bigint(app, client):
    rules = list(_rules_with_numbers(app))

    assert len(rules) > 40

    for rule, names in rules:
        for method in sorted(rule.methods - {"HEAD", "OPTIONS"}):
            # El id más grande posible encaja con la ruta (y, sin sesión, pide iniciarla)...
            largest = client.open(_url(rule, names, BIGINT_MAX), method=method)
            # ...y uno más ya no: 404, como un id que no existe (antes, un 500).
            beyond = client.open(_url(rule, names, BIGINT_MAX + 1), method=method)

            assert largest.status_code == 302, f"{method} {rule.rule}"
            assert beyond.status_code == 404, f"{method} {rule.rule}"


def test_the_largest_id_is_simply_not_found(client, make_user, seeded_roles):
    login(client, make_user("ADMINISTRADOR", username="admin_limits"))

    for url in (f"/users/{BIGINT_MAX}", f"/groups/{BIGINT_MAX}", f"/knowledge/{BIGINT_MAX}"):
        assert client.get(url).status_code == 404, url


# --- Las páginas, los ids y las fechas de la URL -------------------------------------------


@pytest.fixture()
def admin(client, make_user, seeded_catalogs):
    login(client, make_user("ADMINISTRADOR", username="admin_limits"))


@pytest.mark.parametrize(
    "url",
    [
        f"/tickets?page={TOO_BIG}",
        f"/users?page={TOO_BIG}",
        f"/notifications?page={TOO_BIG}",
        f"/knowledge/manage?page={TOO_BIG}",
        f"/knowledge?categoria={TOO_BIG}&page={TOO_BIG}",
        f"/admin/audit?page={TOO_BIG}",
        f"/admin/audit?entidad_id={TOO_BIG}",
        f"/reassign?origen={TOO_BIG}",
        "/tickets?desde=9999-12-31&hasta=9999-12-31",
        "/tickets?resuelto_desde=0001-01-01&resuelto_hasta=9999-12-31",
        "/tickets?cerrado_desde=9999-12-31",
        "/admin/audit?desde=9999-12-31&hasta=9999-12-31",
        "/reports?periodo=personalizado&desde=0001-01-01&hasta=9999-12-31",
        f"/tickets/export?formato=csv&hasta=9999-12-31&page={TOO_BIG}",
    ],
)
def test_a_value_out_of_range_in_the_url_is_ignored(admin, client, url):
    assert client.get(url).status_code == 200, url


def test_a_bad_move_in_the_reassignment_is_refused_without_an_error(admin, client):
    response = client.post(
        "/reassign/confirm",
        data={"origen": TOO_BIG, "movimientos": f"{TOO_BIG}:{TOO_BIG}", "motivo": "Prueba"},
    )

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/reassign")


# --- El carácter nulo -----------------------------------------------------------------------


@pytest.mark.parametrize(
    ("method", "url", "data"),
    [
        ("GET", "/tickets?q=%00", None),
        ("GET", "/admin/audit?persona=a%00b", None),
        ("GET", "/tickets/%00", None),
        ("POST", "/tickets/new", {"titulo": "A\x00B", "descripcion": "x", "categoria": "1"}),
        ("POST", "/account", {"telefono": "1\x00"}),
        ("POST", "/tickets/new", {"tit\x00ulo": "Prueba"}),
    ],
)
def test_a_request_with_the_null_character_is_refused(admin, client, method, url, data):
    assert client.open(url, method=method, data=data).status_code == 400


def test_the_login_refuses_the_null_character_before_looking_for_the_account(client, app, make_user):
    user = make_user("TECNICO", username="tecnico_nul")

    response = client.post("/login", data={"username": "tecnico_nul\x00", "password": user["password"]})

    assert response.status_code == 400

    with app.app_context():
        assert db.session.scalar(db.select(db.func.count()).select_from(AuthEvent)) == 0


def test_a_browser_name_with_control_characters_is_saved_without_them(client, app, make_user):
    user = make_user("TECNICO", username="tecnico_agente")

    response = client.post(
        "/login",
        data={"username": user["username"], "password": user["password"]},
        headers={"User-Agent": "Navegador\x00 de\x07 prueba"},
    )

    assert response.status_code == 302

    with app.app_context():
        (event,) = db.session.scalars(db.select(AuthEvent))

        assert event.user_agent == "Navegador de prueba"
