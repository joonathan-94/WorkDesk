"""Los datos de las vistas Lista y Tablero de un proyecto y los filtros de todas; los de la Tabla
están en `table.py` y los del Gantt, en `gantt.py` (docs/11, 41.1 ter y quater).

El número de consultas no depende de cuántas tareas haya.
"""

from collections import defaultdict
from dataclasses import dataclass, field
from datetime import date, timedelta

from flask import request
from sqlalchemy import case, func, or_
from sqlalchemy.orm import aliased, joinedload, selectinload

from ..cleaning import parse_int
from ..extensions import db
from ..models import (
    Comment,
    EstadoTareaProyecto,
    Etiqueta,
    Proyecto,
    Tarea,
    TareaEtiqueta,
    TareaPaso,
    TareaResponsable,
    TaskCategory,
    User,
)
from ..models.tarea import FINISHED_CATEGORIES
from ..projects.labels import active_labels
from ..projects.states import active_states
from ..search import escape_like, text_search_query
from ..security import can_edit_task
from .progress import ProjectProgress, project_progress
from .queries import ROW_OPTIONS
from .service import STARTING_CATEGORIES
from .upkeep import person_name
from .workdays import Workdays

DUE_LABELS = {
    "vencidas": "Atrasadas",
    "hoy": "Vencen hoy",
    "semana": "Próximos 7 días",
    "sin-fecha": "Sin fecha de término",
}
LANE_LABELS = {
    "responsable": "Responsable",
    "prioridad": "Prioridad",
    "tarea": "Tarea principal",
}
NO_LANE = (0, "", 0)
NOBODY = "nadie"
UNFINISHED = "sin-terminar"
WITHOUT = "sin"

# El tablero muestra las terminadas hace menos; las demás están en la Lista.
DONE_SHOWN = 20

# La Lista muestra las primeras y ofrece ver todas (`?todas=1`): con 2 000 filas, dibujarlas en el
# servidor y en el navegador es lo que más tarda.
LIST_SHOWN = 500
ALL = "todas"

_FINISHED = [category.value for category in FINISHED_CATEGORIES]


@dataclass(frozen=True)
class TaskFilters:
    text: str = ""
    # El id de una persona, o `NOBODY`.
    assignee: int | str | None = None
    due: str = ""
    # El id de un estado, o `UNFINISHED`. No en el Tablero, donde son las columnas.
    state: int | str | None = None
    # El id de una etiqueta, o `WITHOUT`.
    label: int | str | None = None
    lanes: str = ""
    # Solo en la Tabla: las condiciones sobre campos personalizados, por su clave.
    custom: dict = field(default_factory=dict)

    @property
    def narrowed(self) -> bool:
        return bool(
            self.text or self.assignee or self.due or self.state or self.label or self.custom
        )


def read_filters(project: Proyecto, custom: dict | None = None) -> TaskFilters:
    """Los filtros de la URL. Un valor que no corresponde se ignora."""

    def option(name: str, special: str | None, ids) -> int | str | None:
        text = request.args.get(name, "")

        if special and text == special:
            return special

        number = parse_int(text)

        return number if number in ids else None

    def label(name: str, labels: dict) -> str:
        value = request.args.get(name, "")

        return value if value in labels else ""

    return TaskFilters(
        text=request.args.get("q", "").strip()[:100],
        assignee=option(
            "responsable", NOBODY, {member.usuario_id for member in project.miembros_vigentes}
        ),
        due=label("fecha", DUE_LABELS),
        state=option("estado", UNFINISHED, {state.id for state in active_states(project)}),
        label=option("etiqueta", WITHOUT, {label.id for label in active_labels(project)}),
        lanes=label("carriles", LANE_LABELS),
        custom=custom or {},
    )


def task_conditions(filters: TaskFilters, today: date) -> list:
    """Las condiciones SQL. Suponen la consulta unida a `EstadoTareaProyecto`."""
    found = []

    if filters.text:
        # «T-12» o «12» encuentra la tarea por su número.
        number = parse_int(filters.text.upper().removeprefix("T-"))
        matches = [_text_condition(filters.text)]

        if number is not None:
            matches.append(Tarea.public_id == number)

        found.append(or_(*matches))

    if filters.assignee:
        assigned = db.exists().where(
            TareaResponsable.tarea_id == Tarea.id,
            TareaResponsable.fecha_desasignacion.is_(None),
        )

        if filters.assignee == NOBODY:
            found.append(~assigned.correlate(Tarea))
        else:
            found.append(
                assigned.where(TareaResponsable.usuario_id == filters.assignee).correlate(Tarea)
            )

    if filters.due:
        found.append(EstadoTareaProyecto.categoria.not_in(_FINISHED))
        found.append(
            {
                "vencidas": Tarea.fecha_fin < today,
                "hoy": Tarea.fecha_fin == today,
                "semana": Tarea.fecha_fin.between(today, today + timedelta(days=6)),
                "sin-fecha": Tarea.fecha_fin.is_(None),
            }[filters.due]
        )

    if filters.state == UNFINISHED:
        found.append(EstadoTareaProyecto.categoria.not_in(_FINISHED))
    elif filters.state:
        found.append(Tarea.estado_id == filters.state)

    if filters.label:
        found.append(_label_condition(filters.label))

    return found + [condition for condition, _shown in filters.custom.values()]


def _text_condition(text: str):
    """Las palabras en el título, la descripción o un comentario, en cualquiera de sus formas
    («impresoras» encuentra «impresora»), o una parte del título tal como se escribió."""
    query = text_search_query(text)

    return or_(
        Tarea.vector_busqueda.op("@@")(query),
        Tarea.titulo.ilike(f"%{escape_like(text)}%", escape="\\"),
        Tarea.id.in_(
            db.select(Comment.tarea_id).where(
                Comment.tarea_id.is_not(None),
                Comment.activo.is_(True),
                Comment.vector_busqueda.op("@@")(query),
            )
        ),
    )


def text_relevance(text: str):
    """Cuánto coincide una tarea: más en el título que en la descripción. Las que solo coinciden
    en un comentario quedan al final."""
    return func.ts_rank(Tarea.vector_busqueda, text_search_query(text))


def _label_condition(label: int | str):
    labelled = db.exists().where(TareaEtiqueta.tarea_id == Tarea.id)

    if label != WITHOUT:
        return labelled.where(TareaEtiqueta.etiqueta_id == label).correlate(Tarea)

    # Una etiqueta archivada no se ve: la tarea que solo tiene esa está «sin etiqueta».
    return ~labelled.where(
        TareaEtiqueta.etiqueta_id == Etiqueta.id, Etiqueta.activo.is_(True)
    ).correlate(Tarea)


def project_tasks(project: Proyecto, *columns):
    return (
        db.select(*columns)
        .join(EstadoTareaProyecto, EstadoTareaProyecto.id == Tarea.estado_id)
        .where(Tarea.proyecto_id == project.id)
    )


# --- Lista -----------------------------------------------------------------------------------


@dataclass(frozen=True)
class ListRow:
    task: Tarea
    parent_id: int | None
    has_children: bool
    # None en un hito, que no tiene avance.
    percent: int | None
    can_edit: bool
    # False si sus fechas se calculan con las de sus subtareas.
    can_date: bool

    @property
    def can_report(self) -> bool:
        """Si el avance se escribe a mano en esta fila."""
        return self.can_edit and not self.has_children and not self.task.terminada


@dataclass(frozen=True)
class TaskList:
    rows: list[ListRow]
    # Cuántas hay con los filtros puestos; `rows` puede traer solo las primeras.
    total: int
    # El de todas las tareas del proyecto, también las que no se muestran.
    progress: ProjectProgress

    @property
    def cut(self) -> bool:
        return self.total > len(self.rows)


def task_list(
    project: Proyecto,
    filters: TaskFilters,
    *,
    user: User,
    today: date,
    editable: bool,
    workdays: Workdays | None = None,
) -> TaskList:
    """Las tareas en el orden del árbol. Con filtros, las que coinciden y las que las contienen,
    para que se vea dónde están."""
    tree = db.session.execute(
        db.select(Tarea.id, Tarea.public_id, Tarea.tarea_padre_id)
        .where(Tarea.proyecto_id == project.id)
        .order_by(Tarea.posicion, Tarea.id)
    ).all()
    children: dict[int | None, list[int]] = defaultdict(list)

    for node in tree:
        children[node.tarea_padre_id].append(node.id)

    shown = _with_ancestors(tree, _matching(project, filters, today))
    ordered: list[int] = []

    def visit(parent_id: int | None) -> None:
        for task_id in children.get(parent_id, ()):
            if shown is None or task_id in shown:
                ordered.append(task_id)
                visit(task_id)

    visit(None)
    visible = ordered if ALL in request.args else ordered[:LIST_SHOWN]
    # Completas, solo las que se ven.
    tasks = {
        task.id: task
        for task in db.session.scalars(
            db.select(Tarea).where(Tarea.id.in_(visible)).options(*ROW_OPTIONS)
        )
    }
    progress = project_progress(project, workdays)
    numbers = {node.id: node.public_id for node in tree}

    return TaskList(
        [
            ListRow(
                task,
                numbers.get(task.tarea_padre_id),
                task.id in children,
                None if task.es_hito else progress.percent_of(task.id),
                can_edit := editable and can_edit_task(user, task),
                can_edit and not progress.dates_calculated(task.id),
            )
            # Entre las dos lecturas alguien pudo cambiar el proyecto.
            for task in filter(None, map(tasks.get, visible))
        ],
        len(ordered),
        progress,
    )


def _matching(project: Proyecto, filters: TaskFilters, today: date) -> set[int] | None:
    if not filters.narrowed:
        return None

    return set(
        db.session.scalars(
            project_tasks(project, Tarea.id).where(*task_conditions(filters, today))
        )
    )


def _with_ancestors(tree, matching: set[int] | None) -> set[int] | None:
    if matching is None:
        return None

    parents = {node.id: node.tarea_padre_id for node in tree}
    shown = set()

    for task_id in matching:
        while task_id is not None and task_id not in shown:
            shown.add(task_id)
            task_id = parents.get(task_id)

    return shown


# --- Tablero ---------------------------------------------------------------------------------


@dataclass(frozen=True)
class Card:
    task: Tarea
    can_edit: bool
    steps_done: int
    steps: int
    comments: int


@dataclass
class Column:
    state: EstadoTareaProyecto
    # Cuántas tareas hay en el estado con los filtros puestos; `cards` puede traer menos.
    total: int
    # Las que cuentan para el límite: todas, sin filtros.
    in_progress: int
    cards: list[Card] = field(default_factory=list)

    @property
    def limit(self) -> int | None:
        return self.state.limite_en_curso

    @property
    def over_limit(self) -> bool:
        return self.limit is not None and self.in_progress > self.limit

    @property
    def takes_new(self) -> bool:
        """Una tarea nueva no nace terminada (RN-193)."""
        return self.state.categoria in STARTING_CATEGORIES


@dataclass(frozen=True)
class Lane:
    label: str | None
    columns: list[Column]


def board_lanes(
    project: Proyecto, filters: TaskFilters, *, user: User, today: date, editable: bool
) -> list[Lane]:
    """El tablero: una columna por estado en uso, sin los de *Cancelada*. Sin carriles, uno solo
    y sin nombre."""
    states = [s for s in active_states(project) if s.categoria != TaskCategory.CANCELADA]
    conditions = task_conditions(filters, today)
    totals = _count_cards(project, [])
    shown = _count_cards(project, conditions) if conditions else totals
    cards = _cards(project, states, conditions, user, editable)
    lanes: dict[tuple, dict[int, list[Card]]] = {}

    for card in cards:
        lane = lanes.setdefault(_lane_of(card.task, filters.lanes), defaultdict(list))
        lane[card.task.estado_id].append(card)

    if not lanes or not filters.lanes:
        lanes.setdefault(NO_LANE, defaultdict(list))

    return [
        Lane(
            label or None,
            [
                Column(
                    state,
                    len(by_state[state.id]) if filters.lanes else shown.get(state.id, 0),
                    totals.get(state.id, 0),
                    by_state[state.id],
                )
                for state in states
            ],
        )
        for (_order, label, _id), by_state in sorted(lanes.items(), key=lambda item: item[0])
    ]


def _lane_of(task: Tarea, lanes: str) -> tuple:
    """El orden, el nombre y el id de su carril. Lo que no tiene, al final."""
    if lanes == "responsable":
        # Con varios responsables, la tarjeta va en el carril del primero: no se repite.
        first = next(iter(task.responsables_vigentes), None)

        if first is None:
            return (1, "Sin responsable", 0)

        return (0, person_name(first.usuario), first.usuario_id)

    if lanes == "prioridad":
        level = task.prioridad

        return (99, "Sin prioridad", 0) if level is None else (level.nivel, level.nombre, level.id)

    if lanes == "tarea":
        parent = task.padre

        return (1, "Sin tarea principal", 0) if parent is None else (0, parent.titulo, parent.id)

    return NO_LANE


def _is_card():
    """Una tarea con subtareas no es una tarjeta: lo son las suyas."""
    child = aliased(Tarea)

    return ~db.exists().where(child.tarea_padre_id == Tarea.id).correlate(Tarea)


def _count_cards(project: Proyecto, conditions: list) -> dict[int, int]:
    return dict(
        db.session.execute(
            project_tasks(project, Tarea.estado_id, func.count(Tarea.id))
            .where(_is_card(), *conditions)
            .group_by(Tarea.estado_id)
        ).all()
    )


def _cards(project, states, conditions: list, user: User, editable: bool) -> list[Card]:
    """Lo que falta, por fecha de término; lo hecho, empezando por lo último."""
    statement = (
        project_tasks(project, Tarea)
        .where(_is_card(), *conditions)
        .options(
            *ROW_OPTIONS,
            joinedload(Tarea.padre),
            joinedload(Tarea.prioridad),
            selectinload(Tarea.etiquetas),
        )
    )
    done = [state.id for state in states if state.categoria == TaskCategory.HECHA]
    pending = [state.id for state in states if state.categoria != TaskCategory.HECHA]
    tasks = list(
        db.session.scalars(
            statement.where(Tarea.estado_id.in_(pending)).order_by(
                Tarea.fecha_fin.asc().nulls_last(), Tarea.id
            )
        )
    )

    for state_id in done:
        tasks += db.session.scalars(
            statement.where(Tarea.estado_id == state_id)
            .order_by(Tarea.fecha_fin_real.desc().nulls_last(), Tarea.id.desc())
            .limit(DONE_SHOWN)
        )

    ids = [task.id for task in tasks]
    steps = {
        task_id: (done_steps, total)
        for task_id, done_steps, total in db.session.execute(
            db.select(
                TareaPaso.tarea_id,
                func.sum(case((TareaPaso.hecho, 1), else_=0)),
                func.count(),
            )
            .where(TareaPaso.tarea_id.in_(ids))
            .group_by(TareaPaso.tarea_id)
        )
    }
    comments = dict(
        db.session.execute(
            db.select(Comment.tarea_id, func.count())
            .where(Comment.tarea_id.in_(ids), Comment.activo.is_(True))
            .group_by(Comment.tarea_id)
        ).all()
    )

    return [
        Card(
            task,
            editable and can_edit_task(user, task),
            *steps.get(task.id, (0, 0)),
            comments.get(task.id, 0),
        )
        for task in tasks
    ]
