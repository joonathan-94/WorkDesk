"""El avance: cuánto pesa cada tarea y qué se cuenta (docs/06, RN-194)."""

from datetime import date

import pytest

from src.workdesk.models import TaskCategory
from src.workdesk.projects.service import create_project
from src.workdesk.tasks import service
from src.workdesk.tasks.progress import (
    ProjectProgress,
    TaskNode,
    progress_of,
    project_progress,
)
from tests import group_helpers, project_helpers
from tests.project_helpers import new_project, raw, who
from tests.task_helpers import milestone_type, move, new_task
from tests.test_pages_smoke import QueryCounter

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


def days(start, end) -> int:
    return (end - start).days + 1


def node(node_id, parent=None, category="EN_CURSO", reported=0, milestone=False, length=None):
    start = None if length is None else date(2026, 11, 1)
    end = None if length is None else date(2026, 11, length)

    return TaskNode(node_id, parent, category, milestone, reported, start, end)


def percent(*nodes) -> int:
    return ProjectProgress(nodes, days).percent


def test_without_anything_to_count_the_progress_is_zero():
    assert percent() == 0
    assert percent(node(1, category="CANCELADA"), node(2, milestone=True)) == 0


def test_a_done_task_is_worth_everything_whatever_it_reported():
    assert percent(node(1, category="HECHA", reported=10)) == 100


def test_the_average_weighs_the_length():
    # Tres días al 100 % y un día al 0 %.
    assert percent(node(1, category="HECHA", length=3), node(2, length=1)) == 75
    # Sin fechas, cada una pesa un día.
    assert percent(node(1, category="HECHA"), node(2)) == 50


def test_only_the_next_level_counts():
    progress = ProjectProgress(
        [
            node(1, length=1),
            node(2, parent=1, category="HECHA", length=30),
            node(3, parent=1, length=10),
            node(4),
        ],
        days,
    )

    # Dentro pesan sus propias fechas; fuera, solo las de la tarea que las contiene.
    assert progress.percent_of(1) == 75
    assert progress.percent == 38


def test_the_cancelled_and_the_milestones_do_not_count():
    assert percent(
        node(1, reported=40), node(2, category="CANCELADA"), node(3, milestone=True)
    ) == 40


def test_almost_done_is_not_done():
    done = [node(index, category="HECHA") for index in range(1, 1000)]

    assert percent(*done, node(1000)) == 99
    assert percent(*done) == 100


def test_the_tasks_that_are_counted():
    progress = ProjectProgress(
        [
            node(1),
            node(2, parent=1, category="HECHA"),
            node(3, parent=1),
            node(4, category="CANCELADA"),
            node(5, category="HECHA", milestone=True),
        ],
        days,
    )

    # La 1 contiene a otras y la 4 no se hará; un hito sí se cumple.
    assert (progress.done, progress.total) == (2, 3)
    assert progress.unfinished == 2
    assert progress.has_children(1) and not progress.has_children(2)


def test_the_length_is_in_workdays(ctx, project):
    # De lunes a viernes, cinco días; de viernes a lunes, dos.
    done = new_task(ctx, project, fecha_inicio="2026-11-09", fecha_fin="2026-11-13")
    new_task(ctx, project, fecha_inicio="2026-11-13", fecha_fin="2026-11-16")
    move(ctx, done)

    assert project_progress(project).percent == 71


def test_a_task_only_on_a_weekend_weighs_one_day(ctx, project):
    done = new_task(ctx, project, fecha_inicio="2026-11-14", fecha_fin="2026-11-15")
    new_task(ctx, project)
    move(ctx, done)

    assert project_progress(project).percent == 50


def test_from_the_database(ctx, project):
    parent = new_task(ctx, project)
    child = new_task(ctx, project, parent=parent)
    new_task(ctx, project, tipo_id=milestone_type(), fecha_fin="2026-11-16")
    service.set_progress(child, 60, actor=who(ctx, "tec"))

    progress = project_progress(project)
    assert (progress.percent, progress.percent_of(parent.id)) == (60, 60)

    move(ctx, child, TaskCategory.HECHA)
    assert project_progress(project).percent == 100


def test_many_projects_are_a_single_query(ctx, project):
    others = [
        create_project(raw(nombre=f"P {i}"), actor=who(ctx, "tec"), member_ids=[])
        for i in range(5)
    ]

    for one in (project, *others):
        new_task(ctx, one)

    with QueryCounter() as counter:
        found = progress_of([project, *others])

    assert len(found) == 6
    assert counter.count <= 7  # Una, más los ids que la sesión vuelve a leer tras confirmar.
