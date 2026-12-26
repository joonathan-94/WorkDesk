"""La Lista y el Tablero de un proyecto, el cambio de un solo dato y «Deshacer», sin navegador
(lo que hace el JavaScript está en `test_browser_views.py`)."""

import re
from datetime import timedelta

import pytest

from src.workdesk.extensions import db
from src.workdesk.formatting import local_day
from src.workdesk.models import Prioridad, ProjectEvent, TaskCategory
from src.workdesk.projects.service import set_archived
from src.workdesk.sla.periods import current_time
from src.workdesk.tasks import service, views
from src.workdesk.tasks.comments import add_comment
from tests import group_helpers, project_helpers
from tests.project_helpers import new_project, who
from tests.task_helpers import (
    assignees,
    event_names,
    load_project,
    load_task,
    milestone_type,
    move,
    new_task,
    state_of,
    update,
)
from tests.test_pages_smoke import QueryCounter
from tests.ticket_helpers import login, plain_text, text

people = group_helpers.people
team = project_helpers.team

FETCH = {"X-WorkDesk-Fetch": "1"}


@pytest.fixture()
def project(app, team):
    """El número del proyecto de Diego (`tec`), con Valentina (`tec2`) como Miembro."""
    with app.app_context():
        return new_project(team, "tec", members=("tec2",)).public_id


def switch(client, user):
    client.post("/logout")
    login(client, user)


def day(offset=0) -> str:
    return str(local_day(current_time()) + timedelta(days=offset))


def titles(client, url, pattern=r'data-open-task="\d+"[^>]*>([^<]+)<') -> list[str]:
    """Los títulos de las filas o de las tarjetas, en el orden en que se ven."""
    response = client.get(url)
    assert response.status_code == 200

    return re.findall(pattern, text(response))


def columns(client, url) -> dict[str, list[str]]:
    page = text(client.get(url))

    return {
        name: re.findall(r'data-open-task="\d+"[^>]*>([^<]+)<', body)
        for name, body in re.findall(
            r'<section class="board-column"[^>]*aria-label="([^"]+)">(.*?)</section>', page, re.DOTALL
        )
    }


# --- Acceso -----------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("key", "status"),
    [("tec", 200), ("tec2", 200), ("admin", 200), ("sup", 404), ("req", 403)],
)
def test_who_opens_the_views(client, app, team, project, key, status):
    with app.app_context():
        new_task(team, load_project(project))

    login(client, team[key])

    for path in (f"/projects/{project}/list", f"/projects/{project}/board"):
        assert client.get(path).status_code == status

    assert client.get("/tasks/1/panel", headers=FETCH).status_code == status


def test_the_views_only_offer_what_each_person_can_do(client, app, team, project):
    with app.app_context():
        new_task(team, load_project(project), "De Diego")
        new_task(team, load_project(project), "De Valentina", by="tec2")

    login(client, team["tec2"])

    # Cambia la suya, no la de Diego, y puede crear.
    page = text(client.get(f"/projects/{project}/list"))
    assert "/tasks/2/fields/status" in page and "/tasks/1/fields/" not in page
    assert "Escribe el título de una tarea" in page

    page = text(client.get(f"/projects/{project}/board"))
    assert page.count('draggable="true"') == 1 and 'data-move-url="/tasks/2/fields/status"' in page

    panel = text(client.get("/tasks/1/panel", headers=FETCH))
    assert "/fields/" not in panel and "Escribe un comentario" in panel

    with app.app_context():
        set_archived(load_project(project), True, actor=who(team, "tec"))
        db.session.commit()

    for view in ("list", "board"):
        page = text(client.get(f"/projects/{project}/{view}"))
        assert "/fields/" not in page and 'name="titulo"' not in page


def test_an_empty_project_invites_to_create(client, team, project):
    login(client, team["tec"])

    assert "Todavía no hay tareas" in text(client.get(f"/projects/{project}/list"))
    assert "Agregar tarea" in text(client.get(f"/projects/{project}/board"))


def test_the_panel_is_a_piece_of_a_page(client, app, team, project):
    with app.app_context():
        parent = new_task(team, load_project(project), "Fase 1")
        new_task(team, load_project(project), "Cablear", parent=parent, to=("tec2",))

    login(client, team["tec"])
    here = f"/projects/{project}/board?q=cable"
    panel = text(client.get("/tasks/2/panel", query_string={"volver": here}, headers=FETCH))

    assert "<html" not in panel and "Fase 1" in panel and "Valentina" in panel
    # Sus acciones vuelven a la vista con esta tarea abierta.
    assert f'value="{here}#tarea-2"' in panel

    # Abierto a mano, es la página de la tarea.
    response = client.get("/tasks/2/panel")
    assert response.location.endswith("/tasks/2")


# --- Lista ------------------------------------------------------------------------------------


@pytest.fixture()
def plan(app, team, project):
    """Una fase con dos tareas, una de ellas con una dentro, y dos sueltas."""
    with app.app_context():
        found = load_project(project)
        phase = new_task(team, found, "Fase", fecha_fin=day(20))
        network = new_task(team, found, "Red", parent=phase, to=("tec2",), fecha_fin=day())
        new_task(team, found, "Cables", parent=network, to=("tec",), fecha_fin=day(-1))
        done = new_task(team, found, "Plano", parent=phase, fecha_fin=day(-3))
        move(team, done)
        new_task(team, found, "Mudanza", fecha_fin=day(5))
        new_task(team, found, "Pintura 100%")

        return state_of(found, TaskCategory.HECHA)


def test_the_list_follows_the_tree(client, team, project, plan):
    login(client, team["tec"])
    page = text(client.get(f"/projects/{project}/list"))

    assert titles(client, f"/projects/{project}/list") == [
        "Fase", "Red", "Cables", "Plano", "Mudanza", "Pintura 100%",
    ]
    assert re.findall(r"task-table__row--(\d)", page) == ["1", "2", "3", "2", "1", "1"]
    assert 'data-task="3"' in page and 'data-parent="2"' in page


@pytest.mark.parametrize(
    ("query", "expected"),
    [
        # Con las que las contienen, para que se vea dónde están.
        ("q=cables", ["Fase", "Red", "Cables"]),
        ("q=T-4", ["Fase", "Plano"]),
        ("q=100%", ["Pintura 100%"]),
        ("q=_", []),
        ("fecha=vencidas", ["Fase", "Red", "Cables"]),
        ("fecha=hoy", ["Fase", "Red"]),
        ("fecha=semana", ["Fase", "Red", "Mudanza"]),
        ("fecha=sin-fecha", ["Pintura 100%"]),
        ("responsable=nadie&fecha=semana", ["Mudanza"]),
        ("estado=sin-terminar&q=plano", []),
        # Un valor que no corresponde se ignora.
        ("fecha=ayer&responsable=999&estado=999&carriles=x", None),
        ("responsable=99999999999999999999&estado=a", None),
    ],
)
def test_the_filters_of_the_list(client, team, project, plan, query, expected):
    login(client, team["tec"])
    found = titles(client, f"/projects/{project}/list?{query}")

    assert found == expected if expected is not None else len(found) == 6

    if expected == []:
        assert "Ninguna tarea coincide" in text(client.get(f"/projects/{project}/list?{query}"))


def test_a_long_list_shows_the_first_ones_and_offers_the_rest(
    client, app, team, project, monkeypatch
):
    monkeypatch.setattr(views, "LIST_SHOWN", 3)

    with app.app_context():
        phase = new_task(team, load_project(project), "Compras")
        new_task(team, load_project(project), "Pedir la cotización", parent=phase)
        new_task(team, load_project(project), "Comprar", parent=phase)
        new_task(team, load_project(project), "Pedir el flete")

    login(client, team["tec"])
    url = f"/projects/{project}/list"
    page = client.get(url)

    assert titles(client, url) == ["Compras", "Pedir la cotización", "Comprar"]
    assert "Se muestran las primeras 3 de 4 tareas." in plain_text(page)
    assert titles(client, f"{url}?todas=1")[-1] == "Pedir el flete"
    assert "Se muestran las primeras" not in text(client.get(f"{url}?todas=1"))

    # Con un filtro, «Mostrar todas» lo conserva; y si caben, no hay nada que ofrecer.
    monkeypatch.setattr(views, "LIST_SHOWN", 1)
    more = re.search(r'href="([^"]+)">Mostrar todas', text(client.get(f"{url}?q=pedir"))).group(1)
    assert set(more.removeprefix(f"{url}?").split("&amp;")) == {"q=pedir", "todas=1"}
    assert "Mostrar todas" not in text(client.get(f"{url}?q=flete"))


def test_filtering_by_person_and_by_state(client, team, project, plan):
    login(client, team["tec"])
    url = f"/projects/{project}/list"

    assert titles(client, f"{url}?responsable={team['tec2']['id']}") == ["Fase", "Red"]
    assert titles(client, f"{url}?estado={plan}") == ["Fase", "Plano"]


# --- Tablero ----------------------------------------------------------------------------------


def test_the_board_has_a_card_per_task_without_subtasks(client, app, team, project, plan):
    login(client, team["tec"])
    url = f"/projects/{project}/board"

    # Por fecha de término; sin fecha, al final. «Fase» y «Red» encabezan las suyas.
    assert columns(client, url) == {
        "Pendiente": [],
        "Por hacer": ["Cables", "Mudanza", "Pintura 100%"],
        "En curso": [],
        "En revisión": [],
        "Hecha": ["Plano"],
    }
    assert columns(client, f"{url}?fecha=vencidas")["Por hacer"] == ["Cables"]
    assert "Ninguna tarea coincide" in text(client.get(f"{url}?q=nada"))

    with app.app_context():
        move(team, load_task(5), TaskCategory.CANCELADA)

    assert "Mudanza" not in text(client.get(url))


def test_a_card_tells_what_matters(client, app, team, project):
    with app.app_context():
        found = load_project(project)
        parent = new_task(team, found, "Instalación")
        task = new_task(team, found, "Red", parent=parent, to=("tec2",), fecha_fin=day())

        for index in range(3):
            step = service.add_step(task, f"Paso {index}", actor=who(team, "tec"))
            service.set_step(task, step.id, index == 0, actor=who(team, "tec"))

        add_comment(task, "Uno", actor=who(team, "tec"))
        service.block_task(task, "Falta la llave", actor=who(team, "tec"))
        new_task(team, found, "Entrega", tipo_id=milestone_type(), fecha_fin=day(-1))
        db.session.commit()

    login(client, team["tec"])
    page = plain_text(client.get(f"/projects/{project}/board"))

    assert "Instalación Red Bloqueada: Falta la llave" in page
    assert "Hoy" in page and "Pasos hechos: 1/3" in page and "Comentarios: 1" in page
    assert "Hito T-3" in page and "atrasada" in page


def test_the_done_column_shows_the_latest_and_links_to_the_rest(client, app, team, project):
    with app.app_context():
        found = load_project(project)

        for index in range(views.DONE_SHOWN + 2):
            move(team, new_task(team, found, f"Tarea {index}"))

        done = state_of(found, TaskCategory.HECHA)

    login(client, team["tec"])
    url = f"/projects/{project}/board"
    assert len(columns(client, url)["Hecha"]) == views.DONE_SHOWN
    assert columns(client, url)["Hecha"][0] == f"Tarea {views.DONE_SHOWN + 1}"

    page = text(client.get(url))
    assert f"Ver las {views.DONE_SHOWN + 2} en la Lista" in page
    link = re.search(r'href="([^"]+)">Ver las', page).group(1).replace("&amp;", "&")
    assert link.endswith(f"/list?estado={done}")
    assert len(titles(client, link)) == views.DONE_SHOWN + 2


def test_the_limit_counts_every_task_even_with_a_filter(client, app, team, project):
    with app.app_context():
        found = load_project(project)
        doing = next(s for s in found.estados_tarea if s.categoria == TaskCategory.EN_CURSO)
        doing.limite_en_curso = 1
        db.session.commit()

        for title in ("Una", "Otra"):
            move(team, new_task(team, found, title), TaskCategory.EN_CURSO)

    login(client, team["tec"])

    for query in ("", "?q=una", "?carriles=responsable"):
        page = plain_text(client.get(f"/projects/{project}/board{query}"))
        assert "2 / 1 , sobre el límite" in page or "2 / 1, sobre el límite" in page


def test_the_lanes(client, app, team, project):
    with app.app_context():
        found = load_project(project)
        high = db.session.scalar(db.select(Prioridad).order_by(Prioridad.nivel).limit(1))
        name = high.nombre
        phase = new_task(team, found, "Fase")
        new_task(team, found, "Red", parent=phase, to=("tec2", "tec"), prioridad_id=str(high.id))
        new_task(team, found, "Suelta")

    login(client, team["tec"])

    def lanes(value):
        page = text(client.get(f"/projects/{project}/board?carriles={value}"))
        # Crear en un carril no diría a cargo de quién queda.
        assert "Agregar tarea" not in page

        return re.findall(r'board-lane__title">([^<]+)<', page)

    # Con dos responsables, la tarjeta va una sola vez.
    assert lanes("responsable") == ["Diego Soto", "Sin responsable"]
    assert lanes("prioridad") == [name, "Sin prioridad"]
    assert lanes("tarea") == ["Fase", "Sin tarea principal"]


@pytest.mark.parametrize("view", ["list", "board", "board?carriles=tarea"])
def test_more_tasks_do_not_mean_more_queries(client, app, team, project, view):
    login(client, team["tec"])

    def queries():
        with QueryCounter() as counter:
            assert client.get(f"/projects/{project}/{view}").status_code == 200

        return counter.count

    def grow(prefix):
        found = load_project(project)
        phase = new_task(team, found, prefix, to=("tec",))

        for index in range(6):
            new_task(team, found, f"{prefix}{index}", parent=phase, to=("tec", "tec2"), fecha_fin=day())

        move(team, new_task(team, found, f"{prefix} lista"))

    with app.app_context():
        grow("A")
        first = queries()
        grow("B")
        grow("C")
        db.session.expire_all()

        assert queries() <= first
        assert first <= 25


# --- Un solo dato -----------------------------------------------------------------------------


@pytest.fixture()
def task(app, team, project):
    with app.app_context():
        return new_task(
            team, load_project(project), "Red", to=("tec",), fecha_inicio=day(), fecha_fin=day(3),
            descripcion="Empezar por bodega.", estimacion="2,5",
        ).public_id


def save(client, task, field, **data):
    data.setdefault("volver", "")

    return client.post(f"/tasks/{task}/fields/{field}", data=data, follow_redirects=True)


def undo(client, page):
    """Pulsa el «Deshacer» del aviso."""
    form = re.search(r'action="(/tasks/\d+/undo)".*?</form>', page, re.DOTALL)
    fields = dict(re.findall(r'name="([^"]+)" value="([^"]*)"', form.group(0)))

    return text(client.post(form.group(1), data=fields, follow_redirects=True))


def test_each_field_changes_alone_and_can_be_undone(client, app, team, task):
    login(client, team["tec"])

    with app.app_context():
        level = db.session.scalar(db.select(Prioridad).order_by(Prioridad.nivel).limit(1))
        level_id, level_name, end = level.id, level.nombre, day(9)
        before = _state(load_task(task))
        doing = state_of(load_task(task).proyecto, TaskCategory.EN_CURSO)

    def version():
        with app.app_context():
            return load_task(task).version

    for field, data, message in (
        ("title", {"titulo": "Red nueva"}, "T-1 ahora se llama «Red nueva»."),
        ("status", {"valor": doing}, "T-1 pasó a «En curso»."),
        (
            "assignees", {"responsables": [team["tec"]["id"], team["tec2"]["id"]]},
            "T-1 quedó a cargo de Diego Soto y Valentina Pizarro.",
        ),
        ("dates", {"fecha_inicio": "", "fecha_fin": end}, "T-1 cambió de fecha."),
        ("priority", {"prioridad_id": level_id}, f"T-1 quedó con prioridad {level_name}."),
        ("progress", {"valor": 40}, "T-1 quedó en 40 %."),
    ):
        page = text(save(client, task, field, version=version(), **data))
        assert message in page, field

        with app.app_context():
            assert _state(load_task(task)) != before, field

        assert "Se deshizo el cambio de T-1." in undo(client, page), field

        with app.app_context():
            assert _state(load_task(task)) == before, field


def _state(task) -> tuple:
    return (
        task.titulo, task.descripcion, task.estado_id, assignees(task), task.fecha_inicio,
        task.fecha_fin, task.prioridad_id, task.avance, task.estimacion, task.motivo_bloqueo,
        task.fecha_inicio_real, task.fecha_fin_real,
    )


def test_undoing_is_a_new_change_in_the_history(client, app, team, task):
    login(client, team["tec"])
    page = text(save(client, task, "progress", valor=40))
    undo(client, page)

    with app.app_context():
        assert event_names(load_task(task)).count(ProjectEvent.TAREA_AVANCE_CAMBIADO) == 2


def test_undoing_the_end_of_a_blocked_task_blocks_it_again(client, app, team, task):
    with app.app_context():
        found = load_task(task)
        move(team, found, TaskCategory.EN_CURSO)
        found.fecha_inicio_real -= timedelta(days=4)
        service.block_task(found, "Falta la llave", actor=who(team, "tec"))
        db.session.commit()
        before = _state(found)
        done = state_of(found.proyecto, TaskCategory.HECHA)

    login(client, team["tec"])
    page = text(save(client, task, "status", valor=done))
    undo(client, page)

    with app.app_context():
        assert _state(load_task(task)) == before


def test_what_changed_afterwards_is_never_undone(client, app, team, task):
    login(client, team["tec"])
    page = text(save(client, task, "progress", valor=40))

    with app.app_context():
        update(team, load_task(task), titulo="La renombró otra persona")

    assert "ese cambio ya no se puede deshacer" in undo(client, page)

    with app.app_context():
        assert load_task(task).avance == 40

    # Un aviso viejo no deshace el cambio más reciente, y uno se usa una sola vez.
    old = text(save(client, task, "progress", valor=50))
    new = text(save(client, task, "progress", valor=60))
    assert "Ese cambio ya no se puede deshacer." in undo(client, old)
    assert "Ese cambio ya no se puede deshacer." in undo(client, new)

    with app.app_context():
        assert load_task(task).avance == 60


def test_whoever_leaves_a_task_can_regret_it(client, app, team, project):
    with app.app_context():
        number = new_task(team, load_project(project), to=("tec2",)).public_id

    login(client, team["tec2"])
    page = text(save(client, number, "assignees", version=1, responsables=[]))
    assert "quedó sin responsable" in page
    # Ya no la puede cambiar, pero sí deshacer lo que acaba de hacer.
    assert save(client, number, "progress", valor=10).status_code == 403
    undo(client, page)

    with app.app_context():
        assert assignees(load_task(number)) == [team["tec2"]["username"]]


def test_a_field_that_someone_else_changed_is_not_overwritten(client, app, team, task):
    with app.app_context():
        update(team, load_task(task), titulo="Nuevo")

    login(client, team["tec"])
    assert "Otra persona cambió esta tarea" in text(save(client, task, "title", titulo="Viejo", version=1))

    with app.app_context():
        assert load_task(task).titulo == "Nuevo"


def test_the_small_page_of_each_field(client, app, team, project, task):
    login(client, team["tec"])

    with app.app_context():
        start, end = day(5), day(1)

    for field, expected in (
        ("title", "Red"), ("status", "En curso"), ("assignees", "Valentina Pizarro"),
        ("dates", "Término previsto"), ("priority", "Sin prioridad"), ("progress", "de 0 a 100"),
    ):
        assert expected in text(client.get(f"/tasks/{task}/fields/{field}")), field

    assert client.get(f"/tasks/{task}/fields/nada").status_code == 404
    assert client.get("/tasks/999/fields/title").status_code == 404

    # Un error vuelve al mismo formulario, con lo que se escribió.
    page = text(save(client, task, "title", titulo="  ", version=1))
    assert "Escribe el título de la tarea." in page and "data-confirm" in page
    page = text(save(client, task, "dates", fecha_inicio=start, fecha_fin=end, version=1))
    assert "El término no puede ser anterior al inicio." in page and start in page

    # Elegir el estado que ya tiene no es un cambio.
    with app.app_context():
        current = load_task(task).estado_id

    page = text(save(client, task, "status", valor=current))
    assert "Deshacer" not in page and "alert-danger" not in page

    with app.app_context():
        set_archived(load_project(project), True, actor=who(team, "tec"))
        db.session.commit()

    assert "no cambiar" in text(client.get(f"/tasks/{task}/fields/title", follow_redirects=True))


def test_the_progress_of_a_group_has_no_editor(client, app, team, project, task):
    with app.app_context():
        new_task(team, load_project(project), "Dentro", parent=load_task(task))

    login(client, team["tec"])
    page = text(client.get(f"/tasks/{task}/fields/progress", follow_redirects=True))
    assert "se calcula solo" in page


# --- Volver a la vista ------------------------------------------------------------------------


def test_an_action_returns_to_the_view_it_came_from(client, team, project, task):
    login(client, team["tec"])
    here = f"/projects/{project}/board?q=red&carriles=tarea"

    for path, data in (
        (f"/tasks/{task}/fields/progress", {"valor": 10}),
        (f"/tasks/{task}/follow", {"valor": "no"}),
        (f"/tasks/{task}/steps/add", {"texto": "Uno"}),
        (f"/tasks/{task}/comments", {"contenido": "Hola"}),
        (f"/tasks/{task}/block", {"motivo": "Falta algo"}),
        (f"/tasks/{task}/unblock", {}),
        (f"/tasks/{task}/undo", {}),
        (f"/projects/{project}/tasks/new", {"titulo": "Otra"}),
    ):
        response = client.post(path, data={**data, "volver": f"{here}#tarea-{task}"})
        assert response.location == f"{here}#tarea-{task}", path

    # Con una dirección que no es de este proyecto, a la página de la tarea.
    for other in (
        "https://example.com/projects/1/board", "//example.com/projects/1/board", "/users",
        f"/projects/{project + 1}/board", "/projects/1/board/../../../users", "http://[", "",
        "javascript:alert(1)",
    ):
        response = client.post(f"/tasks/{task}/follow", data={"valor": "si", "volver": other})
        assert response.location == f"/tasks/{task}", other

    # Lo que sigue al # solo puede ser una tarea.
    response = client.post(
        f"/tasks/{task}/follow", data={"valor": "si", "volver": f"/projects/{project}/list#x"}
    )
    assert response.location == f"/projects/{project}/list"


def test_a_confirmation_page_keeps_the_way_back(client, team, project, task):
    login(client, team["tec"])
    here = f"/projects/{project}/list?q=red"
    page = text(client.get(f"/tasks/{task}/block", query_string={"volver": here}))
    action = re.search(r'action="([^"]+/block[^"]*)"', page).group(1).replace("&amp;", "&")

    assert f'data-modal-dismiss href="{here}"' in page
    assert client.post(action, data={"motivo": "Falta algo"}).location == here


def test_a_quick_task_starts_in_its_column(client, app, team, project):
    with app.app_context():
        doing = state_of(load_project(project), TaskCategory.EN_CURSO)
        done = state_of(load_project(project), TaskCategory.HECHA)

    login(client, team["tec2"])
    url, here = f"/projects/{project}/tasks/new", f"/projects/{project}/board"
    page = text(
        client.post(
            url, data={"titulo": "Rápida", "estado": doing, "volver": here}, follow_redirects=True
        )
    )
    assert "La tarea T-1 fue creada." in page
    assert columns(client, here)["En curso"] == ["Rápida"]

    # No nace terminada, aunque lo pida un formulario manipulado.
    page = text(client.post(url, data={"titulo": "Otra", "estado": done, "volver": here}))
    assert "Elige un estado de la lista." in page
