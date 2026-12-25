"""Ayudantes y fixtures que comparten los módulos de tests de los proyectos."""

import pytest

from src.workdesk.extensions import db
from src.workdesk.models import AdminAuditLog, Proyecto, User
from src.workdesk.projects.members import add_member
from src.workdesk.projects.service import create_project
from tests.group_helpers import new_group, with_supervisor
from tests.ticket_helpers import audit_entries


@pytest.fixture()
def team(app, seeded_catalogs, people):
    """Una persona de cada rol y un grupo que supervisa Marcela (`sup`)."""
    with app.app_context():
        group = new_group(people)
        with_supervisor(people, group)

        return {**people, "group_id": group.id}


def who(team, key) -> User:
    return db.session.get(User, team[key]["id"])


def raw(**changes) -> dict:
    """Los textos mínimos del formulario de un proyecto, con `changes` encima."""
    return {"nombre": "Renovación de equipos", "metodologia": "CLASICO", **changes}


def new_project(team, by="tec", members=(), **changes) -> Proyecto:
    project = create_project(
        raw(**changes), actor=who(team, by), member_ids=[team[key]["id"] for key in members]
    )
    db.session.commit()

    return project


def team_project(team, by="sup", members=(), **changes) -> Proyecto:
    return new_project(
        team,
        by,
        members,
        visibilidad="DE_EQUIPO",
        grupo_id=str(team["group_id"]),
        **changes,
    )


def join(team, project, key, role="MIEMBRO", by="admin") -> None:
    add_member(project, team[key]["id"], role, actor=who(team, by))
    db.session.commit()


def member_of(project, team, key):
    return next(
        (m for m in project.miembros_vigentes if m.usuario_id == team[key]["id"]), None
    )


def roles_of(project) -> dict[str, str]:
    """Usuario → papel de quienes participan ahora."""
    db.session.expire_all()

    return {m.usuario.username: m.rol for m in project.miembros_vigentes}


def project_audit() -> list[AdminAuditLog]:
    return [entry for entry in audit_entries() if entry.entidad_tipo == "proyecto"]
