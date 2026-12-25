"""Los vínculos de las tareas de proyecto con tickets y activos (docs/06, RN-196)."""

import re
from itertools import product

import pytest
from sqlalchemy.exc import IntegrityError

from src.workdesk.assets.service import create_asset, retire_asset
from src.workdesk.extensions import db
from src.workdesk.models import (
    Activo,
    ProjectEvent,
    Proyecto,
    StateAction,
    Tarea,
    TareaActivo,
    TareaTicket,
    Ticket,
)
from src.workdesk.projects.base import ProjectDataError, ProjectRuleError
from src.workdesk.projects.queries import (
    managed_projects_condition,
    projects_for_new_tasks,
)
from src.workdesk.projects.service import set_archived
from src.workdesk.security import can_create_task, can_edit_task, can_manage_project
from src.workdesk.tasks.links import (
    create_tasks_from_assets,
    find_tasks_to_link,
    find_tickets_to_link,
    link_asset,
    link_ticket,
    linked_to_project,
    tasks_of_ticket,
    unlink,
)
from src.workdesk.tasks.queries import editable_tasks_condition
from src.workdesk.tickets.history import describe_history_changes
from src.workdesk.tickets.service import list_ticket_history
from tests import group_helpers, project_helpers
from tests.group_helpers import new_group, with_supervisor
from tests.project_helpers import join, new_project, team_project, who
from tests.resolution_helpers import act
from tests.task_helpers import (
    event_names,
    load_task,
    move,
    new_task,
    notice_types,
    notices,
)
from tests.test_assets_service import raw as asset_raw
from tests.test_tasks_screens import send, switch
from tests.ticket_helpers import (
    login,
    make_ticket,
    plain_text,
    run_in_threads,
    text,
    ticket_by_public_id,
)

people = group_helpers.people
team = project_helpers.team

EVERYONE = ("admin", "sup", "sup2", "tec", "tec2", "req")


@pytest.fixture()
def number(app, team, catalog):
    return make_ticket(app, catalog, team["req"]["id"], title="La impresora no enciende")


@pytest.fixture()
def project(app, team, number):
    """El proyecto privado de Diego (`tec`), con Valentina (`tec2`)."""
    with app.app_context():
        return new_project(team, "tec", members=("tec2",)).public_id


@pytest.fixture()
def task(app, team, project):
    with app.app_context():
        return new_task(team, db.session.scalar(db.select(Proyecto))).public_id


@pytest.fixture()
def assets(app, team):
    """Tres equipos en servicio."""
    with app.app_context():
        for code in ("NB-1", "NB-2", "IMP-1"):
            create_asset(asset_raw(codigo=code), actor=who(team, "tec"))

        db.session.commit()

        return dict(db.session.execute(db.select(Activo.codigo, Activo.id)).all())


def connect(team, task, number, by="tec") -> TareaTicket:
    link = link_ticket(load_task(task), ticket_by_public_id(number), actor=who(team, by))
    db.session.commit()

    return link


def told(number, viewer) -> list:
    return [
        describe_history_changes(entry)
        for entry in list_ticket_history(ticket_by_public_id(number), viewer)
        if entry.tipo_evento.startswith("TAREA_PROYECTO")
    ]


# --- Vincular y desvincular ---------------------------------------------------------------------


def test_a_link_is_told_on_both_sides_and_kept_when_removed(app, team, number, task):
    with app.app_context():
        before = load_task(task).version, ticket_by_public_id(number).version
        link = connect(team, task, number)

        with pytest.raises(ProjectRuleError, match="ya está vinculada"):
            connect(team, task, number)

        db.session.rollback()
        unlink(link, actor=who(team, "tec"))
        db.session.commit()

        assert link.fecha_desvinculo is not None
        assert link.desvinculado_por_usuario_id == team["tec"]["id"]

        with pytest.raises(ProjectRuleError):
            unlink(link, actor=who(team, "tec"))

        db.session.rollback()
        # Se puede volver a vincular, y queda otro registro.
        connect(team, task, number)

        assert db.session.scalar(db.select(db.func.count(TareaTicket.id))) == 2
        assert event_names()[-3:] == [
            ProjectEvent.TICKET_VINCULADO,
            ProjectEvent.TICKET_DESVINCULADO,
            ProjectEvent.TICKET_VINCULADO,
        ]
        # En el ticket, solo el número: quien lo lee puede no ver el proyecto.
        assert told(number, who(team, "sup2")) == [[f"Tarea: «T-{task}»"]] * 3
        assert told(number, who(team, "req")) == []
        assert (load_task(task).version, ticket_by_public_id(number).version) == before


def test_the_same_pair_is_linked_once_even_at_the_same_time(app, team, number, task):
    outcomes = run_in_threads(
        app, [lambda: connect(team, task, number)] * 3, rule_errors=(ProjectRuleError,)
    )

    with app.app_context():
        assert len(outcomes) == 3
        assert db.session.scalar(db.select(db.func.count(TareaTicket.id))) == 1


def test_the_database_also_keeps_the_pair_unique(app, team, task, assets):
    with app.app_context():
        found = load_task(task)

        for _ in range(2):
            db.session.add(
                TareaActivo(
                    tarea_id=found.id,
                    activo_id=assets["NB-1"],
                    vinculado_por_usuario_id=team["tec"]["id"],
                )
            )

        with pytest.raises(IntegrityError):
            db.session.flush()


def test_only_an_asset_in_service_is_linked(app, team, task, assets):
    with app.app_context():
        link_asset(load_task(task), assets["NB-1"], actor=who(team, "tec"))
        retire_asset(
            db.session.get(Activo, assets["NB-2"]), reason="Se quemó", actor=who(team, "admin")
        )
        db.session.commit()

        for wrong in (assets["NB-2"], 999999, assets["NB-1"]):
            with pytest.raises(ProjectRuleError):
                link_asset(load_task(task), wrong, actor=who(team, "tec"))

            db.session.rollback()

        tickets, found = linked_to_project(load_task(task).proyecto)
        assert (tickets, [asset.codigo for asset in found]) == ([], ["NB-1"])


def test_an_archived_project_keeps_its_links_as_they_are(app, team, number, task):
    with app.app_context():
        link = connect(team, task, number)
        set_archived(load_task(task).proyecto, True, actor=who(team, "tec"))
        db.session.commit()

        with pytest.raises(ProjectRuleError):
            unlink(link, actor=who(team, "tec"))


# --- Quién ve y quién puede ---------------------------------------------------------------------


@pytest.fixture()
def many(app, team):
    """Proyectos y tareas de todas las clases, para comparar las consultas con las políticas."""
    with app.app_context():
        private = new_project(team, "tec", members=("tec2",), nombre="Privado")
        crew = team_project(team, "sup", members=("tec", "tec2"), nombre="De equipo")
        other = new_group(team, "Soporte Sistemas")
        with_supervisor(team, other, key="sup2")
        foreign = new_project(
            team, "sup2", nombre="Otro equipo", visibilidad="DE_EQUIPO", grupo_id=str(other.id)
        )
        join(team, foreign, "sup")

        for project, by, to in (
            (private, "tec", ()),
            (private, "tec2", ()),
            (private, "tec", ("tec2",)),
            (crew, "sup", ("tec",)),
            (crew, "tec2", ()),
            (foreign, "sup2", ()),
        ):
            new_task(team, project, by=by, to=to)

    return team


@pytest.mark.parametrize("key", EVERYONE)
def test_the_queries_and_the_policies_agree(app, many, key):
    with app.app_context():
        user = who(many, key)
        projects = db.session.scalars(db.select(Proyecto)).all()
        tasks = db.session.scalars(db.select(Tarea)).all()

        def ids(statement):
            return set(db.session.scalars(statement))

        assert ids(db.select(Proyecto.id).where(managed_projects_condition(user))) == {
            p.id for p in projects if can_manage_project(user, p)
        }
        assert ids(
            db.select(Tarea.id).join(Tarea.proyecto).where(editable_tasks_condition(user))
        ) == {t.id for t in tasks if can_edit_task(user, t)}
        assert {p.id for p in projects_for_new_tasks(user)} == {
            p.id for p in projects if can_create_task(user, p)
        }


def test_a_ticket_shows_only_the_tasks_of_the_projects_one_sees(app, client, team, number, task):
    with app.app_context():
        connect(team, task, number)
        ticket = ticket_by_public_id(number)
        seen = {key for key in EVERYONE if tasks_of_ticket(ticket, who(team, key))}

    assert seen == {"admin", "tec", "tec2"}

    login(client, team["tec"])
    assert "Revisar la red" in text(client.get(f"/tickets/{number}"))
    switch(client, team["sup"])
    page = text(client.get(f"/tickets/{number}"))
    assert "Revisar la red" not in page
    assert "Renovación de equipos" not in page


def test_the_search_offers_only_what_one_can_change(app, team, number, task):
    with app.app_context():
        ticket = ticket_by_public_id(number)

        def found(key, query):
            return [t.public_id for t in find_tasks_to_link(ticket, who(team, key), query)]

        for query in ("red", f"t-{task}", "renovación", f"P-{load_task(task).proyecto.public_id}"):
            assert found("tec", query) == [task], query

        # Valentina la ve, pero no la creó ni la tiene; `%` no es un comodín.
        assert found("tec2", "red") == found("tec", "%") == found("tec", " ") == []
        connect(team, task, number)
        assert found("tec", "red") == []


def test_finding_a_ticket_by_its_number_or_its_title(app, team, number, task, catalog):
    make_ticket(app, catalog, team["req"]["id"], title=f"Sobre el {number}")

    with app.app_context():
        found = [t.public_id for t in find_tickets_to_link(load_task(task), f"#{number}")]
        assert found == [number]

        # Escrito como número, primero ese; después los que lo nombran.
        found = [t.public_id for t in find_tickets_to_link(load_task(task), str(number))]
        assert found[0] == number and len(found) == 2


# --- Las pantallas ------------------------------------------------------------------------------


def test_linking_from_the_ticket(app, client, team, number, task):
    login(client, team["tec"])
    base = f"/tickets/{number}/project-tasks"
    assert f'name="tarea" value="{task}"' in text(client.get(f"{base}?q=red"))
    assert f"Ticket vinculado a T-{task}." in text(send(client, f"{base}/add", tarea=task))

    page = client.get(base).get_data(as_text=True)
    remove = re.search(rf"{base}/\d+/remove", page).group(0)
    assert "dejará de aparecer" in text(client.get(remove))

    # Quien no puede cambiar la tarea no la vincula ni la desvincula.
    switch(client, team["tec2"])
    assert remove not in text(client.get(base))
    assert client.get(remove).status_code == 404
    assert "no la puedes cambiar" in text(send(client, f"{base}/add", tarea=task))

    switch(client, team["tec"])
    assert "Vínculo quitado." in text(send(client, remove))
    assert client.get(remove).status_code == 404


def test_creating_a_project_task_from_the_ticket(app, client, team, number, project):
    login(client, team["tec"])
    response = client.get(f"/tickets/{number}/project-tasks/new?proyecto={project}")
    assert response.location == f"/projects/{project}/tasks/new?ticket={number}"
    page = client.get(response.location)
    assert 'value="La impresora no enciende"' in text(page)

    response = send(client, response.location, follow=False, titulo="Cambiar la impresora")
    assert response.location == f"/tickets/{number}#proyecto"
    assert "Cambiar la impresora" in text(client.get(f"/tickets/{number}"))

    # Sin elegir proyecto, y con un ticket que no existe.
    assert client.get(f"/tickets/{number}/project-tasks/new").status_code == 302
    assert client.get(f"/projects/{project}/tasks/new?ticket=999999").status_code == 404


def test_linking_from_the_task(app, client, team, number, task, assets):
    login(client, team["tec"])
    base = f"/tasks/{task}/links"
    page = text(client.get(f"{base}?q=impresora"))
    assert "La impresora no enciende" in page
    assert "NB-1" in text(client.get(f"{base}?q=nb"))

    assert "vinculado a la tarea" in text(send(client, f"{base}/tickets/add", valor=number))
    assert "Equipo vinculado" in text(send(client, f"{base}/assets/add", valor=assets["NB-1"]))
    assert "Ese ticket no existe." in text(send(client, f"{base}/tickets/add", valor="999999"))
    assert "no está disponible" in text(send(client, f"{base}/assets/add", valor=""))
    assert send(client, f"{base}/otra/add", valor=1).status_code == 404

    # Se ven en la tarea, en el resumen del proyecto y en la ficha del equipo.
    with app.app_context():
        project = load_task(task).proyecto.public_id

    for path in (f"/tasks/{task}", f"/projects/{project}"):
        page = text(client.get(path))
        assert f"#{number}" in page and "NB-1" in page, path

    assert f"/tasks/{task}" in text(client.get(f"/assets/{assets['NB-1']}"))
    switch(client, team["sup"])
    assert f"/tasks/{task}" not in text(client.get(f"/assets/{assets['NB-1']}"))
    switch(client, team["tec"])

    for link in set(re.findall(rf"{base}/\w+/\d+/remove", client.get(base).get_data(as_text=True))):
        assert client.get(link).status_code == 200
        assert "ya no está vinculado." in text(send(client, link))
        assert client.get(link).status_code == 404

    switch(client, team["tec2"])
    assert client.get(base).status_code == 403


def test_a_ticket_created_from_a_task_ends_up_linked(app, client, team, catalog, task, number):
    login(client, team["tec"])
    url = f"/tickets/new?tarea={task}"
    page = text(client.get(url))
    assert 'value="Revisar la red"' in page
    assert "quien lo solicita los verá" in page

    response = client.post(
        url,
        data={
            "titulo": "Revisar la red",
            "descripcion": "Se corta.",
            "categoria": catalog["hardware"],
            "prioridad": catalog["medium"],
        },
        follow_redirects=True,
    )
    assert "creado correctamente" in text(response)

    with app.app_context():
        link = db.session.scalar(db.select(TareaTicket))
        assert link.tarea.public_id == task
        assert link.ticket.titulo == "Revisar la red"
        assert link.ticket.public_id != number


def test_only_who_can_change_the_task_creates_a_ticket_from_it(client, team, task):
    for key in ("tec2", "sup", "req"):
        switch(client, team[key])
        assert client.get(f"/tickets/new?tarea={task}").status_code == 404, key

    assert client.get("/tickets/new?tarea=abc").status_code == 404
    assert client.get("/tickets/new").status_code == 200


def test_closing_its_tickets_suggests_finishing_the_task(app, client, team, number, task):
    with app.app_context():
        connect(team, task, number)

    login(client, team["tec"])
    hint = "Su ticket está cerrado. ¿Está lista la tarea?"
    assert hint not in text(client.get(f"/tasks/{task}"))

    with app.app_context():
        act(number, team["tec"]["id"], StateAction.CIERRE_DIRECTO)
        # La tarea no cambió por eso.
        assert not load_task(task).terminada

    assert hint in text(client.get(f"/tasks/{task}"))
    assert hint in text(client.get(f"/tasks/{task}/panel", headers={"X-WorkDesk-Fetch": "1"}))

    with app.app_context():
        move(team, load_task(task))

    assert hint not in text(client.get(f"/tasks/{task}"))


# --- Una tarea por equipo -----------------------------------------------------------------------


def test_one_task_per_asset_and_a_single_notice(app, team, project, assets):
    with app.app_context():
        tasks = create_tasks_from_assets(
            db.session.scalar(db.select(Proyecto)),
            " Renovar  ",
            [assets["NB-2"], assets["NB-1"]],
            due="2026-12-30",
            assignee_ids=[team["tec2"]["id"]],
            actor=who(team, "tec"),
        )
        db.session.commit()

        assert [task.titulo.split(" (")[0] for task in tasks] == ["Renovar NB-1", "Renovar NB-2"]
        assert {str(task.fecha_fin) for task in tasks} == {"2026-12-30"}
        assert db.session.scalar(db.select(db.func.count(TareaActivo.id))) == 2
        assert notice_types(team, "tec2") == ["TAREA_ASIGNADA"]
        assert "te asignó 2 tareas" in notices(team, "tec2")[0].mensaje


def test_what_the_assets_need(app, team, project, assets):
    with app.app_context():
        def create(what, ids, **data):
            return create_tasks_from_assets(
                db.session.scalar(db.select(Proyecto)),
                what,
                ids,
                actor=who(team, "tec"),
                **{"due": None, "assignee_ids": [], **data},
            )

        for what, ids, data, field in (
            ("", [assets["NB-1"]], {}, "titulo"),
            ("x" * 101, [assets["NB-1"]], {}, "titulo"),
            ("Renovar", [], {}, "equipos"),
            ("Renovar", list(range(1, 52)), {}, "equipos"),
            ("Renovar", [assets["NB-1"], 999999], {}, "equipos"),
            ("Renovar", [assets["NB-1"]], {"due": "nunca"}, "fecha_fin"),
            ("Renovar", [assets["NB-1"]], {"assignee_ids": [team["sup"]["id"], 0]}, "responsables"),
        ):
            with pytest.raises(ProjectDataError) as error:
                create(what, ids, **data)

            assert field in error.value.problems
            db.session.rollback()

        assert db.session.scalar(db.select(db.func.count(Tarea.id))) == 0


def test_the_screen_creates_for_all_the_listed_ones(app, client, team, project, assets):
    login(client, team["tec"])
    url = f"/projects/{project}/tasks/from-assets"
    page = client.get(f"{url}?q=nb").get_data(as_text=True)
    listed = re.findall(r'name="mostrados" value="(\d+)"', page)
    assert sorted(map(int, listed)) == sorted([assets["NB-1"], assets["NB-2"]])

    page = send(client, f"{url}?q=nb", titulo="", todos="si", mostrados=listed)
    assert "Escribe qué hay que hacer con cada equipo." in text(page)

    page = send(client, f"{url}?q=nb", titulo="Renovar", todos="si", mostrados=listed)
    assert "Se crearon 2 tareas, una por equipo." in text(page)
    assert "Renovar NB-1" in plain_text(page)

    page = send(client, url, titulo="Limpiar", equipos=[assets["IMP-1"]])
    assert "fue creada." in text(page)

    switch(client, team["sup"])
    assert client.get(url).status_code == 404


# --- Las tareas de ticket no se vinculan --------------------------------------------------------


def test_a_ticket_task_cannot_be_linked(app, client, team, number, project):
    login(client, team["tec"])
    send(client, f"/tickets/{number}/tasks/new", titulo="Una tarea del ticket")

    with app.app_context():
        own = db.session.scalar(db.select(Tarea.public_id).where(Tarea.ticket_id.is_not(None)))
        assert find_tasks_to_link(ticket_by_public_id(number), who(team, "admin"), "ticket") == []

    assert "no existe" in text(send(client, f"/tickets/{number}/project-tasks/add", tarea=own))
    assert client.get(f"/tickets/new?tarea={own}").status_code == 404


def test_every_pair_of_ids_that_do_not_match_is_a_404(app, client, team, number, task, catalog):
    other = make_ticket(app, catalog, team["req"]["id"])

    with app.app_context():
        link = connect(team, task, number).id
        second = new_task(team, load_task(task).proyecto).public_id
        assert db.session.scalar(db.select(db.func.count(Ticket.id))) == 2

    login(client, team["tec"])

    for path, last in product(
        (f"/tickets/{other}/project-tasks", f"/tasks/{second}/links/tickets", f"/tasks/{task}/links/assets"),
        (link, 0),
    ):
        assert client.get(f"{path}/{last}/remove").status_code == 404
