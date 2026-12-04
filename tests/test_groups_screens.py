"""Grupos de atención: las pantallas de `/groups` y su navegación (docs/06, RN-146; docs/11,
UI-017).

Listado, detalle, alta, edición, activación, desactivación, miembros y supervisores, con la
autorización de cada rol (403 al Técnico y al Solicitante, 404 a un Supervisor ante un grupo
ajeno). Comparte ayudantes con los módulos hermanos (`tests/group_helpers.py`).
"""

import pytest
from sqlalchemy import func

from src.workdesk.extensions import db
from src.workdesk.groups import service
from src.workdesk.groups.service import create_group, deactivate_group
from src.workdesk.models import Grupo, GrupoSupervisor, UsuarioGrupo
from tests import group_helpers
from tests.group_helpers import (
    group_audit,
    new_group,
    user,
    with_member,
    with_supervisor,
)
from tests.ticket_helpers import login, plain_text, text

# Los fixtures compartidos se enlazan por nombre: pytest los busca en el módulo del test.
people = group_helpers.people


def open_as(client, people, key):
    client.post("/logout")
    login(client, people[key])


def group_with_team(app, people, name="Soporte Redes"):
    """Un grupo con un supervisor responsable y un técnico, ya confirmado."""
    with app.app_context():
        group = new_group(people, name)
        with_supervisor(people, group, "sup")
        with_member(people, group, "tec")

        return group.id


# --- Pantallas -------------------------------------------------------------------


@pytest.mark.parametrize("key", ["tec", "req"])
@pytest.mark.parametrize(
    "path",
    [
        "/groups",
        "/groups/new",
        "/groups/{id}",
        "/groups/{id}/edit",
        "/groups/{id}/deactivate",
        "/groups/{id}/activate",
    ],
)
def test_technicians_and_requesters_are_forbidden(
    client,
    app,
    people,
    key,
    path,
):
    group_id = group_with_team(app, people)
    login(client, people[key])

    assert client.get(path.format(id=group_id)).status_code == 403


@pytest.mark.parametrize("key", ["tec", "req", "sup"])
@pytest.mark.parametrize(
    "path",
    ["/groups/new", "/groups/{id}/members/add", "/groups/{id}/supervisors/add"],
)
def test_forbidden_roles_cannot_post(client, app, people, key, path):
    group_id = group_with_team(app, people)
    login(client, people[key])

    response = client.post(
        path.format(id=group_id),
        data={"nombre": "Intruso", "usuario": people["tec2"]["id"]},
    )

    # Técnico y Solicitante: 403 por rol. El Supervisor, en las rutas
    # exclusivas del Administrador (/new y supervisores) también 403; en la de
    # miembros sí puede actuar sobre su grupo.
    if key == "sup" and path.endswith("/members/add"):
        assert response.status_code == 302
    else:
        assert response.status_code == 403

    with app.app_context():
        assert db.session.scalar(
            db.select(Grupo).where(Grupo.nombre == "Intruso")
        ) is None


def test_the_administrator_opens_every_screen(client, app, people):
    group_id = group_with_team(app, people)
    login(client, people["admin"])

    for path in (
        "/groups",
        "/groups/new",
        f"/groups/{group_id}",
        f"/groups/{group_id}/edit",
        f"/groups/{group_id}/deactivate",
    ):
        assert client.get(path).status_code == 200, path


def test_unknown_groups_are_404(client, app, people):
    login(client, people["admin"])

    for path in (
        "/groups/99999",
        "/groups/99999/edit",
        "/groups/99999/deactivate",
        "/groups/99999/activate",
        "/groups/99999/members/1/remove",
        "/groups/99999/supervisors/1/remove",
    ):
        assert client.get(path).status_code == 404, path


def test_a_supervisor_sees_only_their_own_groups(client, app, people):
    group_with_team(app, people, "Soporte Redes")
    with app.app_context():
        new_group(people, "Soporte Usuarios")
        other = new_group(people, "Soporte Aplicaciones")
        with_supervisor(people, other, "sup2")
        other_id = other.id

    login(client, people["sup"])
    content = text(client.get("/groups"))

    assert "Soporte Redes" in content
    assert "Soporte Usuarios" not in content
    assert "Soporte Aplicaciones" not in content
    assert "Nuevo grupo" not in content
    # Un grupo ajeno responde igual que uno inexistente.
    assert client.get(f"/groups/{other_id}").status_code == 404
    assert client.get("/groups/99999").status_code == 404


@pytest.mark.parametrize(
    "path",
    [
        "/groups/{id}/edit",
        "/groups/{id}/deactivate",
        "/groups/{id}/activate",
    ],
)
def test_a_supervisor_cannot_manage_the_group_itself(client, app, people, path):
    group_id = group_with_team(app, people)
    login(client, people["sup"])

    assert client.get(path.format(id=group_id)).status_code == 403
    assert client.post(path.format(id=group_id), data={"nombre": "X"}).status_code == 403


def test_a_supervisor_cannot_touch_the_supervisors_of_their_group(
    client,
    app,
    people,
):
    group_id = group_with_team(app, people)
    with app.app_context():
        designation_id = db.session.scalars(db.select(GrupoSupervisor)).one().id

    login(client, people["sup"])
    path = f"/groups/{group_id}/supervisors/{designation_id}/remove"

    assert client.get(path).status_code == 403
    assert client.post(path).status_code == 403

    with app.app_context():
        assert db.session.get(GrupoSupervisor, designation_id).fecha_fin is None


def test_a_supervisor_cannot_act_on_the_members_of_a_foreign_group(
    client,
    app,
    people,
):
    with app.app_context():
        foreign = new_group(people, "Ajeno")
        with_supervisor(people, foreign, "sup2")
        with_member(people, foreign, "tec")
        foreign_id = foreign.id
        link_id = foreign.miembros_vigentes[0].id

    login(client, people["sup"])

    assert (
        client.post(
            f"/groups/{foreign_id}/members/add",
            data={"usuario": people["tec2"]["id"]},
        ).status_code
        == 404
    )
    assert client.get(f"/groups/{foreign_id}/members/{link_id}/remove").status_code == 404
    assert client.post(f"/groups/{foreign_id}/members/{link_id}/remove").status_code == 404

    with app.app_context():
        assert db.session.get(UsuarioGrupo, link_id).fecha_fin is None


def test_the_administrator_creates_a_group(client, app, people):
    login(client, people["admin"])

    response = client.post(
        "/groups/new",
        data={"nombre": "Soporte Redes", "descripcion": "Redes y VPN"},
        follow_redirects=True,
    )

    assert "El grupo «Soporte Redes» fue creado." in text(response)

    with app.app_context():
        group = db.session.scalar(db.select(Grupo))

        assert group.descripcion == "Redes y VPN"
        assert group_audit()[-1].accion == "GRUPO_CREADO"


def test_group_form_validations(client, app, people):
    login(client, people["admin"])
    new_group_in_db = group_with_team(app, people)

    missing = client.post("/groups/new", data={"nombre": " "})
    duplicate = client.post("/groups/new", data={"nombre": "soporte redes"})
    long_name = client.post("/groups/new", data={"nombre": "x" * 101})
    long_description = client.post(
        "/groups/new",
        data={"nombre": "Otro", "descripcion": "x" * 501},
    )

    assert "Ingresa el nombre." in text(missing)
    assert "Ya existe un grupo con ese nombre." in text(duplicate)
    assert "Máximo 100 caracteres." in text(long_name)
    assert "Máximo 500 caracteres." in text(long_description)
    assert new_group_in_db


def test_the_administrator_edits_a_group(client, app, people):
    group_id = group_with_team(app, people)
    login(client, people["admin"])

    form = client.get(f"/groups/{group_id}/edit").get_data(as_text=True)

    assert 'value="Soporte Redes"' in form

    changed = client.post(
        f"/groups/{group_id}/edit",
        data={"nombre": "Soporte de Redes", "descripcion": ""},
        follow_redirects=True,
    )
    unchanged = client.post(
        f"/groups/{group_id}/edit",
        data={"nombre": "Soporte de Redes", "descripcion": ""},
        follow_redirects=True,
    )

    assert "El grupo «Soporte de Redes» se actualizó." in text(changed)
    assert "No había cambios que guardar." in text(unchanged)


def test_deactivate_and_reactivate_a_group_with_a_reason(client, app, people):
    group_id = group_with_team(app, people)
    login(client, people["admin"])

    confirmation = client.get(f"/groups/{group_id}/deactivate")

    assert "Desactivar grupo" in text(confirmation)

    deactivated = client.post(
        f"/groups/{group_id}/deactivate",
        data={"motivo": "Reorganización"},
        follow_redirects=True,
    )
    content = text(deactivated)

    assert "El grupo «Soporte Redes» fue desactivado." in content
    assert "Este grupo está desactivado" in content
    # Desactivado: no se ofrecen formularios de miembros ni responsables.
    assert "Agregar un técnico" not in content
    assert "Designar un responsable" not in content

    with app.app_context():
        assert group_audit()[-1].motivo == "Reorganización"

    again = client.post(
        f"/groups/{group_id}/deactivate",
        follow_redirects=True,
    )

    assert "El grupo ya está desactivado." in text(again)

    reactivated = client.post(
        f"/groups/{group_id}/activate",
        follow_redirects=True,
    )

    assert "El grupo «Soporte Redes» fue reactivado." in text(reactivated)

    already = client.post(f"/groups/{group_id}/activate", follow_redirects=True)

    assert "El grupo ya está activo." in text(already)


def test_the_detail_shows_the_team_and_the_admin_actions(client, app, people):
    group_id = group_with_team(app, people)
    login(client, people["admin"])

    content = plain_text(client.get(f"/groups/{group_id}"))

    assert "Soporte Redes" in content
    assert "Marcela Rojas" in content
    assert "Diego Soto" in content
    assert "Técnicos (1)" in content
    assert "Editar" in content
    assert "Desactivar" in content
    assert "Agregar un técnico" in content
    assert "Designar un responsable" in content
    # El candidato ya miembro no se ofrece; el otro sí.
    assert "Valentina Pizarro" in content


def test_the_supervisor_detail_hides_what_only_the_admin_can_do(
    client,
    app,
    people,
):
    group_id = group_with_team(app, people)
    login(client, people["sup"])

    content = text(client.get(f"/groups/{group_id}"))

    assert "Agregar un técnico" in content
    assert "Retirar" in content
    assert "Editar" not in content
    assert "Desactivar" not in content
    assert "Designar un responsable" not in content
    # Sin enlaces a Administración en la ruta de navegación.
    assert "Administración" not in content


def test_the_admin_breadcrumb_goes_through_administration(client, app, people):
    group_id = group_with_team(app, people)
    login(client, people["admin"])

    html = client.get(f"/groups/{group_id}").get_data(as_text=True)

    assert 'href="/admin"' in html


def test_add_a_member_from_the_detail(client, app, people):
    group_id = group_with_team(app, people)
    login(client, people["sup"])

    response = client.post(
        f"/groups/{group_id}/members/add",
        data={"usuario": people["tec2"]["id"]},
        follow_redirects=True,
    )
    content = plain_text(response)

    assert "Valentina Pizarro se agregó al grupo." in content
    assert "Técnicos (2)" in content

    with app.app_context():
        link = db.session.scalar(
            db.select(UsuarioGrupo).where(
                UsuarioGrupo.usuario_id == people["tec2"]["id"]
            )
        )

        assert link.asignado_por_usuario_id == people["sup"]["id"]


@pytest.mark.parametrize(
    ("data_key", "message"),
    [
        ("req", "Elige un técnico de la lista."),
        ("sup", "Elige un técnico de la lista."),
        ("tec", "Elige un técnico de la lista."),
    ],
)
def test_adding_an_invalid_member_is_rejected(
    client,
    app,
    people,
    data_key,
    message,
):
    # "tec" ya es miembro: no figura entre los candidatos.
    group_id = group_with_team(app, people)
    login(client, people["admin"])

    response = client.post(
        f"/groups/{group_id}/members/add",
        data={"usuario": people[data_key]["id"]},
        follow_redirects=True,
    )

    assert message in text(response)

    with app.app_context():
        assert db.session.scalar(db.select(func.count(UsuarioGrupo.id))) == 1


def test_adding_without_choosing_or_with_garbage_is_rejected(
    client,
    app,
    people,
):
    group_id = group_with_team(app, people)
    login(client, people["admin"])

    for data in ({}, {"usuario": ""}, {"usuario": "abc"}, {"usuario": "99999"}):
        response = client.post(
            f"/groups/{group_id}/members/add",
            data=data,
            follow_redirects=True,
        )

        assert "Elige un técnico de la lista." in text(response) or (
            "Ingresa un número entero." in text(response)
        )

    with app.app_context():
        assert db.session.scalar(db.select(func.count(UsuarioGrupo.id))) == 1


def test_adding_a_member_to_an_inactive_group_is_rejected(client, app, people):
    group_id = group_with_team(app, people)

    with app.app_context():
        deactivate_group(db.session.get(Grupo, group_id), actor=user(people, "admin"))
        db.session.commit()

    login(client, people["admin"])
    response = client.post(
        f"/groups/{group_id}/members/add",
        data={"usuario": people["tec2"]["id"]},
        follow_redirects=True,
    )

    assert "desactivado" in text(response)


def test_remove_a_member_with_confirmation(client, app, people):
    group_id = group_with_team(app, people)
    with app.app_context():
        link_id = db.session.scalars(db.select(UsuarioGrupo)).one().id

    login(client, people["sup"])
    path = f"/groups/{group_id}/members/{link_id}/remove"

    confirmation = text(client.get(path))

    assert "Retirar del grupo" in confirmation
    assert "Diego Soto" in confirmation

    response = client.post(path, data={"motivo": "Cambio de turno"}, follow_redirects=True)

    assert "Diego Soto fue retirado del grupo." in text(response)

    with app.app_context():
        link = db.session.get(UsuarioGrupo, link_id)

        assert link.fecha_fin is not None
        assert link.motivo_retiro == "Cambio de turno"

    again = client.post(path, follow_redirects=True)

    assert "Esa persona ya no es miembro del grupo." in text(again)


def test_a_member_id_of_another_group_is_not_removable_from_this_one(
    client,
    app,
    people,
):
    group_id = group_with_team(app, people)
    with app.app_context():
        other = new_group(people, "Otro")
        with_member(people, other, "tec2")
        foreign_link = other.miembros_vigentes[0].id

    login(client, people["admin"])
    response = client.post(
        f"/groups/{group_id}/members/{foreign_link}/remove",
        follow_redirects=True,
    )

    assert "Esa persona ya no es miembro del grupo." in text(response)

    with app.app_context():
        assert db.session.get(UsuarioGrupo, foreign_link).fecha_fin is None


def test_designate_and_remove_a_supervisor_from_the_screens(client, app, people):
    group_id = group_with_team(app, people)
    login(client, people["admin"])

    designated = client.post(
        f"/groups/{group_id}/supervisors/add",
        data={"usuario": people["sup2"]["id"]},
        follow_redirects=True,
    )

    assert "Matías Fuentes es ahora responsable del grupo." in text(designated)

    with app.app_context():
        designation_id = db.session.scalar(
            db.select(GrupoSupervisor.id).where(
                GrupoSupervisor.supervisor_id == people["sup2"]["id"]
            )
        )

    path = f"/groups/{group_id}/supervisors/{designation_id}/remove"

    assert "Retirar supervisor responsable" in text(client.get(path))

    removed = client.post(path, data={"motivo": "Traslado"}, follow_redirects=True)

    assert "Matías Fuentes ya no es responsable del grupo." in text(removed)

    with app.app_context():
        assert db.session.get(GrupoSupervisor, designation_id).fecha_fin is not None


def test_an_invalid_supervisor_is_rejected_from_the_screen(client, app, people):
    group_id = group_with_team(app, people)
    login(client, people["admin"])

    for key in ("tec2", "req", "sup"):
        response = client.post(
            f"/groups/{group_id}/supervisors/add",
            data={"usuario": people[key]["id"]},
            follow_redirects=True,
        )

        assert "Elige un supervisor de la lista." in text(response)


def test_a_retired_supervisor_loses_access_to_the_group(client, app, people):
    group_id = group_with_team(app, people)
    login(client, people["admin"])

    with app.app_context():
        designation_id = db.session.scalars(db.select(GrupoSupervisor)).one().id

    client.post(f"/groups/{group_id}/supervisors/{designation_id}/remove")
    open_as(client, people, "sup")

    assert client.get(f"/groups/{group_id}").status_code == 404
    assert "Soporte Redes" not in text(client.get("/groups"))


def test_a_group_without_supervisor_shows_who_manages_it(client, app, people):
    with app.app_context():
        group_id = new_group(people).id

    login(client, people["admin"])
    content = text(client.get(f"/groups/{group_id}"))

    assert "Sin supervisor responsable" in content
    assert "Este grupo no tiene técnicos." in content


def test_names_are_escaped(client, app, people):
    with app.app_context():
        create_group(
            actor=user(people, "admin"),
            nombre="<script>alert(1)</script>",
            descripcion="<b>negrita</b>",
        )
        db.session.commit()
        group_id = db.session.scalar(db.select(Grupo.id))

    login(client, people["admin"])

    for path in ("/groups", f"/groups/{group_id}"):
        html = client.get(path).get_data(as_text=True)

        assert "<script>alert(1)</script>" not in html
        assert "<b>negrita</b>" not in html
        assert "&lt;script&gt;alert(1)&lt;/script&gt;" in html


def test_the_list_filters_by_status_and_ignores_invalid_values(
    client,
    app,
    people,
):
    with app.app_context():
        new_group(people, "Activo uno")
        inactive = new_group(people, "Inactivo uno")
        deactivate_group(inactive, actor=user(people, "admin"))
        db.session.commit()

    login(client, people["admin"])

    active = text(client.get("/groups?estado=activo"))
    inactive_page = text(client.get("/groups?estado=inactivo"))
    garbage = text(client.get("/groups?estado=raro"))

    assert "Activo uno" in active and "Inactivo uno" not in active
    assert "Inactivo uno" in inactive_page and "Activo uno" not in inactive_page
    assert "Activo uno" in garbage and "Inactivo uno" in garbage


def test_the_list_shows_counts_and_supervisors(client, app, people):
    group_with_team(app, people)
    login(client, people["admin"])

    content = text(client.get("/groups"))

    assert "Marcela Rojas" in content
    assert "Sin responsable" not in content


def test_the_supervisor_empty_state(client, app, people):
    login(client, people["sup"])

    assert "No eres responsable de ningún grupo todavía." in text(client.get("/groups"))


# --- Navegación ------------------------------------------------------------------


def test_the_supervisor_menu_has_the_groups_entry_and_marks_it_active(
    client,
    app,
    people,
):
    group_id = group_with_team(app, people)
    login(client, people["sup"])

    for path in ("/groups", f"/groups/{group_id}"):
        html = client.get(path).get_data(as_text=True)

        assert 'href="/groups"' in html
        assert 'aria-current="page"' in html

    assert "Grupos" in plain_text(client.get("/dashboard"))


def test_the_other_roles_have_no_groups_entry_in_the_menu(client, app, people):
    for key in ("tec", "req", "admin"):
        open_as(client, people, key)
        html = client.get("/dashboard").get_data(as_text=True)

        assert 'href="/groups"' not in html or key == "admin"

    # El Administrador llega por el hub de Administración.
    open_as(client, people, "admin")

    assert 'href="/groups"' in client.get("/admin").get_data(as_text=True)


def test_the_hub_card_for_groups_is_a_link(client, app, people):
    login(client, people["admin"])

    html = client.get("/admin").get_data(as_text=True)

    assert 'href="/groups"' in html
    assert "Grupos" in html


def test_the_two_pickers_of_a_group_have_their_own_ids(app, client, people):
    # Hay candidatos para los dos selectores (técnicos y supervisores sin grupo), así que
    # el detalle muestra ambos; cada etiqueta debe nombrar a su propio selector.
    with app.app_context():
        group = service.create_group(actor=user(people, "admin"), nombre="Soporte", descripcion="")
        db.session.commit()
        group_id = group.id

    login(client, people["admin"])
    html = client.get(f"/groups/{group_id}").get_data(as_text=True)

    assert html.count('id="tecnico-a-agregar"') == 1
    assert html.count('id="supervisor-a-designar"') == 1
    assert 'for="tecnico-a-agregar"' in html and 'for="supervisor-a-designar"' in html
