"""Qué tarea espera a cuál (EVO-25; docs/06, RN-203).

Aquí se leen y se dice cuándo una no se cumple: WorkDesk avisa, pero no impide. Agregarlas,
cambiarlas y quitarlas está en `dependency_changes.py`.
"""

from dataclasses import dataclass
from datetime import date

from sqlalchemy.orm import joinedload

from ..extensions import db
from ..models import DependencyType, Tarea, TareaDependencia, TaskCategory
from .workdays import ONE_DAY, Workdays

T = DependencyType

# Cómo se nombra cada tipo desde la tarea que espera, y desde la que va antes.
PHRASES = {
    T.FIN_INICIO: ("Empieza cuando termina", "Empieza cuando esta termina"),
    T.INICIO_INICIO: ("Empieza junto con", "Empieza junto con esta"),
    T.FIN_FIN: ("Termina junto con", "Termina junto con esta"),
    T.INICIO_FIN: ("Termina cuando empieza", "Termina cuando esta empieza"),
}
CHOICES = [(kind.value, phrase.lower()) for kind, (phrase, _other) in PHRASES.items()]


# --- Leer ------------------------------------------------------------------------------------


@dataclass(frozen=True)
class DependencyRow:
    dependency: TareaDependencia
    # La tarea del otro lado.
    other: Tarea
    phrase: str
    problem: str | None


def is_current():
    return TareaDependencia.fecha_fin.is_(None)


def _touching(task: Tarea):
    return db.or_(
        TareaDependencia.predecesora_id == task.id, TareaDependencia.sucesora_id == task.id
    )


def _load(*conditions) -> list[TareaDependencia]:
    return list(
        db.session.scalars(
            db.select(TareaDependencia)
            .where(is_current(), *conditions)
            .options(
                *(
                    joinedload(side).options(joinedload(Tarea.estado), joinedload(Tarea.tipo))
                    for side in (TareaDependencia.predecesora, TareaDependencia.sucesora)
                )
            )
            .order_by(TareaDependencia.id)
        )
    )


def list_dependencies(
    task: Tarea, workdays: Workdays
) -> tuple[list[DependencyRow], list[DependencyRow]]:
    """Lo que tiene que pasar antes de `task` y lo que espera por ella."""
    before, after = [], []

    for item in _load(_touching(task)):
        waits = item.sucesora_id == task.id
        phrase = PHRASES[T(item.tipo)][0 if waits else 1] + wait_text(item.dias_espera)
        (before if waits else after).append(
            DependencyRow(
                item,
                item.predecesora if waits else item.sucesora,
                phrase,
                problem_of(item, workdays),
            )
        )

    return before, after


@dataclass(frozen=True)
class WaitRow:
    """Lo que espera una tarea, dicho entero: «Empieza cuando termina T-12 Pedir…»."""

    dependency: TareaDependencia
    text: str
    problem: str | None


def waits_of(task_ids: list[int], workdays: Workdays) -> list[WaitRow]:
    """Lo que esperan esas tareas, con una sola consulta."""
    if not task_ids:
        return []

    return [
        WaitRow(
            item,
            told(item.tipo, item.dias_espera, item.predecesora),
            problem_of(item, workdays),
        )
        for item in _load(TareaDependencia.sucesora_id.in_(task_ids))
    ]


def has_dependencies(task: Tarea) -> bool:
    return db.session.scalar(db.select(db.exists().where(is_current(), _touching(task))))


def get_dependency(task: Tarea, dependency_id: int) -> TareaDependencia | None:
    """Una vigente en la que participa esa tarea."""
    return next(iter(_load(TareaDependencia.id == dependency_id, _touching(task))), None)


def wait_text(days: int) -> str:
    if days == 0:
        return ""

    unit = "día" if abs(days) == 1 else "días"

    return f", {abs(days)} {unit} {'después' if days > 0 else 'antes'}"


def told(kind: str, days: int, other: Tarea) -> str:
    return f"{PHRASES[T(kind)][0]} {other.codigo} {other.titulo}{wait_text(days)}"


# --- Cuándo no se cumple ---------------------------------------------------------------------


def _started(task: Tarea) -> bool:
    return task.estado.categoria in (TaskCategory.EN_CURSO, TaskCategory.HECHA)


def _happened(dependency: TareaDependencia) -> bool:
    """Si ya pasó lo que la dependencia condiciona: que la tarea que espera empiece o termine."""
    after = dependency.sucesora

    if T(dependency.tipo).to_start:
        return _started(after)

    return after.estado.categoria == TaskCategory.HECHA


def order_problem(dependency: TareaDependencia) -> str | None:
    """Lo que ya pasó en otro orden. Una tarea cancelada no detiene a nadie."""
    kind = T(dependency.tipo)
    before, after = dependency.predecesora, dependency.sucesora

    if not _happened(dependency) or before.terminada or (kind.from_start and _started(before)):
        return None

    return (
        f"{after.codigo} ya {'empezó' if kind.to_start else 'terminó'} y {before.codigo} todavía "
        f"no {'empieza' if kind.from_start else 'termina'}."
    )


def problem_of(dependency: TareaDependencia, workdays: Workdays) -> str | None:
    """Por qué no se cumple, por lo que ya pasó o por las fechas previstas. None si se cumple o si
    faltan fechas para saberlo."""
    if _happened(dependency):
        return order_problem(dependency)

    kind = T(dependency.tipo)
    before, after = dependency.predecesora, dependency.sucesora

    if before.terminada or after.terminada:
        return None

    # Un hito es el final de su día.
    by_start = kind.to_start and not after.es_hito
    planned = after.fecha_inicio if by_start else after.fecha_fin
    reference = _reference(before, kind, after.es_hito)

    if reference is None or planned is None:
        return None

    moment = planned if by_start else planned + ONE_DAY

    if workdays.between(reference, moment) >= dependency.dias_espera:
        return None

    earliest = workdays.moved(reference, dependency.dias_espera)
    day = workdays.starting(earliest) if by_start else workdays.ending(earliest)
    verb = "Es" if after.es_hito else "Empieza" if by_start else "Termina"

    return f"{verb} el {_day(planned)} y debería ser el {_day(day)} o después."


def _reference(before: Tarea, kind: DependencyType, to_milestone: bool) -> date | None:
    """El momento de la tarea que va antes desde el que se cuenta. Entre un hito y el inicio de
    otra tarea lo que importa es que caigan el mismo día."""
    if not kind.from_start:
        return None if before.fecha_fin is None else before.fecha_fin + ONE_DAY

    day = before.fecha_fin if before.es_hito else before.fecha_inicio

    return None if day is None else day + ONE_DAY if to_milestone else day


def _day(value: date) -> str:
    return value.strftime("%d-%m-%Y")


def order_warning(task: Tarea) -> str | None:
    """Lo que hay que saber al empezar o terminar `task` antes que las tareas que espera."""
    found = _load(TareaDependencia.sucesora_id == task.id)
    problems = [problem for item in found if (problem := order_problem(item))]

    return " ".join(problems) or None
