"""Agregar, cambiar y quitar dependencias entre tareas (EVO-25; docs/06, RN-203).

Unen dos tareas de un proyecto, nunca una con subtareas, y nunca forman un círculo. Las fechas las mueve
`scheduling.py`. Nada hace commit.
"""

import re
from collections import defaultdict

from sqlalchemy.orm import aliased, joinedload

from ..cleaning import parse_int
from ..database import closing_time
from ..extensions import db
from ..models import (
    DependencyType,
    EstadoTareaProyecto,
    ProjectEvent,
    Tarea,
    TareaDependencia,
    TaskCategory,
    User,
)
from ..models.dependencia import MAX_WAIT_DAYS, MIN_WAIT_DAYS
from ..models.tarea import MAX_TASK_TITLE_LENGTH
from ..projects.base import ProjectRuleError
from ..projects.history import record_event
from ..search import escape_like
from . import service
from .dependencies import is_current, told

E = ProjectEvent

# Cuántas tareas se sugieren al escribir y cuántas se ofrecen si el texto coincide con varias.
SUGGESTIONS = 300
MATCHES = 10
# «T-106 Aprobar la orden de compra», «T-106» o «106».
_CODE = re.compile(r"t-(\d+)(?:\s.*)?|(\d+)", re.IGNORECASE)
MAX_TEXT = MAX_TASK_TITLE_LENGTH + 25


# --- Elegir la otra tarea --------------------------------------------------------------------


def _linkable(task: Tarea, *columns):
    """Las tareas del proyecto a las que `task` podría esperar. No comprueba los círculos."""
    child = aliased(Tarea)

    return (
        db.select(*columns)
        .join(EstadoTareaProyecto, EstadoTareaProyecto.id == Tarea.estado_id)
        .where(
            Tarea.proyecto_id == task.proyecto_id,
            Tarea.id != task.id,
            EstadoTareaProyecto.categoria != TaskCategory.CANCELADA,
            ~db.exists().where(child.tarea_padre_id == Tarea.id).correlate(Tarea),
            ~db.exists().where(
                is_current(),
                db.or_(
                    (TareaDependencia.predecesora_id == Tarea.id)
                    & (TareaDependencia.sucesora_id == task.id),
                    (TareaDependencia.predecesora_id == task.id)
                    & (TareaDependencia.sucesora_id == Tarea.id),
                ),
            ).correlate(Tarea),
        )
        .order_by(Tarea.fecha_inicio.asc().nulls_last(), Tarea.fecha_fin.asc().nulls_last(), Tarea.id)
    )


def suggestions(task: Tarea) -> list[str]:
    """«T-106 Aprobar la orden de compra», para completar lo que se escribe."""
    rows = db.session.execute(_linkable(task, Tarea.public_id, Tarea.titulo).limit(SUGGESTIONS))

    return [f"T-{number} {title}" for number, title in rows]


def find_tasks(task: Tarea, text: str | None) -> list[Tarea]:
    """Las que corresponden a lo escrito: la de ese código o las que tienen ese texto en el
    título. Si ninguna de estas se puede unir, una de ellas, para que se diga por qué."""
    text = " ".join((text or "").split())[:MAX_TEXT]

    if not text:
        return []

    code = _CODE.fullmatch(text)
    number = parse_int(code.group(1) or code.group(2)) if code else None

    if number is not None:
        found = db.session.scalar(
            db.select(Tarea).where(
                Tarea.public_id == number, Tarea.proyecto_id == task.proyecto_id
            )
        )

        if found is not None:
            return [found]

    has_text = Tarea.titulo.ilike(f"%{escape_like(text)}%", escape="\\")
    linkable = _linkable(task, Tarea).options(joinedload(Tarea.estado)).limit(MATCHES)
    anyone = (
        db.select(Tarea)
        .where(Tarea.proyecto_id == task.proyecto_id)
        .order_by(Tarea.id == task.id, Tarea.id)
        .limit(1)
    )

    return list(db.session.scalars(linkable.where(has_text))) or list(
        db.session.scalars(anyone.where(has_text))
    )


# --- Agregar, cambiar y quitar ---------------------------------------------------------------


def clean_terms(kind: str | None, days: str | None) -> tuple[str, int]:
    """El tipo y los días de espera que llegan del formulario. Sin días, ninguno."""
    if kind not in set(DependencyType):
        raise ProjectRuleError("Elige de la lista cómo se relacionan las tareas.")

    text = (days or "").strip() or "0"
    number = parse_int(text, minimum=MIN_WAIT_DAYS, maximum=MAX_WAIT_DAYS)

    if number is None:
        raise ProjectRuleError(
            f"Los días de espera van de {MIN_WAIT_DAYS} a {MAX_WAIT_DAYS}, sin decimales."
        )

    return DependencyType(kind).value, number


def add_dependency(
    task: Tarea, other: Tarea, kind: str | None, days: str | None, *, actor: User
) -> TareaDependencia:
    """`task` queda esperando a `other`."""
    kind, wait = clean_terms(kind, days)
    service.open_task(task)

    if other.id == task.id:
        raise ProjectRuleError("Una tarea no puede esperarse a sí misma.")

    if other.proyecto_id != task.proyecto_id:
        raise ProjectRuleError(f"{other.codigo} es de otro proyecto.")

    db.session.refresh(other)

    for each in (task, other):
        if each.estado.categoria == TaskCategory.CANCELADA:
            raise ProjectRuleError(f"{each.codigo} está cancelada.")

        if service.has_subtasks(each):
            raise ProjectRuleError(
                f"{each.codigo} tiene subtareas: la dependencia se pone en una de ellas."
            )

    links = _links(task)

    if task.id in links[other.id]:
        raise ProjectRuleError(f"{task.codigo} ya espera a {other.codigo}: cambia esa dependencia.")

    if circle := _path(links, task.id, other.id):
        raise ProjectRuleError(_circle_message([other.id, *circle]))

    dependency = _open(task, other, kind, wait, actor)
    _record(E.DEPENDENCIA_AGREGADA, task, actor, new=told(kind, wait, other))

    return dependency


def update_dependency(
    dependency: TareaDependencia, kind: str | None, days: str | None, *, actor: User
) -> TareaDependencia | None:
    """Cambia el tipo y los días de espera: cierra la que había y abre otra, que devuelve. None si
    no cambió nada."""
    kind, wait = clean_terms(kind, days)
    task, other = _open_again(dependency)

    if (dependency.tipo, dependency.dias_espera) == (kind, wait):
        return None

    old = told(dependency.tipo, dependency.dias_espera, other)
    _close(dependency, actor)
    changed = _open(task, other, kind, wait, actor)
    _record(E.DEPENDENCIA_CAMBIADA, task, actor, old=old, new=told(kind, wait, other))

    return changed


def remove_dependency(dependency: TareaDependencia, *, actor: User) -> None:
    task, other = _open_again(dependency)
    _close(dependency, actor)
    _record(
        E.DEPENDENCIA_QUITADA,
        task,
        actor,
        old=told(dependency.tipo, dependency.dias_espera, other),
    )


def _open_again(dependency: TareaDependencia) -> tuple[Tarea, Tarea]:
    """Bloquea el proyecto y relee la dependencia: alguien pudo cambiarla."""
    task = service.open_task(dependency.sucesora)
    db.session.refresh(dependency)

    if dependency.fecha_fin is not None:
        raise ProjectRuleError("Esa dependencia ya no existe: alguien la cambió o la quitó.")

    return task, dependency.predecesora


def _open(task: Tarea, other: Tarea, kind: str, wait: int, actor: User) -> TareaDependencia:
    dependency = TareaDependencia(
        proyecto_id=task.proyecto_id,
        predecesora_id=other.id,
        sucesora_id=task.id,
        tipo=kind,
        dias_espera=wait,
        agregada_por_usuario_id=actor.id,
    )
    db.session.add(dependency)
    db.session.flush()

    return dependency


def _close(dependency: TareaDependencia, actor: User) -> None:
    dependency.quitada_por_usuario_id = actor.id
    dependency.fecha_fin = closing_time(TareaDependencia.fecha_inicio)
    db.session.flush()


def _record(event: ProjectEvent, task: Tarea, actor: User, *, old=None, new=None) -> None:
    record_event(
        event,
        project=task.proyecto,
        task=task,
        actor=actor,
        old=None if old is None else {"dependencia": old},
        new=None if new is None else {"dependencia": new},
    )


# --- Círculos --------------------------------------------------------------------------------


def _links(task: Tarea) -> dict[int, list[int]]:
    """Las del proyecto: por cada tarea, las que la esperan."""
    found = defaultdict(list)

    for before, after in db.session.execute(
        db.select(TareaDependencia.predecesora_id, TareaDependencia.sucesora_id).where(
            TareaDependencia.proyecto_id == task.proyecto_id, is_current()
        )
    ):
        found[before].append(after)

    return found


def _path(links: dict[int, list[int]], start: int, goal: int) -> list[int] | None:
    """El camino más corto de una tarea a otra por las que se esperan, o None si no lo hay."""
    came_from = {start: None}
    pending = [start]

    for current in pending:
        if current == goal:
            path = []

            while current is not None:
                path.append(current)
                current = came_from[current]

            return path[::-1]

        for following in links.get(current, ()):
            if following not in came_from:
                came_from[following] = current
                pending.append(following)

    return None


def _circle_message(ids: list[int]) -> str:
    numbers = dict(
        db.session.execute(db.select(Tarea.id, Tarea.public_id).where(Tarea.id.in_(ids))).all()
    )
    path = " → ".join(f"T-{numbers[task_id]}" for task_id in ids)

    return f"Las tareas quedarían esperándose en círculo: {path}."
