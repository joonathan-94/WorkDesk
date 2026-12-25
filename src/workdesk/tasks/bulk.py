"""Cambiar un mismo dato de varias tareas a la vez (docs/06, RN-200).

Cada tarea pasa por las mismas reglas que si se cambiara sola (`changes.py`), con su permiso y su
versión. La que no se puede cambiar queda como estaba y no detiene a las demás: `BulkResult` dice
cuál fue y por qué. Nada hace commit.
"""

from collections.abc import Iterable
from dataclasses import dataclass, field

from ..extensions import db
from ..models import Proyecto, Tarea, User
from ..models.tarea import FINISHED_CATEGORIES
from ..notifications.events import notify_tasks_assigned, notify_tasks_state
from ..projects.base import ProjectRuleError
from ..projects.states import active_states
from ..security import can_edit_task
from . import service
from .changes import Change, change_field
from .queries import followed_by_person

MAX_TASKS = 100
BULK_FIELDS = ("status", "assignees", "priority", "labels")

# Qué se hace con las personas o las etiquetas elegidas.
ADD, REMOVE, REPLACE = "agregar", "quitar", "reemplazar"
_LISTS = {"assignees": "responsables", "labels": "etiquetas"}


@dataclass
class BulkResult:
    changed: list[Tarea] = field(default_factory=list)
    # Las que ya estaban así.
    unchanged: list[Tarea] = field(default_factory=list)
    # Los códigos de las que no se pudieron cambiar, por su motivo.
    skipped: dict[str, list[str]] = field(default_factory=dict)
    warning: str | None = None


def change_tasks(
    project: Proyecto,
    versions: dict[int, int | None],
    name: str,
    value,
    *,
    actor: User,
    mode: str = REPLACE,
) -> BulkResult:
    """Cambia `name`, uno de `BULK_FIELDS`, en las tareas de `versions`: el número de cada una y
    la versión que la persona tenía a la vista.

    `value` es el id de un estado, el texto del id de una prioridad o una lista de ids; con esta,
    `mode` dice si se agregan, se quitan o reemplazan a los que hay.
    """
    _check_request(versions, name, value, mode)
    service.open_project(project)
    result = BulkResult()
    assigned: dict[User, list[Tarea]] = {}
    tasks = db.session.scalars(
        db.select(Tarea).where(Tarea.proyecto_id == project.id, Tarea.public_id.in_(versions))
    ).all()

    for number in sorted(versions.keys() - {task.public_id for task in tasks}):
        result.skipped.setdefault("No está en este proyecto", []).append(f"T-{number}")

    for task in _in_order(project, tasks, name, value):
        before = {assignment.usuario_id for assignment in task.responsables_vigentes}

        try:
            with db.session.begin_nested():
                change = _change_one(task, name, value, mode, actor, versions[task.public_id])
        except ProjectRuleError as error:
            result.skipped.setdefault(_reason(error), []).append(task.codigo)
            continue

        (result.unchanged if change.undo is None else result.changed).append(task)
        result.warning = change.warning or result.warning

        for assignment in task.responsables_vigentes:
            if assignment.usuario_id not in before:
                assigned.setdefault(assignment.usuario, []).append(task)

    if name == "status" and result.changed:
        notify_tasks_state(followed_by_person(result.changed), actor)

    for person, own in assigned.items():
        notify_tasks_assigned(own, actor, person)

    return result


def _check_request(versions: dict, name: str, value, mode: str) -> None:
    if not versions:
        raise ProjectRuleError("Marca primero las tareas que quieres cambiar.")

    if len(versions) > MAX_TASKS:
        raise ProjectRuleError(f"Se pueden cambiar hasta {MAX_TASKS} tareas a la vez.")

    if name in _LISTS and mode != REPLACE and not value:
        raise ProjectRuleError(
            "Elige al menos una persona." if name == "assignees" else "Elige al menos una etiqueta."
        )


def _change_one(task: Tarea, name: str, value, mode: str, actor: User, version: int | None) -> Change:
    if not can_edit_task(actor, task):
        raise ProjectRuleError("No la puedes cambiar.")

    return change_field(
        task, name, _values(task, name, value, mode), actor=actor, version=version, notify=False
    )


def _reason(error: ProjectRuleError) -> str:
    if isinstance(error, service.TaskConflictError):
        return "Otra persona la cambió mientras tanto"

    return str(error).rstrip(".")


def _in_order(project: Proyecto, tasks: Iterable[Tarea], name: str, value) -> list[Tarea]:
    """Una tarea no se termina antes que las de dentro ni se reabre antes que la que la contiene:
    si van juntas, primero la que hace posible a la otra."""
    finishing = name == "status" and any(
        state.id == value and state.categoria in FINISHED_CATEGORIES
        for state in active_states(project)
    )

    return sorted(tasks, key=lambda t: (-t.nivel if finishing else t.nivel, t.public_id))


def _values(task: Tarea, name: str, value, mode: str) -> dict:
    """Lo que recibe `change_field` para esa tarea."""
    if name == "status":
        return {"valor": value}

    if name == "priority":
        return {"prioridad_id": value}

    current = (
        [assignment.usuario_id for assignment in task.responsables_vigentes]
        if name == "assignees"
        else [label.id for label in task.etiquetas]
    )
    chosen = {
        ADD: [*current, *(item for item in value if item not in current)],
        REMOVE: [item for item in current if item not in value],
        REPLACE: value,
    }[mode]

    return {_LISTS[name]: chosen}
