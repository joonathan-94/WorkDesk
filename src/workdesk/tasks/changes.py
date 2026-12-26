"""Cambiar un solo dato de una tarea y deshacerlo (docs/06, RN-198).

Las vistas de un proyecto y la página de la tarea cambian un dato sin pasar por el formulario
completo. Las reglas son las de `service.py`: aquí solo se arma el cambio y se recuerda lo que
había antes. Deshacer es otro cambio, con su propio evento en el historial; si la tarea cambió
después, ya no se puede. Nada hace commit.
"""

from dataclasses import dataclass
from datetime import date

from ..models import Tarea, User
from ..projects.base import ProjectRuleError
from . import service
from .custom import custom_field, raw_custom
from .dependencies import get_dependency
from .dependency_changes import remove_dependency, update_dependency
from .scheduling import undo_shifts
from .validation import current_raw

FIELDS = {
    "title": "Título",
    "status": "Estado",
    "assignees": "Responsables",
    "dates": "Fechas",
    "priority": "Prioridad",
    "progress": "Avance",
    "labels": "Etiquetas",
    "type": "Tipo",
    "estimate": "Estimación",
}


# Lo que se deshace cuando lo que movió otras tareas fue una dependencia.
DEPENDENCY = "dependencia"


@dataclass(frozen=True)
class Change:
    # Lo necesario para deshacerlo, listo para guardarse en la sesión. None: nada cambió.
    undo: dict | None
    warning: str | None = None

    def __bool__(self) -> bool:
        return self.undo is not None


def change_field(
    task: Tarea,
    field: str,
    values: dict,
    *,
    actor: User,
    version: int | None,
    notify: bool = True,
) -> Change:
    """Cambia `field`, uno de `FIELDS` o la clave de un campo personalizado, por lo que traen
    `values`.

    La versión se exige solo en lo que se escribe sobre un valor anterior; mover una tarea o
    informar su avance vale igual aunque otra persona haya cambiado, por ejemplo, su título.
    Sin `notify`, avisa quien llama (`bulk.py`).
    """
    service.open_task(task)
    before = _current(task, field)
    warning = None
    changed = True

    if field == "status":
        # Elegir el que ya tiene no es un error: no hay nada que cambiar.
        changed = values["valor"] != task.estado_id

        if changed:
            warning = service.change_state(task, values["valor"], actor=actor, notify=notify)
    elif field == "progress":
        changed = service.set_progress(task, values["valor"], actor=actor)
    else:
        changed = _update(task, values, actor, version, notify=notify)

    if not changed:
        return Change(None)

    return Change(
        {"tarea": task.public_id, "version": task.version, "campo": field, "antes": before},
        warning,
    )


def undo_change(task: Tarea, undo: dict, *, actor: User) -> None:
    """Vuelve a poner lo que había antes de `undo`, también en las tareas que se movieron con
    ella."""
    service.open_task(task)

    if task.version != undo["version"]:
        raise ProjectRuleError("La tarea cambió después: ese cambio ya no se puede deshacer.")

    field, before = undo["campo"], undo["antes"]

    if undo.get("movidas"):
        undo_shifts(task.proyecto, undo["movidas"], actor=actor)

    if field == DEPENDENCY:
        _undo_dependency(task, before, actor)
    elif field == "status":
        service.change_state(task, before["valor"], actor=actor)
        # Las fechas reales son las de antes: la tarea no se empezó ni se terminó otra vez.
        task.fecha_inicio_real = _day(before["inicio_real"])
        task.fecha_fin_real = _day(before["fin_real"])

        # Terminarla le quitó la marca de bloqueo.
        if before["bloqueo"] and not task.bloqueada:
            service.block_task(task, before["bloqueo"], actor=actor)
    elif field == "progress":
        service.set_progress(task, before["valor"], actor=actor)
    else:
        _update(task, before, actor, task.version)


def _undo_dependency(task: Tarea, before: dict, actor: User) -> None:
    dependency = get_dependency(task, before["id"])

    if dependency is None:
        raise ProjectRuleError("La dependencia cambió después: ya no se puede deshacer.")

    if "tipo" in before:
        update_dependency(dependency, before["tipo"], str(before["dias"]), actor=actor)
    else:
        remove_dependency(dependency, actor=actor)


def _update(
    task: Tarea, values: dict, actor: User, version: int | None, *, notify: bool = True
) -> bool:
    raw = current_raw(task)

    if "fecha_fin" in values and (blocker := service.dates_blocker(task)):
        raise ProjectRuleError(blocker)

    return service.update_task(
        task,
        {name: values.get(name, text) for name, text in raw.items()},
        actor=actor,
        assignee_ids=values.get("responsables", _assignee_ids(task)),
        expected_version=version,
        label_ids=values.get("etiquetas"),
        custom=values,
        notify=notify,
    )


def _current(task: Tarea, field: str) -> dict:
    """Lo que la tarea tiene ahora en `field`, con las mismas claves que recibe un cambio."""
    if field == "status":
        return {
            "valor": task.estado_id,
            "bloqueo": task.motivo_bloqueo,
            "inicio_real": _text(task.fecha_inicio_real),
            "fin_real": _text(task.fecha_fin_real),
        }

    if field == "progress":
        return {"valor": task.avance}

    if field == "assignees":
        return {"responsables": _assignee_ids(task)}

    if field == "labels":
        return {"etiquetas": [label.id for label in task.etiquetas]}

    custom = custom_field(task.proyecto, field)

    if custom is not None:
        return {field: raw_custom(task, custom)}

    raw = current_raw(task)
    names = {
        "title": ("titulo",),
        "dates": ("fecha_inicio", "fecha_fin", "fecha_fija"),
        "priority": ("prioridad_id",),
        "type": ("tipo_id",),
        "estimate": ("estimacion",),
    }[field]

    return {name: raw[name] for name in names}


def _assignee_ids(task: Tarea) -> list[int]:
    return [assignment.usuario_id for assignment in task.responsables_vigentes]


def _text(value: date | None) -> str | None:
    return None if value is None else value.isoformat()


def _day(text: str | None) -> date | None:
    return None if text is None else date.fromisoformat(text)
