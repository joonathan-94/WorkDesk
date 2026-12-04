"""Grupos de atención: el servicio y los ganchos de la administración de usuarios (docs/06,
RN-146; docs/09, 10.1 a 10.3).

Alta, edición, activación y desactivación; miembros y supervisores responsables; las
consultas; y el cierre de membresías y designaciones cuando una persona cambia de rol o se
desactiva. Comparte ayudantes con los módulos hermanos (`tests/group_helpers.py`).
"""

import pytest

from src.workdesk.extensions import db
from src.workdesk.groups import service
from src.workdesk.groups.service import (
    DuplicateGroupNameError,
    GroupRuleError,
    NothingToChangeError,
    activate_group,
    add_member,
    close_user_group_links,
    create_group,
    deactivate_group,
    designate_supervisor,
    list_groups,
    list_member_candidates,
    list_supervisor_candidates,
    remove_member,
    remove_supervisor,
    update_group,
)
from src.workdesk.security import can_view_group
from src.workdesk.users.service import change_role, deactivate_user
from tests import group_helpers
from tests.group_helpers import (
    group_audit,
    new_group,
    user,
    with_member,
    with_supervisor,
)
from tests.ticket_helpers import audit_entries

# Los fixtures compartidos se enlazan por nombre: pytest los busca en el módulo del test.
people = group_helpers.people


# --- Servicio: alta, edición y estado --------------------------------------------


def test_create_group_saves_the_data_and_audits_it(app, people):
    with app.app_context():
        group = create_group(
            actor=user(people, "admin"),
            nombre="  Soporte Redes  ",
            descripcion="  Redes y VPN  ",
        )
        db.session.commit()

        assert group.nombre == "Soporte Redes"
        assert group.descripcion == "Redes y VPN"
        assert group.activo is True
        assert group.usuario_creacion_id == people["admin"]["id"]

        (entry,) = group_audit()

        assert entry.accion == "GRUPO_CREADO"
        assert entry.entidad_id == group.id
        assert entry.detalle == "Soporte Redes"
        assert entry.valor_nuevo["activo"] is True


def test_create_group_requires_a_name_and_rejects_duplicates(app, people):
    with app.app_context():
        new_group(people)

        with pytest.raises(GroupRuleError, match="obligatorio"):
            create_group(actor=user(people, "admin"), nombre="   ")

        with pytest.raises(DuplicateGroupNameError):
            create_group(actor=user(people, "admin"), nombre="soporte REDES")


def test_create_group_recovers_from_a_name_race(app, people, monkeypatch):
    with app.app_context():
        new_group(people)

        # Dos altas pasan la comprobación a la vez: decide el índice único.
        monkeypatch.setattr(service, "_ensure_name_available", lambda *a, **k: None)

        with pytest.raises(DuplicateGroupNameError):
            create_group(actor=user(people, "admin"), nombre="Soporte Redes")

        monkeypatch.undo()
        db.session.rollback()

        assert [e.accion for e in group_audit()] == ["GRUPO_CREADO"]


def test_update_group_changes_only_what_was_modified(app, people):
    with app.app_context():
        group = new_group(people, descripcion="Antigua")

        changed = update_group(
            group,
            actor=user(people, "admin"),
            nombre="Soporte Redes",
            descripcion="Nueva",
        )
        db.session.commit()

        assert changed is True
        assert group.descripcion == "Nueva"
        assert group.usuario_modificacion_id == people["admin"]["id"]

        entry = group_audit()[-1]

        assert entry.accion == "GRUPO_MODIFICADO"
        assert entry.valor_anterior == {"descripcion": "Antigua"}
        assert entry.valor_nuevo == {"descripcion": "Nueva"}


def test_update_group_without_changes_audits_nothing(app, people):
    with app.app_context():
        group = new_group(people)
        before = len(audit_entries())

        assert (
            update_group(
                group,
                actor=user(people, "admin"),
                nombre="Soporte Redes",
                descripcion=None,
            )
            is False
        )
        assert len(audit_entries()) == before


def test_update_group_rejects_the_name_of_another_but_allows_its_own_case(
    app,
    people,
):
    with app.app_context():
        group = new_group(people)
        new_group(people, "Soporte Usuarios")

        with pytest.raises(DuplicateGroupNameError):
            update_group(
                group,
                actor=user(people, "admin"),
                nombre="soporte usuarios",
                descripcion=None,
            )

        db.session.rollback()

        assert update_group(
            group,
            actor=user(people, "admin"),
            nombre="SOPORTE REDES",
            descripcion=None,
        )


def test_deactivate_and_activate_keep_members_and_supervisors(app, people):
    with app.app_context():
        group = new_group(people)
        with_member(people, group)
        with_supervisor(people, group)
        admin = user(people, "admin")

        deactivate_group(group, actor=admin, reason="  Reorganización  ")
        db.session.commit()

        assert group.activo is False
        assert group.fecha_desactivacion is not None
        assert group.usuario_desactivacion_id == admin.id
        assert len(group.miembros_vigentes) == 1
        assert len(group.supervisores_vigentes) == 1
        assert group_audit()[-1].accion == "GRUPO_DESACTIVADO"
        assert group_audit()[-1].motivo == "Reorganización"

        with pytest.raises(NothingToChangeError):
            deactivate_group(group, actor=admin)

        activate_group(group, actor=admin)
        db.session.commit()

        assert group.activo is True
        assert group.fecha_desactivacion is None
        assert group.usuario_desactivacion_id is None
        assert group_audit()[-1].accion == "GRUPO_ACTIVADO"

        with pytest.raises(NothingToChangeError):
            activate_group(group, actor=admin)


# --- Servicio: miembros ----------------------------------------------------------


def test_add_member_creates_a_current_membership_and_audits_it(app, people):
    with app.app_context():
        group = new_group(people)

        link = add_member(group, people["tec"]["id"], actor=user(people, "admin"))
        db.session.commit()

        assert link.fecha_fin is None
        assert link.asignado_por_usuario_id == people["admin"]["id"]
        assert [m.usuario_id for m in group.miembros_vigentes] == [
            people["tec"]["id"]
        ]

        entry = group_audit()[-1]

        assert entry.accion == "GRUPO_MIEMBRO_AGREGADO"
        assert entry.valor_nuevo == {
            "usuario_id": people["tec"]["id"],
            "username": "tec1",
        }


@pytest.mark.parametrize("who", ["sup", "admin", "req"])
def test_only_active_technicians_can_be_members(app, people, who):
    with app.app_context():
        group = new_group(people)

        with pytest.raises(GroupRuleError, match="técnico activo"):
            add_member(group, people[who]["id"], actor=user(people, "admin"))


def test_an_unknown_or_inactive_technician_cannot_be_added(
    app,
    people,
    make_user,
):
    inactive = make_user("TECNICO", username="tec_inactivo", activo=False)

    with app.app_context():
        group = new_group(people)

        for user_id in (inactive["id"], 99999):
            with pytest.raises(GroupRuleError, match="técnico activo"):
                add_member(group, user_id, actor=user(people, "admin"))


def test_a_current_member_cannot_be_added_twice(app, people):
    with app.app_context():
        group = new_group(people)
        with_member(people, group)

        with pytest.raises(GroupRuleError, match="ya es miembro"):
            add_member(group, people["tec"]["id"], actor=user(people, "admin"))


def test_add_member_recovers_from_a_race(app, people, monkeypatch):
    with app.app_context():
        group = new_group(people)
        with_member(people, group)

        # La comprobación previa no ve al miembro: decide el índice único.
        monkeypatch.setattr(
            type(group),
            "miembros_vigentes",
            property(lambda self: []),
        )

        with pytest.raises(GroupRuleError, match="ya es miembro"):
            add_member(group, people["tec"]["id"], actor=user(people, "admin"))

        monkeypatch.undo()
        db.session.rollback()


def test_members_cannot_be_added_to_an_inactive_group(app, people):
    with app.app_context():
        group = new_group(people)
        deactivate_group(group, actor=user(people, "admin"))
        db.session.commit()

        with pytest.raises(GroupRuleError, match="desactivado"):
            add_member(group, people["tec"]["id"], actor=user(people, "admin"))

        with pytest.raises(GroupRuleError, match="desactivado"):
            designate_supervisor(
                group,
                people["sup"]["id"],
                actor=user(people, "admin"),
            )


def test_remove_member_closes_the_membership_and_keeps_the_history(
    app,
    people,
):
    with app.app_context():
        group = new_group(people)
        with_member(people, group)
        link = group.miembros_vigentes[0]
        actor = user(people, "sup")

        remove_member(group, link.id, actor=actor, reason="  Cambio de turno ")
        db.session.commit()
        db.session.refresh(link)
        db.session.refresh(group)

        assert link.fecha_fin is not None
        assert link.retirado_por_usuario_id == actor.id
        assert link.motivo_retiro == "Cambio de turno"
        assert group.miembros_vigentes == []
        assert len(group.membresias) == 1

        entry = group_audit()[-1]

        assert entry.accion == "GRUPO_MIEMBRO_RETIRADO"
        assert entry.valor_anterior["username"] == "tec1"
        assert entry.motivo == "Cambio de turno"


def test_a_removed_member_can_be_added_again_as_a_new_row(app, people):
    with app.app_context():
        group = new_group(people)
        with_member(people, group)
        remove_member(
            group,
            group.miembros_vigentes[0].id,
            actor=user(people, "admin"),
        )
        db.session.commit()
        db.session.refresh(group)

        with_member(people, group)

        assert len(group.membresias) == 2
        assert len(group.miembros_vigentes) == 1


def test_remove_member_rejects_an_unknown_or_already_removed_membership(
    app,
    people,
):
    with app.app_context():
        group = new_group(people)
        other = new_group(people, "Soporte Usuarios")
        with_member(people, other)
        foreign_link = other.miembros_vigentes[0].id

        # Un id de otro grupo no se puede usar para retirar de este.
        for membership_id in (99999, foreign_link):
            with pytest.raises(GroupRuleError, match="ya no es miembro"):
                remove_member(group, membership_id, actor=user(people, "admin"))


# --- Servicio: supervisores ------------------------------------------------------


def test_designate_supervisor_and_remove_it(app, people):
    with app.app_context():
        group = new_group(people)
        admin = user(people, "admin")

        designation = designate_supervisor(group, people["sup"]["id"], actor=admin)
        db.session.commit()
        db.session.refresh(group)

        assert designation.asignado_por_usuario_id == admin.id
        assert [d.supervisor_id for d in group.supervisores_vigentes] == [
            people["sup"]["id"]
        ]
        assert group_audit()[-1].accion == "GRUPO_SUPERVISOR_DESIGNADO"

        remove_supervisor(group, designation.id, actor=admin, reason="Traslado")
        db.session.commit()
        db.session.refresh(group)

        assert group.supervisores_vigentes == []
        assert designation.fecha_fin is not None
        assert designation.motivo_retiro == "Traslado"
        assert group_audit()[-1].accion == "GRUPO_SUPERVISOR_RETIRADO"


def test_a_group_can_have_several_supervisors_and_none(app, people):
    with app.app_context():
        group = new_group(people)

        assert group.supervisores_vigentes == []

        with_supervisor(people, group, "sup")
        with_supervisor(people, group, "sup2")

        assert len(group.supervisores_vigentes) == 2


@pytest.mark.parametrize("who", ["tec", "admin", "req"])
def test_only_active_supervisors_can_be_designated(app, people, who):
    with app.app_context():
        group = new_group(people)

        with pytest.raises(GroupRuleError, match="supervisor activo"):
            designate_supervisor(
                group,
                people[who]["id"],
                actor=user(people, "admin"),
            )


def test_a_supervisor_cannot_be_designated_twice(app, people):
    with app.app_context():
        group = new_group(people)
        with_supervisor(people, group)

        with pytest.raises(GroupRuleError, match="ya es responsable"):
            designate_supervisor(
                group,
                people["sup"]["id"],
                actor=user(people, "admin"),
            )


def test_remove_supervisor_rejects_an_unknown_designation(app, people):
    with app.app_context():
        group = new_group(people)

        with pytest.raises(GroupRuleError, match="ya no es responsable"):
            remove_supervisor(group, 99999, actor=user(people, "admin"))


# --- Servicio: consultas ---------------------------------------------------------


def test_candidates_exclude_current_members_and_supervisors(app, people):
    with app.app_context():
        group = new_group(people)
        with_member(people, group, "tec")
        with_supervisor(people, group, "sup")

        assert [u.username for u in list_member_candidates(group)] == ["tec2"]
        assert [u.username for u in list_supervisor_candidates(group)] == ["sup2"]


def test_candidates_only_include_active_people_of_the_right_role(
    app,
    people,
    make_user,
):
    make_user("TECNICO", username="tec_inactivo", activo=False)

    with app.app_context():
        group = new_group(people)

        assert {u.username for u in list_member_candidates(group)} == {
            "tec1",
            "tec2",
        }
        assert {u.username for u in list_supervisor_candidates(group)} == {
            "sup1",
            "sup2",
        }


def test_each_role_lists_only_the_groups_it_may_see(app, people):
    with app.app_context():
        mine = new_group(people, "Alfa")
        theirs = new_group(people, "Beta")
        new_group(people, "Gamma")
        with_supervisor(people, mine, "sup")
        with_supervisor(people, theirs, "sup2")

        def names(key):
            return [g.nombre for g in list_groups(user(people, key))]

        assert names("admin") == ["Alfa", "Beta", "Gamma"]
        assert names("sup") == ["Alfa"]
        assert names("sup2") == ["Beta"]
        assert names("tec") == []
        assert names("req") == []


def test_the_list_can_be_filtered_by_status_and_is_ordered_ignoring_case(
    app,
    people,
):
    with app.app_context():
        new_group(people, "zeta")
        new_group(people, "Alfa")
        inactive = new_group(people, "Beta")
        deactivate_group(inactive, actor=user(people, "admin"))
        db.session.commit()

        admin = user(people, "admin")

        assert [g.nombre for g in list_groups(admin)] == ["Alfa", "Beta", "zeta"]
        assert [g.nombre for g in list_groups(admin, "activo")] == ["Alfa", "zeta"]
        assert [g.nombre for g in list_groups(admin, "inactivo")] == ["Beta"]


def test_listing_does_not_query_per_group(app, people):
    from sqlalchemy import event

    with app.app_context():
        for index in range(5):
            group = new_group(people, f"Grupo {index}")
            with_member(people, group)
            with_supervisor(people, group)

        db.session.expire_all()
        statements = []

        def count(conn, cursor, statement, *args):
            statements.append(statement)

        event.listen(db.engine, "before_cursor_execute", count)

        try:
            groups = list_groups(user(people, "admin"))
            statements.clear()

            for group in groups:
                [m.usuario.nombre for m in group.miembros_vigentes]
                [d.supervisor.nombre for d in group.supervisores_vigentes]
        finally:
            event.remove(db.engine, "before_cursor_execute", count)

        assert statements == []


# --- Ganchos de la administración de usuarios ------------------------------------


def test_a_technician_who_changes_role_leaves_their_groups(app, people):
    with app.app_context():
        group = new_group(people)
        with_member(people, group)
        admin = user(people, "admin")

        change_role(user(people, "tec"), "SUPERVISOR", actor=admin)
        db.session.commit()
        db.session.refresh(group)

        assert group.miembros_vigentes == []
        assert len(group.membresias) == 1

        entry = [e for e in group_audit() if e.accion == "GRUPO_MIEMBRO_RETIRADO"][-1]

        assert entry.entidad_id == group.id
        assert entry.motivo == "Cambio de rol."
        assert entry.valor_anterior["username"] == "tec1"


def test_a_supervisor_who_changes_role_stops_being_responsible(app, people):
    with app.app_context():
        group = new_group(people)
        with_supervisor(people, group)
        with_member(people, group)
        admin = user(people, "admin")

        change_role(user(people, "sup"), "TECNICO", actor=admin)
        db.session.commit()
        db.session.refresh(group)

        assert group.supervisores_vigentes == []
        # El grupo y sus técnicos siguen: solo cambió la responsabilidad.
        assert len(group.miembros_vigentes) == 1
        assert group.activo is True
        assert can_view_group(user(people, "sup"), group) is False
        assert [e.accion for e in group_audit()][-1] == "GRUPO_SUPERVISOR_RETIRADO"


def test_changing_role_to_a_group_role_closes_nothing(app, people):
    with app.app_context():
        group = new_group(people)
        with_member(people, group)
        before = len(group_audit())

        # Un solicitante pasa a técnico: no tenía grupos que cerrar.
        change_role(user(people, "req"), "TECNICO", actor=user(people, "admin"))
        db.session.commit()

        assert len(group_audit()) == before
        assert len(group.miembros_vigentes) == 1


def test_deactivating_a_user_closes_their_group_links(app, people):
    with app.app_context():
        group = new_group(people)
        other = new_group(people, "Soporte Usuarios")
        with_member(people, group)
        with_member(people, other)
        with_supervisor(people, group, "sup")
        admin = user(people, "admin")

        deactivate_user(user(people, "tec"), actor=admin)
        deactivate_user(user(people, "sup"), actor=admin)
        db.session.commit()
        db.session.refresh(group)
        db.session.refresh(other)

        assert group.miembros_vigentes == []
        assert other.miembros_vigentes == []
        assert group.supervisores_vigentes == []
        assert {e.motivo for e in group_audit() if "RETIRADO" in e.accion} == {
            "Usuario desactivado."
        }


def test_reactivating_a_user_does_not_restore_their_groups(app, people):
    from src.workdesk.users.service import activate_user

    with app.app_context():
        group = new_group(people)
        with_member(people, group)
        admin = user(people, "admin")

        deactivate_user(user(people, "tec"), actor=admin)
        db.session.commit()
        activate_user(user(people, "tec"), actor=admin)
        db.session.commit()
        db.session.refresh(group)

        assert group.miembros_vigentes == []
        # Candidatos por apellido y nombre: Pizarro antes que Soto.
        assert [u.username for u in list_member_candidates(group)] == [
            "tec2",
            "tec1",
        ]


def test_close_user_group_links_counts_what_it_closes(app, people):
    with app.app_context():
        one = new_group(people, "Uno")
        two = new_group(people, "Dos")
        with_member(people, one)
        with_member(people, two)

        closed = close_user_group_links(
            user(people, "tec"),
            actor=user(people, "admin"),
            reason="Prueba",
        )

        assert closed == 2
        assert (
            close_user_group_links(
                user(people, "tec"),
                actor=user(people, "admin"),
                reason="Prueba",
            )
            == 0
        )
