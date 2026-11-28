"""WorkDesk en un navegador de verdad: lo que ninguna otra prueba ve.

El resto de la suite habla con la aplicación por el cliente de pruebas de Flask, que no
ejecuta JavaScript ni aplica la política de contenido. Aquí un Edge real (Playwright, con
el navegador ya instalado en el equipo) abre cada pantalla con cada rol sobre un servidor de
verdad y la base de pruebas. Así se vio que la casilla «marcar todos» de la reasignación
nunca había funcionado: dos scripts declaraban el mismo nombre y el segundo no llegaba a
ejecutarse.

- **Cada pantalla, con cada rol**, sin errores de JavaScript, sin violaciones de la política
  de contenido (`securitypolicyviolation`) y sin recursos que fallen.
- **Cada script propio hace lo que promete** (una prueba por script).
- **Los estáticos se guardan:** al pasar a otra pantalla, el servidor no recibe ninguna
  petición de un estático (`static_assets.py`).

Si Playwright no está instalado, o no hay un Edge en el equipo, estas pruebas se saltan (como
las de `pg_dump`). Otro navegador: `WORKDESK_TEST_BROWSER=chrome` (o `chromium`, después de
`playwright install chromium`).
"""

import logging
import os
import threading
from dataclasses import dataclass, field

import pytest
from werkzeug.serving import make_server

from src.workdesk.extensions import db
from src.workdesk.models import Estado, Ticket, User
from tests.demo_data import DEMO_PASSWORD
from tests.test_pages_smoke import ALLOWED, ROLE_USERS, TICKET_SCREENS

sync_api = pytest.importorskip("playwright.sync_api", reason="Playwright no está instalado.")
expect = sync_api.expect

CHANNEL = os.getenv("WORKDESK_TEST_BROWSER", "msedge")
ADMIN_USERNAME = "admin_browser"
SUPERVISOR_SCREENS = {"assignment", "escalate", "status/close-exceptional"}

# Anota en la página las violaciones de la política de contenido, que el navegador no
# convierte en errores de script.
_RECORD_VIOLATIONS = """
window.__cspViolations = [];
document.addEventListener("securitypolicyviolation", (event) => {
    window.__cspViolations.push(`${event.violatedDirective} ${event.blockedURI}`);
});
"""


@pytest.fixture(scope="module")
def browser():
    """Un navegador por proceso y módulo: arrancarlo cuesta un par de segundos."""
    with sync_api.sync_playwright() as playwright:
        try:
            instance = playwright.chromium.launch(channel=None if CHANNEL == "chromium" else CHANNEL)
        except sync_api.Error as error:
            pytest.skip(f"No se pudo abrir el navegador «{CHANNEL}»: {error.message.splitlines()[0]}")

        yield instance

        instance.close()


@dataclass
class LiveServer:
    url: str
    paths: list[str] = field(default_factory=list)

    def static_requests(self) -> list[str]:
        return [path for path in self.paths if path.startswith("/static/")]


@pytest.fixture()
def live_server(app):
    """La aplicación del test servida de verdad, en un puerto libre y en otro hilo. Anota la
    ruta de cada petición que recibe (lo que el navegador no tomó de su caché)."""
    logging.getLogger("werkzeug").setLevel(logging.WARNING)
    served = LiveServer(url="")

    def counting(environ, start_response):
        served.paths.append(environ["PATH_INFO"])

        return app(environ, start_response)

    server = make_server("127.0.0.1", 0, counting, threaded=True)
    served.url = f"http://127.0.0.1:{server.server_port}"
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    yield served

    server.shutdown()
    thread.join(timeout=10)
    server.server_close()


@dataclass
class Visit:
    """Lo que salió mal mientras se recorrían las pantallas."""

    errors: list[str] = field(default_factory=list)


def open_page(browser, live_server):
    """Una pestaña nueva (sin cookies ni caché de otro test) que anota los problemas."""
    context = browser.new_context(base_url=live_server.url)
    context.add_init_script(_RECORD_VIOLATIONS)
    page = context.new_page()
    visit = Visit()

    page.on("pageerror", lambda error: visit.errors.append(f"{page.url}: error de script: {error}"))
    page.on(
        "console",
        lambda message: message.type == "error"
        and visit.errors.append(f"{page.url}: consola: {message.text}"),
    )
    page.on(
        "response",
        lambda response: response.status >= 400
        and visit.errors.append(f"{page.url}: {response.status} {response.url}"),
    )
    page.on(
        "requestfailed",
        lambda request: "ERR_ABORTED" not in (request.failure or "")
        and visit.errors.append(f"{page.url}: falló {request.url}: {request.failure}"),
    )

    return page, visit


def sign_in(page, username, password):
    page.goto("/login")
    page.fill("#username", username)
    page.fill("#password", password)
    page.click("button[type=submit]")
    page.wait_for_url("**/dashboard")


def sign_in_as(page, role, make_user):
    if role == "ADMINISTRADOR":
        admin = make_user("ADMINISTRADOR", username=ADMIN_USERNAME)
        sign_in(page, admin["username"], admin["password"])
    else:
        sign_in(page, ROLE_USERS[role], DEMO_PASSWORD)


def visit(page, path):
    response = page.goto(path)
    page.wait_for_load_state("load")

    violations = page.evaluate("window.__cspViolations")

    return response, violations


def _ticket_numbers(app) -> dict[str, str]:
    """Un ticket en progreso y uno cerrado de la demostración."""
    with app.app_context():
        def first(code):
            return db.session.scalar(
                db.select(Ticket.public_id)
                .join(Estado, Estado.id == Ticket.estado_id)
                .where(Estado.codigo == code)
                .order_by(Ticket.id)
                .limit(1)
            )

        return {"open": first("EN_PROGRESO"), "closed": first("CERRADO")}


# --- Cada pantalla, con cada rol -----------------------------------------------------------


@pytest.mark.parametrize("role", ["SOLICITANTE", "TECNICO", "SUPERVISOR", "ADMINISTRADOR"])
def test_every_screen_works_in_a_real_browser(seeded, app, live_server, browser, make_user, role):
    page, problems = open_page(browser, live_server)
    sign_in_as(page, role, make_user)
    tickets = _ticket_numbers(app)
    paths = list(ALLOWED[role])

    if role == "SOLICITANTE":
        with app.app_context():
            own = db.session.scalar(
                db.select(Ticket.public_id)
                .join(User, User.id == Ticket.creado_por_usuario_id)
                .where(User.username == ROLE_USERS[role])
                .order_by(Ticket.id)
                .limit(1)
            )
        paths.append(f"/tickets/{own}")
    else:
        # Asignar a otros, escalar y el cierre excepcional son del Supervisor y del
        # Administrador: el Técnico recibe 403.
        screens = [s for s in TICKET_SCREENS if role != "TECNICO" or s not in SUPERVISOR_SCREENS]

        for number in tickets.values():
            paths.append(f"/tickets/{number}")
            paths += [f"/tickets/{number}/{screen}" for screen in screens]

    for path in paths:
        response, violations = visit(page, path)

        assert response.status < 400, f"{path}: {response.status}"
        assert violations == [], f"{path}: la política de contenido bloqueó {violations}"

    assert problems.errors == []


def test_every_static_file_is_fingerprinted_and_not_requested_again(seeded, live_server, browser):
    page, problems = open_page(browser, live_server)
    requested = []
    page.on("request", lambda request: "/static/" in request.url and requested.append(request.url))
    sign_in(page, ROLE_USERS["TECNICO"], DEMO_PASSWORD)
    visit(page, "/tickets")
    visit(page, "/knowledge")

    # Todo estático que piden las plantillas lleva su huella; las fuentes de Bootstrap Icons,
    # la suya propia (la escribe su hoja de estilos).
    assert requested
    assert [url for url in requested if "?v=" not in url and "/vendor/" not in url] == []

    # De vuelta a pantallas ya vistas, el navegador lo tiene todo: no pregunta por nada.
    before = len(live_server.paths)
    visit(page, "/tickets")
    visit(page, "/knowledge")
    again = [path for path in live_server.paths[before:] if path.startswith("/static/")]

    assert live_server.paths[before:]

    # El favicon lo pide el navegador por su cuenta (tiene su propia caché, aparte de la
    # de las páginas): no depende de WorkDesk.
    assert [path for path in again if "/img/brand/favicon" not in path] == []
    assert problems.errors == []


# --- Cada script propio hace lo que promete ------------------------------------------------


def test_select_all_in_the_reassignment_marks_and_unmarks_every_ticket(
    seeded, app, live_server, browser
):
    with app.app_context():
        origin = db.session.scalar(db.select(User.id).where(User.username == "valentina.pizarro"))

    page, problems = open_page(browser, live_server)
    sign_in(page, ROLE_USERS["SUPERVISOR"], DEMO_PASSWORD)
    visit(page, f"/reassign?origen={origin}")
    boxes = page.locator('input[name="tickets"]')

    assert boxes.count() > 1
    assert all(boxes.nth(i).is_checked() for i in range(boxes.count()))

    page.uncheck("[data-select-all]")

    assert not any(boxes.nth(i).is_checked() for i in range(boxes.count()))

    boxes.first.check()

    assert not page.is_checked("[data-select-all]")

    page.check("[data-select-all]")

    assert all(boxes.nth(i).is_checked() for i in range(boxes.count()))
    assert problems.errors == []


def test_the_collapsed_sidebar_is_remembered_and_never_animates_on_load(
    seeded, live_server, browser
):
    page, problems = open_page(browser, live_server)
    page.set_viewport_size({"width": 1280, "height": 800})
    sign_in(page, ROLE_USERS["TECNICO"], DEMO_PASSWORD)
    sidebar = page.locator(".app-sidebar")

    assert sidebar.bounding_box()["width"] == 248

    page.click("#sidebar-toggle")

    # `expect` y no `wait_for_function`: este evalúa texto como código y la política de
    # contenido de WorkDesk no lo permite (no admite `'unsafe-eval'`).
    expect(sidebar).to_have_css("width", "72px")
    assert page.get_attribute("#sidebar-toggle", "aria-expanded") == "false"

    # En la página siguiente la barra ya está contraída al pintarse: ninguna transición.
    page.goto("/tickets", wait_until="domcontentloaded")

    assert page.evaluate("document.documentElement.classList.contains('sidebar-collapsed')")
    assert page.evaluate("document.getAnimations().filter((a) => a instanceof CSSTransition).length") == 0
    assert sidebar.bounding_box()["width"] == 72
    assert page.get_attribute("#sidebar-toggle", "aria-expanded") == "false"

    page.click("#sidebar-toggle")
    expect(sidebar).to_have_css("width", "248px")
    page.reload()

    assert sidebar.bounding_box()["width"] == 248
    assert problems.errors == []


def test_the_login_shows_and_hides_the_password(live_server, browser):
    page, problems = open_page(browser, live_server)
    visit(page, "/login")
    page.fill("#password", "secreto")
    page.click("#password-toggle")

    assert page.get_attribute("#password", "type") == "text"
    assert page.get_attribute("#password-toggle", "aria-pressed") == "true"

    page.click("#password-toggle")

    assert page.get_attribute("#password", "type") == "password"
    assert problems.errors == []


def test_the_counter_follows_what_is_typed(seeded, app, live_server, browser):
    number = _ticket_numbers(app)["open"]
    page, problems = open_page(browser, live_server)
    sign_in(page, ROLE_USERS["TECNICO"], DEMO_PASSWORD)
    visit(page, f"/tickets/{number}")
    field_id = page.get_attribute("[data-counter-for]", "data-counter-for")
    page.fill(f"#{field_id}", "Hola equipo")

    assert page.inner_text(f'[data-counter-for="{field_id}"]').startswith("11/")
    assert problems.errors == []


def test_the_wait_reason_asks_for_a_text_only_when_it_allows_one(seeded, app, live_server, browser):
    number = _ticket_numbers(app)["open"]
    page, problems = open_page(browser, live_server)
    sign_in(page, ROLE_USERS["TECNICO"], DEMO_PASSWORD)
    visit(page, f"/tickets/{number}/status/hold")
    select = page.locator("[data-wait-reason-select]")
    text_block = page.locator("[data-wait-reason-text]")

    assert text_block.is_hidden()

    select.select_option(page.locator('option[data-allows-text="true"]').first.get_attribute("value"))

    assert text_block.is_visible()

    select.select_option(page.locator('option[data-allows-text="false"]').first.get_attribute("value"))

    assert text_block.is_hidden()
    assert problems.errors == []


def test_the_requester_list_can_be_searched(seeded, live_server, browser):
    page, problems = open_page(browser, live_server)
    sign_in(page, ROLE_USERS["TECNICO"], DEMO_PASSWORD)
    visit(page, "/tickets/new")
    search = page.locator("[data-checklist-search] input")
    items = page.locator("[data-checklist-item]")

    assert search.is_visible()

    search.fill("javiera")
    visible = [items.nth(i) for i in range(items.count()) if items.nth(i).is_visible()]

    assert len(visible) == 1
    assert "Javiera" in visible[0].inner_text()

    search.fill("nadie se llama así")

    assert page.locator("[data-checklist-empty]").is_visible()
    assert problems.errors == []


def test_the_manual_temporary_password_appears_only_when_chosen(live_server, browser, make_user):
    page, problems = open_page(browser, live_server)
    admin = make_user("ADMINISTRADOR", username=ADMIN_USERNAME)
    sign_in(page, admin["username"], admin["password"])
    visit(page, "/users/new")
    manual = page.locator("#manual-password-field")

    assert manual.is_hidden()

    page.check('[data-password-mode][value="manual"]')

    assert manual.is_visible()
    expect(page.locator("#temporary_password")).to_be_focused()

    page.check('[data-password-mode]:not([value="manual"])')

    assert manual.is_hidden()
    assert page.locator("#temporary_password").is_disabled()
    assert problems.errors == []


# --- El bloqueo de edición avisa cuando se pierde --------------------------------------------


def _editing(app, live_server, browser):
    """Un Técnico con la pantalla de edición abierta y un latido cada segundo."""
    app.config["EDIT_LOCK_HEARTBEAT_SECONDS"] = 1
    number = _ticket_numbers(app)["open"]
    page, problems = open_page(browser, live_server)
    sign_in(page, ROLE_USERS["TECNICO"], DEMO_PASSWORD)
    visit(page, f"/tickets/{number}/edit")
    notice = page.locator("[data-edit-lock-notice]")

    assert notice.is_hidden()

    return page, problems, number, notice


def test_the_edit_screen_warns_when_someone_releases_the_lock(seeded, app, live_server, browser):
    page, problems, number, notice = _editing(app, live_server, browser)
    supervisor = app.test_client()
    supervisor.post("/login", data={"username": ROLE_USERS["SUPERVISOR"], "password": DEMO_PASSWORD})

    assert supervisor.post(f"/tickets/{number}/lock/revoke", data={"motivo": ""}).status_code == 302

    expect(notice).to_be_visible(timeout=5000)
    expect(notice).to_contain_text("No podrás guardar tus cambios")
    expect(page.locator('form[data-edit-lock] button[type="submit"]').first).to_be_disabled()
    # El 409 del latido es justo lo que se prueba (el navegador lo anota también en la
    # consola, sin la dirección): cualquier otro problema, no.
    assert [error for error in problems.errors if "409" not in error] == []


def test_the_edit_screen_warns_when_the_session_ends(seeded, app, live_server, browser):
    """Antes el latido seguía en silencio y la persona perdía lo escrito al guardar (la
    sesión ya no existía y volvía al inicio de sesión)."""
    page, problems, _number, notice = _editing(app, live_server, browser)
    page.context.clear_cookies()

    expect(notice).to_be_visible(timeout=5000)
    expect(notice).to_contain_text("Tu sesión terminó")
    expect(page.locator('form[data-edit-lock] button[type="submit"]').first).to_be_disabled()
    assert problems.errors == []
