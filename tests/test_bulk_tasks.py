"""Cambiar varias tareas a la vez (docs/06, RN-200): cada una con su permiso y su versión."""

import re
from threading import Thread

import pytest

from src.workdesk.extensions import db
from src.workdesk.models import Prioridad, TaskCategory
from src.workdesk.projects.base import ProjectRuleError
from src.workdesk.projects.service import set_archived
from src.workdesk.projects.states import update_state
from src.workdesk.tasks import bulk
from src.workdesk.tasks.service import set_following
from tests import group_helpers, project_helpers
from tests.project_helpers import new_project, roles_of, team_project, who
from tests.task_helpers import (
    assignees,
    event_names,
    load_project,
    load_task,
    move,
    new_label,
    new_task,
    notices,
    state_of,
    update,
)
from tests.test_project_views import switch
from tests.ticket_helpers import login, plain_text, text

people = group_helpers.people
team = project_helpers.team

DONE, DOING = TaskCategory.HECHA, TaskCategory.EN_CURSO


@pytest.fixture()
def data(app, team):
    """El proyecto de Diego (`tec`) con tres tareas; Valentina (`tec2`) tiene la primera."""
    with app.app_context():
        project = new_project(team, "tec", members=("tec2",))
        tasks = [
            new_task(team, project, "Uno", to=("tec2",)),
            new_task(team, project, "Dos"),
            new_task(team, project, "Tres"),
        ]

        return {"project": project.public_id, "tasks": [task.public_id for task in tasks]}


def change(team, project, tasks, field, value, *, by="tec", mode=bulk.REPLACE, versions=None):
    """Con el servicio, sobre la versión que cada tarea tiene ahora."""
    result = bulk.change_tasks(
        project,
        versions or {task.public_id: task.version for task in tasks},
        field,
        value,
        actor=who(team, by),
        mode=mode,
    )
    db.session.commit()

    return result


def loaded(data):
    return load_project(data["project"]), [load_task(number) for number in data["tasks"]]


# --- El servicio ------------------------------------------------------------------------------


def test_the_state_of_several_tasks(app, team, data):
    with app.app_context():
        project, tasks = loaded(data)
        move(team, tasks[2], DONE)
        before = len(event_names(project))
        result = change(team, project, tasks, "status", state_of(project, DONE))

        assert [task.titulo for task in result.changed] == ["Uno", "Dos"]
        assert [task.titulo for task in result.unchanged] == ["Tres"]
        assert result.skipped == {}
        assert all(task.terminada for task in tasks)
        # Cada una deja su propio evento; la que ya estaba, ninguno.
        assert event_names(project)[before:] == ["TAREA_ESTADO_CAMBIADO"] * 2


def test_whoever_follows_several_gets_one_notice(app, team, data):
    with app.app_context():
        project, tasks = loaded(data)

        for task in tasks[:2]:
            set_following(task, True, user=who(team, "tec2"))

        db.session.commit()
        before = len(notices(team, "tec2"))
        change(team, project, tasks, "status", state_of(project, DOING))
        (notice,) = notices(team, "tec2")[before:]

        assert notice.tipo_evento == "TAREA_ESTADO_CAMBIADO"
        codes = ", ".join(task.codigo for task in tasks[:2])
        assert notice.mensaje == (
            f"2 tareas del proyecto {project.codigo} pasaron a «En curso»: {codes}."
        )
        assert notices(team, "tec") == []

        # Si solo siguiera una, el aviso la nombraría y llevaría a ella.
        change(team, project, tasks[:1], "status", state_of(project, DONE))
        assert notices(team, "tec2")[-1].tarea_id == tasks[0].id


def test_a_group_and_its_subtasks_finish_and_reopen_together(app, team, data):
    """Terminar exige que las de dentro ya lo estén, y reabrir, que la de fuera ya esté abierta: el
    orden en que se marcaron no importa."""
    with app.app_context():
        project, tasks = loaded(data)
        child = new_task(team, project, "Dentro", parent=tasks[1])
        grandchild = new_task(team, project, "Más dentro", parent=child)
        family = [tasks[1], child, grandchild]

        assert len(change(team, project, family, "status", state_of(project, DONE)).changed) == 3
        assert len(change(team, project, family, "status", state_of(project, DOING)).changed) == 3


def test_what_cannot_change_says_why_and_does_not_stop_the_rest(app, team, data):
    with app.app_context():
        project, tasks = loaded(data)
        new_task(team, project, "Pendiente", parent=tasks[1])
        result = change(team, project, tasks, "status", state_of(project, DONE))

        assert [task.titulo for task in result.changed] == ["Uno", "Tres"]
        assert result.skipped == {
            "Primero hay que terminar o cancelar una subtarea": [tasks[1].codigo]
        }


def test_a_member_only_changes_their_own(app, team, data):
    with app.app_context():
        project, tasks = loaded(data)
        result = change(team, project, tasks, "status", state_of(project, DOING), by="tec2")

        assert [task.titulo for task in result.changed] == ["Uno"]
        assert result.skipped == {"No la puedes cambiar": [tasks[1].codigo, tasks[2].codigo]}


def test_a_task_someone_else_changed_is_not_overwritten(app, team, data):
    with app.app_context():
        project, tasks = loaded(data)
        seen = {task.public_id: task.version for task in tasks}
        update(team, tasks[0], titulo="Uno, corregida")
        high = db.session.scalar(db.select(Prioridad).order_by(Prioridad.nivel).limit(1))
        result = change(team, project, tasks, "priority", str(high.id), versions=seen)

        assert result.skipped == {"Otra persona la cambió mientras tanto": [tasks[0].codigo]}
        assert [task.prioridad_id for task in tasks] == [None, high.id, high.id]

        # Mover una tarea no pisa nada: vale igual, como al cambiarla sola.
        assert len(change(
            team, project, tasks, "status", state_of(project, DOING), versions=seen
        ).changed) == 3


def test_people_are_added_removed_or_replaced(app, team, data):
    with app.app_context():
        project, tasks = loaded(data)
        tec, tec2 = team["tec"]["id"], team["tec2"]["id"]

        def names():
            return [sorted(assignees(task)) for task in tasks]

        change(team, project, tasks, "assignees", [tec], mode=bulk.ADD)
        assert names() == [["tec1", "tec2"], ["tec1"], ["tec1"]]
        change(team, project, tasks, "assignees", [tec], mode=bulk.REMOVE)
        assert names() == [["tec2"], [], []]
        change(team, project, tasks, "assignees", [tec2], mode=bulk.REPLACE)
        assert names() == [["tec2"]] * 3

        # Un solo aviso con las dos que recibió ahora: la primera ya la tenía.
        assert notices(team, "tec2")[-1].mensaje.endswith(
            f"te asignó 2 tareas del proyecto {project.codigo}: "
            f"{tasks[1].codigo}, {tasks[2].codigo}."
        )
        change(team, project, tasks, "assignees", [], mode=bulk.REPLACE)
        assert names() == [[], [], []]


def test_a_manager_brings_someone_new_to_the_project(app, team, data):
    with app.app_context():
        project, tasks = loaded(data)
        change(team, project, tasks, "assignees", [team["sup"]["id"]], mode=bulk.ADD)

        assert roles_of(project)[who(team, "sup").username] == "MIEMBRO"
        assert event_names(project).count("PROYECTO_MIEMBRO_AGREGADO") == 1


def test_labels_are_added_and_removed(app, team, data):
    with app.app_context():
        project, tasks = loaded(data)
        buy, net = (new_label(team, project, name) for name in ("Compras", "Redes"))

        def names():
            db.session.expire_all()

            return [[label.nombre for label in task.etiquetas] for task in tasks]

        change(team, project, tasks[:2], "labels", [buy.id], mode=bulk.ADD)
        change(team, project, tasks, "labels", [net.id], mode=bulk.ADD)
        assert names() == [["Compras", "Redes"], ["Compras", "Redes"], ["Redes"]]
        change(team, project, tasks, "labels", [net.id], mode=bulk.REMOVE)
        assert names() == [["Compras"], ["Compras"], []]


def test_the_limit_of_a_state_is_told_once(app, team, data):
    with app.app_context():
        project, tasks = loaded(data)
        doing = next(s for s in project.estados_tarea if s.categoria == DOING)
        update_state(
            project,
            doing,
            {"nombre": doing.nombre, "tono": doing.tono, "limite_en_curso": 1},
            actor=who(team, "tec"),
        )
        db.session.commit()

        assert "límite" in change(team, project, tasks, "status", doing.id).warning


@pytest.mark.parametrize(
    ("versions", "field", "value", "mode", "message"),
    [
        ({}, "status", 1, bulk.REPLACE, "Marca primero las tareas"),
        (dict.fromkeys(range(1, 102)), "status", 1, bulk.REPLACE, "hasta 100 tareas"),
        ({1: 1}, "assignees", [], bulk.ADD, "Elige al menos una persona"),
        ({1: 1}, "labels", [], bulk.REMOVE, "Elige al menos una etiqueta"),
    ],
)
def test_a_request_that_makes_no_sense(app, team, data, versions, field, value, mode, message):
    with app.app_context():
        project = load_project(data["project"])

        with pytest.raises(ProjectRuleError, match=message):
            bulk.change_tasks(project, versions, field, value, actor=who(team, "tec"), mode=mode)


def test_two_people_at_once_change_everything_without_blocking(app, team, data):
    """Las dos tocan las mismas tareas en orden contrario: pasan de a una y ninguna falla."""
    results = []

    def run(category, by):
        with app.app_context():
            project, tasks = loaded(data)
            results.append(change(team, project, tasks, "status", state_of(project, category), by=by))
            db.session.remove()

    threads = [Thread(target=run, args=(DONE, "tec")), Thread(target=run, args=(DOING, "admin"))]

    for thread in threads:
        thread.start()

    for thread in threads:
        thread.join(30)

    assert [len(result.changed) for result in results] == [3, 3]

    with app.app_context():
        _project, tasks = loaded(data)
        assert len({task.estado_id for task in tasks}) == 1


# --- Las pantallas ----------------------------------------------------------------------------


def url(data, field) -> str:
    return f"/projects/{data['project']}/tasks/bulk/{field}"


def marked(client, data) -> list[str]:
    """Lo que envían las casillas de la Lista."""
    page = client.get(f"/projects/{data['project']}/list").get_data(as_text=True)

    return re.findall(r'name="tarea" value="(\d+-\d+)"', page)


def test_the_boxes_are_only_on_what_each_person_can_change(client, app, team, data):
    for key, count in (("tec", 3), ("tec2", 1)):
        switch(client, team[key])
        assert len(marked(client, data)) == count
        table = client.get(f"/projects/{data['project']}/table").get_data(as_text=True)
        assert table.count('name="tarea"') == count
        assert 'id="bulk-form"' in table

    with app.app_context():
        set_archived(load_project(data["project"]), True, actor=who(team, "tec"))
        db.session.commit()

    switch(client, team["tec"])
    page = client.get(f"/projects/{data['project']}/list").get_data(as_text=True)
    assert 'name="tarea"' not in page and 'id="bulk-form"' not in page


@pytest.mark.parametrize("field", bulk.BULK_FIELDS)
def test_the_page_carries_the_selection(client, team, data, field):
    login(client, team["tec"])
    values = marked(client, data)
    page = text(client.get(url(data, field), query_string={"tarea": values[:2]}))

    assert "De 2 tareas" in page
    assert re.findall(r'name="tarea" value="([^"]+)"', page) == values[:2]


def test_changing_from_the_view_returns_to_it_with_a_summary(client, app, team, data):
    login(client, team["tec"])
    values = marked(client, data)
    back = f"/projects/{data['project']}/list?q=o"

    with app.app_context():
        project, tasks = loaded(data)
        new_task(team, project, "Pendiente", parent=tasks[2])
        done = state_of(project, DONE)

    response = client.post(
        url(data, "status"), data={"tarea": values, "valor": done, "volver": back}
    )
    assert response.location == back
    page = plain_text(client.get(back))
    assert "2 tareas pasaron a «Hecha»." in page
    assert (
        f"Sin cambiar: T-{data['tasks'][2]}. Primero hay que terminar o cancelar una subtarea."
        in page
    )


def test_nothing_marked_or_nothing_to_change(client, app, team, data):
    login(client, team["tec"])
    page = plain_text(client.get(url(data, "status"), follow_redirects=True))
    assert "Marca primero las tareas que quieres cambiar." in page

    again = client.post(
        url(data, "priority"),
        data={"tarea": marked(client, data), "prioridad_id": ""},
        follow_redirects=True,
    )
    assert "No había nada que cambiar: ya estaban así." in plain_text(again)


@pytest.mark.parametrize("junk", ["", "abc", "0-1", "-5", "9" * 30, "1-abc", "1-2-3"])
def test_junk_in_the_selection_is_harmless(client, team, data, junk):
    login(client, team["tec"])

    for method in (client.get, client.post):
        key = "query_string" if method == client.get else "data"
        assert method(url(data, "status"), **{key: {"tarea": junk}}).status_code in (200, 302)


def test_the_tasks_of_another_project_are_not_there(client, app, team, data):
    with app.app_context():
        other = team_project(team, "sup")
        hidden = new_task(team, other, "Secreta", by="sup").public_id
        state = state_of(load_project(data["project"]), DOING)

    login(client, team["tec"])
    response = client.post(
        url(data, "status"), data={"tarea": f"{hidden}-1", "valor": state}, follow_redirects=True
    )
    page = plain_text(response)
    assert f"Sin cambiar: T-{hidden}. No está en este proyecto." in page and "Secreta" not in page

    with app.app_context():
        assert load_task(hidden).version == 1


def test_who_cannot_see_the_project_and_what_is_not_a_field(client, app, team, data):
    login(client, team["tec"])
    assert client.get(url(data, "title")).status_code == 404
    switch(client, team["sup"])
    assert client.get(url(data, "status")).status_code == 404
    assert client.post(url(data, "status")).status_code == 404


def test_a_finished_project_does_not_change(client, app, team, data):
    login(client, team["tec"])
    values = marked(client, data)

    with app.app_context():
        project = load_project(data["project"])
        state = state_of(project, DONE)
        set_archived(project, True, actor=who(team, "tec"))
        db.session.commit()

    page = client.post(
        url(data, "status"), data={"tarea": values, "valor": state}, follow_redirects=True
    )
    assert "sus tareas se pueden consultar, pero no cambiar" in plain_text(page)
