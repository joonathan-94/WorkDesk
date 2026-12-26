"""El Gantt de un proyecto, sin navegador: la tabla con sus fechas y dependencias, que también es de
donde lee el dibujo (docs/06, RN-206). Lo que hace el JavaScript está en `test_browser_gantt.py`."""

import re
from datetime import date

import pytest

from src.workdesk.extensions import db
from src.workdesk.models import DependencyType, VistaGuardada
from src.workdesk.projects.service import set_archived
from src.workdesk.sla import work_calendar
from src.workdesk.tasks import service, views
from src.workdesk.tasks.dependency_changes import add_dependency
from src.workdesk.tasks.gantt import load_gantt
from src.workdesk.tasks.views import TaskFilters
from src.workdesk.worktime import WorkCalendar
from tests import group_helpers, project_helpers
from tests.project_helpers import new_project, who
from tests.task_helpers import load_project, load_task, milestone_type, move, new_task
from tests.test_pages_smoke import QueryCounter
from tests.ticket_helpers import login, plain_text, text

people = group_helpers.people
team = project_helpers.team

FI, II, FF, IF = (kind.value for kind in DependencyType)
# Un lunes, para que las cuentas de días laborales se sigan a mano.
TODAY = date(2026, 11, 9)


@pytest.fixture()
def project(app, team):
    """El número del proyecto de Diego (`tec`), con Valentina (`tec2`) como Miembro."""
    with app.app_context():
        return new_project(team, "tec", members=("tec2",)).public_id


def dated(team, project, title, start, end, **changes):
    """Con días de noviembre de 2026."""
    dates = {
        name: "" if value is None else f"2026-11-{value:02d}"
        for name, value in (("fecha_inicio", start), ("fecha_fin", end))
    }

    return new_task(team, project, title, **dates, **changes)


def wait_for(team, task, other, kind=FI, days="0"):
    """`task` espera a `other`."""
    add_dependency(task, other, kind, days, actor=who(team, "tec"))
    db.session.commit()


@pytest.fixture()
def plan(app, team, project):
    """Una fase con dos tareas encadenadas, un hito, una sin fechas y una que solo tiene inicio."""
    with app.app_context():
        found = load_project(project)
        phase = new_task(team, found, "Fase")
        survey = dated(team, found, "Medir", 2, 6, parent=phase, to=("tec2",))
        cables = dated(team, found, "Cablear", 6, 12, parent=phase)
        goal = dated(team, found, "Entrega", None, 13, tipo_id=milestone_type())
        new_task(team, found, "Pintar")
        dated(team, found, "Avisar", 10, None)
        wait_for(team, cables, survey)
        wait_for(team, goal, cables, FF, "1")


def rows(page) -> dict[str, dict[str, str]]:
    """Los `data-` de cada fila, por el título de su tarea."""
    found = {}

    for tag, body in re.findall(r"<tr\b([^>]*data-task=[^>]*)>(.*?)</tr>", page, re.DOTALL):
        title = re.search(r"data-title>([^<]+)<", body).group(1)
        found[title] = {
            name: value or "" for name, value in re.findall(r'data-([\w-]+)(?:="([^"]*)")?', tag)
        }

    return found


def chart_of(team, project):
    return load_gantt(
        load_project(project),
        TaskFilters(),
        user=who(team, "tec"),
        today=TODAY,
        editable=True,
    )


# --- Acceso -----------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("key", "status"),
    [("tec", 200), ("tec2", 200), ("admin", 200), ("sup", 404), ("req", 403)],
)
def test_who_opens_it(client, team, project, plan, key, status):
    login(client, team[key])

    assert client.get(f"/projects/{project}/gantt").status_code == status


def test_it_only_shows_so_it_offers_no_change(client, app, team, project, plan):
    login(client, team["tec"])
    page = text(client.get(f"/projects/{project}/gantt"))

    assert "/fields/" not in page and 'name="titulo"' not in page
    assert 'aria-current="page"' in page.split("bar-chart-steps")[0].rsplit("<a", 1)[1]

    with app.app_context():
        set_archived(load_project(project), True, actor=who(team, "tec"))
        db.session.commit()

    assert client.get(f"/projects/{project}/gantt").status_code == 200


# --- Las filas --------------------------------------------------------------------------------


def test_each_row_carries_what_the_chart_draws(client, team, project, plan):
    login(client, team["tec"])
    found = rows(text(client.get(f"/projects/{project}/gantt")))

    assert list(found) == ["Fase", "Medir", "Cablear", "Entrega", "Pintar", "Avisar"]
    assert [row["kind"] for row in found.values()] == [
        "grupo", "tarea", "tarea", "hito", "tarea", "tarea",
    ]
    # La fase toma las fechas de sus subtareas.
    assert (found["Fase"]["start"], found["Fase"]["end"]) == ("2026-11-02", "2026-11-12")
    assert found["Medir"]["parent"] == found["Fase"]["task"]
    # Un hito es su día de término y no tiene avance.
    assert found["Entrega"]["start"] == found["Entrega"]["end"] == "2026-11-13"
    assert "percent" not in found["Entrega"]
    # Sin fechas no hay barra; con una sola, la barra lo dice.
    assert "start" not in found["Pintar"]
    assert found["Avisar"]["start"] == found["Avisar"]["end"] == "2026-11-10"
    assert "one-date" in found["Avisar"] and "one-date" not in found["Medir"]


def test_without_javascript_it_is_a_table_with_dates_and_dependencies(client, team, project, plan):
    login(client, team["tec"])
    page = plain_text(client.get(f"/projects/{project}/gantt"))

    assert "02-11-2026 a 06-11-2026" in page and "Sin fecha" in page
    assert "Empieza cuando termina T-2 Medir" in page
    assert "Termina junto con T-3 Cablear, 1 día después" in page
    # Lo que no se cumple se dice con palabras, no solo con un color.
    assert "Empieza el 06-11-2026 y debería ser el 09-11-2026 o después." in page


def test_days_are_working_days_and_late_is_only_for_what_is_not_done(
    app, team, project, plan, monkeypatch
):
    with app.test_request_context():
        found = {row.task.titulo: row for row in chart_of(team, project).rows}

        assert found["Fase"].days == 9
        assert (found["Medir"].days, found["Cablear"].days) == (5, 5)
        assert found["Entrega"].days is None and found["Avisar"].days is None
        assert [title for title, row in found.items() if row.late] == ["Medir"]

        move(team, load_task(found["Medir"].task.public_id))
        # Terminada no está atrasada, aunque su día haya pasado.
        assert not any(row.late for row in chart_of(team, project).rows)

    # El sábado se trabaja y el miércoles es feriado.
    monkeypatch.setattr(
        work_calendar,
        "DEMO_CALENDAR",
        WorkCalendar(dias=(0, 1, 2, 3, 4, 5), feriados=(date(2026, 11, 4),)),
    )

    with app.test_request_context():
        chart = chart_of(team, project)
        found = {row.task.titulo: row.days for row in chart.rows}

        assert (chart.weekdays, chart.holidays) == ([0, 1, 2, 3, 4, 5], [date(2026, 11, 4)])
        assert (found["Medir"], found["Cablear"]) == (4, 6)


def test_a_blocked_task_and_its_reason(client, app, team, project, plan):
    with app.app_context():
        service.block_task(load_task(3), "Falta el permiso", actor=who(team, "tec"))
        db.session.commit()

    login(client, team["tec"])
    page = text(client.get(f"/projects/{project}/gantt"))

    assert [title for title, row in rows(page).items() if "blocked" in row] == ["Cablear"]
    assert 'title="Falta el permiso"' in page


# --- Filtros, cuántas y vistas guardadas ------------------------------------------------------


def test_the_filters_are_the_ones_of_the_list(client, team, project, plan):
    login(client, team["tec"])
    url = f"/projects/{project}/gantt"

    assert list(rows(text(client.get(f"{url}?q=cablear")))) == ["Fase", "Cablear"]
    # La que va antes no está a la vista: sin flecha, pero se sigue diciendo.
    assert "T-2 Medir" in plain_text(client.get(f"{url}?q=cablear"))
    assert "Ninguna tarea coincide" in text(client.get(f"{url}?q=nada"))
    assert "no hay barras que dibujar" in text(client.get(f"{url}?q=pintar"))
    assert "no hay barras que dibujar" not in text(client.get(url))


def test_a_project_without_tasks_explains_what_will_be_here(client, team, project):
    login(client, team["tec"])

    assert "se verán como barras" in text(client.get(f"/projects/{project}/gantt"))


def test_a_long_project_shows_the_first_ones_and_offers_the_rest(
    client, team, project, plan, monkeypatch
):
    monkeypatch.setattr(views, "LIST_SHOWN", 2)
    login(client, team["tec"])
    url = f"/projects/{project}/gantt"
    page = client.get(url)

    assert list(rows(text(page))) == ["Fase", "Medir"]
    assert "Se muestran las primeras 2 de 6 tareas." in plain_text(page)
    assert len(rows(text(client.get(f"{url}?todas=1")))) == 6


def test_it_can_be_saved_as_a_view(client, app, team, project, plan):
    login(client, team["tec"])
    here = f"/projects/{project}/gantt?q=medir&estado=sin-terminar&carriles=tarea"
    response = client.post(
        f"/projects/{project}/views/new", data={"volver": here, "nombre": "Mi cronograma"}
    )

    with app.app_context():
        view = db.session.scalar(db.select(VistaGuardada))

        assert (view.vista, view.parametros) == (
            "gantt",
            {"q": ["medir"], "estado": ["sin-terminar"]},
        )

    assert f"/projects/{project}/gantt?" in response.location
    page = text(client.get(response.location))
    assert "Mi cronograma" in page and list(rows(page)) == ["Fase", "Medir"]


def test_a_change_comes_back_to_the_chart(client, team, project, plan):
    login(client, team["tec"])
    here = f"/projects/{project}/gantt?q=medir"
    response = client.post("/tasks/2/follow", data={"valor": "si", "volver": f"{here}#tarea-2"})

    assert response.location == f"{here}#tarea-2"


def test_more_tasks_and_dependencies_do_not_mean_more_queries(client, app, team, project, plan):
    login(client, team["tec"])
    url = f"/projects/{project}/gantt"
    client.get(url)

    def count() -> int:
        with app.app_context(), QueryCounter() as counter:
            assert client.get(url).status_code == 200

        return counter.count

    before = count()

    with app.app_context():
        found = load_project(project)
        previous = load_task(3)

        for number in range(8):
            task = dated(team, found, f"Tramo {number}", 16, 17 + number, to=("tec",))
            wait_for(team, task, previous, II)
            previous = task

    assert count() == before
