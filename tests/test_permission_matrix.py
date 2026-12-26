"""La matriz de permisos de `docs/03` y las políticas del código dicen lo mismo.

`docs/03_roles_y_permisos.md` (sección 5) es la tabla que se enseña; las políticas de
`security/authorization.py` son lo que decide de verdad. Si una cambia sin la otra, el
documento miente: así pasó con «Asignarse un ticket», que la tabla daba también al
Supervisor y al Administrador y el código solo al Técnico.

Cada fila de la tabla debe estar clasificada aquí:

- **Política de rol** (`ROLE_POLICIES`): una función `can_*(usuario)`. Se compara con cada
  celda que dice sí (✅) o no (❌) para los cuatro roles. Las celdas con una condición
  (⚠️ o una nota entre paréntesis) no se comparan: dependen del ticket.
- **Rutas** (`ROUTE_ROWS`): los roles que declaran los decoradores de esas rutas.
- **Depende del objeto** (`OBJECT_ROWS`): la regla mira el ticket, el comentario o el
  archivo; se indica el módulo de pruebas que la defiende y se comprueba que existe.

Una fila nueva en la tabla sin clasificar hace fallar la suite: obliga a decidir qué
código la aplica. Si falla por una diferencia, se corrige el documento o el código, nunca
el test.
"""

from pathlib import Path
from types import SimpleNamespace

import pytest

from src.workdesk import security
from src.workdesk.security import RoleCode

ROOT = Path(__file__).resolve().parent.parent
MATRIX_DOC = ROOT / "docs" / "03_roles_y_permisos.md"

COLUMNS = (
    RoleCode.SOLICITANTE,
    RoleCode.TECNICO,
    RoleCode.SUPERVISOR,
    RoleCode.ADMINISTRADOR,
)

# Fila (el comienzo de su texto) -> la política que la aplica.
ROLE_POLICIES = {
    "Crear ticket": security.can_create_ticket,
    "Asignarse un ticket": security.can_assign_self,
    "Asignar técnicos": security.can_manage_assignments,
    "Reasignar técnicos": security.can_manage_assignments,
    "Asignar múltiples técnicos": security.can_manage_assignments,
    "Fijar el grupo de un ticket": security.can_manage_assignments,
    "Agregar y retirar solicitantes": security.can_manage_requesters,
    "Cambiar prioridad": security.can_change_priority,
    "Cambiar estado": security.can_change_state,
    "Agregar nota interna": security.can_write_internal_note,
    "Consultar notas internas": security.can_view_internal_activity,
    "Resolver ticket": security.can_resolve_ticket,
    "Cierre directo": security.can_close_directly,
    "Cierre excepcional": security.can_close_exceptionally,
    "Relacionar tickets": security.can_manage_relations,
    "Gestionar usuarios": security.can_manage_users,
    "Asignar roles": security.can_manage_users,
    "Activar/desactivar usuarios": security.can_manage_users,
    "Restablecer contraseña de otro usuario": security.can_manage_users,
    "Crear, desactivar y configurar grupos": security.can_manage_groups,
    "Designar supervisores": security.can_manage_groups,
    "Gestionar configuración administrativa": security.can_manage_settings,
    "Consultar auditoría": security.can_view_audit,
    "Ver y gestionar los activos": security.can_manage_assets,
    "Dar de baja y reactivar un activo": security.can_retire_assets,
    "Crear un proyecto privado": security.can_use_projects,
    "Crear un proyecto de equipo": security.can_lead_team_projects,
    "Eliminar un proyecto": security.can_delete_projects,
    "Gestionar las tareas de un ticket": security.can_manage_ticket_tasks,
}

# Fila -> las rutas que la aplican con `roles_required`.
ROUTE_ROWS = {
    "Administrar estados y transiciones": (
        "catalogs.states_page",
        "catalogs.state_edit",
        "catalogs.transition_deactivate",
        "catalogs.transition_activate",
    ),
}

# Fila -> el módulo de pruebas que defiende la regla, que mira el objeto (ticket, comentario,
# archivo, grupo) y no solo el rol, o que es de cualquier persona con sesión.
OBJECT_ROWS = {
    "Iniciar sesión": "tests/test_auth.py",
    "Ver tickets propios": "tests/test_ticket_policies.py",
    "Ver otros tickets": "tests/test_ticket_policies.py",
    "Participar en ticket": "tests/test_route_authorization.py",
    "Agregar comentario público": "tests/test_ticket_comments.py",
    "Editar o eliminar un comentario propio": "tests/test_ticket_comments.py",
    "Editar o eliminar un comentario de otra persona": "tests/test_ticket_comments.py",
    "Confirmar o rechazar la solución": "tests/test_ticket_confirmation_and_rejection.py",
    "Reabrir ticket": "tests/test_ticket_reopen.py",
    "Adjuntar archivos": "tests/test_ticket_attachments.py",
    "Eliminar un archivo propio": "tests/test_ticket_attachments.py",
    "Eliminar un archivo de otra persona": "tests/test_ticket_attachments.py",
    "Cambiar la contraseña propia": "tests/test_account_password.py",
    "Editar datos de contacto propios": "tests/test_account_profile.py",
    "Gestionar membresías de grupos propios": "tests/test_groups_service.py",
    "Ver los equipos propios": "tests/test_assets_screens.py",
    "Ver un proyecto": "tests/test_projects_members.py",
    "Gestionar un proyecto": "tests/test_projects_members.py",
    "Crear tareas en un proyecto": "tests/test_tasks_service.py",
    "Editar una tarea": "tests/test_tasks_service.py",
    "Comentar, adjuntar archivos y seguir una tarea": "tests/test_tasks_screens.py",
    "Vincular una tarea de proyecto": "tests/test_task_links.py",
    "Gestionar las dependencias": "tests/test_task_dependencies.py",
    "Mover o alargar una tarea": "tests/test_task_scheduling.py",
}


def read_matrix() -> list[tuple[str, tuple[bool | None, ...]]]:
    """Las filas de la tabla de la sección 5 de `docs/03`: (texto, una celda por rol).

    Cada celda es True (✅ sin condición), False (❌) o None (tiene una condición)."""
    lines = MATRIX_DOC.read_text(encoding="utf-8").splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith("# 5. Matriz"))
    rows = []
    header_seen = False

    for line in lines[start:]:
        if not line.startswith("|"):
            if rows:
                break
            continue

        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]

        if cells[0].startswith("Acción"):
            assert [c.lower() for c in cells[1:]] == [
                "solicitante",
                "técnico",
                "supervisor",
                "administrador",
            ], "El orden de las columnas de la matriz cambió."
            header_seen = True
            continue

        if not header_seen or set(cells[0]) <= {"-", ":", " "}:
            continue

        values = tuple({"✅": True, "❌": False}.get(cell) for cell in cells[1:])
        rows.append((cells[0], values))

    return rows


def user_with_role(role: RoleCode):
    return SimpleNamespace(
        is_authenticated=True,
        is_active=True,
        rol=SimpleNamespace(codigo=role),
    )


def classified(label: str):
    """La clasificación de una fila (por el comienzo de su texto) o None."""
    for table in (ROLE_POLICIES, ROUTE_ROWS, OBJECT_ROWS):
        for key in table:
            if label.startswith(key):
                return table, key

    return None


def test_the_matrix_was_read():
    rows = read_matrix()

    assert len(rows) >= 35
    assert all(len(values) == 4 for _, values in rows)


def test_every_row_of_the_matrix_is_classified():
    unclassified = [label for label, _ in read_matrix() if classified(label) is None]

    assert not unclassified, (
        "Filas de docs/03 sin clasificar en test_permission_matrix.py (política, rutas u "
        f"objeto): {unclassified}"
    )


def test_every_classified_row_is_still_in_the_matrix():
    labels = [label for label, _ in read_matrix()]
    dead = [
        key
        for table in (ROLE_POLICIES, ROUTE_ROWS, OBJECT_ROWS)
        for key in table
        if not any(label.startswith(key) for label in labels)
    ]

    assert not dead, f"Clasificadas pero ausentes de la tabla: {dead}"


def test_a_row_is_classified_once():
    for label, _ in read_matrix():
        hits = [
            key
            for table in (ROLE_POLICIES, ROUTE_ROWS, OBJECT_ROWS)
            for key in table
            if label.startswith(key)
        ]

        assert len(hits) == 1, f"{label!r} coincide con {hits}"


@pytest.mark.parametrize("label_and_values", read_matrix(), ids=lambda row: row[0][:50])
def test_the_policy_of_each_row_agrees_with_the_document(label_and_values, app):
    label, values = label_and_values
    table, key = classified(label)

    if table is ROLE_POLICIES:
        policy = ROLE_POLICIES[key]

        for role, expected in zip(COLUMNS, values, strict=True):
            if expected is None:
                continue

            assert policy(user_with_role(role)) is expected, (
                f"docs/03 dice {'sí' if expected else 'no'} para {role} en {label!r}, "
                f"pero {policy.__name__} dice lo contrario"
            )

    elif table is ROUTE_ROWS:
        allowed_by_document = {r for r, v in zip(COLUMNS, values, strict=True) if v is True}

        for endpoint in ROUTE_ROWS[key]:
            declared = app.view_functions[endpoint].required_roles

            assert declared == allowed_by_document, (
                f"{endpoint} admite {sorted(declared)}, pero docs/03 dice "
                f"{sorted(allowed_by_document)} en {label!r}"
            )

    else:
        assert (ROOT / OBJECT_ROWS[key]).is_file(), f"{OBJECT_ROWS[key]} no existe"


def test_an_inactive_user_has_no_permission_in_any_role_policy():
    # El rol no basta: la política exige además una cuenta activa.
    for policy in set(ROLE_POLICIES.values()):
        for role in COLUMNS:
            user = user_with_role(role)
            user.is_active = False

            assert policy(user) is False, f"{policy.__name__} acepta a un usuario inactivo"
