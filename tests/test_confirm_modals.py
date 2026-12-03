"""Confirmaciones en un modal (entrega 8 de `v0.9.0`, docs/11 22.1).

El modal (`static/js/common/confirm-modal.js`) muestra la pantalla de confirmación de
siempre y envía su mismo formulario. Del lado del servidor hay dos piezas, y esto las
comprueba:

- lo que el JavaScript propio pide con `X-WorkDesk-Fetch` recibe una redirección como
  `{"redirect": "..."}` en lugar de seguirla, y el aviso de la página de destino no se pierde;
- todo enlace marcado `data-confirm-modal` lleva a una pantalla cuyo formulario lleva
  `data-confirm` y un único `data-modal-dismiss`, que es lo que el modal sabe mostrar. Así,
  marcar un enlace que no corresponde (o cambiar una pantalla) se nota aquí.

Lo que pasa en el navegador lo prueba `test_browser.py`.
"""

from html.parser import HTMLParser
from pathlib import Path

from src.workdesk.extensions import db
from src.workdesk.knowledge.service import create_article, publish_article
from src.workdesk.models import (
    ArticleVisibility,
    Categoria,
    Estado,
    Grupo,
    Ticket,
    User,
)
from src.workdesk.responses import FETCH_HEADER
from src.workdesk.tickets.relations import add_relation
from tests.test_pages_smoke import ROLE_USERS, sign_in

FETCH = {FETCH_HEADER: "1"}
TEMPLATES = Path(__file__).resolve().parents[1] / "src" / "workdesk" / "templates"
# Siguen siendo pantallas (docs/12, fase 9): editar y la prioridad por el bloqueo de
# edición; escalar y asignar son formularios completos; restablecer muestra la contraseña.
NEVER_IN_A_MODAL = ("/edit", "/priority", "/escalate", "/assignment", "/reset-password")


class _Marks(HTMLParser):
    """Los enlaces marcados para abrirse en un modal, los formularios que el modal sabe
    mostrar y los botones que lo cierran."""

    def __init__(self):
        super().__init__()
        self.hrefs: list[str] = []
        self.confirm_forms = 0
        self.dismissers = 0

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)

        if tag == "a" and "data-confirm-modal" in values:
            self.hrefs.append(values["href"])

        if tag == "form" and "data-confirm" in values:
            self.confirm_forms += 1

        if "data-modal-dismiss" in values:
            self.dismissers += 1


def marks(html: str) -> _Marks:
    parser = _Marks()
    parser.feed(html)

    return parser


def marked_links(html: str) -> list[str]:
    return marks(html).hrefs


def _ticket_in(app, code: str) -> str:
    with app.app_context():
        return db.session.scalar(
            db.select(Ticket.public_id)
            .join(Estado, Estado.id == Ticket.estado_id)
            .where(Estado.codigo == code)
            .order_by(Ticket.id)
            .limit(1)
        )


# --- La redirección como dato -----------------------------------------------------------


def test_a_redirect_asked_by_the_page_script_arrives_as_data(seeded, app, client, make_user):
    number = _ticket_in(app, "EN_PROGRESO")
    sign_in(client, "TECNICO", make_user)
    response = client.post(
        f"/tickets/{number}/comments",
        data={"contenido": "Revisé el cableado.", "tipo": "PUBLICO"},
        headers=FETCH,
    )

    assert response.status_code == 200
    assert response.mimetype == "application/json"
    assert response.json["redirect"].startswith(f"/tickets/{number}")
    assert "Location" not in response.headers
    assert response.headers["Cache-Control"] == "no-store"
    assert FETCH_HEADER in response.headers["Vary"]

    # El aviso quedó guardado para la página a la que el script navega después.
    page = client.get(response.json["redirect"]).get_data(as_text=True)

    assert "Comentario publicado." in page


def test_without_the_header_a_redirect_is_a_redirect(seeded, app, client, make_user):
    number = _ticket_in(app, "EN_PROGRESO")
    sign_in(client, "TECNICO", make_user)
    response = client.post(
        f"/tickets/{number}/comments",
        data={"contenido": "Revisé el cableado.", "tipo": "PUBLICO"},
    )

    assert response.status_code == 302
    assert response.headers["Location"].startswith(f"/tickets/{number}")


def test_a_page_that_does_not_redirect_is_unchanged(seeded, app, client, make_user):
    number = _ticket_in(app, "EN_PROGRESO")
    sign_in(client, "TECNICO", make_user)
    response = client.get(f"/tickets/{number}/status/hold", headers=FETCH)

    assert response.status_code == 200
    assert response.mimetype == "text/html"
    assert marks(response.get_data(as_text=True)).confirm_forms == 1


def test_an_expired_session_sends_the_script_to_the_login(seeded, app, client):
    number = _ticket_in(app, "EN_PROGRESO")
    response = client.get(f"/tickets/{number}/status/hold", headers=FETCH)

    assert response.status_code == 200
    assert response.json["redirect"].startswith("/login")


def test_a_rejected_confirmation_comes_back_with_its_error(seeded, app, client, make_user):
    """Sin el motivo obligatorio, la pantalla vuelve con el error (200, no una redirección):
    el modal la muestra en su lugar."""
    number = _ticket_in(app, "RESUELTO")
    sign_in(client, "SUPERVISOR", make_user)

    with app.app_context():
        version = db.session.scalar(db.select(Ticket.version).where(Ticket.public_id == number))

    response = client.post(
        f"/tickets/{number}/status/close-exceptional",
        data={"version": version, "texto": ""},
        headers=FETCH,
    )

    assert response.status_code == 200
    assert response.mimetype == "text/html"
    html = response.get_data(as_text=True)

    assert marks(html).confirm_forms == 1
    assert "is-invalid" in html


# --- Cada enlace marcado lleva a algo que el modal sabe mostrar --------------------------


def _screens(app, client, make_user, role: str) -> list[str]:
    """Las pantallas con enlaces marcados que ve `role` con los datos de demostración."""
    numbers = [_ticket_in(app, code) for code in ("NUEVO", "EN_PROGRESO", "EN_ESPERA", "RESUELTO", "CERRADO")]
    paths = [f"/tickets/{number}" for number in numbers if number]

    if role == "SOLICITANTE":
        with app.app_context():
            own = db.session.scalar(
                db.select(Ticket.public_id)
                .join(User, User.id == Ticket.creado_por_usuario_id)
                .join(Estado, Estado.id == Ticket.estado_id)
                .where(User.username == ROLE_USERS["SOLICITANTE"], Estado.codigo == "RESUELTO")
                .limit(1)
            )

        return [f"/tickets/{own}"] if own else []

    # Una relación que se pueda quitar (las de la demostración son de duplicados cerrados).
    with app.app_context():
        ticket = db.session.scalar(db.select(Ticket).where(Ticket.public_id == numbers[1]))
        actor = db.session.scalar(db.select(User).where(User.username == ROLE_USERS["TECNICO"]))
        add_relation(ticket, numbers[0], actor=actor)
        db.session.commit()

    paths += [f"/tickets/{numbers[1]}/{page}" for page in ("relations", "requesters", "knowledge")]

    if role == "ADMINISTRADOR":
        with app.app_context():
            technician = db.session.scalar(
                db.select(User.id).where(User.username == ROLE_USERS["TECNICO"])
            )
            group = db.session.scalar(db.select(Grupo.id).order_by(Grupo.id).limit(1))
            category = db.session.scalar(db.select(Categoria.id).order_by(Categoria.id).limit(1))
            author = db.session.scalar(
                db.select(User).where(User.username == ROLE_USERS["TECNICO"])
            )
            reviewer = db.session.scalar(
                db.select(User).where(User.username == ROLE_USERS["SUPERVISOR"])
            )
            article = create_article(
                actor=author,
                title="La impresora no imprime",
                content="Revisa el papel.",
                category_id=category,
                visibility=ArticleVisibility.PUBLICO,
            )
            publish_article(article, actor=reviewer, expected_version=article.version)
            db.session.commit()
            article_id = article.id

        paths += [
            f"/users/{technician}",
            "/admin/categories",
            "/admin/priorities",
            "/admin/locations",
            "/admin/wait-reasons",
            "/admin/states",
            f"/groups/{group}",
            "/admin/sla",
            f"/knowledge/{article_id}",
        ]

    return paths


def _check_marked_links(app, client, make_user, role: str) -> set[str]:
    sign_in(client, role, make_user)
    hrefs = set()

    for path in _screens(app, client, make_user, role):
        page = client.get(path)

        assert page.status_code == 200, path
        hrefs.update(marked_links(page.get_data(as_text=True)))

    for href in sorted(hrefs):
        assert not href.split("?")[0].endswith(NEVER_IN_A_MODAL), href

        screen = client.get(href)
        html = screen.get_data(as_text=True)

        assert screen.status_code == 200, href
        assert html.count("data-confirm\n") + html.count("data-confirm ") == 1, href
        assert html.count("data-modal-dismiss") == 1, href

    return hrefs


def test_every_marked_link_of_the_staff_opens_a_confirmation(seeded, app, client, make_user):
    hrefs = _check_marked_links(app, client, make_user, "SUPERVISOR")
    kinds = {href.split("/")[-1] for href in hrefs}

    # Las de los tickets: estados, cierre sin validación y lo que se quita o elimina.
    assert {"resolve", "close", "reopen", "close-exceptional", "duplicate"} <= kinds
    assert any("/relations/" in href for href in hrefs)
    assert any("/requesters/" in href for href in hrefs)


def test_every_marked_link_of_the_administrator_opens_a_confirmation(
    seeded, app, client, make_user
):
    hrefs = _check_marked_links(app, client, make_user, "ADMINISTRADOR")

    for fragment in ("/users/", "/admin/categories/", "/admin/transitions/", "/groups/", "/admin/sla/", "/knowledge/"):
        assert any(fragment in href for href in hrefs), fragment


def test_the_requester_confirms_or_rejects_a_solution_in_a_modal(seeded, app, client, make_user):
    hrefs = _check_marked_links(app, client, make_user, "SOLICITANTE")

    assert {href.split("/")[-1] for href in hrefs} >= {"confirm", "reject"}


def test_every_confirmation_screen_can_be_closed_from_the_modal():
    """Toda pantalla con `data-confirm` tiene un único botón para cerrar el modal: sin él,
    «Cancelar» navegaría a otra página en lugar de cerrarlo."""
    screens = [
        path for path in TEMPLATES.rglob("*.html")
        if "data-confirm\n" in path.read_text(encoding="utf-8").replace("\r\n", "\n")
    ]

    assert len(screens) == 16

    for path in screens:
        text = path.read_text(encoding="utf-8")

        assert text.count("data-modal-dismiss") == 1, path.name
        assert text.count("<form") == 1, path.name


def test_the_priority_link_never_opens_a_modal(seeded, app, client, make_user):
    """Por si alguien marca la insignia de prioridad: esa pantalla toma el bloqueo de edición."""
    number = _ticket_in(app, "EN_PROGRESO")
    sign_in(client, "SUPERVISOR", make_user)
    html = client.get(f"/tickets/{number}").get_data(as_text=True)

    assert f"/tickets/{number}/priority" in html
    assert not [href for href in marked_links(html) if href.endswith("/priority")]
