"""Las pantallas de las tareas: quién entra, qué ofrecen y qué hace cada formulario."""

import re
from datetime import timedelta
from io import BytesIO

import pytest

from src.workdesk.extensions import db
from src.workdesk.formatting import local_day
from src.workdesk.models import Attachment, Comment, ProjectEvent, TaskCategory
from src.workdesk.projects.history import FIELD_LABELS, STYLES
from src.workdesk.projects.service import set_archived
from src.workdesk.sla.periods import current_time
from src.workdesk.tasks import service
from tests import group_helpers, project_helpers
from tests.project_helpers import new_project, roles_of, who
from tests.task_helpers import (
    assignees,
    event_names,
    load_project,
    load_task,
    move,
    new_task,
    state_of,
)
from tests.test_confirm_modals import marks
from tests.test_pages_smoke import QueryCounter
from tests.test_ticket_attachments import PDF, PNG
from tests.ticket_helpers import login, plain_text, text

people = group_helpers.people
team = project_helpers.team


@pytest.fixture()
def project(app, team):
    """El número del proyecto de Diego (`tec`), con Valentina (`tec2`) como Miembro."""
    with app.app_context():
        return new_project(team, "tec", members=("tec2",)).public_id


@pytest.fixture()
def task(app, team, project):
    """El número de una tarea que creó Diego."""
    with app.app_context():
        return new_task(team, load_project(project)).public_id


def switch(client, user):
    """Sale y entra como otra persona."""
    client.post("/logout")
    login(client, user)


def send(client, url, follow=True, **data):
    return client.post(url, data=data, follow_redirects=follow)


# --- Acceso -----------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("key", "status"),
    [("tec", 200), ("tec2", 200), ("admin", 200), ("sup", 404), ("req", 403)],
)
def test_who_opens_a_task(client, team, project, task, key, status):
    login(client, team[key])

    for path in (f"/tasks/{task}", f"/projects/{project}/files", f"/projects/{project}/history"):
        assert client.get(path).status_code == status


def test_a_task_that_does_not_exist_is_a_404(client, team):
    login(client, team["admin"])

    assert client.get("/tasks/999999").status_code == 404
    assert client.get("/tasks/99999999999999999999").status_code == 404


EDITS = ("edit", "fields/status", "fields/title", "block", "unblock", "steps/add", "steps/1/toggle",
         "steps/1/remove")


def test_a_member_does_not_change_the_tasks_of_others(client, team, task):
    login(client, team["tec2"])

    for action in EDITS:
        assert send(client, f"/tasks/{task}/{action}").status_code == 403, action

    page = text(client.get(f"/tasks/{task}"))
    assert "Pasar a otro estado" not in page
    # Pero participa en la conversación y la puede dividir.
    assert "Publicar" in page and "Seguir" in page and "tasks/new?en=" in page


def test_whoever_does_not_see_the_project_gets_a_404_everywhere(client, team, project, task):
    login(client, team["sup"])

    for action in (*EDITS, "follow", "comments", "files", "comments/1/edit", "comments/1/delete"):
        assert send(client, f"/tasks/{task}/{action}").status_code == 404, action

    assert send(client, f"/projects/{project}/tasks/new").status_code == 404
    assert send(client, f"/projects/{project}/files/add").status_code == 404


def test_the_switch_hides_the_tasks_too(client, app, team, task):
    login(client, team["tec"])
    app.config["PROJECTS_ENABLED"] = False

    assert client.get(f"/tasks/{task}").status_code == 404


# --- Alta y edición ---------------------------------------------------------------------------


def test_creating_a_task_and_a_subtask(client, app, team, project):
    login(client, team["tec"])
    url = f"/projects/{project}/tasks/new"
    page = text(client.get(url))
    assert "Marcela Rojas (se agrega al proyecto)" in page

    response = send(
        client, url, titulo="Instalación", responsables=[team["tec2"]["id"], team["sup"]["id"]]
    )
    assert "La tarea T-1 fue creada." in text(response)

    response = send(client, f"{url}?en=1", titulo="Cablear", otra="si")
    assert "Dentro de T-1 Instalación" in plain_text(response)

    with app.app_context():
        assert assignees(load_task(1)) == ["sup1", "tec2"]
        assert load_task(2).padre.public_id == 1
        assert "sup1" in roles_of(load_project(project))

    page = plain_text(client.get("/tasks/2"))
    assert "T-1" in page and "Cablear" in page


def test_a_member_is_not_offered_people_from_outside(client, team, project):
    login(client, team["tec2"])

    assert "se agrega al proyecto" not in text(client.get(f"/projects/{project}/tasks/new"))


def test_the_form_keeps_what_was_written(client, team, project):
    login(client, team["tec"])
    page = text(
        send(client, f"/projects/{project}/tasks/new", titulo="", descripcion="Lo escrito")
    )

    assert "Escribe el título de la tarea." in page
    assert "Lo escrito" in page


@pytest.mark.parametrize("parent", ["999", "abc", "0"])
def test_a_wrong_parent_is_a_404(client, team, project, parent):
    login(client, team["tec"])

    assert client.get(f"/projects/{project}/tasks/new?en={parent}").status_code == 404


def test_a_task_of_another_project_is_not_a_parent(client, app, team, task):
    with app.app_context():
        other = new_project(team, "tec", nombre="Otro").public_id

    login(client, team["tec"])
    assert client.get(f"/projects/{other}/tasks/new?en={task}").status_code == 404


def test_editing_a_task(client, app, team, task):
    login(client, team["tec"])
    url = f"/tasks/{task}/edit"
    assert 'name="version" value="1"' in text(client.get(url))

    data = {"titulo": "Otro título", "estimacion": "2,5", "version": "1"}
    assert "La tarea se actualizó." in text(send(client, url, **data))
    assert 'value="2,5"' in text(client.get(url))
    assert "Otra persona cambió esta tarea" in text(send(client, url, **data))
    assert "No había cambios" in text(send(client, url, **{**data, "version": "2"}))


# --- La página --------------------------------------------------------------------------------


def test_state_progress_and_block(client, app, team, project, task):
    with app.app_context():
        doing = state_of(load_project(project), TaskCategory.EN_CURSO)
        done = state_of(load_project(project), TaskCategory.HECHA)

    login(client, team["tec"])
    url = f"/tasks/{task}"
    assert "T-1 pasó a «En curso»." in text(send(client, f"{url}/fields/status", valor=doing))
    assert "Elige un estado de la lista." in text(send(client, f"{url}/fields/status", valor="x"))
    assert "T-1 quedó en 45 %." in text(send(client, f"{url}/fields/progress", valor="45"))
    assert "entre 0 y 100" in text(send(client, f"{url}/fields/progress", valor="450"))

    assert "Escribe qué la bloquea." in text(send(client, f"{url}/block", motivo=""))
    page = plain_text(send(client, f"{url}/block", motivo="Falta la llave"))
    assert "Bloqueada: Falta la llave" in page
    assert "ya no está bloqueada" in text(send(client, f"{url}/unblock"))

    page = text(send(client, f"{url}/fields/status", valor=done))
    assert "100 %" in page and "/fields/progress" not in page


def test_finishing_is_suggested_when_everything_inside_is(client, app, team, project, task):
    with app.app_context():
        child = new_task(team, load_project(project), "Dentro", parent=load_task(task))
        login(client, team["tec"])
        assert "¿Está lista esta también?" not in text(client.get(f"/tasks/{task}"))

        move(team, child)
        page = text(client.get(f"/tasks/{task}"))
        assert "¿Está lista esta también?" in page and "Pasar a «Hecha»" in page


def test_the_checklist_from_the_page(client, app, team, task):
    login(client, team["tec"])
    url = f"/tasks/{task}/steps"
    page = plain_text(send(client, f"{url}/add", texto="Puestos de ventas"))
    assert "Lista de verificación 0 de 1" in page

    with app.app_context():
        step = load_task(task).pasos[0].id

    assert "1 de 1" in plain_text(send(client, f"{url}/{step}/toggle", valor="si"))
    assert "0 de 1" in plain_text(send(client, f"{url}/{step}/toggle", valor="no"))
    assert "0 de 1" not in plain_text(send(client, f"{url}/{step}/remove"))
    assert "Ese paso ya no está" in text(send(client, f"{url}/{step}/remove"))
    assert "Escribe el paso." in text(send(client, f"{url}/add", texto=" "))


def test_following_is_a_switch(client, team, task):
    login(client, team["tec2"])
    url = f"/tasks/{task}/follow"

    assert "Siguiendo" in text(send(client, url, valor="si"))
    assert "Siguiendo" not in text(send(client, url, valor="no"))


def test_a_closed_project_offers_nothing_to_change(client, app, team, project, task):
    with app.app_context():
        set_archived(load_project(project), True, actor=who(team, "tec"))
        db.session.commit()

    login(client, team["tec"])
    page = text(client.get(f"/tasks/{task}"))
    assert "se puede consultar, pero no cambiar" in page

    for word in ("Publicar", "Subir", "Bloquear", "Editar", "Pasar a otro estado"):
        assert word not in page

    for path in (f"/projects/{project}/tasks/new", f"/tasks/{task}/edit"):
        assert "terminado o archivado" in text(client.get(path, follow_redirects=True))

    assert "está archivado" in text(send(client, f"/tasks/{task}/comments", contenido="Hola"))


# --- Conversación y archivos ------------------------------------------------------------------


def test_commenting_with_a_mention_and_a_file(client, app, team, project, task):
    login(client, team["tec"])
    response = client.post(
        f"/tasks/{task}/comments",
        data={
            "contenido": "<i>Listo</i> @tec2",
            "archivos": (BytesIO(PNG), "foto.png"),
        },
        follow_redirects=True,
    )
    page = text(response)
    assert "&lt;i&gt;Listo&lt;/i&gt;" in page
    assert '<span class="mention">@tec2</span>' in page

    with app.app_context():
        file = db.session.scalar(db.select(Attachment))
        base = f"/projects/{project}/files/{file.id}"

    assert client.get(f"{base}/preview").data == PNG
    assert "attachment" in client.get(f"{base}/download").headers["Content-Disposition"]
    assert "Comentario de Diego Soto en T-" in text(client.get(f"/projects/{project}/files"))

    switch(client, team["sup"])
    assert client.get(f"{base}/download").status_code == 404


def test_a_wrong_comment_keeps_the_text_and_saves_nothing(client, app, team, task):
    login(client, team["tec"])
    page = text(
        client.post(
            f"/tasks/{task}/comments",
            data={"contenido": "Lo que escribí", "archivos": (BytesIO(b"MZ"), "malo.exe")},
        )
    )
    assert "Lo que escribí" in page

    with app.app_context():
        assert db.session.scalar(db.select(db.func.count(Comment.id))) == 0


def test_editing_and_deleting_a_comment(client, app, team, task):
    login(client, team["tec"])
    send(client, f"/tasks/{task}/comments", contenido="Antes")

    with app.app_context():
        number = db.session.scalar(db.select(Comment.id))

    url = f"/tasks/{task}/comments/{number}"
    switch(client, team["tec2"])
    assert client.get(f"{url}/edit").status_code == 403
    assert client.get(f"{url}/delete").status_code == 403

    switch(client, team["tec"])
    assert "Antes" in text(client.get(f"{url}/edit"))
    assert "Escribe" in text(send(client, f"{url}/edit", contenido=" "))
    assert "(editado)" in text(send(client, f"{url}/edit", contenido="Después"))
    assert "data-confirm" in text(client.get(f"{url}/delete"))
    assert "Comentario eliminado." in text(send(client, f"{url}/delete"))
    assert client.get(f"{url}/edit").status_code == 404


def test_the_files_of_the_project(client, app, team, project, task):
    login(client, team["tec"])
    url = f"/projects/{project}/files"
    assert "Todavía no hay archivos" in text(client.get(url))
    assert "no tiene archivos" in text(client.get(f"{url}/archive", follow_redirects=True))
    assert "Elige al menos un archivo." in text(send(client, f"{url}/add"))

    client.post(f"{url}/add", data={"archivos": (BytesIO(PDF), "plano.pdf")})
    client.post(f"/tasks/{task}/files", data={"archivos": (BytesIO(PDF), "guia.pdf")})
    page = text(client.get(url))
    assert "plano.pdf" in page and "guia.pdf" in page and "Del proyecto" in page
    assert client.get(f"{url}/archive").data.startswith(b"PK")

    with app.app_context():
        numbers = {file.nombre_original: file.id for file in db.session.scalars(db.select(Attachment))}

    switch(client, team["tec2"])
    assert client.get(f"{url}/{numbers['plano.pdf']}/delete").status_code == 403

    switch(client, team["tec"])
    response = send(client, f"{url}/{numbers['guia.pdf']}/delete", follow=False)
    assert response.location == f"/tasks/{task}#archivos"
    assert client.get(f"{url}/{numbers['guia.pdf']}/download").status_code == 404


# --- El proyecto con tareas -------------------------------------------------------------------


def test_the_summary_tells_how_the_project_is_going(client, app, team, project, task):
    with app.app_context():
        yesterday = local_day(current_time()) - timedelta(days=1)
        done = new_task(team, load_project(project), "Comprar", to=("tec2",))
        move(team, done)
        new_task(team, load_project(project), "Atrasadísima", fecha_fin=str(yesterday))
        service.block_task(load_task(task), "Falta la llave", actor=who(team, "tec"))
        db.session.commit()

    login(client, team["tec"])
    page = plain_text(client.get(f"/projects/{project}"))
    assert "33 %" in page and "1 de 3" in page and "1 atrasada" in page
    assert "Necesitan atención" in page and "Atrasada" in page
    assert "Diego Soto bloqueó T-" in page

    card = plain_text(client.get("/projects"))
    assert "1 de 3 tareas hechas" in card


def test_the_history_of_the_project(client, app, team, project, task):
    login(client, team["tec"])
    send(client, f"/tasks/{task}/comments", contenido="Secreto del equipo")
    page = plain_text(client.get(f"/projects/{project}/history"))

    assert "Diego Soto creó T-" in page and "Diego Soto comentó en T-" in page
    assert "Secreto del equipo" not in page


def test_every_event_has_its_words():
    assert set(STYLES) == set(ProjectEvent)
    assert "contenido" not in FIELD_LABELS


def test_completing_tells_what_is_unfinished(client, app, team, project, task):
    login(client, team["tec"])
    send(client, f"/projects/{project}/status/start")

    page = plain_text(client.get(f"/projects/{project}/status/complete"))
    assert "Tiene una tarea sin terminar" in page


def test_removing_a_person_asks_for_their_tasks(client, app, team, project):
    with app.app_context():
        found = load_project(project)
        new_task(team, found, "Pendiente de Valentina", to=("tec2",))
        member = next(m.id for m in found.miembros_vigentes if m.usuario.username == "tec2")

    login(client, team["tec"])
    url = f"/projects/{project}/members/{member}/remove"
    page = text(client.get(url))
    assert "Pendiente de Valentina" in page and "Pasar sus tareas a" in page
    assert "Elige una opción." in text(send(client, url))
    assert "ya no participa" in text(send(client, url, destino=team["tec"]["id"]))


def test_deactivating_a_state_asks_where_its_tasks_go(client, app, team, project, task):
    with app.app_context():
        states = {s.nombre: s.id for s in load_project(project).estados_tarea}
        service.change_state(load_task(task), states["En revisión"], actor=who(team, "tec"))
        db.session.commit()

    login(client, team["tec"])
    url = f"/projects/{project}/states/{states['En revisión']}/deactivate"
    assert "Tiene una tarea" in text(client.get(url))
    send(client, url, destino=states["En curso"])

    with app.app_context():
        assert load_task(task).estado.nombre == "En curso"


def test_deleting_is_only_offered_while_it_is_empty(client, app, team, project):
    login(client, team["admin"])
    assert "Eliminar proyecto" in text(client.get(f"/projects/{project}"))

    with app.app_context():
        new_task(team, load_project(project))

    assert "Eliminar proyecto" not in text(client.get(f"/projects/{project}"))
    page = text(client.get(f"/projects/{project}/delete", follow_redirects=True))
    assert "ya tuvo contenido" in page


# --- Consultas --------------------------------------------------------------------------------


def test_the_number_of_queries_does_not_grow_with_the_tasks(client, app, team, project, task):
    login(client, team["tec"])
    paths = (f"/tasks/{task}", f"/projects/{project}", "/projects", f"/projects/{project}/history")

    def count():
        totals = []

        for path in paths:
            with app.app_context(), QueryCounter() as counter:
                assert client.get(path).status_code == 200

            totals.append(counter.count)

        return totals

    with app.app_context():
        found, parent = load_project(project), load_task(task)
        dates = {"fecha_inicio": "2026-11-09", "fecha_fin": "2026-11-12"}
        new_task(team, found, "Una", to=("tec2",), parent=parent, **dates)
        new_task(team, found, "Otra", to=("tec2",), **dates)

    before = count()

    with app.app_context():
        found, parent = load_project(project), load_task(task)

        for index in range(8):
            new_task(team, found, f"Hija {index}", to=("tec2",), parent=parent, **dates)
            new_task(team, found, f"Suelta {index}", to=("tec", "tec2"), **dates)

        assert len(event_names(found)) > 30

    after = count()
    assert after == before
    # Una de ellas es la del aviso de novedades, y otra, la de las dependencias para la holgura.
    assert max(after) <= 26, after


def test_the_page_has_no_repeated_ids(client, team, task):
    login(client, team["tec"])
    ids = re.findall(r'\sid="([^"]+)"', text(client.get(f"/tasks/{task}")))

    assert len(ids) == len(set(ids))


def test_every_marked_link_opens_a_confirmation(client, app, team, project):
    """El modal solo sabe mostrar una pantalla con `data-confirm` y un botón que lo cierra."""
    with app.app_context():
        found = load_project(project)
        number = new_task(team, found, to=("tec2",)).public_id

    login(client, team["tec"])
    send(client, f"/tasks/{number}/comments", contenido="Listo", archivos=(BytesIO(PDF), "plano.pdf"))
    base = f"/projects/{project}"
    marked = {
        href
        for path in (base, f"{base}/files", f"{base}/settings", f"/tasks/{number}")
        for href in marks(text(client.get(path))).hrefs
    }
    endings = {re.sub(r"\d+", "N", href.split("?")[0]) for href in marked}

    assert {
        "/tasks/N/block",
        "/tasks/N/comments/N/delete",
        "/projects/N/files/N/delete",
        "/projects/N/members/N/remove",
        "/projects/N/states/N/deactivate",
    } <= endings

    for href in marked:
        screen = marks(text(client.get(href)))
        assert (screen.confirm_forms, screen.dismissers) == (1, 1), href
