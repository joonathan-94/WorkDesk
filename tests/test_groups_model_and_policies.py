"""Grupos de atención: el modelo y las políticas (docs/06, RN-146; docs/09, 10.1 a 10.3).

Las restricciones de las tablas `grupos`, `usuarios_grupos` y `grupos_supervisores`, y las
políticas de acceso y gestión por rol con su equivalente en SQL. El servicio está en
`test_groups_service.py` y las pantallas de `/groups`, en `test_groups_screens.py`.
"""

import pytest
from flask_login import AnonymousUserMixin
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError

from src.workdesk.extensions import db
from src.workdesk.groups.service import remove_supervisor, visible_groups_condition
from src.workdesk.models import Grupo, GrupoSupervisor, User, UsuarioGrupo
from src.workdesk.security import (
    can_access_groups,
    can_manage_group_members,
    can_manage_groups,
    can_view_group,
    is_responsible_supervisor,
)
from tests import group_helpers
from tests.group_helpers import new_group, user, with_supervisor

# Los fixtures compartidos se enlazan por nombre: pytest los busca en el módulo del test.
people = group_helpers.people


# --- Base de datos ---------------------------------------------------------------


def test_group_name_is_unique_ignoring_case(app):
    with app.app_context():
        db.session.add(Grupo(nombre="Soporte"))
        db.session.commit()

        db.session.add(Grupo(nombre="SOPORTE"))

        with pytest.raises(IntegrityError):
            db.session.commit()


def test_a_member_is_unique_while_current_but_can_return_later(app, people):
    with app.app_context():
        group = new_group(people)
        tec = people["tec"]["id"]

        db.session.add(UsuarioGrupo(usuario_id=tec, grupo_id=group.id))
        db.session.commit()

        db.session.add(UsuarioGrupo(usuario_id=tec, grupo_id=group.id))

        with pytest.raises(IntegrityError):
            db.session.commit()

        db.session.rollback()

        # Cerrada la primera, puede volver a entrar.
        link = db.session.scalars(db.select(UsuarioGrupo)).one()
        link.fecha_fin = func.now()
        db.session.commit()
        db.session.add(UsuarioGrupo(usuario_id=tec, grupo_id=group.id))
        db.session.commit()

        assert db.session.scalar(db.select(func.count(UsuarioGrupo.id))) == 2


def test_a_responsible_supervisor_is_unique_while_current(app, people):
    with app.app_context():
        group = new_group(people)
        sup = people["sup"]["id"]

        db.session.add(GrupoSupervisor(grupo_id=group.id, supervisor_id=sup))
        db.session.commit()

        db.session.add(GrupoSupervisor(grupo_id=group.id, supervisor_id=sup))

        with pytest.raises(IntegrityError):
            db.session.commit()


@pytest.mark.parametrize("model", [UsuarioGrupo, GrupoSupervisor])
def test_a_link_cannot_end_before_it_starts(app, people, model):
    with app.app_context():
        group = new_group(people)
        values = (
            {"usuario_id": people["tec"]["id"]}
            if model is UsuarioGrupo
            else {"supervisor_id": people["sup"]["id"]}
        )
        link = model(grupo_id=group.id, **values)
        db.session.add(link)
        db.session.commit()

        link.fecha_fin = link.fecha_inicio.replace(year=link.fecha_inicio.year - 1)

        with pytest.raises(IntegrityError):
            db.session.commit()


# --- Políticas -------------------------------------------------------------------


@pytest.mark.parametrize(
    ("role", "access", "manage"),
    [
        ("SOLICITANTE", False, False),
        ("TECNICO", False, False),
        ("SUPERVISOR", True, False),
        ("ADMINISTRADOR", True, True),
    ],
)
def test_group_area_and_management_policies_by_role(
    app,
    make_user,
    role,
    access,
    manage,
):
    person = make_user(role)

    with app.app_context():
        member = db.session.get(User, person["id"])

        assert can_access_groups(member) is access
        assert can_manage_groups(member) is manage


def test_policies_deny_anonymous_and_inactive_users(app, people, make_user):
    inactive = make_user("ADMINISTRADOR", username="inactivo", activo=False)

    with app.app_context():
        group = new_group(people)

        for who in (AnonymousUserMixin(), db.session.get(User, inactive["id"])):
            assert can_access_groups(who) is False
            assert can_manage_groups(who) is False
            assert can_view_group(who, group) is False
            assert can_manage_group_members(who, group) is False


def test_only_a_current_supervisor_of_the_group_is_responsible(app, people):
    with app.app_context():
        group = new_group(people)
        other = new_group(people, "Soporte Usuarios")
        with_supervisor(people, group, "sup")

        assert is_responsible_supervisor(user(people, "sup"), group) is True
        # Otro supervisor, el Administrador y el Técnico no lo son.
        assert is_responsible_supervisor(user(people, "sup2"), group) is False
        assert is_responsible_supervisor(user(people, "admin"), group) is False
        assert is_responsible_supervisor(user(people, "tec"), group) is False
        # Ni siquiera el mismo supervisor, en otro grupo.
        assert is_responsible_supervisor(user(people, "sup"), other) is False

        remove_supervisor(
            group,
            group.supervisores_vigentes[0].id,
            actor=user(people, "admin"),
        )
        db.session.commit()
        db.session.refresh(group)

        assert is_responsible_supervisor(user(people, "sup"), group) is False


def test_view_and_member_policies_follow_the_responsibility(app, people):
    with app.app_context():
        group = new_group(people)
        with_supervisor(people, group, "sup")

        expected = {
            "admin": True,
            "sup": True,
            "sup2": False,
            "tec": False,
            "req": False,
        }

        for key, allowed in expected.items():
            assert can_view_group(user(people, key), group) is allowed
            assert can_manage_group_members(user(people, key), group) is allowed


@pytest.mark.parametrize("who", ["admin", "sup", "sup2", "tec", "req"])
def test_the_sql_condition_matches_the_policy(app, people, who):
    with app.app_context():
        mine = new_group(people, "Mío")
        theirs = new_group(people, "Ajeno")
        retired = new_group(people, "Retirado")
        with_supervisor(people, mine, "sup")
        with_supervisor(people, theirs, "sup2")
        with_supervisor(people, retired, "sup")
        remove_supervisor(
            retired,
            retired.supervisores_vigentes[0].id,
            actor=user(people, "admin"),
        )
        db.session.commit()

        member = user(people, who)
        visible = set(
            db.session.scalars(
                db.select(Grupo.id).where(visible_groups_condition(member))
            )
        )
        by_policy = {
            g.id
            for g in db.session.scalars(db.select(Grupo))
            if can_view_group(member, g)
        }

        assert visible == by_policy


def test_the_sql_condition_hides_everything_from_anonymous_and_inactive(
    app,
    people,
    make_user,
):
    inactive = make_user("SUPERVISOR", username="sup_inactivo", activo=False)

    with app.app_context():
        group = new_group(people)
        db.session.add(
            GrupoSupervisor(grupo_id=group.id, supervisor_id=inactive["id"])
        )
        db.session.commit()

        for who in (AnonymousUserMixin(), db.session.get(User, inactive["id"])):
            assert list(
                db.session.scalars(
                    db.select(Grupo.id).where(visible_groups_condition(who))
                )
            ) == []
