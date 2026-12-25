"""Los equipos vinculados a un ticket (`v1.2.0`, entrega 3; EVO-18; docs/06, RN-188)."""

import re

import pytest

from src.workdesk.assets.service import assign_asset, create_asset, retire_asset
from src.workdesk.extensions import db
from src.workdesk.models import Activo, TicketAsset, TicketEvent, User
from src.workdesk.tickets.asset_links import (
    link_asset,
    list_asset_links,
    suggested_assets,
    unlink_asset,
)
from src.workdesk.tickets.history import describe_history_changes
from src.workdesk.tickets.service import TicketRuleError, list_ticket_history
from tests.test_assets_service import raw
from tests.ticket_helpers import (
    login,
    make_ticket,
    run_in_threads,
    set_state,
    text,
    ticket_by_public_id,
)


@pytest.fixture()
def people(make_user, catalog):
    return {
        "tecnico": make_user("TECNICO", "tecnico"),
        "ana": make_user("SOLICITANTE", "ana", nombre="Ana", apellido="Rojas"),
        "beto": make_user("SOLICITANTE", "beto", nombre="Beto", apellido="Soto"),
    }


@pytest.fixture()
def number(app, catalog, people):
    return make_ticket(app, catalog, people["ana"]["id"], requester_ids=[people["ana"]["id"]])


@pytest.fixture()
def assets(app, people):
    """`NB-ANA` lo tiene Ana, `NB-BETO` lo tiene Beto e `IMP-1` no es de nadie."""
    with app.app_context():
        actor = db.session.get(User, people["tecnico"]["id"])
        found = {}

        for code, kind, holder in (
            ("NB-ANA", "PORTATIL", "ana"),
            ("NB-BETO", "PORTATIL", "beto"),
            ("IMP-1", "IMPRESORA", None),
        ):
            asset = create_asset(raw(codigo=code, tipo=kind), actor=actor)
            found[code] = asset.id

            if holder:
                assign_asset(asset, people[holder]["id"], actor=actor, seen_assignment_id=None)

        db.session.commit()

        return found


def actor(people):
    return db.session.get(User, people["tecnico"]["id"])


def link(app, people, number, asset_id):
    with app.app_context():
        created = link_asset(ticket_by_public_id(number), asset_id, actor=actor(people))
        db.session.commit()

        return created.id


def events(app, number, viewer_id):
    with app.app_context():
        return [
            (e.tipo_evento, describe_history_changes(e))
            for e in list_ticket_history(ticket_by_public_id(number), db.session.get(User, viewer_id))
        ]


# --- El servicio ----------------------------------------------------------------------------


def test_linking_and_unlinking_leave_internal_events_and_do_not_touch_the_ticket(app, people, number, assets):
    with app.app_context():
        ticket = ticket_by_public_id(number)
        before = (ticket.version, ticket.fecha_actualizacion)

    link_id = link(app, people, number, assets["NB-ANA"])

    with app.app_context():
        unlink_asset(ticket_by_public_id(number), link_id, actor=actor(people))
        db.session.commit()
        ticket = ticket_by_public_id(number)

        assert (ticket.version, ticket.fecha_actualizacion) == before
        assert list_asset_links(ticket) == []

        with pytest.raises(TicketRuleError, match="ya no está vinculado"):
            unlink_asset(ticket, link_id, actor=actor(people))

    line = ["Equipo: «NB-ANA» (Notebook)"]
    staff = events(app, number, people["tecnico"]["id"])

    assert (TicketEvent.ACTIVO_VINCULADO, line) in staff
    assert (TicketEvent.ACTIVO_DESVINCULADO, line) in staff
    assert "ACTIVO" not in str(events(app, number, people["ana"]["id"]))


def test_the_suggestions_are_what_the_requesters_have_and_is_not_linked_yet(app, people, number, assets):
    def suggested():
        with app.app_context():
            ticket = ticket_by_public_id(number)

            return [a.codigo for a in suggested_assets(ticket, list_asset_links(ticket))]

    assert suggested() == ["NB-ANA"]

    link(app, people, number, assets["NB-ANA"])

    assert suggested() == []


def test_the_same_asset_is_linked_once_even_at_the_same_time(app, people, number, assets):
    asset_id = assets["IMP-1"]

    def task():
        return link(app, people, number, asset_id)

    results = run_in_threads(app, [task, task])

    assert sorted(results) == ["Ese equipo ya está vinculado a este ticket.", "ok"]

    with app.app_context():
        assert db.session.scalar(db.select(db.func.count(TicketAsset.id))) == 1


def test_a_retired_or_missing_asset_cannot_be_linked_but_an_old_link_stays(app, people, number, assets):
    link(app, people, number, assets["IMP-1"])

    with app.app_context():
        for code in ("IMP-1", "NB-ANA"):
            retire_asset(db.session.get(Activo, assets[code]), actor=actor(people))

        db.session.commit()

    for asset_id in (assets["NB-ANA"], 999_999):
        with pytest.raises(TicketRuleError, match="no está disponible"):
            link(app, people, number, asset_id)

    with app.app_context():
        assert [found.activo.codigo for found in list_asset_links(ticket_by_public_id(number))] == ["IMP-1"]


def test_a_requester_cannot_link_from_the_service(app, people, number, assets):
    with app.app_context(), pytest.raises(PermissionError):
        link_asset(
            ticket_by_public_id(number), assets["NB-ANA"], actor=db.session.get(User, people["ana"]["id"])
        )


# --- Las pantallas --------------------------------------------------------------------------


def test_the_staff_links_the_requesters_equipment_with_one_click(client, people, number, assets):
    login(client, people["tecnico"])
    page = text(client.get(f"/tickets/{number}"))

    assert "De quien lo solicita" in page and "NB-ANA" in page
    assert "NB-BETO" not in page and "IMP-1" not in page

    response = client.post(
        f"/tickets/{number}/assets/add", data={"activo": assets["NB-ANA"], "volver": "detalle"}
    )

    assert response.headers["Location"].endswith(f"/tickets/{number}")

    page = text(client.get(f"/tickets/{number}"))

    assert "Equipo vinculado al ticket." in page and "De quien lo solicita" not in page


def test_any_equipment_can_be_found_linked_and_removed(client, people, number, assets):
    login(client, people["tecnico"])
    base = f"/tickets/{number}/assets"

    assert "Vincular IMP-1" in text(client.get(f"{base}?q=imp"))
    # También por quién lo tiene, que se muestra para no equivocarse.
    assert "Beto Soto" in text(client.get(f"{base}?q=soto"))
    assert client.post(f"{base}/add", data={"activo": assets["IMP-1"]}).headers["Location"].endswith(base)

    page = client.get(f"{base}?q=imp").get_data(as_text=True)

    assert "No hay equipos para vincular con «imp»" in page

    remove = re.search(rf'{base}/\d+/remove', page).group(0)

    assert "dejará de aparecer" in client.get(remove).get_data(as_text=True)
    assert "Equipo desvinculado" in text(client.post(remove, follow_redirects=True))
    assert client.get(remove).status_code == 404


def test_a_closed_ticket_can_still_be_linked(app, client, people, number, assets):
    set_state(app, number, "CERRADO")
    login(client, people["tecnico"])
    client.post(f"/tickets/{number}/assets/add", data={"activo": assets["IMP-1"], "volver": "detalle"})

    assert "IMP-1" in text(client.get(f"/tickets/{number}"))


def test_the_requester_sees_nothing_of_it(app, client, people, number, assets):
    link(app, people, number, assets["IMP-1"])
    login(client, people["ana"])
    page = text(client.get(f"/tickets/{number}"))

    assert "IMP-1" not in page and "NB-ANA" not in page and "quipo vinculado" not in page
    assert client.get(f"/tickets/{number}/assets").status_code == 403
    assert client.post(f"/tickets/{number}/assets/add", data={"activo": assets["NB-ANA"]}).status_code == 403


def test_a_link_of_another_ticket_and_strange_values_are_harmless(app, client, catalog, people, number, assets):
    other = make_ticket(app, catalog, people["beto"]["id"], requester_ids=[people["beto"]["id"]])
    link_id = link(app, people, other, assets["IMP-1"])
    login(client, people["tecnico"])

    assert client.get(f"/tickets/{number}/assets/{link_id}/remove").status_code == 404

    for value in ("", "x", "9" * 30):
        answer = client.post(f"/tickets/{number}/assets/add", data={"activo": value}, follow_redirects=True)

        assert "No se pudo vincular el equipo." in text(answer)
