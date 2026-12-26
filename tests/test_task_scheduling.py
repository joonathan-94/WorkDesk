"""Mover una tarea y lo que espera por ella: la vista previa, aplicarla, deshacerla y las fechas
fijas (docs/06, RN-204 y RN-205). Las cuentas están en `test_schedule.py`."""

import re
from datetime import date
from html import unescape

import pytest

from src.workdesk.extensions import db
from src.workdesk.models import DependencyType, ProjectEvent, TaskCategory
from src.workdesk.projects.history import describe
from src.workdesk.projects.service import set_archived
from src.workdesk.sla import work_calendar
from src.workdesk.tasks.dependencies import list_dependencies
from src.workdesk.tasks.dependency_changes import add_dependency
from src.workdesk.tasks.gantt import load_gantt
from src.workdesk.tasks.views import TaskFilters
from src.workdesk.tasks.workdays import Workdays
from src.workdesk.worktime import WorkCalendar
from tests import group_helpers, project_helpers
from tests.project_helpers import new_project, who
from tests.task_helpers import (
    events,
    load_project,
    load_task,
    milestone_type,
    move,
    new_task,
    update,
)
from tests.test_pages_smoke import QueryCounter
from tests.test_tasks_screens import switch
from tests.ticket_helpers import login, text

people = group_helpers.people
team = project_helpers.team

FI, II, FF, IF = (kind.value for kind in DependencyType)


@pytest.fixture(autouse=True)
def calendar(monkeypatch):
    """De lunes a viernes y sin feriados: noviembre de 2026 empieza un domingo."""
    monkeypatch.setattr(work_calendar, "DEMO_CALENDAR", WorkCalendar())


def iso(day) -> str:
    return "" if day is None else f"2026-11-{day:02d}"


def dated(team, project, title, start, end, **changes):
    return new_task(
        team, project, title, fecha_inicio=iso(start), fecha_fin=iso(end), **changes
    )


def wait_for(team, task, other, kind=FI, days="0"):
    """`task` espera a `other`."""
    dependency = add_dependency(task, other, kind, days, actor=who(team, "tec"))
    db.session.commit()

    return dependency


class Plan:
    """El proyecto de Diego (`tec`), con Valentina (`tec2`) como Miembro.

    Pedir (2 al 3) → Instalar (4 al 5) → Probar (6). Instalar está dentro de una fase, y Pintar (2 al
    3) va por su cuenta. Los atributos son los números de sus tareas.
    """

    def __init__(self, team):
        project = new_project(team, "tec", members=("tec2",))
        phase = new_task(team, project, "Fase")
        order = dated(team, project, "Pedir", 2, 3, to=("tec2",))
        install = dated(team, project, "Instalar", 4, 5, parent=phase)
        test = dated(team, project, "Probar", 6, 6)
        paint = dated(team, project, "Pintar", 2, 3)
        wait_for(team, install, order)
        wait_for(team, test, install)
        self.project = project.public_id
        self.phase, self.order, self.install, self.test, self.paint = (
            task.public_id for task in (phase, order, install, test, paint)
        )


@pytest.fixture()
def plan(app, team):
    with app.app_context():
        return Plan(team)


@pytest.fixture()
def state(app):
    """Los días y la versión de una tarea, leídos de la base."""

    def read(number):
        with app.app_context():
            task = load_task(number)

            return tuple(
                None if day is None else day.day for day in (task.fecha_inicio, task.fecha_fin)
            )

    return read


def seen(page) -> str:
    """Lo que se lee en esa página, sin etiquetas."""
    return " ".join(unescape(re.sub(r"<[^>]+>", " ", page)).split())


def version_of(client, number) -> int:
    with client.application.app_context():
        return load_task(number).version


def set_dates(client, number, start, end, *, version=None, **data):
    """Envía el formulario pequeño de las fechas, como al pulsar «Guardar»."""
    return client.post(
        f"/tasks/{number}/fields/dates",
        data={
            "fecha_inicio": iso(start),
            "fecha_fin": iso(end),
            "version": version or version_of(client, number),
            **data,
        },
        follow_redirects=True,
    )


def press(client, page, button="Aplicar"):
    """Pulsa un botón del formulario de la página, con todo lo que lleva dentro."""
    form = next(f for f in re.findall(r"<form.*?</form>", page, re.DOTALL) if f">{button}<" in f)
    fields = [
        (unescape(name), unescape(value))
        for name, value in re.findall(r'<input type="hidden" name="([^"]+)" value="([^"]*)"', form)
    ]
    name = re.search(rf'<button[^>]*name="([^"]+)" value="([^"]*)"[^>]*>{button}<', form)
    data = {}

    for key, value in [*fields, *([name.groups()] if name else [])]:
        data.setdefault(key, []).append(value)

    action = unescape(re.search(r'action="([^"]+)"', form).group(1))

    return text(client.post(action, data=data, follow_redirects=True))


# --- La vista previa ----------------------------------------------------------------------------


def test_nothing_changes_until_it_is_confirmed(client, team, plan, state):
    login(client, team["tec"])
    page = text(set_dates(client, plan.order, 3, 5))
    told = seen(page)

    assert "También se mueven 2 tareas" in told
    assert re.search(r"Instalar 04-11-2026 a 05-11-2026 pasa a 06-11-2026 a 09-11-2026 \+2 días", told)
    assert re.search(r"Probar 06-11-2026 pasa a 10-11-2026 \+2 días", told)
    assert "El proyecto termina el 10-11-2026 , antes el 06-11-2026." in told
    assert "Pintar" not in told
    assert (state(plan.order), state(plan.install), state(plan.test)) == ((2, 3), (4, 5), (6, 6))


def test_applying_moves_everything_and_the_phase_too(client, app, team, plan, state):
    login(client, team["tec"])
    page = press(client, text(set_dates(client, plan.order, 3, 5)))

    assert "Se movieron 2 tareas más." in page
    assert (state(plan.order), state(plan.install), state(plan.test)) == ((3, 5), (6, 9), (10, 10))
    assert state(plan.phase) == (6, 9)
    assert state(plan.paint) == (2, 3)

    with app.app_context():
        entry = next(e for e in events()[::-1] if e.tarea_id == load_task(plan.test).id)

        assert entry.tipo_evento == ProjectEvent.TAREA_MODIFICADA
        assert f"Se movió con: T-{plan.order} Pedir" in describe(entry)


def test_everything_is_undone_at_once(client, team, plan, state):
    login(client, team["tec"])
    page = press(client, press(client, text(set_dates(client, plan.order, 3, 5))), "Deshacer")

    assert f"Se deshizo el cambio de T-{plan.order}." in page
    assert (state(plan.order), state(plan.install), state(plan.test)) == ((2, 3), (4, 5), (6, 6))
    assert state(plan.phase) == (4, 5)


def test_it_is_not_undone_if_someone_touched_one_of_them(client, app, team, plan, state):
    login(client, team["tec"])
    page = press(client, text(set_dates(client, plan.order, 3, 5)))

    with app.app_context():
        update(team, load_task(plan.test), titulo="Probar todo")

    page = press(client, page, "Deshacer")

    assert f"T-{plan.test} cambió después" in page
    # Todo o nada: ni siquiera la primera vuelve.
    assert (state(plan.order), state(plan.install)) == ((3, 5), (6, 9))


def test_moving_it_without_consequences_asks_nothing(client, team, plan, state):
    login(client, team["tec"])

    assert f"T-{plan.order} cambió de fecha.<" in text(set_dates(client, plan.order, 2, 2))
    assert (state(plan.order), state(plan.install)) == ((2, 2), (4, 5))


def test_other_data_never_moves_anything(client, app, team, plan):
    """Aunque una dependencia ya no se cumpla: solo mover fechas programa."""
    with app.app_context():
        update(team, load_task(plan.order), fecha_fin=iso(9))

    login(client, team["tec"])
    page = text(set_dates(client, plan.order, 2, 9, fecha_fija="y"))

    assert "quedó con fecha fija" in page


# --- Si algo cambió mientras tanto --------------------------------------------------------------


def test_if_the_result_is_no_longer_the_same_it_is_shown_again(client, app, team, plan, state):
    login(client, team["tec"])
    page = text(set_dates(client, plan.order, 3, 5))

    with app.app_context():
        update(team, load_task(plan.test), fecha_inicio=iso(6), fecha_fin=iso(9))

    again = press(client, page)

    assert "Alguien cambió el proyecto mientras mirabas" in again
    assert state(plan.order) == (2, 3)

    press(client, again)
    assert (state(plan.order), state(plan.test)) == ((3, 5), (10, 11))


def test_if_nothing_moves_any_more_it_is_also_shown(client, app, team, plan, state):
    login(client, team["tec"])
    page = text(set_dates(client, plan.order, 3, 5))

    with app.app_context():
        update(team, load_task(plan.install), fecha_inicio=iso(20), fecha_fin=iso(20))

    again = press(client, page)

    assert "Ya no se mueve ninguna otra tarea" in again
    press(client, again)
    assert (state(plan.order), state(plan.install)) == ((3, 5), (20, 20))


def test_if_someone_changed_the_task_itself_nothing_is_saved(client, app, team, plan, state):
    login(client, team["tec"])
    page = text(set_dates(client, plan.order, 3, 5))

    with app.app_context():
        update(team, load_task(plan.order), titulo="Pedir todo")

    assert "Otra persona cambió esta tarea" in press(client, page)
    assert state(plan.order) == (2, 3)


def test_a_made_up_confirmation_does_not_skip_the_preview(client, team, plan, state):
    login(client, team["tec"])

    assert "También se mueven 2 tareas" in text(set_dates(client, plan.order, 3, 5, mover="x" * 32))
    assert state(plan.order) == (2, 3)


# --- Quién puede --------------------------------------------------------------------------------


def test_a_member_is_told_who_can_apply_it(client, team, plan, state):
    """La primera es de Valentina; las que se mueven, no."""
    login(client, team["tec2"])
    page = text(set_dates(client, plan.order, 3, 5))

    assert "Pídeselo a Diego Soto." in seen(page)
    assert page.count("No la puedes editar") == 2
    assert ">Aplicar<" not in page

    # Tampoco con la confirmación de quien sí puede.
    switch(client, team["tec"])
    token = re.search(r'name="mover" value="(\w+)"', text(set_dates(client, plan.order, 3, 5)))
    switch(client, team["tec2"])

    assert ">Aplicar<" not in text(set_dates(client, plan.order, 3, 5, mover=token.group(1)))
    assert state(plan.order) == (2, 3)


def test_a_member_moves_a_chain_of_their_own(client, app, team, plan, state):
    with app.app_context():
        for number in (plan.install, plan.test):
            update(team, load_task(number), to=("tec2",))

    login(client, team["tec2"])
    press(client, text(set_dates(client, plan.order, 3, 5)))

    assert (state(plan.install), state(plan.test)) == ((6, 9), (10, 10))


def test_who_lost_the_permission_cannot_undo(client, app, team, plan, state):
    with app.app_context():
        for number in (plan.install, plan.test):
            update(team, load_task(number), to=("tec2",))

    login(client, team["tec2"])
    page = press(client, text(set_dates(client, plan.order, 3, 5)))

    with app.app_context():
        # Sin subir la versión de las tareas que se movieron.
        found = load_task(plan.test)
        version = found.version
        update(team, found, to=())
        found.version = version
        db.session.commit()

    assert f"Ya no puedes editar T-{plan.test}" in press(client, page, "Deshacer")
    assert state(plan.order) == (3, 5)


def test_a_read_only_project_moves_nothing(client, app, team, plan, state):
    login(client, team["tec"])
    page = text(set_dates(client, plan.order, 3, 5))

    with app.app_context():
        set_archived(load_project(plan.project), True, actor=who(team, "admin"))
        db.session.commit()

    press(client, page)
    assert state(plan.order) == (2, 3)


# --- Lo que no se mueve solo --------------------------------------------------------------------


def test_a_fixed_date_stays_and_is_warned(client, app, team, plan, state):
    with app.app_context():
        update(team, load_task(plan.install), fecha_fija="y")

    login(client, team["tec"])
    page = seen(text(set_dates(client, plan.order, 3, 5)))

    # No hay nada que confirmar: solo cambia la suya, y se avisa.
    assert (
        f"T-{plan.install} Instalar tiene fecha fija y no se mueve: debería empezar el "
        "06-11-2026 o después." in page
    )
    assert (state(plan.order), state(plan.install), state(plan.test)) == ((3, 5), (4, 5), (6, 6))


def test_one_in_progress_stays_and_is_warned(client, app, team, plan, state):
    with app.app_context():
        order, paint = load_task(plan.order), load_task(plan.paint)
        wait_for(team, paint, order, FF)
        move(team, paint, TaskCategory.EN_CURSO)

    login(client, team["tec"])
    page = text(set_dates(client, plan.order, 3, 5))

    assert "Pintar ya está en curso y no se mueve: debería terminar el 05-11-2026" in page
    press(client, page)
    assert (state(plan.order), state(plan.paint)) == ((3, 5), (2, 3))


def test_moving_it_before_what_it_waits_for_only_warns(client, team, plan, state):
    login(client, team["tec"])
    page = text(set_dates(client, plan.test, 5, 5))

    assert (
        "queda antes de lo que permiten sus dependencias: debería empezar el 06-11-2026" in page
    )
    assert state(plan.test) == (5, 5)


def test_fixing_and_releasing_the_dates(client, app, team, plan):
    login(client, team["tec"])
    page = text(set_dates(client, plan.order, 2, 3, fecha_fija="y"))

    assert f"T-{plan.order} quedó con fecha fija." in page
    assert "Fecha fija Sí" in seen(text(client.get(f"/tasks/{plan.order}")))
    assert re.search(r'name="fecha_fija"[^>]*checked', text(client.get(f"/tasks/{plan.order}/edit")))

    with app.app_context():
        assert "Fecha fija: No → Sí" in describe(events()[-1])

    press(client, page, "Deshacer")
    assert "Fecha fija No" in seen(text(client.get(f"/tasks/{plan.order}")))


def test_without_dates_there_is_nothing_to_fix(app, team, plan):
    with app.app_context():
        task = load_task(plan.order)
        update(team, task, fecha_inicio="", fecha_fin="", fecha_fija="y")

        assert task.fecha_fija is False


# --- Desde el formulario completo ----------------------------------------------------------------


def edit_form(client, number, **changes):
    """Lo que envía «Editar tarea» sin tocar nada más que `changes`."""
    page = text(client.get(f"/tasks/{number}/edit"))
    version = re.search(r'name="version" value="(\d+)"', page).group(1)
    checked = re.findall(r'<input[^>]*name="responsables"[^>]*>', page)
    people = [
        re.search(r'value="(\d+)"', each).group(1) for each in checked if " checked" in each
    ]

    return client.post(
        f"/tasks/{number}/edit",
        data={"titulo": "Pedir", "version": version, "responsables": people, **changes},
        follow_redirects=True,
    )


def test_the_whole_form_shows_the_same_preview_and_keeps_what_was_written(
    client, app, team, plan, state
):
    login(client, team["tec"])
    written = {
        "titulo": 'Pedir "los" equipos', "descripcion": "Primera línea\r\nSegunda <b>",
        "fecha_inicio": iso(3), "fecha_fin": iso(5),
    }
    page = edit_form(client, plan.order, **written).get_data(as_text=True)

    assert "También se mueven 2 tareas" in page
    # «Seguir editando» vuelve al formulario sin perder nada.
    form = press(client, page, "Seguir editando")
    assert "Pedir &#34;los&#34; equipos" in form and "Segunda &lt;b&gt;" in form
    assert state(plan.order) == (2, 3)

    page = press(client, page)

    with app.app_context():
        task = load_task(plan.order)
        assert task.titulo == 'Pedir "los" equipos'
        assert task.descripcion == "Primera línea\nSegunda <b>"
        assert [a.usuario_id for a in task.responsables_vigentes] == [team["tec2"]["id"]]

    assert state(plan.test) == (10, 10)

    # Deshacer devuelve las fechas de todas; el título nuevo se queda.
    press(client, page, "Deshacer")
    assert (state(plan.order), state(plan.install), state(plan.test)) == ((2, 3), (4, 5), (6, 6))

    with app.app_context():
        assert load_task(plan.order).titulo == 'Pedir "los" equipos'


# --- Con una dependencia -------------------------------------------------------------------------


def depend(client, number, other, kind=FI, days="0", **data):
    return text(
        client.post(
            f"/tasks/{number}/dependencies/add",
            data={"tipo": kind, "otra": f"T-{other}", "dias": days, **data},
            follow_redirects=True,
        )
    )


def test_adding_one_moves_the_task_and_what_follows(client, app, team, plan, state):
    login(client, team["tec"])
    page = depend(client, plan.order, plan.paint)

    assert "Se mueven 3 tareas" in seen(page)
    assert state(plan.order) == (2, 3)

    with app.app_context():
        assert list_dependencies(load_task(plan.paint), Workdays()) == ([], [])

    page = press(client, page)

    assert f"T-{plan.order} ahora depende de T-{plan.paint}. Se movieron 3 tareas." in page
    assert (state(plan.order), state(plan.install), state(plan.test)) == ((4, 5), (6, 9), (10, 10))

    # Al deshacer, se quita la dependencia y todo vuelve a su lugar.
    press(client, page, "Deshacer")
    assert (state(plan.order), state(plan.install), state(plan.test)) == ((2, 3), (4, 5), (6, 6))

    with app.app_context():
        assert list_dependencies(load_task(plan.paint), Workdays()) == ([], [])


def test_adding_one_that_is_already_met_asks_nothing(client, team, plan, state):
    login(client, team["tec"])

    assert f"T-{plan.test} ahora depende de T-{plan.paint}.<" in depend(
        client, plan.test, plan.paint
    )
    assert state(plan.test) == (6, 6)


def test_adding_one_to_a_fixed_task_warns(client, app, team, plan, state):
    with app.app_context():
        update(team, load_task(plan.order), fecha_fija="y")

    login(client, team["tec"])
    page = depend(client, plan.order, plan.paint)

    assert "tiene fecha fija y no se mueve: debería empezar el 04-11-2026" in page
    assert state(plan.order) == (2, 3)


def test_changing_the_days_of_one_moves_and_undoes_it(client, app, team, plan, state):
    with app.app_context():
        (row,), _after = list_dependencies(load_task(plan.test), Workdays())
        url = f"/tasks/{plan.test}/dependencies/{row.dependency.id}/edit"

    login(client, team["tec"])
    page = text(client.post(url, data={"tipo": FI, "dias": "3"}, follow_redirects=True))

    assert "Se mueve 1 tarea" in seen(page)
    page = press(client, page)
    assert "La dependencia se actualizó. Se movió 1 tarea." in page
    assert state(plan.test) == (11, 11)

    press(client, page, "Deshacer")
    assert state(plan.test) == (6, 6)

    with app.app_context():
        (row,), _after = list_dependencies(load_task(plan.test), Workdays())
        assert row.phrase == "Empieza cuando termina"


# --- La holgura en las pantallas -----------------------------------------------------------------


def test_the_task_page_tells_its_slack(client, app, team, plan):
    login(client, team["tec2"])
    critical = seen(text(client.get(f"/tasks/{plan.install}")))
    loose = seen(text(client.get(f"/tasks/{plan.paint}")))
    phase = seen(text(client.get(f"/tasks/{plan.phase}")))

    assert "Holgura Ruta crítica" in critical
    assert "Si esta tarea se atrasa, se atrasa el término del proyecto." in critical
    assert "Holgura 3 días laborales" in loose
    assert "Holgura" not in phase and "Fecha fija" not in phase


def test_the_panel_tells_it_too(client, team, plan):
    login(client, team["tec"])
    page = client.get(f"/tasks/{plan.paint}/panel", headers={"X-WorkDesk-Fetch": "1"})

    assert "Holgura 3 días laborales" in seen(text(page))


def test_the_gantt_table_tells_the_slack_and_the_critical_path(client, app, team, plan):
    with app.test_request_context():
        update(team, load_task(plan.paint), fecha_fija="y")
        chart = load_gantt(
            load_project(plan.project), TaskFilters(), user=who(team, "tec"),
            today=date(2026, 11, 2), editable=True,
        )
        slack = {row.task.titulo: row.slack for row in chart.rows}

        assert slack == {"Fase": None, "Pedir": 0, "Instalar": 0, "Probar": 0, "Pintar": 3}
        assert (chart.critical_count, len(chart.critical_links), chart.end.day) == (3, 2, 6)
        assert [row.task.titulo for row in chart.rows if row.fixed] == ["Pintar"]

    login(client, team["tec"])
    page = text(client.get(f"/projects/{plan.project}/gantt"))

    assert page.count("<td class=\"gantt__slack\" data-slack>Ruta crítica</td>") == 3
    assert "<td class=\"gantt__slack\" data-slack>3 días</td>" in page
    assert "Estas 3 tareas no pueden atrasarse" in seen(page)


def test_the_filters_do_not_change_the_critical_path(client, app, team, plan):
    login(client, team["tec"])
    page = seen(text(client.get(f"/projects/{plan.project}/gantt?q=Probar")))

    assert "Esta tarea no puede atrasarse" in page


# --- Muchas tareas -------------------------------------------------------------------------------


def test_moving_many_costs_the_same_queries(app, client, team, plan, state):
    """Las consultas no crecen con lo que se mueve."""

    def queries():
        with app.app_context(), QueryCounter() as counter:
            assert "También se mueve" in text(set_dates(client, plan.order, 3, 5))

        return counter.count

    login(client, team["tec"])
    before = queries()

    with app.app_context():
        order = load_task(plan.order)

        for number in range(12):
            wait_for(team, dated(team, order.proyecto, f"Otra {number}", 4, 4), order)

    assert queries() <= before + 2


def test_what_moves_past_the_last_year_is_refused(client, app, team, plan, state):
    with app.app_context():
        far = load_task(plan.test)
        update(team, far, fecha_inicio="2100-12-30", fecha_fin="2100-12-31")
        update(team, load_task(plan.install), fecha_inicio="2100-12-28", fecha_fin="2100-12-29")

    login(client, team["tec"])
    page = client.post(
        f"/tasks/{plan.order}/fields/dates",
        data={
            "fecha_inicio": "2100-12-28", "fecha_fin": "2100-12-31",
            "version": version_of(client, plan.order),
        },
        follow_redirects=True,
    )

    assert "pasarían del año 2100" in text(page)
    assert state(plan.order) == (2, 3)


def test_a_milestone_moves_with_what_it_waits_for(client, app, team, plan, state):
    with app.app_context():
        test = load_task(plan.test)
        goal = dated(team, test.proyecto, "Entrega", None, 6, tipo_id=milestone_type())
        wait_for(team, goal, test, FF)
        goal = goal.public_id

    login(client, team["tec"])
    press(client, text(set_dates(client, plan.order, 3, 5)))

    assert state(goal) == (None, 10)
