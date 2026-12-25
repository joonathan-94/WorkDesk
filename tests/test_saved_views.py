"""Las vistas guardadas de un proyecto (docs/06, RN-197)."""

import re

import pytest
from sqlalchemy.exc import IntegrityError

from src.workdesk.extensions import db
from src.workdesk.models import FieldType, VistaGuardada
from src.workdesk.projects import saved_views
from src.workdesk.projects.fields import archive_field
from src.workdesk.projects.service import delete_project, set_archived
from tests import group_helpers, project_helpers
from tests.project_helpers import new_project, project_audit, team_project, who
from tests.task_helpers import event_names, load_project, new_field, new_task
from tests.test_pages_smoke import QueryCounter
from tests.test_project_views import switch
from tests.ticket_helpers import login, plain_text, text

people = group_helpers.people
team = project_helpers.team


@pytest.fixture()
def project(app, team):
    """El proyecto de Diego (`tec`), con Valentina (`tec2`) como Miembro y una tarea."""
    with app.app_context():
        project = new_project(team, "tec", members=("tec2",))
        new_task(team, project, "Comprar cables")

        return project.public_id


def stored() -> list[VistaGuardada]:
    db.session.expire_all()

    return list(db.session.scalars(db.select(VistaGuardada).order_by(VistaGuardada.id)))


def save(client, project, name, view="list", query="", **data):
    """Guarda la vista que se está mirando, como lo hace el menú."""
    back = f"/projects/{project}/{view}" + (f"?{query}" if query else "")

    return client.post(
        f"/projects/{project}/views/new",
        query_string={"volver": back},
        data={"nombre": name, **data},
    )


def test_a_view_keeps_its_filters_and_opens_with_them(client, app, team, project):
    login(client, team["tec"])
    response = save(client, project, "  Compras   pendientes ", query="q=cables&estado=sin-terminar")

    with app.app_context():
        (view,) = stored()
        assert (view.nombre, view.vista, view.compartida) == ("Compras pendientes", "lista", False)
        assert view.parametros == {"q": ["cables"], "estado": ["sin-terminar"]}
        # Es una preferencia: ni el historial ni la auditoría la cuentan.
        assert event_names(load_project(project)) == ["TAREA_CREADA"]
        assert "vista" not in " ".join(entry.accion.lower() for entry in project_audit())

    assert response.status_code == 302
    page = text(client.get(response.location))
    assert f"vista={view.id}" in response.location
    assert "Vista «Compras pendientes» guardada." in page
    assert "Comprar cables" in page
    assert 'name="q" type="search" value="cables"' in page
    assert "Con cambios" not in page


def test_only_the_known_parameters_are_saved(client, app, team, project):
    """Lo que viene del navegador no termina en un enlace: `_external` cambiaría la dirección."""
    login(client, team["tec"])
    query = "_external=1&_scheme=ftp&q=&carriles=prioridad&page=3&vista=9&orden=tarea&estado=" + "9" * 101
    save(client, project, "Rara", view="table", query=query + "&col=inicio&col=inicio&agrupar=estado")

    with app.app_context():
        # `agrupar=estado` es lo que la Tabla hace sola: no es un cambio.
        assert stored()[0].parametros == {"orden": ["tarea"], "col": ["inicio"]}


@pytest.mark.parametrize("back", ["", "/my-tasks", "/projects/999999/list", "https://otro.test/projects"])
def test_there_is_nothing_to_save_from_another_page(client, team, project, back):
    login(client, team["tec"])
    response = client.get(f"/projects/{project}/views/new", query_string={"volver": back})

    assert response.status_code == 400


@pytest.mark.parametrize(
    ("name", "message"),
    [("", "Escribe un nombre para la vista."), ("x" * 61, "Máximo 60 caracteres.")],
)
def test_the_name_is_required_and_short(client, app, team, project, name, message):
    login(client, team["tec"])

    assert message in text(save(client, project, name))

    with app.app_context():
        assert stored() == []


def test_the_same_name_only_repeats_between_people_or_kinds(client, app, team, project):
    login(client, team["tec"])
    assert save(client, project, "Urgente").status_code == 302
    assert "Ya tienes una vista con ese nombre." in text(save(client, project, "URGENTE"))
    assert save(client, project, "Urgente", compartida="y").status_code == 302
    assert "El proyecto ya tiene una vista con ese nombre." in text(
        save(client, project, "urgente", compartida="y")
    )
    switch(client, team["tec2"])
    assert save(client, project, "Urgente").status_code == 302

    with app.app_context():
        assert len(stored()) == 3


def test_a_personal_view_does_not_exist_for_others(client, app, team, project):
    login(client, team["tec"])
    save(client, project, "Solo mía")

    with app.app_context():
        number = stored()[0].id

    # Ni siquiera para el Administrador.
    for key in ("tec2", "admin"):
        switch(client, team[key])
        assert "Solo mía" not in text(client.get(f"/projects/{project}/list?vista={number}"))

        for action in ("edit", "delete"):
            url = f"/projects/{project}/views/{number}/{action}"
            assert client.get(url).status_code == 404

        assert client.post(f"/projects/{project}/views/{number}/update").status_code == 404


def test_a_shared_view_is_for_everyone_and_managed_by_who_manages(client, app, team, project):
    login(client, team["tec"])
    save(client, project, "Semana", query="fecha=semana", compartida="y")

    with app.app_context():
        number = stored()[0].id

    switch(client, team["tec2"])
    page = text(client.get(f"/projects/{project}/board"))
    assert "Del proyecto" in page and "Semana" in page
    opened = text(client.get(f"/projects/{project}/list?fecha=hoy&vista={number}"))
    assert "Con cambios" in opened
    assert "Guardar los cambios" not in opened and "Eliminar esta vista" not in opened

    for action in ("edit", "delete"):
        assert client.get(f"/projects/{project}/views/{number}/{action}").status_code == 403

    assert client.post(f"/projects/{project}/views/{number}/update").status_code == 403


def test_a_member_cannot_share_even_by_hand(client, app, team, project):
    login(client, team["tec2"])
    form = text(
        client.get(f"/projects/{project}/views/new", query_string={"volver": f"/projects/{project}/list"})
    )
    assert "Compartirla con el proyecto" not in form
    save(client, project, "Colada", compartida="y")

    with app.app_context():
        assert stored()[0].compartida is False


def test_changing_renaming_and_deleting(client, app, team, project):
    login(client, team["tec"])
    save(client, project, "Compras", query="q=cables")

    with app.app_context():
        number = stored()[0].id

    now = f"/projects/{project}/list?q=red&vista={number}"
    page = text(client.get(now))
    assert "Con cambios" in page and "Guardar los cambios" in page

    client.post(f"/projects/{project}/views/{number}/update", data={"volver": now})
    client.post(f"/projects/{project}/views/{number}/edit", data={"nombre": "Redes"})

    with app.app_context():
        (view,) = stored()
        assert (view.nombre, view.parametros) == ("Redes", {"q": ["red"]})

    # Los filtros de otra vista no sirven para esta.
    wrong = client.post(
        f"/projects/{project}/views/{number}/update", data={"volver": f"/projects/{project}/board"}
    )
    assert wrong.status_code == 400

    assert "«Redes» deja de estar en la lista" in text(
        client.get(f"/projects/{project}/views/{number}/delete")
    )
    gone = client.post(f"/projects/{project}/views/{number}/delete", follow_redirects=True)
    assert "Vista «Redes» eliminada." in plain_text(gone)

    with app.app_context():
        assert stored() == []


def test_a_view_survives_what_it_filtered_by(client, app, team, project):
    """Un campo archivado después de guardar la vista: se abre sin ese filtro, no con un error."""
    with app.app_context():
        field = new_field(team, load_project(project), "Sede", FieldType.TEXTO)
        key = field.clave

    login(client, team["tec"])
    save(client, project, "Sur", view="table", query=f"{key}=sur&q=cables")

    with app.app_context():
        found = load_project(project)
        archive_field(found, found.campos[0], actor=who(team, "tec"))
        db.session.commit()

    page = text(client.get(f"/projects/{project}/table"))
    (link,) = re.findall(r'href="([^"]*[?&;]vista=\d+[^"]*)"', page)
    assert key not in link and "q=cables" in link
    assert client.get(link.replace("&amp;", "&")).status_code == 200


def test_the_open_view_follows_the_filters_and_the_order(client, app, team, project):
    login(client, team["tec"])
    save(client, project, "Mía", view="table", query="q=cables")

    with app.app_context():
        number = stored()[0].id

    page = text(client.get(f"/projects/{project}/table?q=cables&vista={number}"))
    assert f'<input type="hidden" name="vista" value="{number}">' in page
    assert re.search(rf'orden=termino[^"]*vista={number}|vista={number}[^"]*orden=termino', page)
    # Una de la Tabla no está abierta en la Lista.
    assert "bookmark-fill" not in text(client.get(f"/projects/{project}/list?vista={number}"))


def test_each_person_has_a_limit(client, app, team, project, monkeypatch):
    monkeypatch.setattr(saved_views, "MAX_VIEWS", 1)
    login(client, team["tec"])
    save(client, project, "Una")
    save(client, project, "Otra")
    # Las compartidas se cuentan aparte.
    save(client, project, "Común", compartida="y")

    with app.app_context():
        assert [view.nombre for view in stored()] == ["Una", "Común"]


def test_an_archived_project_only_keeps_personal_views(client, app, team, project):
    login(client, team["tec"])
    save(client, project, "Común", compartida="y")

    with app.app_context():
        set_archived(load_project(project), True, actor=who(team, "tec"))
        db.session.commit()
        number = stored()[0].id

    save(client, project, "Mía", compartida="y")
    client.post(f"/projects/{project}/views/{number}/delete")

    with app.app_context():
        assert [(v.nombre, v.compartida) for v in stored()] == [("Común", True), ("Mía", False)]


def test_the_views_go_with_an_empty_project(app, team):
    with app.app_context():
        project = new_project(team, "tec")
        saved_views.save_view(
            project, "Vacía", kind="lista", params={}, shared=False, actor=who(team, "tec")
        )
        db.session.commit()
        delete_project(project, actor=who(team, "admin"))
        db.session.commit()

        assert stored() == []


@pytest.mark.parametrize(
    ("change", "rule"),
    [
        ({"nombre": " "}, "nombre_no_vacio"),
        ({"vista": "otra"}, "vista"),
        ({"parametros": []}, "parametros"),
    ],
)
def test_the_database_defends_its_rules(app, team, change, rule):
    with app.app_context():
        values = {
            "proyecto_id": team_project(team).id,
            "usuario_id": team["sup"]["id"],
            "nombre": "Una",
            "vista": "lista",
            "parametros": {},
        }

        with pytest.raises(IntegrityError, match=f"ck_vistas_guardadas_{rule}"):
            db.session.execute(db.insert(VistaGuardada).values(**values | change))

        db.session.rollback()


def test_more_views_do_not_mean_more_queries(client, app, team, project):
    login(client, team["tec"])

    def count():
        with app.app_context(), QueryCounter() as counter:
            assert client.get(f"/projects/{project}/list").status_code == 200

        return counter.count

    save(client, project, "Primera")
    before = count()

    for number in range(6):
        save(client, project, f"Vista {number}", compartida="y")

    assert count() == before
