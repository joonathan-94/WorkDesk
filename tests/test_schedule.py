"""El cálculo de la programación, sin base de datos: qué se desplaza, cuánta holgura tiene cada
tarea y por dónde pasa la ruta crítica (docs/06, RN-204 y RN-205)."""

import random
from datetime import UTC, date, timedelta
from itertools import count
from time import perf_counter

import pytest

from src.workdesk.models import DependencyType, TaskCategory
from src.workdesk.tasks.progress import TaskNode
from src.workdesk.tasks.schedule import Link, Schedule, Span, gap
from src.workdesk.tasks.workdays import ONE_DAY, Workdays
from src.workdesk.worktime import BusinessClock, WorkCalendar

FI, II, FF, IF = DependencyType
C = TaskCategory
# El miércoles 11 no se trabaja.
CALENDAR = WorkCalendar(feriados=(date(2026, 11, 11),))


def workdays() -> Workdays:
    found = Workdays()
    # Sin leer el calendario de la base.
    found.__dict__["_clock"] = BusinessClock(CALENDAR, UTC)

    return found


def nov(day) -> date | None:
    """Noviembre de 2026: el 2, el 9, el 16 y el 23 son lunes."""
    return None if day is None else date(2026, 11, day)


def node(task_id, start, end, category=C.POR_HACER, *, milestone=False, fixed=False, parent=None):
    return TaskNode(task_id, parent, category, milestone, 0, nov(start), nov(end), fixed)


def schedule(nodes, *links) -> Schedule:
    """Cada dependencia: la que va antes, la que espera y, si no es de fin a inicio sin espera, el
    tipo y los días."""
    numbers = count(1)

    return Schedule(
        nodes,
        [Link(next(numbers), before, after, *(rest or (FI, 0))) for before, after, *rest in links],
        workdays(),
    )


def days(span: Span) -> tuple:
    return tuple(None if day is None else day.day for day in span[:2])


def moved(moves) -> dict:
    return {task_id: days(span) for task_id, span in moves.spans.items()}


def to(start, end, milestone=False) -> Span:
    return Span(nov(start), nov(end), milestone)


# --- Desplazar --------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("kind", "wait", "expected"),
    [
        # La primera pasa del 2 al 3 a ir del 5 al 9; la segunda dura dos días, el 4 y el 5.
        # El 10 y el 12, porque el 11 no se trabaja.
        (FI, 0, (10, 12)),
        (FI, 2, (13, 16)),
        (FI, -1, (9, 10)),
        (II, 0, (5, 6)),
        (II, 1, (6, 9)),
        (FF, 0, (6, 9)),
        (FF, 1, (9, 10)),
        (IF, 3, (6, 9)),
    ],
)
def test_a_task_moves_to_the_first_day_that_meets_what_it_waits_for(kind, wait, expected):
    plan = schedule([node(1, 2, 3), node(2, 4, 5)], (1, 2, kind, wait))

    assert moved(plan.moves_after(1, to(5, 9))) == {2: expected}


def test_the_whole_chain_moves_and_only_the_chain():
    plan = schedule(
        [node(1, 2, 3), node(2, 4, 5), node(3, 6, 6), node(4, 4, 5), node(5, 2, 3)],
        (1, 2), (2, 3), (5, 4),
    )
    moves = plan.moves_after(1, to(3, 4))

    assert moved(moves) == {2: (5, 6), 3: (9, 9)}
    assert moves.stuck == []


def test_it_only_postpones():
    plan = schedule([node(1, 2, 5), node(2, 6, 9)], (1, 2))

    assert plan.moves_after(1, to(2, 3)).spans == {}


def test_what_already_had_room_stays():
    plan = schedule([node(1, 2, 3), node(2, 9, 10)], (1, 2))

    assert plan.moves_after(1, to(2, 6)).spans == {}


def test_with_two_waits_the_latest_one_decides():
    plan = schedule([node(1, 2, 3), node(2, 2, 6), node(3, 9, 10)], (1, 3), (2, 3))

    # La primera la llevaría al 6, pero la segunda termina ese día.
    assert moved(plan.moves_after(2, to(3, 9))) == {3: (10, 12)}
    assert plan.moves_after(1, to(3, 5)).spans == {}


def test_weekends_and_holidays_do_not_count():
    plan = schedule([node(1, 2, 3), node(2, 4, 6)], (1, 2))

    # Termina un viernes: la otra empieza el lunes 9 y sus tres días saltan el miércoles 11.
    assert moved(plan.moves_after(1, to(5, 6))) == {2: (9, 12)}


def test_a_milestone_is_the_end_of_its_day():
    plan = schedule(
        [node(1, 2, 5), node(2, None, 5, milestone=True), node(3, 6, 6)], (1, 2), (2, 3)
    )

    assert moved(plan.moves_after(1, to(2, 9))) == {2: (None, 9), 3: (10, 10)}


def test_with_one_date_only_that_one_moves():
    plan = schedule([node(1, 2, 3), node(2, 4, None), node(3, None, 5)], (1, 2), (1, 3, FF, 0))

    assert moved(plan.moves_after(1, to(5, 9))) == {2: (10, None), 3: (None, 9)}


def test_without_dates_there_is_nothing_to_move():
    plan = schedule([node(1, 2, 3), node(2, None, None), node(3, 4, 5)], (1, 2), (2, 3))

    assert plan.moves_after(1, to(5, 9)).spans == {}


@pytest.mark.parametrize("category", [C.HECHA, C.CANCELADA])
def test_a_finished_task_neither_moves_nor_holds_anyone(category):
    plan = schedule([node(1, 2, 3), node(2, 4, 5, category), node(3, 6, 6)], (1, 2), (2, 3))
    moves = plan.moves_after(1, to(5, 9))

    assert (moves.spans, moves.stuck) == ({}, [])


def test_a_fixed_one_does_not_move_and_what_follows_it_neither():
    plan = schedule([node(1, 2, 3), node(2, 4, 5, fixed=True), node(3, 6, 6)], (1, 2), (2, 3))
    moves = plan.moves_after(1, to(5, 9))

    assert moves.spans == {}
    assert [(each.task_id, each.day, each.by_start) for each in moves.stuck] == [(2, nov(10), True)]


def test_one_in_progress_already_started_but_its_end_still_warns():
    nodes = [node(1, 2, 3), node(2, 4, 5, C.EN_CURSO)]

    assert schedule(nodes, (1, 2)).moves_after(1, to(5, 9)).stuck == []

    (stuck,) = schedule(nodes, (1, 2, FF, 0)).moves_after(1, to(5, 9)).stuck

    assert (stuck.day, stuck.by_start) == (nov(9), False)


# --- Holgura y ruta crítica -------------------------------------------------------------------


def test_the_slack_is_what_a_task_can_slip_without_moving_the_end():
    plan = schedule(
        [
            node(1, 2, 3), node(2, 4, 6), node(3, 4, 4), node(4, 9, 10),
            node(5, 2, 2), node(6, None, 10, milestone=True),
        ],
        (1, 2), (1, 3), (2, 4), (3, 4), (4, 6),
    )

    assert plan.end() == nov(10)
    assert {task: plan.slack(task) for task in range(1, 7)} == {1: 0, 2: 0, 3: 2, 4: 0, 5: 6, 6: 0}
    # Las que unen 1, 2, 4 y el hito; no las de la 3.
    assert plan.critical_links == {1, 3, 5}


def test_a_link_with_room_is_not_critical():
    plan = schedule([node(1, 2, 3), node(2, 2, 10), node(3, 9, 10)], (1, 3), (2, 3, FF, 0))

    assert (plan.slack(1), plan.slack(2), plan.slack(3)) == (3, 0, 0)
    assert plan.critical_links == {2}


def test_what_does_not_count_has_no_slack():
    plan = schedule(
        [
            node(1, 2, 6), node(2, 2, 6, parent=1), node(3, 2, 3, C.HECHA),
            node(4, 2, 3, C.CANCELADA), node(5, 2, None), node(6, None, None),
        ]
    )

    assert plan.slack(2) == 0
    assert [plan.slack(task) for task in (3, 4, 5, 6)] == [None] * 4


def test_a_project_without_dates_has_no_end():
    plan = schedule([node(1, None, None)])

    assert (plan.end(), plan.slack(1), plan.critical_links) == (None, None, set())


def test_a_dependency_that_is_not_met_leaves_no_slack_instead_of_a_negative_one():
    plan = schedule([node(1, 2, 6), node(2, 4, 6)], (1, 2))

    assert (plan.slack(1), plan.slack(2)) == (0, 0)


# --- Con proyectos inventados -----------------------------------------------------------------


def invented(seed) -> tuple[Schedule, list[Link], list[TaskNode]]:
    """Un proyecto al azar en que todas las dependencias se cumplen."""
    chance = random.Random(seed)
    clock = workdays()
    size = 14
    nodes, links = [], []

    for task_id in range(size):
        start = clock.starting(nov(2) + timedelta(days=chance.randrange(20)))
        milestone = chance.random() < 0.15
        end = clock.ending(clock.moved(start, chance.randrange(1, 9)))
        nodes.append(
            TaskNode(task_id, None, C.POR_HACER, milestone, 0, None if milestone else start, end)
        )

    for after in range(1, size):
        for before in chance.sample(range(after), min(after, chance.randrange(3))):
            links.append(
                Link(
                    len(links), before, after,
                    chance.choice(list(DependencyType)), chance.randrange(-2, 4),
                )
            )

    # Ordenarlo con el mismo cálculo, de la primera a la última.
    for each in nodes:
        fitted = Schedule(nodes, links, clock).fitted(each.id)

        if fitted is not None:
            each.start, each.end = fitted.start, fitted.end

    return Schedule(nodes, links, clock), links, nodes


def slipped(span: Span, by: int, clock: Workdays) -> Span:
    """La misma tarea, tantos días laborales después."""
    end = clock.ending(clock.moved(span.end + ONE_DAY, by))
    start = None if span.start is None else clock.starting(clock.moved(span.start, by))

    return span._replace(start=start, end=end)


@pytest.mark.parametrize("seed", range(40))
def test_after_moving_every_dependency_is_met_and_every_task_lasts_the_same(seed):
    plan, links, nodes = invented(seed)
    clock = workdays()

    for each in nodes:
        before = plan.span_of(each.id)
        spans = {other.id: plan.span_of(other.id) for other in nodes}
        spans[each.id] = slipped(before, 1 + seed % 6, clock)
        moves = plan.moves_after(each.id, spans[each.id])
        spans |= moves.spans

        assert moves.stuck == []

        for link in links:
            if link.after != each.id:
                room = gap(spans[link.before], spans[link.after], link.kind, link.wait, clock)
                assert room >= 0, (each.id, link)

        for task_id, span in moves.spans.items():
            old = plan.span_of(task_id)
            assert span.end > old.end
            assert clock.ending(span.end + ONE_DAY) == span.end

            if not span.milestone:
                assert clock.starting(span.start) == span.start
                assert clock.length(*span[:2]) == clock.length(*old[:2])


@pytest.mark.parametrize("seed", range(40))
def test_the_slack_is_exact(seed):
    """Atrasarse justo la holgura no mueve el término del proyecto; un día más, sí."""
    plan, _links, nodes = invented(seed)
    clock = workdays()

    def end_after(task_id, by):
        span = slipped(plan.span_of(task_id), by, clock)

        return plan.end({task_id: span} | plan.moves_after(task_id, span).spans)

    for each in nodes:
        slack = plan.slack(each.id)

        assert slack == 0 or end_after(each.id, slack) == plan.end(), each.id
        assert end_after(each.id, slack + 1) > plan.end(), each.id


def test_a_big_project_is_quick():
    clock = workdays()
    span = to(2, 6)
    nodes = []

    # Diez cadenas de 200 tareas de una semana.
    for task_id in range(2000):
        if task_id % 200 == 0:
            span = to(2, 6)

        nodes.append(TaskNode(task_id, None, C.POR_HACER, False, 0, *span[:2]))
        span = slipped(span, clock.length(*span[:2]), clock)

    links = [Link(n, n - 1, n, FI, 0) for n in range(2000) if n % 200]
    began = perf_counter()
    plan = Schedule(nodes, links, clock)

    assert plan.slack(0) == 0
    assert len(plan.critical_links) == 1990
    assert len(plan.moves_after(0, slipped(plan.span_of(0), 30, clock)).spans) == 199
    assert perf_counter() - began < 3
