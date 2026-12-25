"""El avance de las tareas y de los proyectos (docs/06, RN-194).

No se guarda: se calcula con una sola lectura de las tareas y así no puede quedar desfasado.

- Una tarea sin subtareas vale lo que informó quien la hace; *Hecha* vale 100 %.
- Una tarea con subtareas, y el proyecto, son el promedio de lo que contienen en el nivel
  siguiente. Cada elemento pesa según su duración prevista en días laborales; sin las dos fechas,
  un día.
- Las canceladas y los hitos no cuentan.
"""

from collections.abc import Iterable
from dataclasses import dataclass, field
from datetime import date, timedelta

from ..extensions import db
from ..models import EstadoTareaProyecto, Tarea, TaskCategory, TipoTarea
from ..models.tarea import FINISHED_CATEGORIES
from ..models.tipo_tarea import MILESTONE_CODE
from ..sla.work_calendar import resolve_work_calendar


@dataclass(slots=True)
class TaskNode:
    """Lo que el avance necesita de una tarea."""

    id: int
    parent_id: int | None
    category: str
    milestone: bool
    reported: int
    start: date | None
    end: date | None
    children: list["TaskNode"] = field(default_factory=list)

    @property
    def finished(self) -> bool:
        return self.category in FINISHED_CATEGORIES

    @property
    def counts(self) -> bool:
        return self.category != TaskCategory.CANCELADA and not self.milestone


class ProjectProgress:
    """El árbol de tareas de un proyecto, con su avance."""

    def __init__(self, nodes: Iterable[TaskNode], workdays) -> None:
        self._nodes = {node.id: node for node in nodes}
        self._workdays = workdays
        self._cache: dict[int, float] = {}
        self._roots = []

        for node in self._nodes.values():
            parent = self._nodes.get(node.parent_id)
            (self._roots if parent is None else parent.children).append(node)

    @property
    def percent(self) -> int:
        return _rounded(self._average(self._roots))

    def percent_of(self, task_id: int) -> int:
        return _rounded(self._of(self._nodes[task_id]))

    def has_children(self, task_id: int) -> bool:
        return bool(self._nodes[task_id].children)

    @property
    def done(self) -> int:
        return sum(node.category == TaskCategory.HECHA for node in self._leaves())

    @property
    def total(self) -> int:
        """Las tareas que hay que hacer: las que no tienen subtareas y no se cancelaron."""
        return len(self._leaves())

    @property
    def unfinished(self) -> int:
        return sum(not node.finished for node in self._nodes.values())

    def _leaves(self) -> list[TaskNode]:
        return [
            node
            for node in self._nodes.values()
            if not node.children and node.category != TaskCategory.CANCELADA
        ]

    def _of(self, node: TaskNode) -> float:
        if node.id not in self._cache:
            if node.category == TaskCategory.HECHA:
                value = 100.0
            elif node.children:
                value = self._average(node.children)
            else:
                value = float(node.reported)

            self._cache[node.id] = value

        return self._cache[node.id]

    def _average(self, nodes: list[TaskNode]) -> float:
        weighted = [(self._weight(node), self._of(node)) for node in nodes if node.counts]
        total = sum(weight for weight, _value in weighted)

        return sum(weight * value for weight, value in weighted) / total if total else 0.0

    def _weight(self, node: TaskNode) -> int:
        if node.start is None or node.end is None:
            return 1

        return max(self._workdays(node.start, node.end), 1)


def _rounded(value: float) -> int:
    """Sin decimales. 99,6 % todavía no es 100 %: ese número se guarda para lo terminado."""
    return 100 if value >= 100 else min(round(value), 99)


def workday_counter():
    """Una función que cuenta los días laborales entre dos fechas, las dos incluidas."""
    known: dict[tuple[date, date], int] = {}
    clock = None

    def count(start: date, end: date) -> int:
        nonlocal clock

        if (start, end) not in known:
            # Sin tareas con sus dos fechas no hace falta leer el calendario.
            clock = clock or resolve_work_calendar().clock
            known[start, end] = sum(
                clock.is_workday(start + timedelta(days=offset))
                for offset in range((end - start).days + 1)
            )

        return known[start, end]

    return count


def progress_of(projects) -> dict[int, ProjectProgress]:
    """El avance de cada proyecto, por id, con una sola consulta para todos."""
    nodes: dict[int, list[TaskNode]] = {project.id: [] for project in projects}
    rows = db.session.execute(
        db.select(
            Tarea.proyecto_id,
            Tarea.id,
            Tarea.tarea_padre_id,
            EstadoTareaProyecto.categoria,
            TipoTarea.codigo,
            Tarea.avance,
            Tarea.fecha_inicio,
            Tarea.fecha_fin,
        )
        .join(EstadoTareaProyecto, EstadoTareaProyecto.id == Tarea.estado_id)
        .outerjoin(TipoTarea, TipoTarea.id == Tarea.tipo_id)
        .where(Tarea.proyecto_id.in_(nodes))
        .order_by(Tarea.nivel, Tarea.posicion, Tarea.id)
    )

    for project_id, task_id, parent_id, category, kind, reported, start, end in rows:
        nodes[project_id].append(
            TaskNode(
                task_id, parent_id, category, kind == MILESTONE_CODE, reported, start, end
            )
        )

    workdays = workday_counter()

    return {project_id: ProjectProgress(found, workdays) for project_id, found in nodes.items()}


def project_progress(project) -> ProjectProgress:
    return progress_of([project])[project.id]
