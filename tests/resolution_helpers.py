"""Ayudantes y fixtures que comparten los módulos de tests de la resolución, el cierre y la
reapertura de tickets (`test_ticket_resolution_*.py`, `test_ticket_resolve_and_close.py`,
`test_ticket_confirmation_and_rejection.py` y `test_ticket_reopen.py`).

El módulo único `test_ticket_resolution.py` creció hasta casi 2000 líneas y se repartió por
tema en `v1.0.0` (entrega 5) sin cambiar ninguna aserción.
"""

import pytest

from src.workdesk.extensions import db
from src.workdesk.models import (
    MotivoCierre,
    StateAction,
    TicketEvent,
    TicketHistory,
    User,
    Validation,
)
from src.workdesk.tickets.lifecycle import change_state
from src.workdesk.tickets.service import CLOSED_STATE_CODE
from tests.ticket_helpers import make_ticket, ticket_by_public_id

Action = StateAction


LIFECYCLE_EVENTS = {
    TicketEvent.TICKET_RESUELTO.value,
    TicketEvent.VALIDACION_ACEPTADA.value,
    TicketEvent.VALIDACION_RECHAZADA.value,
    TicketEvent.TICKET_CERRADO.value,
    TicketEvent.TICKET_REABIERTO.value,
    TicketEvent.ESTADO_CAMBIADO.value,
}


def act(public_id, user_id, action, *, version=None, **kwargs):
    """Ejecuta `change_state` y confirma. Devuelve el estado nuevo."""
    ticket = ticket_by_public_id(public_id)

    new_state = change_state(
        ticket,
        actor=db.session.get(User, user_id),
        action=action,
        expected_version=ticket.version if version is None else version,
        **kwargs,
    )
    db.session.commit()

    return new_state


def lifecycle_events(public_id) -> list[TicketHistory]:
    ticket = ticket_by_public_id(public_id)

    return [
        event
        for event in db.session.scalars(
            db.select(TicketHistory)
            .where(TicketHistory.ticket_id == ticket.id)
            .order_by(TicketHistory.id)
        )
        if event.tipo_evento in LIFECYCLE_EVENTS
    ]


def event_names(public_id) -> list[str]:
    return [event.tipo_evento for event in lifecycle_events(public_id)]


def validations(public_id) -> list[Validation]:
    ticket = ticket_by_public_id(public_id)

    return list(
        db.session.scalars(
            db.select(Validation)
            .where(Validation.ticket_id == ticket.id)
            .order_by(Validation.id)
        )
    )


def close_reason(code) -> MotivoCierre:
    return db.session.scalar(
        db.select(MotivoCierre).where(MotivoCierre.codigo == code)
    )


def assert_consistent_closure(ticket):
    """La regla del cierre: CERRADO ⇒ fecha y motivo de cierre; y al revés,
    un ticket que no está cerrado no los tiene."""
    if ticket.estado.codigo == CLOSED_STATE_CODE:
        assert ticket.fecha_cierre is not None
        assert ticket.motivo_cierre_id is not None
    else:
        assert ticket.fecha_cierre is None
        assert ticket.motivo_cierre_id is None
        assert ticket.cerrado_por_usuario_id is None
        assert ticket.cerrado_automaticamente is False


@pytest.fixture()
def tech(make_user, catalog):
    return make_user("TECNICO", username="tecnico")


@pytest.fixture()
def supervisor(make_user, catalog):
    return make_user("SUPERVISOR", username="supervisor")


@pytest.fixture()
def requester(make_user, catalog):
    return make_user("SOLICITANTE", username="solicitante")


@pytest.fixture()
def other_requester(make_user, catalog):
    return make_user("SOLICITANTE", username="solicitante2")


@pytest.fixture()
def ticket_id(app, catalog, tech, requester):
    """Ticket nuevo con un solicitante, creado por el Técnico."""
    return make_ticket(app, catalog, tech["id"], requester_ids=[requester["id"]])


@pytest.fixture()
def resolved(app, ticket_id, tech):
    """El mismo ticket, ya Resuelto."""
    with app.app_context():
        act(ticket_id, tech["id"], Action.RESOLVER, text="Se reinició el equipo.")

    return ticket_id


def _close_by_confirmation(app, public_id, requester):
    with app.app_context():
        act(public_id, requester["id"], Action.CONFIRMAR)
