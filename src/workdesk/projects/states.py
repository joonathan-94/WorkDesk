"""Los estados de tarea de cada proyecto (docs/06, RN-193).

Cada proyecto pone nombre, tono y orden a sus estados; la categoría es fija desde que se crean,
porque de ella salen el avance y los avisos. Un estado no se borra: se desactiva.
"""

from sqlalchemy.exc import IntegrityError

from ..audit import AuditAction
from ..cleaning import single_line
from ..extensions import db
from ..models import EstadoTareaProyecto, ProjectMethod, Proyecto, TaskCategory
from ..models.proyecto import (
    MAX_TASK_STATE_NAME_LENGTH,
    MAX_WORK_LIMIT,
    TASK_CATEGORY_LABELS,
)
from ..models.tone import STATE_TONES, Tone
from ..tasks.upkeep import move_tasks, tasks_per_state
from .base import (
    ProjectDataError,
    ProjectRuleError,
    audit_project,
    lock_project,
    require_editable,
)

# Sin uno de estos no se podría crear, terminar o cancelar una tarea.
REQUIRED_CATEGORIES = (TaskCategory.POR_HACER, TaskCategory.HECHA, TaskCategory.CANCELADA)

_TODO = ("Por hacer", TaskCategory.POR_HACER, Tone.PURPLE, None)
_DOING = ("En curso", TaskCategory.EN_CURSO, Tone.BLUE, None)
_DONE = ("Hecha", TaskCategory.HECHA, Tone.GREEN, None)
_CANCELLED = ("Cancelada", TaskCategory.CANCELADA, Tone.GRAY, None)

# Los estados de partida de cada metodología: nombre, categoría, tono y límite.
DEFAULT_STATES = {
    ProjectMethod.CLASICO: (
        ("Pendiente", TaskCategory.SIN_EMPEZAR, Tone.SLATE, None),
        _TODO,
        _DOING,
        ("En revisión", TaskCategory.EN_CURSO, Tone.AMBER, None),
        _DONE,
        _CANCELLED,
    ),
    ProjectMethod.KANBAN: (
        ("Ideas", TaskCategory.SIN_EMPEZAR, Tone.SLATE, None),
        _TODO,
        ("En curso", TaskCategory.EN_CURSO, Tone.BLUE, 3),
        _DONE,
        _CANCELLED,
    ),
    ProjectMethod.SCRUM: (
        ("Por planificar", TaskCategory.SIN_EMPEZAR, Tone.SLATE, None),
        _TODO,
        _DOING,
        ("En pruebas", TaskCategory.EN_CURSO, Tone.AMBER, None),
        _DONE,
        _CANCELLED,
    ),
    ProjectMethod.PERSONAL: (_TODO, _DOING, _DONE, _CANCELLED),
}


def add_default_states(project: Proyecto) -> None:
    db.session.add_all(
        EstadoTareaProyecto(
            proyecto_id=project.id,
            nombre=name,
            categoria=category.value,
            tono=tone.value,
            limite_en_curso=limit,
            orden=order,
        )
        for order, (name, category, tone, limit) in enumerate(
            DEFAULT_STATES[ProjectMethod(project.metodologia)], start=1
        )
    )


def active_states(project: Proyecto) -> list[EstadoTareaProyecto]:
    return [state for state in project.estados_tarea if state.activo]


def replacement_states(
    project: Proyecto, state: EstadoTareaProyecto
) -> list[EstadoTareaProyecto]:
    """Los otros estados en uso de su categoría: a uno de ellos pasan sus tareas."""
    return [
        s for s in active_states(project) if s.id != state.id and s.categoria == state.categoria
    ]


def deactivation_blocker(
    project: Proyecto, state: EstadoTareaProyecto, *, tasks: int
) -> str | None:
    """Por qué el estado, que tiene `tasks` tareas, no se puede desactivar, o None si se puede."""
    if replacement_states(project, state):
        return None

    if state.categoria in REQUIRED_CATEGORIES:
        return f"Debe quedar al menos un estado de la categoría «{state.categoria_nombre}»."

    if tasks:
        return (
            f"Tiene tareas y es el único de la categoría «{state.categoria_nombre}»: crea otro "
            "antes, para que pasen a él."
        )

    return None


def add_state(project: Proyecto, raw: dict, *, actor) -> EstadoTareaProyecto:
    category = raw.get("categoria")

    if category not in TASK_CATEGORY_LABELS:
        raise ProjectDataError({"categoria": "Elige una categoría de la lista."})

    values = _clean(raw, category)
    _lock_editable(project)
    state = EstadoTareaProyecto(
        proyecto_id=project.id, categoria=category, orden=0, activo=True, **values
    )

    with db.session.begin_nested():
        db.session.add(state)
        _flush_name()

    _place_after_category(project, state)
    _audit(project, actor, new={"creado": state.nombre, "categoria": state.categoria_nombre})

    return state


def update_state(project: Proyecto, state: EstadoTareaProyecto, raw: dict, *, actor) -> bool:
    """Cambia nombre, tono y límite. `False`, sin auditar, si nada cambió."""
    values = _clean(raw, state.categoria)
    _lock_editable(project, state)
    changed = {field: v for field, v in values.items() if getattr(state, field) != v}

    if not changed:
        return False

    old = {field: getattr(state, field) for field in changed}

    with db.session.begin_nested():
        for field, value in changed.items():
            setattr(state, field, value)

        _flush_name()

    _audit(project, actor, old={"estado": old.get("nombre", state.nombre), **old}, new=changed)

    return True


def move_state(project: Proyecto, state: EstadoTareaProyecto, *, up: bool, actor) -> bool:
    """Intercambia el estado con su vecino en uso. `False` si ya está en ese extremo."""
    _lock_editable(project, state)
    states = active_states(project)

    if state not in states:
        raise ProjectRuleError("Este estado está desactivado.")

    index = states.index(state)
    target = index + (-1 if up else 1)

    if not 0 <= target < len(states):
        return False

    old = [s.nombre for s in states]
    states[index], states[target] = states[target], states[index]
    _renumber(project, states)
    _audit(project, actor, old={"orden": old}, new={"orden": [s.nombre for s in states]})

    return True


def deactivate_state(
    project: Proyecto,
    state: EstadoTareaProyecto,
    *,
    actor,
    reason=None,
    move_to: int | None = None,
) -> None:
    """Desactiva el estado. Sus tareas, si tiene, pasan a `move_to`, de la misma categoría."""
    _lock_editable(project, state)

    if not state.activo:
        raise ProjectRuleError("Este estado ya está desactivado.")

    tasks = tasks_per_state(project).get(state.id, 0)
    blocker = deactivation_blocker(project, state, tasks=tasks)

    if blocker is not None:
        raise ProjectRuleError(blocker)

    if tasks:
        target = next((s for s in replacement_states(project, state) if s.id == move_to), None)

        if target is None:
            raise ProjectRuleError(
                f"«{state.nombre}» tiene tareas: elige a qué estado pasan."
            )

        move_tasks(project, state, target, actor=actor)

    state.activo = False
    _audit(project, actor, new={"desactivado": state.nombre}, reason=reason)


def activate_state(project: Proyecto, state: EstadoTareaProyecto, *, actor) -> None:
    _lock_editable(project, state)

    if state.activo:
        raise ProjectRuleError("Este estado ya está en uso.")

    try:
        with db.session.begin_nested():
            state.activo = True
            _flush_name()
    except ProjectDataError as error:
        raise ProjectRuleError(
            f"No se puede reactivar: ya hay otro estado en uso llamado «{state.nombre}»."
        ) from error

    _place_after_category(project, state)
    _audit(project, actor, new={"reactivado": state.nombre})


# --- Piezas comunes -------------------------------------------------------------------------


def _lock_editable(project: Proyecto, state: EstadoTareaProyecto | None = None) -> None:
    lock_project(project)
    require_editable(project)

    if state is not None:
        db.session.refresh(state)


def _clean(raw: dict, category: str) -> dict:
    problems: dict[str, str] = {}
    name = single_line(raw.get("nombre"))
    tone = raw.get("tono")
    limit = raw.get("limite_en_curso")

    if name is None:
        problems["nombre"] = "Escribe el nombre del estado."
    elif len(name) > MAX_TASK_STATE_NAME_LENGTH:
        problems["nombre"] = f"Máximo {MAX_TASK_STATE_NAME_LENGTH} caracteres."

    if tone not in STATE_TONES:
        problems["tono"] = "Elige uno de los tonos de la lista."

    if limit is not None and category != TaskCategory.EN_CURSO:
        problems["limite_en_curso"] = "El límite es solo para estados de la categoría «En curso»."
    elif limit is not None and not 1 <= limit <= MAX_WORK_LIMIT:
        problems["limite_en_curso"] = f"Usa un número entre 1 y {MAX_WORK_LIMIT}."

    if problems:
        raise ProjectDataError(problems)

    return {"nombre": name, "tono": tone, "limite_en_curso": limit}


def _flush_name() -> None:
    """Escribe el cambio; dos estados en uso con el mismo nombre los rechaza el índice único."""
    try:
        db.session.flush()
    except IntegrityError as error:
        name = getattr(getattr(error.orig, "diag", None), "constraint_name", None)

        if name != "uq_estados_tarea_proyecto_nombre_lower":
            raise

        raise ProjectDataError({"nombre": "Ya hay un estado en uso con ese nombre."}) from error


def _place_after_category(project: Proyecto, state: EstadoTareaProyecto) -> None:
    """Un estado nuevo o reactivado queda detrás de los de su categoría; sin ninguno, detrás de
    las categorías anteriores."""
    db.session.expire(project, ["estados_tarea"])
    order = list(TaskCategory)
    rank = order.index(TaskCategory(state.categoria))
    others = [s for s in active_states(project) if s.id != state.id]
    position = 0

    for index, other in enumerate(others, start=1):
        if order.index(TaskCategory(other.categoria)) <= rank:
            position = index

    others.insert(position, state)
    _renumber(project, others)


def _renumber(project: Proyecto, active: list[EstadoTareaProyecto]) -> None:
    """Los que están en uso, en su orden; los desactivados, detrás."""
    inactive = [s for s in project.estados_tarea if not s.activo]

    for order, state in enumerate([*active, *inactive], start=1):
        state.orden = order

    db.session.flush()
    db.session.expire(project, ["estados_tarea"])


def _audit(project: Proyecto, actor, *, old=None, new=None, reason=None) -> None:
    audit_project(
        AuditAction.PROYECTO_ESTADOS_MODIFICADOS, project, actor, old=old, new=new, reason=reason
    )
