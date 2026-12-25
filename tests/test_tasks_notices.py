"""Quién recibe un aviso de cada cosa que pasa en una tarea (docs/06, RN-197)."""

from datetime import UTC, datetime

import pytest

from src.workdesk.extensions import db
from src.workdesk.models import NotificationEvent, TaskCategory
from src.workdesk.notifications.preferences import Audience, save_disabled_keys
from src.workdesk.projects.members import remove_member
from src.workdesk.projects.service import set_archived
from src.workdesk.scheduler import run_once, run_task_notices
from src.workdesk.tasks import service
from src.workdesk.tasks.comments import add_comment
from tests import group_helpers, project_helpers
from tests.project_helpers import join, member_of, new_project, who
from tests.task_helpers import move, new_task, notice_types, notices, update
from tests.ticket_helpers import login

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


def at(day: str) -> datetime:
    """Mediodía de ese día, en cualquier zona de Chile."""
    return datetime.fromisoformat(f"{day}T15:00:00").replace(tzinfo=UTC)


def scan(day: str) -> int:
    announced, failures = run_task_notices(at(day))
    assert failures == 0

    return announced


# --- Lo que hace una persona ------------------------------------------------------------------


def test_being_assigned(ctx, project):
    task = new_task(ctx, project, to=("tec", "tec2"))

    assert notice_types(ctx, "tec2") == ["TAREA_ASIGNADA"]
    assert notices(ctx, "tec2")[0].mensaje == (
        f"Diego Soto te asignó la tarea {task.codigo} «Revisar la red»."
    )
    # Quien lo hizo ya lo sabe.
    assert notice_types(ctx, "tec") == []

    update(ctx, task, titulo="Otro")
    assert len(notices(ctx, "tec2")) == 1


def test_whoever_follows_hears_about_states_and_comments(ctx, project):
    task = new_task(ctx, project, to=("tec2",))
    move(ctx, task, TaskCategory.EN_CURSO)
    add_comment(task, "Voy en camino", actor=who(ctx, "tec"))
    db.session.commit()

    assert notice_types(ctx, "tec2") == [
        "TAREA_ASIGNADA",
        "TAREA_ESTADO_CAMBIADO",
        "TAREA_COMENTARIO",
    ]

    service.set_following(task, False, user=who(ctx, "tec2"))
    move(ctx, task)
    assert len(notices(ctx, "tec2")) == 3

    # Quien la creó la sigue.
    move(ctx, task, TaskCategory.EN_CURSO, by="tec2")
    assert notice_types(ctx, "tec") == ["TAREA_ESTADO_CAMBIADO"]


def test_whoever_left_the_project_hears_nothing(ctx, project):
    task = new_task(ctx, project)
    service.set_following(task, True, user=who(ctx, "tec2"))
    remove_member(project, member_of(project, ctx, "tec2"), actor=who(ctx, "tec"))
    move(ctx, task)

    assert notices(ctx, "tec2") == []


def test_the_administrator_can_turn_each_one_off(ctx, project):
    save_disabled_keys(
        [f"{NotificationEvent.TAREA_ASIGNADA}:{Audience.PROYECTO}"], actor=who(ctx, "admin")
    )
    db.session.commit()
    new_task(ctx, project, to=("tec2",))

    assert notices(ctx, "tec2") == []


# --- El planificador --------------------------------------------------------------------------


def test_the_workday_before_and_the_day_after(ctx, project):
    # Vence un lunes: se avisa el viernes.
    task = new_task(ctx, project, to=("tec2",), fecha_fin="2026-11-16")

    assert scan("2026-11-12") == 0
    assert scan("2026-11-13") == 1
    assert scan("2026-11-14") == scan("2026-11-16") == 0
    assert scan("2026-11-17") == 1
    assert scan("2026-11-18") == 0
    assert [n.mensaje for n in notices(ctx, "tec2")[1:]] == [
        f"La tarea {task.codigo} «Revisar la red» vence el 16-11-2026.",
        f"La tarea {task.codigo} «Revisar la red» venció el 16-11-2026 sin terminar.",
    ]
    # Avisar no es cambiar la tarea.
    assert task.version == 1


def test_a_new_date_is_told_again(ctx, project):
    task = new_task(ctx, project, to=("tec2",), fecha_fin="2026-11-10")
    assert scan("2026-11-09") == 1

    update(ctx, task, fecha_fin="2026-11-12")
    assert scan("2026-11-09") == 0
    assert scan("2026-11-11") == 1


def test_many_tasks_are_a_single_notice(ctx, project):
    tasks = [
        new_task(ctx, project, f"Tarea {i}", to=("tec2",), fecha_fin="2026-11-10")
        for i in range(5)
    ]
    assert scan("2026-11-09") == 5

    notice = notices(ctx, "tec2")[-1]
    codes = ", ".join(task.codigo for task in tasks[:3])
    assert notice.mensaje == f"5 tareas vencen pronto: {codes} y 2 más."
    assert (notice.titulo, notice.tarea_id) == ("Tareas por vencer", None)


def test_without_an_assignee_it_goes_to_the_lead(ctx, project):
    new_task(ctx, project, by="tec2", fecha_fin="2026-11-10")
    scan("2026-11-12")

    assert notice_types(ctx, "tec") == ["TAREA_VENCIDA"]
    assert notices(ctx, "tec2") == []


def test_what_is_finished_or_closed_is_not_told(ctx, project):
    done = new_task(ctx, project, to=("tec2",), fecha_fin="2026-11-10")
    move(ctx, done)
    assert scan("2026-11-12") == 0

    new_task(ctx, project, to=("tec2",), fecha_fin="2026-11-10")
    set_archived(project, True, actor=who(ctx, "tec"))
    db.session.commit()
    assert scan("2026-11-12") == 0

    set_archived(project, False, actor=who(ctx, "tec"))
    db.session.commit()
    assert scan("2026-11-12") == 1


def test_with_the_module_off_nothing_is_told(ctx, app, project):
    new_task(ctx, project, to=("tec2",), fecha_fin="2026-11-10")
    app.config["PROJECTS_ENABLED"] = False
    assert scan("2026-11-12") == 0

    app.config["PROJECTS_ENABLED"] = True
    assert scan("2026-11-12") == 1


def test_a_whole_pass_includes_the_tasks(ctx, project):
    new_task(ctx, project, to=("tec2",), fecha_fin="2026-11-10")

    assert run_once(at("2026-11-12")).tasks == 1


# --- Abrir el aviso ---------------------------------------------------------------------------


def test_opening_a_notice_leads_to_the_task_or_to_the_projects(app, client, team):
    with app.app_context():
        project = new_project(team, "tec", members=("tec2",))
        task = new_task(team, project, to=("tec2",), fecha_fin="2026-11-10")
        new_task(team, project, "Otra", to=("tec2",), fecha_fin="2026-11-10")
        run_task_notices(at("2026-11-12"))
        first, *_rest, last = notices(team, "tec2")
        ids, number = (first.id, last.id), task.public_id

    login(client, team["tec2"])
    page = client.get("/notifications").get_data(as_text=True)
    assert "Tarea asignada" in page and "Tareas vencidas" in page

    targets = [client.post(f"/notifications/{one}/open").location for one in ids]
    assert targets == [f"/tasks/{number}", "/projects"]


def test_a_person_who_joins_through_a_task_can_open_it(ctx, client, project):
    task = new_task(ctx, project, to=("sup2",))
    login(client, ctx["sup2"])

    assert client.get(f"/tasks/{task.public_id}").status_code == 200
    join(ctx, project, "sup")
