"""Los estados de tarea de cada proyecto (RN-193)."""

import pytest

from src.workdesk.extensions import db
from src.workdesk.projects.base import ProjectDataError, ProjectRuleError
from src.workdesk.projects.service import set_archived
from src.workdesk.projects.states import (
    activate_state,
    add_state,
    deactivate_state,
    move_state,
    update_state,
)
from tests import group_helpers, project_helpers
from tests.project_helpers import new_project, project_audit, who

# Los fixtures compartidos se enlazan por nombre: pytest los busca en el módulo del test.
people = group_helpers.people
team = project_helpers.team


@pytest.fixture()
def project(app, team):
    with app.app_context():
        yield new_project(team)


@pytest.fixture()
def actor(project, team):
    return who(team, "tec")


def names(project, active=True) -> list[str]:
    db.session.expire_all()

    return [state.nombre for state in project.estados_tarea if state.activo == active]


def state(project, name):
    return next(s for s in project.estados_tarea if s.nombre == name)


def data(**changes) -> dict:
    return {"nombre": "En espera", "categoria": "EN_CURSO", "tono": "orange", **changes}


def test_a_new_state_goes_after_those_of_its_category(project, actor):
    add_state(project, data(), actor=actor)
    add_state(project, data(nombre="Ideas", categoria="SIN_EMPEZAR"), actor=actor)
    db.session.commit()

    assert names(project) == [
        "Pendiente",
        "Ideas",
        "Por hacer",
        "En curso",
        "En revisión",
        "En espera",
        "Hecha",
        "Cancelada",
    ]
    assert [s.orden for s in project.estados_tarea] == list(range(1, 9))


@pytest.mark.parametrize(
    ("changes", "field"),
    [
        ({"nombre": " "}, "nombre"),
        ({"nombre": "x" * 51}, "nombre"),
        ({"nombre": "en CURSO"}, "nombre"),
        ({"categoria": "OTRA"}, "categoria"),
        ({"categoria": None}, "categoria"),
        ({"tono": "red"}, "tono"),
        ({"tono": None}, "tono"),
        ({"limite_en_curso": 0}, "limite_en_curso"),
        ({"limite_en_curso": 1000}, "limite_en_curso"),
        ({"categoria": "HECHA", "limite_en_curso": 3}, "limite_en_curso"),
    ],
)
def test_what_a_state_cannot_be(project, actor, changes, field):
    with pytest.raises(ProjectDataError) as error:
        add_state(project, data(**changes), actor=actor)

    assert list(error.value.problems) == [field]


def test_editing_a_state(project, actor):
    doing = state(project, "En curso")
    values = {"nombre": "Haciendo", "tono": "blue", "limite_en_curso": 3}

    assert update_state(project, doing, values, actor=actor)
    db.session.commit()
    assert (doing.nombre, doing.limite_en_curso, doing.categoria) == ("Haciendo", 3, "EN_CURSO")

    entry = project_audit()[-1]
    assert entry.valor_nuevo == {"nombre": "Haciendo", "limite_en_curso": 3}
    assert not update_state(project, doing, values, actor=actor)
    assert project_audit()[-1].id == entry.id


def test_moving_a_state(project, actor):
    assert move_state(project, state(project, "En revisión"), up=True, actor=actor)
    db.session.commit()
    assert names(project)[2:4] == ["En revisión", "En curso"]

    assert not move_state(project, state(project, "Pendiente"), up=True, actor=actor)
    assert not move_state(project, state(project, "Cancelada"), up=False, actor=actor)


@pytest.mark.parametrize("name", ["Por hacer", "Hecha", "Cancelada"])
def test_the_last_state_of_a_required_category_stays(project, actor, name):
    with pytest.raises(ProjectRuleError, match="al menos un estado"):
        deactivate_state(project, state(project, name), actor=actor)


def test_a_state_can_be_retired_and_come_back(project, actor):
    pending = state(project, "Pendiente")
    deactivate_state(project, pending, actor=actor)
    db.session.commit()
    assert names(project, active=False) == ["Pendiente"]

    with pytest.raises(ProjectRuleError):
        move_state(project, pending, up=True, actor=actor)

    db.session.rollback()
    activate_state(project, pending, actor=actor)
    db.session.commit()
    assert names(project)[0] == "Pendiente"


def test_a_retired_state_frees_its_name(project, actor):
    pending = state(project, "Pendiente")
    deactivate_state(project, pending, actor=actor)
    add_state(project, data(nombre="Pendiente", categoria="SIN_EMPEZAR"), actor=actor)
    db.session.commit()

    with pytest.raises(ProjectRuleError, match="otro estado en uso"):
        activate_state(project, pending, actor=actor)


def test_the_states_of_an_archived_project_do_not_change(project, actor):
    set_archived(project, True, actor=actor)
    db.session.commit()

    for call in (
        lambda: add_state(project, data(), actor=actor),
        lambda: move_state(project, state(project, "Hecha"), up=True, actor=actor),
        lambda: deactivate_state(project, state(project, "Pendiente"), actor=actor),
    ):
        with pytest.raises(ProjectRuleError, match="archivado"):
            call()

        db.session.rollback()
