"""Sugerencias de la base de conocimiento al crear un ticket (EVO-01, `v0.9.0`).

Mientras alguien escribe el título, `/knowledge/suggest` devuelve las guías que podrían
resolverlo. Se comprueba que solo ofrece lo que esa persona puede leer (publicado y, para un
Solicitante, público), que basta con una palabra significativa, que no guarda nada y que la
pantalla de creación trae el panel.
"""

import pytest

from src.workdesk.extensions import db
from src.workdesk.knowledge.queries import SUGGEST_LIMIT, suggest_articles
from src.workdesk.models import User
from tests import test_knowledge_screens as screens

# Los mismos datos que las pantallas de la base de conocimiento.
people = screens.people
category = screens.category
make_article = screens.make_article
sign_in = screens.sign_in

SUGGEST = "/knowledge/suggest"


def _titles(client, text: str) -> str:
    return client.get(SUGGEST, query_string={"q": text}).get_data(as_text=True)


@pytest.fixture()
def library(make_article):
    return {
        "printer": make_article(title="La impresora no imprime", content="Revisa el papel."),
        "wifi": make_article(title="Conectarse al wifi", content="Elige la red de la oficina."),
        "draft": make_article(title="Impresora en borrador", publish=False),
        "private": make_article(title="Impresora del equipo de soporte", public=False),
        "off": make_article(title="Impresora retirada", active=False),
    }


def test_a_requester_gets_published_public_articles_only(client, sign_in, library):
    sign_in("SOLICITANTE")
    html = _titles(client, "mi impresora no funciona")

    assert "La impresora no imprime" in html
    assert "Esto podría ayudarte" in html
    assert "borrador" not in html
    assert "equipo de soporte" not in html
    assert "retirada" not in html
    assert "wifi" not in html


def test_staff_also_gets_private_articles(client, sign_in, library):
    sign_in("TECNICO")
    html = _titles(client, "impresora")

    assert "Impresora del equipo de soporte" in html
    assert "borrador" not in html


def test_one_meaningful_word_is_enough(client, sign_in, library):
    """Un título libre rara vez trae todas las palabras del artículo."""
    sign_in("SOLICITANTE")

    assert "Conectarse al wifi" in _titles(client, "no tengo wifi en la bodega")


def test_short_or_common_words_suggest_nothing(client, sign_in, library):
    sign_in("SOLICITANTE")

    for text in ("", "no", "la red", "tengo un problema", "1234 5678"):
        assert _titles(client, text).strip() == "", text


def test_the_links_open_in_another_tab_so_nothing_typed_is_lost(client, sign_in, library):
    sign_in("SOLICITANTE")
    html = _titles(client, "impresora")

    assert 'target="_blank"' in html
    assert 'rel="noopener"' in html
    assert "se abre en otra pestaña" in html


def test_the_answer_is_not_cached_and_needs_a_session(client, sign_in, library):
    assert client.get(SUGGEST, query_string={"q": "impresora"}).status_code == 302

    sign_in("SOLICITANTE")
    response = client.get(SUGGEST, query_string={"q": "impresora"})

    assert response.status_code == 200
    assert "no-store" in response.headers["Cache-Control"]


def test_there_are_at_most_five_suggestions(app, people, make_article):
    for number in range(SUGGEST_LIMIT + 3):
        make_article(title=f"Impresora del piso {number}")

    with app.app_context():
        requester = db.session.get(User, people["SOLICITANTE"]["id"])

        assert len(suggest_articles(requester, "impresora")) == SUGGEST_LIMIT


def test_the_ticket_form_has_the_suggestion_panel(client, sign_in, library):
    sign_in("SOLICITANTE")
    html = client.get("/tickets/new").get_data(as_text=True)

    assert "data-kb-suggest" in html
    assert 'data-url="/knowledge/suggest"' in html
    assert "js/tickets/kb-suggest.js" in html


def test_the_suggestions_cost_the_same_queries_with_many_articles(app, client, sign_in, make_article):
    make_article(title="Impresora del piso 0")
    sign_in("SOLICITANTE")
    url = f"{SUGGEST}?q=impresora"
    one = screens._queries(app, client, url)

    for number in range(1, 9):
        make_article(title=f"Impresora del piso {number}")

    assert screens._queries(app, client, url) == one
