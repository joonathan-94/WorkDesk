"""El aviso de novedades de un proyecto y los atajos de teclado (docs/06, RN-201). Lo que hace el
JavaScript está en `test_browser_productivity.py`."""

import re

import pytest

from src.workdesk.auth.session import SESSION_ACTIVITY_KEY
from src.workdesk.extensions import db
from src.workdesk.models import User
from src.workdesk.projects.labels import add_label
from src.workdesk.tasks.comments import add_comment
from src.workdesk.tasks.service import add_step
from tests import group_helpers, project_helpers
from tests.project_helpers import join, new_project, who
from tests.task_helpers import load_project, load_task, move, new_task, update
from tests.test_pages_smoke import QueryCounter
from tests.test_project_views import switch
from tests.ticket_helpers import login

people = group_helpers.people
team = project_helpers.team


@pytest.fixture()
def data(app, team):
    with app.app_context():
        project = new_project(team, "tec", members=("tec2",))
        task, other = (new_task(team, project, title) for title in ("Uno", "Dos"))

        return {
            "project": project.public_id,
            "task": task.public_id,
            "other": other.public_id,
            "news": f"/projects/{project.public_id}/news",
            "task_news": f"/tasks/{task.public_id}/news",
        }


def latest(client, url) -> int:
    response = client.get(url)
    assert response.status_code == 200
    assert response.headers["Cache-Control"] == "no-store"

    return response.get_json()["latest"]


def test_a_tab_left_open_does_not_keep_the_session_alive(client, team, data):
    """Pregunta sola cada 30 segundos: si contara como actividad, la sesión no caducaría."""
    login(client, team["tec"])

    with client.session_transaction() as session:
        session[SESSION_ACTIVITY_KEY] = before = session[SESSION_ACTIVITY_KEY] - 60

    for url in (data["news"], data["task_news"]):
        latest(client, url)

    with client.session_transaction() as session:
        assert session[SESSION_ACTIVITY_KEY] == before


def shown(client, url) -> int:
    page = client.get(url).get_data(as_text=True)

    return int(re.search(r'data-news-latest="(\d+)"', page)[1])


CHANGES = {
    "estado": lambda team, task: move(team, task),
    "título": lambda team, task: update(team, task, titulo="Otro"),
    "comentario": lambda team, task: add_comment(task, "Listo", actor=who(team, "tec2")),
    "paso": lambda team, task: add_step(task, "Medir", actor=who(team, "tec")),
    "subtarea": lambda team, task: new_task(team, task.proyecto, "Dentro", parent=task),
    "etiqueta": lambda team, task: add_label(
        task.proyecto, {"nombre": "Redes", "tono": "blue"}, actor=who(team, "tec")
    ),
    "persona": lambda team, task: join(team, task.proyecto, "sup"),
}


@pytest.mark.parametrize("name", CHANGES)
def test_everything_that_changes_the_view_is_news(client, app, team, data, name):
    login(client, team["tec"])
    before = latest(client, data["news"])

    for view in ("list", "board", "table"):
        assert shown(client, f"/projects/{data['project']}/{view}") == before

    with app.app_context():
        CHANGES[name](team, load_task(data["task"]))
        db.session.commit()

    assert latest(client, data["news"]) > before


def test_a_task_only_tells_its_own(client, app, team, data):
    login(client, team["tec"])
    before = latest(client, data["task_news"])
    assert shown(client, f"/tasks/{data['task']}") == before

    with app.app_context():
        move(team, load_task(data["other"]))

    assert latest(client, data["task_news"]) == before

    with app.app_context():
        move(team, load_task(data["task"]))

    assert latest(client, data["task_news"]) > before


def test_an_empty_project_has_no_news(client, app, team):
    with app.app_context():
        number = new_project(team, "tec").public_id

    login(client, team["tec"])
    assert latest(client, f"/projects/{number}/news") == shown(client, f"/projects/{number}/list") == 0


def test_who_cannot_see_the_project_learns_nothing(client, team, data):
    for key in ("sup", "req"):
        switch(client, team[key])
        expected = 404 if key == "sup" else 403
        assert client.get(data["news"]).status_code == expected
        assert client.get(data["task_news"]).status_code == expected


def test_asking_is_cheap(client, app, team, data):
    login(client, team["tec"])

    with app.app_context():
        project = load_project(data["project"])

        for number in range(12):
            new_task(team, project, f"Tarea {number}", to=("tec2",))

    for url in (data["news"], data["task_news"]):
        with app.app_context(), QueryCounter() as counter:
            latest(client, url)

        assert counter.count <= 11, url


# --- Atajos de teclado -------------------------------------------------------------------------


def test_the_shortcuts_can_be_turned_off(client, app, team, data):
    login(client, team["tec"])
    views = [f"/projects/{data['project']}/{view}" for view in ("list", "board", "table")]

    def offered():
        return [
            "projects/shortcuts.js" in page and "data-shortcuts" in page
            for page in (client.get(url).get_data(as_text=True) for url in views)
        ]

    assert offered() == [True] * 3
    assert 'name="atajos_teclado"' in client.get("/account").get_data(as_text=True)

    page = client.post("/account/shortcuts", data={}, follow_redirects=True)
    assert "Los atajos de teclado quedaron desactivados." in page.get_data(as_text=True)
    assert not any("shortcuts" in client.get(url).get_data(as_text=True) for url in views)

    client.post("/account/shortcuts", data={"atajos_teclado": "y"})
    assert offered() == [True] * 3

    with app.app_context():
        # Solo cambia la propia, y no la cuenta de nadie.
        assert db.session.get(User, team["tec"]["id"]).usuario_modificacion_id is None


def test_the_requester_is_not_offered_what_they_do_not_have(client, team):
    login(client, team["req"])

    assert "atajos_teclado" not in client.get("/account").get_data(as_text=True)
