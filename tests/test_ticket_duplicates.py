"""Marcar un ticket como duplicado de otro (docs/06, RN-162; docs/09, 19).

El duplicado se cierra con motivo `DUPLICADO` por el único camino de cierre
(`change_state`): cerrado ⇒ fecha y motivo de cierre (ver
`test_ticket_resolution_rules.py`). Cadenas y ciclos, el historial del cierre y la
concurrencia. Comparte ayudantes con los módulos hermanos (`tests/relation_helpers.py`).
"""

import threading

import pytest

from src.workdesk.extensions import db
from src.workdesk.models import StateAction, TicketHistory
from src.workdesk.tickets.lifecycle import StateTransitionError, change_state
from src.workdesk.tickets.relations import (
    KIND_DUPLICATE_OF,
    KIND_PRINCIPAL_OF,
    duplicate_of,
    list_relations,
    mark_duplicate,
)
from src.workdesk.tickets.service import TicketRuleError
from src.workdesk.tickets.versioning import TicketClosedError, TicketConflictError
from tests import relation_helpers
from tests.relation_helpers import all_relations, duplicate, relation_events, remove
from tests.ticket_helpers import person, set_state, ticket_by_public_id

# Los fixtures compartidos se enlazan por nombre: pytest los busca en el módulo del test.
pair = relation_helpers.pair
requester = relation_helpers.requester
tech = relation_helpers.tech
trio = relation_helpers.trio


Action = StateAction


def event_names(public_id) -> list[str]:
    ticket = ticket_by_public_id(public_id)

    return [
        e.tipo_evento
        for e in db.session.scalars(
            db.select(TicketHistory)
            .where(TicketHistory.ticket_id == ticket.id)
            .order_by(TicketHistory.id)
        )
    ]


# --- Marcar un duplicado ---------------------------------------------------------


def test_marking_a_duplicate_links_it_and_closes_it(app, tech, pair):
    dup, principal = pair

    with app.app_context():
        relation = duplicate(dup, principal, tech["id"], comment="Mismo problema.")
        ticket = ticket_by_public_id(dup)

        assert relation.tipo.codigo == "DUPLICADO"
        # Del duplicado al principal.
        assert relation.ticket_origen_id == ticket.id
        assert relation.ticket_destino_id == ticket_by_public_id(principal).id
        assert relation.comentario == "Mismo problema."

        # Cerrado como cualquier otro cierre: fecha, motivo y quién.
        assert ticket.estado.codigo == "CERRADO"
        assert ticket.fecha_cierre is not None
        assert ticket.motivo_cierre.codigo == "DUPLICADO"
        assert ticket.cerrado_por_usuario_id == tech["id"]
        assert ticket.cerrado_automaticamente is False
        assert ticket.version == 2


def test_marking_a_duplicate_leaves_the_principal_untouched(app, tech, pair):
    dup, principal = pair

    with app.app_context():
        before = (
            ticket_by_public_id(principal).version,
            ticket_by_public_id(principal).estado.codigo,
            event_names(principal),
        )
        duplicate(dup, principal, tech["id"])

        after = ticket_by_public_id(principal)

        assert (after.version, after.estado.codigo, event_names(principal)) == before
        assert after.fecha_modificacion is None


def test_marking_a_duplicate_records_the_relation_then_the_closing(
    app,
    tech,
    pair,
):
    dup, principal = pair

    with app.app_context():
        relation = duplicate(dup, principal, tech["id"])
        history = event_names(dup)

        assert history[-2:] == ["RELACION_AGREGADA", "TICKET_CERRADO"]

        added = relation_events(dup)[0]
        closing = db.session.scalar(
            db.select(TicketHistory).where(
                TicketHistory.ticket_id == ticket_by_public_id(dup).id,
                TicketHistory.tipo_evento == "TICKET_CERRADO",
            )
        )

        assert added.visibilidad == "INTERNO"
        assert added.valor_nuevo["tipo"] == "DUPLICADO"
        assert added.valor_nuevo["ticket"] == principal
        # El cierre es público y lleva el motivo; el principal va solo en el
        # contexto (la consulta del Solicitante no lo muestra: ver pantallas).
        assert closing.visibilidad == "PUBLICO"
        assert closing.valor_nuevo["motivo_cierre"]["codigo"] == "DUPLICADO"
        assert closing.contexto == {
            "accion": "CIERRE_DIRECTO",
            "duplicado_de": principal,
            "relacion_id": relation.id,
            "motivo_cierre": "DUPLICADO",
        }


@pytest.mark.parametrize("origin", ["NUEVO", "ASIGNADO", "EN_PROGRESO", "EN_ESPERA"])
def test_a_duplicate_can_be_closed_from_every_open_state(
    app,
    tech,
    pair,
    origin,
):
    dup, principal = pair
    set_state(app, dup, origin)

    with app.app_context():
        duplicate(dup, principal, tech["id"])

        assert ticket_by_public_id(dup).estado.codigo == "CERRADO"


def test_a_resolved_ticket_cannot_be_marked_as_duplicate(app, tech, pair):
    dup, principal = pair
    set_state(app, dup, "RESUELTO")

    with app.app_context():
        with pytest.raises(StateTransitionError):
            duplicate(dup, principal, tech["id"])

        db.session.rollback()

        assert all_relations() == []
        assert ticket_by_public_id(dup).estado.codigo == "RESUELTO"


def test_a_closed_ticket_cannot_be_marked_as_duplicate(app, tech, pair):
    dup, principal = pair
    set_state(app, dup, "CERRADO")

    with app.app_context(), pytest.raises(TicketClosedError):
        duplicate(dup, principal, tech["id"])


def test_the_principal_may_be_in_any_state_including_closed(app, tech, pair):
    dup, principal = pair
    set_state(app, principal, "CERRADO")

    with app.app_context():
        duplicate(dup, principal, tech["id"])

        assert ticket_by_public_id(principal).estado.codigo == "CERRADO"
        assert ticket_by_public_id(dup).estado.codigo == "CERRADO"


def test_a_ticket_cannot_be_its_own_duplicate_nor_of_a_missing_one(
    app,
    tech,
    pair,
):
    with app.app_context():
        with pytest.raises(TicketRuleError, match="sí mismo"):
            duplicate(pair[0], pair[0], tech["id"])

        with pytest.raises(TicketRuleError, match="No existe el ticket"):
            duplicate(pair[0], "99999", tech["id"])

        assert all_relations() == []


def test_the_principal_cannot_itself_be_a_duplicate(app, tech, trio):
    a, b, c = trio

    with app.app_context():
        duplicate(b, c, tech["id"])  # B es duplicado de C

        with pytest.raises(TicketRuleError, match="ya es un duplicado de otro"):
            duplicate(a, b, tech["id"])  # A de B: B ya es un duplicado


def test_a_principal_cannot_become_a_duplicate(app, tech, trio):
    a, b, c = trio

    with app.app_context():
        duplicate(a, b, tech["id"])  # A es duplicado de B

        with pytest.raises(TicketRuleError, match="duplicados de este"):
            duplicate(b, c, tech["id"])  # B ya es principal de A


def test_there_are_no_duplicate_cycles(app, tech, pair):
    a, b = pair

    with app.app_context():
        duplicate(a, b, tech["id"])

        # B de A: A ya es duplicado de B (y además está cerrado).
        with pytest.raises(TicketRuleError):
            duplicate(b, a, tech["id"])


def test_a_ticket_marked_as_duplicate_cannot_be_marked_again(app, tech, trio):
    a, b, c = trio

    with app.app_context():
        duplicate(a, b, tech["id"])

        ticket = ticket_by_public_id(a)
        change_state(
            ticket,
            actor=person(tech["id"]),
            action=Action.REABRIR,
            expected_version=ticket.version,
        )
        db.session.commit()

        with pytest.raises(TicketRuleError, match="ya figura como duplicado"):
            duplicate(a, c, tech["id"])


def test_the_duplicate_relation_is_listed_from_both_sides(app, tech, pair):
    dup, principal = pair

    with app.app_context():
        duplicate(dup, principal, tech["id"])

        (from_dup,) = list_relations(ticket_by_public_id(dup))
        (from_principal,) = list_relations(ticket_by_public_id(principal))

        assert (from_dup.kind, from_dup.other.public_id) == (KIND_DUPLICATE_OF, principal)
        assert (from_principal.kind, from_principal.other.public_id) == (
            KIND_PRINCIPAL_OF,
            dup,
        )
        assert duplicate_of(ticket_by_public_id(dup)).id == from_dup.relation.id
        assert duplicate_of(ticket_by_public_id(principal)) is None


def test_the_principal_can_have_several_duplicates(app, tech, trio):
    a, b, c = trio

    with app.app_context():
        duplicate(a, c, tech["id"])
        duplicate(b, c, tech["id"])

        views = list_relations(ticket_by_public_id(c))

        assert [v.kind for v in views] == [KIND_PRINCIPAL_OF, KIND_PRINCIPAL_OF]
        assert {v.other.public_id for v in views} == {a, b}


def test_marking_a_duplicate_transfers_nothing(app, tech, requester, pair):
    dup, principal = pair

    with app.app_context():
        before = [r.solicitante_id for r in ticket_by_public_id(principal).solicitantes_vigentes]
        duplicate(dup, principal, tech["id"])

        assert [
            r.solicitante_id for r in ticket_by_public_id(principal).solicitantes_vigentes
        ] == before == []
        # El duplicado conserva a su solicitante.
        assert [
            r.solicitante_id for r in ticket_by_public_id(dup).solicitantes_vigentes
        ] == [requester["id"]]


def test_marking_a_duplicate_with_a_stale_version_is_a_conflict(app, tech, pair):
    dup, principal = pair

    with app.app_context():
        with pytest.raises(TicketConflictError):
            duplicate(dup, principal, tech["id"], version=99)

        db.session.rollback()

        assert all_relations() == []
        assert ticket_by_public_id(dup).estado.codigo == "NUEVO"


def test_an_inactive_actor_cannot_mark_a_duplicate(app, make_user, pair):
    inactive = make_user("TECNICO", username="inactivo", activo=False)

    with app.app_context(), pytest.raises(TicketRuleError, match="no está activo"):
        duplicate(pair[0], pair[1], inactive["id"])


def test_a_failed_duplicate_leaves_nothing_behind(app, tech, pair):
    dup, principal = pair
    set_state(app, dup, "RESUELTO")

    with app.app_context():
        ticket = ticket_by_public_id(dup)

        with pytest.raises(StateTransitionError):
            mark_duplicate(
                ticket,
                principal,
                actor=person(tech["id"]),
                expected_version=ticket.version,
            )

        db.session.rollback()

        assert all_relations() == []
        assert relation_events(dup) == []


def test_two_people_marking_opposite_duplicates_at_once_create_no_cycle(
    app,
    make_user,
    tech,
    pair,
):
    """A de B y B de A a la vez: se bloquean las dos filas en orden de id, así
    que no hay interbloqueo y solo una prospera."""
    other = make_user("SUPERVISOR", username="otro")
    a, b = pair
    barrier = threading.Barrier(2)
    outcomes = []

    def attempt(duplicate_id, principal_id, user_id):
        with app.app_context():
            ticket = ticket_by_public_id(duplicate_id)
            actor = person(user_id)
            barrier.wait(timeout=10)

            try:
                mark_duplicate(
                    ticket,
                    principal_id,
                    actor=actor,
                    expected_version=1,
                )
                db.session.commit()
                outcomes.append("ok")
            except TicketRuleError as error:
                db.session.rollback()
                outcomes.append(type(error).__name__)
            finally:
                db.session.remove()

    threads = [
        threading.Thread(target=attempt, args=(a, b, tech["id"])),
        threading.Thread(target=attempt, args=(b, a, other["id"])),
    ]

    for thread in threads:
        thread.start()

    for thread in threads:
        thread.join(timeout=30)

    assert outcomes.count("ok") == 1
    assert len(outcomes) == 2

    with app.app_context():
        assert len(all_relations(active=True)) == 1


def test_a_duplicate_relation_cannot_be_removed_while_it_stays_closed(
    app,
    tech,
    trio,
):
    dup, principal, _ = trio

    with app.app_context():
        relation = duplicate(dup, principal, tech["id"])
        (view,) = list_relations(ticket_by_public_id(principal))

        assert view.removable is False

        # Desde el principal (abierto), el duplicado sigue cerrado.
        with pytest.raises(TicketRuleError, match="sigue cerrado"):
            remove(principal, relation.id, tech["id"])


def test_a_reopened_duplicate_can_have_its_relation_removed(app, tech, pair):
    dup, principal = pair

    with app.app_context():
        relation = duplicate(dup, principal, tech["id"])
        ticket = ticket_by_public_id(dup)
        change_state(
            ticket,
            actor=person(tech["id"]),
            action=Action.REABRIR,
            expected_version=ticket.version,
        )
        db.session.commit()

        # Reabierto: ya no es el rastro de un cierre.
        assert all(v.removable for v in list_relations(ticket_by_public_id(dup)))

        remove(dup, relation.id, tech["id"])

        assert list_relations(ticket_by_public_id(dup)) == []
        assert relation_events(dup)[-1].tipo_evento == "RELACION_ELIMINADA"
        # Reabrir conserva el cierre anterior en el historial, no la relación.
        assert duplicate_of(ticket_by_public_id(dup)) is None


def test_reopening_a_duplicate_keeps_the_relation_until_removed(app, tech, pair):
    dup, principal = pair

    with app.app_context():
        duplicate(dup, principal, tech["id"])
        ticket = ticket_by_public_id(dup)
        change_state(
            ticket,
            actor=person(tech["id"]),
            action=Action.REABRIR,
            expected_version=ticket.version,
        )
        db.session.commit()

        ticket = ticket_by_public_id(dup)

        assert ticket.estado.codigo == "EN_PROGRESO"
        assert ticket.motivo_cierre_id is None
        assert duplicate_of(ticket) is not None
