"""Las fechas de una tarea con subtareas salen de ellas (docs/06, RN-202)."""

from datetime import date

import pytest

from src.workdesk.extensions import db
from src.workdesk.models import ProjectEvent, TaskCategory
from src.workdesk.projects.base import ProjectDataError, ProjectRuleError
from src.workdesk.tasks.changes import change_field, undo_change
from src.workdesk.tasks.dates import span
from tests import group_helpers, project_helpers
from tests.project_helpers import new_project, who
from tests.task_helpers import (
    events,
    load_project,
    load_task,
    milestone_type,
    move,
    new_task,
    update,
)
from tests.ticket_helpers import login, plain_text, text

people = group_helpers.people
team = project_helpers.team


@pytest.fixture()
def ctx(app, team):
    with app.app_context():
        yield team


@pytest.fixture()
def project(ctx):
    return new_project(ctx, "tec", members=("tec2",))


def day(number) -> date | None:
    return None if number is None else date(2026, 11, number)


def dated(team, project, start=None, end=None, **extra):
    """Una tarea que va de un día a otro de noviembre de 2026."""
    return new_task(
        team, project, fecha_inicio=str(day(start) or ""), fecha_fin=str(day(end) or ""), **extra
    )


def dates(task) -> tuple:
    db.session.refresh(task)

    return tuple(None if d is None else d.day for d in (task.fecha_inicio, task.fecha_fin))


@pytest.mark.parametrize(
    ("inside", "expected"),
    [
        ([(9, 12), (10, 20)], (9, 20)),
        # Un hito solo tiene término, y también puede ser lo primero.
        ([(9, 12), (None, 5)], (5, 12)),
        ([(9, None), (None, 5)], (5, 9)),
        ([(None, 5), (None, 8)], (None, 8)),
        ([(5, None), (8, None)], (5, None)),
        ([], (None, None)),
    ],
)
def test_the_span_goes_from_the_first_day_to_the_last(inside, expected):
    assert span([(day(a), day(b)) for a, b in inside]) == tuple(map(day, expected))


def test_each_change_inside_reaches_every_level(ctx, project):
    top = new_task(ctx, project)
    middle = new_task(ctx, project, parent=top)
    first = dated(ctx, project, 9, 12, parent=middle)
    version = top.version

    assert dates(middle) == dates(top) == (9, 12)

    second = dated(ctx, project, 16, 20, parent=middle)
    dated(ctx, project, 4, 5, parent=top)
    assert (dates(middle), dates(top)) == ((9, 20), (4, 20))

    update(ctx, first, fecha_inicio="2026-11-03")
    assert (dates(middle), dates(top)) == ((3, 20), (3, 20))

    # Una cancelada no cuenta, hasta que se retoma.
    move(ctx, second, TaskCategory.CANCELADA)
    assert (dates(middle), dates(top)) == ((3, 12), (3, 12))
    move(ctx, second, TaskCategory.POR_HACER)
    assert (dates(middle), dates(top)) == ((3, 20), (3, 20))

    # Nadie las escribe a mano: quien edita la de arriba no pierde lo que hacía.
    assert top.version == version


def test_becoming_a_milestone_also_counts(ctx, project):
    parent = new_task(ctx, project)
    child = dated(ctx, project, 9, 12, parent=parent)
    update(ctx, child, tipo_id=milestone_type())

    assert dates(parent) == (None, 12)


def test_without_dates_inside_it_keeps_its_own_and_they_can_be_written(ctx, project):
    parent = dated(ctx, project, 2, 27)
    child = new_task(ctx, project, parent=parent)

    assert dates(parent) == (2, 27)
    assert update(ctx, parent, fecha_fin="2026-11-28")

    update(ctx, child, fecha_fin="2026-11-10")
    assert dates(parent) == (None, 10)

    # Al quitar las de adentro, se queda con las últimas y vuelve a ser editable.
    update(ctx, child, fecha_fin="")
    assert dates(parent) == (None, 10)
    assert update(ctx, parent, fecha_fin="2026-11-30")


def test_the_history_keeps_the_dates_somebody_had_written(ctx, project):
    def told():
        return [
            (e.valor_anterior, e.valor_nuevo)
            for e in events(project)
            if e.tipo_evento == ProjectEvent.TAREA_MODIFICADA and e.tarea_id == parent.id
        ]

    parent = dated(ctx, project, 2, 27)
    child = dated(ctx, project, 9, 12, parent=parent)
    written = (
        {"fecha_inicio": "2026-11-02", "fecha_fin": "2026-11-27"},
        {"fecha_inicio": "2026-11-09", "fecha_fin": "2026-11-12"},
    )
    assert told() == [written]

    # Lo que se calcula después ya no se anota: lo cuenta el cambio de la subtarea.
    update(ctx, child, fecha_fin="2026-11-13")
    dated(ctx, project, 16, 17, parent=parent)
    assert told() == [written]


def test_the_calculated_dates_are_not_written_by_hand(ctx, project):
    parent = new_task(ctx, project)
    actor = who(ctx, "tec")
    dates_before = {"fecha_inicio": "2026-11-02", "fecha_fin": "2026-11-27"}
    done = change_field(parent, "dates", dates_before, actor=actor, version=parent.version)
    db.session.commit()
    dated(ctx, project, 9, 12, parent=parent)

    # El formulario completo no las trae: las demás cosas sí se guardan.
    assert update(ctx, parent, titulo="Instalación", fecha_inicio="", fecha_fin="")
    assert (parent.titulo, dates(parent)) == ("Instalación", (9, 12))

    with pytest.raises(ProjectRuleError, match="se calculan"):
        change_field(parent, "dates", dates_before, actor=actor, version=parent.version)

    # Tampoco al deshacer lo que se escribió antes de tener subtareas.
    with pytest.raises(ProjectRuleError, match="se calculan"):
        undo_change(parent, done.undo | {"version": parent.version}, actor=actor)


@pytest.mark.parametrize("written", ["1999-12-31", "2101-01-01", "9998-12-31"])
def test_a_year_that_makes_no_sense_is_refused(ctx, project, written):
    with pytest.raises(ProjectDataError) as error:
        new_task(ctx, project, fecha_fin=written)

    assert error.value.problems == {"fecha_fin": "Escribe una fecha entre los años 2000 y 2100."}


# --- Las pantallas ----------------------------------------------------------------------------


def test_the_screens_do_not_offer_to_change_them(client, app, team):
    with app.app_context():
        project = new_project(team, "tec")
        parent = new_task(team, project)
        child = dated(team, project, 9, 12, parent=parent)
        number, top, inside = project.public_id, parent.public_id, child.public_id

    login(client, team["tec"])
    note = "Se calculan con sus subtareas."

    page = plain_text(client.get(f"/tasks/{top}"))
    assert "09-11-2026 a 12-11-2026" in page and note in page and "4 días laborales" in page
    assert note not in text(client.get(f"/tasks/{inside}"))

    form = text(client.get(f"/tasks/{top}/edit"))
    assert note in form and 'name="fecha_fin"' not in form
    assert 'name="fecha_fin"' in text(client.get(f"/tasks/{inside}/edit"))

    for view in ("list", "table?col=termino"):
        rows = text(client.get(f"/projects/{number}/{view}"))
        assert f"/tasks/{inside}/fields/dates" in rows
        assert f"/tasks/{top}/fields/dates" not in rows, view

    answer = client.get(f"/tasks/{top}/fields/dates", follow_redirects=True)
    assert "Las fechas de una tarea con subtareas se calculan" in text(answer)

    client.post(f"/tasks/{top}/fields/dates", data={"fecha_fin": "2026-12-31"})

    with app.app_context():
        assert load_task(top).fecha_fin == day(12)
        assert load_project(number).fecha_fin is None
