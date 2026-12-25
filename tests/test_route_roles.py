"""Cada ruta declara quién puede usarla, y una ruta nueva obliga a decidirlo.

`test_route_authorization.py` recorre el mapa de rutas y comprueba la propiedad del ticket y
la frontera entre el Solicitante y el personal. Lo que ese recorrido no ve es la frontera
de dentro del personal: una ruta nueva de «solo Supervisor» que olvidara su comprobación
pasaría todas las pruebas, porque el Técnico entra igual. Aquí cada ruta cae en una de
cuatro clases y una ruta que no cae en ninguna hace fallar la suite:

- **Pública** (`PUBLIC`): se puede abrir sin sesión.
- **Cualquier persona con sesión** (`AUTHENTICATED`): la visibilidad la decide la consulta.
- **Restringida por rol** (decorador `roles_required`): declara sus roles
  (`required_roles`) y estos deben ser los de su área (`ROLES_BY_AREA`).
- **De un ticket** (`TICKET_ROUTES`): comprueba el acceso al ticket y su política dentro de
  la vista; aquí se fija el rol mínimo de cada una y se comprueba, con las sesiones de
  verdad, que los roles de fuera reciben 403.

Si un test falla porque se añadió una ruta, no se «arregla» el test: se decide quién la
usa y se declara aquí.
"""

import pytest

from src.workdesk.security import RoleCode
from tests.test_route_authorization import STAFF_METHODS, build, ticket_routes
from tests.ticket_helpers import login, make_ticket

ADMIN = RoleCode.ADMINISTRADOR
SUPERVISOR = RoleCode.SUPERVISOR
TECHNICIAN = RoleCode.TECNICO
REQUESTER = RoleCode.SOLICITANTE

EVERYONE = frozenset(RoleCode)
STAFF = frozenset({TECHNICIAN, SUPERVISOR, ADMIN})
SUPERVISION = frozenset({SUPERVISOR, ADMIN})

PUBLIC = {"static", "system.health", "auth.login", "main.index"}

# Con sesión y sin más condición de rol: cada una filtra lo que ve con su consulta.
AUTHENTICATED = {
    "account.change_password",
    "account.index",
    "account.shortcuts",
    "account.theme",
    "auth.logout",
    "main.dashboard",
    "notifications.list_notifications_page",
    "notifications.open_notification",
    "notifications.read_all_notifications",
    "notifications.read_notification",
    "notifications.unread_count",
    "knowledge.detail",
    "knowledge.index",
    "knowledge.suggest",
}

# Los roles de cada área para las rutas con `roles_required`. Un área puede tener varias
# combinaciones (en `groups`, el Administrador gestiona y el Supervisor consulta los suyos).
ROLES_BY_AREA = {
    "users": {frozenset({ADMIN})},
    "catalogs": {frozenset({ADMIN})},
    "admin": {frozenset({ADMIN})},
    "sla": {frozenset({ADMIN})},
    "groups": {frozenset({ADMIN}), SUPERVISION},
    "reassignment": {SUPERVISION},
    "workload": {STAFF},
    "reports": {STAFF},
    "knowledge": {STAFF},
    # Dar de baja y reactivar, solo Supervisión.
    "assets": {STAFF, SUPERVISION},
    # Eliminar un proyecto vacío, solo el Administrador; cada ruta comprueba además el proyecto.
    "projects": {STAFF, frozenset({ADMIN})},
    "tasks": {STAFF},
    "my_tasks": {STAFF},
}

# Las rutas de un ticket y los roles que, como mínimo, pueden usarlas. «Todos» y «personal»
# no se vuelven a comprobar aquí (`test_route_authorization` ya lo hace); lo que se fija es
# lo más estrecho: solo Supervisión o solo un Técnico.
TICKET_ROUTES = {
    # Todos los que ven el ticket; cada una vuelve a comprobar su caso.
    "tickets.add_ticket_attachments": EVERYONE,
    "tickets.add_ticket_comment": EVERYONE,
    "tickets.change_ticket_state": EVERYONE,
    "tickets.delete_ticket_attachment": EVERYONE,
    "tickets.delete_ticket_comment": EVERYONE,
    "tickets.detail": EVERYONE,
    "tickets.download_ticket_archive": EVERYONE,
    "tickets.download_ticket_attachment": EVERYONE,
    "tickets.edit_ticket_comment": EVERYONE,
    "tickets.export_tickets": EVERYONE,
    "tickets.list_tickets_page": EVERYONE,
    "tickets.new_ticket": EVERYONE,
    "tickets.preview_ticket_attachment": EVERYONE,
    # El personal.
    "tickets.add_ticket_article": STAFF,
    "tickets.add_ticket_asset": STAFF,
    "tickets.add_ticket_relation": STAFF,
    "tickets.add_ticket_requester": STAFF,
    "tickets.change_ticket_priority": STAFF,
    "tickets.edit_ticket": STAFF,
    "tickets.add_ticket_project_task": STAFF,
    "tickets.edit_ticket_task": STAFF,
    "tickets.finish_ticket_task": STAFF,
    "tickets.new_ticket_project_task": STAFF,
    "tickets.new_ticket_task": STAFF,
    "tickets.project_tasks_page": STAFF,
    "tickets.remove_ticket_project_task": STAFF,
    "tickets.remove_ticket_task": STAFF,
    "tickets.assets_page": STAFF,
    "tickets.knowledge_page": STAFF,
    "tickets.mark_ticket_duplicate": STAFF,
    "tickets.relations_page": STAFF,
    "tickets.release_ticket_lock": STAFF,
    "tickets.remove_ticket_article": STAFF,
    "tickets.remove_ticket_asset": STAFF,
    "tickets.remove_ticket_relation": STAFF,
    "tickets.remove_ticket_requester": STAFF,
    "tickets.remove_ticket_technician": STAFF,  # el Técnico, solo su propia asignación
    "tickets.renew_ticket_lock": STAFF,
    "tickets.requesters_page": STAFF,
    # Supervisión: asignar a otras personas, fijar el grupo, escalar y liberar bloqueos.
    "tickets.add_ticket_technician": SUPERVISION,
    "tickets.assignment_page": SUPERVISION,
    "tickets.escalate": SUPERVISION,
    "tickets.revoke_ticket_lock": SUPERVISION,
    "tickets.set_ticket_group": SUPERVISION,
    # Solo un Técnico figura como técnico de un ticket.
    "tickets.assign_me": frozenset({TECHNICIAN}),
    "tickets.unassign_me": frozenset({TECHNICIAN}),
}


def area_of(endpoint: str) -> str:
    return endpoint.split(".")[0]


def test_every_route_is_classified(app):
    unclassified = []

    for rule in app.url_map.iter_rules():
        endpoint = rule.endpoint
        declared = getattr(app.view_functions[endpoint], "required_roles", None)

        if declared or endpoint in PUBLIC | AUTHENTICATED | set(TICKET_ROUTES):
            continue

        unclassified.append(f"{endpoint} ({rule.rule})")

    assert not unclassified, (
        "Estas rutas no declaran quién puede usarlas. Protégelas con `roles_required` o, "
        "si la comprobación vive dentro de la vista, añádelas a `AUTHENTICATED` o a "
        f"`TICKET_ROUTES` con su rol mínimo: {sorted(unclassified)}"
    )


def test_the_declared_lists_have_no_dead_entries(app):
    existing = {rule.endpoint for rule in app.url_map.iter_rules()}
    listed = PUBLIC | AUTHENTICATED | set(TICKET_ROUTES)

    assert listed <= existing, f"Rutas que ya no existen: {sorted(listed - existing)}"


def test_a_route_is_in_one_class_only(app):
    both = [
        rule.endpoint
        for rule in app.url_map.iter_rules()
        if getattr(app.view_functions[rule.endpoint], "required_roles", None)
        and rule.endpoint in PUBLIC | AUTHENTICATED | set(TICKET_ROUTES)
    ]

    assert both == []


def test_every_ticket_route_is_in_the_ticket_table(app):
    ticket_endpoints = {
        rule.endpoint for rule in app.url_map.iter_rules() if rule.endpoint.startswith("tickets.")
    }

    assert ticket_endpoints == set(TICKET_ROUTES)


def test_the_role_restricted_routes_declare_the_roles_of_their_area(app):
    wrong = []

    for rule in app.url_map.iter_rules():
        declared = getattr(app.view_functions[rule.endpoint], "required_roles", None)

        if not declared:
            continue

        allowed = ROLES_BY_AREA.get(area_of(rule.endpoint))

        if allowed is None or declared not in allowed:
            wrong.append(f"{rule.endpoint}: {sorted(declared)}")

    assert not wrong, f"Roles que no corresponden al área de la ruta: {wrong}"


def test_there_are_role_restricted_routes_in_every_area(app):
    # Si un área se queda sin rutas decoradas, su fila de `ROLES_BY_AREA` es decorativa.
    areas = {
        area_of(rule.endpoint)
        for rule in app.url_map.iter_rules()
        if getattr(app.view_functions[rule.endpoint], "required_roles", None)
    }

    assert areas == set(ROLES_BY_AREA)


# --- Los roles de fuera reciben 403 con las sesiones de verdad ---------------------------


@pytest.fixture()
def ticket(app, catalog, make_user):
    owner = make_user(REQUESTER, username="duena")
    creator = make_user(TECHNICIAN, username="creador")

    return make_ticket(app, catalog, creator["id"], requester_ids=[owner["id"]])


def narrower_than_staff():
    return {
        endpoint: roles
        for endpoint, roles in TICKET_ROUTES.items()
        if not STAFF <= roles
    }


@pytest.mark.parametrize("role", sorted(STAFF))
def test_staff_roles_outside_a_ticket_route_get_a_403(client, app, make_user, ticket, role):
    login(client, make_user(role, username=f"prueba-{role.lower()}"))
    wrong = []

    for endpoint, method, rule in ticket_routes(app):
        allowed = TICKET_ROUTES[endpoint]

        if role in allowed or method not in STAFF_METHODS:
            continue

        status = client.open(build(app, rule, ticket), method=method).status_code

        if status != 403:
            wrong.append(f"{role}: {method} {rule.rule} ({endpoint}) → {status}")

    assert not wrong, wrong


def test_the_narrow_ticket_routes_exist_for_every_staff_role_to_be_checked(app):
    # Sin rutas más estrechas que el personal, el test de arriba no comprobaría nada.
    narrow = narrower_than_staff()

    assert any(roles == SUPERVISION for roles in narrow.values())
    assert any(roles == frozenset({TECHNICIAN}) for roles in narrow.values())


def test_supervision_does_use_the_supervision_routes(client, app, make_user, ticket):
    # Contraste: la pantalla de asignación abre para quien debe.
    login(client, make_user(SUPERVISOR, username="supervisora"))

    assert client.get(f"/tickets/{ticket}/assignment").status_code == 200
