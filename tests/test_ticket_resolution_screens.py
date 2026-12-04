"""Las pantallas de resolución, validación, cierre y reapertura (`GET, POST
/tickets/<n>/status/<accion>`; docs/11, UI-005 y UI-005A).

Qué botones ve cada rol, qué muestra cada pantalla de confirmación y qué responde cada ruta
(404, 403, conflicto de versión). Comparte ayudantes con `test_ticket_resolution_rules.py`
(`tests/resolution_helpers.py`).
"""

from datetime import UTC, datetime, timedelta

from src.workdesk.extensions import db
from src.workdesk.security import CLOSED_STATE, RESOLVED_STATE
from src.workdesk.tickets.state_actions import MAX_RESOLUTION_LENGTH
from tests import resolution_helpers
from tests.resolution_helpers import Action, _close_by_confirmation, act, close_reason
from tests.ticket_helpers import login, plain_text, retire, text, ticket_by_public_id

# Los fixtures compartidos se enlazan por nombre: pytest los busca en el módulo del test.
other_requester = resolution_helpers.other_requester
requester = resolution_helpers.requester
resolved = resolution_helpers.resolved
supervisor = resolution_helpers.supervisor
tech = resolution_helpers.tech
ticket_id = resolution_helpers.ticket_id


def url(public_id, slug):
    return f"/tickets/{public_id}/status/{slug}"


def version_of(app, public_id) -> int:
    with app.app_context():
        return ticket_by_public_id(public_id).version


def state_of(app, public_id) -> str:
    with app.app_context():
        return ticket_by_public_id(public_id).estado.codigo


# --- Pantallas -------------------------------------------------------------------


def test_the_technician_sees_resolve_and_close_buttons(
    client,
    tech,
    ticket_id,
):
    login(client, tech)
    html = client.get(f"/tickets/{ticket_id}").get_data(as_text=True)

    assert url(ticket_id, "resolve") in html
    assert url(ticket_id, "close") in html
    # Las acciones del solicitante no son botones del personal.
    assert url(ticket_id, "confirm") not in html
    assert url(ticket_id, "reject") not in html
    assert "¿Tu solicitud quedó resuelta?" not in html


def test_resolving_through_the_screen(client, app, tech, ticket_id):
    login(client, tech)

    screen = client.get(url(ticket_id, "resolve"))

    assert screen.status_code == 200
    assert "Explicación de la solución" in text(screen)

    response = client.post(
        url(ticket_id, "resolve"),
        data={"version": version_of(app, ticket_id), "texto": "Cable cambiado."},
        follow_redirects=True,
    )
    page = plain_text(response)

    assert f"El ticket #{ticket_id} quedó «Resuelto», pendiente de validación." in page
    assert state_of(app, ticket_id) == RESOLVED_STATE
    # La explicación aparece en su tarjeta y la fecha en el resumen.
    assert "Resolución" in page
    assert "Cable cambiado." in page
    assert "Resuelto" in page


def test_a_resolution_over_the_limit_is_an_error_in_the_screen(
    client,
    app,
    tech,
    ticket_id,
):
    login(client, tech)
    response = client.post(
        url(ticket_id, "resolve"),
        data={
            "version": version_of(app, ticket_id),
            "texto": "x" * (MAX_RESOLUTION_LENGTH + 1),
        },
    )

    assert response.status_code == 200
    assert f"Máximo {MAX_RESOLUTION_LENGTH} caracteres." in text(response)
    assert state_of(app, ticket_id) == "NUEVO"


def test_the_direct_close_screen_offers_only_its_two_reasons(
    client,
    tech,
    ticket_id,
):
    login(client, tech)
    page = plain_text(client.get(url(ticket_id, "close")))

    assert "Cierre directo" in page
    assert "Cancelación" in page

    for other in ("Duplicado", "Inactividad", "Resolución validada", "Cierre excepcional"):
        assert other not in page


def test_closing_directly_through_the_screen(client, app, tech, ticket_id):
    login(client, tech)

    with app.app_context():
        reason_id = close_reason("CANCELACION").id

    response = client.post(
        url(ticket_id, "close"),
        data={
            "version": version_of(app, ticket_id),
            "motivo_cierre": reason_id,
            "texto": "Ya no se necesita.",
        },
        follow_redirects=True,
    )
    page = plain_text(response)

    assert f"El ticket #{ticket_id} quedó «Cerrado»." in page
    assert state_of(app, ticket_id) == CLOSED_STATE
    # El resumen indica cuándo y por qué se cerró.
    assert "Cerrado" in page and "Cancelación" in page

    with app.app_context():
        assert ticket_by_public_id(ticket_id).motivo_cierre.codigo == "CANCELACION"


def test_the_direct_close_defaults_to_its_standard_reason(
    client,
    app,
    tech,
    ticket_id,
):
    login(client, tech)
    client.post(
        url(ticket_id, "close"),
        data={"version": version_of(app, ticket_id)},
    )

    with app.app_context():
        assert ticket_by_public_id(ticket_id).motivo_cierre.codigo == "CIERRE_DIRECTO"


def test_a_close_reason_from_another_path_is_rejected_in_the_screen(
    client,
    app,
    tech,
    ticket_id,
):
    login(client, tech)

    with app.app_context():
        duplicate = close_reason("DUPLICADO").id

    response = client.post(
        url(ticket_id, "close"),
        data={"version": version_of(app, ticket_id), "motivo_cierre": duplicate},
    )

    assert response.status_code == 200
    assert "Selecciona un motivo de la lista." in text(response)
    assert state_of(app, ticket_id) == "NUEVO"


def test_the_requester_sees_the_validation_prompt_when_resolved(
    client,
    requester,
    resolved,
):
    login(client, requester)
    response = client.get(f"/tickets/{resolved}")
    html = response.get_data(as_text=True)
    page = plain_text(response)

    assert "El equipo indicó que tu solicitud está resuelta." in page
    assert "¿Tu solicitud quedó resuelta?" in page
    assert "No, necesito más ayuda" in page
    assert "Sí, está resuelto" in page
    assert url(resolved, "confirm") in html
    assert url(resolved, "reject") in html
    # La explicación de la solución está a la vista para revisarla.
    assert "Se reinició el equipo." in page


def test_the_validation_prompt_is_only_for_a_requester_of_a_resolved_ticket(
    client,
    app,
    make_user,
    catalog,
    tech,
    requester,
    other_requester,
    ticket_id,
):
    prompt = "¿Tu solicitud quedó resuelta?"

    # Un solicitante con el ticket aún sin resolver: no hay nada que validar.
    login(client, requester)
    assert prompt not in plain_text(client.get(f"/tickets/{ticket_id}"))
    client.post("/logout")

    # El personal no valida por el solicitante.
    with app.app_context():
        act(ticket_id, tech["id"], Action.RESOLVER)

    login(client, tech)
    assert prompt not in plain_text(client.get(f"/tickets/{ticket_id}"))
    client.post("/logout")

    # Un solicitante retirado deja de ver el ticket (404), así que tampoco el aviso.
    retire(app, ticket_id, requester["id"])
    login(client, requester)
    assert client.get(f"/tickets/{ticket_id}").status_code == 404


def test_confirming_through_the_screen(client, app, requester, resolved):
    login(client, requester)

    screen = client.get(url(resolved, "confirm"))

    assert screen.status_code == 200
    assert "Al confirmar, el ticket se cierra." in text(screen)

    response = client.post(
        url(resolved, "confirm"),
        data={"version": version_of(app, resolved)},
        follow_redirects=True,
    )
    page = plain_text(response)

    assert f"Gracias. El ticket #{resolved} quedó «Cerrado»." in page
    assert state_of(app, resolved) == CLOSED_STATE
    assert "Resolución validada" in page
    # Cerrado: el aviso ya no se ofrece y sí reabrir, dentro del plazo.
    assert "¿Tu solicitud quedó resuelta?" not in page
    assert url(resolved, "reopen") in response.get_data(as_text=True)


def test_rejecting_through_the_screen_needs_an_explanation(
    client,
    app,
    requester,
    resolved,
):
    login(client, requester)

    screen = client.get(url(resolved, "reject"))

    assert "¿Qué falta por resolver?" in text(screen)

    empty = client.post(
        url(resolved, "reject"),
        data={"version": version_of(app, resolved), "texto": ""},
    )

    assert empty.status_code == 200
    assert "Cuéntanos por qué no quedó resuelto." in text(empty)
    assert state_of(app, resolved) == RESOLVED_STATE

    response = client.post(
        url(resolved, "reject"),
        data={"version": version_of(app, resolved), "texto": "Sigue fallando."},
        follow_redirects=True,
    )
    page = plain_text(response)

    assert f"Enviamos tu respuesta. El ticket #{resolved} volvió a «En progreso»." in page
    assert state_of(app, resolved) == "EN_PROGRESO"
    # El solicitante ve el motivo de su propio rechazo en el historial.
    assert "Motivo del rechazo: Sigue fallando." in page


def test_staff_see_the_rejection_reason_and_the_closing_notes(
    client,
    app,
    tech,
    requester,
    resolved,
):
    with app.app_context():
        act(resolved, requester["id"], Action.RECHAZAR, text="Sigue fallando.")
        act(
            resolved,
            tech["id"],
            Action.CIERRE_DIRECTO,
            text="Nota solo para el equipo.",
        )

    login(client, tech)
    staff_page = plain_text(client.get(f"/tickets/{resolved}"))

    assert "Motivo del rechazo: Sigue fallando." in staff_page
    assert "Motivo: Nota solo para el equipo." in staff_page
    client.post("/logout")

    # El Solicitante ve el rechazo (es suyo) pero no la nota del personal.
    login(client, requester)
    requester_page = plain_text(client.get(f"/tickets/{resolved}"))

    assert "Motivo del rechazo: Sigue fallando." in requester_page
    assert "Nota solo para el equipo." not in requester_page
    assert "Ticket cerrado" in requester_page


def test_the_requester_cannot_use_the_staff_state_screens(
    client,
    app,
    requester,
    resolved,
):
    login(client, requester)

    for slug in ("start", "hold", "resume", "resolve", "close", "close-exceptional"):
        assert client.get(url(resolved, slug)).status_code == 403
        assert (
            client.post(
                url(resolved, slug), data={"version": 2, "texto": "x"}
            ).status_code
            == 403
        )

    assert state_of(app, resolved) == RESOLVED_STATE


def test_staff_cannot_use_the_requester_screens(client, app, tech, resolved):
    login(client, tech)

    for slug in ("confirm", "reject"):
        assert client.get(url(resolved, slug)).status_code == 403
        assert (
            client.post(
                url(resolved, slug),
                data={"version": version_of(app, resolved), "texto": "x"},
            ).status_code
            == 403
        )

    assert state_of(app, resolved) == RESOLVED_STATE


def test_a_stranger_gets_a_404_on_every_new_screen(
    client,
    other_requester,
    resolved,
):
    login(client, other_requester)

    for slug in ("confirm", "reject", "resolve", "close", "reopen", "close-exceptional"):
        assert client.get(url(resolved, slug)).status_code == 404
        assert client.post(url(resolved, slug), data={"version": 2}).status_code == 404


def test_only_a_supervisor_can_open_the_exceptional_close(
    client,
    app,
    tech,
    supervisor,
    resolved,
):
    login(client, tech)
    assert client.get(url(resolved, "close-exceptional")).status_code == 403
    client.post("/logout")

    login(client, supervisor)
    screen = client.get(url(resolved, "close-exceptional"))

    assert screen.status_code == 200
    assert "Por qué se cierra sin la validación del solicitante" in text(screen)

    empty = client.post(
        url(resolved, "close-exceptional"),
        data={"version": version_of(app, resolved), "texto": ""},
    )

    assert "Explica por qué se cierra de forma excepcional." in text(empty)
    assert state_of(app, resolved) == RESOLVED_STATE

    response = client.post(
        url(resolved, "close-exceptional"),
        data={"version": version_of(app, resolved), "texto": "No responde."},
        follow_redirects=True,
    )

    assert "(cierre excepcional)" in plain_text(response)
    assert state_of(app, resolved) == CLOSED_STATE


def test_staff_reopen_a_closed_ticket_through_the_screen(
    client,
    app,
    tech,
    requester,
    resolved,
):
    _close_by_confirmation(app, resolved, requester)
    login(client, tech)

    detail = client.get(f"/tickets/{resolved}")

    assert url(resolved, "reopen") in detail.get_data(as_text=True)
    assert client.get(url(resolved, "reopen")).status_code == 200

    response = client.post(
        url(resolved, "reopen"),
        data={"version": version_of(app, resolved)},
        follow_redirects=True,
    )

    assert f"El ticket #{resolved} se reabrió y está «En progreso»." in plain_text(
        response
    )
    assert state_of(app, resolved) == "EN_PROGRESO"


def test_a_requester_reopens_through_the_screen_within_the_window(
    client,
    app,
    requester,
    resolved,
):
    _close_by_confirmation(app, resolved, requester)
    login(client, requester)

    response = client.post(
        url(resolved, "reopen"),
        data={"version": version_of(app, resolved)},
        follow_redirects=True,
    )

    assert state_of(app, resolved) == "EN_PROGRESO"
    # Reabierto, puede explicar la situación con un comentario público.
    assert "Publicar" in plain_text(response)


def test_a_requester_cannot_reopen_after_the_window_in_the_interface(
    client,
    app,
    requester,
    resolved,
):
    _close_by_confirmation(app, resolved, requester)

    with app.app_context():
        ticket_by_public_id(resolved).fecha_cierre = datetime.now(UTC) - timedelta(days=45)
        db.session.commit()

    login(client, requester)
    html = client.get(f"/tickets/{resolved}").get_data(as_text=True)

    assert url(resolved, "reopen") not in html
    assert client.get(url(resolved, "reopen")).status_code == 403
    assert (
        client.post(
            url(resolved, "reopen"), data={"version": version_of(app, resolved)}
        ).status_code
        == 403
    )
    assert state_of(app, resolved) == CLOSED_STATE

    # Con un plazo mayor vuelve a poder.
    app.config["REOPEN_WINDOW_DAYS"] = 60

    assert client.get(url(resolved, "reopen")).status_code == 200


def test_a_closed_ticket_still_refuses_the_other_screens(
    client,
    app,
    tech,
    ticket_id,
):
    with app.app_context():
        act(ticket_id, tech["id"], Action.CIERRE_DIRECTO)

    login(client, tech)

    for slug in ("start", "resolve", "close"):
        response = client.get(url(ticket_id, slug), follow_redirects=True)

        assert "Un ticket cerrado no se puede modificar." in plain_text(response)

    assert state_of(app, ticket_id) == CLOSED_STATE


def test_a_stale_version_in_the_screen_is_a_conflict(client, app, tech, ticket_id):
    login(client, tech)
    response = client.post(
        url(ticket_id, "close"),
        data={"version": 99},
        follow_redirects=True,
    )

    assert "Otra persona modificó este ticket" in plain_text(response)
    assert state_of(app, ticket_id) == "NUEVO"


def test_an_action_that_no_longer_applies_redirects_with_a_notice(
    client,
    app,
    requester,
    ticket_id,
):
    # El ticket aún no está Resuelto: no hay nada que confirmar.
    login(client, requester)
    response = client.get(url(ticket_id, "confirm"), follow_redirects=True)

    assert "Esta acción no está disponible para el estado actual del ticket." in plain_text(
        response
    )
    assert state_of(app, ticket_id) == "NUEVO"


def test_the_closed_summary_shows_when_and_why(client, app, tech, ticket_id):
    with app.app_context():
        act(ticket_id, tech["id"], Action.CIERRE_DIRECTO)

    login(client, tech)
    page = plain_text(client.get(f"/tickets/{ticket_id}"))

    assert "Cerrado" in page
    assert "Cierre directo" in page
