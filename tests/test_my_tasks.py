"""«Mis tareas» y lo próximo en la portada de Proyectos (docs/06, RN-197)."""

import re
from datetime import timedelta

import pytest

from src.workdesk.formatting import local_day
from src.workdesk.models import StateAction, TaskCategory
from src.workdesk.projects.service import set_archived
from src.workdesk.sla.periods import current_time
from src.workdesk.tasks import mine
from src.workdesk.tasks.queries import upcoming_milestones
from tests import group_helpers, project_helpers
from tests.project_helpers import new_project, who
from tests.resolution_helpers import act, close_reason
from tests.task_helpers import load_task, milestone_type, move, new_task
from tests.test_pages_smoke import QueryCounter
from tests.test_tasks_screens import send, switch
from tests.test_ticket_tasks import add, finish
from tests.ticket_helpers import login, make_ticket, plain_text, text

people = group_helpers.people
team = project_helpers.team


@pytest.fixture()
def number(app, team, catalog):
    return make_ticket(app, catalog, team["req"]["id"], title="Sin red en caja")


def day(offset: int) -> str:
    return str(local_day(current_time()) + timedelta(days=offset))


def titles(tasks) -> list[str]:
    return [task.titulo for task in tasks]


def test_the_sections_put_together_projects_and_tickets(app, team, number):
    with app.app_context():
        project = new_project(team, "tec", members=("tec2",))

        for title, offset in (("Tarde", -3), ("Semana", 7), ("Lejos", 8), ("Hoy", 0)):
            new_task(team, project, title, to=("tec",), fecha_fin=day(offset))

        new_task(team, project, "Sin fecha", to=("tec",))
        new_task(team, project, "De otra persona", to=("tec2",))
        add(team, number, "Del ticket", to="tec", due=day(-1))

        user = who(team, "tec")
        found = mine.sections(mine.pending_tasks(user), local_day(current_time()))

        assert [(section.label, titles(section.tasks)) for section in found] == [
            ("Vencidas", ["Tarde", "Del ticket"]),
            ("Hoy", ["Hoy"]),
            ("Próximos 7 días", ["Semana"]),
            ("Más adelante", ["Lejos", "Sin fecha"]),
        ]
        assert mine.totals(user) == mine.Totals(pending=6, projects=5, tickets=1)
        assert titles(mine.pending_tasks(user, mine.TICKETS)) == ["Del ticket"]
        assert len(mine.pending_tasks(user, mine.PROJECTS)) == 5
        assert len(mine.pending_tasks(user, count=2)) == 2


def test_only_what_is_still_to_be_done(app, team, number, catalog):
    closed = make_ticket(app, catalog, team["req"]["id"])

    with app.app_context():
        project = new_project(team, "tec")
        archived = new_project(team, "tec", nombre="Archivado")
        user = who(team, "tec")
        done = new_task(team, project, "Hecha", to=("tec",))
        cancelled = new_task(team, project, "Cancelada", to=("tec",))
        new_task(team, archived, "Archivada", to=("tec",))
        of_ticket = add(team, number, "Hecha en el ticket", to="tec")
        add(team, closed, "De un ticket cancelado", to="tec")
        assert mine.totals(user).pending == 5

        move(team, done)
        move(team, cancelled, TaskCategory.CANCELADA)
        set_archived(archived, True, actor=user)
        finish(team, number, of_ticket)
        act(
            closed,
            team["tec"]["id"],
            StateAction.CIERRE_DIRECTO,
            close_reason_id=close_reason("CANCELACION").id,
        )

        assert mine.pending_tasks(user) == []
        assert mine.totals(user).pending == 0
        # Lo cancelado no cuenta como hecho.
        assert titles(mine.done_tasks(user)) == ["Hecha en el ticket", "Hecha"]


def test_the_finish_state_is_the_first_of_each_project(app, team):
    with app.app_context():
        project = new_project(team, "tec")
        task = new_task(team, project, to=("tec",))
        expected = next(s for s in project.estados_tarea if s.categoria == TaskCategory.HECHA)

        assert mine.finish_states([task]) == {project.id: expected.id}
        assert mine.finish_states([]) == {}


def forms_of(html: str) -> dict[str, tuple[str, str]]:
    """Lo que envía la casilla de cada tarea: su dirección y su valor, por número."""
    found = re.findall(
        r'<form method="post" action="([^"]+)">(?:(?!</form>).)*?name="valor" value="(\w+)"'
        r'(?:(?!</form>).)*?aria-label="Marcar (T-\d+) como hecha"',
        html,
        re.DOTALL,
    )

    return {code: (action, value) for action, value, code in found}


def test_finishing_from_the_page_comes_back_to_it(app, client, team, number):
    with app.app_context():
        project = new_project(team, "tec")
        in_project = new_task(team, project, "Del proyecto", to=("tec",)).public_id
        in_ticket = add(team, number, "Del ticket", to="tec").public_id

    login(client, team["tec"])
    page = client.get("/my-tasks?ver=proyectos").get_data(as_text=True)
    assert "Del ticket" not in page
    forms = forms_of(client.get("/my-tasks").get_data(as_text=True))
    assert set(forms) == {f"T-{in_project}", f"T-{in_ticket}"}

    action, value = forms[f"T-{in_project}"]
    response = send(client, action, follow=False, valor=value, volver="/my-tasks?ver=proyectos")
    assert response.location == "/my-tasks?ver=proyectos"
    page = text(client.get(response.location))
    assert f"T-{in_project} pasó a" in page and "Deshacer" in page

    version = re.search(r'name="version" value="(\d+)"', page).group(1)
    page = send(client, f"/tasks/{in_project}/undo", version=version, volver="/my-tasks")
    assert f"Se deshizo el cambio de T-{in_project}." in text(page)
    assert "Mis tareas" in plain_text(page)

    action, value = forms[f"T-{in_ticket}"]
    page = send(client, action, valor=value, volver="/my-tasks")
    assert f"T-{in_ticket} quedó hecha." in text(page)
    assert "Del ticket" not in text(page)
    assert "Del ticket" in text(client.get("/my-tasks?ver=hechas"))


def test_no_action_goes_back_to_another_site(app, client, team, number):
    with app.app_context():
        own = add(team, number, to="tec").public_id

    login(client, team["tec"])

    for bad in ("https://malo.example/my-tasks", "//malo.example/my-tasks", "/admin", "/my-tasks/x"):
        response = send(
            client, f"/tickets/{number}/tasks/{own}/done", follow=False, valor="si", volver=bad
        )
        assert response.location == f"/tickets/{number}#tareas", bad


def test_who_opens_it(client, team):
    for key, status in (("tec", 200), ("sup", 200), ("admin", 200), ("req", 403)):
        switch(client, team[key])
        assert client.get("/my-tasks").status_code == status
        assert ("Mis tareas" in text(client.get("/dashboard"))) == (status == 200)

    switch(client, team["tec"])
    assert "No tienes tareas pendientes." in text(client.get("/my-tasks"))
    assert "Todavía no has terminado" in text(client.get("/my-tasks?ver=hechas"))
    assert client.get("/my-tasks?ver=otra").status_code == 200


def test_the_number_of_queries_does_not_grow(app, client, team, number):
    with app.app_context():
        project = new_project(team, "tec")
        new_task(team, project, to=("tec",))
        add(team, number, to="tec")

    login(client, team["tec"])
    client.get("/my-tasks")

    def queries():
        with app.app_context(), QueryCounter() as counter:
            assert client.get("/my-tasks").status_code == 200

        return counter.count

    few = queries()

    with app.app_context():
        for index in range(6):
            other = new_project(team, "tec", nombre=f"Proyecto {index}")
            new_task(team, other, to=("tec",), fecha_fin=day(index))
            add(team, number, f"Paso {index}", to="tec")

    assert queries() == few


# --- La portada de Proyectos --------------------------------------------------------------------


def test_the_home_shows_what_comes_next(app, client, team, number):
    with app.app_context():
        project = new_project(team, "tec")
        milestone = milestone_type()

        for title, offset in (("Entrega", 10), ("Fin del contrato", 60), ("Ya pasó", -1)):
            new_task(team, project, title, tipo_id=milestone, fecha_fin=day(offset))

        for index in range(4):
            add(team, number, f"Paso {index}", to="tec", due=day(index))

        today = local_day(current_time())

        def milestones(key):
            return titles(upcoming_milestones(who(team, key), today, days=30, count=4))

        assert milestones("tec") == milestones("admin") == ["Entrega"]
        assert milestones("sup") == []

    login(client, team["tec"])
    page = plain_text(client.get("/projects"))
    assert "Mis próximas tareas" in page and "Próximos hitos" in page
    assert "Paso 2" in page and "Paso 3" not in page
    assert "Entrega" in page and "Fin del contrato" not in page

    # Sin nada próximo, los bloques no ocupan lugar.
    switch(client, team["sup"])
    page = plain_text(client.get("/projects"))
    assert "Mis próximas tareas" not in page and "Próximos hitos" not in page


def test_a_finished_milestone_is_not_coming(app, team):
    with app.app_context():
        project = new_project(team, "tec")
        task = new_task(team, project, "Entrega", tipo_id=milestone_type(), fecha_fin=day(5))
        move(team, load_task(task.public_id))
        today = local_day(current_time())

        assert upcoming_milestones(who(team, "tec"), today, days=30, count=4) == []
