"""La Lista, el Tablero, la Tabla y el panel lateral de un proyecto en un navegador de verdad.

Lo que se cambia desde una vista se guarda sin recargar la página: `stays` marca la ventana, y
una recarga borraría la marca. Al final de cada prueba no debe haber errores de script, peticiones
fallidas ni violaciones de la política de contenido.
"""

import re
from contextlib import contextmanager
from datetime import timedelta
from types import SimpleNamespace

import pytest

from src.workdesk.extensions import db
from src.workdesk.formatting import local_day
from src.workdesk.models import FieldType, ProjectHistory, Tarea, TipoTarea, User
from src.workdesk.projects.fields import add_field
from src.workdesk.projects.labels import add_label
from src.workdesk.projects.queries import list_staff
from src.workdesk.projects.service import ACTIONS, create_project
from src.workdesk.projects.service import change_state as change_project
from src.workdesk.projects.states import update_state
from src.workdesk.sla.periods import current_time
from src.workdesk.tasks import service
from src.workdesk.tasks.changes import current_raw
from src.workdesk.tasks.comments import add_comment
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
from tests.test_pages_smoke import ROLE_USERS

browser = test_browser.browser
live_server = test_browser.live_server


@pytest.fixture()
def project(seeded, app):
    """Un proyecto en marcha: dos fases, tareas atrasadas, bloqueadas y hechas, un hito, pasos y
    un estado sobre su límite."""
    with app.app_context():
        lead = db.session.scalar(db.select(User).where(User.username == ROLE_USERS["SUPERVISOR"]))
        others = [person for person in list_staff() if person.id != lead.id][:3]
        today = local_day(current_time())
        project = create_project(
            {
                "nombre": "Renovación de equipos de la sucursal",
                "metodologia": "CLASICO",
                "fecha_inicio": str(today - timedelta(days=9)),
                "fecha_fin": str(today + timedelta(days=23)),
            },
            actor=lead,
            member_ids=[person.id for person in others],
        )
        change_project(project, ACTIONS["start"], actor=lead)
        states = {state.nombre: state.id for state in project.estados_tarea}
        doing = next(state for state in project.estados_tarea if state.nombre == "En curso")
        update_state(
            project, doing, {"nombre": doing.nombre, "tono": doing.tono, "limite_en_curso": 1},
            actor=lead,
        )
        milestone = str(
            db.session.scalar(db.select(TipoTarea.id).where(TipoTarea.codigo == "HITO"))
        )

        def build(title, person=None, start=None, end=None, *, state=None, parent=None, **changes):
            def day(offset):
                return "" if offset is None else str(today + timedelta(days=offset))

            task = service.create_task(
                project,
                {"titulo": title, "fecha_inicio": day(start), "fecha_fin": day(end), **changes},
                actor=lead,
                assignee_ids=[] if person is None else [others[person].id],
                parent=parent,
            )

            if state:
                service.change_state(task, states[state], actor=lead)

            return task

        buying = build("Compra de equipos", start=-2, end=2, state="En curso")
        quotes = build("Pedir las cotizaciones", 0, -2, -1, state="Hecha", parent=buying)
        order = build("Aprobar la orden de compra", 1, 0, 1, state="En curso", parent=buying)
        service.set_progress(order, 50, actor=lead)
        build("Comprar cables y adaptadores", 2, 1, 2, parent=buying)
        install = build("Instalación en la sucursal", start=-1, end=16)
        network = build(
            "Revisar los puntos de red", 2, -1, 0, state="En curso", parent=install,
            descripcion="Comprobar que los puestos tengan red.\nEmpezar por bodega.",
        )

        for index, text in enumerate(("Puestos de recepción", "Puestos de bodega")):
            step = service.add_step(network, text, actor=lead)
            service.set_step(network, step.id, index == 0, actor=lead)

        add_comment(network, f"@{others[0].username} ¿puedes revisar el switch?", actor=lead)
        printer = build("Reemplazar la impresora", 0, 7, 8, parent=install)
        service.block_task(printer, "El proveedor no confirma la entrega", actor=lead)
        build("Migrar los datos" + "DeCadaPersona" * 5, None, -6, -3)
        build("Entrega a los usuarios", 1, end=23, tipo_id=milestone)
        fields = add_data(project, lead, others[1], [order, network, printer])
        db.session.commit()

        return SimpleNamespace(
            url=f"/projects/{project.public_id}",
            states=states,
            quotes=quotes.public_id,
            order=order.public_id,
            network=network.public_id,
            printer=printer.public_id,
            buying=buying.public_id,
            fields=fields,
        )


def add_data(project, lead, person, tasks) -> dict[str, str]:
    """Etiquetas y un campo personalizado de cada tipo, con valores en `tasks`: `{tipo: clave}`."""
    labels = [
        add_label(project, {"nombre": name, "tono": tone}, actor=lead).id
        for name, tone in (("Compras", "purple"), ("Redes", "blue"), ("Espera proveedor", "amber"))
    ]
    fields = {
        kind: add_field(project, name, kind, options, actor=lead)
        for name, kind, options in (
            ("Proveedor", FieldType.TEXTO, ""),
            ("Costo", FieldType.NUMERO, ""),
            ("Entrega", FieldType.FECHA, ""),
            ("Sede", FieldType.LISTA, "Casa matriz\nSucursal norte"),
            ("Quién revisa", FieldType.PERSONA, ""),
            ("Aprobada", FieldType.CASILLA, ""),
            ("Orden de compra", FieldType.ENLACE, ""),
        )
    }
    values = {
        FieldType.TEXTO: "Austral Computación Ltda.",
        FieldType.NUMERO: "1.250.000,5",
        FieldType.FECHA: "2026-11-20",
        FieldType.LISTA: str(fields[FieldType.LISTA].opciones[1].id),
        FieldType.PERSONA: str(person.id),
        FieldType.CASILLA: "si",
        FieldType.ENLACE: "https://intranet.local/compras/ordenes/" + "2026" * 12,
    }

    for task in tasks:
        service.update_task(
            task,
            current_raw(task),
            actor=lead,
            assignee_ids=[a.usuario_id for a in task.responsables_vigentes],
            expected_version=task.version,
            label_ids=labels,
            custom={fields[kind].clave: value for kind, value in values.items()},
        )

    return {kind: field.clave for kind, field in fields.items()}


@pytest.fixture()
def visitor(project, live_server, browser):
    """Abre una página del proyecto como su Responsable y, al final, exige que nada fallara."""
    problems = []

    def go(path, *, theme="light", width=1280, height=900):
        page, seen = open_page(browser, live_server, theme)
        problems.append(seen)
        page.set_viewport_size({"width": width, "height": height})
        sign_in(page, ROLE_USERS["SUPERVISOR"], DEMO_PASSWORD)
        visit(page, project.url + path)

        return page

    yield go

    assert [error for seen in problems for error in seen.errors] == []


@contextmanager
def stays(page):
    """Lo que ocurre dentro no recarga ni abandona la página."""
    page.evaluate("window.__same = true")
    yield
    assert page.evaluate("window.__same") is True, "La página se recargó."


def state_name(app, number) -> str:
    with app.app_context():
        return db.session.scalar(db.select(Tarea).where(Tarea.public_id == number)).estado.nombre


def column(page, name):
    return page.locator(".board-column").filter(
        has=page.get_by_role("heading", name=name, exact=True)
    )


# --- Accesibilidad ----------------------------------------------------------------------------


@pytest.mark.parametrize("width", [1280, 390])
@pytest.mark.parametrize("theme", ["light", "dark"])
def test_the_views_pass_the_checks(project, visitor, width, theme):
    page = visitor("/list", theme=theme, width=width)
    results = {}

    def check(name):
        results[name] = inspect(page, theme) | {"desborde": horizontal_overflow(page)}

    check("lista")
    page.locator(f"#tarea-{project.order}").get_by_role("link", name="Cambiar el estado").click()
    expect(page.locator("dialog.confirm-modal")).to_be_visible()
    check("editor de estado")
    page.keyboard.press("Escape")
    visit(page, f"{project.url}/list?q=nadaigual")
    check("lista sin resultados")

    visit(page, f"{project.url}/board")
    check("tablero")
    page.locator(f"#tarea-{project.network} [data-open-task]").click()
    expect(page.locator(".task-panel #task-panel-title")).to_be_visible()
    check("panel")
    page.locator(".task-panel").get_by_role("link", name="Cambiar las fechas").click()
    expect(page.locator("dialog.confirm-modal")).to_be_visible()
    check("editor de fechas")
    page.keyboard.press("Escape")
    page.keyboard.press("Escape")
    expect(page.locator(".task-panel")).to_be_hidden()

    page.locator(f"#tarea-{project.printer}").get_by_role("link", name="Mover").click()
    page.locator("dialog.confirm-modal").get_by_role("button", name="Hecha").click()
    expect(page.locator(".wd-toast").first).to_contain_text("pasó a «Hecha»")
    check("aviso con deshacer")

    for lanes in ("responsable", "prioridad", "tarea"):
        visit(page, f"{project.url}/board?carriles={lanes}")
        check(f"carriles por {lanes}")

    bad = {name: {k: v for k, v in found.items() if v} for name, found in results.items()}
    assert "\n".join(f"{n}: {f}" for n, f in bad.items() if f) == ""


@pytest.mark.parametrize("width", [1280, 390])
@pytest.mark.parametrize("theme", ["light", "dark"])
def test_the_table_and_its_data_pass_the_checks(project, visitor, width, theme):
    page = visitor("/table", theme=theme, width=width)
    results = {}

    def check(name):
        results[name] = inspect(page, theme) | {"desborde": horizontal_overflow(page)}

    check("tabla")

    for menu in ("Campos", "Columnas"):
        page.locator("details.action-menu > summary").filter(has_text=menu).click()
        check(menu)
        page.keyboard.press("Escape")

    row = page.locator(f"#tarea-{project.order}")

    for name in ("Cambiar Sede", "Cambiar Etiquetas"):
        row.get_by_role("link", name=name).click()
        expect(page.locator("dialog.confirm-modal")).to_be_visible()
        check(name)
        page.keyboard.press("Escape")

    keys = "&".join(f"col={key}" for key in ("prioridad", "tipo", "estimacion", "avance", "inicio"))

    for path in (
        f"/table?agrupar={project.fields['LISTA']}&{keys}",
        "/table?agrupar=no&orden=-termino",
        "/table?q=nadaigual",
        "/tasks/new",
        "/settings",
        "/labels/new",
        "/fields/new",
        f"/fields/{project.fields['LISTA'].removeprefix('custom-')}/edit",
    ):
        visit(page, project.url + path)
        check(path)

    visit(page, f"/tasks/{project.order}")
    check("detalle")

    bad = {name: {k: v for k, v in found.items() if v} for name, found in results.items()}
    assert "\n".join(f"{n}: {f}" for n, f in bad.items() if f) == ""


# --- Lista ------------------------------------------------------------------------------------


def test_the_list_changes_in_place_and_the_change_can_be_undone(app, project, visitor):
    page = visitor("/list")
    row = page.locator(f"#tarea-{project.order}")

    with stays(page):
        link = row.get_by_role("link", name="Cambiar el estado")
        link.click()
        page.locator("dialog.confirm-modal").get_by_role("button", name="Hecha").click()
        expect(row).to_contain_text("Hecha")
        # El avance se recalculó en el servidor: también el de la tarea que la contiene.
        expect(row).to_contain_text("100 %")
        expect(link).to_be_focused()
        assert state_name(app, project.order) == "Hecha"

        page.get_by_role("button", name="Deshacer").click()
        expect(page.locator(".wd-toast")).to_contain_text("Se deshizo el cambio")
        expect(row).to_contain_text("En curso")
        expect(row).to_contain_text("50 %")

        row.get_by_role("link", name="Cambiar las fechas").click()
        dialog = page.locator("dialog.confirm-modal")
        dialog.get_by_label("Término previsto").fill("2020-01-01")
        dialog.get_by_role("button", name="Guardar").click()
        expect(dialog).to_contain_text("El término no puede ser anterior al inicio.")
        dialog.get_by_role("link", name="Cancelar").click()
        expect(dialog).to_be_hidden()

    with app.app_context():
        events = db.session.scalars(
            db.select(ProjectHistory.tipo_evento)
            .join(Tarea, Tarea.id == ProjectHistory.tarea_id)
            .where(Tarea.public_id == project.order)
            .order_by(ProjectHistory.id.desc())
            .limit(2)
        ).all()

        # Deshacer es un cambio más, no un borrado.
        assert events == ["TAREA_ESTADO_CAMBIADO"] * 2


def test_a_title_and_enter_create_a_task_and_leave_the_next_one_ready(project, visitor):
    page = visitor("/list")

    with stays(page):
        for title in ("Avisar a los usuarios", "Retirar los equipos viejos"):
            page.get_by_label("Título de la tarea nueva").fill(title)
            page.keyboard.press("Enter")
            expect(page.locator(".task-table")).to_contain_text(title)
            expect(page.get_by_label("Título de la tarea nueva")).to_be_focused()
            expect(page.get_by_label("Título de la tarea nueva")).to_have_value("")


def test_folding_hides_the_subtasks_and_is_remembered(project, visitor):
    page = visitor("/list")
    child = page.locator(f"#tarea-{project.order}")
    toggle = page.locator(f"#tarea-{project.buying}").get_by_role("button", name="Subtareas de")

    expect(toggle).to_have_attribute("aria-expanded", "true")
    toggle.click()
    expect(child).to_be_hidden()
    expect(toggle).to_have_attribute("aria-expanded", "false")

    page.reload()
    expect(child).to_be_hidden()

    page.get_by_role("button", name="Plegar todo").click()
    expect(page.locator(f"#tarea-{project.network}")).to_be_hidden()
    page.get_by_role("button", name="Desplegar todo").click()
    expect(child).to_be_visible()

    # Con un filtro se ve lo que se buscó, aunque su tarea principal estuviera plegada.
    toggle.click()
    visit(page, f"{project.url}/list?q=orden")
    expect(child).to_be_visible()


# --- Tabla ------------------------------------------------------------------------------------


def test_the_table_changes_in_place_with_its_totals(app, project, visitor):
    page = visitor("/table")
    row = page.locator(f"#tarea-{project.order}")
    scroller = page.locator(".data-table")
    total = page.locator(".data-table__group--all")
    expect(total).to_contain_text("3.750.001,5")

    with stays(page):
        box = row.get_by_role("checkbox", name="Aprobada")
        expect(box).to_have_attribute("aria-checked", "true")
        box.click()
        expect(box).to_have_attribute("aria-checked", "false")
        expect(box).to_be_focused()
        # La tabla no vuelve a la primera columna.
        assert scroller.evaluate("node => node.scrollLeft") > 0

        page.get_by_role("button", name="Deshacer").click()
        expect(box).to_have_attribute("aria-checked", "true")

        row.get_by_role("link", name="Cambiar Costo").click()
        dialog = page.locator("dialog.confirm-modal")
        dialog.get_by_label("Costo").fill("mucho")
        dialog.get_by_role("button", name="Guardar").click()
        expect(dialog).to_contain_text("Escribe un número")
        dialog.get_by_label("Costo").fill("0,5")
        dialog.get_by_role("button", name="Guardar").click()
        expect(total).to_contain_text("2.500.001,5")


def test_the_first_column_of_the_table_stays_in_view(project, visitor):
    page = visitor("/table")
    title = page.locator(f"#tarea-{project.order} th")
    before = title.bounding_box()["x"]
    assert page.locator(".data-table").evaluate("node => node.scrollLeft") == 0
    page.locator(".data-table").evaluate("node => node.scrollTo(500, 0)")
    assert page.locator(".data-table").evaluate("node => node.scrollLeft") > 100
    assert abs(title.bounding_box()["x"] - before) < 2


def test_the_columns_and_the_order_go_in_the_address(project, visitor):
    page = visitor("/table?q=orden")
    page.locator("details.action-menu > summary").filter(has_text="Columnas").click()
    page.get_by_label("Prioridad", exact=True).check()
    page.get_by_role("button", name="Mostrar").click()
    expect(page.get_by_role("columnheader", name="Prioridad")).to_be_visible()
    page.get_by_role("columnheader", name="Tarea").get_by_role("link").click()
    expect(page.locator('th[aria-sort="ascending"]')).to_contain_text("Tarea")
    assert "q=orden" in page.url and "col=prioridad" in page.url and "orden=tarea" in page.url
    expect(page.locator(".task-table__row")).to_have_count(1)


# --- Tablero ----------------------------------------------------------------------------------


def test_dragging_a_card_changes_its_state(app, project, visitor):
    # Con el tablero entero a la vista: Playwright desplaza la página después de pulsar.
    page = visitor("/board", height=1400)
    card = page.locator(f"#tarea-{project.printer}")

    with stays(page):
        card.drag_to(column(page, "En revisión"))
        expect(page.locator(".wd-toast")).to_contain_text("pasó a «En revisión»")
        expect(column(page, "En revisión")).to_contain_text("Reemplazar la impresora")
        assert state_name(app, project.printer) == "En revisión"

        page.get_by_role("button", name="Deshacer").click()
        expect(column(page, "Por hacer")).to_contain_text("Reemplazar la impresora")

    # Lo que la bloqueaba sigue ahí.
    expect(card).to_contain_text("El proveedor no confirma la entrega")


def test_a_card_that_could_not_be_saved_goes_back(app, project, visitor):
    page = visitor("/board", height=1400)
    page.route("**/fields/status", lambda route: route.abort("aborted"))
    page.locator(f"#tarea-{project.printer}").drag_to(column(page, "En revisión"))

    expect(page.locator(".wd-toast")).to_contain_text("No hay conexión con WorkDesk")
    expect(column(page, "Por hacer")).to_contain_text("Reemplazar la impresora")
    assert state_name(app, project.printer) == "Por hacer"

    # Y se puede volver a intentar.
    page.unroute("**/fields/status")
    page.locator(f"#tarea-{project.printer}").drag_to(column(page, "En revisión"))
    expect(page.locator(".wd-toast")).to_contain_text("pasó a «En revisión»")


def test_the_keyboard_moves_a_card_and_the_limit_warns(app, project, visitor):
    page = visitor("/board")
    move = page.locator(f"#tarea-{project.printer}").get_by_role("link", name="Mover")

    # «En curso» ya tiene dos tareas y su límite es una.
    expect(column(page, "En curso")).to_contain_text("2 / 1")

    with stays(page):
        move.focus()
        page.keyboard.press("Enter")
        dialog = page.locator("dialog.confirm-modal")
        expect(dialog.get_by_role("button", name="Por hacer")).to_be_focused()
        page.keyboard.press("Tab")
        expect(dialog.get_by_role("button", name="En curso")).to_be_focused()
        page.keyboard.press("Enter")
        expect(page.locator(".toast-region")).to_contain_text("su límite es 1")
        expect(column(page, "En curso")).to_contain_text("3 / 1")
        # El foco sigue en la misma tarjeta, ya en su columna nueva.
        expect(move).to_be_focused()


def test_a_task_is_created_in_its_column(project, visitor):
    page = visitor("/board")
    target = column(page, "Pendiente")

    with stays(page):
        target.get_by_placeholder("Agregar tarea").fill("Pensar el plan de respaldo")
        page.keyboard.press("Enter")
        expect(target).to_contain_text("Pensar el plan de respaldo")

    # Una tarea nueva no nace hecha.
    expect(column(page, "Hecha").get_by_placeholder("Agregar tarea")).to_have_count(0)


# --- Panel lateral ----------------------------------------------------------------------------


def test_the_panel_opens_over_the_view_and_changes_both(project, visitor):
    page = visitor("/board")
    card = page.locator(f"#tarea-{project.network}")
    panel = page.locator(".task-panel")

    with stays(page):
        card.locator("[data-open-task]").click()
        expect(panel.locator("#task-panel-title")).to_be_focused()
        expect(panel).to_contain_text("Empezar por bodega.")
        expect(card).to_have_class(re.compile("is-open"))
        assert page.url.endswith(f"#tarea-{project.network}")

        # Marcar un paso no pierde el comentario a medio escribir.
        panel.get_by_role("textbox", name="Comentario").fill("Bodega lista")
        panel.get_by_role("checkbox", name="Puestos de bodega").click()
        expect(panel.get_by_role("checkbox", name="Puestos de bodega")).to_be_checked()
        expect(panel.get_by_role("checkbox", name="Puestos de bodega")).to_be_focused()
        expect(card).to_contain_text("2/2")
        expect(panel.get_by_role("textbox", name="Comentario")).to_have_value("Bodega lista")

        panel.get_by_role("button", name="Comentar").click()
        expect(panel.locator(".comment")).to_have_count(2)
        expect(panel.get_by_role("textbox", name="Comentario")).to_have_value("")

        panel.get_by_role("link", name="Cambiar el estado").click()
        page.locator("dialog.confirm-modal").get_by_role("button", name="En revisión").click()
        expect(panel.locator(".task-panel__facts")).to_contain_text("En revisión")
        expect(column(page, "En revisión")).to_contain_text("Revisar los puntos de red")

        # Abrir otra tarjeta cambia de tarea; Escape cierra y el foco vuelve a la suya.
        page.locator(f"#tarea-{project.printer} [data-open-task]").click()
        expect(panel).to_contain_text("El proveedor no confirma la entrega")
        page.keyboard.press("Escape")
        expect(panel).to_be_hidden()
        expect(page.locator(f"#tarea-{project.printer} [data-open-task]")).to_be_focused()
        assert "#" not in page.url


def test_the_address_opens_the_same_panel_again(project, visitor):
    page = visitor(f"/list?q=red#tarea-{project.network}")
    panel = page.locator(".task-panel")

    expect(panel).to_contain_text("Revisar los puntos de red")

    # Bloquear pasa por su confirmación y vuelve al panel.
    with stays(page):
        panel.get_by_role("link", name="Bloquear").click()
        dialog = page.locator("dialog.confirm-modal")
        dialog.get_by_label("Qué la bloquea").fill("Falta el switch")
        dialog.get_by_role("button", name="Bloquear").click()
        expect(panel).to_contain_text("Falta el switch")
        expect(page.locator(f"#tarea-{project.network}")).to_contain_text("Bloqueada")


def test_on_a_phone_the_panel_covers_the_view(project, visitor):
    page = visitor("/board", width=390)
    page.locator(f"#tarea-{project.network} [data-open-task]").click()
    panel = page.locator(".task-panel")
    expect(panel.locator("#task-panel-title")).to_be_visible()

    assert round(panel.bounding_box()["width"]) == 390
    assert page.locator(".app-content").evaluate("(element) => element.inert") is True

    panel.get_by_role("button", name="Cerrar panel").click()
    expect(panel).to_be_hidden()
    assert page.locator(".app-content").evaluate("(element) => element.inert") is False


# --- Sin JavaScript y sin sesión --------------------------------------------------------------


def test_without_javascript_everything_is_a_form_or_a_page(app, project, live_server, browser):
    context = browser.new_context(base_url=live_server.url, java_script_enabled=False)
    page = context.new_page()
    sign_in(page, ROLE_USERS["SUPERVISOR"], DEMO_PASSWORD)
    page.goto(f"{project.url}/board?q=impresora")

    page.locator(f"#tarea-{project.printer}").get_by_role("link", name="Mover").click()
    page.get_by_role("button", name="En revisión").click()
    # Vuelve a la vista, con su filtro.
    assert page.url.endswith("/board?q=impresora")
    expect(column(page, "En revisión")).to_contain_text("Reemplazar la impresora")
    page.get_by_role("button", name="Deshacer").click()
    expect(column(page, "Por hacer")).to_contain_text("Reemplazar la impresora")

    page.goto(f"{project.url}/list")
    page.get_by_label("Título de la tarea nueva").fill("Una sin JavaScript")
    page.keyboard.press("Enter")
    expect(page.locator(".task-table")).to_contain_text("Una sin JavaScript")
    page.get_by_role("link", name="Revisar los puntos de red").click()
    assert page.url.endswith(f"/tasks/{project.network}")


def test_when_the_session_ends_the_view_asks_to_sign_in(project, visitor):
    page = visitor("/list")
    page.context.clear_cookies()
    page.get_by_label("Título de la tarea nueva").fill("Una tarde")
    page.keyboard.press("Enter")
    page.wait_for_url("**/login**")
