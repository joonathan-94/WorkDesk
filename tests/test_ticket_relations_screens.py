"""Las pantallas de relaciones y de duplicados (`/tickets/<n>/relations` y
`/tickets/<n>/duplicate`; docs/06, RN-162).

Qué ve y qué puede hacer cada rol, lo que responde cada ruta y cómo se informan los números
incorrectos. Comparte ayudantes con los módulos hermanos (`tests/relation_helpers.py`).
"""

import pytest

from src.workdesk.extensions import db
from src.workdesk.tickets.relations import MAX_RELATION_COMMENT_LENGTH, list_relations
from tests import relation_helpers
from tests.relation_helpers import add, all_relations, duplicate
from tests.ticket_helpers import login, plain_text, set_state, text, ticket_by_public_id

# Los fixtures compartidos se enlazan por nombre: pytest los busca en el módulo del test.
pair = relation_helpers.pair
requester = relation_helpers.requester
tech = relation_helpers.tech
trio = relation_helpers.trio


def base(public_id):
    return f"/tickets/{public_id}"


def version_of(app, public_id):
    with app.app_context():
        return ticket_by_public_id(public_id).version


def state_of(app, public_id):
    with app.app_context():
        return ticket_by_public_id(public_id).estado.codigo


def relation_count(app):
    with app.app_context():
        return len(all_relations(active=True))


# --- Pantallas -------------------------------------------------------------------


def test_the_requester_cannot_use_any_relation_screen(
    client,
    app,
    requester,
    pair,
):
    a, b = pair
    login(client, requester)

    for url in (
        f"{base(a)}/relations",
        f"{base(a)}/duplicate",
        f"{base(a)}/relations/1/remove",
    ):
        assert client.get(url).status_code == 403

    for url, data in (
        (f"{base(a)}/relations/add", {"ticket": b}),
        (f"{base(a)}/duplicate", {"ticket": b, "version": 1}),
        (f"{base(a)}/relations/1/remove", {}),
    ):
        assert client.post(url, data=data).status_code == 403

    assert relation_count(app) == 0
    assert state_of(app, a) == "NUEVO"


def test_a_ticket_the_user_cannot_see_is_a_404_on_every_relation_screen(
    client,
    app,
    make_user,
    pair,
):
    stranger = make_user("SOLICITANTE", username="ajeno")
    a, b = pair
    login(client, stranger)

    for url in (f"{base(a)}/relations", f"{base(a)}/duplicate"):
        assert client.get(url).status_code == 404

    assert (
        client.post(f"{base(a)}/relations/add", data={"ticket": b}).status_code == 404
    )
    assert client.get(f"{base(999999)}/relations").status_code == 404


def test_the_requester_does_not_see_the_relations_card(
    client,
    app,
    tech,
    requester,
    pair,
):
    a, b = pair

    with app.app_context():
        add(a, b, tech["id"])

    login(client, requester)
    page = plain_text(client.get(base(a)))

    assert "Relaciones" not in page
    assert "Ticket B" not in page
    assert f"/tickets/{a}/relations" not in client.get(base(a)).get_data(as_text=True)


def test_the_detail_shows_the_relations_card_to_staff(client, app, tech, pair):
    a, b = pair

    with app.app_context():
        add(a, b, tech["id"])

    login(client, tech)
    page = plain_text(client.get(base(a)))

    assert "Relaciones (1)" in page
    assert "Relacionado con" in page
    assert f"#{b}" in page and "Ticket B" in page
    assert f"/tickets/{a}/relations" in client.get(base(a)).get_data(as_text=True)


def test_the_relations_page_for_staff(client, app, tech, pair):
    a, b = pair

    with app.app_context():
        add(a, b, tech["id"], comment="Mismo cliente.")

    login(client, tech)
    response = client.get(f"{base(a)}/relations")
    page = plain_text(response)

    assert response.status_code == 200
    assert "Relaciones vigentes" in page
    assert "Relacionado con" in page and "Ticket B" in page
    assert "Mismo cliente." in page
    assert "Relacionar con otro ticket" in page
    assert "Marcar como duplicado" in page
    assert "Quitar" in page


def test_relating_through_the_screen(client, app, tech, pair):
    a, b = pair
    login(client, tech)

    response = client.post(
        f"{base(a)}/relations/add",
        data={"ticket": f"#{b}", "comentario": "Mismo cliente."},
        follow_redirects=True,
    )

    assert f"El ticket #{a} quedó relacionado con el #{b}." in plain_text(response)
    assert relation_count(app) == 1


@pytest.mark.parametrize(
    ("number", "message"),
    [
        ("", "Escribe el número del ticket."),
        ("abc", "Escribe el número del ticket, por ejemplo 12."),
        ("99999", "No existe el ticket #99999."),
    ],
)
def test_relating_through_the_screen_reports_bad_numbers(
    client,
    app,
    tech,
    pair,
    number,
    message,
):
    login(client, tech)
    response = client.post(
        f"{base(pair[0])}/relations/add",
        data={"ticket": number},
        follow_redirects=True,
    )

    assert message in plain_text(response)
    assert relation_count(app) == 0


def test_relating_with_itself_or_twice_is_reported(client, app, tech, pair):
    a, b = pair
    login(client, tech)

    own = client.post(
        f"{base(a)}/relations/add", data={"ticket": a}, follow_redirects=True
    )

    assert "consigo mismo" in plain_text(own)

    client.post(f"{base(a)}/relations/add", data={"ticket": b})
    twice = client.post(
        f"{base(b)}/relations/add", data={"ticket": a}, follow_redirects=True
    )

    assert "ya están relacionados" in plain_text(twice)
    assert relation_count(app) == 1


def test_a_long_comment_is_rejected_in_the_screen(client, app, tech, pair):
    a, b = pair
    login(client, tech)
    response = client.post(
        f"{base(a)}/relations/add",
        data={"ticket": b, "comentario": "x" * (MAX_RELATION_COMMENT_LENGTH + 1)},
        follow_redirects=True,
    )

    assert f"Máximo {MAX_RELATION_COMMENT_LENGTH} caracteres." in plain_text(response)
    assert relation_count(app) == 0


def test_removing_through_the_screen_asks_for_confirmation(
    client,
    app,
    tech,
    pair,
):
    a, b = pair

    with app.app_context():
        relation_id = add(a, b, tech["id"]).id

    login(client, tech)
    url = f"{base(a)}/relations/{relation_id}/remove"
    screen = client.get(url)

    assert screen.status_code == 200
    assert "Se quitará la relación" in text(screen)
    assert relation_count(app) == 1

    response = client.post(url, follow_redirects=True)

    assert f"Se quitó la relación con el ticket #{b}." in plain_text(response)
    assert relation_count(app) == 0


def test_removing_an_unknown_relation_in_the_screen_is_reported(
    client,
    tech,
    pair,
):
    login(client, tech)
    response = client.get(
        f"{base(pair[0])}/relations/999999/remove", follow_redirects=True
    )

    assert "Esa relación ya no existe o no se puede quitar." in plain_text(response)


def test_the_duplicate_screen_explains_what_will_happen(client, tech, pair):
    a, _ = pair
    login(client, tech)
    screen = client.get(f"{base(a)}/duplicate")
    page = plain_text(screen)

    assert screen.status_code == 200
    assert f"El ticket #{a} se cerrará con el motivo «Duplicado»" in page
    assert "Número del ticket" in page
    assert "Marcar como duplicado y cerrar" in page


def test_marking_a_duplicate_through_the_screen(client, app, tech, pair):
    a, b = pair
    login(client, tech)

    response = client.post(
        f"{base(a)}/duplicate",
        data={"ticket": b, "version": version_of(app, a), "comentario": "Igual."},
        follow_redirects=True,
    )
    page = plain_text(response)

    assert f"El ticket #{a} quedó cerrado como duplicado del #{b}." in page
    assert state_of(app, a) == "CERRADO"
    # El detalle del duplicado cerrado muestra el motivo y su relación.
    assert "Duplicado" in page
    assert "Duplicado de" in page and "Ticket B" in page

    with app.app_context():
        assert ticket_by_public_id(a).motivo_cierre.codigo == "DUPLICADO"


def test_the_principal_shows_its_duplicate(client, app, tech, pair):
    a, b = pair

    with app.app_context():
        duplicate(a, b, tech["id"])

    login(client, tech)
    page = plain_text(client.get(base(b)))

    assert "Su duplicado" in page and "Ticket A" in page


def test_the_duplicate_screen_keeps_what_was_typed_on_errors(
    client,
    app,
    tech,
    pair,
):
    a, _ = pair
    login(client, tech)
    response = client.post(
        f"{base(a)}/duplicate",
        data={"ticket": "99999", "version": version_of(app, a), "comentario": "Texto."},
    )

    assert response.status_code == 200
    assert "No existe el ticket #99999." in text(response)
    assert 'value="99999"' in response.get_data(as_text=True)
    assert "Texto." in response.get_data(as_text=True)
    assert state_of(app, a) == "NUEVO"


def test_the_duplicate_screen_needs_the_version(client, app, tech, pair):
    a, b = pair
    login(client, tech)
    response = client.post(f"{base(a)}/duplicate", data={"ticket": b})

    assert response.status_code == 200
    assert "No se pudo comprobar la versión del ticket" in text(response)
    assert state_of(app, a) == "NUEVO"


def test_a_stale_version_in_the_duplicate_screen_is_a_conflict(
    client,
    app,
    tech,
    pair,
):
    a, b = pair
    login(client, tech)
    response = client.post(
        f"{base(a)}/duplicate",
        data={"ticket": b, "version": 99},
        follow_redirects=True,
    )

    assert "Otra persona modificó este ticket" in plain_text(response)
    assert state_of(app, a) == "NUEVO"
    assert relation_count(app) == 0


def test_the_closed_summary_tells_the_requester_it_is_a_duplicate_but_not_of_what(
    client,
    app,
    tech,
    requester,
    pair,
):
    a, b = pair

    with app.app_context():
        duplicate(a, b, tech["id"], comment="Nota del equipo.")

    login(client, requester)
    page = plain_text(client.get(base(a)))

    assert "Duplicado" in page  # el motivo del cierre es público
    assert "Ticket B" not in page
    assert "Nota del equipo." not in page
    assert "Relación agregada" not in page


def test_closed_tickets_refuse_the_relation_screens_that_change_things(
    client,
    app,
    tech,
    pair,
):
    a, b = pair

    with app.app_context():
        relation_id = add(a, b, tech["id"]).id

    set_state(app, a, "CERRADO")
    login(client, tech)

    # Se puede ver la pantalla (las relaciones siguen visibles) pero no
    # cambiarlas.
    assert client.get(f"{base(a)}/relations").status_code == 200

    for url in (f"{base(a)}/duplicate", f"{base(a)}/relations/{relation_id}/remove"):
        response = client.get(url, follow_redirects=True)

        assert "Un ticket cerrado no se puede modificar." in plain_text(response)

    response = client.post(
        f"{base(a)}/relations/add", data={"ticket": b}, follow_redirects=True
    )

    assert "Un ticket cerrado no se puede modificar." in plain_text(response)


def test_the_duplicate_screen_is_not_offered_for_a_resolved_ticket(
    client,
    app,
    tech,
    pair,
):
    a, _ = pair
    set_state(app, a, "RESUELTO")
    login(client, tech)
    response = client.get(f"{base(a)}/duplicate", follow_redirects=True)

    assert "no se puede cerrar como duplicado" in plain_text(response)


def test_the_relation_screens_belong_to_the_tickets_menu(client, tech, pair):
    a, _ = pair
    login(client, tech)

    for url in (f"{base(a)}/relations", f"{base(a)}/duplicate"):
        html = client.get(url).get_data(as_text=True)

        assert 'aria-current="page"' in html
        assert "Tickets" in html


def test_relations_are_loaded_without_a_query_per_row(app, tech, trio):
    a, b, c = trio

    with app.app_context():
        add(a, b, tech["id"])
        add(a, c, tech["id"])

        ticket = ticket_by_public_id(a)
        statements = []

        def count(conn, cursor, statement, *args):
            statements.append(statement)

        from sqlalchemy import event

        event.listen(db.engine, "before_cursor_execute", count)

        try:
            views = list_relations(ticket)
            # Tocar el otro ticket, su estado y quién la creó no consulta más.
            for view in views:
                _ = (
                    view.other.estado.codigo,
                    view.relation.creada_por.nombre,
                    view.relation.tipo.codigo,
                )
        finally:
            event.remove(db.engine, "before_cursor_execute", count)

        assert len(views) == 2
        assert len(statements) == 1
