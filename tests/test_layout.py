import hashlib
import re
from dataclasses import dataclass
from pathlib import Path

import pytest
from flask import url_for
from flask_login import AnonymousUserMixin

from src.workdesk.admin.hub import HUB_SECTIONS
from src.workdesk.navigation import (
    ACCOUNT_NAVIGATION,
    MAIN_NAVIGATION,
    build_links,
    user_initials,
)
from tests.ticket_helpers import login

PACKAGE_DIR = Path(__file__).resolve().parents[1] / "src" / "workdesk"
TEMPLATES_DIR = PACKAGE_DIR / "templates"
STATIC_DIR = PACKAGE_DIR / "static"
VENDOR_DIR = STATIC_DIR / "vendor"

VENDOR_FILES = (
    "bootstrap/css/bootstrap.min.css",
    "bootstrap/js/bootstrap.bundle.min.js",
    "bootstrap/LICENSE",
    "bootstrap-icons/font/bootstrap-icons.min.css",
    "bootstrap-icons/font/fonts/bootstrap-icons.woff2",
    "bootstrap-icons/font/fonts/bootstrap-icons.woff",
    "bootstrap-icons/LICENSE",
)


@dataclass
class StubRole:
    codigo: str


@dataclass
class StubUser:
    rol: StubRole
    nombre: str = "Tony"
    apellido: str = "Soprano"
    username: str = "tony.soprano"
    is_authenticated: bool = True
    is_active: bool = True


def stub(role_code: str, **kwargs) -> StubUser:
    return StubUser(rol=StubRole(role_code), **kwargs)


def labels(user, items=MAIN_NAVIGATION, endpoint=None):
    return [link.label for link in build_links(user, items, endpoint)]


def page(client, make_user, role_code, path="/dashboard"):
    login(client, make_user(role_code))

    return client.get(path).get_data(as_text=True)


# --- Navegación por rol (lógica) -------------------------------------


def test_a_technician_sees_tickets_and_create_ticket():
    # El personal ve todos los tickets; Administración es solo del
    # Administrador y los grupos, del Supervisor y el Administrador.
    # Las notificaciones son de los cuatro roles (cada uno ve las suyas).
    assert labels(stub("TECNICO")) == [
        "Dashboard",
        "Tickets",
        "Crear ticket",
        "Proyectos",
        "Mis tareas",
        "Carga de trabajo",
        "Base de conocimiento",
        "Activos",
        "Reportes",
        "Notificaciones",
    ]


def test_a_supervisor_also_sees_the_groups_they_manage():
    assert labels(stub("SUPERVISOR")) == [
        "Dashboard",
        "Tickets",
        "Crear ticket",
        "Proyectos",
        "Mis tareas",
        "Carga de trabajo",
        "Reasignación",
        "Base de conocimiento",
        "Activos",
        "Reportes",
        "Notificaciones",
        "Grupos",
    ]


def test_a_solicitante_sees_only_their_own_tickets_option():
    assert labels(stub("SOLICITANTE")) == [
        "Dashboard",
        "Mis tickets",
        "Crear ticket",
        "Base de conocimiento",
        "Notificaciones",
    ]


def test_administrator_sees_the_administration_hub():
    assert labels(stub("ADMINISTRADOR")) == [
        "Dashboard",
        "Tickets",
        "Crear ticket",
        "Proyectos",
        "Mis tareas",
        "Carga de trabajo",
        "Reasignación",
        "Base de conocimiento",
        "Activos",
        "Reportes",
        "Notificaciones",
        "Administración",
    ]


@pytest.mark.parametrize(
    "role_code",
    ["SOLICITANTE", "TECNICO", "SUPERVISOR", "ADMINISTRADOR"],
)
def test_every_role_sees_its_account_link(role_code):
    assert labels(stub(role_code), ACCOUNT_NAVIGATION) == ["Mi cuenta"]


def test_inactive_users_see_no_navigation():
    inactive = stub("ADMINISTRADOR", is_active=False)

    assert labels(inactive) == []
    assert labels(inactive, ACCOUNT_NAVIGATION) == []


def test_anonymous_users_see_no_navigation():
    anonymous = AnonymousUserMixin()

    assert labels(anonymous) == []
    assert labels(anonymous, ACCOUNT_NAVIGATION) == []


@pytest.mark.parametrize(
    ("endpoint", "expected_active"),
    [
        ("main.dashboard", ["Dashboard"]),
        ("admin.index", ["Administración"]),
        ("users.list_users_page", ["Administración"]),
        ("users.detail", ["Administración"]),
        ("catalogs.categories_list", ["Administración"]),
        ("catalogs.priority_edit", ["Administración"]),
        ("catalogs.location_new", ["Administración"]),
        ("tickets.new_ticket", ["Crear ticket"]),
        # El listado y el detalle de un ticket pertenecen a "Tickets", no a
        # "Crear ticket".
        ("tickets.list_tickets_page", ["Tickets"]),
        ("tickets.detail", ["Tickets"]),
        # Las acciones sobre un ticket también pertenecen a "Tickets".
        ("tickets.edit_ticket", ["Tickets"]),
        ("tickets.change_ticket_priority", ["Tickets"]),
        ("tickets.change_ticket_state", ["Tickets"]),
        ("tickets.assignment_page", ["Tickets"]),
        ("tickets.escalate", ["Tickets"]),
        ("tickets.requesters_page", ["Tickets"]),
        ("tickets.remove_ticket_requester", ["Tickets"]),
        ("tickets.edit_ticket_comment", ["Tickets"]),
        ("tickets.delete_ticket_comment", ["Tickets"]),
        ("tickets.delete_ticket_attachment", ["Tickets"]),
        # Los grupos cuelgan de Administración para el Administrador.
        ("groups.list_groups_page", ["Administración"]),
        ("groups.detail", ["Administración"]),
        ("assets.detail", ["Activos"]),
        ("projects.index", ["Proyectos"]),
        ("projects.settings_page", ["Proyectos"]),
        ("tasks.detail", ["Proyectos"]),
        ("tasks.links_page", ["Proyectos"]),
        ("tasks.dependency_edit", ["Proyectos"]),
        ("my_tasks.index", ["Mis tareas"]),
        ("tickets.edit_ticket_task", ["Tickets"]),
        ("tickets.project_tasks_page", ["Tickets"]),
        ("account.change_password", []),
        (None, []),
    ],
)
def test_the_active_option_follows_the_current_endpoint(
    endpoint,
    expected_active,
):
    links = build_links(stub("ADMINISTRADOR"), MAIN_NAVIGATION, endpoint)

    assert [link.label for link in links if link.active] == expected_active


def test_account_option_is_active_in_the_account_pages():
    links = build_links(
        stub("TECNICO"),
        ACCOUNT_NAVIGATION,
        "account.change_password",
    )

    assert [link.active for link in links] == [True]


def test_every_navigation_endpoint_exists(app):
    with app.test_request_context():
        for item in MAIN_NAVIGATION + ACCOUNT_NAVIGATION:
            assert url_for(item.endpoint)


# --- Iniciales del avatar --------------------------------------------


@pytest.mark.parametrize(
    ("nombre", "apellido", "expected"),
    [
        ("Tony", "Soprano", "TS"),
        ("walter", "white", "WW"),
        ("  Jesse ", " Pinkman ", "JP"),
        ("Saul", "", "S"),
        ("", "Goodman", "G"),
    ],
)
def test_initials_use_the_first_letter_of_name_and_surname(
    nombre,
    apellido,
    expected,
):
    user = stub("TECNICO", nombre=nombre, apellido=apellido)

    assert user_initials(user) == expected


def test_initials_fall_back_to_the_username():
    user = stub("TECNICO", nombre="", apellido="", username="mike.e")

    assert user_initials(user) == "M"


# --- Layout renderizado ----------------------------------------------


def test_sidebar_is_filtered_by_role_in_the_rendered_page(
    client,
    app,
    seeded_roles,
    make_user,
):
    technician = page(client, make_user, "TECNICO")
    admin = page(app.test_client(), make_user, "ADMINISTRADOR")

    assert "Dashboard" in technician
    assert "Mi cuenta" in technician
    assert 'href="/admin"' not in technician
    assert 'href="/admin"' in admin


def test_the_current_section_is_marked_as_active(
    client,
    seeded_roles,
    make_user,
):
    login(client, make_user("ADMINISTRADOR"))

    dashboard = client.get("/dashboard").get_data(as_text=True)
    admin = client.get("/admin").get_data(as_text=True)
    users = client.get("/users").get_data(as_text=True)

    active_dashboard = re.search(
        r'class="sidebar-link is-active"\s+href="([^"]+)"',
        dashboard,
    )
    active_admin = re.search(
        r'class="sidebar-link is-active"\s+href="([^"]+)"',
        admin,
    )
    active_users = re.search(
        r'class="sidebar-link is-active"\s+href="([^"]+)"',
        users,
    )

    assert active_dashboard.group(1) == "/dashboard"
    assert active_admin.group(1) == "/admin"
    assert active_users.group(1) == "/admin"
    assert 'aria-current="page"' in dashboard


def test_topbar_shows_the_avatar_name_and_role(
    client,
    seeded_roles,
    make_user,
):
    content = page(client, make_user, "ADMINISTRADOR")
    visible = " ".join(content.split())

    assert re.search(r'class="user-avatar"[^>]*>\s*AP\s*<', content)
    assert "Administrador Pruebas" in visible
    assert 'action="/logout"' in content
    assert "Cerrar sesión" in content


def test_layout_offers_a_skip_link_and_a_mobile_menu(
    client,
    seeded_roles,
    make_user,
):
    content = page(client, make_user, "TECNICO")

    assert 'href="#main-content"' in content
    assert 'id="main-content"' in content
    assert 'data-bs-target="#app-sidebar"' in content


def test_layout_loads_bootstrap_and_the_theme_from_the_local_server(
    client,
    seeded_roles,
    make_user,
):
    content = page(client, make_user, "TECNICO")

    for asset in (
        "/static/vendor/bootstrap/css/bootstrap.min.css",
        "/static/vendor/bootstrap/js/bootstrap.bundle.min.js",
        "/static/vendor/bootstrap-icons/font/bootstrap-icons.min.css",
        "/static/css/theme.css",
        "/static/css/layout.css",
        "/static/css/components.css",
    ):
        assert asset in content


@pytest.mark.parametrize(
    ("category", "bootstrap_level"),
    [("success", "alert-success"), ("error", "alert-danger")],
)
def test_flash_categories_map_to_bootstrap_alerts(
    client,
    seeded_roles,
    make_user,
    category,
    bootstrap_level,
):
    admin = make_user("ADMINISTRADOR")
    login(client, admin)

    with client.session_transaction() as client_session:
        client_session["_flashes"] = [(category, "Mensaje de prueba")]

    content = client.get("/dashboard").get_data(as_text=True)

    assert bootstrap_level in content
    assert "Mensaje de prueba" in content


# --- Hub de administración -------------------------------------------


def test_hub_shows_every_documented_section(
    client,
    seeded_roles,
    make_user,
):
    content = page(client, make_user, "ADMINISTRADOR", "/admin")

    for section in HUB_SECTIONS:
        assert section.title in content

        for card in section.cards:
            assert card.title in content


def test_every_hub_screen_shows_the_path_back_to_administration(
    app,
    client,
    seeded_catalogs,
    make_user,
):
    """Toda pantalla a la que se llega desde el hub muestra «Administración / …» (docs/11):
    Usuarios y Auditoría no la tenían (cierre de `v0.9.0`)."""
    login(client, make_user("ADMINISTRADOR"))

    with app.test_request_context():
        admin = url_for("admin.index")
        urls = {
            card.title: url_for(card.endpoint, **card.url_args)
            for section in HUB_SECTIONS
            for card in section.cards
            if card.endpoint
        }

    for title, url in urls.items():
        content = client.get(url).get_data(as_text=True)
        nav = re.search(r'<nav aria-label="Ruta de navegación">(.*?)</nav>', content, re.DOTALL)

        assert nav, title
        assert f'href="{admin}"' in nav.group(1), title


def test_a_path_with_only_the_current_screen_is_not_drawn(client, seeded_roles, make_user):
    """El Supervisor llega a «Grupos» desde su menú: una ruta con solo «Grupos» encima del
    título «Grupos» no dice nada. El Administrador, que llega desde el hub, sí la tiene."""
    supervisor = page(client, make_user, "SUPERVISOR", "/groups")

    assert 'aria-label="Ruta de navegación"' not in supervisor

    client.post("/logout")
    administrator = page(client, make_user, "ADMINISTRADOR", "/groups")

    assert 'aria-label="Ruta de navegación"' in administrator


def test_hub_links_only_the_implemented_sections(
    client,
    seeded_roles,
    make_user,
):
    content = page(client, make_user, "ADMINISTRADOR", "/admin")

    implemented = [
        card
        for section in HUB_SECTIONS
        for card in section.cards
        if card.endpoint
    ]
    planned = [
        card
        for section in HUB_SECTIONS
        for card in section.cards
        if not card.endpoint
    ]

    assert [card.title for card in implemented] == [
        "Usuarios",
        "Grupos",
        "Categorías",
        "Prioridades",
        "Ubicaciones",
        "Motivos de espera",
        "Estados y transiciones",
        "Comentarios y edición",
        "Creación de tickets",
        "SLA",
        "Cierre y reapertura",
        "Notificaciones",
        "Archivos",
        "Carga y planificador",
        "Activos",
        "Proyectos",
        "Tipos de proyecto",
        "Tipos de tarea",
        "Retención",
        "Seguridad y sesión",
        "Auditoría",
        "Respaldos",
        "Estado del sistema",
    ]
    assert 'href="/users"' in content
    assert 'href="/groups"' in content
    assert 'href="/admin/categories"' in content
    assert 'href="/admin/priorities"' in content
    assert 'href="/admin/locations"' in content
    assert 'href="/admin/wait-reasons"' in content
    assert 'href="/admin/states"' in content
    assert 'href="/admin/sla"' in content

    assert 'href="/admin/notifications"' in content
    assert 'href="/admin/audit"' in content

    for slug in (
        "seguridad",
        "cierre",
        "archivos",
        "colaboracion",
        "creacion",
        "operacion",
        "retencion",
    ):
        assert f'href="/admin/settings/{slug}"' in content
    assert content.count("Próximamente") == len(planned)


def test_hub_endpoints_exist(app):
    with app.test_request_context():
        for section in HUB_SECTIONS:
            for card in section.cards:
                if card.endpoint:
                    assert url_for(card.endpoint, **card.url_args)


# --- Activos locales (sin CDN) ---------------------------------------


@pytest.mark.parametrize("relative_path", VENDOR_FILES)
def test_vendor_assets_are_served_locally(client, relative_path):
    response = client.get(f"/static/vendor/{relative_path}")

    assert response.status_code == 200
    assert len(response.data) > 500


def test_vendor_checksums_match_the_documented_ones():
    readme = (VENDOR_DIR / "README.md").read_text(encoding="utf-8")
    documented = {
        path: checksum
        for checksum, path in re.findall(
            r"^([0-9a-f]{64})\s+(\S+)$",
            readme,
            flags=re.MULTILINE,
        )
    }

    assert set(documented) == set(VENDOR_FILES)

    for relative_path, checksum in documented.items():
        actual = hashlib.sha256(
            (VENDOR_DIR / relative_path).read_bytes()
        ).hexdigest()

        assert actual == checksum, relative_path


def test_templates_do_not_load_external_resources():
    external = re.compile(r"""(?:src|href)\s*=\s*["']\s*(?:https?:)?//""")

    for template in TEMPLATES_DIR.rglob("*.html"):
        text = template.read_text(encoding="utf-8")

        assert not external.search(text), template.name


def test_own_stylesheets_do_not_import_external_resources():
    for stylesheet in (STATIC_DIR / "css").glob("*.css"):
        text = stylesheet.read_text(encoding="utf-8")

        assert "http://" not in text, stylesheet.name
        assert "https://" not in text, stylesheet.name


# --- Pantallas de acceso (no usan Bootstrap) -------------------------


def test_login_page_keeps_its_own_styles_without_bootstrap(client):
    content = client.get("/login").get_data(as_text=True)

    assert "css/app.css" in content
    assert "css/auth.css" in content
    assert "bootstrap" not in content


def test_auth_stylesheet_defines_the_form_controls_of_the_access_pages():
    text = (STATIC_DIR / "css" / "auth.css").read_text(encoding="utf-8")

    for selector in (".form-control {", ".password-toggle {", ".form-error {"):
        assert selector in text
