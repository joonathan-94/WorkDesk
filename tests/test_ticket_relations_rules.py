"""Relaciones entre tickets: el catálogo, la base de datos, las políticas y el historial
(docs/06, RN-162; docs/09, 19).

Los tipos de relación y la configuración, las restricciones de `tickets_relaciones`, cómo se
escribe el número de un ticket y lo que cada rol ve en el historial. El servicio está en
`test_ticket_relations_service.py`, los duplicados en `test_ticket_duplicates.py` y las
pantallas en `test_ticket_relations_screens.py`.
"""

import pytest
from sqlalchemy.exc import IntegrityError

from src.workdesk.extensions import db
from src.workdesk.models import (
    HistoryVisibility,
    RelationType,
    TicketEvent,
    TicketRelation,
    TipoRelacionTicket,
)
from src.workdesk.models.ticket_history import (
    DEFAULT_EVENT_VISIBILITY,
    TICKET_EVENT_LABELS,
)
from src.workdesk.security import can_manage_relations
from src.workdesk.tickets.history import describe_history_changes
from src.workdesk.tickets.relations import parse_ticket_number
from src.workdesk.tickets.service import TicketRuleError, list_ticket_history
from tests import relation_helpers
from tests.relation_helpers import (
    add,
    all_relations,
    duplicate,
    relation_events,
    remove,
)
from tests.ticket_helpers import person, ticket_by_public_id

# Los fixtures compartidos se enlazan por nombre: pytest los busca en el módulo del test.
pair = relation_helpers.pair
requester = relation_helpers.requester
tech = relation_helpers.tech
trio = relation_helpers.trio


def type_of(code) -> TipoRelacionTicket:
    return db.session.scalar(
        db.select(TipoRelacionTicket).where(TipoRelacionTicket.codigo == code)
    )


# --- Catálogo y configuración ----------------------------------------------------


def test_the_seed_loads_both_relation_types(app, seeded_catalogs):
    with app.app_context():
        duplicate_type = type_of("DUPLICADO")
        related_type = type_of("RELACIONADO")

        assert duplicate_type.es_simetrica is False
        assert related_type.es_simetrica is True
        assert duplicate_type.activo and related_type.activo
        assert {t.value for t in RelationType} == {"DUPLICADO", "RELACIONADO"}


@pytest.mark.parametrize(
    "event",
    [TicketEvent.RELACION_AGREGADA, TicketEvent.RELACION_ELIMINADA],
)
def test_relation_events_are_internal_and_have_a_name(event):
    assert DEFAULT_EVENT_VISIBILITY[event] is HistoryVisibility.INTERNO
    assert TICKET_EVENT_LABELS[event]


@pytest.mark.parametrize(
    ("role", "allowed"),
    [
        ("SOLICITANTE", False),
        ("TECNICO", True),
        ("SUPERVISOR", True),
        ("ADMINISTRADOR", True),
    ],
)
def test_only_staff_manage_relations(app, make_user, catalog, role, allowed):
    someone = make_user(role, username="alguien")

    with app.app_context():
        assert can_manage_relations(person(someone["id"])) is allowed


def test_inactive_users_do_not_manage_relations(app, make_user, catalog):
    inactive = make_user("SUPERVISOR", username="inactivo", activo=False)

    with app.app_context():
        assert not can_manage_relations(person(inactive["id"]))


def _row(a, b, code, user_id, **values):
    return TicketRelation(
        ticket_origen_id=a.id,
        ticket_destino_id=b.id,
        tipo_relacion_id=type_of(code).id,
        usuario_creacion_id=user_id,
        **values,
    )


# --- Base de datos ---------------------------------------------------------------


def test_the_database_rejects_a_ticket_related_to_itself(app, tech, pair):
    with app.app_context():
        a = ticket_by_public_id(pair[0])
        db.session.add(_row(a, a, "RELACIONADO", tech["id"]))

        with pytest.raises(IntegrityError):
            db.session.commit()


def test_the_database_rejects_a_repeated_pair_even_inverted(app, tech, pair):
    with app.app_context():
        a, b = ticket_by_public_id(pair[0]), ticket_by_public_id(pair[1])
        db.session.add(_row(a, b, "RELACIONADO", tech["id"]))
        db.session.commit()

        db.session.add(_row(b, a, "RELACIONADO", tech["id"]))

        with pytest.raises(IntegrityError):
            db.session.commit()

        db.session.rollback()
        db.session.add(_row(a, b, "RELACIONADO", tech["id"]))

        with pytest.raises(IntegrityError):
            db.session.commit()


def test_different_types_can_link_the_same_pair(app, tech, pair):
    with app.app_context():
        a, b = ticket_by_public_id(pair[0]), ticket_by_public_id(pair[1])
        db.session.add_all(
            [
                _row(a, b, "RELACIONADO", tech["id"]),
                _row(a, b, "DUPLICADO", tech["id"]),
            ]
        )
        db.session.commit()

        assert len(all_relations()) == 2


def test_a_deactivated_relation_allows_a_new_one(app, tech, pair):
    with app.app_context():
        a, b = ticket_by_public_id(pair[0]), ticket_by_public_id(pair[1])
        first = _row(a, b, "RELACIONADO", tech["id"])
        db.session.add(first)
        db.session.commit()

        first.activo = False
        first.fecha_desactivacion = db.func.now()
        first.usuario_desactivacion_id = tech["id"]
        db.session.commit()

        db.session.add(_row(b, a, "RELACIONADO", tech["id"]))
        db.session.commit()

        assert len(all_relations()) == 2
        assert len(all_relations(active=True)) == 1


@pytest.mark.parametrize(
    "values",
    [
        {"activo": False},  # inactiva sin fecha
        {"fecha_desactivacion": db.func.now()},  # activa con fecha
    ],
)
def test_the_database_checks_the_deactivation_is_coherent(app, tech, pair, values):
    with app.app_context():
        a, b = ticket_by_public_id(pair[0]), ticket_by_public_id(pair[1])
        db.session.add(_row(a, b, "RELACIONADO", tech["id"], **values))

        with pytest.raises(IntegrityError):
            db.session.commit()


# --- Número de ticket ------------------------------------------------------------


@pytest.mark.parametrize(
    ("value", "expected"),
    [("12", "12"), ("#12", "12"), (" # 12 ", "12"), ("007", "7")],
)
def test_the_ticket_number_accepts_common_forms(value, expected):
    assert parse_ticket_number(value) == expected


@pytest.mark.parametrize("value", [None, "", "  ", "abc", "1.5", "-3", "12a", "#"])
def test_the_ticket_number_rejects_anything_else(value):
    with pytest.raises(TicketRuleError, match="número del ticket"):
        parse_ticket_number(value)


# --- Historial: lo que ve cada rol -----------------------------------------------


def test_the_requester_never_receives_the_relation_events(
    app,
    tech,
    requester,
    pair,
):
    dup, principal = pair

    with app.app_context():
        add(dup, principal, tech["id"])
        history = list_ticket_history(ticket_by_public_id(dup), person(requester["id"]))

        assert "RELACION_AGREGADA" not in [h.tipo_evento for h in history]

        staff = list_ticket_history(ticket_by_public_id(dup), person(tech["id"]))

        assert "RELACION_AGREGADA" in [h.tipo_evento for h in staff]


def test_history_lines_describe_the_relation_events(app, tech, trio):
    a, b, c = trio

    with app.app_context():
        add(a, b, tech["id"])
        duplicate(c, b, tech["id"])
        removal = add(a, c, tech["id"])
        remove(a, removal.id, tech["id"])

        lines = [
            describe_history_changes(event)
            for event in relation_events(a) + relation_events(c)
        ]

        assert [f"Relacionado con #{b}"] in lines
        assert [f"Duplicado de #{b}"] in lines
        assert [f"Relación con #{c} eliminada"] in lines
