"""Crear, editar y mover tareas (docs/06, RN-193 y RN-194).

**Concurrencia.** Como todo en un proyecto, cada operación bloquea primero su fila
(`open_project` y `open_task`) y después lee la tarea: lo que se decide es sobre lo actual, y dos
cambios simultáneos en el mismo proyecto pasan de a uno. Un proyecto terminado o archivado no
admite ninguno.

Quién puede hacer cada cosa lo comprueban las rutas con las políticas. Ninguna función hace
commit: el cambio, su historial y sus avisos se confirman o se deshacen juntos.
"""

from sqlalchemy import delete, func
from sqlalchemy.orm import aliased

from ..audit import AuditAction
from ..cleaning import clean_required_reason, single_line
from ..extensions import db
from ..formatting import local_day
from ..models import (
    EstadoTareaProyecto,
    ProjectEvent,
    ProjectRole,
    Proyecto,
    Tarea,
    TareaObservador,
    TareaPaso,
    TaskCategory,
    User,
)
from ..models.tarea import FINISHED_CATEGORIES, MAX_STEP_LENGTH, MAX_TASK_LEVEL
from ..notifications.events import notify_task_assigned, notify_task_state
from ..projects.base import (
    ProjectDataError,
    ProjectRuleError,
    audit_project,
    lock_project,
    lock_staff,
    require_editable,
)
from ..projects.history import record_event
from ..projects.members import open_membership
from ..projects.states import active_states
from ..security import can_manage_project
from ..sla.periods import current_time
from .custom import clean_custom, clean_labels, set_custom, set_labels
from .dates import BLOCKER as DATES_BLOCKER
from .dates import has_calculated_dates, update_containers
from .dependencies import has_dependencies, order_warning
from .queries import followers
from .upkeep import close_assignments, follow, open_assignments, person_name
from .validation import clean_task_data, current_raw, shown_value

E = ProjectEvent

MAX_STEPS = 100

# Una tarea nueva no nace terminada.
STARTING_CATEGORIES = (TaskCategory.SIN_EMPEZAR, TaskCategory.POR_HACER, TaskCategory.EN_CURSO)


class TaskConflictError(ProjectRuleError):
    """Otra persona cambió la tarea mientras tanto."""


# --- Abrir -----------------------------------------------------------------------------------


def open_project(project: Proyecto) -> Proyecto:
    lock_project(project)
    require_editable(project)

    return project


def open_task(task: Tarea) -> Tarea:
    """Bloquea el proyecto de la tarea y la relee."""
    open_project(task.proyecto)
    db.session.refresh(task)

    return task


def starting_states(project: Proyecto) -> list[EstadoTareaProyecto]:
    return [s for s in active_states(project) if s.categoria in STARTING_CATEGORIES]


def default_state(project: Proyecto) -> EstadoTareaProyecto:
    """El primero de «Por hacer»: siempre queda uno (RN-193)."""
    return next(s for s in active_states(project) if s.categoria == TaskCategory.POR_HACER)


def subtask_blocker(parent: Tarea, *, linked: bool | None = None) -> str | None:
    """Por qué no se puede agregar una subtarea a `parent`, o None si se puede. `linked` es si
    tiene dependencias, para quien ya las leyó."""
    if parent.nivel >= MAX_TASK_LEVEL:
        return f"Las tareas llegan hasta {MAX_TASK_LEVEL} niveles."

    if parent.es_hito:
        return "Un hito no lleva subtareas."

    if parent.terminada:
        return "La tarea ya está terminada: para agregarle subtareas, primero reábrela."

    if has_dependencies(parent) if linked is None else linked:
        return "La tarea tiene dependencias: para agregarle subtareas, primero quítalas."

    return None


# --- Alta y edición --------------------------------------------------------------------------


def create_task(
    project: Proyecto,
    raw: dict,
    *,
    actor: User,
    assignee_ids: list[int] = (),
    state_id: int | None = None,
    parent: Tarea | None = None,
    label_ids: list[int] = (),
    custom: dict[str, str] | None = None,
    notify: bool = True,
) -> Tarea:
    """Crea una tarea con los textos de `raw` y, por su clave, los de `custom` (sus campos
    personalizados). Quien la crea empieza a seguirla. Sin `notify`, quien llama avisa a los
    responsables (al crear varias a la vez, un solo aviso)."""
    open_project(project)

    if parent is not None:
        db.session.refresh(parent)
        blocker = subtask_blocker(parent)

        if blocker is not None:
            raise ProjectRuleError(blocker)

    values, labels, custom_values = _all_valid(
        lambda: clean_task_data(raw),
        lambda: clean_labels(project, label_ids),
        lambda: clean_custom(project, custom or {}),
    )
    state = _starting_state(project, state_id)
    people = _new_assignees(project, set(), set(assignee_ids), actor)
    task = Tarea(
        **values,
        proyecto_id=project.id,
        tarea_padre_id=None if parent is None else parent.id,
        nivel=1 if parent is None else parent.nivel + 1,
        posicion=_next_position(project, parent),
        estado_id=state.id,
        fecha_inicio_real=_today() if state.categoria == TaskCategory.EN_CURSO else None,
        usuario_creacion_id=actor.id,
    )
    db.session.add(task)
    db.session.flush()
    set_labels(task, labels)
    set_custom(task, custom_values)
    follow(task, actor.id)
    record_event(
        E.TAREA_CREADA,
        project=project,
        task=task,
        actor=actor,
        new={
            "dentro_de": None if parent is None else f"{parent.codigo} {parent.titulo}",
            "estado": state.nombre,
        }
        if parent is not None
        else {"estado": state.nombre},
    )

    if people:
        _assign(task, people, [], actor, notify=notify)

    update_containers(task, (None, None), actor=actor)

    return task


def update_task(
    task: Tarea,
    raw: dict,
    *,
    actor: User,
    assignee_ids: list[int],
    expected_version: int | None,
    label_ids: list[int] | None = None,
    custom: dict[str, str] | None = None,
    notify: bool = True,
) -> bool:
    """Cambia los datos y los responsables. `False`, sin historial, si nada cambió. Sin
    `label_ids` las etiquetas quedan como están, igual que los campos que no vengan en
    `custom`. Las fechas que se calculan con sus subtareas no se tocan. Sin `notify`, avisa quien
    llama."""
    open_task(task)

    if task.version != expected_version:
        raise TaskConflictError(
            "Otra persona cambió esta tarea mientras la editabas. No se guardó nada: "
            "revisa los datos actuales y vuelve a intentarlo."
        )

    if has_calculated_dates(task):
        raw = {**raw, **_own_dates(task)}

    dates = (task.fecha_inicio, task.fecha_fin)
    values, labels, custom_values = _all_valid(
        lambda: clean_task_data(raw, current=task, has_subtasks=has_subtasks(task)),
        lambda: None if label_ids is None else clean_labels(task.proyecto, label_ids),
        lambda: clean_custom(task.proyecto, custom or {}, task),
    )
    current = {a.usuario_id: a.usuario for a in task.responsables_vigentes}
    added = _new_assignees(task.proyecto, set(current), set(assignee_ids), actor)
    removed = [user for user_id, user in current.items() if user_id not in set(assignee_ids)]
    changed = {field: v for field, v in values.items() if getattr(task, field) != v}
    old = {field: shown_value(field, getattr(task, field)) for field in changed}
    new = {field: shown_value(field, value) for field, value in changed.items()}

    for field, value in changed.items():
        setattr(task, field, value)

    if labels is not None and (names := set_labels(task, labels)):
        old["etiquetas"], new["etiquetas"] = names

    if shown := set_custom(task, custom_values):
        old["campos"], new["campos"] = shown

    if not new and not added and not removed:
        return False

    if new:
        record_event(
            E.TAREA_MODIFICADA,
            project=task.proyecto,
            task=task,
            actor=actor,
            old=old,
            new=new,
        )

    _touch(task, actor)

    if added or removed:
        _assign(task, added, removed, actor, notify=notify)

    if dates != (task.fecha_inicio, task.fecha_fin):
        update_containers(task, dates, actor=actor)

    return True


def _all_valid(*cleaners) -> list:
    """Lo que devuelve cada uno, o un solo `ProjectDataError` con los problemas de todos: la
    persona los ve juntos y no de a uno."""
    results, problems = [], {}

    for clean in cleaners:
        try:
            results.append(clean())
        except ProjectDataError as error:
            problems |= error.problems

    if problems:
        raise ProjectDataError(problems)

    return results


def _own_dates(task: Tarea) -> dict:
    raw = current_raw(task)

    return {name: raw[name] for name in ("fecha_inicio", "fecha_fin", "fecha_fija")}


def dates_blocker(task: Tarea) -> str | None:
    """Por qué las fechas no se pueden escribir a mano, o None si se puede."""
    return DATES_BLOCKER if has_calculated_dates(task) else None


def has_subtasks(task: Tarea) -> bool:
    return db.session.scalar(db.select(db.exists().where(Tarea.tarea_padre_id == task.id)))


def _starting_state(project: Proyecto, state_id: int | None) -> EstadoTareaProyecto:
    if state_id is None:
        return default_state(project)

    for state in starting_states(project):
        if state.id == state_id:
            return state

    raise ProjectDataError({"estado": "Elige un estado de la lista."})


def _next_position(project: Proyecto, parent: Tarea | None) -> int:
    siblings = Tarea.tarea_padre_id.is_(None) if parent is None else Tarea.tarea_padre_id == parent.id

    return db.session.scalar(
        db.select(func.coalesce(func.max(Tarea.posicion), 0) + 1).where(
            Tarea.proyecto_id == project.id, siblings
        )
    )


# --- Responsables ----------------------------------------------------------------------------


def _new_assignees(project: Proyecto, current: set[int], wanted: set[int], actor) -> list[User]:
    """Las personas que se suman a la tarea.

    Quien no participa en el proyecto solo puede llegar de la mano de quien lo gestiona, y queda
    como Miembro (RN-191).
    """
    new = wanted - current

    if not new:
        return []

    people = lock_staff(new)

    if len(people) != len(new):
        raise ProjectDataError({"responsables": "Elige personas de la lista."})

    outsiders = new - {member.usuario_id for member in project.miembros_vigentes}

    if outsiders and not can_manage_project(actor, project):
        raise ProjectDataError(
            {"responsables": "Elige entre las personas que participan en el proyecto."}
        )

    for user_id in sorted(outsiders):
        user = people[user_id]
        open_membership(project, user, ProjectRole.MIEMBRO.value, actor=actor)
        audit_project(
            AuditAction.PROYECTO_MIEMBRO_AGREGADO,
            project,
            actor,
            new={"username": user.username, "papel": "Miembro"},
        )

    if outsiders:
        db.session.flush()
        db.session.expire(project, ["miembros_vigentes"])

    return [people[user_id] for user_id in sorted(new)]


def _assign(
    task: Tarea, added: list[User], removed: list[User], actor: User, *, notify: bool = True
) -> None:
    if removed:
        close_assignments(task, [user.id for user in removed], actor=actor)

    if added:
        open_assignments(task, [user.id for user in added], actor=actor)

    record_event(
        E.TAREA_RESPONSABLES_CAMBIADOS,
        project=task.proyecto,
        task=task,
        actor=actor,
        old={"quitados": [person_name(user) for user in removed]} if removed else None,
        new={"agregados": [person_name(user) for user in added]} if added else None,
    )

    if notify:
        notify_task_assigned(task, actor, added)


# --- Estado, avance y bloqueo ----------------------------------------------------------------


def change_state(
    task: Tarea, state_id: int | None, *, actor: User, notify: bool = True
) -> str | None:
    """Único camino que cambia el estado y las fechas reales. Devuelve un aviso si el estado pasó
    su límite de tareas en curso o si la tarea se adelantó a las que espera: avisa, pero no lo
    impide. Sin `notify`, a quienes siguen la tarea les avisa quien llama."""
    open_task(task)
    target = next((s for s in active_states(task.proyecto) if s.id == state_id), None)

    if target is None:
        raise ProjectRuleError("Elige un estado de la lista.")

    if target.id == task.estado_id:
        raise ProjectRuleError(f"La tarea ya está en «{target.nombre}».")

    _check_family(task, target)
    old_state, reason = task.estado, task.motivo_bloqueo
    today = _today()
    finished = target.categoria in FINISHED_CATEGORIES
    started = finished or target.categoria == TaskCategory.EN_CURSO
    task.estado_id = target.id
    task.fecha_fin_real = today if finished else None

    if started and task.fecha_inicio_real is None and target.categoria != TaskCategory.CANCELADA:
        task.fecha_inicio_real = today

    if finished:
        # Ya no espera nada: la marca de bloqueo deja de tener sentido.
        task.motivo_bloqueo = None

    _touch(task, actor)
    db.session.refresh(task, ["estado"])
    record_event(
        E.TAREA_ESTADO_CAMBIADO,
        project=task.proyecto,
        task=task,
        actor=actor,
        old={"estado": old_state.nombre},
        new={"estado": target.nombre},
        context={"bloqueo_levantado": reason} if finished and reason else None,
    )

    if notify:
        notify_task_state(task, actor, followers(task))

    if TaskCategory.CANCELADA in (old_state.categoria, target.categoria):
        # Las de una cancelada no cuentan para la que la contiene.
        counted = old_state.categoria != TaskCategory.CANCELADA
        before = (task.fecha_inicio, task.fecha_fin) if counted else (None, None)
        update_containers(task, before, actor=actor)

    warnings = [_limit_warning(target)]

    if started and old_state.categoria != target.categoria:
        warnings.append(order_warning(task))

    return " ".join(filter(None, warnings)) or None


def _check_family(task: Tarea, target: EstadoTareaProyecto) -> None:
    """Una tarea terminada no contiene nada sin terminar."""
    if target.categoria in FINISHED_CATEGORIES:
        pending = unfinished_subtasks(task)

        if pending:
            raise ProjectRuleError(
                f"Primero hay que terminar o cancelar {_count(pending)}."
            )
    elif task.padre is not None and task.padre.terminada:
        raise ProjectRuleError(
            f"Está dentro de {task.padre.codigo}, que ya está terminada: primero reabre esa."
        )


def unfinished_subtasks(task: Tarea) -> int:
    return db.session.scalar(
        db.select(func.count(Tarea.id))
        .join(EstadoTareaProyecto, EstadoTareaProyecto.id == Tarea.estado_id)
        .where(
            Tarea.tarea_padre_id == task.id,
            EstadoTareaProyecto.categoria.not_in([c.value for c in FINISHED_CATEGORIES]),
        )
    )


def _count(number: int) -> str:
    return "una subtarea" if number == 1 else f"{number} subtareas"


def _limit_warning(state: EstadoTareaProyecto) -> str | None:
    if state.limite_en_curso is None:
        return None

    child = aliased(Tarea)
    # Una tarea con subtareas no ocupa lugar en el tablero: lo ocupan las suyas.
    count = db.session.scalar(
        db.select(func.count(Tarea.id)).where(
            Tarea.proyecto_id == state.proyecto_id,
            Tarea.estado_id == state.id,
            ~db.exists().where(child.tarea_padre_id == Tarea.id).correlate(Tarea),
        )
    )

    if count <= state.limite_en_curso:
        return None

    return (
        f"«{state.nombre}» tiene {count} tareas y su límite es {state.limite_en_curso}: conviene "
        "terminar alguna antes de empezar otra."
    )


def set_progress(task: Tarea, percent: int | None, *, actor: User) -> bool:
    """Informa el avance de una tarea sin subtareas. `False` si no cambió."""
    open_task(task)

    if percent is None or not 0 <= percent <= 100:
        raise ProjectRuleError("El avance es un número entre 0 y 100.")

    blocker = progress_blocker(task, with_subtasks=has_subtasks(task))

    if blocker is not None:
        raise ProjectRuleError(blocker)

    if task.avance == percent:
        return False

    old = task.avance
    task.avance = percent
    _touch(task, actor)
    record_event(
        E.TAREA_AVANCE_CAMBIADO,
        project=task.proyecto,
        task=task,
        actor=actor,
        old={"avance": f"{old} %"},
        new={"avance": f"{percent} %"},
    )

    return True


def progress_blocker(task: Tarea, *, with_subtasks: bool) -> str | None:
    """Por qué el avance no se puede escribir a mano, o None si se puede."""
    if task.es_hito:
        return "Un hito no tiene avance."

    if with_subtasks:
        return "El avance de una tarea con subtareas se calcula solo."

    if task.terminada:
        return "La tarea ya está terminada."

    return None


def block_task(task: Tarea, reason: str | None, *, actor: User) -> None:
    reason = clean_required_reason(reason, ProjectRuleError, "Escribe qué la bloquea.")
    open_task(task)

    if task.terminada:
        raise ProjectRuleError("La tarea ya está terminada.")

    if task.bloqueada:
        raise ProjectRuleError("La tarea ya está bloqueada.")

    task.motivo_bloqueo = reason
    _touch(task, actor)
    record_event(
        E.TAREA_BLOQUEADA, project=task.proyecto, task=task, actor=actor, new={"bloqueo": reason}
    )


def unblock_task(task: Tarea, *, actor: User) -> None:
    open_task(task)

    if not task.bloqueada:
        raise ProjectRuleError("La tarea no está bloqueada.")

    task.motivo_bloqueo = None
    _touch(task, actor)
    record_event(E.TAREA_DESBLOQUEADA, project=task.proyecto, task=task, actor=actor)


# --- Lista de verificación -------------------------------------------------------------------


def add_step(task: Tarea, text: str | None, *, actor: User) -> TareaPaso:
    text = single_line(text)

    if text is None:
        raise ProjectRuleError("Escribe el paso.")

    if len(text) > MAX_STEP_LENGTH:
        raise ProjectRuleError(f"Un paso no puede superar los {MAX_STEP_LENGTH} caracteres.")

    open_task(task)

    if len(task.pasos) >= MAX_STEPS:
        raise ProjectRuleError(f"Una lista de verificación admite hasta {MAX_STEPS} pasos.")

    step = TareaPaso(
        tarea_id=task.id, texto=text, orden=max((s.orden for s in task.pasos), default=0) + 1
    )
    db.session.add(step)
    _steps_changed(task, actor, {"paso_agregado": text})

    return step


def set_step(task: Tarea, step_id: int, done: bool, *, actor: User) -> bool:
    """Marca o desmarca un paso. `False` si ya estaba así."""
    open_task(task)
    step = _step(task, step_id)

    if step.hecho == done:
        return False

    step.hecho = done
    _steps_changed(task, actor, {"paso_hecho" if done else "paso_pendiente": step.texto})

    return True


def remove_step(task: Tarea, step_id: int, *, actor: User) -> None:
    open_task(task)
    step = _step(task, step_id)
    db.session.delete(step)
    _steps_changed(task, actor, {"paso_quitado": step.texto})


def _step(task: Tarea, step_id: int) -> TareaPaso:
    step = next((s for s in task.pasos if s.id == step_id), None)

    if step is None:
        raise ProjectRuleError("Ese paso ya no está en la lista.")

    return step


def _steps_changed(task: Tarea, actor: User, what: dict) -> None:
    """No sube la versión: marcar un paso no debe hacer perder lo que otra persona edita."""
    record_event(
        E.TAREA_VERIFICACION_CAMBIADA, project=task.proyecto, task=task, actor=actor, new=what
    )
    db.session.flush()
    db.session.expire(task, ["pasos"])


# --- Seguir ----------------------------------------------------------------------------------


def set_following(task: Tarea, following: bool, *, user: User) -> None:
    """Sigue o deja de seguir la tarea: una preferencia propia, también en un proyecto
    terminado."""
    if following:
        follow(task, user.id)
    else:
        db.session.execute(
            delete(TareaObservador).where(
                TareaObservador.tarea_id == task.id, TareaObservador.usuario_id == user.id
            )
        )


# --- Piezas comunes --------------------------------------------------------------------------


def _today():
    return local_day(current_time())


def _touch(task: Tarea, actor: User) -> None:
    task.version += 1
    task.mark_modified(actor)
    db.session.flush()
