"""Resolución, validación, cierre y reapertura de tickets: las reglas (docs/06, RN-53 a RN-73;
docs/08, secciones 15 a 24; docs/09, 16.1).

Cubre el plazo de reapertura de la configuración, el vocabulario de eventos, las políticas
por rol, las restricciones de la tabla `validaciones` y lo que cada rol ve en el historial.
Las acciones (resolver, cerrar, confirmar, rechazar, cierre excepcional y reabrir) están en
los módulos hermanos `test_ticket_resolve_and_close`,
`test_ticket_confirmation_and_rejection` y `test_ticket_reopen`; las pantallas, en
`test_ticket_resolution_screens`. Todas pasan por `change_state` (ver
`test_ticket_state_transitions.py` para las operativas): la regla del cierre es que un
ticket `CERRADO` siempre tiene fecha y motivo de cierre.
"""

from datetime import timedelta

import pytest
from sqlalchemy.exc import IntegrityError

from src.workdesk import create_app
from src.workdesk.extensions import db
from src.workdesk.models import HistoryVisibility, TicketEvent, User, Validation
from src.workdesk.models.ticket_history import (
    DEFAULT_EVENT_VISIBILITY,
    TICKET_EVENT_LABELS,
)
from src.workdesk.security import (
    CLOSED_STATE,
    RESOLVED_STATE,
    can_close_directly,
    can_close_exceptionally,
    can_reopen_ticket,
    can_resolve_ticket,
    can_validate_resolution,
)
from src.workdesk.tickets.history import describe_history_changes
from src.workdesk.tickets.service import CLOSED_STATE_CODE, list_ticket_history
from tests import resolution_helpers
from tests.resolution_helpers import Action, act, lifecycle_events
from tests.ticket_helpers import make_ticket, retire, set_state, ticket_by_public_id

# Los fixtures compartidos se enlazan por nombre: pytest los busca en el módulo del test.
other_requester = resolution_helpers.other_requester
requester = resolution_helpers.requester
resolved = resolution_helpers.resolved
supervisor = resolution_helpers.supervisor
tech = resolution_helpers.tech
ticket_id = resolution_helpers.ticket_id


# --- Constantes y configuración --------------------------------------------------


def test_the_policy_state_codes_match_the_catalog(app, seeded_catalogs):
    from src.workdesk.models import Estado

    with app.app_context():
        codes = set(db.session.scalars(db.select(Estado.codigo)))

    assert CLOSED_STATE == CLOSED_STATE_CODE
    assert {CLOSED_STATE, RESOLVED_STATE} <= codes


def test_the_default_reopen_window_is_thirty_days(app):
    assert app.config["REOPEN_WINDOW_DAYS"] == 30


@pytest.mark.parametrize("value", [0, -3])
def test_the_app_rejects_a_non_positive_reopen_window(value):
    config = {
        "TESTING": True,
        "SECRET_KEY": "test-secret-key",
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "REOPEN_WINDOW_DAYS": value,
    }

    with pytest.raises(RuntimeError, match="REOPEN_WINDOW_DAYS"):
        create_app(config)


@pytest.mark.parametrize(
    "event",
    [
        TicketEvent.TICKET_RESUELTO,
        TicketEvent.VALIDACION_ACEPTADA,
        TicketEvent.VALIDACION_RECHAZADA,
        TicketEvent.TICKET_CERRADO,
        TicketEvent.TICKET_REABIERTO,
    ],
)
def test_lifecycle_events_are_public_and_have_a_name(event):
    assert DEFAULT_EVENT_VISIBILITY[event] is HistoryVisibility.PUBLICO
    assert TICKET_EVENT_LABELS[event]


# --- Políticas -------------------------------------------------------------------


@pytest.mark.parametrize(
    ("role", "resolve_and_close", "exceptional"),
    [
        ("SOLICITANTE", False, False),
        ("TECNICO", True, False),
        ("SUPERVISOR", True, True),
        ("ADMINISTRADOR", True, True),
    ],
)
def test_resolution_and_closing_policies_by_role(
    app,
    make_user,
    role,
    resolve_and_close,
    exceptional,
):
    person = make_user(role, username="persona")

    with app.app_context():
        user = db.session.get(User, person["id"])

        assert can_resolve_ticket(user) is resolve_and_close
        assert can_close_directly(user) is resolve_and_close
        assert can_close_exceptionally(user) is exceptional


def test_inactive_users_have_no_resolution_policy(app, make_user):
    person = make_user("SUPERVISOR", username="inactivo", activo=False)

    with app.app_context():
        user = db.session.get(User, person["id"])

        assert not can_resolve_ticket(user)
        assert not can_close_directly(user)
        assert not can_close_exceptionally(user)


def test_only_a_current_requester_validates_the_resolution(
    app,
    make_user,
    catalog,
    tech,
    requester,
    other_requester,
    ticket_id,
):
    creator = make_user("SOLICITANTE", username="creador")
    own = make_ticket(app, catalog, creator["id"])
    retired_id = make_ticket(
        app, catalog, tech["id"], requester_ids=[other_requester["id"]]
    )
    retire(app, retired_id, other_requester["id"])

    with app.app_context():
        def can(person, public_id):
            return can_validate_resolution(
                db.session.get(User, person["id"]), ticket_by_public_id(public_id)
            )

        assert can(requester, ticket_id)
        # No es solicitante de ese ticket.
        assert not can(other_requester, ticket_id)
        # El creador que no figura como solicitante no responde por él.
        assert not can(creator, own)
        # Un solicitante retirado deja de responder por el ticket.
        assert not can(other_requester, retired_id)
        # Ni el personal valida por el solicitante.
        assert not can(tech, ticket_id)


def test_reopening_policy_for_staff_and_requesters(
    app,
    supervisor,
    tech,
    requester,
    other_requester,
    ticket_id,
):
    set_state(app, ticket_id, "CERRADO")

    with app.app_context():
        ticket = ticket_by_public_id(ticket_id)
        closed_at = ticket.fecha_cierre
        within = closed_at + timedelta(days=30)
        after = closed_at + timedelta(days=30, seconds=1)

        def can(person, now):
            return can_reopen_ticket(
                db.session.get(User, person["id"]),
                ticket,
                now=now,
                window_days=30,
            )

        # El personal reabre siempre, también fuera de plazo.
        assert can(tech, after)
        assert can(supervisor, after)
        # El solicitante, solo dentro del plazo (el límite exacto cuenta).
        assert can(requester, within)
        assert not can(requester, after)
        # Otra persona sin relación con el ticket no puede.
        assert not can(other_requester, within)


def test_a_requester_cannot_reopen_a_resolved_ticket(
    app,
    requester,
    resolved,
):
    # Un ticket Resuelto no se «reabre»: se rechaza la solución.
    with app.app_context():
        assert not can_reopen_ticket(
            db.session.get(User, requester["id"]),
            ticket_by_public_id(resolved),
        )


def test_the_reopen_window_comes_from_the_configuration(
    app,
    requester,
    ticket_id,
):
    set_state(app, ticket_id, "CERRADO")

    with app.app_context():
        ticket = ticket_by_public_id(ticket_id)
        user = db.session.get(User, requester["id"])
        later = ticket.fecha_cierre + timedelta(days=40)

        assert not can_reopen_ticket(user, ticket, now=later)

        app.config["REOPEN_WINDOW_DAYS"] = 60

        assert can_reopen_ticket(user, ticket, now=later)


def test_a_retired_requester_cannot_reopen(app, tech, requester, ticket_id):
    set_state(app, ticket_id, "CERRADO")
    retire(app, ticket_id, requester["id"])

    with app.app_context():
        assert not can_reopen_ticket(
            db.session.get(User, requester["id"]),
            ticket_by_public_id(ticket_id),
        )


def _validation(ticket, person_id, **values):
    defaults = {
        "ticket_id": ticket.id,
        "solicitante_id": person_id,
        "ciclo_resolucion": 1,
        "tipo_validacion": "ACEPTADA",
    }
    defaults.update(values)

    return Validation(**defaults)


# --- Base de datos: validaciones -------------------------------------------------


@pytest.mark.parametrize(
    "values",
    [
        {"tipo_validacion": "OTRA"},
        {"ciclo_resolucion": 0},
        # Un rechazo siempre explica por qué.
        {"tipo_validacion": "RECHAZADA", "motivo_rechazo": None},
        {"tipo_validacion": "RECHAZADA", "motivo_rechazo": "   "},
    ],
)
def test_the_database_rejects_invalid_validations(
    app,
    requester,
    ticket_id,
    values,
):
    with app.app_context():
        db.session.add(
            _validation(ticket_by_public_id(ticket_id), requester["id"], **values)
        )

        with pytest.raises(IntegrityError):
            db.session.commit()


def test_a_requester_validates_once_per_cycle_but_again_in_the_next(
    app,
    requester,
    ticket_id,
):
    with app.app_context():
        ticket = ticket_by_public_id(ticket_id)
        db.session.add(_validation(ticket, requester["id"]))
        db.session.commit()

        db.session.add(_validation(ticket, requester["id"], ciclo_resolucion=2))
        db.session.commit()

        db.session.add(_validation(ticket, requester["id"]))

        with pytest.raises(IntegrityError):
            db.session.commit()


# --- Historial: lo que ve cada rol -----------------------------------------------


def test_the_requester_receives_every_lifecycle_event(
    app,
    tech,
    requester,
    resolved,
):
    with app.app_context():
        act(resolved, requester["id"], Action.RECHAZAR, text="No sirvió.")
        act(resolved, tech["id"], Action.CIERRE_DIRECTO)

        history = list_ticket_history(
            ticket_by_public_id(resolved), db.session.get(User, requester["id"])
        )
        names = [h.tipo_evento for h in history]

        for event in (
            "TICKET_RESUELTO",
            "VALIDACION_RECHAZADA",
            "TICKET_REABIERTO",
            "TICKET_CERRADO",
        ):
            assert event in names


def test_history_lines_describe_the_lifecycle_events(
    app,
    tech,
    requester,
    resolved,
):
    with app.app_context():
        act(resolved, requester["id"], Action.CONFIRMAR)
        act(resolved, tech["id"], Action.REABRIR)

        lines = {
            e.tipo_evento: describe_history_changes(e)
            for e in lifecycle_events(resolved)
        }

        assert lines["TICKET_RESUELTO"] == [
            "Estado: «Nuevo» → «Resuelto»",
            "Resolución: «Se reinició el equipo.»",
        ]
        assert lines["TICKET_CERRADO"] == [
            "Estado: «Resuelto» → «Cerrado»",
            "Motivo de cierre: «Resolución validada»",
        ]
        assert lines["TICKET_REABIERTO"] == ["Estado: «Cerrado» → «En progreso»"]
        assert lines["VALIDACION_ACEPTADA"] == []
