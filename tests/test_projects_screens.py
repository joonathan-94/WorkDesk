"""Las pantallas de los proyectos: quién entra, qué ofrecen y qué hace cada formulario."""

import re
from datetime import timedelta

import pytest

from src.workdesk.extensions import db
from src.workdesk.formatting import local_day
from src.workdesk.models import Proyecto, TipoProyecto
from src.workdesk.projects.service import (
    ACTIONS,
    change_state,
    set_archived,
    set_favorite,
)
from src.workdesk.sla.periods import current_time
from tests import group_helpers, project_helpers
from tests.project_helpers import (
    member_of,
    new_project,
    raw,
    roles_of,
    team_project,
    who,
)
from tests.test_pages_smoke import QueryCounter
from tests.ticket_helpers import login, plain_text, text

# Los fixtures compartidos se enlazan por nombre: pytest los busca en el módulo del test.
people = group_helpers.people
team = project_helpers.team


@pytest.fixture()
def private(app, team):
    """El número del proyecto privado de Diego (`tec`), con Valentina (`tec2`) como Miembro."""
    with app.app_context():
        return new_project(team, "tec", members=("tec2",)).public_id


def load(number) -> Proyecto:
    return db.session.scalar(db.select(Proyecto).where(Proyecto.public_id == number))


def cards(response) -> list[str]:
    return re.findall(r'project-card__name">([^<]+)<', text(response))


# --- Acceso -----------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("key", "status"),
    [("tec", 200), ("tec2", 200), ("admin", 200), ("sup", 404), ("req", 403)],
)
def test_who_opens_a_private_project(client, team, private, key, status):
    login(client, team[key])

    assert client.get(f"/projects/{private}").status_code == status


def test_a_project_that_does_not_exist_is_a_404(client, team):
    login(client, team["admin"])

    assert client.get("/projects/999999").status_code == 404
    assert client.get("/projects/99999999999999999999").status_code == 404


GET_MANAGED = ("edit", "settings", "status/start", "archive", "states/new")
POST_MANAGED = (
    *GET_MANAGED,
    "members/add",
    "members/{member}/role",
    "members/{member}/remove",
    "states/{state}/edit",
    "states/{state}/move",
    "states/{state}/deactivate",
    "states/{state}/activate",
)


def test_a_member_sees_the_project_but_does_not_manage_it(client, app, team, private):
    with app.app_context():
        project = load(private)
        ids = {"member": member_of(project, team, "tec").id, "state": project.estados_tarea[0].id}

    login(client, team["tec2"])
    page = text(client.get(f"/projects/{private}"))
    assert "Más acciones" not in page
    assert "Configuración" not in page

    for path in GET_MANAGED:
        assert client.get(f"/projects/{private}/{path}").status_code == 403, path

    for path in POST_MANAGED:
        if path == "settings":
            continue

        url = f"/projects/{private}/{path.format(**ids)}"
        assert client.post(url, data={"nombre": "x"}).status_code == 403, path


def test_only_the_administrator_deletes(client, team, private):
    login(client, team["tec"])
    assert "Eliminar proyecto" not in text(client.get(f"/projects/{private}"))
    assert client.post(f"/projects/{private}/delete").status_code == 403


def test_a_row_of_another_project_is_a_404(client, app, team, private):
    with app.app_context():
        other = new_project(team, "tec2", nombre="Ajeno")
        member, state = other.miembros_vigentes[0].id, other.estados_tarea[0].id

    login(client, team["admin"])

    for path in (f"members/{member}/role", f"members/{member}/remove", f"states/{state}/edit"):
        assert client.post(f"/projects/{private}/{path}").status_code == 404, path


def test_the_switch_hides_the_module_and_keeps_the_data(client, app, team, private):
    login(client, team["tec"])
    assert 'href="/projects"' in text(client.get("/dashboard"))

    app.config["PROJECTS_ENABLED"] = False
    assert 'href="/projects"' not in text(client.get("/dashboard"))

    for path in ("/projects", "/projects/new", f"/projects/{private}"):
        assert client.get(path).status_code == 404, path

    app.config["PROJECTS_ENABLED"] = True
    assert client.get(f"/projects/{private}").status_code == 200


# --- Portada ----------------------------------------------------------------------------------


@pytest.fixture()
def catalogue(app, team):
    """Proyectos de Marcela (`sup`) en cada situación."""
    with app.app_context():
        sup = who(team, "sup")
        today = local_day(current_time())

        def build(name, *actions, **changes):
            project = new_project(team, "sup", nombre=name, **changes)

            for slug in actions:
                change_state(project, ACTIONS[slug], actor=sup, reason="Motivo")

            return project

        build("Planificado", metodologia="KANBAN")
        build("Marcha", "start", fecha_fin=str(today))
        build("Tarde", "start", fecha_fin=str(today - timedelta(days=1)))
        build("Pausado", "start", "pause")
        build("Hecho", "start", "complete", fecha_fin=str(today - timedelta(days=1)))
        build("Descartado", "cancel")
        set_archived(build("Guardado"), True, actor=sup)
        set_favorite(build("Preferido"), True, user=sup)
        new_project(team, "sup2", nombre="Ajeno privado")
        team_project(team, "sup2", nombre="Del grupo")
        db.session.commit()


@pytest.mark.parametrize(
    ("query", "names"),
    [
        ("", ["Preferido", "Tarde", "Marcha", "Del grupo", "Planificado", "Pausado"]),
        ("vista=responsable", ["Preferido", "Tarde", "Marcha", "Planificado", "Pausado", "Hecho", "Descartado"]),
        ("vista=favoritos", ["Preferido"]),
        ("vista=atrasados", ["Tarde"]),
        ("vista=terminados", ["Hecho", "Descartado"]),
        ("vista=archivados", ["Guardado"]),
        ("vista=inventada&estado=XX&tipo=abc&responsable=99999999999999999999&estado=EN_PAUSA", None),
        ("estado=EN_PAUSA", ["Pausado"]),
        ("metodologia=KANBAN", ["Planificado"]),
        ("visibilidad=DE_EQUIPO", ["Del grupo"]),
        ("q=MARCH", ["Marcha"]),
        ("q=%25", []),
    ],
)
def test_the_views_and_filters(client, team, catalogue, query, names):
    login(client, team["sup"])
    response = client.get(f"/projects?{query}")

    assert response.status_code == 200

    if names is not None:
        assert cards(response) == names


def test_searching_by_number(client, app, team, catalogue):
    with app.app_context():
        number = db.session.scalar(
            db.select(Proyecto.public_id).where(Proyecto.nombre == "Marcha")
        )

    login(client, team["sup"])
    assert cards(client.get(f"/projects?q=p-{number}")) == ["Marcha"]


def test_filtering_by_type_and_lead(client, app, team, catalogue):
    with app.app_context():
        kind = db.session.scalar(db.select(TipoProyecto.id).where(TipoProyecto.codigo == "TI"))
        new_project(team, "sup", nombre="De TI", tipo_id=str(kind))

    login(client, team["sup"])
    assert cards(client.get(f"/projects?tipo={kind}")) == ["De TI"]
    assert cards(client.get(f"/projects?responsable={team['sup2']['id']}")) == ["Del grupo"]


def test_the_totals_only_count_what_the_person_sees(client, team, catalogue):
    login(client, team["sup"])
    values = re.findall(r'kpi-value">(\d+)<', text(client.get("/projects")))
    # En curso, por empezar (los dos suyos y el del grupo), en pausa y atrasados.
    assert values == ["2", "3", "1", "1"]

    login_as_technician = client.post("/logout")
    assert login_as_technician.status_code == 302
    login(client, team["tec"])
    page = client.get("/projects")
    assert re.findall(r'kpi-value">(\d+)<', text(page)) == ["0", "0", "0", "0"]
    assert "Todavía no tienes proyectos abiertos." in text(page)


def test_the_pages_of_the_list(client, app, team):
    with app.app_context():
        for index in range(13):
            new_project(team, nombre=f"Proyecto {index}")

    login(client, team["tec"])
    assert len(cards(client.get("/projects"))) == 12
    assert len(cards(client.get("/projects?page=2"))) == 1


def test_the_number_of_queries_does_not_grow_with_the_projects(client, app, team):
    everyone = ("tec2", "sup", "sup2", "admin")

    with app.app_context():
        numbers = [new_project(team, "tec", everyone, nombre=f"P {i}").public_id for i in range(12)]

    login(client, team["tec"])
    client.get("/projects")

    for path, budget in (
        ("/projects", 12),
        (f"/projects/{numbers[0]}", 12),
        (f"/projects/{numbers[0]}/settings", 14),
    ):
        with app.app_context(), QueryCounter() as counter:
            assert client.get(path).status_code == 200

        assert counter.count <= budget, (path, counter.count)


# --- Alta y edición ---------------------------------------------------------------------------


def test_creating_a_project_from_the_form(client, app, team):
    login(client, team["tec"])
    page = text(client.get("/projects/new"))
    assert 'name="visibilidad"' not in page
    assert "Diego Soto (tec1)" not in page  # quien lo crea ya participa

    response = client.post(
        "/projects/new",
        data={**raw(nombre="<b>Red</b>"), "miembros": [team["tec2"]["id"], "abc"]},
        follow_redirects=True,
    )

    assert "&lt;b&gt;Red&lt;/b&gt;" in text(response)
    assert "<b>Red</b>" not in text(response)

    with app.app_context():
        (project,) = db.session.scalars(db.select(Proyecto)).all()
        assert roles_of(project) == {"tec1": "RESPONSABLE", "tec2": "MIEMBRO"}


def test_the_form_keeps_what_was_written_and_says_what_is_wrong(client, team):
    login(client, team["sup"])
    response = client.post(
        "/projects/new",
        data={"nombre": "", "objetivo": "Mi objetivo", "visibilidad": "DE_EQUIPO", "miembros": team["tec"]["id"]},
    )
    page = text(response)

    assert response.status_code == 200
    assert "Escribe el nombre del proyecto." in page
    assert "Elige una forma de trabajo." in page
    assert "Elige el grupo del proyecto." in page
    assert "Mi objetivo" in page
    assert re.search(rf'value="{team["tec"]["id"]}"\s+checked', page)


def test_a_technician_cannot_force_a_team_project(client, app, team):
    login(client, team["tec"])
    response = client.post(
        "/projects/new",
        data=raw(visibilidad="DE_EQUIPO", grupo_id=str(team["group_id"])),
    )

    assert response.status_code == 200

    with app.app_context():
        assert db.session.scalar(db.select(db.func.count(Proyecto.id))) == 0


def test_editing_and_the_conflict_with_another_person(client, app, team, private):
    login(client, team["tec"])
    url = f"/projects/{private}/edit"
    assert 'name="version" value="1"' in text(client.get(url))

    ok = client.post(url, data={**raw(nombre="Nuevo nombre"), "version": 1}, follow_redirects=True)
    assert "Los datos del proyecto se actualizaron." in text(ok)

    late = client.post(url, data={**raw(nombre="Pisado"), "version": 1}, follow_redirects=True)
    assert "Otra persona cambió este proyecto" in text(late)

    with app.app_context():
        assert load(private).nombre == "Nuevo nombre"


def test_leaving_a_project_goes_back_to_the_list(client, app, team):
    """Un Supervisor que cambia el grupo del proyecto a uno que no supervisa deja de verlo."""
    from tests.group_helpers import new_group

    with app.app_context():
        number = team_project(team, "admin").public_id
        other = new_group(team, "Soporte Terreno").id

    login(client, team["sup"])
    response = client.post(
        f"/projects/{number}/edit",
        data={**raw(visibilidad="DE_EQUIPO", grupo_id=str(other)), "version": 1},
    )

    assert response.location == "/projects"


# --- Acciones ---------------------------------------------------------------------------------


def test_the_state_changes_from_the_screens(client, app, team, private):
    login(client, team["tec"])
    url = f"/projects/{private}"
    page = text(client.get(url))
    assert f'href="{url}/status/start"' in page
    assert f'href="{url}/status/complete"' not in page

    assert "data-confirm" in text(client.get(f"{url}/status/start"))
    client.post(f"{url}/status/start")
    assert "Escribe el motivo." in text(client.post(f"{url}/status/cancel", data={"motivo": " "}))

    done = client.post(
        f"{url}/status/cancel", data={"motivo": "Sin presupuesto"}, follow_redirects=True
    )
    assert "Motivo: Sin presupuesto" in text(done)
    assert f'href="{url}/edit"' not in text(done)

    for path in ("edit", "status/pause", "states/new"):
        assert client.get(f"{url}/{path}").status_code == 302, path

    assert client.get(f"{url}/status/volar").status_code == 404


def test_archiving_and_deleting(client, app, team, private):
    login(client, team["admin"])
    url = f"/projects/{private}"

    client.post(f"{url}/archive")
    assert "Archivado el" in plain_text(client.get(url))
    assert client.get(f"{url}/archive").status_code == 302
    client.post(f"{url}/unarchive")
    assert client.get(f"{url}/unarchive").status_code == 302

    response = client.post(f"{url}/delete", follow_redirects=True)
    assert "se eliminó" in text(response)
    assert client.get(url).status_code == 404


def test_the_star(client, team, private):
    login(client, team["tec2"])
    url = f"/projects/{private}"

    assert "Quitar de favoritos" in text(
        client.post(f"{url}/favorite", data={"valor": "si"}, follow_redirects=True)
    )
    assert "Agregar a favoritos" in text(
        client.post(f"{url}/favorite", data={"valor": "no"}, follow_redirects=True)
    )


# --- Configuración ----------------------------------------------------------------------------


def test_managing_the_people(client, app, team, private):
    login(client, team["tec"])
    url = f"/projects/{private}"
    page = text(client.get(f"{url}/settings"))
    assert "Lorena Torres" not in page  # el Solicitante no puede participar

    added = client.post(
        f"{url}/members/add",
        data={"usuario": team["sup"]["id"], "papel": "RESPONSABLE"},
        follow_redirects=True,
    )
    assert "Marcela Rojas participa en el proyecto." in text(added)

    with app.app_context():
        project = load(private)
        sup, tec = (member_of(project, team, key).id for key in ("sup", "tec"))

    changed = client.post(
        f"{url}/members/{sup}/role", data={"valor": "MIEMBRO"}, follow_redirects=True
    )
    assert "Se cambió el papel de Marcela Rojas." in text(changed)

    # Es otra vez el único Responsable: no se puede quitar.
    refused = client.post(f"{url}/members/{tec}/remove", follow_redirects=True)
    assert "Siempre debe quedar un Responsable" in text(refused)


def test_leading_is_only_offered_to_whoever_can(client, app, team):
    with app.app_context():
        project = team_project(team, "sup", members=("tec", "sup2"))
        number = project.public_id

    login(client, team["sup"])
    page = text(client.get(f"/projects/{number}/settings"))

    assert "Hacer Responsable a Matías Fuentes" in page
    assert "Hacer Responsable a Diego Soto" not in page
    assert "Quitar a Diego Soto" in page


def test_leaving_the_project_yourself(client, app, team, private):
    with app.app_context():
        project = load(private)
        from tests.project_helpers import join

        join(team, project, "sup", "RESPONSABLE")
        mine = member_of(project, team, "tec").id

    login(client, team["tec"])
    response = client.post(f"/projects/{private}/members/{mine}/remove")

    assert response.location == "/projects"
    assert client.get(f"/projects/{private}").status_code == 404


def test_managing_the_states(client, app, team, private):
    login(client, team["tec"])
    url = f"/projects/{private}"

    response = client.post(
        f"{url}/states/new",
        data={"nombre": "En espera", "categoria": "EN_CURSO", "tono": "orange", "limite_en_curso": "2"},
        follow_redirects=True,
    )
    assert "hasta 2 tareas" in text(response)

    wrong = client.post(
        f"{url}/states/new",
        data={"nombre": "Hecha", "categoria": "HECHA", "tono": "green", "limite_en_curso": "dos"},
    )
    assert "Ingresa un número entero." in text(wrong)

    with app.app_context():
        states = {s.nombre: s.id for s in load(private).estados_tarea}

    pending = states["Pendiente"]
    client.post(f"{url}/states/{pending}/move", data={"valor": "abajo"})

    with app.app_context():
        assert [s.nombre for s in load(private).estados_tarea][:2] == ["Por hacer", "Pendiente"]

    client.post(f"{url}/states/{pending}/edit", data={"nombre": "Ideas", "tono": "slate"})
    client.post(f"{url}/states/{pending}/deactivate")
    page = text(client.get(f"{url}/settings"))
    assert "Desactivados" in page
    assert f"/states/{states['Hecha']}/deactivate" not in page  # es la única «Hecha»

    back = client.post(f"{url}/states/{pending}/activate", follow_redirects=True)
    assert "«Ideas» volvió a estar en uso" in text(back)


def test_an_archived_project_offers_nothing_to_change(client, app, team, private):
    with app.app_context():
        set_archived(load(private), True, actor=who(team, "tec"))
        db.session.commit()

    login(client, team["tec"])
    page = text(client.get(f"/projects/{private}/settings"))

    assert "/members/add" not in page
    assert "/states/" not in page


# --- Tipos de proyecto ------------------------------------------------------------------------


def test_the_project_types_are_a_catalogue(client, app, team):
    login(client, team["admin"])
    url = "/admin/project-types"
    assert "Logística" in text(client.get(url))

    created = client.post(f"{url}/new", data={"nombre": "Eventos", "orden": "9"}, follow_redirects=True)
    assert "El tipo de proyecto «Eventos» fue creado." in text(created)
    assert "Ya existe un tipo de proyecto" in text(client.post(f"{url}/new", data={"nombre": "eventos"}))

    with app.app_context():
        kind = db.session.scalar(db.select(TipoProyecto.id).where(TipoProyecto.nombre == "Eventos"))

    client.post(f"{url}/{kind}/edit", data={"nombre": "Ferias", "orden": "9"})
    # La página a la que vuelve ya muestra el aviso, que nombra el tipo.
    client.post(f"{url}/{kind}/deactivate", follow_redirects=True)
    assert "Ferias" not in text(client.get("/projects/new"))
    client.post(f"{url}/{kind}/activate", follow_redirects=True)
    assert "Ferias" in text(client.get("/projects/new"))
