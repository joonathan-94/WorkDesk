"""El Gantt de un proyecto (EVO-26; docs/06, RN-206).

Son las filas de la Lista con sus días laborales y lo que espera cada una. La página las escribe en
una tabla, que es lo que se ve sin JavaScript, y `projects/gantt.js` dibuja las barras y las flechas
leyendo esa misma tabla: no hay una segunda fuente de datos.
"""

from collections import defaultdict
from dataclasses import dataclass
from datetime import date

from ..models import Proyecto, Tarea, User
from .dependencies import WaitRow, waits_of
from .scheduling import load_schedule
from .views import ListRow, TaskFilters, TaskList, task_list
from .workdays import Workdays


@dataclass(frozen=True)
class GanttRow:
    item: ListRow
    # Los días en que se dibuja: con una sola fecha, ese día. None si no tiene ninguna.
    start: date | None
    end: date | None
    # Cuántos días laborales dura. None en un hito y si le falta una fecha.
    days: int | None
    late: bool
    waits: list[WaitRow]
    # Los días laborales que puede atrasarse sin mover el término del proyecto. None si no cuenta.
    slack: int | None

    @property
    def task(self) -> Tarea:
        return self.item.task

    @property
    def fixed(self) -> bool:
        """Con subtareas sus fechas se calculan: no hay nada que fijar."""
        return self.task.fecha_fija and not self.item.has_children

    @property
    def one_date(self) -> bool:
        """Si falta su inicio o su término: se dibuja distinto, porque no se sabe cuánto dura."""
        return not self.task.es_hito and self.start is not None and self.days is None


@dataclass(frozen=True)
class GanttChart:
    tasks: TaskList
    rows: list[GanttRow]
    # Para sombrear los días que no se trabajan. El lunes es 0.
    weekdays: list[int]
    holidays: list[date]
    # Las dependencias por las que pasa la ruta crítica, el término del proyecto y cuántas de las
    # tareas que se ven no pueden atrasarse.
    critical_links: set[int]
    end: date | None

    @property
    def critical_count(self) -> int:
        return sum(row.slack == 0 for row in self.rows)

    @property
    def dated(self) -> bool:
        return any(row.start for row in self.rows)


def load_gantt(
    project: Proyecto, filters: TaskFilters, *, user: User, today: date, editable: bool
) -> GanttChart:
    workdays = Workdays()
    tasks = task_list(
        project, filters, user=user, today=today, editable=editable, workdays=workdays
    )
    waits = defaultdict(list)

    for wait in waits_of([row.task.id for row in tasks.rows], workdays):
        waits[wait.dependency.sucesora_id].append(wait)

    schedule = load_schedule(project, workdays, tasks.progress)

    return GanttChart(
        tasks,
        [
            _row(row, waits[row.task.id], schedule.slack(row.task.id), workdays, today)
            for row in tasks.rows
        ],
        workdays.weekdays,
        workdays.holidays,
        schedule.critical_links,
        schedule.end(),
    )


def _row(
    item: ListRow, waits: list[WaitRow], slack: int | None, workdays: Workdays, today: date
) -> GanttRow:
    task = item.task
    start, end = task.fecha_inicio, task.fecha_fin
    whole = start is not None and end is not None and not task.es_hito

    return GanttRow(
        item,
        # Un hito es el final de su día.
        start=end if task.es_hito else start or end,
        end=end or start,
        days=workdays.length(start, end) if whole else None,
        late=end is not None and end < today and not task.terminada,
        waits=waits,
        slack=slack,
    )
