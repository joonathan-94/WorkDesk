"""Relaciones entre tickets: relacionar y quitar (docs/06, RN-162; docs/09, 19).

Agregar una relación (también con dos hilos a la vez), quitarla y lo que el servicio
rechaza. Comparte ayudantes con los módulos hermanos (`tests/relation_helpers.py`).
"""

import threading

import pytest

from src.workdesk.extensions import db
from src.workdesk.models import TicketRelation
from src.workdesk.tickets.relations import (
    KIND_RELATED,
    MAX_RELATION_COMMENT_LENGTH,
    add_relation,
    list_relations,
    remove_relation,
)
from src.workdesk.tickets.service import TicketRuleError
from src.workdesk.tickets.versioning import TicketClosedError
from tests import relation_helpers
from tests.relation_helpers import (
    add,
    all_relations,
    duplicate,
    relation_events,
    remove,
)
from tests.ticket_helpers import person, set_state, ticket_by_public_id

# Los fixtures compartidos se enlazan por nombre: pytest los busca en el módulo del test.
pair = relation_helpers.pair
requester = relation_helpers.requester
tech = relation_helpers.tech
trio = relation_helpers.trio


@pytest.fixture()
def supervisor(make_user, catalog):
    return make_user("SUPERVISOR", username="supervisor")


# --- Relacionar ------------------------------------------------------------------


def test_relating_stores_the_pair_normalized_whichever_side_acts(
    app,
    tech,
    pair,
):
    a, b = pair

    with app.app_context():
        # Desde el ticket de id mayor.
        relation = add(b, a, tech["id"], comment="  Mismo cliente.  ")
        low, high = sorted((ticket_by_public_id(a).id, ticket_by_public_id(b).id))

        assert (relation.ticket_origen_id, relation.ticket_destino_id) == (low, high)
        assert relation.tipo.codigo == "RELACIONADO"
        assert relation.comentario == "Mismo cliente."
        assert relation.usuario_creacion_id == tech["id"]
        assert relation.activo and relation.fecha_creacion is not None


def test_relating_records_one_internal_event_on_the_acting_ticket(
    app,
    tech,
    pair,
):
    a, b = pair

    with app.app_context():
        relation = add(a, f"#{b}", tech["id"])
        (event,) = relation_events(a)

        assert event.tipo_evento == "RELACION_AGREGADA"
        assert event.visibilidad == "INTERNO"
        assert event.actor_usuario_id == tech["id"]
        assert event.valor_nuevo == {
            "relacion_id": relation.id,
            "tipo": "RELACIONADO",
            "ticket": b,
            "titulo": "Ticket B",
        }
        assert event.contexto == {"relacion_id": relation.id}
        # El otro ticket no recibe el evento: su tarjeta lee la relación.
        assert relation_events(b) == []


def test_relating_does_not_touch_the_versions(app, tech, pair):
    a, b = pair

    with app.app_context():
        before = (ticket_by_public_id(a).version, ticket_by_public_id(b).version)
        add(a, b, tech["id"])

        assert (ticket_by_public_id(a).version, ticket_by_public_id(b).version) == before
        assert ticket_by_public_id(a).fecha_modificacion is None


def test_both_tickets_list_the_relation(app, tech, pair):
    a, b = pair

    with app.app_context():
        add(a, b, tech["id"])

        (from_a,) = list_relations(ticket_by_public_id(a))
        (from_b,) = list_relations(ticket_by_public_id(b))

        assert (from_a.kind, from_a.other.public_id) == (KIND_RELATED, b)
        assert (from_b.kind, from_b.other.public_id) == (KIND_RELATED, a)
        assert from_a.relation.id == from_b.relation.id
        assert from_a.removable


def test_a_ticket_cannot_be_related_to_itself(app, tech, pair):
    with app.app_context(), pytest.raises(TicketRuleError, match="consigo mismo"):
        add(pair[0], pair[0], tech["id"])


def test_relating_needs_an_existing_ticket(app, tech, pair):
    with app.app_context():
        with pytest.raises(TicketRuleError, match="No existe el ticket #99999"):
            add(pair[0], "99999", tech["id"])

        with pytest.raises(TicketRuleError, match="número del ticket"):
            add(pair[0], "abc", tech["id"])


def test_the_same_pair_cannot_be_related_twice_from_either_side(app, tech, pair):
    a, b = pair

    with app.app_context():
        add(a, b, tech["id"])

        for acting, other in ((a, b), (b, a)):
            with pytest.raises(TicketRuleError, match="ya están relacionados"):
                add(acting, other, tech["id"])

            db.session.rollback()

        assert len(all_relations(active=True)) == 1


def test_a_pair_already_linked_as_duplicate_is_not_related_again(
    app,
    tech,
    pair,
):
    a, b = pair

    with app.app_context():
        duplicate(a, b, tech["id"])

        with pytest.raises(TicketRuleError, match="vinculados como duplicado"):
            add(b, a, tech["id"])


def test_the_comment_has_a_limit(app, tech, trio):
    a, b, c = trio

    with app.app_context():
        add(a, b, tech["id"], comment="x" * MAX_RELATION_COMMENT_LENGTH)

        with pytest.raises(TicketRuleError, match="500"):
            add(a, c, tech["id"], comment="x" * (MAX_RELATION_COMMENT_LENGTH + 1))


def test_a_closed_ticket_cannot_acquire_relations_but_can_be_the_other_side(
    app,
    tech,
    trio,
):
    a, b, c = trio
    set_state(app, b, "CERRADO")
    set_state(app, c, "CERRADO")

    with app.app_context():
        # El otro ticket puede estar cerrado.
        add(a, b, tech["id"])

        assert ticket_by_public_id(b).estado.codigo == "CERRADO"

        # Pero no se actúa desde un ticket cerrado.
        with pytest.raises(TicketClosedError):
            add(c, a, tech["id"])


def test_an_inactive_actor_cannot_relate(app, make_user, pair):
    inactive = make_user("TECNICO", username="inactivo", activo=False)

    with app.app_context(), pytest.raises(TicketRuleError, match="no está activo"):
        add(pair[0], pair[1], inactive["id"])


def test_the_service_does_not_commit(app, tech, pair):
    a, b = pair

    with app.app_context():
        add_relation(ticket_by_public_id(a), b, actor=person(tech["id"]))
        db.session.rollback()

        assert all_relations() == []
        assert relation_events(a) == []


# --- Quitar ----------------------------------------------------------------------


def test_removing_a_relation_deactivates_it_and_keeps_it_as_history(
    app,
    supervisor,
    tech,
    pair,
):
    a, b = pair

    with app.app_context():
        relation = add(a, b, tech["id"])
        remove(a, relation.id, supervisor["id"])

        stored = db.session.get(TicketRelation, relation.id)

        assert stored.activo is False
        assert stored.fecha_desactivacion is not None
        assert stored.usuario_desactivacion_id == supervisor["id"]
        assert list_relations(ticket_by_public_id(a)) == []
        assert list_relations(ticket_by_public_id(b)) == []

        removal = relation_events(a)[-1]

        assert removal.tipo_evento == "RELACION_ELIMINADA"
        assert removal.visibilidad == "INTERNO"
        assert removal.valor_anterior["ticket"] == b
        assert removal.contexto == {"relacion_id": relation.id}


def test_a_removed_relation_can_be_established_again(app, tech, pair):
    a, b = pair

    with app.app_context():
        first = add(a, b, tech["id"])
        remove(a, first.id, tech["id"])
        second = add(b, a, tech["id"])

        assert second.id != first.id
        assert len(all_relations()) == 2
        assert len(all_relations(active=True)) == 1


def test_a_relation_can_be_removed_from_the_other_ticket(app, tech, pair):
    a, b = pair

    with app.app_context():
        relation = add(a, b, tech["id"])
        remove(b, relation.id, tech["id"])

        assert db.session.get(TicketRelation, relation.id).activo is False
        assert relation_events(b)[-1].tipo_evento == "RELACION_ELIMINADA"


def test_removing_rejects_unknown_foreign_or_removed_relations(
    app,
    tech,
    trio,
):
    a, b, c = trio

    with app.app_context():
        between_b_and_c = add(b, c, tech["id"])

        for relation_id in (999999, between_b_and_c.id):
            with pytest.raises(TicketRuleError, match="ya no existe"):
                remove(a, relation_id, tech["id"])

            db.session.rollback()

        remove(b, between_b_and_c.id, tech["id"])

        with pytest.raises(TicketRuleError, match="ya no existe"):
            remove(b, between_b_and_c.id, tech["id"])


def test_a_closed_ticket_cannot_remove_relations(app, tech, pair):
    a, b = pair

    with app.app_context():
        relation_id = add(a, b, tech["id"]).id

    set_state(app, a, "CERRADO")

    with app.app_context(), pytest.raises(TicketClosedError):
        remove(a, relation_id, tech["id"])


def test_two_people_removing_the_same_relation_at_once_remove_it_once(
    app,
    make_user,
    tech,
    pair,
):
    other = make_user("SUPERVISOR", username="otro")
    a, b = pair

    with app.app_context():
        relation_id = add(a, b, tech["id"]).id

    barrier = threading.Barrier(2)
    outcomes = []

    def attempt(public_id, user_id):
        with app.app_context():
            ticket = ticket_by_public_id(public_id)
            actor = person(user_id)
            barrier.wait(timeout=10)

            try:
                remove_relation(ticket, relation_id, actor=actor)
                db.session.commit()
                outcomes.append("ok")
            except TicketRuleError as error:
                db.session.rollback()
                outcomes.append(str(error))
            finally:
                db.session.remove()

    threads = [
        threading.Thread(target=attempt, args=(a, tech["id"])),
        threading.Thread(target=attempt, args=(b, other["id"])),
    ]

    for thread in threads:
        thread.start()

    for thread in threads:
        thread.join(timeout=30)

    assert sorted(outcomes) == ["Esa relación ya no existe.", "ok"]

    with app.app_context():
        removals = [
            e for e in relation_events(a) + relation_events(b)
            if e.tipo_evento == "RELACION_ELIMINADA"
        ]

        assert len(removals) == 1
