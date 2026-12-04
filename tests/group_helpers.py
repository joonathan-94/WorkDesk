"""Ayudantes y fixtures que comparten los módulos de tests de los grupos de atención
(`test_groups_model_and_policies.py`, `test_groups_service.py` y `test_groups_screens.py`).

El módulo único `test_groups.py` se repartió por tema en `v1.0.0` (entrega 5) sin cambiar
ninguna aserción.
"""

import pytest

from src.workdesk.extensions import db
from src.workdesk.groups.service import add_member, create_group, designate_supervisor
from src.workdesk.models import AdminAuditLog, Grupo, User
from tests.ticket_helpers import audit_entries

ALL_ROLES = ("SOLICITANTE", "TECNICO", "SUPERVISOR", "ADMINISTRADOR")


@pytest.fixture()
def people(make_user):
    """Una persona de cada rol, más un técnico y un supervisor adicionales."""
    return {
        "admin": make_user("ADMINISTRADOR", username="admin1", nombre="Ana", apellido="Admin"),
        "sup": make_user("SUPERVISOR", username="sup1", nombre="Marcela", apellido="Rojas"),
        "sup2": make_user("SUPERVISOR", username="sup2", nombre="Matías", apellido="Fuentes"),
        "tec": make_user("TECNICO", username="tec1", nombre="Diego", apellido="Soto"),
        "tec2": make_user("TECNICO", username="tec2", nombre="Valentina", apellido="Pizarro"),
        "req": make_user("SOLICITANTE", username="req1", nombre="Lorena", apellido="Torres"),
    }


def user(people, key) -> User:
    return db.session.get(User, people[key]["id"])


def group_audit() -> list[AdminAuditLog]:
    return [e for e in audit_entries() if e.entidad_tipo == "grupo"]


def new_group(people, name="Soporte Redes", **kwargs) -> Grupo:
    group = create_group(actor=user(people, "admin"), nombre=name, **kwargs)
    db.session.commit()

    return group


def with_supervisor(people, group, key="sup"):
    designate_supervisor(group, people[key]["id"], actor=user(people, "admin"))
    db.session.commit()
    db.session.refresh(group)


def with_member(people, group, key="tec"):
    add_member(group, people[key]["id"], actor=user(people, "admin"))
    db.session.commit()
    db.session.refresh(group)
