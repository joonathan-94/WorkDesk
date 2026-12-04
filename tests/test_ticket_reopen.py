"""Reabrir un ticket resuelto o cerrado (docs/06, RN-161; docs/08, secciones 22 a 24).

El personal reabre sin plazo; un solicitante vigente reabre un ticket cerrado dentro de
`REOPEN_WINDOW_DAYS`. La reapertura limpia los datos de cierre y conserva el historial y los
técnicos. Comparte ayudantes con `test_ticket_resolution_rules.py`
(`tests/resolution_helpers.py`).
"""

from datetime import UTC, datetime, timedelta

import pytest

from src.workdesk.extensions import db
from src.workdesk.models import User
from src.workdesk.security import CLOSED_STATE, RESOLVED_STATE
from src.workdesk.tickets.assignment import assign_technician
from src.workdesk.tickets.lifecycle import StateTransitionError, change_state
from src.workdesk.tickets.service import TicketRuleError
from src.workdesk.tickets.versioning import TicketClosedError
from tests import resolution_helpers
from tests.resolution_helpers import (
    Action,
    _close_by_confirmation,
    act,
    assert_consistent_closure,
    event_names,
    lifecycle_events,
    validations,
)
from tests.ticket_helpers import make_ticket, ticket_by_public_id

# Los fixtures compartidos se enlazan por nombre: pytest los busca en el módulo del test.
requester = resolution_helpers.requester
resolved = resolution_helpers.resolved
supervisor = resolution_helpers.supervisor
tech = resolution_helpers.tech
ticket_id = resolution_helpers.ticket_id


# --- Reabrir ---------------------------------------------------------------------


def test_staff_reopening_a_closed_ticket_clears_the_closure(
    app,
    tech,
    requester,
    resolved,
):
    _close_by_confirmation(app, resolved, requester)

    with app.app_context():
        assert ticket_by_public_id(resolved).fecha_cierre is not None

        new_state = act(resolved, tech["id"], Action.REABRIR)
        ticket = ticket_by_public_id(resolved)

        assert new_state.codigo == "EN_PROGRESO"
        assert ticket.resolucion is None
        assert ticket.fecha_resolucion is None
        assert ticket.cerrado_por_usuario_id is None
        assert_consistent_closure(ticket)

        reopened = lifecycle_events(resolved)[-1]

        assert reopened.tipo_evento == "TICKET_REABIERTO"
        assert reopened.visibilidad == "PUBLICO"
        assert reopened.contexto == {"accion": "REABRIR", "desde": "CERRADO"}
        assert reopened.valor_anterior["codigo"] == "CERRADO"
        assert reopened.valor_nuevo["codigo"] == "EN_PROGRESO"


def test_reopening_keeps_the_history_of_the_closure(
    app,
    tech,
    requester,
    resolved,
):
    _close_by_confirmation(app, resolved, requester)

    with app.app_context():
        act(resolved, tech["id"], Action.REABRIR)

        assert event_names(resolved) == [
            "TICKET_RESUELTO",
            "VALIDACION_ACEPTADA",
            "TICKET_CERRADO",
            "TICKET_REABIERTO",
        ]
        # La validación anterior se conserva.
        assert [v.tipo_validacion for v in validations(resolved)] == ["ACEPTADA"]


def test_reopening_keeps_the_previous_technicians(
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
        act(ticket_id, tech["id"], Action.CIERRE_DIRECTO)
        act(ticket_id, tech["id"], Action.REABRIR)

        ticket = ticket_by_public_id(ticket_id)

        assert ticket.estado.codigo == "EN_PROGRESO"
        assert [a.tecnico_id for a in ticket.tecnicos_vigentes] == [other["id"]]


def test_staff_can_reopen_a_resolved_ticket(app, tech, resolved):
    with app.app_context():
        act(resolved, tech["id"], Action.REABRIR)
        ticket = ticket_by_public_id(resolved)

        assert ticket.estado.codigo == "EN_PROGRESO"
        assert ticket.resolucion is None
        assert ticket.fecha_resolucion is None
        assert_consistent_closure(ticket)
        # No es una validación del solicitante.
        assert validations(resolved) == []


def test_a_requester_reopens_a_closed_ticket_within_the_window(
    app,
    requester,
    resolved,
):
    _close_by_confirmation(app, resolved, requester)

    with app.app_context():
        act(resolved, requester["id"], Action.REABRIR)

        assert ticket_by_public_id(resolved).estado.codigo == "EN_PROGRESO"


def test_a_requester_cannot_reopen_after_the_window(app, requester, resolved):
    _close_by_confirmation(app, resolved, requester)

    with app.app_context():
        ticket = ticket_by_public_id(resolved)
        ticket.fecha_cierre = datetime.now(UTC) - timedelta(days=31)
        db.session.commit()
        ticket = ticket_by_public_id(resolved)

        with pytest.raises(StateTransitionError, match="No puedes"):
            change_state(
                ticket,
                actor=db.session.get(User, requester["id"]),
                action=Action.REABRIR,
                expected_version=ticket.version,
            )


def test_staff_can_reopen_after_the_window(app, tech, requester, resolved):
    _close_by_confirmation(app, resolved, requester)

    with app.app_context():
        ticket = ticket_by_public_id(resolved)
        ticket.fecha_cierre = datetime.now(UTC) - timedelta(days=400)
        db.session.commit()

        act(resolved, tech["id"], Action.REABRIR)

        assert ticket_by_public_id(resolved).estado.codigo == "EN_PROGRESO"


def test_an_open_ticket_cannot_be_reopened(app, tech, ticket_id):
    with app.app_context():
        ticket = ticket_by_public_id(ticket_id)

        with pytest.raises(StateTransitionError, match="no está disponible"):
            change_state(
                ticket,
                actor=db.session.get(User, tech["id"]),
                action=Action.REABRIR,
                expected_version=ticket.version,
            )


def test_a_closed_ticket_still_rejects_everything_but_reopening(
    app,
    tech,
    ticket_id,
):
    with app.app_context():
        act(ticket_id, tech["id"], Action.CIERRE_DIRECTO)
        ticket = ticket_by_public_id(ticket_id)

        for action in (Action.INICIAR, Action.RESOLVER, Action.CIERRE_DIRECTO):
            with pytest.raises(TicketClosedError):
                change_state(
                    ticket,
                    actor=db.session.get(User, tech["id"]),
                    action=action,
                    expected_version=ticket.version,
                )


def test_a_reopened_ticket_can_be_resolved_and_closed_again(
    app,
    tech,
    requester,
    ticket_id,
):
    with app.app_context():
        act(ticket_id, tech["id"], Action.CIERRE_DIRECTO)
        first_close = ticket_by_public_id(ticket_id).fecha_cierre

        act(ticket_id, tech["id"], Action.REABRIR)
        act(ticket_id, tech["id"], Action.RESOLVER, text="Segunda vez.")

        ticket = ticket_by_public_id(ticket_id)

        assert ticket.estado.codigo == RESOLVED_STATE
        assert ticket.fecha_cierre is None
        assert_consistent_closure(ticket)

        act(ticket_id, requester["id"], Action.CONFIRMAR)
        ticket = ticket_by_public_id(ticket_id)

        assert ticket.estado.codigo == CLOSED_STATE
        assert ticket.motivo_cierre.codigo == "RESOLUCION_VALIDADA"
        assert ticket.fecha_cierre >= first_close
        assert_consistent_closure(ticket)


def test_every_closing_path_leaves_the_ticket_consistent(
    app,
    catalog,
    tech,
    supervisor,
    requester,
):
    """La regla del cierre en los tres caminos que cierran un ticket."""
    paths = {
        "directo": lambda p: act(p, tech["id"], Action.CIERRE_DIRECTO),
        "confirmacion": lambda p: (
            act(p, tech["id"], Action.RESOLVER),
            act(p, requester["id"], Action.CONFIRMAR),
        ),
        "excepcional": lambda p: (
            act(p, tech["id"], Action.RESOLVER),
            act(p, supervisor["id"], Action.CIERRE_EXCEPCIONAL, text="Motivo."),
        ),
    }

    for name, close in paths.items():
        public_id = make_ticket(
            app,
            catalog,
            tech["id"],
            requester_ids=[requester["id"]],
            title=f"Cierre {name}",
        )

        with app.app_context():
            close(public_id)
            ticket = ticket_by_public_id(public_id)

            assert ticket.estado.codigo == CLOSED_STATE, name
            assert ticket.fecha_cierre is not None, name
            assert ticket.motivo_cierre_id is not None, name
            assert ticket.cerrado_por_usuario_id is not None, name

            act(public_id, tech["id"], Action.REABRIR)

            assert_consistent_closure(ticket_by_public_id(public_id))


def test_an_inactive_actor_cannot_resolve_or_close(app, make_user, ticket_id):
    inactive = make_user("TECNICO", username="inactivo", activo=False)

    with app.app_context():
        ticket = ticket_by_public_id(ticket_id)

        with pytest.raises(TicketRuleError, match="no está activo"):
            change_state(
                ticket,
                actor=db.session.get(User, inactive["id"]),
                action=Action.CIERRE_DIRECTO,
                expected_version=ticket.version,
            )


def test_the_service_does_not_commit(app, tech, ticket_id):
    with app.app_context():
        ticket = ticket_by_public_id(ticket_id)
        change_state(
            ticket,
            actor=db.session.get(User, tech["id"]),
            action=Action.CIERRE_DIRECTO,
            expected_version=ticket.version,
        )
        db.session.rollback()

        ticket = ticket_by_public_id(ticket_id)

        assert ticket.estado.codigo == "NUEVO"
        assert_consistent_closure(ticket)
