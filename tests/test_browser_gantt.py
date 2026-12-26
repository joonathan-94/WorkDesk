"""El Gantt en un navegador de verdad: lo que dibuja, lo que se señala y lo que se recuerda
(docs/06, RN-206; docs/11, 41.1 quater). La tabla de la que lee está en `test_project_gantt.py`."""

import re
from datetime import date, timedelta
from pathlib import Path
from types import SimpleNamespace

import pytest

from src.workdesk.extensions import db
from src.workdesk.models import Proyecto, Tarea
from src.workdesk.seeds import seed_demo_projects
from src.workdesk.seeds.demo_projects_data import RENEWAL
from tests import test_browser
from tests.demo_data import DEMO_PASSWORD
from tests.test_browser import (
    expect,
    horizontal_overflow,
    inspect,
    open_page,
    sign_in,
    visit,
)
from tests.test_browser_views import stays
from tests.test_pages_smoke import ROLE_USERS

browser = test_browser.browser
live_server = test_browser.live_server

_AUDIT = Path(__file__).with_name("gantt_routes_audit.js").read_text(encoding="utf-8")


@pytest.fixture()
def plan(seeded, app):
    """La renovación de equipos de la demostración: tres fases, un hito, una tarea bloqueada y una
    dependencia que no se cumple. `plan.of(título)` es el número de una tarea."""
    with app.app_context():
        seed_demo_projects()
        project = db.session.scalar(db.select(Proyecto).where(Proyecto.nombre == RENEWAL.name))
        numbers = {
            task.titulo: str(task.public_id)
            for task in db.session.scalars(db.select(Tarea).where(Tarea.proyecto_id == project.id))
        }

        return SimpleNamespace(
            url=f"/projects/{project.public_id}/gantt",
            total=len(numbers),
            of=lambda start: next(n for title, n in numbers.items() if title.startswith(start)),
        )


@pytest.fixture()
def visitor(plan, live_server, browser):
    """Abre el Gantt como su Responsable y, al final, exige que nada fallara."""
    problems = []

    def go(query="", *, theme="light", width=1280, height=1100):
        page, seen = open_page(browser, live_server, theme)
        problems.append(seen)
        page.set_viewport_size({"width": width, "height": height})
        sign_in(page, ROLE_USERS["SUPERVISOR"], DEMO_PASSWORD)
        visit(page, plan.url + query)
        expect(page.locator(".gantt__canvas")).to_be_attached()

        return page

    yield go

    assert [error for seen in problems for error in seen.errors] == []


def bar(page, number):
    return page.locator(f'[data-bar="{number}"]')


def row(page, number):
    return page.locator(f"#tarea-{number}")


def option(page, name):
    return page.locator(".gantt-tools").get_by_role("button", name=name, exact=True)


def in_view(page, number) -> bool:
    """Si la barra está, aunque sea en parte, en el trozo de cronograma que se ve."""
    return page.evaluate(
        """(number) => {
            const box = document.querySelector(`[data-bar="${number}"] .gantt-bar__box`).getBoundingClientRect();
            const view = document.querySelector(".gantt__scroll").getBoundingClientRect();
            const list = document.querySelector(".gantt__table").getBoundingClientRect();
            return box.right > list.right && box.left < view.right;
        }""",
        number,
    )


def settled(page):
    """Espera a que las barras dejen de deslizarse."""
    page.evaluate("() => Promise.allSettled(document.getAnimations().map((a) => a.finished))")


def marked(page, name) -> set[str]:
    return set(
        page.locator(f".gantt-link.{name}").evaluate_all("all => all.map((a) => a.dataset.arrow)")
    )


def middle_of(locator) -> tuple[float, float]:
    """Un punto sobre la línea de una flecha: el centro de su caja suele estar vacío."""
    return tuple(
        locator.evaluate(
            """(arrow) => {
                const line = arrow.querySelector(".gantt-link__line");
                const at = line.getPointAtLength(line.getTotalLength() / 2);
                const matrix = line.getScreenCTM();
                return [at.x + matrix.e, at.y + matrix.f];
            }"""
        )
    )


# --- Las flechas ------------------------------------------------------------------------------


def test_the_arrows_are_clear_in_many_projects(plan, visitor):
    """En 39 cronogramas, 36 de ellos inventados: ninguna pasa por detrás de una barra ajena ni entra por el
    lado equivocado, casi ninguna se encima con otra y los cruces no aumentan."""
    page = visitor()
    url = page.locator("[data-gantt-tools]").get_attribute("data-routes-url")
    found = page.evaluate(_AUDIT, url)

    assert found["arrows"] > 2500
    assert (found["behind"], found["wrong"]) == (0, 0)
    assert found["stacked"] / found["arrows"] < 0.005
    assert found["cross"] / found["arrows"] < 0.12


# --- La ruta crítica --------------------------------------------------------------------------


def critical(page) -> set[str]:
    return set(page.locator(".gantt-bar.is-critical").evaluate_all("all => all.map((b) => b.dataset.bar)"))


def stroke(page, number) -> str:
    return bar(page, number).locator(".gantt-bar__box").first.evaluate("box => getComputedStyle(box).stroke")


def test_the_critical_path_is_highlighted_and_remembered(plan, visitor):
    page = visitor()
    note = page.locator("[data-critical-note]")
    image, bases = plan.of("Preparar la imagen"), plan.of("Comprar bases")
    before = stroke(page, image)

    assert critical(page) == {
        plan.of(title)
        for title in ("Preparar la imagen", "Renovar NB-0104", "Acompañar", "Borrar", "Entrega final")
    }
    expect(note).to_be_hidden()

    option(page, "Ruta crítica").click()
    expect(option(page, "Ruta crítica")).to_have_attribute("aria-pressed", "true")
    expect(note).to_contain_text("Estas 5 tareas no pueden atrasarse")
    settled(page)
    assert stroke(page, image) not in (before, stroke(page, bases))
    assert page.locator(".gantt-link.is-critical").count() == 4

    page.reload()
    expect(page.locator(".gantt__chart")).to_have_class(re.compile("shows-critical"))
    expect(note).to_be_visible()

    # Sigue ahí al cambiar la escala, y se apaga con el mismo botón.
    option(page, "Meses").click()
    expect(page.locator(".gantt__chart")).to_have_class(re.compile("shows-critical"))
    option(page, "Ruta crítica").click()
    expect(note).to_be_hidden()
    settled(page)
    assert stroke(page, image) == before


def test_pointing_at_a_task_tells_its_slack_and_its_fixed_date(plan, visitor):
    page = visitor(height=1400)
    tip = page.locator(".gantt-tip")

    bar(page, plan.of("Preparar la imagen")).hover()
    expect(tip).to_contain_text("Ruta crítica: si se atrasa, se atrasa el proyecto")

    bar(page, plan.of("Renovar PC-0201")).hover()
    expect(tip).to_contain_text("Fecha fija: no se mueve sola")
    expect(tip).to_contain_text(re.compile(r"Puede atrasarse \d+ días sin mover el término"))
    expect(row(page, plan.of("Renovar PC-0201")).locator(".task-fixed")).to_be_visible()


@pytest.mark.parametrize("theme", ["light", "dark"])
def test_the_critical_path_passes_the_checks(plan, visitor, theme):
    page = visitor(theme=theme)
    option(page, "Ruta crítica").click()
    settled(page)

    assert inspect(page, theme) == {}
    assert horizontal_overflow(page) == []


# --- Mover una tarea --------------------------------------------------------------------------


@pytest.mark.parametrize(("theme", "width"), [("light", 1280), ("dark", 390)])
def test_moving_a_task_from_its_panel_previews_applies_and_undoes(plan, visitor, theme, width):
    page = visitor(theme=theme, width=width)
    image, first = plan.of("Preparar la imagen"), plan.of("Renovar NB-0104")
    dates = row(page, first).locator(".gantt__dates .visually-hidden")
    before = dates.text_content()

    row(page, image).locator("[data-open-task]").click()
    panel = page.locator(".task-panel")
    panel.get_by_role("link", name="Cambiar las fechas").click()
    dialog = page.locator(".confirm-modal")
    end = dialog.get_by_label("Término previsto")
    end.fill((date.fromisoformat(end.input_value()) + timedelta(days=7)).isoformat())
    dialog.get_by_role("button", name="Guardar").click()

    # La vista previa llega al mismo cuadro, que deja de estar junto al dato.
    expect(dialog.locator(".confirm-modal__title")).to_have_text(re.compile(r"También se mueven \d tareas"))
    expect(dialog).not_to_have_class(re.compile("confirm-modal--near"))
    expect(dialog).to_contain_text("El proyecto termina el")
    expect(dialog).to_contain_text("Renovar PC-0201 (bodega) tiene fecha fija y no se mueve")
    settled(page)
    assert inspect(page, theme) == {}
    assert horizontal_overflow(page) == []
    assert dates.text_content() == before

    dialog.get_by_role("button", name="Aplicar").click()
    expect(dialog).to_be_hidden()
    expect(dates).not_to_have_text(before)

    page.locator("[data-toast]").get_by_role("button", name="Deshacer").click()
    expect(dates).to_have_text(before)


# --- Accesibilidad ----------------------------------------------------------------------------


@pytest.mark.parametrize("width", [1280, 390])
@pytest.mark.parametrize("theme", ["light", "dark"])
def test_it_passes_the_checks(plan, visitor, width, theme):
    page = visitor(theme=theme, width=width)
    results = {}

    def check(name):
        results[name] = inspect(page, theme) | {"desborde": horizontal_overflow(page)}

    check("gantt")
    row(page, plan.of("Renovar NB-0104")).locator("[data-open-task]").focus()
    expect(page.locator(".is-pointing")).to_be_attached()
    check("cadena")
    option(page, "Meses").click()
    bar(page, plan.of("Entrega final")).locator(".gantt-bar__box").hover()
    expect(page.locator(".gantt-tip.is-on")).to_be_visible()
    check("globo")
    page.get_by_role("button", name="Plegar todo").click()
    check("plegado")
    visit(page, f"{plan.url}?q=nadaigual")
    check("sin resultados")

    bad = {name: {k: v for k, v in found.items() if v} for name, found in results.items()}
    assert "\n".join(f"{n}: {f}" for n, f in bad.items() if f) == ""


def test_the_table_keeps_everything_for_a_screen_reader(plan, visitor):
    page = visitor()
    task = row(page, plan.of("Renovar NB-0104"))

    # El dibujo no se lee: la fila dice lo mismo, y sigue siendo una fila de tabla.
    expect(page.locator(".gantt__chart")).to_have_attribute("aria-hidden", "true")
    expect(page.get_by_role("table")).to_have_count(1)
    name = task.evaluate("(row) => row.textContent")
    assert task.get_attribute("role") == "row"
    assert "Diego Soto" in name and "Por hacer" in name and "Empieza cuando termina" in name
    assert re.search(r"\d\d-\d\d-\d{4} a \d\d-\d\d-\d{4}", name)


def test_without_javascript_the_table_is_there(plan, live_server, browser):
    context = browser.new_context(base_url=live_server.url, java_script_enabled=False)
    page = context.new_page()
    sign_in(page, ROLE_USERS["SUPERVISOR"], DEMO_PASSWORD)
    page.goto(plan.url)

    expect(page.get_by_role("columnheader", name="Depende de")).to_be_visible()
    expect(row(page, plan.of("Aprobar"))).to_contain_text("Termina junto con")
    expect(page.locator(".gantt-tools")).to_be_hidden()
    context.close()


def test_if_the_drawing_fails_the_table_appears(plan, live_server, browser):
    page, _problems = open_page(browser, live_server)
    page.route("**/gantt-routes.js*", lambda route: route.abort())
    sign_in(page, ROLE_USERS["SUPERVISOR"], DEMO_PASSWORD)
    visit(page, plan.url)

    expect(page.get_by_role("columnheader", name="Depende de")).to_be_visible()
    expect(page.locator(".gantt-tools")).to_be_hidden()
    page.context.close()


# --- Lo que se dibuja -------------------------------------------------------------------------


def test_every_task_with_dates_has_its_bar_in_its_row(plan, visitor):
    page = visitor()
    expect(page.locator("[data-bar]")).to_have_count(plan.total)

    # A la altura de su fila: es la misma tarea a los dos lados.
    apart = page.evaluate(
        """() => [...document.querySelectorAll("[data-bar]")].map((bar) => {
            const box = bar.querySelector(".gantt-bar__box, .gantt-bar__track").getBoundingClientRect();
            const row = document.querySelector(`#tarea-${bar.dataset.bar}`).getBoundingClientRect();
            return Math.abs((box.top + box.bottom) / 2 - (row.top + row.bottom) / 2);
        })"""
    )
    assert max(apart) < 4
    # Al abrir se ve lo de hoy.
    assert in_view(page, plan.of("Comprar los notebooks"))
    expect(page.locator(".gantt-now-text")).to_be_visible()


def test_pointing_at_a_task_shows_its_whole_chain(plan, visitor):
    page = visitor()
    option(page, "Semanas").click()
    task, image = plan.of("Renovar NB-0101"), plan.of("Preparar la imagen")

    row(page, task).locator(".gantt__dates").hover()
    expect(page.locator(".is-pointing")).to_be_attached()
    before, after = marked(page, "is-before-it"), marked(page, "is-after-it")
    # Lo que va antes, también lo indirecto, y lo que viene después.
    assert f"{image}-{plan.of('Renovar NB-0104')}-FI" in before
    assert f"{plan.of('Levantar')}-{plan.of('Definir')}-FI" in before
    assert after == {
        f"{task}-{plan.of('Renovar PC-0201')}-FI",
        f"{plan.of('Renovar PC-0201')}-{plan.of('Entrega')}-FI",
    }
    expect(bar(page, image)).to_have_class(re.compile("is-related"))
    expect(bar(page, plan.of("Acompañar"))).not_to_have_class(re.compile("is-related"))

    page.mouse.move(5, 5)
    expect(page.locator(".is-pointing")).to_have_count(0)
    assert not marked(page, "is-before-it")


def test_the_arrow_that_does_not_hold_says_why(plan, visitor):
    page = visitor(height=1400)
    option(page, "Meses").click()
    problem = page.locator(".gantt-link.is-problem")
    expect(problem).to_have_count(1)
    settled(page)
    page.mouse.move(*middle_of(problem))

    tip = page.locator(".gantt-tip.is-on")
    expect(tip).to_contain_text("Empieza cuando termina")
    expect(tip).to_contain_text("y debería ser el")
    page.keyboard.press("Escape")
    expect(page.locator(".gantt-tip.is-on")).to_have_count(0)


def test_a_folded_task_keeps_the_arrows_of_what_it_contains(plan, visitor):
    page = visitor()
    phase, first = plan.of("Planificación"), plan.of("Pedir las cotizaciones")
    expect(page.locator(f'[data-arrow="{plan.of("Aprobar")}-{first}-FI"]')).to_have_count(1)

    row(page, phase).locator("[data-toggle-task]").click()
    expect(page.locator("[data-bar]")).to_have_count(plan.total - 3)
    expect(page.locator(f'[data-arrow="{phase}-{first}-FI"]')).to_have_count(1)

    page.get_by_role("button", name="Plegar todo").click()
    # Entre dos fases, una sola flecha aunque unan a varias de sus tareas.
    links = page.locator("[data-arrow]").evaluate_all("all => all.map((a) => a.dataset.arrow)")
    assert len(links) == len(set(links))
    assert f"{plan.of('Compra de')}-{plan.of('Instalación')}-FI" in links
    expect(page.locator("[data-bar]")).to_have_count(5)


# --- Recorrerlo -------------------------------------------------------------------------------


def test_the_scale_and_the_arrows_are_remembered(plan, visitor):
    page = visitor()
    days = page.locator(".gantt__canvas").bounding_box()["width"]
    option(page, "Días").click()
    page.locator(".gantt__scroll").evaluate("(scroll) => { scroll.scrollLeft = 600; }")
    assert page.locator(".gantt__canvas").bounding_box()["width"] >= days

    option(page, "Meses").click()
    option(page, "Solo al señalar").click()
    expect(page.locator(".gantt-link").first).to_have_css("opacity", "0")

    visit(page, plan.url)
    expect(option(page, "Meses")).to_have_attribute("aria-pressed", "true")
    expect(option(page, "Solo al señalar")).to_have_attribute("aria-pressed", "true")
    option(page, "Ninguna").click()
    expect(page.locator(".gantt-link").first).to_be_hidden()


def test_changing_the_scale_keeps_the_day_in_the_middle(plan, visitor):
    page = visitor()
    option(page, "Días").click()
    scroll = page.locator(".gantt__scroll")
    scroll.evaluate("(scroll) => { scroll.scrollLeft = 700; }")
    middle = """(width) => {
        const scroll = document.querySelector(".gantt__scroll");
        const list = document.querySelector(".gantt__table").offsetWidth;
        const today = document.querySelector(".gantt-today").x1.baseVal.value;
        return (scroll.scrollLeft + (scroll.clientWidth - list) / 2 - today) / width;
    }"""
    before = page.evaluate(middle, 30)
    option(page, "Semanas").click()

    assert abs(page.evaluate(middle, 15) - before) < 1


def test_the_button_on_the_edge_and_today_move_the_chart(plan, visitor):
    page = visitor()
    option(page, "Días").click()
    goal = plan.of("Entrega final")
    page.get_by_role("button", name="Hoy").click()
    assert not in_view(page, goal)

    row(page, goal).locator(".gantt__dates").hover()
    go = page.locator(".gantt__go")
    expect(go).to_be_visible()
    # Cruzar el cronograma hasta el botón no deja de señalar la fila.
    go.click()
    expect(go).to_be_hidden()
    assert in_view(page, goal)

    page.get_by_role("button", name="Hoy").click()
    page.wait_for_function(
        "() => { const line = document.querySelector('.gantt-today').getBoundingClientRect();"
        " const view = document.querySelector('.gantt__scroll').getBoundingClientRect();"
        " return line.left > view.left && line.left < view.right; }"
    )


def test_with_the_keyboard_the_bar_follows_the_row(plan, visitor):
    page = visitor()
    option(page, "Días").click()
    goal = plan.of("Entrega final")
    row(page, plan.of("Borrar")).locator("[data-open-task]").focus()
    page.keyboard.press("j")

    expect(row(page, goal).locator("[data-open-task]")).to_be_focused()
    # La señalada sigue siendo ella aunque la página se mueva bajo un puntero quieto.
    expect(row(page, goal)).to_have_class(re.compile("is-pointed"))
    page.wait_for_function("() => document.querySelector('.gantt__go').hidden")
    assert in_view(page, goal)
    expect(row(page, goal)).to_have_class(re.compile("is-pointed"))


def test_what_arrives_under_a_still_pointer_waits_for_it_to_move(plan, visitor):
    page = visitor(height=700)
    option(page, "Meses").click()
    settled(page)
    number = plan.of("Entrega final")
    page.mouse.move(5, 5)
    bar(page, number).scroll_into_view_if_needed()
    page.wait_for_timeout(600)
    box = bar(page, number).locator(".gantt-bar__box").bounding_box()
    x, y = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
    # Se aparta la barra, se deja el puntero donde estaba y se la trae de vuelta.
    page.evaluate("window.scrollBy({ top: -200, behavior: 'instant' })")
    page.mouse.move(x, y)
    page.wait_for_timeout(300)
    page.evaluate("window.scrollBy({ top: 200, behavior: 'instant' })")
    page.wait_for_timeout(300)
    expect(row(page, number)).not_to_have_class(re.compile("is-pointed"))

    page.mouse.move(x + 2, y)
    expect(row(page, number)).to_have_class(re.compile("is-pointed"))
    expect(page.locator(".gantt-tip.is-on")).to_contain_text("Entrega final")


def test_dragging_the_background_moves_the_chart(plan, visitor):
    page = visitor()
    option(page, "Días").click()
    scroll = page.locator(".gantt__scroll")
    scroll.evaluate("(scroll) => { scroll.scrollLeft = 500; }")
    box = scroll.bounding_box()
    x, y = box["x"] + box["width"] - 60, box["y"] + 75
    page.mouse.move(x, y)
    page.mouse.down()
    page.mouse.move(x - 200, y, steps=4)
    page.mouse.up()

    assert scroll.evaluate("(scroll) => scroll.scrollLeft") == 700


def test_a_bar_opens_its_task_and_a_change_redraws_it(plan, visitor):
    page = visitor()
    option(page, "Semanas").click()
    number = plan.of("Comprar los notebooks")
    width = bar(page, number).locator(".gantt-bar__box").bounding_box()["width"]
    left = page.locator(".gantt__scroll").evaluate("(scroll) => scroll.scrollLeft")

    with stays(page):
        bar(page, number).locator(".gantt-bar__box").click()
        panel = page.locator(".task-panel")
        expect(panel.locator("#task-panel-title")).to_be_focused()
        panel.get_by_role("link", name="Cambiar las fechas").click()
        dialog = page.locator("dialog.confirm-modal")
        end = dialog.get_by_label("Término previsto")
        start = dialog.get_by_label("Inicio previsto").input_value()
        end.fill(start)
        dialog.get_by_role("button", name="Guardar").click()
        expect(row(page, number)).to_have_attribute("data-end", start)
        expect(page.locator(".gantt__canvas")).to_be_attached()

    # Un solo día: más angosta, y se sigue mirando el mismo lugar.
    assert bar(page, number).locator(".gantt-bar__box").bounding_box()["width"] < width / 3
    now = page.locator(".gantt__scroll").evaluate("(scroll) => scroll.scrollLeft")
    assert abs(now - left) < 2


def test_with_less_motion_nothing_slides(plan, live_server, browser):
    context = browser.new_context(base_url=live_server.url, reduced_motion="reduce")
    page = context.new_page()
    sign_in(page, ROLE_USERS["SUPERVISOR"], DEMO_PASSWORD)
    page.goto(plan.url)
    expect(page.locator(".gantt__canvas")).to_be_attached()
    option(page, "Meses").click()
    row(page, plan.of("Renovar NB-0104")).locator("[data-open-task]").focus()

    assert page.evaluate("document.getAnimations().length") == 0
    context.close()
