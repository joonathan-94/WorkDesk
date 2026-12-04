"""Ayudantes y fixtures que comparten los módulos de tests de las relaciones entre tickets y
los duplicados (`test_ticket_relations_rules.py`, `test_ticket_relations_service.py`,
`test_ticket_duplicates.py` y `test_ticket_relations_screens.py`).

El módulo único `test_ticket_relations.py` se repartió por tema en `v1.0.0` (entrega 5) sin
cambiar ninguna aserción.
"""

import pytest

from src.workdesk.extensions import db
from src.workdesk.models import TicketEvent, TicketHistory, TicketRelation
from src.workdesk.tickets.relations import add_relation, mark_duplicate, remove_relation
from tests.ticket_helpers import make_ticket, person, ticket_by_public_id


def add(public_id, other, user_id, **kwargs):
    relation = add_relation(
        ticket_by_public_id(public_id), other, actor=person(user_id), **kwargs
    )
    db.session.commit()

    return relation


def duplicate(public_id, principal, user_id, *, version=None, **kwargs):
    ticket = ticket_by_public_id(public_id)
    relation = mark_duplicate(
        ticket,
        principal,
        actor=person(user_id),
        expected_version=ticket.version if version is None else version,
        **kwargs,
    )
    db.session.commit()

    return relation


def remove(public_id, relation_id, user_id):
    remove_relation(ticket_by_public_id(public_id), relation_id, actor=person(user_id))
    db.session.commit()


def all_relations(active=None) -> list[TicketRelation]:
    statement = db.select(TicketRelation).order_by(TicketRelation.id)

    if active is not None:
        statement = statement.where(TicketRelation.activo.is_(active))

    return list(db.session.scalars(statement))


def relation_events(public_id) -> list[TicketHistory]:
    ticket = ticket_by_public_id(public_id)

    return list(
        db.session.scalars(
            db.select(TicketHistory)
            .where(
                TicketHistory.ticket_id == ticket.id,
                TicketHistory.tipo_evento.in_(
                    [
                        TicketEvent.RELACION_AGREGADA.value,
                        TicketEvent.RELACION_ELIMINADA.value,
                    ]
                ),
            )
            .order_by(TicketHistory.id)
        )
    )


@pytest.fixture()
def tech(make_user, catalog):
    return make_user("TECNICO", username="tecnico")


@pytest.fixture()
def requester(make_user, catalog):
    return make_user("SOLICITANTE", username="solicitante")


@pytest.fixture()
def pair(app, catalog, tech, requester):
    """Dos tickets abiertos: `a` y `b`."""
    return (
        make_ticket(app, catalog, tech["id"], requester_ids=[requester["id"]],
                    title="Ticket A"),
        make_ticket(app, catalog, tech["id"], title="Ticket B"),
    )


@pytest.fixture()
def trio(app, catalog, tech, pair):
    return (*pair, make_ticket(app, catalog, tech["id"], title="Ticket C"))
