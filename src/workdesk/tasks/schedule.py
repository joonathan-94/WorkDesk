"""Qué se desplaza cuando cambia una tarea y cuánto puede atrasarse cada una (EVO-25; docs/06,
RN-204 y RN-205).

Aquí solo se calcula, sin leer ni escribir tareas: eso está en `scheduling.py`. Las fechas se
comparan como **momentos** (`workdays.py`) y con las mismas cuentas que avisan que una dependencia
no se cumple (`dependencies.py`), así que lo que se propone siempre la cumple.
"""

from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date
from functools import cached_property
from graphlib import TopologicalSorter
from typing import NamedTuple

from ..models import DependencyType, Tarea, TaskCategory
from ..models.tarea import FINISHED_CATEGORIES
from .progress import TaskNode
from .workdays import ONE_DAY, Workdays


class Span(NamedTuple):
    """Las fechas de una tarea. Un hito solo tiene término."""

    start: date | None
    end: date | None
    milestone: bool = False

    @classmethod
    def of(cls, task: Tarea) -> "Span":
        return cls(task.fecha_inicio, task.fecha_fin, task.es_hito)


class Link(NamedTuple):
    id: int
    before: int
    after: int
    kind: DependencyType
    wait: int


# --- Una dependencia -------------------------------------------------------------------------


def _by_start(after: Span, kind: DependencyType) -> bool:
    """Si lo que condiciona es el inicio de la que espera. Un hito es el final de su día."""
    return kind.to_start and not after.milestone


def _reference(before: Span, kind: DependencyType, to_milestone: bool) -> date | None:
    """El momento de la tarea que va antes desde el que se cuenta. Entre un hito y el inicio de
    otra tarea lo que importa es que caigan el mismo día."""
    if not kind.from_start:
        return None if before.end is None else before.end + ONE_DAY

    day = before.end if before.milestone else before.start

    return None if day is None else day + ONE_DAY if to_milestone else day


def gap(
    before: Span, after: Span, kind: DependencyType, wait: int, workdays: Workdays
) -> int | None:
    """Los días laborales que sobran entre las dos; negativo si no se cumple. None si faltan
    fechas para saberlo."""
    reference = _reference(before, kind, after.milestone)
    planned = after.start if _by_start(after, kind) else after.end

    if reference is None or planned is None:
        return None

    moment = planned if _by_start(after, kind) else planned + ONE_DAY

    return workdays.between(reference, moment) - wait


def right_day(
    before: Span, after: Span, kind: DependencyType, wait: int, workdays: Workdays
) -> date | None:
    """Si la dependencia no se cumple, el primer día en que `after` puede empezar (o terminar, si
    es eso lo que condiciona)."""
    found = gap(before, after, kind, wait, workdays)

    if found is None or found >= 0:
        return None

    earliest = workdays.moved(_reference(before, kind, after.milestone), wait)

    return workdays.starting(earliest) if _by_start(after, kind) else workdays.ending(earliest)


def _shifted(span: Span, kind: DependencyType, day: date, workdays: Workdays) -> Span:
    """La tarea en su nuevo día, con los días laborales que tenía."""
    by_start = _by_start(span, kind)

    if span.start is None or span.end is None:
        return span._replace(start=day) if by_start else span._replace(end=day)

    length = max(workdays.length(span.start, span.end), 1)

    if by_start:
        return span._replace(start=day, end=workdays.ending(workdays.moved(day, length)))

    return span._replace(
        start=workdays.starting(workdays.moved(day + ONE_DAY, -length)), end=day
    )


# --- El proyecto -----------------------------------------------------------------------------


@dataclass(frozen=True)
class Stuck:
    """Una tarea que habría que mover, pero que no se mueve sola."""

    task_id: int
    # El día en que debería empezar o, si no es `by_start`, terminar.
    day: date
    by_start: bool


@dataclass(frozen=True)
class Moves:
    # Las fechas nuevas de cada tarea que se desplaza, en el orden en que se siguen.
    spans: dict[int, Span]
    stuck: list[Stuck]


class Schedule:
    """Las tareas de un proyecto con sus dependencias."""

    def __init__(
        self, nodes: Iterable[TaskNode], links: Iterable[Link], workdays: Workdays
    ) -> None:
        self._nodes = {node.id: node for node in nodes}
        self._spans = {
            node.id: Span(node.start, node.end, node.milestone) for node in self._nodes.values()
        }
        self._workdays = workdays
        self._incoming: dict[int, list[Link]] = defaultdict(list)
        self._outgoing: dict[int, list[Link]] = defaultdict(list)

        for link in links:
            # Entre las dos lecturas pudo crearse una tarea.
            if {link.before, link.after} <= self._nodes.keys() and self._holds(link):
                self._incoming[link.after].append(link)
                self._outgoing[link.before].append(link)

    def _holds(self, link: Link) -> bool:
        """Si todavía condiciona algo: lo que ya pasó no se programa, y una tarea terminada o
        cancelada no detiene a nadie."""
        before, after = self._nodes[link.before], self._nodes[link.after]

        return (
            before.category not in FINISHED_CATEGORIES
            and after.category not in FINISHED_CATEGORIES
            and not (link.kind.to_start and after.category == TaskCategory.EN_CURSO)
        )

    @cached_property
    def _order(self) -> list[int]:
        """Las que tienen dependencias, cada una después de las que espera."""
        return list(
            TopologicalSorter(
                {
                    task_id: {link.before for link in links}
                    for task_id, links in self._incoming.items()
                }
            ).static_order()
        )

    # --- Desplazar ---

    def _due(self, link: Link, spans: dict[int, Span]) -> date | None:
        return right_day(
            spans[link.before], spans[link.after], link.kind, link.wait, self._workdays
        )

    def _fitted(self, task_id: int, spans: dict[int, Span]) -> Span | None:
        """La tarea donde cumple todo lo que espera, o None si ya lo cumple."""
        found = [
            _shifted(spans[task_id], link.kind, day, self._workdays)
            for link in self._incoming.get(task_id, ())
            if (day := self._due(link, spans)) is not None
        ]

        return max(found, key=lambda s: (s.end or s.start, s.start or s.end), default=None)

    def fitted(self, task_id: int) -> Span | None:
        return self._fitted(task_id, self._spans)

    def moves_alone(self, task_id: int) -> bool:
        """Si la programación puede moverla: ni fijada ni en curso."""
        node = self._nodes[task_id]

        return not node.fixed and node.category != TaskCategory.EN_CURSO

    def stuck(self, task_id: int, spans: dict[int, Span] | None = None) -> Stuck | None:
        """Lo más tarde que debería ser por lo que espera, o None si ya lo cumple."""
        spans = spans or self._spans
        found = [
            (day, _by_start(spans[task_id], link.kind))
            for link in self._incoming.get(task_id, ())
            if (day := self._due(link, spans)) is not None
        ]

        return Stuck(task_id, *max(found)) if found else None

    def span_of(self, task_id: int) -> Span:
        return self._spans[task_id]

    def moves_after(self, task_id: int, span: Span | None = None) -> Moves:
        """Lo que se desplaza porque cambió `task_id` (con `span`, si fuera a esas fechas). Solo
        se posterga, y solo lo que espera por ella."""
        spans = dict(self._spans)

        if span is not None:
            spans[task_id] = span

        moved: dict[int, Span] = {}
        stuck = []

        for each in self._order:
            late = any(
                (link.before == task_id or link.before in moved)
                and self._due(link, spans) is not None
                for link in self._incoming.get(each, ())
            )

            if not late or each == task_id:
                continue

            if self.moves_alone(each):
                spans[each] = moved[each] = self._fitted(each, spans)
            else:
                stuck.append(self.stuck(each, spans))

        return Moves(moved, stuck)

    # --- El término y la holgura ---

    @cached_property
    def _open(self) -> list[int]:
        """Las que cuentan: con término, sin terminar y con fechas propias. Las de una tarea con
        subtareas son las de ellas."""
        return [
            node.id
            for node in self._nodes.values()
            if node.end is not None
            and node.category not in FINISHED_CATEGORIES
            and not node.dates_calculated
        ]

    def end(self, changed: dict[int, Span] | None = None) -> date | None:
        """El último día de lo que queda por hacer, con las fechas de `changed`."""
        spans = self._spans | (changed or {})

        return max((day for each in self._open if (day := spans[each].end)), default=None)

    @cached_property
    def _slacks(self) -> dict[int, int]:
        """Sin recortar: negativa si las fechas de alguna que la sigue ya no se cumplen."""
        last = self.end()
        found = {}
        linked = self._order[::-1]
        counted = set(self._open)

        for each in [*linked, *(counted - set(linked))]:
            if each not in counted:
                continue

            best = self._workdays.between(self._spans[each].end, last)

            for link in self._outgoing.get(each, ()):
                started = self._nodes[each].category == TaskCategory.EN_CURSO
                margin = self._gap(link)

                # Una que ya empezó solo puede atrasar su término.
                if margin is None or link.after not in found or link.kind.from_start and started:
                    continue

                best = min(best, margin + found[link.after])

            found[each] = best

        return found

    def _gap(self, link: Link) -> int | None:
        return gap(
            self._spans[link.before],
            self._spans[link.after],
            link.kind,
            link.wait,
            self._workdays,
        )

    def slack(self, task_id: int) -> int | None:
        """Los días laborales que puede atrasarse sin mover el término del proyecto. None si no
        cuenta: sin término, terminada o con subtareas."""
        found = self._slacks.get(task_id)

        return None if found is None else max(found, 0)

    @cached_property
    def critical_links(self) -> set[int]:
        """Las dependencias por las que pasa la ruta crítica."""
        return {
            link.id
            for links in self._outgoing.values()
            for link in links
            if self.slack(link.before) == 0
            and self.slack(link.after) == 0
            and (margin := self._gap(link)) is not None
            and margin <= 0
        }
