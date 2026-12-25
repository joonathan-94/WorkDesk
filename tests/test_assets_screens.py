"""Las pantallas de los activos: quién entra, qué muestran y qué guardan (RN-186)."""

import re

import pytest

from src.workdesk.assets.service import assign_asset, create_asset
from src.workdesk.extensions import db
from src.workdesk.models import Activo, User
from tests.test_assets_service import raw
from tests.ticket_helpers import login, text


@pytest.fixture()
def laptop(app, make_user):
    """Un notebook que tiene Ana, con datos que solo debe ver el personal."""
    actor_id = make_user("ADMINISTRADOR", "admin_activos")["id"]
    ana = make_user("SOLICITANTE", "ana", nombre="Ana", apellido="Rojas")
    beto = make_user("SOLICITANTE", "beto", nombre="Beto", apellido="Soto")

    with app.app_context():
        actor = db.session.get(User, actor_id)
        asset = create_asset(
            raw(
                marca="Dell",
                numero_serie="SER-77",
                direccion_ip="10.0.0.7",
                observaciones="Teclado gastado",
            ),
            actor=actor,
        )
        assignment = assign_asset(asset, ana["id"], actor=actor, seen_assignment_id=None)
        db.session.commit()

        return {"id": asset.id, "assignment": assignment.id, "ana": ana, "beto": beto}


def sign_in(client, make_user, role="TECNICO"):
    login(client, make_user(role, "personal"))


def test_a_person_only_sees_their_own_equipment_and_nothing_internal(client, laptop):
    login(client, laptop["ana"])
    page = text(client.get("/account"))

    assert "Mis equipos" in page and "NB-001" in page and "SER-77" in page
    assert "Teclado gastado" not in page and "10.0.0.7" not in page
    assert client.get("/assets").status_code == 403
    assert client.get(f"/assets/{laptop['id']}").status_code == 403


def test_someone_else_does_not_see_that_equipment(client, laptop):
    login(client, laptop["beto"])
    page = text(client.get("/account"))

    assert "Mis equipos" not in page and "NB-001" not in page


def test_the_staff_sees_the_list_and_the_whole_record(client, make_user, laptop):
    sign_in(client, make_user)
    listing = text(client.get("/assets?q=rojas"))
    detail = text(client.get(f"/assets/{laptop['id']}"))

    assert "NB-001" in listing and "Ana Rojas" in listing and "1 activo" in listing
    assert "No se encontraron activos" in text(client.get("/assets?q=nada"))

    for shown in ("Teclado gastado", "10.0.0.7", "SER-77", "Ana Rojas", "Registrar devolución"):
        assert shown in detail, shown


@pytest.mark.parametrize(("role", "allowed"), [("TECNICO", False), ("SUPERVISOR", True)])
def test_only_supervision_retires_an_asset(app, client, make_user, laptop, role, allowed):
    sign_in(client, make_user, role)
    url = f"/assets/{laptop['id']}/retire"

    assert ("Dar de baja" in text(client.get(f"/assets/{laptop['id']}"))) is allowed
    assert client.post(url).status_code == (302 if allowed else 403)

    with app.app_context():
        assert db.session.get(Activo, laptop["id"]).activo is not allowed


def test_creating_shows_every_problem_and_keeps_what_was_written(app, client, make_user):
    sign_in(client, make_user)
    page = client.post(
        "/assets/new",
        data=raw(codigo="", marca="Dell", direccion_ip="hola", vida_util_meses="mucho"),
    ).get_data(as_text=True)

    assert "Ingresa el código de inventario." in page
    assert "dirección IP válida" in page
    assert "Usa un número entero" in page
    assert 'value="Dell"' in page and 'value="hola"' in page and 'value="mucho"' in page

    response = client.post("/assets/new", data=raw(marca="Dell"))

    assert response.status_code == 302

    repeated = client.post("/assets/new", data=raw(codigo="nb-001")).get_data(as_text=True)

    assert "Ya existe un activo con ese código." in repeated


def test_editing_saves_and_a_stale_version_changes_nothing(app, client, make_user, laptop):
    sign_in(client, make_user)
    url = f"/assets/{laptop['id']}/edit"
    page = client.get(url).get_data(as_text=True)

    assert 'value="SER-77"' in page
    assert re.search(r'value="PORTATIL"\s+selected', page)

    data = raw(marca="HP", numero_serie="SER-77")
    client.post(url, data={**data, "version": "1"})
    answer = client.post(url, data={**data, "marca": "Lenovo", "version": "1"}, follow_redirects=True)

    assert "Otra persona modificó este activo" in text(answer)

    with app.app_context():
        assert db.session.get(Activo, laptop["id"]).marca == "HP"


def test_reassigning_and_returning_from_the_record(app, client, make_user, laptop):
    sign_in(client, make_user)
    base = f"/assets/{laptop['id']}"
    data = {"usuario": laptop["beto"]["id"], "asignacion": laptop["assignment"]}

    assert "asignado a Beto Soto" in text(
        client.post(f"{base}/assign", data=data, follow_redirects=True)
    )
    # La misma página, enviada otra vez: ya no describe lo que hay.
    assert "Otra persona cambió la asignación" in text(
        client.post(f"{base}/assign", data=data, follow_redirects=True)
    )

    confirmation = client.get(f"{base}/return").get_data(as_text=True)
    seen = re.search(r'name="asignacion" value="(\d+)"', confirmation).group(1)

    assert "Beto Soto deja de tener" in confirmation

    answer = text(
        client.post(f"{base}/return", data={"asignacion": seen, "motivo": "Renuncia"}, follow_redirects=True)
    )

    assert "el activo está disponible" in answer and "Renuncia" in answer
    assert "no está asignado a nadie" in text(client.get(f"{base}/return", follow_redirects=True))


def test_a_retired_asset_is_read_only(client, make_user, laptop):
    sign_in(client, make_user, "ADMINISTRADOR")
    base = f"/assets/{laptop['id']}"
    client.post(f"{base}/retire", data={"motivo": "Robo"})
    page = text(client.get(base))

    assert "Dado de baja" in page and "Reactivar" in page and "Reasignar" not in page
    assert "primero hay que reactivarlo" in text(client.get(f"{base}/edit", follow_redirects=True))
    assert "NB-001" not in text(client.get("/assets"))

    client.post(f"{base}/restore")

    assert "Disponible" in text(client.get(base))


def test_a_missing_asset_and_strange_parameters_never_break_a_page(client, make_user):
    sign_in(client, make_user, "ADMINISTRADOR")

    for path in ("", "/edit", "/return", "/retire", "/restore"):
        assert client.get(f"/assets/999999{path}").status_code == 404

    strange = "/assets?tipo=X&condicion=Y&asignacion=Z&ubicacion=99999999999999999999&estado=W&page=-4"

    assert client.get(strange).status_code == 200
