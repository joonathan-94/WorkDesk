"""Lo que pasa con las tareas cuando cambian las personas o los estados de su proyecto."""

import pytest

from src.workdesk.extensions import db
from src.workdesk.models import AdminAuditLog, TaskCategory
from src.workdesk.projects.base import ProjectRuleError
from src.workdesk.projects.history import describe, has_content
from src.workdesk.projects.members import remove_member
from src.workdesk.projects.service import delete_project, update_project
from src.workdesk.projects.states import deactivate_state
from src.workdesk.users.service import change_role
from tests import group_helpers, project_helpers
from tests.project_helpers import member_of, new_project, raw, who
from tests.task_helpers import (
    assignees,
    event_names,
    events,
    move,
    new_task,
    notices,
    state_of,
)

people = group_helpers.people
team = project_helpers.team


@pytest.fixture()
def ctx(app, team):
    with app.app_context():
        yield team


@pytest.fixture()
def project(ctx):
    """Un proyecto de Diego (`tec`), con Valentina (`tec2`) como Miembro."""
    return new_project(ctx, "tec", members=("tec2",))


def state(project, name):
    return next(s for s in project.estados_tarea if s.nombre == name)


# --- Personas ---------------------------------------------------------------------------------


def test_nobody_leaves_with_unfinished_tasks(ctx, project):
    done = new_task(ctx, project, "Hecha", to=("tec2",))
    move(ctx, done)
    own = [new_task(ctx, project, f"Tarea {i}", to=("tec2",)) for i in range(2)]
    shared = new_task(ctx, project, "Compartida", to=("tec", "tec2"))
    actor, member = who(ctx, "tec"), member_of(project, ctx, "tec2")

    for wrong in (None, ctx["tec2"]["id"], ctx["sup"]["id"]):
        with pytest.raises(ProjectRuleError, match="elige a quién pasan"):
            remove_member(project, member, actor=actor, reassign_to=wrong)

        db.session.rollback()

    remove_member(project, member, actor=actor, reassign_to=ctx["tec"]["id"])
    db.session.commit()

    assert [assignees(task) for task in (*own, shared)] == [["tec1"]] * 3
    # Lo que hizo se conserva.
    assert assignees(done) == ["tec2"]
    assert own[0].version == 2
    assert member_of(project, ctx, "tec2") is None


def test_receiving_many_tasks_is_a_single_notice(ctx, project):
    from tests.project_helpers import join

    join(ctx, project, "sup")

    for index in range(4):
        new_task(ctx, project, f"Tarea {index}", to=("tec2",))

    remove_member(
        project,
        member_of(project, ctx, "tec2"),
        actor=who(ctx, "tec"),
        reassign_to=ctx["sup"]["id"],
    )
    db.session.commit()

    [notice] = notices(ctx, "sup")
    assert "te asignó 4 tareas del proyecto" in notice.mensaje


def test_becoming_a_requester_leaves_the_tasks_without_an_assignee(ctx, project):
    done = new_task(ctx, project, "Hecha", to=("tec2",))
    move(ctx, done)
    pending = new_task(ctx, project, to=("tec2",))
    change_role(who(ctx, "tec2"), "SOLICITANTE", actor=who(ctx, "admin"))
    db.session.commit()

    assert (assignees(pending), assignees(done)) == ([], ["tec2"])
    assert "TAREA_RESPONSABLES_CAMBIADOS" in event_names(project)


# --- Estados ----------------------------------------------------------------------------------


def test_the_tasks_of_a_state_move_to_another_of_its_category(ctx, project):
    review, doing = state(project, "En revisión"), state(project, "En curso")
    task = new_task(ctx, project)
    from src.workdesk.tasks import service

    service.change_state(task, review.id, actor=who(ctx, "tec"))
    db.session.commit()

    for wrong in (None, review.id, state_of(project, TaskCategory.HECHA)):
        with pytest.raises(ProjectRuleError, match="elige a qué estado"):
            deactivate_state(project, review, actor=who(ctx, "tec"), move_to=wrong)

        db.session.rollback()

    deactivate_state(project, review, actor=who(ctx, "tec"), move_to=doing.id)
    db.session.commit()
    db.session.refresh(task)

    assert (task.estado.nombre, review.activo) == ("En curso", False)
    assert events(project)[-2].valor_nuevo == {"estado": "En curso"}


def test_the_only_state_of_a_category_with_tasks_stays(ctx, project):
    pending = state(project, "Pendiente")
    from src.workdesk.tasks import service

    task = new_task(ctx, project)
    service.change_state(task, pending.id, actor=who(ctx, "tec"))
    db.session.commit()

    with pytest.raises(ProjectRuleError, match="crea otro antes"):
        deactivate_state(project, pending, actor=who(ctx, "tec"))


# --- El historial del proyecto ----------------------------------------------------------------


def test_the_history_starts_with_the_first_content(ctx, project):
    def rename(name):
        update_project(
            project, raw(nombre=name), actor=who(ctx, "tec"), expected_version=project.version
        )
        db.session.commit()

    rename("Uno")
    assert not has_content(project) and events(project) == []

    new_task(ctx, project)
    rename("Dos")
    assert event_names(project) == ["TAREA_CREADA", "PROYECTO_MODIFICADO"]
    assert describe(events(project)[-1]) == ["Nombre: Uno → Dos"]
    # En la auditoría están los dos cambios.
    audited = db.session.scalars(
        db.select(AdminAuditLog).where(AdminAuditLog.accion == "PROYECTO_MODIFICADO")
    )
    assert len(audited.all()) == 2


def test_a_project_that_had_content_is_never_deleted(ctx, project):
    move(ctx, new_task(ctx, project), TaskCategory.CANCELADA)

    with pytest.raises(ProjectRuleError, match="no se puede eliminar"):
        delete_project(project, actor=who(ctx, "admin"))
