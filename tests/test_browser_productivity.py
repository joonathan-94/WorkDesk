"""Vistas guardadas, selección múltiple, atajos y novedades en un navegador de verdad (docs/06,
RN-197, RN-200 y RN-201). Usa el proyecto y las comprobaciones de `test_browser_views.py`."""

import re

import pytest

from src.workdesk.extensions import db
from src.workdesk.models import Tarea, User
from src.workdesk.projects import saved_views
from src.workdesk.tasks import service
from tests import test_browser, test_browser_views
from tests.demo_data import DEMO_PASSWORD
from tests.test_browser import (
    expect,
    horizontal_overflow,
    inspect,
    sign_in,
    visit,
)
from tests.test_browser_views import state_name, stays
from tests.test_pages_smoke import ROLE_USERS

browser = test_browser.browser
live_server = test_browser.live_server
project = test_browser_views.project
visitor = test_browser_views.visitor


@pytest.fixture()
def views(app, project):
    """Dos vistas guardadas: una compartida y una personal con un nombre largo."""
    with app.app_context():
        found = db.session.scalar(db.select(Tarea).where(Tarea.public_id == project.order)).proyecto
        lead = db.session.scalar(db.select(User).where(User.username == ROLE_USERS["SUPERVISOR"]))
        saved = [
            saved_views.save_view(
                found, name, kind=kind, params=params, shared=shared, actor=lead
            )
            for name, kind, params, shared in (
                ("Compras y entregas", "tabla", {"q": ["compra"]}, True),
                ("Lo que falta esta semana en la sucursal del norte", "lista", {}, False),
            )
        ]
        db.session.commit()

        return [view.id for view in saved]


def box(page, number):
    return page.get_by_role("checkbox", name=f"Seleccionar T-{number}", exact=True)


def change_elsewhere(app, number, state) -> None:
    """Lo que haría otra persona mientras tanto."""
    with app.app_context():
        task = db.session.scalar(db.select(Tarea).where(Tarea.public_id == number))
        other = db.session.scalar(db.select(User).where(User.username == ROLE_USERS["TECNICO"]))
        service.change_state(task, state, actor=other)
        db.session.commit()


def ask_for_news(page) -> None:
    """Como al volver a la pestaña: pregunta al momento, sin esperar los 30 segundos."""
    with page.expect_response(re.compile("/news$")):
        page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")


# --- Accesibilidad ----------------------------------------------------------------------------


@pytest.mark.parametrize("width", [1280, 390])
@pytest.mark.parametrize("theme", ["light", "dark"])
def test_the_new_pieces_pass_the_checks(app, project, views, visitor, width, theme):
    page = visitor(f"/table?q=nada&vista={views[0]}", theme=theme, width=width)
    results = {}

    def check(name):
        results[name] = inspect(page, theme) | {"desborde": horizontal_overflow(page)}

    page.locator(".saved-views > summary").click()
    check("menú de vistas")
    page.get_by_role("link", name="Guardar como vista nueva").click()
    expect(page.locator("dialog.confirm-modal[open]")).to_be_visible()
    check("guardar una vista")
    page.keyboard.press("Escape")

    visit(page, f"{project.url}/list")
    box(page, project.order).check()
    box(page, project.printer).check()
    check("selección en la lista")
    page.get_by_role("button", name="Responsable", exact=True).click()
    expect(page.locator("dialog.confirm-modal[open]")).to_be_visible()
    check("responsables de varias")
    page.keyboard.press("Escape")

    visit(page, f"{project.url}/table")
    page.get_by_role("checkbox", name=re.compile("todas las tareas a la vista")).click(
        force=True
    ) if width == 1280 else box(page, project.order).check()
    change_elsewhere(app, project.network, project.states["Por hacer"])
    ask_for_news(page)
    expect(page.locator(".news-notice")).to_be_visible()
    check("tabla con selección y novedades")
    page.get_by_role("button", name="Quitar selección").click()
    page.keyboard.press("?")
    expect(page.locator("dialog[data-shortcuts][open]")).to_be_visible()
    check("ayuda de los atajos")

    failed = [
        f"{name}: {kind}: {item}"
        for name, found in results.items()
        for kind, items in found.items()
        for item in items
    ]
    assert failed == [], "\n".join(failed)


# --- Selección --------------------------------------------------------------------------------


def test_several_tasks_change_in_place_and_stay_selected(app, project, visitor):
    page = visitor("/list")
    bar = page.locator(".selection-bar")
    expect(bar).to_be_hidden()

    with stays(page):
        box(page, project.order).check()
        expect(bar).to_contain_text("1 tarea seleccionada")
        box(page, project.printer).check()
        expect(bar).to_contain_text("2 tareas seleccionadas")

        bar.get_by_role("button", name="Estado").click()
        page.locator("dialog").get_by_role("button", name="En revisión").click()
        expect(page.locator(".toast-region")).to_contain_text("2 tareas pasaron a «En revisión».")
        assert state_name(app, project.order) == state_name(app, project.printer) == "En revisión"

        # Siguen marcadas, con su versión nueva: se puede seguir con otro dato.
        expect(bar).to_contain_text("2 tareas seleccionadas")
        bar.get_by_role("button", name="Etiquetas").click()
        dialog = page.locator("dialog.confirm-modal")
        dialog.get_by_label("Quitar").check()
        dialog.get_by_label("Redes").check()
        dialog.get_by_role("button", name="Guardar").click()
        expect(page.locator(".toast-region")).to_contain_text("2 tareas cambiaron de etiquetas.")

        bar.get_by_role("button", name="Quitar selección").click()
        expect(bar).to_be_hidden()

    with app.app_context():
        task = db.session.scalar(db.select(Tarea).where(Tarea.public_id == project.order))
        assert "Redes" not in [label.nombre for label in task.etiquetas]


def test_selecting_all_takes_only_what_is_in_view(project, visitor):
    page = visitor("/list")
    every = page.get_by_role("checkbox", name="Seleccionar todas las tareas a la vista")
    total = page.locator('input[name="tarea"]').count()

    page.get_by_role("button", name="Plegar todo").click()
    shown = page.locator('input[name="tarea"]:visible').count()
    assert 0 < shown < total

    every.check()
    expect(page.locator(".selection-bar")).to_contain_text(f"{shown} tareas seleccionadas")
    box(page, project.buying).uncheck()
    assert every.evaluate("box => box.indeterminate") is True


def test_without_javascript_the_selection_is_a_form(app, project, live_server, browser):
    context = browser.new_context(base_url=live_server.url, java_script_enabled=False)
    page = context.new_page()
    sign_in(page, ROLE_USERS["SUPERVISOR"], DEMO_PASSWORD)
    page.goto(f"{project.url}/list")
    box(page, project.order).check()
    box(page, project.printer).check()
    page.get_by_role("button", name="Estado", exact=True).click()
    expect(page.locator(".page-description")).to_have_text("De 2 tareas")
    page.get_by_role("button", name="En revisión").click()
    expect(page).to_have_url(re.compile("/list$"))
    assert state_name(app, project.printer) == "En revisión"
    context.close()


# --- Vistas guardadas -------------------------------------------------------------------------


def test_a_view_is_saved_changed_and_deleted_from_its_menu(project, visitor):
    page = visitor("/list?q=compra")
    menu = page.locator(".saved-views")

    menu.locator("summary").click()
    menu.get_by_role("link", name="Guardar como vista nueva").click()
    dialog = page.locator("dialog.confirm-modal")
    dialog.get_by_label("Nombre").fill("Compras")
    dialog.get_by_label("Compartirla con el proyecto").check()
    dialog.get_by_role("button", name="Guardar").click()
    expect(menu.locator("summary")).to_contain_text("Compras")
    expect(page).to_have_url(re.compile(r"q=compra&vista=\d+"))

    # Al filtrar sigue abierta, con cambios que se pueden guardar encima.
    page.get_by_label("Buscar en las tareas").fill("red")
    page.keyboard.press("Enter")
    expect(menu.locator("summary")).to_contain_text("Con cambios")
    menu.locator("summary").click()
    menu.get_by_role("button", name="Guardar los cambios").click()
    expect(page.locator(".toast-region")).to_contain_text("Vista «Compras» actualizada.")
    expect(menu.locator("summary")).not_to_contain_text("Con cambios")

    menu.locator("summary").click()
    menu.get_by_role("link", name="Cambiar el nombre").click()
    dialog.get_by_label("Nombre").fill("Redes")
    dialog.get_by_role("button", name="Guardar").click()
    expect(menu.locator("summary")).to_contain_text("Redes")

    menu.locator("summary").click()
    menu.get_by_role("link", name="Eliminar esta vista").click()
    dialog.get_by_role("button", name="Eliminar vista").click()
    expect(menu.locator("summary")).to_have_text("Vistas")


def test_a_view_opens_its_own_tab(project, views, visitor):
    page = visitor("/board")
    page.locator(".saved-views > summary").click()
    page.get_by_role("link", name="Compras y entregas").click()
    expect(page).to_have_url(re.compile("/table"))
    expect(page.get_by_label("Buscar en las tareas")).to_have_value("compra")


# --- Atajos -----------------------------------------------------------------------------------


def test_the_shortcuts(project, visitor):
    page = visitor("/list")
    focused = "document.activeElement.dataset.openTask ?? document.activeElement.id"
    order = page.locator("a[data-open-task]").evaluate_all("all => all.map(a => a.dataset.openTask)")

    for key, expected in (("j", order[0]), ("j", order[1]), ("k", order[0]), ("k", order[0])):
        page.keyboard.press(key)
        assert page.evaluate(focused) == expected

    page.keyboard.press("x")
    expect(box(page, order[0])).to_be_checked()
    page.keyboard.press("j")
    page.keyboard.press("X")
    expect(page.locator(".selection-bar")).to_contain_text("2 tareas seleccionadas")

    page.keyboard.press("Enter")
    expect(page.locator(".task-panel")).to_be_visible()
    page.keyboard.press("Escape")

    page.keyboard.press("/")
    assert page.evaluate(focused) == "q"
    # Dentro de un campo se escribe: ni se mueve ni se abre nada.
    page.keyboard.type("jx?c/")
    expect(page.locator("#q")).to_have_value("jx?c/")
    expect(page.locator("dialog[data-shortcuts]")).to_be_hidden()
    page.locator("#q").blur()

    page.keyboard.press("Control+k")
    page.keyboard.press("c")
    assert page.evaluate(focused) == "quick-title"
    page.locator("#quick-title").blur()

    page.keyboard.press("?")
    help_box = page.locator("dialog[data-shortcuts]")
    expect(help_box).to_be_visible()
    page.keyboard.press("c")
    page.keyboard.press("Escape")
    expect(help_box).to_be_hidden()
    page.get_by_role("button", name="Atajos de teclado").click()
    help_box.get_by_role("button", name="Cerrar").click()
    expect(help_box).to_be_hidden()


def test_with_lanes_the_shortcut_opens_the_whole_form(project, visitor):
    page = visitor("/board?carriles=prioridad")
    page.keyboard.press("c")
    expect(page).to_have_url(re.compile("/tasks/new"))


# --- Novedades --------------------------------------------------------------------------------


def test_the_news_wait_for_the_person(app, project, visitor):
    page = visitor("/board")
    notice = page.locator(".news-notice")
    ask_for_news(page)
    expect(notice).to_be_hidden()

    change_elsewhere(app, project.printer, project.states["En revisión"])
    ask_for_news(page)
    expect(notice).to_contain_text("Hay novedades")
    column = test_browser_views.column(page, "En revisión")
    expect(column.locator(f"#tarea-{project.printer}")).to_have_count(0)

    with stays(page):
        notice.get_by_role("button", name="Recargar").click()
        expect(column.locator(f"#tarea-{project.printer}")).to_be_visible()
        expect(notice).to_be_hidden()

    # Lo que cambia uno mismo no es una novedad.
    page.locator(f"#tarea-{project.printer} .board-card__move").click()
    page.locator("dialog").get_by_role("button", name="En curso").click()
    expect(
        test_browser_views.column(page, "En curso").locator(f"#tarea-{project.printer}")
    ).to_be_visible()
    ask_for_news(page)
    expect(notice).to_be_hidden()


def test_an_open_task_warns_before_losing_a_draft(app, project, visitor):
    page = visitor("/list")
    visit(page, f"/tasks/{project.printer}")
    page.locator("textarea[name=contenido]").fill("A medio escribir")
    change_elsewhere(app, project.printer, project.states["En revisión"])
    ask_for_news(page)
    notice = page.locator(".news-notice")
    expect(notice).to_contain_text("Al recargar se pierde lo que estás escribiendo")
    notice.get_by_role("button", name="Recargar").click()
    expect(page.locator(".page-description")).to_contain_text("En revisión")
    expect(page.locator(".news-notice")).to_be_hidden()
