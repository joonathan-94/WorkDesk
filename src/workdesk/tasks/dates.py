"""Las fechas de una tarea con subtareas (docs/06, RN-202).

Van del primer inicio al último término de las suyas y, a diferencia del avance, sí se guardan: los
filtros, el orden y los avisos ya las leen en la base. Por eso cada cambio en una subtarea llama a
`update_containers` en la misma transacción, con el proyecto bloqueado. Nada hace commit.
"""

from collections.abc import Iterable
from datetime import date

from ..extensions import db
from ..models import EstadoTareaProyecto, ProjectEvent, Tarea, TaskCategory
from ..projects.history import record_event

Dates = tuple[date | None, date | None]

BLOCKER = "Las fechas de una tarea con subtareas se calculan con las de ellas."


def span(dates: Iterable[Dates]) -> Dates:
    """Del primero al último de esos días. Sin ningún inicio no hay inicio, y sin ningún término
    no hay término."""
    dates = list(dates)
    days = [day for pair in dates for day in pair if day is not None]
    has_start = any(start is not None for start, _end in dates)
    has_end = any(end is not None for _start, end in dates)

    return (min(days) if has_start else None, max(days) if has_end else None)


def _dated_subtasks(*columns):
    """Las subtareas que cuentan: con alguna fecha y sin cancelar."""
    return (
        db.select(*columns)
        .join(EstadoTareaProyecto, EstadoTareaProyecto.id == Tarea.estado_id)
        .where(
            EstadoTareaProyecto.categoria != TaskCategory.CANCELADA,
            db.or_(Tarea.fecha_inicio.is_not(None), Tarea.fecha_fin.is_not(None)),
        )
    )


def with_calculated_dates(task_ids: Iterable[int]) -> set[int]:
    """Cuáles de esas tareas toman sus fechas de sus subtareas."""
    return set(
        db.session.scalars(
            _dated_subtasks(Tarea.tarea_padre_id)
            .where(Tarea.tarea_padre_id.in_(list(task_ids)))
            .distinct()
        )
    )


def has_calculated_dates(task: Tarea) -> bool:
    return task.id in with_calculated_dates([task.id])


def update_containers(task: Tarea, before: Dates, *, actor) -> None:
    """Recalcula las fechas de las tareas que contienen a `task`, que tenía las de `before`.

    No sube la versión de ninguna: nadie las escribe a mano, así que no hay nada que pisar. Solo
    si reemplaza unas que alguien había escrito queda en el historial.
    """
    while task.tarea_padre_id is not None:
        parent = db.session.get(Tarea, task.tarea_padre_id)
        rows = db.session.execute(
            _dated_subtasks(Tarea.id, Tarea.fecha_inicio, Tarea.fecha_fin).where(
                Tarea.tarea_padre_id == parent.id
            )
        ).all()
        old = (parent.fecha_inicio, parent.fecha_fin)
        new = span((start, end) for _id, start, end in rows)

        if not rows or old == new:
            return

        if [row.id for row in rows] == [task.id] and old not in ((None, None), before):
            record_event(
                ProjectEvent.TAREA_MODIFICADA,
                project=parent.proyecto,
                task=parent,
                actor=actor,
                old=_shown(old),
                new=_shown(new),
            )

        parent.fecha_inicio, parent.fecha_fin = new
        db.session.flush()
        task, before = parent, old


def update_all_containers(tasks: Iterable[Tarea]) -> None:
    """Recalcula las fechas de las que contienen a `tasks`, que solo cambiaron de día. De dentro
    hacia fuera, con una lectura por nivel: pueden ser cientos."""
    parent_ids = {task.tarea_padre_id for task in tasks} - {None}

    while parent_ids:
        inside: dict[int, list[Dates]] = {}

        for parent_id, *dates in db.session.execute(
            _dated_subtasks(Tarea.tarea_padre_id, Tarea.fecha_inicio, Tarea.fecha_fin).where(
                Tarea.tarea_padre_id.in_(parent_ids)
            )
        ):
            inside.setdefault(parent_id, []).append(tuple(dates))

        parents = db.session.scalars(db.select(Tarea).where(Tarea.id.in_(inside))).all()

        for parent in parents:
            parent.fecha_inicio, parent.fecha_fin = span(inside[parent.id])

        db.session.flush()
        parent_ids = {parent.tarea_padre_id for parent in parents} - {None}


def _shown(dates: Dates) -> dict:
    return {
        name: None if day is None else day.isoformat()
        for name, day in zip(("fecha_inicio", "fecha_fin"), dates, strict=True)
    }
