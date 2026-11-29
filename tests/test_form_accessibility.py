"""Los campos de formulario y lo que los describe (RNF-060; entrega 4 de `v0.9.0`).

Un lector de pantalla lee la ayuda y el error de un campo al entrar en él solo si el campo los
nombra en `aria-describedby`. Antes, la ayuda («Minúsculas, números, punto...») no estaba
asociada: quien no ve la pantalla no la oía. Ahora la macro `described_by`
(`_form_macros.html`) nombra la ayuda, el error o los dos, y marca `aria-invalid` con error.
"""

import re

from tests.ticket_helpers import login


def _attributes(page: str, element_id: str) -> str:
    match = re.search(rf'<(?:input|select|textarea)\b[^>]*\bid="{element_id}"[^>]*>', page)

    assert match, f"no hay un campo con id {element_id}"

    return match[0]


def _described_by(page: str, element_id: str) -> list[str]:
    found = re.search(r'aria-describedby="([^"]*)"', _attributes(page, element_id))

    return found[1].split() if found else []


def test_a_hint_is_read_with_its_field(client, make_user, seeded_roles):
    login(client, make_user("ADMINISTRADOR", username="admin_forms"))
    page = client.get("/users/new").get_data(as_text=True)

    assert _described_by(page, "username") == ["username-hint"]
    assert 'id="username-hint"' in page
    assert "aria-invalid" not in _attributes(page, "username")
    # Un campo sin ayuda ni error no apunta a nada.
    assert _described_by(page, "nombre") == []


def test_an_error_is_read_with_its_field_and_its_hint(client, make_user, seeded_roles):
    login(client, make_user("ADMINISTRADOR", username="admin_forms"))
    page = client.post("/users/new", data={"username": "Con Espacios", "nombre": ""}).get_data(as_text=True)
    username = _attributes(page, "username")

    assert 'aria-invalid="true"' in username
    assert _described_by(page, "username") == ["username-hint", "username-error"]
    assert _described_by(page, "nombre") == ["nombre-error"]

    # Cada id nombrado existe en la página.
    for name in ("username-hint", "username-error", "nombre-error"):
        assert f'id="{name}"' in page, name


def test_every_described_by_points_to_something_on_the_page(client, make_user, seeded_roles):
    login(client, make_user("ADMINISTRADOR", username="admin_forms"))

    checked = 0

    for url in ("/users/new", "/account", "/account/password"):
        page = client.get(url).get_data(as_text=True)
        named = {name for value in re.findall(r'aria-describedby="([^"]*)"', page) for name in value.split()}
        checked += len(named)

        assert [name for name in named if f'id="{name}"' not in page] == [], url

    assert checked > 0
