"""WorkDesk en un navegador de verdad: lo que ninguna otra prueba ve.

El resto de la suite habla con la aplicación por el cliente de pruebas de Flask, que no
ejecuta JavaScript ni aplica la política de contenido. Aquí un Edge real (Playwright, con
el navegador ya instalado en el equipo) abre cada pantalla con cada rol sobre un servidor de
verdad y la base de pruebas. Así se vio que la casilla «marcar todos» de la reasignación
nunca había funcionado: dos scripts declaraban el mismo nombre y el segundo no llegaba a
ejecutarse.

- **Cada pantalla, con cada rol**, sin errores de JavaScript, sin violaciones de la política
  de contenido (`securitypolicyviolation`) y sin recursos que fallen.
- **Cada pantalla cabe a cualquier ancho** (375, 768 y 992 px): ni la página ni una tabla se
  desplazan de lado, y las tablas se leen como tarjetas en el móvil. En un celular de verdad
  (User-Agent y pantalla táctil), cada opción del menú se abre sin perder la sesión.
- **Cada color sale de un token** (el ensayo del tema oscuro): con otros valores en los
  tokens, nada visible queda pintado como antes.
- **Cada pantalla pasa la auditoría en los dos temas** (`v1.1.0`): contraste AA, foco visible,
  tamaño de los controles y campos con nombre, con los colores del claro y del oscuro; también
  lo que aparece al abrir algo (los menús, un modal, el aviso de éxito, el visor de imágenes).
- **Cada script propio hace lo que promete** (una prueba por script).
- **Los estáticos se guardan:** al pasar a otra pantalla, el servidor no recibe ninguna
  petición de un estático (`static_assets.py`).

Si Playwright no está instalado, o no hay un Edge en el equipo, estas pruebas se saltan (como
las de `pg_dump`). Otro navegador: `WORKDESK_TEST_BROWSER=chrome` (o `chromium`, después de
`playwright install chromium`).
"""

import io
import logging
import os
import re
import struct
import threading
import zlib
from dataclasses import dataclass, field
from datetime import timedelta
from io import BytesIO
from pathlib import Path

import pytest
from werkzeug.datastructures import FileStorage
from werkzeug.serving import make_server

from src.workdesk.extensions import db
from src.workdesk.formatting import local_day
from src.workdesk.models import Comment, Estado, Ticket, TipoTarea, User
from tests.demo_data import DEMO_PASSWORD
from tests.test_frontend_conventions import DARK_THEME, LIGHT_THEME
from tests.test_pages_smoke import ALLOWED, ROLE_USERS, TICKET_SCREENS
from tests.test_session_limits import DESKTOP, DEVTOOLS_REQUESTS
from tests.test_ticket_attachments import PDF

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


def open_page(browser, live_server, theme="light"):
    """Una pestaña nueva (sin cookies ni caché de otro test) que anota los problemas. `theme`
    es el tema del sistema operativo (`prefers-color-scheme`): el de las cuentas de prueba, que
    no eligieron ninguno («Según el sistema»), y el del Login."""
    context = browser.new_context(base_url=live_server.url, color_scheme=theme)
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


@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("role", ["SOLICITANTE", "TECNICO", "SUPERVISOR", "ADMINISTRADOR"])
def test_every_screen_works_in_a_real_browser(seeded, app, live_server, browser, make_user, role, theme):
    page, problems = open_page(browser, live_server, theme)
    sign_in_as(page, role, make_user)

    assert page.evaluate(THEME_ATTRIBUTES) == [theme, theme]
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

    findings = {}

    for path in paths:
        response, violations = visit(page, path)

        assert response.status < 400, f"{path}: {response.status}"
        assert violations == [], f"{path}: la política de contenido bloqueó {violations}"

        found = inspect(page, theme)

        # El ancho no depende del tema: se mide una vez, en el claro.
        if theme == "light" and (overflow := horizontal_overflow(page)):
            found["se desplaza de lado"] = overflow

        if found:
            findings[path] = found

    assert problems.errors == []
    # El ensayo del tema oscuro y la auditoría de accesibilidad (ver `inspect`).
    assert findings == {}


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


# --- Los colores salen de los tokens -------------------------------------------------------

# Da a cada token de color otro valor (uno distinto por token) en la propia página, como hará
# el tema oscuro, y devuelve los elementos visibles que siguen pintados como antes. Se cambia
# por CSSOM (`style.setProperty`), que la política de contenido permite: no es un estilo en
# línea escrito en el HTML. Desde la entrega 4 de `v0.9.0` no hay excepciones: también los
# componentes de Bootstrap (avisos, pestañas, paginación, casillas, la cruz de cerrar...) los
# siguen.
_REPAINT = r"""(names) => {
    const props = ['color', 'background-color', 'border-top-color', 'border-left-color', 'outline-color', 'box-shadow'];
    // Solo lo que se ve: el contenido de un <details> cerrado ni siquiera recalcula su estilo, y
    // lo que es solo para lectores de pantalla (`visually-hidden`) no se pinta.
    const elements = [...document.querySelectorAll('body *')]
        .filter((el) => el.checkVisibility() && !el.closest('.visually-hidden'));
    const read = () => elements.map((el) => { const style = getComputedStyle(el); return props.map((p) => style.getPropertyValue(p)); });
    const before = read();
    const root = document.documentElement;
    names.forEach((name, index) => {
        const value = getComputedStyle(root).getPropertyValue(name).trim();
        const sentinel = `${index + 1} 7 9`;
        root.style.setProperty(name, /^\d+, \d+, \d+$/.test(value) ? sentinel.replaceAll(' ', ', ')
            : value.replace(/#[0-9a-f]{3,8}\b|rgb\([^)]*\)/gi, `rgb(${sentinel})`));
    });
    // Sin esto, lo que tiene una transición de color (la barra lateral) devolvería todavía
    // el valor de partida.
    document.getAnimations().forEach((animation) => animation.finish());
    const after = read();
    root.removeAttribute('style');
    // Volver a los valores de siempre dispara otra vez las transiciones: que terminen, para que
    // lo que se mida después (la auditoría de accesibilidad) vea los colores reales.
    document.getAnimations().forEach((animation) => animation.finish());
    return elements.flatMap((el, i) => props
        .filter((p, j) => before[i][j] === after[i][j] && !/^none$|^rgba\(0, 0, 0, 0\)/.test(before[i][j]))
        .map((p) => `${el.tagName.toLowerCase()}#${el.id || el.name || ''}.${[...el.classList].join('.')} ${p}: ${before[i][props.indexOf(p)]}`));
}"""


def repaint(page) -> list[str]:
    """El ensayo del tema oscuro sobre la página abierta: lo que sigue pintado como antes."""
    return page.evaluate(_REPAINT, list(LIGHT_THEME))


# --- El modo oscuro de Bootstrap no pinta por su cuenta (`v1.1.0`) ----------------------------

# Cambia los atributos de tema de <html> que se le den (`data-wd-theme`, `data-bs-theme`; `null`
# los quita) y devuelve lo que se pinta distinto. Los colores del tema oscuro los ponen los
# tokens de WorkDesk (`data-wd-theme`); el modo oscuro de Bootstrap (`data-bs-theme`, con sus
# propios grises azulados) no debe aportar ninguno: con los tokens claros, pasar solo
# `data-bs-theme` a oscuro no puede cambiar nada de lo que se ve. Si algo cambia, es un color de
# Bootstrap que `theme.css` no traduce a un token. La única diferencia que se admite es la
# flecha de los <select>: Bootstrap la dibuja con una imagen de un color fijo y en su modo
# oscuro usa una clara, que es lo que el tema oscuro necesita sobre un campo oscuro.
_THEME_CHANGES = r"""([start, end]) => {
    const props = ['color', 'background-color', 'border-top-color', 'border-right-color',
        'border-bottom-color', 'border-left-color', 'outline-color', 'box-shadow', 'background-image',
        'filter', 'fill', 'stroke', 'text-decoration-color', 'caret-color', 'accent-color'];
    const root = document.documentElement;
    const elements = [root, ...document.querySelectorAll('body *')]
        .filter((el) => el.checkVisibility() && !el.closest('.visually-hidden'));
    const read = () => elements.map((el) => { const style = getComputedStyle(el); return props.map((p) => style.getPropertyValue(p)); });
    const finish = () => document.getAnimations().forEach((animation) => animation.finish());
    const put = (attributes) => Object.entries(attributes)
        .forEach(([name, value]) => (value === null ? root.removeAttribute(name) : root.setAttribute(name, value)));
    const saved = Object.fromEntries(Object.keys({...start, ...end}).map((name) => [name, root.getAttribute(name)]));
    put(start);
    finish();
    const before = read();
    put(end);
    finish();
    const after = read();
    put(saved);
    finish();
    return elements.flatMap((el, i) => props
        .filter((p, j) => before[i][j] !== after[i][j] && !(p === 'background-image' && el.matches('select.form-select')))
        .map((p) => `${el.tagName.toLowerCase()}#${el.id || el.name || ''}.${[...el.classList].join('.')} ${p}: ${before[i][props.indexOf(p)]} -> ${after[i][props.indexOf(p)]}`));
}"""


def theme_changes(page, start: dict, end: dict) -> list[str]:
    """Lo que se pinta distinto en la página abierta al pasar de unos atributos de tema a otros
    (`{"data-bs-theme": "dark"}`; `None` quita el atributo)."""
    return page.evaluate(_THEME_CHANGES, [start, end])


BOOTSTRAP_LIGHT = {"data-wd-theme": "light", "data-bs-theme": "light"}
BOOTSTRAP_DARK = {"data-wd-theme": "light", "data-bs-theme": "dark"}


def bootstrap_dark_changes(page) -> list[str]:
    """Lo que el modo oscuro de Bootstrap cambiaría por su cuenta, con los tokens claros."""
    return theme_changes(page, BOOTSTRAP_LIGHT, BOOTSTRAP_DARK)


# La auditoría de accesibilidad (contraste AA, foco visible, tamaño de los controles y campos con
# nombre): ver el propio archivo.
_AUDIT = (Path(__file__).with_name("accessibility_audit.js")).read_text(encoding="utf-8")


def inspect(page, theme="light") -> dict[str, list[str]]:
    """Lo que no cumple en la página abierta, solo con lo que encontró algo: la auditoría de
    accesibilidad con los colores del tema que tiene y, en el claro, también el ensayo del
    tema oscuro y el modo oscuro de Bootstrap (los dos miran de dónde sale cada color, que es
    lo mismo en los dos temas)."""
    found = page.evaluate(_AUDIT)

    if theme == "light":
        found = {
            "tema oscuro": repaint(page),
            "modo oscuro de Bootstrap": bootstrap_dark_changes(page),
            **found,
        }

    return {kind: items for kind, items in found.items() if items}


@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("width", [1280, 390])
def test_the_screens_outside_the_tour_also_pass_the_checks(seeded, app, live_server, browser, width, theme):
    """Lo que el recorrido de cada rol no visita: el inicio de sesión, la página de error, el
    contador de filtros del listado (solo aparece con un filtro aplicado), la solución que un
    solicitante confirma (el único botón verde), la barra lateral del móvil y todo, a 390 px."""
    error_page, _ = open_page(browser, live_server, theme)
    error_page.set_viewport_size({"width": width, "height": 900})
    error_page.goto("/no-existe")
    results = {"/no-existe": inspect(error_page, theme)}
    error_page.context.close()

    page, problems = open_page(browser, live_server, theme)
    page.set_viewport_size({"width": width, "height": 900})
    visit(page, "/login")
    results["/login"] = inspect(page, theme)
    sign_in(page, ROLE_USERS["SUPERVISOR"], DEMO_PASSWORD)
    visit(page, "/tickets?vista=todos&prioridad=1")
    page.get_by_text("Más filtros").click()
    page.evaluate("document.getAnimations().forEach((animation) => animation.finish())")
    results["/tickets?prioridad=1"] = inspect(page, theme)

    if width < 992:
        page.click("[data-bs-toggle='offcanvas'][data-bs-target='#app-sidebar']")
        # Abierta del todo: mientras se desliza, Bootstrap todavía mueve el foco a la barra.
        expect(page.locator("#app-sidebar")).to_have_class(re.compile(r"\bshow\b"))
        expect(page.locator("#app-sidebar")).not_to_have_class(re.compile(r"\bshowing\b"))
        results["barra lateral"] = inspect(page, theme)

    requester, problems_of_requester = open_page(browser, live_server, theme)
    requester.set_viewport_size({"width": width, "height": 900})
    sign_in(requester, ROLE_USERS["SOLICITANTE"], DEMO_PASSWORD)
    # Cada solicitante de la demostración tiene una solución por revisar: su dashboard la enlaza.
    requester.get_by_role("link", name="Revisar resolución").click()
    expect(requester.locator(".btn-success")).to_be_visible()
    results["solución por confirmar"] = inspect(requester, theme)

    assert results == {path: {} for path in results}
    assert problems.errors == problems_of_requester.errors == []


# Cada insignia y cada barra con un tono, con el color que pinta el navegador y el de su token.
_TONE_PAINT = r"""() => {
    const rgb = (hex) => `rgb(${[1, 3, 5].map((i) => parseInt(hex.trim().slice(i, i + 2), 16)).join(', ')})`;
    const token = (name) => rgb(getComputedStyle(document.documentElement).getPropertyValue(name));
    return [...document.querySelectorAll('[class*="badge-tone-"], [class*="wd-fill-"]')].map((el) => {
        const [, kind, tone] = el.className.match(/(badge-tone|wd-fill)-(\w+)/);
        const expected = token(`--wd-tone-${tone}-${kind === 'wd-fill' ? 'strong' : 'bg'}`);
        return [el.className, getComputedStyle(el).backgroundColor, expected];
    });
}"""


def test_every_badge_and_bar_paints_the_colour_of_its_tone(seeded, live_server, browser):
    """La clase no basta: una hoja que se carga después puede pisar el color (pasó con las
    barras de los reportes). Aquí se mira lo que pinta el navegador."""
    page, problems = open_page(browser, live_server)
    page.set_viewport_size({"width": 1280, "height": 900})
    sign_in(page, ROLE_USERS["SUPERVISOR"], DEMO_PASSWORD)
    painted = []

    for path in ("/reports", "/workload", "/tickets", "/dashboard"):
        visit(page, path)
        painted += page.evaluate(_TONE_PAINT)

    assert {kind for kind in ("badge-tone", "wd-fill") if any(kind in row[0] for row in painted)} == {
        "badge-tone",
        "wd-fill",
    }
    assert [row for row in painted if row[1] != row[2]] == []
    assert problems.errors == []


# --- Cada pantalla cabe a cualquier ancho ----------------------------------------------------

# La página y las tablas que se desplazan de lado, con cuánto les sobra.
_OVERFLOW = r"""() => {
    const found = [];
    const extra = document.documentElement.scrollWidth - document.documentElement.clientWidth;
    if (extra > 0) found.push(`la página: ${extra} px`);
    for (const box of document.querySelectorAll('.table-responsive')) {
        if (box.checkVisibility() && box.scrollWidth > box.clientWidth + 1) {
            found.push(`una tabla: ${box.scrollWidth - box.clientWidth} px`);
        }
    }
    return found;
}"""

# Los anchos de docs/11 (31): móvil, tablet y el primero con la barra lateral.
WIDTHS = (375, 768, 992)


def horizontal_overflow(page) -> list[str]:
    """Lo que se desplaza de lado en la pantalla abierta, a cada ancho. Deja el de partida."""
    original = page.viewport_size
    found = []

    for width in WIDTHS:
        page.set_viewport_size({"width": width, "height": 800})
        found += [f"{width} px, {item}" for item in page.evaluate(_OVERFLOW)]

    page.set_viewport_size(original)

    return found


def test_on_a_phone_every_table_reads_as_a_list_of_cards(seeded, live_server, browser):
    page, problems = open_page(browser, live_server)
    page.set_viewport_size({"width": 375, "height": 800})
    sign_in(page, ROLE_USERS["SUPERVISOR"], DEMO_PASSWORD)
    visit(page, "/workload")
    first_cell = page.locator("table.table-stack.is-labelled tbody tr td, table.table-stack.is-labelled tbody tr th").first

    expect(first_cell).to_have_css("display", "block")
    # El rótulo de cada celda es el de su columna, y se escribe solo: «Activos», no «Activos » ni
    # un texto repetido a mano.
    labels = page.locator("table.table-stack").first.locator("tbody tr").first.locator("[data-label]")
    assert labels.count() >= 6
    assert labels.nth(1).get_attribute("data-label") == "Activos"
    # Sigue siendo una tabla para un lector de pantalla: al cambiar `display`, los roles
    # explícitos lo aseguran (el selector por rol de Playwright lee el HTML, así que se miran
    # los atributos).
    table = page.locator("table.table-stack").first
    assert table.get_attribute("role") == "table"
    assert table.locator("thead th").first.get_attribute("role") == "columnheader"
    assert table.locator("tbody tr").first.get_attribute("role") == "row"
    assert {cell.get_attribute("role") for cell in table.locator("tbody tr").first.locator("td, th").all()} <= {"cell", "rowheader"}

    page.set_viewport_size({"width": 1280, "height": 800})

    expect(first_cell).to_have_css("display", "table-cell")
    assert problems.errors == []


def test_without_javascript_nothing_scrolls_the_page_sideways(seeded, live_server, browser, make_user):
    """Sin JavaScript las tablas no se apilan: se desplazan dentro de su recuadro, sin mover la
    página."""
    context = browser.new_context(base_url=live_server.url, java_script_enabled=False)
    page = context.new_page()
    page.set_viewport_size({"width": 375, "height": 800})
    sign_in_as(page, "ADMINISTRADOR", make_user)

    # Las pantallas de administración eran las que ensanchaban toda la página (sus tablas
    # llevan textos solo para lectores de pantalla).
    for path in ("/workload", "/reports", "/dashboard", "/tickets?vista=todos", "/admin/states", "/admin/sla",
                 "/admin/audit", "/admin/categories", "/groups", "/users"):
        page.goto(path)
        extra = page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")

        assert extra <= 0, path

    context.close()


def test_the_search_opens_from_a_button_on_a_phone(seeded, live_server, browser):
    page, problems = open_page(browser, live_server)
    page.set_viewport_size({"width": 375, "height": 800})
    sign_in(page, ROLE_USERS["TECNICO"], DEMO_PASSWORD)
    expect(page.locator("#mobile-search")).to_be_hidden()

    # Otras pruebas dejan pestañas abiertas: esta tiene que ser la activa para tener el foco.
    page.bring_to_front()
    page.get_by_label("Abrir la búsqueda").click()
    box = page.locator("#mobile-search")

    expect(box).to_be_visible()
    expect(box).to_be_focused()
    panel = page.locator(".topbar-search__panel").bounding_box()
    assert panel["x"] >= 0 and panel["x"] + panel["width"] <= 375
    # De verdad se ve: lo que hay bajo su centro es el panel (un recorte lo dejaría invisible
    # aunque tenga tamaño).
    x, y = panel["x"] + panel["width"] / 2, panel["y"] + panel["height"] / 2
    assert page.evaluate("([x, y]) => !!document.elementFromPoint(x, y)?.closest('.topbar-search__panel')", [x, y])

    box.fill("wifi")
    box.press("Enter")
    page.wait_for_url("**/tickets?vista=todos&q=wifi")

    assert page.locator("h1").inner_text() == "Tickets"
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


# Dónde está cada icono de la barra lateral y el isotipo, y cuánto se ve cada texto.
_SIDEBAR_GEOMETRY = r"""() => ({
    icons: [...document.querySelectorAll('.app-sidebar .sidebar-link__icon')].map((el) => {
        const box = el.getBoundingClientRect();
        return [Math.round(box.left), Math.round(box.top)];
    }),
    mark: (({ left, top, width }) => [Math.round(left), Math.round(top), Math.round(width)])(
        document.querySelector('.sidebar-brand__mark').getBoundingClientRect()),
    texts: [...document.querySelectorAll('.app-sidebar .sidebar-link__label, .sidebar-brand__wordmark')]
        .map((el) => getComputedStyle(el).opacity),
})"""


def test_contracting_the_sidebar_moves_no_icon_and_keeps_every_name(seeded, live_server, browser):
    """Al contraer, los iconos y el isotipo se quedan donde estaban (antes, los iconos saltaban
    al centro y el logotipo se cambiaba de golpe) y solo se desvanecen los textos. Los textos
    siguen siendo el nombre de cada enlace para un lector de pantalla."""
    page, problems = open_page(browser, live_server)
    page.set_viewport_size({"width": 1280, "height": 800})
    sign_in(page, ROLE_USERS["SUPERVISOR"], DEMO_PASSWORD)
    expanded = page.evaluate(_SIDEBAR_GEOMETRY)

    page.click("#sidebar-toggle")
    expect(page.locator(".app-sidebar")).to_have_css("width", "72px")
    page.evaluate("document.getAnimations().forEach((animation) => animation.finish())")
    collapsed = page.evaluate(_SIDEBAR_GEOMETRY)

    assert len(expanded["icons"]) > 8
    assert collapsed["icons"] == expanded["icons"]
    assert collapsed["mark"] == expanded["mark"]
    assert set(expanded["texts"]) == {"1"}
    assert set(collapsed["texts"]) == {"0"}
    # El isotipo, centrado en los 72 px de la barra contraída, como cada icono.
    assert abs(collapsed["mark"][0] + collapsed["mark"][2] / 2 - 36) <= 1
    expect(page.get_by_role("link", name="Tickets", exact=True)).to_be_visible()
    expect(page.get_by_role("button", name="Expandir menú")).to_be_visible()
    assert problems.errors == []


def test_with_reduced_motion_the_sidebar_changes_without_animating(seeded, live_server, browser):
    context = browser.new_context(base_url=live_server.url, reduced_motion="reduce")
    page = context.new_page()
    page.set_viewport_size({"width": 1280, "height": 800})
    sign_in(page, ROLE_USERS["SUPERVISOR"], DEMO_PASSWORD)
    page.click("#sidebar-toggle")

    assert page.evaluate("document.getAnimations().length") == 0
    assert page.locator(".app-sidebar").bounding_box()["width"] == 72

    context.close()


def test_the_keyboard_can_skip_straight_to_the_content(seeded, live_server, browser):
    """La primera tecla Tab llega a «Saltar al contenido», que se ve, y Enter lleva el foco al
    contenido: quien usa el teclado no recorre todo el menú en cada pantalla."""
    page, problems = open_page(browser, live_server)
    page.set_viewport_size({"width": 1280, "height": 800})
    sign_in(page, ROLE_USERS["TECNICO"], DEMO_PASSWORD)
    shell = page.locator(".app-shell")
    top = shell.bounding_box()["y"]
    page.keyboard.press("Tab")
    skip = page.get_by_role("link", name="Saltar al contenido")

    expect(skip).to_be_focused()
    assert skip.bounding_box()["width"] > 100
    # Aparece encima de la página, sin empujarla hacia abajo.
    assert shell.bounding_box()["y"] == top

    page.keyboard.press("Enter")

    expect(page.locator("#main-content")).to_be_focused()
    assert problems.errors == []


def test_the_login_shows_and_hides_the_password(live_server, browser):
    page, problems = open_page(browser, live_server)
    visit(page, "/login")
    page.fill("#password", "secreto")
    page.click("#password-toggle")

    # Un solo patrón: el nombre cambia con el texto visible, sin `aria-pressed` (con los dos,
    # un lector de pantalla anunciaba «Ocultar contraseña, presionado»).
    assert page.get_attribute("#password", "type") == "text"
    expect(page.get_by_role("button", name="Ocultar contraseña")).to_have_text("Ocultar")
    assert page.get_attribute("#password-toggle", "aria-pressed") is None

    page.click("#password-toggle")

    assert page.get_attribute("#password", "type") == "password"
    expect(page.get_by_role("button", name="Mostrar contraseña")).to_have_text("Mostrar")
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

    search.fill("lorena")
    visible = [items.nth(i) for i in range(items.count()) if items.nth(i).is_visible()]

    assert len(visible) == 1
    assert "Lorena" in visible[0].inner_text()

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

    # Justo después de un latido: la respuesta de uno en camino volvería a dejar la cookie.
    with page.expect_response("**/lock/renew"):
        pass

    page.context.clear_cookies()

    expect(notice).to_be_visible(timeout=5000)
    expect(notice).to_contain_text("Tu sesión terminó")
    expect(page.locator('form[data-edit-lock] button[type="submit"]').first).to_be_disabled()
    assert problems.errors == []


PHONE_UA = (
    "Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/131.0.0.0 Mobile Safari/537.36"
)


@pytest.mark.parametrize("role", ["ADMINISTRADOR", "SOLICITANTE"])
def test_on_a_phone_every_menu_option_opens_without_losing_the_session(
    seeded, live_server, browser, make_user, role
):
    """Con un celular de verdad (User-Agent, pantalla táctil y 400 px), quien inicia sesión
    recorre todo el menú lateral sin volver nunca al login (el Administrador y el Solicitante
    tienen los menús más distintos), también mientras las herramientas del navegador piden
    sus propios archivos con el User-Agent de escritorio y la misma cookie. Cambiar de
    navegador en una pantalla sí cierra la sesión, a propósito: lo comprueba
    `test_session_limits`."""
    context = browser.new_context(
        base_url=live_server.url,
        user_agent=PHONE_UA,
        viewport={"width": 400, "height": 648},
        is_mobile=True,
        has_touch=True,
        device_scale_factor=2,
    )
    page = context.new_page()
    sign_in_as(page, role, make_user)

    for path in DEVTOOLS_REQUESTS:
        context.request.get(path, headers=DESKTOP)

    menu = page.get_by_label("Menú de navegación")
    links = "nav[aria-label=Principal] a"
    hrefs = page.eval_on_selector_all(links, "(found) => found.map((link) => link.getAttribute('href'))")
    assert len(hrefs) >= 4

    for href in hrefs:
        page.get_by_label("Abrir menú").tap()
        expect(menu).to_be_visible()
        with page.expect_navigation():
            menu.locator(f'{links}[href="{href}"]').tap()
        page.wait_for_load_state("load")

        assert "/login" not in page.url, f"{href} llevó al login"

    context.close()


# --- Rediseño de la entrega 6: archivos, pestañas, avisos y sugerencias ----------------------


def _png(width: int, height: int) -> bytes:
    """Una imagen PNG de verdad (gris), para que el navegador la dibuje."""
    def chunk(kind: bytes, data: bytes) -> bytes:
        return (
            struct.pack(">I", len(data))
            + kind
            + data
            + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        )

    rows = b"".join(b"\x00" + b"\x80" * width for _ in range(height))

    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 0, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(rows))
        + chunk(b"IEND", b"")
    )


def _ticket_with_images(app) -> str:
    """Un ticket abierto con dos fotos adjuntas por su técnico."""
    number = _ticket_numbers(app)["open"]
    client = app.test_client()
    client.post("/login", data={"username": ROLE_USERS["TECNICO"], "password": DEMO_PASSWORD})
    response = client.post(
        f"/tickets/{number}/attachments",
        data={
            "archivos": [
                (io.BytesIO(_png(40, 30)), "pantalla-1.png"),
                (io.BytesIO(_png(30, 40)), "pantalla-2.png"),
            ]
        },
        content_type="multipart/form-data",
    )

    assert response.status_code == 302

    return number


def test_the_image_viewer_zooms_rotates_moves_and_gives_the_focus_back(
    seeded, app, live_server, browser
):
    number = _ticket_with_images(app)
    page, problems = open_page(browser, live_server)
    sign_in(page, ROLE_USERS["TECNICO"], DEMO_PASSWORD)
    visit(page, f"/tickets/{number}#archivos")
    opener = page.locator("#archivos a[data-viewer]").first
    opener.click()
    viewer = page.locator("dialog.viewer")
    image = viewer.locator(".viewer__image")

    expect(viewer).to_be_visible()
    expect(image).to_have_attribute("src", re.compile(r"/preview$"))
    page.wait_for_function("document.querySelector('.viewer__image').naturalWidth > 0")

    page.keyboard.press("+")
    expect(image).to_have_attribute("style", re.compile(r"scale\(1\.25\)"))
    page.keyboard.press("r")
    expect(image).to_have_attribute("style", re.compile(r"rotate\(90deg\)"))
    page.keyboard.press("0")
    expect(image).to_have_attribute("style", re.compile(r"rotate\(0deg\) scale\(1\)"))

    page.keyboard.press("ArrowRight")
    expect(viewer.locator(".viewer__count")).to_contain_text("Imagen 2 de 2")
    expect(viewer.locator(".viewer__name")).to_have_text("pantalla-2.png")
    expect(viewer.locator(".viewer__thumb")).to_have_count(2)

    page.keyboard.press("Escape")
    expect(viewer).to_be_hidden()
    assert opener.evaluate("element => element === document.activeElement")
    assert problems.errors == []


def test_the_image_preview_is_revalidated_and_never_shown_to_a_stranger(
    seeded, app, live_server, browser
):
    number = _ticket_with_images(app)
    page, problems = open_page(browser, live_server)
    sign_in(page, ROLE_USERS["TECNICO"], DEMO_PASSWORD)
    visit(page, f"/tickets/{number}")
    preview = page.locator("#archivos a[data-viewer]").first.get_attribute("data-preview")
    response = page.request.get(preview)

    assert response.status == 200
    assert response.headers["content-type"] == "image/png"
    assert "no-cache" in response.headers["cache-control"]

    again = page.request.get(preview, headers={"If-None-Match": response.headers["etag"]})

    assert again.status == 304
    assert problems.errors == []


def test_choosing_files_lists_them_checks_them_and_lets_you_remove_one(
    seeded, app, live_server, browser
):
    app.config["UPLOAD_MAX_BYTES"] = 2048
    page, problems = open_page(browser, live_server)
    sign_in(page, ROLE_USERS["SOLICITANTE"], DEMO_PASSWORD)
    visit(page, "/tickets/new")
    drop = page.locator("[data-file-drop]")
    items = drop.locator(".file-drop__item")

    expect(drop).to_have_class(re.compile(r"\bis-enhanced\b"))
    # En un escritorio no hay cámara que abrir.
    expect(drop.locator(".file-drop__camera")).to_be_hidden()

    drop.locator(".file-drop__input").set_input_files(
        [
            {"name": "error.log", "mimeType": "text/plain", "buffer": b"falla al imprimir"},
            {"name": "captura.png", "mimeType": "image/png", "buffer": _png(10, 10)},
        ]
    )
    expect(items).to_have_count(2)

    # Elegir más suma a la lista; lo que no se puede subir se explica y queda fuera.
    drop.locator(".file-drop__input").set_input_files(
        [
            {"name": "grande.txt", "mimeType": "text/plain", "buffer": b"x" * 4096},
            {"name": "programa.exe", "mimeType": "application/octet-stream", "buffer": b"MZ"},
        ]
    )
    expect(items).to_have_count(2)
    expect(drop.locator("[data-file-error]")).to_contain_text("grande.txt")
    expect(drop.locator("[data-file-error]")).to_contain_text("no está permitido")

    drop.get_by_role("button", name="Quitar error.log").click()
    expect(items).to_have_count(1)
    assert drop.locator(".file-drop__input").evaluate("input => input.files.length") == 1
    assert problems.errors == []


def test_on_a_touch_screen_the_upload_offers_the_camera(seeded, live_server, browser):
    context = browser.new_context(
        base_url=live_server.url,
        viewport={"width": 390, "height": 844},
        is_mobile=True,
        has_touch=True,
    )
    page = context.new_page()
    sign_in(page, ROLE_USERS["SOLICITANTE"], DEMO_PASSWORD)
    visit(page, "/tickets/new")
    camera = page.locator("[data-file-drop] [data-file-camera]")

    assert page.evaluate("matchMedia('(pointer: coarse)').matches")
    expect(page.locator("[data-file-drop] .file-drop__camera")).to_be_visible()
    assert camera.get_attribute("capture") == "environment"
    assert camera.get_attribute("accept") == "image/*"

    camera.set_input_files({"name": "foto.png", "mimeType": "image/png", "buffer": _png(8, 8)})
    expect(page.locator("[data-file-drop] .file-drop__item")).to_have_count(1)
    context.close()


def test_the_ticket_tabs_follow_the_keyboard_and_are_remembered(seeded, app, live_server, browser):
    number = _ticket_numbers(app)["open"]
    page, problems = open_page(browser, live_server)
    sign_in(page, ROLE_USERS["TECNICO"], DEMO_PASSWORD)
    visit(page, f"/tickets/{number}")
    tab = lambda name: page.locator(f"#tab-{name}")

    expect(page.get_by_role("tablist")).to_be_visible()
    expect(tab("actividad")).to_have_attribute("aria-selected", "true")
    expect(page.locator("#archivos")).to_be_hidden()

    tab("actividad").focus()
    page.keyboard.press("ArrowRight")
    expect(tab("archivos")).to_have_attribute("aria-selected", "true")
    expect(tab("archivos")).to_be_focused()
    expect(page.locator("#archivos")).to_be_visible()
    expect(page.locator("#actividad")).to_be_hidden()
    assert page.url.endswith("#archivos")

    page.keyboard.press("End")
    expect(tab("historial")).to_have_attribute("aria-selected", "true")

    page.reload()
    expect(tab("historial")).to_have_attribute("aria-selected", "true")
    expect(page.locator("#historial")).to_be_visible()
    assert problems.errors == []


def test_the_composer_tints_an_internal_note_and_cannot_be_sent_twice(
    seeded, app, live_server, browser
):
    number = _ticket_numbers(app)["open"]
    page, problems = open_page(browser, live_server)
    sign_in(page, ROLE_USERS["TECNICO"], DEMO_PASSWORD)
    visit(page, f"/tickets/{number}")
    composer = page.locator("form.composer")
    background = lambda: composer.evaluate(
        "element => getComputedStyle(element).backgroundColor"
    )
    public = background()

    page.locator("label[for=tipo-interno]").click()
    expect(composer.locator(".composer__internal-note")).to_be_visible()
    # El color cambia con una transición: se espera a que termine.
    page.wait_for_function(
        "previous => getComputedStyle(document.querySelector('form.composer')).backgroundColor"
        " !== previous && !document.getAnimations().length",
        arg=public,
    )
    assert background() != public

    page.locator("label[for=tipo-publico]").click()
    expect(composer.locator(".composer__internal-note")).to_be_hidden()

    # Un doble clic: el primer envío marca el botón y el segundo se cancela. Dos envíos en el
    # mismo instante terminan en una sola navegación aunque nada los frene (el navegador
    # descarta la primera), así que se mira el evento: un oyente en `window`, que corre
    # después del de la página, anota si cada envío salió y detiene la navegación.
    composer.locator("textarea").fill("Ya revisé el equipo.")
    result = page.evaluate(
        """() => {
            const form = document.querySelector("form.composer");
            const cancelled = [];
            const watch = (event) => {
                cancelled.push(event.defaultPrevented);
                event.preventDefault();
            };
            window.addEventListener("submit", watch);
            form.requestSubmit();
            const label = form.querySelector("button.is-busy")?.textContent.trim() ?? "";
            form.requestSubmit();
            window.removeEventListener("submit", watch);
            return { label, cancelled };
        }"""
    )

    assert result == {"label": "Publicando…", "cancelled": [False, True]}

    # Y el envío de verdad: se guarda una vez y llega el aviso de éxito.
    with page.expect_navigation():
        page.evaluate(
            """() => {
                const form = document.querySelector("form.composer");
                delete form.dataset.submitting;
                form.requestSubmit();
            }"""
        )

    with app.app_context():
        saved = db.session.scalar(
            db.select(db.func.count(Comment.id)).where(Comment.contenido == "Ya revisé el equipo.")
        )

    assert saved == 1

    toast = page.locator(".wd-toast")
    expect(toast).to_be_visible()
    expect(toast).to_contain_text("Comentario")
    # El aviso de éxito se va solo.
    expect(toast).to_be_hidden(timeout=10_000)
    assert problems.errors == []


def test_the_more_actions_menu_closes_outside_or_with_escape(seeded, app, live_server, browser):
    number = _ticket_numbers(app)["open"]
    page, problems = open_page(browser, live_server)
    sign_in(page, ROLE_USERS["SUPERVISOR"], DEMO_PASSWORD)
    visit(page, f"/tickets/{number}")
    menu = page.locator("details.action-menu")

    menu.locator("summary").click()
    expect(menu).to_have_attribute("open", "")
    expect(menu.locator(".action-menu__item").first).to_be_visible()

    page.locator("main h1").click()
    expect(menu).not_to_have_attribute("open", "")

    menu.locator("summary").click()
    page.keyboard.press("Escape")
    expect(menu).not_to_have_attribute("open", "")
    assert problems.errors == []


def test_typing_a_title_suggests_readable_articles(seeded, app, live_server, browser):
    from src.workdesk.knowledge.service import create_article, publish_article
    from src.workdesk.models import ArticleVisibility, Categoria

    with app.app_context():
        person = lambda username: db.session.scalar(
            db.select(User).where(User.username == username)
        )
        category = db.session.scalar(db.select(Categoria.id).limit(1))

        for title, visibility in (
            ("La impresora no imprime", ArticleVisibility.PUBLICO),
            ("Impresora de soporte interno", ArticleVisibility.PRIVADO),
        ):
            article = create_article(
                actor=person(ROLE_USERS["TECNICO"]),
                title=title,
                content="Revisa el papel y la cola de impresión.",
                category_id=category,
                visibility=visibility,
            )
            publish_article(
                article, actor=person(ROLE_USERS["SUPERVISOR"]), expected_version=article.version
            )

        db.session.commit()

    page, problems = open_page(browser, live_server)
    sign_in(page, ROLE_USERS["SOLICITANTE"], DEMO_PASSWORD)
    visit(page, "/tickets/new")
    panel = page.locator("[data-kb-suggest]")

    expect(panel).to_be_hidden()

    page.locator("#titulo").press_sequentially("Mi impresora no funciona", delay=20)
    expect(panel).to_be_visible(timeout=5000)
    expect(panel).to_contain_text("Esto podría ayudarte")
    expect(panel).to_contain_text("La impresora no imprime")
    expect(panel).not_to_contain_text("soporte interno")

    page.locator("#titulo").fill("no")
    expect(panel).to_be_hidden()
    assert problems.errors == []


# --- Confirmaciones en un modal (entrega 8) -------------------------------------------------


def _ticket_in_state(app, code: str) -> str:
    with app.app_context():
        return db.session.scalar(
            db.select(Ticket.public_id)
            .join(Estado, Estado.id == Ticket.estado_id)
            .where(Estado.codigo == code)
            .order_by(Ticket.id)
            .limit(1)
        )


def _confirmation_link(page, ending: str):
    """El enlace de una acción del ticket; si está en «Más acciones», abre el menú."""
    link = page.locator(f'a[data-confirm-modal][href$="{ending}"]').first

    if not link.is_visible():
        page.locator("details.action-menu > summary").click()

    expect(link).to_be_visible()

    return link


def test_a_confirmation_opens_in_a_modal_with_its_own_scripts(seeded, app, live_server, browser):
    number = _ticket_in_state(app, "EN_PROGRESO")
    page, problems = open_page(browser, live_server)
    sign_in(page, ROLE_USERS["TECNICO"], DEMO_PASSWORD)
    visit(page, f"/tickets/{number}")
    link = _confirmation_link(page, "/status/hold")
    link.click()
    modal = page.locator("dialog.confirm-modal")

    expect(modal).to_be_visible()
    expect(modal.locator(".confirm-modal__title")).to_have_text("Poner en espera")
    expect(modal.locator(".confirm-modal__subtitle")).to_contain_text(f"#{number}")
    assert page.url.endswith(f"/tickets/{number}")

    # El script del motivo de espera no estaba en el detalle: llega con la pantalla.
    text_block = modal.locator("[data-wait-reason-text]")
    select = modal.locator("[data-wait-reason-select]")

    expect(text_block).to_be_hidden()
    select.select_option(modal.locator('option[data-allows-text="true"]').first.get_attribute("value"))
    expect(text_block).to_be_visible()

    # Los `id` del modal no chocan con los del detalle, y las etiquetas los siguen.
    select_id = select.get_attribute("id")

    assert select_id.startswith("confirm-")
    assert modal.locator(f'label[for="{select_id}"]').count() == 1

    # Escape cierra sin cambiar nada.
    page.keyboard.press("Escape")
    expect(modal).to_be_hidden()

    # «Cancelar» también cierra, sin salir de la página (sin el modal, navegaría al mismo
    # ticket y la dirección no lo delataría: la marca sí).
    page.evaluate("() => { window.__samePage = true; }")
    _confirmation_link(page, "/status/hold").click()
    expect(modal).to_be_visible()
    modal.locator("[data-modal-dismiss].btn").click()
    expect(modal).to_be_hidden()
    assert page.evaluate("() => window.__samePage === true")

    # Abierto desde «Más acciones», que se cierra al elegir: el foco vuelve al botón del menú.
    page.locator("details.action-menu > summary").click()
    page.locator("details.action-menu a[data-confirm-modal]").first.click()
    expect(modal).to_be_visible()
    page.keyboard.press("Escape")
    expect(modal).to_be_hidden()
    expect(page.locator("details.action-menu > summary")).to_be_focused()
    assert problems.errors == []


def test_a_missing_reason_is_asked_inside_the_modal_and_saving_shows_the_notice(
    seeded, app, live_server, browser
):
    number = _ticket_in_state(app, "RESUELTO")
    page, problems = open_page(browser, live_server)
    sign_in(page, ROLE_USERS["SUPERVISOR"], DEMO_PASSWORD)
    visit(page, f"/tickets/{number}")
    _confirmation_link(page, "/status/close-exceptional").click()
    modal = page.locator("dialog.confirm-modal")
    submit = modal.locator("button[type=submit]")

    expect(modal).to_be_visible()
    submit.click()

    # El servidor devolvió la pantalla con el error: se ve en el mismo modal.
    expect(modal.locator(".is-invalid")).to_be_visible()
    expect(modal.locator(".is-invalid")).to_be_focused()
    assert page.url.endswith(f"/tickets/{number}")

    field = modal.locator("textarea")
    field.fill("El solicitante dejó la empresa.")
    expect(modal.locator("[data-counter-for]")).to_have_text(re.compile(r"^31/"))

    # Un doble clic en el modal también sale una sola vez.
    sent = []
    page.on(
        "request",
        lambda request: request.method == "POST" and "close-exceptional" in request.url and sent.append(1),
    )

    with page.expect_navigation():
        page.evaluate(
            """() => {
                const form = document.querySelector("dialog.confirm-modal form");
                form.requestSubmit();
                form.requestSubmit();
            }"""
        )

    assert len(sent) == 1

    expect(page.locator(".wd-toast")).to_be_visible()
    expect(page.locator(".ticket-header")).to_contain_text("Cerrado")
    assert page.url.split("#")[0].endswith(f"/tickets/{number}")
    assert problems.errors == []


def test_the_modal_passes_the_checks_on_a_phone(seeded, app, live_server, browser):
    number = _ticket_in_state(app, "RESUELTO")
    page, problems = open_page(browser, live_server)
    page.set_viewport_size({"width": 375, "height": 800})
    sign_in(page, ROLE_USERS["SUPERVISOR"], DEMO_PASSWORD)
    visit(page, f"/tickets/{number}")
    _confirmation_link(page, "/status/close-exceptional").click()
    modal = page.locator("dialog.confirm-modal")
    expect(modal).to_be_visible()
    page.evaluate("() => document.getAnimations().forEach((animation) => animation.finish())")
    box = modal.bounding_box()

    assert box["x"] >= 0 and box["x"] + box["width"] <= 375
    assert page.evaluate(_OVERFLOW) == []
    # Los botones van a lo ancho y «Cancelar» abajo.
    buttons = [modal.locator("button[type=submit]").bounding_box(), modal.locator(".btn[data-modal-dismiss]").bounding_box()]

    assert buttons[0]["width"] > 250 and buttons[1]["y"] > buttons[0]["y"]
    assert inspect(page) == {}
    assert problems.errors == []


def test_without_javascript_the_link_opens_the_confirmation_screen(seeded, app, live_server, browser):
    number = _ticket_in_state(app, "EN_PROGRESO")
    context = browser.new_context(base_url=live_server.url, java_script_enabled=False)
    page = context.new_page()
    sign_in(page, ROLE_USERS["TECNICO"], DEMO_PASSWORD)
    page.goto(f"/tickets/{number}")
    link = page.locator('a[data-confirm-modal][href$="/status/hold"]').first

    if not link.is_visible():
        page.locator("details.action-menu > summary").click()

    link.click()
    page.wait_for_url(f"**/tickets/{number}/status/hold")

    assert page.locator("form[data-confirm]").is_visible()
    context.close()


def test_after_uploading_with_progress_the_page_keeps_working(seeded, app, live_server, browser):
    """La subida con progreso reemplazaba el documento a mano y sus scripts no volvían a
    ejecutarse: las pestañas no se activaban y el aviso no se iba. Ahora se navega a la
    página a la que manda el servidor."""
    number = _ticket_numbers(app)["open"]
    page, problems = open_page(browser, live_server)
    sign_in(page, ROLE_USERS["TECNICO"], DEMO_PASSWORD)
    visit(page, f"/tickets/{number}#archivos")
    form = page.locator("form.file-upload")
    form.locator(".file-drop__input").set_input_files(
        {"name": "captura.png", "mimeType": "image/png", "buffer": _png(10, 10)}
    )

    with page.expect_navigation():
        form.get_by_role("button", name="Subir").click()

    assert page.url.endswith("#archivos")
    expect(page.get_by_role("tablist")).to_be_visible()
    expect(page.locator("#tab-archivos")).to_have_attribute("aria-selected", "true")
    # Una sola vez: el envío con progreso nunca se repite si ya se guardó.
    expect(page.locator("#archivos .file-card", has_text="captura.png")).to_have_count(1)
    toast = page.locator(".wd-toast")
    expect(toast).to_be_visible()
    expect(toast).to_be_hidden(timeout=10_000)
    assert problems.errors == []


# --- El mecanismo del tema (`static/js/common/theme-state.js`) ------------------------------

# Anota el tema que tenía <html> cuando el navegador creó el <body>: si el script del tema se
# ejecuta en el <head>, ya estaba puesto y la primera pintura sale con el tema bueno.
_THEME_AT_BODY = """
new MutationObserver(() => {
    if (document.body && window.__themeAtBody === undefined) {
        window.__themeAtBody = document.documentElement.getAttribute("data-wd-theme");
    }
}).observe(document, {childList: true, subtree: true});
"""

THEME_ATTRIBUTES = "[document.documentElement.dataset.wdTheme, document.documentElement.dataset.bsTheme]"


def _themed_page(browser, live_server, stored=None, scheme="light", blocked=False):
    """Una pestaña con la elección guardada en el navegador (`localStorage`) y el esquema de
    color que pide el sistema operativo."""
    context = browser.new_context(base_url=live_server.url, color_scheme=scheme)
    context.add_init_script(_THEME_AT_BODY)

    if blocked:
        context.add_init_script(
            "Object.defineProperty(window, 'localStorage', {get() { throw new Error('bloqueado'); }});"
        )
    elif stored is not None:
        # Solo la primera vez: después, lo que escriba la página (la copia de la cuenta) se queda.
        context.add_init_script(
            f"if (localStorage.getItem('workdesk.theme') === null) localStorage.setItem('workdesk.theme', {stored!r});"
        )

    return context.new_page()


@pytest.mark.parametrize(
    ("stored", "scheme", "blocked", "expected"),
    [
        (None, "light", False, "light"),
        (None, "dark", False, "dark"),  # sin elección, según el sistema (`v1.1.0`, entrega 6)
        ("light", "dark", False, "light"),
        ("dark", "light", False, "dark"),
        ("system", "dark", False, "dark"),
        ("system", "light", False, "light"),
        ("nonsense", "dark", False, "dark"),
        ("nonsense", "light", False, "light"),
        (None, "dark", True, "dark"),  # sin acceso al almacenamiento
        (None, "light", True, "light"),
    ],
)
def test_the_theme_is_set_on_the_page_before_it_is_painted(
    live_server, browser, stored, scheme, blocked, expected
):
    page = _themed_page(browser, live_server, stored, scheme, blocked)
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))

    # El inicio de sesión no tiene sesión ni sidebar: lo aplica el layout base.
    page.goto("/login")

    assert page.evaluate(THEME_ATTRIBUTES) == [expected, expected]
    assert page.evaluate("window.__themeAtBody") == expected
    assert errors == []

    # Una página de error es otro layout: hereda el mismo script.
    page.goto("/no-existe")

    assert page.evaluate(THEME_ATTRIBUTES) == [expected, expected]


def _choose_in_the_account(app, username, preference):
    with app.app_context():
        db.session.execute(db.update(User).where(User.username == username).values(preferencia_tema=preference))
        db.session.commit()


def test_the_theme_also_reaches_the_signed_in_screens(seeded, app, live_server, browser):
    """Con sesión manda la cuenta, no lo que tenía guardado el navegador, y se le copia: el
    Login, después de cerrar la sesión, se ve con el tema de quien acaba de salir."""
    _choose_in_the_account(app, ROLE_USERS["TECNICO"], "OSCURO")
    page = _themed_page(browser, live_server, "light")
    sign_in(page, ROLE_USERS["TECNICO"], DEMO_PASSWORD)

    assert page.url.endswith("/dashboard")
    assert page.evaluate(THEME_ATTRIBUTES) == ["dark", "dark"]
    assert page.evaluate("window.__themeAtBody") == "dark"
    assert page.evaluate("localStorage.getItem('workdesk.theme')") == "dark"

    # Con el atributo, cada token vale lo del tema oscuro y la página se pinta con él.
    tokens = page.evaluate(
        """(names) => names.map((name) =>
            getComputedStyle(document.documentElement).getPropertyValue(name).trim().replace(/\\s+/g, ' '))""",
        list(DARK_THEME),
    )

    assert dict(zip(DARK_THEME, tokens, strict=True)) == DARK_THEME
    assert page.evaluate("getComputedStyle(document.body).backgroundColor") == "rgb(15, 23, 42)"

    page.locator(".user-menu [data-bs-toggle='dropdown']").click()
    page.get_by_role("button", name="Cerrar sesión").click()
    page.wait_for_url("**/login")

    assert page.evaluate(THEME_ATTRIBUTES) == ["dark", "dark"]


def test_the_light_attributes_change_nothing_compared_with_having_none(seeded, live_server, browser):
    """Poner `data-bs-theme="light"` (Bootstrap redefine ahí sus variables claras) no cambia
    ningún color respecto de no ponerlo: el tema claro sigue siendo el de siempre."""
    page, problems = open_page(browser, live_server)
    none = {"data-wd-theme": None, "data-bs-theme": None}
    page.goto("/login")
    results = {"/login": theme_changes(page, none, BOOTSTRAP_LIGHT)}
    sign_in(page, ROLE_USERS["SUPERVISOR"], DEMO_PASSWORD)

    for path in ("/dashboard", "/tickets", "/reports"):
        visit(page, path)
        results[path] = theme_changes(page, none, BOOTSTRAP_LIGHT)

    assert results == {path: [] for path in results}
    assert problems.errors == []


def test_the_components_that_open_take_no_color_from_bootstrap_dark(seeded, app, live_server, browser):
    """Lo que no se ve al abrir una pantalla: el menú del usuario, el de «Más acciones», una
    confirmación en un modal y un formulario con errores. Con los tokens claros, el modo oscuro
    de Bootstrap no puede cambiarles ningún color."""
    number = _ticket_in_state(app, "EN_PROGRESO")
    page, problems = open_page(browser, live_server)
    sign_in(page, ROLE_USERS["SUPERVISOR"], DEMO_PASSWORD)
    results = {}

    visit(page, "/dashboard")
    page.locator(".user-menu [data-bs-toggle='dropdown']").click()
    expect(page.locator(".user-menu .dropdown-menu")).to_be_visible()
    results["menú del usuario"] = bootstrap_dark_changes(page)

    # Abierto, el menú también pasa la auditoría en los dos temas: era el fondo de la
    # aplicación y no una superficie (su texto secundario daba 4,34:1), y su botón no tenía el
    # anillo de foco de WorkDesk (el del navegador, en oscuro, daba 1,07:1).
    for theme in ("light", "dark"):
        page.evaluate(f"document.documentElement.dataset.wdTheme = '{theme}'")
        page.evaluate("document.documentElement.dataset.bsTheme = document.documentElement.dataset.wdTheme")
        results[f"menú del usuario ({theme})"] = [
            item for items in page.evaluate(_AUDIT).values() for item in items
        ]

    page.evaluate("document.documentElement.dataset.wdTheme = document.documentElement.dataset.bsTheme = 'light'")

    visit(page, f"/tickets/{number}")
    page.locator("details.action-menu > summary").click()
    expect(page.locator(".action-menu__item").first).to_be_visible()
    results["más acciones"] = bootstrap_dark_changes(page)

    page.locator("details.action-menu a[data-confirm-modal]").first.click()
    expect(page.locator("dialog.confirm-modal")).to_be_visible()
    page.evaluate("document.getAnimations().forEach((animation) => animation.finish())")
    results["modal de confirmación"] = bootstrap_dark_changes(page)

    visit(page, "/tickets/new")
    page.locator("main form").first.evaluate("form => { form.noValidate = true; form.requestSubmit(); }")
    page.wait_for_load_state("load")
    expect(page.locator(".is-invalid").first).to_be_visible()
    results["formulario con errores"] = bootstrap_dark_changes(page)

    assert results == {name: [] for name in results}
    assert problems.errors == []


@pytest.mark.parametrize("theme", ["light", "dark"])
def test_what_appears_after_opening_a_screen_passes_the_checks_in_both_themes(
    seeded, app, live_server, browser, theme
):
    """El recorrido mira cada pantalla tal como se abre; esto, lo que aparece después: «Más
    acciones», una confirmación en un modal, el editor teñido de nota interna, el aviso de
    éxito con la nota ya publicada, el visor de imágenes, las sugerencias de la base de
    conocimiento y un archivo rechazado. Con los colores de cada tema."""
    from src.workdesk.knowledge.service import create_article, publish_article
    from src.workdesk.models import ArticleVisibility, Categoria

    number = _ticket_with_images(app)

    with app.app_context():
        technician = db.session.scalar(db.select(User).where(User.username == ROLE_USERS["TECNICO"]))
        article = create_article(
            actor=technician,
            title="La impresora no imprime",
            content="Revisa el papel y la cola de impresión.",
            category_id=db.session.scalar(db.select(Categoria.id).limit(1)),
            visibility=ArticleVisibility.PUBLICO,
        )
        supervisor = db.session.scalar(db.select(User).where(User.username == ROLE_USERS["SUPERVISOR"]))
        publish_article(article, actor=supervisor, expected_version=article.version)
        db.session.commit()

    page, problems = open_page(browser, live_server, theme)
    page.set_viewport_size({"width": 1280, "height": 900})
    sign_in(page, ROLE_USERS["TECNICO"], DEMO_PASSWORD)
    results = {}

    def check(name):
        page.evaluate("document.getAnimations().forEach((animation) => animation.finish())")
        results[name] = inspect(page, theme)

    visit(page, f"/tickets/{number}")
    page.locator("details.action-menu > summary").click()
    expect(page.locator(".action-menu__item").first).to_be_visible()
    check("más acciones")

    page.locator("details.action-menu a[data-confirm-modal]").first.click()
    expect(page.locator("dialog.confirm-modal")).to_be_visible()
    check("modal de confirmación")
    page.keyboard.press("Escape")
    expect(page.locator("dialog.confirm-modal")).to_be_hidden()

    page.locator("label[for=tipo-interno]").click()
    expect(page.locator("form.composer .composer__internal-note")).to_be_visible()
    check("nota interna")

    page.locator("form.composer textarea").fill("Revisé el teclado: falta el repuesto.")

    with page.expect_navigation():
        page.locator("form.composer button[type=submit]").click()

    expect(page.locator(".wd-toast")).to_be_visible()
    expect(page.locator(".comment--internal").first).to_be_visible()
    check("aviso y nota publicada")

    page.locator("#tab-archivos").click()
    page.locator("#archivos a[data-viewer]").first.click()
    expect(page.locator("dialog.viewer")).to_be_visible()
    page.wait_for_function("document.querySelector('.viewer__image').naturalWidth > 0")
    check("visor de imágenes")
    page.keyboard.press("Escape")

    visit(page, "/tickets/new")
    page.locator("#titulo").press_sequentially("Mi impresora no funciona", delay=20)
    expect(page.locator("[data-kb-suggest]")).to_be_visible(timeout=5000)
    page.locator("[data-file-drop] .file-drop__input").set_input_files(
        {"name": "programa.exe", "mimeType": "application/octet-stream", "buffer": b"MZ"}
    )
    expect(page.locator("[data-file-drop] [data-file-error]")).to_be_visible()
    check("sugerencias y archivo rechazado")

    assert results == {name: {} for name in results}
    assert problems.errors == []


@pytest.mark.parametrize("theme", ["light", "dark"])
def test_the_screens_of_an_asset_pass_the_checks_with_real_data(seeded, app, live_server, browser, theme):
    """El recorrido abre el inventario vacío; aquí hay equipos en cada condición, con historial,
    y la baja se confirma en el modal. Quien tiene un equipo lo ve en «Mi cuenta»."""
    from src.workdesk.assets.service import assign_asset, create_asset, return_asset
    from src.workdesk.models import TicketAsset
    from src.workdesk.scheduler import run_asset_notices
    from tests.test_assets_service import raw

    with app.app_context():
        person = lambda role: db.session.scalar(db.select(User).where(User.username == ROLE_USERS[role]))
        actor, holder = person("SUPERVISOR"), person("SOLICITANTE")
        laptop = create_asset(
            raw(marca="Dell", modelo="Latitude 5440", fecha_entrega="2020-01-15", vida_util_meses="48",
                observaciones="Teclado en español.\nIncluye cargador."),
            actor=actor,
        )
        first = assign_asset(laptop, person("TECNICO").id, actor=actor, seen_assignment_id=None)
        return_asset(laptop, actor=actor, seen_assignment_id=first.id, reason="Cambio de equipo")
        assign_asset(laptop, holder.id, actor=actor, seen_assignment_id=None)
        create_asset(raw(codigo="IMP-1", tipo="IMPRESORA", estado="EN_REPARACION"), actor=actor)
        create_asset(raw(codigo="TEL-1", tipo="TELEFONO", estado="EXTRAVIADO"), actor=actor)

        # Cumplió su vida útil y falla seguido: la insignia, el aviso y dos páginas de tickets.
        for ticket_id in db.session.scalars(db.select(Ticket.id).order_by(Ticket.id.desc()).limit(12)):
            db.session.add(
                TicketAsset(ticket_id=ticket_id, activo_id=laptop.id, usuario_creacion_id=actor.id)
            )

        db.session.commit()
        assert run_asset_notices() == (1, 0)
        url = f"/assets/{laptop.id}"

    page, problems = open_page(browser, live_server, theme)
    sign_in(page, ROLE_USERS["SUPERVISOR"], DEMO_PASSWORD)
    results = {}

    for path in ("/assets?estado=todos", url, f"{url}/edit", "/notifications"):
        visit(page, path)
        results[path] = inspect(page, theme) | {"desborde": horizontal_overflow(page)}

    with page.expect_navigation():
        page.get_by_role("button", name="Vida útil cumplida").click()

    expect(page).to_have_url(re.compile(f"{url}$"))
    expect(page.locator("main")).to_contain_text("Conviene revisar el reemplazo")

    requester, requester_problems = open_page(browser, live_server, theme)
    sign_in(requester, ROLE_USERS["SOLICITANTE"], DEMO_PASSWORD)
    visit(requester, "/account")
    expect(requester.locator("main")).to_contain_text("Mis equipos")
    results["mis equipos"] = inspect(requester, theme) | {"desborde": horizontal_overflow(requester)}

    visit(page, url)
    page.get_by_role("link", name="Dar de baja").click()
    modal = page.locator("dialog.confirm-modal")
    expect(modal).to_contain_text("su asignación se cierra")
    results["modal"] = inspect(page, theme)

    with page.expect_navigation():
        modal.locator("button[type=submit]").click()

    expect(page.locator("main")).to_contain_text("Dado de baja")

    requester.reload()
    expect(requester.locator("main")).not_to_contain_text("Mis equipos")

    assert [found for found in results.values() if any(found.values())] == []
    assert problems.errors == requester_problems.errors == []


@pytest.mark.parametrize("width", [1280, 390])
@pytest.mark.parametrize("theme", ["light", "dark"])
def test_the_screens_of_a_project_pass_the_checks_with_real_data(
    seeded, app, live_server, browser, width, theme
):
    """El recorrido abre la portada vacía; aquí hay proyectos en cada estado, con nombres largos,
    personas y estados desactivados, y un proyecto se crea desde el formulario."""
    from src.workdesk.projects.base import full_name
    from src.workdesk.projects.queries import list_staff
    from src.workdesk.projects.service import (
        ACTIONS,
        change_state,
        create_project,
        set_favorite,
    )
    from src.workdesk.projects.states import deactivate_state

    with app.app_context():
        lead = db.session.scalar(db.select(User).where(User.username == ROLE_USERS["SUPERVISOR"]))
        others = [person for person in list_staff() if person.id != lead.id]
        colleague, members = full_name(others[0]), [person.id for person in others[:5]]

        def build(name, *steps, **changes):
            project = create_project(
                {"nombre": name, "metodologia": "CLASICO", **changes}, actor=lead, member_ids=members
            )

            for slug in steps:
                change_state(project, ACTIONS[slug], actor=lead, reason="Sin presupuesto")

            return project

        main = build(
            "Renovación de los equipos de la sucursal", "start",
            objetivo="Reemplazar los equipos.\nSin detener el trabajo.",
            fecha_inicio="2026-01-05", fecha_fin="2026-02-05",
        )
        set_favorite(main, True, user=lead)
        deactivate_state(main, main.estados_tarea[0], actor=lead)
        build("Mantención" + "MuyLarga" * 12, metodologia="KANBAN")
        build("Portal interno", "start", "pause", metodologia="SCRUM")
        cancelled = build("Capacitación", "cancel", metodologia="PERSONAL")
        db.session.commit()
        url, closed = f"/projects/{main.public_id}", f"/projects/{cancelled.public_id}"

    page, problems = open_page(browser, live_server, theme)
    page.set_viewport_size({"width": width, "height": 900})
    sign_in(page, ROLE_USERS["SUPERVISOR"], DEMO_PASSWORD)
    results = {}

    def check(name):
        results[name] = inspect(page, theme) | {"desborde": horizontal_overflow(page)}

    for path in (
        "/projects",
        "/projects?vista=todos&metodologia=SCRUM",
        url,
        f"{url}/settings",
        f"{url}/edit",
        f"{url}/states/new",
        closed,
        "/projects/new",
    ):
        visit(page, path)
        check(path)

    # Las tarjetas de la forma de trabajo son botones de opción: se eligen también con el teclado.
    page.get_by_label("Nombre").fill("Inventario anual")
    page.get_by_role("radio", name="Clásico").focus()
    page.keyboard.press("ArrowRight")
    expect(page.get_by_role("radio", name="Kanban")).to_be_checked()
    page.get_by_label(colleague).check()

    with page.expect_navigation():
        page.get_by_role("button", name="Crear proyecto").click()

    expect(page.locator("main")).to_contain_text("Inventario anual")
    expect(page.locator("main")).to_contain_text(colleague)
    page.locator(".action-menu summary").click()
    check("menú de acciones")
    page.get_by_role("link", name="Cancelar proyecto").click()
    modal = page.locator("dialog.confirm-modal")
    modal.get_by_role("button", name="Cancelar proyecto").click()
    expect(modal).to_contain_text("Escribe el motivo.")
    check("modal")
    modal.get_by_label("Motivo").fill("Se creó por error")

    with page.expect_navigation():
        modal.get_by_role("button", name="Cancelar proyecto").click()

    expect(page.locator("main")).to_contain_text("Motivo: Se creó por error")

    assert {name: found for name, found in results.items() if any(found.values())} == {}
    assert problems.errors == []


@pytest.mark.parametrize("width", [1280, 390])
@pytest.mark.parametrize("theme", ["light", "dark"])
def test_the_screens_of_a_task_pass_the_checks_with_real_data(
    seeded, app, live_server, browser, width, theme
):
    """Un proyecto en marcha: tareas atrasadas, bloqueadas y terminadas, un hito, subtareas, pasos,
    conversación, archivos e historial. Mencionar y bloquear se hacen con el teclado y el mouse."""
    from src.workdesk.projects.queries import list_staff
    from src.workdesk.projects.service import ACTIONS, create_project
    from src.workdesk.projects.service import change_state as change_project
    from src.workdesk.sla.periods import current_time
    from src.workdesk.tasks import files, service
    from src.workdesk.tasks.comments import add_comment

    with app.app_context():
        lead = db.session.scalar(db.select(User).where(User.username == ROLE_USERS["SUPERVISOR"]))
        colleague = next(person for person in list_staff() if person.id != lead.id)
        username = colleague.username
        today = local_day(current_time())
        project = create_project(
            {"nombre": "Renovación de los equipos", "metodologia": "CLASICO"},
            actor=lead,
            member_ids=[colleague.id],
        )
        change_project(project, ACTIONS["start"], actor=lead)
        started, done = (
            next(state.id for state in project.estados_tarea if state.categoria == category)
            for category in ("EN_CURSO", "HECHA")
        )
        milestone = db.session.scalar(db.select(TipoTarea.id).where(TipoTarea.codigo == "HITO"))

        def build(title, parent=None, state=None, **changes):
            task = service.create_task(
                project, {"titulo": title, **changes}, actor=lead,
                assignee_ids=[lead.id, colleague.id], parent=parent,
            )

            if state:
                service.change_state(task, state, actor=lead)

            return task

        main = build(
            "Instalar los equipos nuevos de la sucursal", state=started,
            descripcion="Llegan en dos camiones.\nEmpezar por contabilidad.",
            fecha_inicio=str(today - timedelta(days=20)), fecha_fin=str(today - timedelta(days=2)),
            estimacion="12,5",
        )
        build("Preparar" + "LaImagen" * 12, main, done)
        blocked = build("Etiquetar los equipos", main, started, fecha_fin=str(today))
        service.block_task(blocked, "Faltan las etiquetas", actor=lead)
        build("Entrega a la gerencia", tipo_id=str(milestone), fecha_fin=str(today + timedelta(days=9)))

        for index, step in enumerate(("Revisar los cables", "Probar la impresora")):
            service.set_step(main, service.add_step(main, step, actor=lead).id, index == 0, actor=lead)

        note = add_comment(main, f"@{username} revisa el plano, por favor.", actor=lead)
        files.add_task_files(main, [FileStorage(BytesIO(PDF), "plano.pdf")], actor=lead, comment=note)
        files.add_project_files(project, [FileStorage(BytesIO(_png(320, 200)), "foto.png")], actor=lead)
        db.session.commit()
        url, base = f"/tasks/{main.public_id}", f"/projects/{project.public_id}"
        blocked_url, state_id = f"/tasks/{blocked.public_id}", started

    page, problems = open_page(browser, live_server, theme)
    page.set_viewport_size({"width": width, "height": 900})
    sign_in(page, ROLE_USERS["SUPERVISOR"], DEMO_PASSWORD)
    results = {}

    def check(name):
        results[name] = inspect(page, theme) | {"desborde": horizontal_overflow(page)}

    for path in (
        base,
        f"{base}/files",
        f"{base}/history",
        f"{base}/settings",
        f"{base}/states/{state_id}/deactivate",
        f"{base}/tasks/new",
        f"{url}/edit",
        blocked_url,
        url,
    ):
        visit(page, path)
        check(path)

    # Las pestañas esconden dos secciones: cada una se revisa abierta.
    for tab in ("Archivos", "Historial", "Conversación"):
        page.get_by_role("tab", name=tab).click()
        check(tab)

    # Un clic escribe la mención en la conversación.
    editor = page.locator(".composer textarea")
    editor.fill("Listo,")
    page.get_by_role("button", name=f"@{username}").click()
    expect(editor).to_have_value(f"Listo, @{username} ")

    with page.expect_navigation():
        page.get_by_role("button", name="Publicar").click()

    expect(page.locator(".comment").last.locator(".mention")).to_have_text(f"@{username}")

    # Un paso se marca con el teclado, como una casilla.
    page.get_by_role("checkbox", name="Probar la impresora").focus()

    with page.expect_navigation():
        page.keyboard.press("Enter")

    expect(page.get_by_role("checkbox", name="Probar la impresora")).to_be_checked()

    page.get_by_role("link", name="Bloquear").click()
    modal = page.locator("dialog.confirm-modal")
    modal.locator("button[type=submit]").click()
    expect(modal.locator(".is-invalid")).to_be_visible()
    check("modal")
    modal.get_by_label("Qué la bloquea").fill("Falta la autorización")

    with page.expect_navigation():
        modal.locator("button[type=submit]").click()

    expect(page.locator("main")).to_contain_text("Falta la autorización")

    assert {name: found for name, found in results.items() if any(found.values())} == {}
    assert problems.errors == []


@pytest.mark.parametrize("theme", ["light", "dark"])
def test_a_csv_is_reviewed_and_imported_in_the_browser(seeded, live_server, browser, make_user, theme):
    """De punta a punta con un archivo de Windows: el texto va y vuelve en el formulario, con sus
    tildes, comillas y saltos de línea. Las tres pantallas pasan la auditoría en los dos temas."""
    page, problems = open_page(browser, live_server, theme)
    sign_in_as(page, "ADMINISTRADOR", make_user)
    results = {}

    def upload(path, content):
        visit(page, path)
        page.set_input_files(
            "#archivo", {"name": "datos.csv", "mimeType": "text/csv", "buffer": content.encode("cp1252")}
        )

        with page.expect_navigation():
            page.get_by_role("button", name="Revisar archivo").click()

    def check(name):
        results[name] = inspect(page, theme) | {"desborde": horizontal_overflow(page)}

    upload("/assets/import", "Código;Tipo\r\nA-1;Nave\r\n")
    expect(page.locator("main")).to_contain_text("Hay 1 problema")
    check("con problemas")

    upload("/assets/import", 'Código;Tipo;Observaciones\r\nA-1;Teléfono;"Pantalla ""rota""\nCajón Ñ"\r\n')
    check("vista previa")

    with page.expect_navigation():
        page.get_by_role("button", name="Importar 1 fila").click()

    page.get_by_role("link", name="A-1").click()
    expect(page.locator(".ticket-text")).to_have_text('Pantalla "rota"\nCajón Ñ', use_inner_text=True)

    upload("/users/import", "Nombre;Apellido;Usuario;Correo;Rol\r\nÁlvaro;Núñez;alvaro.nunez;a@x.cl;Técnico\r\n")

    with page.expect_navigation():
        page.get_by_role("button", name="Importar 1 fila").click()

    expect(page.locator("main")).to_contain_text("Álvaro Núñez")
    expect(page.get_by_role("button", name="Copiar todas las contraseñas")).to_be_visible()
    check("contraseñas")

    assert [found for found in results.values() if any(found.values())] == []
    assert problems.errors == []


@pytest.mark.parametrize("theme", ["light", "dark"])
def test_the_equipment_of_a_ticket_passes_the_checks_with_real_data(seeded, app, live_server, browser, theme):
    from src.workdesk.assets.service import assign_asset, create_asset
    from tests.test_assets_service import raw

    number = _ticket_in_state(app, "EN_PROGRESO")

    with app.app_context():
        actor = db.session.scalar(db.select(User).where(User.username == ROLE_USERS["SUPERVISOR"]))
        ticket = db.session.scalar(db.select(Ticket).where(Ticket.public_id == number))
        holder = ticket.solicitantes_vigentes[0].solicitante_id
        create_asset(raw(codigo="IMP-1", tipo="IMPRESORA", estado="EN_REPARACION"), actor=actor)

        for code in ("NB-1", "NB-2"):
            laptop = create_asset(raw(codigo=code, marca="Dell", modelo="Latitude 5440"), actor=actor)
            assign_asset(laptop, holder, actor=actor, seen_assignment_id=None)

        db.session.commit()

    page, problems = open_page(browser, live_server, theme)
    sign_in(page, ROLE_USERS["TECNICO"], DEMO_PASSWORD)
    visit(page, f"/tickets/{number}")

    with page.expect_navigation():
        page.get_by_role("button", name="Vincular NB-1").click()

    results = {"detalle": inspect(page, theme) | {"desborde": horizontal_overflow(page)}}
    visit(page, f"/tickets/{number}/assets?q=imp")

    with page.expect_navigation():
        page.get_by_role("button", name="Vincular IMP-1").click()

    results["gestión"] = inspect(page, theme) | {"desborde": horizontal_overflow(page)}
    page.get_by_role("link", name="Desvincular IMP-1").click()
    expect(page.locator("dialog.confirm-modal")).to_contain_text("dejará de aparecer")
    results["modal"] = inspect(page, theme)

    assert [found for found in results.values() if any(found.values())] == []
    assert problems.errors == []


# La imagen de marca que se ve y las que pidió el navegador.
_BRAND_SHOWN = """() => [...document.querySelectorAll('img.wd-brand-light, img.wd-brand-dark')]
    .filter((img) => img.checkVisibility())
    .map((img) => img.getAttribute('src').split('?')[0].split('/').pop())"""


@pytest.mark.parametrize(("theme", "suffix"), [("light", ""), ("dark", "-inverse")])
def test_the_brand_follows_the_theme_and_the_hidden_variant_is_not_downloaded(
    seeded, live_server, browser, make_user, theme, suffix
):
    """El Login en el celular, el cambio de contraseña obligatorio y la barra superior del
    celular muestran la variante principal en el tema claro y la inversa en el oscuro; la otra
    no se descarga (`loading="lazy"` y oculta)."""
    forced = make_user("TECNICO", username="cambio_obligatorio", debe_cambiar_password=True)
    context = browser.new_context(
        base_url=live_server.url, viewport={"width": 390, "height": 844}, color_scheme=theme
    )
    page = context.new_page()
    requested = []
    page.on("request", lambda request: "/img/brand/workdesk-" in request.url and requested.append(request.url))
    hidden = "" if suffix else "-inverse"

    page.goto("/login")
    page.wait_for_load_state("networkidle")

    assert page.evaluate(_BRAND_SHOWN) == [f"workdesk-login-brand{suffix}.svg"]

    sign_in(page, ROLE_USERS["TECNICO"], DEMO_PASSWORD)
    page.wait_for_load_state("networkidle")

    assert page.evaluate(_BRAND_SHOWN) == [f"workdesk-mark{suffix}.svg"]

    page.context.clear_cookies()
    page.goto("/login")
    page.fill("#username", forced["username"])
    page.fill("#password", forced["password"])
    page.click("button[type=submit]")
    page.wait_for_url("**/account/password")
    page.wait_for_load_state("networkidle")

    assert page.evaluate(_BRAND_SHOWN) == [f"workdesk-login-brand{suffix}.svg"]
    # La marca del Login es la que pesa (unos 600 KB): la variante oculta no se pidió. (El
    # isotipo inverso sí se pide en los dos temas: lo usa la barra lateral, oscura siempre.)
    assert [url for url in requested if f"workdesk-login-brand{hidden}.svg" in url] == []


# --- El selector de tema (`common/theme-switch.js`, entrega 6) ------------------------------


def _preference(app, username):
    with app.app_context():
        return db.session.scalar(db.select(User.preferencia_tema).where(User.username == username))


def _choose_in_the_menu(page, label):
    page.locator(".user-menu [data-bs-toggle='dropdown']").click()

    with page.expect_response(lambda response: response.url.endswith("/account/theme")) as answer:
        page.locator(".theme-switch").get_by_role("button", name=label).click()

    return answer.value


def test_the_user_menu_switches_the_theme_at_once_and_the_account_keeps_it(
    seeded, app, live_server, browser
):
    page, problems = open_page(browser, live_server)
    sign_in(page, ROLE_USERS["TECNICO"], DEMO_PASSWORD)
    page.evaluate("() => { window.__samePage = true; }")
    html = page.locator("html")

    assert _choose_in_the_menu(page, "Oscuro").status == 204
    expect(html).to_have_attribute("data-wd-theme", "dark")
    # Sin recargar, guardado en la cuenta y copiado al navegador.
    assert page.evaluate("() => window.__samePage === true")
    assert _preference(app, ROLE_USERS["TECNICO"]) == "OSCURO"
    assert page.evaluate("localStorage.getItem('workdesk.theme')") == "dark"
    assert page.locator('.theme-switch [aria-pressed="true"]').get_attribute("value") == "OSCURO"

    # Al volver, el servidor ya lo escribe en la página.
    page.reload()

    expect(html).to_have_attribute("data-wd-theme-choice", "dark")
    expect(html).to_have_attribute("data-wd-theme", "dark")

    # «Según el sistema» sigue al equipo, también con la página abierta.
    assert _choose_in_the_menu(page, "Sistema").status == 204
    expect(html).to_have_attribute("data-wd-theme", "light")
    page.emulate_media(color_scheme="dark")
    expect(html).to_have_attribute("data-wd-theme", "dark")
    assert _preference(app, ROLE_USERS["TECNICO"]) == "SISTEMA"
    assert problems.errors == []


def test_my_account_switches_the_theme_at_once_and_says_so(seeded, app, live_server, browser):
    page, problems = open_page(browser, live_server)
    sign_in(page, ROLE_USERS["SOLICITANTE"], DEMO_PASSWORD)
    visit(page, "/account")
    page.locator("label[for=tema-oscuro]").click()

    with page.expect_response(lambda response: response.url.endswith("/account/theme")) as answer:
        page.get_by_role("button", name="Guardar tema").click()

    assert answer.value.status == 204
    expect(page.locator("html")).to_have_attribute("data-wd-theme", "dark")
    expect(page.locator("[data-theme-status]")).to_have_text("Tema guardado: Oscuro.")
    # El menú del usuario muestra la misma elección.
    assert page.locator('.theme-switch [aria-pressed="true"]').get_attribute("value") == "OSCURO"
    assert _preference(app, ROLE_USERS["SOLICITANTE"]) == "OSCURO"
    assert problems.errors == []


def test_without_javascript_my_account_saves_the_theme_and_the_page_comes_dark(
    seeded, app, live_server, browser
):
    """«Claro» y «Oscuro» los escribe el servidor: sin JavaScript, el tema también se aplica."""
    context = browser.new_context(base_url=live_server.url, java_script_enabled=False)
    page = context.new_page()
    sign_in(page, ROLE_USERS["SUPERVISOR"], DEMO_PASSWORD)
    page.goto("/account")
    page.check("#tema-oscuro")

    with page.expect_navigation():
        page.get_by_role("button", name="Guardar tema").click()

    assert page.url.endswith("/account")
    assert page.get_attribute("html", "data-wd-theme") == "dark"
    assert page.evaluate("getComputedStyle(document.body).backgroundColor") == "rgb(15, 23, 42)"
    assert page.is_checked("#tema-oscuro")
    assert _preference(app, ROLE_USERS["SUPERVISOR"]) == "OSCURO"
    context.close()
