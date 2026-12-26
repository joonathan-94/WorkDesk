"""«Mis tareas», las tareas de un ticket y los vínculos en un navegador de verdad."""

from datetime import timedelta
from types import SimpleNamespace

import pytest

from src.workdesk.assets.service import create_asset
from src.workdesk.extensions import db
from src.workdesk.formatting import local_day
from src.workdesk.models import Tarea, Ticket, TipoTarea, User
from src.workdesk.projects.service import create_project
from src.workdesk.sla.periods import current_time
from src.workdesk.tasks import service
from src.workdesk.tasks.dependency_changes import add_dependency
from src.workdesk.tasks.links import link_asset, link_ticket
from src.workdesk.tickets.tasks import add_task, set_done
from tests import test_browser
from tests.demo_data import DEMO_PASSWORD
from tests.test_assets_service import raw as asset_raw
from tests.test_browser import (
    _ticket_in_state,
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


@pytest.fixture()
def work(seeded, app):
    """Un ticket en progreso con tres tareas, y un proyecto con tareas vinculadas a él y a equipos."""
    number = _ticket_in_state(app, "EN_PROGRESO")

    with app.app_context():
        me = db.session.scalar(db.select(User).where(User.username == ROLE_USERS["SUPERVISOR"]))
        ticket = db.session.scalar(db.select(Ticket).where(Ticket.public_id == number))
        today = local_day(current_time())
        project = create_project(
            {"nombre": "Renovación de equipos de la sucursal", "metodologia": "CLASICO"},
            actor=me,
            member_ids=[],
        )

        def in_ticket(title, offset=None, mine=True):
            due = None if offset is None else str(today + timedelta(days=offset))
            task = add_task(
                ticket, {"titulo": title, "fecha_fin": due},
                assignee_id=me.id if mine else None, actor=me,
            )

            return task.public_id

        def in_project(title, offset=None, **changes):
            due = "" if offset is None else str(today + timedelta(days=offset))

            return service.create_task(
                project, {"titulo": title, "fecha_fin": due, **changes}, actor=me,
                assignee_ids=[me.id],
            )

        done = in_ticket("Revisar la fuente de poder")
        repair = in_ticket("Pedir el repuesto al proveedor de la sucursal", -1)
        in_ticket("Probar" + "ConElUsuario" * 6, 3, mine=False)
        set_done(ticket, done, True, actor=me)

        milestone = db.session.scalar(db.select(TipoTarea.id).where(TipoTarea.codigo == "HITO"))
        printer = in_project(
            "Reemplazar la impresora de recepción", 0, fecha_inicio=str(today)
        )
        order = in_project("Comprar los equipos", 12)
        in_project("Entrega a los usuarios", 9, tipo_id=str(milestone))
        service.block_task(order, "Falta la autorización", actor=me)
        # Una dependencia que no se cumple, y una fase cuyas fechas se calculan.
        add_dependency(printer, order, "FI", "2", actor=me)
        phase = in_project("Instalación")
        service.create_task(
            project,
            {"titulo": "Configurar " + "LosEquipos" * 6, "fecha_inicio": str(today), "fecha_fin": ""},
            actor=me, assignee_ids=[], parent=phase,
        )
        link_ticket(printer, ticket, actor=me)

        for index in range(3):
            asset = create_asset(
                asset_raw(codigo=f"NB-{index}", marca="Dell", modelo="Latitude 5440"), actor=me
            )

        link_asset(printer, asset.id, actor=me)
        db.session.commit()

        return SimpleNamespace(
            ticket=f"/tickets/{number}",
            project=f"/projects/{project.public_id}",
            asset=f"/assets/{asset.id}",
            printer=printer.public_id,
            order=order.public_id,
            phase=phase.public_id,
            repair=repair,
        )


@pytest.fixture()
def visitor(work, live_server, browser):
    problems = []

    def go(path, *, theme="light", width=1280, height=900):
        page, seen = open_page(browser, live_server, theme)
        problems.append(seen)
        page.set_viewport_size({"width": width, "height": height})
        sign_in(page, ROLE_USERS["SUPERVISOR"], DEMO_PASSWORD)
        visit(page, path)

        return page

    yield go

    assert [error for seen in problems for error in seen.errors] == []


@pytest.mark.parametrize("width", [1280, 390])
@pytest.mark.parametrize("theme", ["light", "dark"])
def test_the_screens_pass_the_checks(work, visitor, width, theme):
    page = visitor("/my-tasks", theme=theme, width=width)
    results = {}

    def check(name):
        results[name] = inspect(page, theme) | {"desborde": horizontal_overflow(page)}

    check("mis tareas")

    for path in (
        "/my-tasks?ver=hechas",
        "/projects",
        work.project,
        work.asset,
        work.ticket,
        f"{work.ticket}/project-tasks?q=equipos",
        f"/tasks/{work.printer}",
        f"/tasks/{work.order}",
        f"/tasks/{work.phase}",
        f"/tasks/{work.phase}/edit",
        f"/tasks/{work.printer}/links?q=a",
        f"{work.project}/tasks/from-assets",
        f"{work.project}/tasks/new",
        f"/tickets/new?tarea={work.printer}",
    ):
        visit(page, path)
        check(path)

    visit(page, work.ticket)
    page.locator("#tareas").get_by_role("link", name="Agregar").click()
    modal = page.locator("dialog.confirm-modal")
    modal.get_by_role("button", name="Agregar tarea").click()
    expect(modal.locator(".is-invalid")).to_be_visible()
    check("agregar una tarea, sin título")

    visit(page, f"/tasks/{work.printer}")
    page.get_by_role("link", name=f"Cambiar la dependencia con T-{work.order}").click()
    expect(page.locator("dialog.confirm-modal[open]")).to_be_visible()
    check("cambiar una dependencia")

    bad = {name: {k: v for k, v in found.items() if v} for name, found in results.items()}
    assert "\n".join(f"{n}: {f}" for n, f in bad.items() if f) == ""


def test_finishing_from_my_tasks_does_not_reload_and_can_be_undone(app, work, visitor):
    page = visitor("/my-tasks")

    def check(number):
        return page.get_by_role("button", name=f"Marcar T-{number} como hecha")

    with stays(page):
        check(work.printer).click()
        toasts = page.locator(".wd-toast")
        expect(toasts.filter(has_text="pasó a «Hecha»")).to_be_visible()
        # Se adelantó a la que esperaba: se avisa, sin impedirlo.
        expect(toasts.filter(has_text=f"T-{work.order} todavía no termina.")).to_be_visible()
        expect(check(work.printer)).to_have_count(0)

        page.get_by_role("button", name="Deshacer").click()
        expect(check(work.printer)).to_be_visible()

        # La de un ticket, con el teclado.
        check(work.repair).focus()
        page.keyboard.press("Enter")
        expect(page.locator(".wd-toast").last).to_contain_text(f"T-{work.repair} quedó hecha.")
        expect(check(work.repair)).to_have_count(0)

    with app.app_context():
        done = dict(db.session.execute(db.select(Tarea.public_id, Tarea.hecha)).all())
        assert done[work.repair] is True


def test_the_ticket_is_resolved_once_its_tasks_are_done(work, visitor):
    page = visitor(work.ticket)
    card = page.locator("#tareas")
    expect(card).to_contain_text("1 de 3 hechas")

    # Con tareas pendientes, «Resolver» explica qué falta y no abre el formulario.
    resolve = page.locator('a[href$="/status/resolve"]').first
    resolve.click()
    expect(page.locator("main")).to_contain_text("todavía no se puede resolver")
    expect(page.locator("dialog.confirm-modal[open]")).to_have_count(0)

    # Agregar una desde el modal deja la lista al día.
    card.get_by_role("link", name="Agregar").click()
    modal = page.locator("dialog.confirm-modal")
    modal.get_by_label("Qué hay que hacer").fill("Avisar a recepción")

    with page.expect_navigation():
        modal.get_by_role("button", name="Agregar tarea").click()

    expect(card).to_contain_text("1 de 4 hechas")

    for _ in range(3):
        with page.expect_navigation():
            card.locator('[role="checkbox"][aria-checked="false"]').first.click()

    expect(card).to_contain_text("4 de 4 hechas")
    page.locator('a[href$="/status/resolve"]').first.click()
    expect(page.locator("dialog.confirm-modal")).to_contain_text("Explicación de la solución")


@pytest.mark.parametrize("width", [1280, 390])
def test_a_dependency_is_added_changed_and_removed_from_the_task(work, visitor, width):
    page = visitor(f"/tasks/{work.printer}", width=width)
    card = page.locator("#dependencias")
    modal = page.locator("dialog.confirm-modal")
    expect(card).to_contain_text("debería ser el")

    # Un texto que coincide con varias pregunta cuál.
    card.get_by_label("Esta tarea").select_option(label="termina junto con")
    card.get_by_label("Otra tarea").fill("s")
    card.get_by_role("button", name="Agregar").click()
    expect(page.locator("h1")).to_contain_text("¿Cuál es la otra tarea?")
    assert horizontal_overflow(page) == []
    page.get_by_role("button", name="Entrega a los usuarios").click()

    # Con ella la tarea se mueve: antes de guardar, se muestra.
    expect(page.locator("h1")).to_contain_text("Se mueve")
    expect(card).to_have_count(0)
    assert horizontal_overflow(page) == []
    page.get_by_role("button", name="Aplicar").click()
    expect(card).to_contain_text("Termina junto con")

    card.get_by_role("link", name=f"Cambiar la dependencia con T-{work.order}").click()
    modal.get_by_label("Días de espera").fill("5")
    modal.get_by_role("button", name="Guardar").click()
    modal.get_by_role("button", name="Aplicar").click()
    expect(card).to_contain_text("Empieza cuando termina, 5 días después")

    # La otra tarea la cuenta desde su lado.
    visit(page, f"/tasks/{work.order}")
    expect(card).to_contain_text("Empieza cuando esta termina, 5 días después")
    card.get_by_role("link", name=f"Quitar la dependencia con T-{work.printer}").click()
    modal.get_by_role("button", name="Quitar").click()
    expect(card).not_to_contain_text("Empieza cuando esta termina")
