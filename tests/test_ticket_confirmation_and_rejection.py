"""La validación de la solución por el solicitante y el cierre excepcional (docs/06, RN-161;
docs/08, secciones 18 a 21).

Confirmar cierra el ticket, rechazar lo devuelve a En progreso con un motivo obligatorio, y
el cierre excepcional (Supervisor y Administrador) cierra un ticket resuelto que nadie
validó. Comparte ayudantes con `test_ticket_resolution_rules.py`
(`tests/resolution_helpers.py`).
"""

import threading

import pytest

from src.workdesk.extensions import db
from src.workdesk.models import User
from src.workdesk.security import CLOSED_STATE, RESOLVED_STATE
from src.workdesk.tickets.assignment import assign_technician
from src.workdesk.tickets.lifecycle import (
    StateTransitionError,
    available_actions,
    change_state,
)
from src.workdesk.tickets.service import TicketRuleError
from src.workdesk.tickets.versioning import TicketClosedError
from tests import resolution_helpers
from tests.resolution_helpers import (
    Action,
    act,
    assert_consistent_closure,
    close_reason,
    event_names,
    lifecycle_events,
    validations,
)
from tests.ticket_helpers import make_ticket, retire, ticket_by_public_id

# Los fixtures compartidos se enlazan por nombre: pytest los busca en el módulo del test.
other_requester = resolution_helpers.other_requester
requester = resolution_helpers.requester
resolved = resolution_helpers.resolved
supervisor = resolution_helpers.supervisor
tech = resolution_helpers.tech
ticket_id = resolution_helpers.ticket_id


# --- Confirmar -------------------------------------------------------------------


def test_confirming_closes_the_ticket_with_the_validated_reason(
    app,
    requester,
    resolved,
):
    with app.app_context():
        new_state = act(resolved, requester["id"], Action.CONFIRMAR)
        ticket = ticket_by_public_id(resolved)

        assert new_state.codigo == CLOSED_STATE
        assert ticket.motivo_cierre.codigo == "RESOLUCION_VALIDADA"
        assert ticket.cerrado_por_usuario_id == requester["id"]
        assert ticket.cerrado_automaticamente is False
        # La resolución sigue siendo parte del ticket cerrado.
        assert ticket.resolucion == "Se reinició el equipo."
        assert ticket.fecha_resolucion is not None
        assert_consistent_closure(ticket)


def test_confirming_records_the_validation_and_the_closing(
    app,
    requester,
    resolved,
):
    with app.app_context():
        act(resolved, requester["id"], Action.CONFIRMAR, text="Todo bien, gracias.")
        (validation,) = validations(resolved)
        events = lifecycle_events(resolved)

        assert validation.tipo_validacion == "ACEPTADA"
        assert validation.ciclo_resolucion == 1
        assert validation.solicitante_id == requester["id"]
        assert validation.comentario_adicional == "Todo bien, gracias."
        assert validation.motivo_rechazo is None
        assert validation.fecha_validacion is not None

        # Primero la respuesta del solicitante y después lo que provoca.
        assert [e.tipo_evento for e in events] == [
            "TICKET_RESUELTO",
            "VALIDACION_ACEPTADA",
            "TICKET_CERRADO",
        ]
        assert events[1].contexto["validacion_id"] == validation.id
        assert events[2].contexto["accion"] == "CONFIRMAR"
        assert events[2].contexto["motivo_cierre"] == "RESOLUCION_VALIDADA"
        assert events[2].actor_usuario_id == requester["id"]


def test_any_one_requester_is_enough_to_close(
    app,
    catalog,
    tech,
    requester,
    other_requester,
):
    public_id = make_ticket(
        app,
        catalog,
        tech["id"],
        requester_ids=[requester["id"], other_requester["id"]],
    )

    with app.app_context():
        act(public_id, tech["id"], Action.RESOLVER)
        act(public_id, other_requester["id"], Action.CONFIRMAR)

        assert ticket_by_public_id(public_id).estado.codigo == CLOSED_STATE

        # El otro solicitante ya no puede responder: el ticket está cerrado.
        ticket = ticket_by_public_id(public_id)

        with pytest.raises(TicketClosedError):
            change_state(
                ticket,
                actor=db.session.get(User, requester["id"]),
                action=Action.CONFIRMAR,
                expected_version=ticket.version,
            )


def test_only_a_current_requester_can_confirm(
    app,
    catalog,
    tech,
    requester,
    other_requester,
    resolved,
):
    with app.app_context():
        ticket = ticket_by_public_id(resolved)

        for person in (tech, other_requester):
            with pytest.raises(StateTransitionError, match="No puedes"):
                change_state(
                    ticket,
                    actor=db.session.get(User, person["id"]),
                    action=Action.CONFIRMAR,
                    expected_version=ticket.version,
                )

        db.session.rollback()

    # Un solicitante retirado tampoco.
    retire(app, resolved, requester["id"])

    with app.app_context():
        ticket = ticket_by_public_id(resolved)

        with pytest.raises(StateTransitionError, match="No puedes"):
            change_state(
                ticket,
                actor=db.session.get(User, requester["id"]),
                action=Action.CONFIRMAR,
                expected_version=ticket.version,
            )


def test_confirming_needs_a_resolved_ticket(app, requester, ticket_id):
    with app.app_context():
        ticket = ticket_by_public_id(ticket_id)

        with pytest.raises(StateTransitionError, match="no está disponible"):
            change_state(
                ticket,
                actor=db.session.get(User, requester["id"]),
                action=Action.CONFIRMAR,
                expected_version=ticket.version,
            )


def test_confirming_still_works_if_the_validated_reason_is_deactivated(
    app,
    requester,
    resolved,
):
    # El motivo es estructural: desactivarlo en el catálogo no puede impedir
    # que un solicitante cierre su ticket.
    with app.app_context():
        close_reason("RESOLUCION_VALIDADA").activo = False
        db.session.commit()
        act(resolved, requester["id"], Action.CONFIRMAR)

        assert ticket_by_public_id(resolved).estado.codigo == CLOSED_STATE


def test_two_requesters_confirming_at_once_close_the_ticket_once(
    app,
    catalog,
    tech,
    requester,
    other_requester,
):
    public_id = make_ticket(
        app,
        catalog,
        tech["id"],
        requester_ids=[requester["id"], other_requester["id"]],
    )

    with app.app_context():
        act(public_id, tech["id"], Action.RESOLVER)
        version = ticket_by_public_id(public_id).version

    barrier = threading.Barrier(2)
    outcomes = []

    def attempt(user_id):
        with app.app_context():
            ticket = ticket_by_public_id(public_id)
            user = db.session.get(User, user_id)
            barrier.wait(timeout=10)

            try:
                change_state(
                    ticket,
                    actor=user,
                    action=Action.CONFIRMAR,
                    expected_version=version,
                )
                db.session.commit()
                outcomes.append("ok")
            except TicketRuleError as error:
                db.session.rollback()
                outcomes.append(type(error).__name__)
            finally:
                db.session.remove()

    threads = [
        threading.Thread(target=attempt, args=(person["id"],))
        for person in (requester, other_requester)
    ]

    for thread in threads:
        thread.start()

    for thread in threads:
        thread.join(timeout=30)

    assert sorted(outcomes) == ["TicketClosedError", "ok"]

    with app.app_context():
        assert len(validations(public_id)) == 1
        assert event_names(public_id).count("TICKET_CERRADO") == 1


# --- Rechazar --------------------------------------------------------------------


def test_rejecting_reopens_the_work_and_clears_the_resolution(
    app,
    requester,
    resolved,
):
    with app.app_context():
        new_state = act(
            resolved,
            requester["id"],
            Action.RECHAZAR,
            text="Sigue sin imprimir.",
        )
        ticket = ticket_by_public_id(resolved)

        assert new_state.codigo == "EN_PROGRESO"
        assert ticket.resolucion is None
        assert ticket.fecha_resolucion is None
        assert_consistent_closure(ticket)


def test_rejecting_records_the_reason_and_both_events(
    app,
    requester,
    resolved,
):
    with app.app_context():
        act(resolved, requester["id"], Action.RECHAZAR, text="Sigue sin imprimir.")
        (validation,) = validations(resolved)
        events = lifecycle_events(resolved)

        assert validation.tipo_validacion == "RECHAZADA"
        assert validation.motivo_rechazo == "Sigue sin imprimir."
        assert [e.tipo_evento for e in events] == [
            "TICKET_RESUELTO",
            "VALIDACION_RECHAZADA",
            "TICKET_REABIERTO",
        ]
        assert events[1].contexto["motivo_rechazo"] == "Sigue sin imprimir."
        assert events[2].contexto["accion"] == "RECHAZAR"
        assert events[2].contexto["desde"] == "RESUELTO"
        assert events[2].valor_nuevo["codigo"] == "EN_PROGRESO"
        # El motivo del rechazo no es del personal: no va en `motivo`.
        assert "motivo" not in events[1].contexto


def test_a_rejection_needs_an_explanation(app, requester, resolved):
    with app.app_context():
        ticket = ticket_by_public_id(resolved)

        for empty in (None, "", "   "):
            with pytest.raises(TicketRuleError, match="por qué"):
                change_state(
                    ticket,
                    actor=db.session.get(User, requester["id"]),
                    action=Action.RECHAZAR,
                    expected_version=ticket.version,
                    text=empty,
                )

        assert ticket_by_public_id(resolved).estado.codigo == RESOLVED_STATE
        assert validations(resolved) == []


def test_rejecting_keeps_the_technicians(
    app,
    make_user,
    tech,
    requester,
    ticket_id,
):
    other = make_user("TECNICO", username="otro_tecnico")

    with app.app_context():
        ticket = ticket_by_public_id(ticket_id)
        assign_technician(ticket, other["id"], actor=db.session.get(User, tech["id"]))
        db.session.commit()
        act(ticket_id, tech["id"], Action.RESOLVER)
        act(ticket_id, requester["id"], Action.RECHAZAR, text="No funciona.")

        assert [
            a.tecnico_id for a in ticket_by_public_id(ticket_id).tecnicos_vigentes
        ] == [other["id"]]


def test_each_resolution_opens_a_new_cycle(app, tech, requester, resolved):
    with app.app_context():
        act(resolved, requester["id"], Action.RECHAZAR, text="Falta algo.")
        act(resolved, tech["id"], Action.RESOLVER, text="Ahora sí.")
        act(resolved, requester["id"], Action.CONFIRMAR)

        first, second = validations(resolved)

        assert (first.ciclo_resolucion, first.tipo_validacion) == (1, "RECHAZADA")
        assert (second.ciclo_resolucion, second.tipo_validacion) == (2, "ACEPTADA")

        resolutions = [
            e for e in lifecycle_events(resolved) if e.tipo_evento == "TICKET_RESUELTO"
        ]

        assert [e.valor_nuevo["ciclo"] for e in resolutions] == [1, 2]
        # La primera explicación sobrevive en el historial.
        assert resolutions[0].valor_nuevo["resolucion"] == "Se reinició el equipo."
        assert ticket_by_public_id(resolved).resolucion == "Ahora sí."


# --- Cierre excepcional ----------------------------------------------------------


def test_a_supervisor_can_close_a_resolved_ticket_exceptionally(
    app,
    supervisor,
    resolved,
):
    with app.app_context():
        new_state = act(
            resolved,
            supervisor["id"],
            Action.CIERRE_EXCEPCIONAL,
            text="El solicitante no responde.",
        )
        ticket = ticket_by_public_id(resolved)
        event = lifecycle_events(resolved)[-1]

        assert new_state.codigo == CLOSED_STATE
        assert ticket.motivo_cierre.codigo == "CIERRE_EXCEPCIONAL"
        assert ticket.cerrado_por_usuario_id == supervisor["id"]
        assert_consistent_closure(ticket)

        assert event.tipo_evento == "TICKET_CERRADO"
        assert event.contexto == {
            "accion": "CIERRE_EXCEPCIONAL",
            "motivo": "El solicitante no responde.",
            "motivo_cierre": "CIERRE_EXCEPCIONAL",
        }
        # No hay validación del solicitante.
        assert validations(resolved) == []


def test_an_exceptional_close_needs_a_reason(app, supervisor, resolved):
    with app.app_context():
        ticket = ticket_by_public_id(resolved)

        with pytest.raises(TicketRuleError, match="excepcional"):
            change_state(
                ticket,
                actor=db.session.get(User, supervisor["id"]),
                action=Action.CIERRE_EXCEPCIONAL,
                expected_version=ticket.version,
                text=" ",
            )


def test_a_technician_cannot_close_exceptionally(app, tech, resolved):
    with app.app_context():
        ticket = ticket_by_public_id(resolved)

        with pytest.raises(StateTransitionError, match="No puedes"):
            change_state(
                ticket,
                actor=db.session.get(User, tech["id"]),
                action=Action.CIERRE_EXCEPCIONAL,
                expected_version=ticket.version,
                text="Por mi cuenta.",
            )


def test_an_exceptional_close_is_only_for_resolved_tickets(
    app,
    supervisor,
    ticket_id,
):
    with app.app_context():
        ticket = ticket_by_public_id(ticket_id)

        with pytest.raises(StateTransitionError, match="no está disponible"):
            change_state(
                ticket,
                actor=db.session.get(User, supervisor["id"]),
                action=Action.CIERRE_EXCEPCIONAL,
                expected_version=ticket.version,
                text="Sin pasar por Resuelto.",
            )


def test_a_resolved_ticket_without_requesters_is_closed_exceptionally(
    app,
    catalog,
    tech,
    supervisor,
):
    # Sin solicitante nadie puede confirmar y el cierre automático llega en
    # v0.5.0: hasta entonces lo cierra el Supervisor o el Administrador.
    public_id = make_ticket(app, catalog, tech["id"])

    with app.app_context():
        act(public_id, tech["id"], Action.RESOLVER)
        ticket = ticket_by_public_id(public_id)

        assert {
            o.info.action
            for o in available_actions(ticket, db.session.get(User, tech["id"]))
        } == {Action.REABRIR}
        assert {
            o.info.action
            for o in available_actions(
                ticket, db.session.get(User, supervisor["id"])
            )
        } == {Action.CIERRE_EXCEPCIONAL, Action.REABRIR}
