"""La búsqueda en las tareas de un proyecto (docs/06, RN-200): título, descripción y comentarios."""

import pytest

from src.workdesk.extensions import db
from src.workdesk.models import Comment
from src.workdesk.tasks.comments import add_comment, delete_comment, edit_comment
from tests import group_helpers, project_helpers
from tests.project_helpers import new_project, who
from tests.task_helpers import load_task, new_task, update
from tests.test_project_views import titles
from tests.ticket_helpers import login

people = group_helpers.people
team = project_helpers.team


@pytest.fixture()
def data(app, team):
    with app.app_context():
        project = new_project(team, "tec", members=("tec2",))
        new_task(team, project, "Pedir cotización", descripcion="Tres impresoras para bodega.")
        new_task(team, project, "Configuración de la impresora")
        talked = new_task(team, project, "Revisar la bodega")
        add_comment(talked, "El tóner llega el viernes", actor=who(team, "tec2"))
        db.session.commit()

        other = new_project(team, "tec", nombre="Otro")
        new_task(team, other, "Impresora de otro proyecto")

        return {"url": f"/projects/{project.public_id}", "talked": talked.public_id}


PRINTER = "Configuración de la impresora"
QUOTE = "Pedir cotización"
STORE = "Revisar la bodega"


@pytest.mark.parametrize(
    ("text", "found"),
    [
        # En plural o en singular, con tilde o sin ella, en el título o en la descripción.
        ("impresoras", {PRINTER, QUOTE}),
        ("CONFIGURACION", {PRINTER}),
        ("cotizacion", {QUOTE}),
        # Todas las palabras, estén donde estén.
        ("bodega impresora", {QUOTE}),
        ("toner", {STORE}),
        # Parte del título, como se escribió.
        ("onfigur", {PRINTER}),
        ("nada de esto", set()),
        # Lo que confundiría a una consulta escrita a mano.
        ("'; DROP TABLE tareas; --", set()),
        ("& | ! ( :*", set()),
        ("%", set()),
        ("\\", set()),
    ],
)
@pytest.mark.parametrize("view", ["list", "table", "board"])
def test_what_it_finds(client, team, data, view, text, found):
    login(client, team["tec"])
    response = client.get(f"{data['url']}/{view}", query_string={"q": text})
    assert response.status_code == 200
    page = response.get_data(as_text=True)

    assert {title for title in (PRINTER, QUOTE, STORE) if f">{title}</a>" in page} == found
    assert "otro proyecto" not in page


def test_the_table_puts_first_what_matches_best(client, team, data):
    login(client, team["tec"])
    url = f"{data['url']}/table?agrupar=no&q=impresora"

    # El título pesa más que la descripción, salvo que se pida otro orden.
    assert titles(client, url) == [PRINTER, QUOTE]
    assert titles(client, url + "&orden=-tarea") == [QUOTE, PRINTER]


def test_the_search_follows_what_changes(client, app, team, data):
    login(client, team["tec"])

    def found(text):
        return titles(client, f"{data['url']}/list?q={text}")

    with app.app_context():
        task = load_task(data["talked"])
        update(team, task, titulo="Ordenar el pañol", descripcion="Con estantes")
        (comment,) = db.session.scalars(
            db.select(Comment).where(Comment.tarea_id == task.id)
        )
        edit_comment(task, comment.id, "El cartucho llega el lunes", actor=who(team, "tec2"))
        db.session.commit()
        number = comment.id

    assert found("toner") == [] and found("estante") == found("cartuchos") == ["Ordenar el pañol"]

    with app.app_context():
        delete_comment(load_task(data["talked"]), number, actor=who(team, "tec2"))
        db.session.commit()

    assert found("cartucho") == []
