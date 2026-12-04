"""Resolver un ticket y cerrarlo directamente (docs/06, RN-161; docs/08, secciones 15 a 17).

Resolver desde cada estado abierto, con y sin explicación de la solución, y el cierre
directo con sus dos motivos posibles. Comparte ayudantes con
`test_ticket_resolution_rules.py` (`tests/resolution_helpers.py`).
"""

import pytest

from src.workdesk.extensions import db
from src.workdesk.models import User
from src.workdesk.security import CLOSED_STATE, RESOLVED_STATE
from src.workdesk.tickets.assignment import assign_technician
from src.workdesk.tickets.lifecycle import StateTransitionError, change_state
from src.workdesk.tickets.service import TicketRuleError
from src.workdesk.tickets.state_actions import MAX_RESOLUTION_LENGTH
from src.workdesk.tickets.versioning import TicketConflictError
from tests import resolution_helpers
from tests.resolution_helpers import (
    Action,
    act,
    assert_consistent_closure,
    close_reason,
    lifecycle_events,
)
from tests.ticket_helpers import set_state, ticket_by_public_id

# Los fixtures compartidos se enlazan por nombre: pytest los busca en el módulo del test.
requester = resolution_helpers.requester
resolved = resolution_helpers.resolved
tech = resolution_helpers.tech
ticket_id = resolution_helpers.ticket_id


# --- Resolver --------------------------------------------------------------------


@pytest.mark.parametrize("origin", ["NUEVO", "ASIGNADO", "EN_PROGRESO", "EN_ESPERA"])
def test_a_ticket_can_be_resolved_from_every_open_state(
    app,
    tech,
    ticket_id,
    origin,
):
    set_state(app, ticket_id, origin)

    with app.app_context():
        new_state = act(
            ticket_id, tech["id"], Action.RESOLVER, text="Quedó funcionando."
        )
        ticket = ticket_by_public_id(ticket_id)

        assert new_state.codigo == RESOLVED_STATE
        assert ticket.estado.codigo == RESOLVED_STATE
        assert ticket.resolucion == "Quedó funcionando."
        assert ticket.fecha_resolucion is not None
        assert_consistent_closure(ticket)


def test_resolving_records_one_public_event_with_the_cycle(
    app,
    tech,
    ticket_id,
):
    with app.app_context():
        act(ticket_id, tech["id"], Action.RESOLVER, text="Listo.")
        ticket = ticket_by_public_id(ticket_id)
        (event,) = lifecycle_events(ticket_id)

        assert ticket.version == 2
        assert event.tipo_evento == "TICKET_RESUELTO"
        assert event.visibilidad == "PUBLICO"
        assert event.actor_usuario_id == tech["id"]
        assert event.estado_anterior_id != event.estado_nuevo_id
        assert event.valor_anterior["codigo"] == "NUEVO"
        assert event.valor_nuevo["codigo"] == "RESUELTO"
        assert event.valor_nuevo["resolucion"] == "Listo."
        assert event.valor_nuevo["ciclo"] == 1
        assert event.contexto == {"accion": "RESOLVER", "ciclo": 1}


def test_the_resolution_text_is_optional(app, tech, ticket_id):
    with app.app_context():
        act(ticket_id, tech["id"], Action.RESOLVER)

        assert ticket_by_public_id(ticket_id).resolucion is None


def test_a_resolution_of_exactly_the_limit_is_accepted(app, tech, ticket_id):
    with app.app_context():
        act(ticket_id, tech["id"], Action.RESOLVER, text="x" * MAX_RESOLUTION_LENGTH)

        assert len(ticket_by_public_id(ticket_id).resolucion) == MAX_RESOLUTION_LENGTH


def test_a_resolution_over_the_limit_is_rejected(app, tech, ticket_id):
    with app.app_context():
        ticket = ticket_by_public_id(ticket_id)

        with pytest.raises(TicketRuleError, match="2000"):
            change_state(
                ticket,
                actor=db.session.get(User, tech["id"]),
                action=Action.RESOLVER,
                expected_version=ticket.version,
                text="x" * (MAX_RESOLUTION_LENGTH + 1),
            )

        db.session.rollback()

        assert ticket_by_public_id(ticket_id).estado.codigo == "NUEVO"


def test_a_resolved_ticket_cannot_be_resolved_again(app, tech, resolved):
    with app.app_context():
        ticket = ticket_by_public_id(resolved)

        with pytest.raises(StateTransitionError):
            change_state(
                ticket,
                actor=db.session.get(User, tech["id"]),
                action=Action.RESOLVER,
                expected_version=ticket.version,
            )


def test_resolving_does_not_touch_the_technicians(
    app,
    make_user,
    tech,
    ticket_id,
):
    other = make_user("TECNICO", username="otro_tecnico")

    with app.app_context():
        ticket = ticket_by_public_id(ticket_id)
        assign_technician(ticket, other["id"], actor=db.session.get(User, tech["id"]))
        db.session.commit()
        act(ticket_id, tech["id"], Action.RESOLVER)

        assert [
            a.tecnico_id for a in ticket_by_public_id(ticket_id).tecnicos_vigentes
        ] == [other["id"]]


def test_resolving_with_a_stale_version_is_a_conflict(app, tech, ticket_id):
    with app.app_context():
        ticket = ticket_by_public_id(ticket_id)

        with pytest.raises(TicketConflictError):
            change_state(
                ticket,
                actor=db.session.get(User, tech["id"]),
                action=Action.RESOLVER,
                expected_version=ticket.version + 5,
            )


# --- Cierre directo --------------------------------------------------------------


@pytest.mark.parametrize("origin", ["NUEVO", "ASIGNADO", "EN_PROGRESO", "EN_ESPERA"])
def test_a_direct_close_works_from_every_open_state(
    app,
    tech,
    ticket_id,
    origin,
):
    set_state(app, ticket_id, origin)

    with app.app_context():
        new_state = act(ticket_id, tech["id"], Action.CIERRE_DIRECTO)
        ticket = ticket_by_public_id(ticket_id)

        assert new_state.codigo == CLOSED_STATE
        assert ticket.fecha_cierre is not None
        assert ticket.motivo_cierre.codigo == "CIERRE_DIRECTO"
        assert ticket.cerrado_por_usuario_id == tech["id"]
        assert ticket.cerrado_automaticamente is False
        assert ticket.fecha_resolucion is None
        assert_consistent_closure(ticket)


def test_a_direct_close_is_recorded_as_a_distinct_event(
    app,
    tech,
    ticket_id,
):
    with app.app_context():
        act(
            ticket_id,
            tech["id"],
            Action.CIERRE_DIRECTO,
            text="Mantención programada.",
        )
        (event,) = lifecycle_events(ticket_id)

        assert event.tipo_evento == "TICKET_CERRADO"
        assert event.visibilidad == "PUBLICO"
        assert event.valor_anterior["codigo"] == "NUEVO"
        assert event.valor_nuevo["codigo"] == "CERRADO"
        assert event.valor_nuevo["motivo_cierre"]["codigo"] == "CIERRE_DIRECTO"
        assert event.contexto == {
            "accion": "CIERRE_DIRECTO",
            "motivo": "Mantención programada.",
            "motivo_cierre": "CIERRE_DIRECTO",
        }


def test_a_cancellation_is_a_direct_close_with_that_reason(
    app,
    tech,
    ticket_id,
):
    with app.app_context():
        act(
            ticket_id,
            tech["id"],
            Action.CIERRE_DIRECTO,
            close_reason_id=close_reason("CANCELACION").id,
        )

        assert ticket_by_public_id(ticket_id).motivo_cierre.codigo == "CANCELACION"


@pytest.mark.parametrize(
    "code",
    [
        # Cada uno tiene su propio camino: confirmación, flujo de duplicados,
        # cierre automático y cierre excepcional.
        "RESOLUCION_VALIDADA",
        "DUPLICADO",
        "INACTIVIDAD",
        "CIERRE_EXCEPCIONAL",
    ],
)
def test_a_direct_close_cannot_use_a_reason_of_another_path(
    app,
    tech,
    ticket_id,
    code,
):
    with app.app_context():
        ticket = ticket_by_public_id(ticket_id)

        with pytest.raises(TicketRuleError, match="no está disponible"):
            change_state(
                ticket,
                actor=db.session.get(User, tech["id"]),
                action=Action.CIERRE_DIRECTO,
                expected_version=ticket.version,
                close_reason_id=close_reason(code).id,
            )


def test_a_direct_close_rejects_inactive_or_unknown_reasons(
    app,
    tech,
    ticket_id,
):
    with app.app_context():
        close_reason("CANCELACION").activo = False
        db.session.commit()
        ticket = ticket_by_public_id(ticket_id)

        for reason_id in (close_reason("CANCELACION").id, 999999):
            with pytest.raises(TicketRuleError, match="no está disponible"):
                change_state(
                    ticket,
                    actor=db.session.get(User, tech["id"]),
                    action=Action.CIERRE_DIRECTO,
                    expected_version=ticket.version,
                    close_reason_id=reason_id,
                )


def test_a_direct_close_needs_its_default_reason_to_be_active(
    app,
    tech,
    ticket_id,
):
    with app.app_context():
        close_reason("CIERRE_DIRECTO").activo = False
        db.session.commit()
        ticket = ticket_by_public_id(ticket_id)

        with pytest.raises(TicketRuleError, match="Administrador"):
            change_state(
                ticket,
                actor=db.session.get(User, tech["id"]),
                action=Action.CIERRE_DIRECTO,
                expected_version=ticket.version,
            )


def test_a_direct_close_is_not_available_from_resolved(app, tech, resolved):
    with app.app_context():
        ticket = ticket_by_public_id(resolved)

        with pytest.raises(StateTransitionError):
            change_state(
                ticket,
                actor=db.session.get(User, tech["id"]),
                action=Action.CIERRE_DIRECTO,
                expected_version=ticket.version,
            )


@pytest.mark.parametrize(
    "action",
    [Action.INICIAR, Action.RESOLVER, Action.CONFIRMAR, Action.REABRIR],
)
def test_actions_that_do_not_close_reject_a_close_reason(
    app,
    tech,
    ticket_id,
    action,
):
    with app.app_context():
        ticket = ticket_by_public_id(ticket_id)

        with pytest.raises(TicketRuleError):
            change_state(
                ticket,
                actor=db.session.get(User, tech["id"]),
                action=action,
                expected_version=ticket.version,
                close_reason_id=close_reason("CANCELACION").id,
            )
