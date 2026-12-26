"""La vista Tabla de un proyecto: columnas a elección, grupos con sus totales y orden
(docs/11, 41.1 ter; docs/06, RN-199).

Una consulta liviana ordena y agrupa **todas** las tareas que cumplen los filtros; de ahí salen
los totales. Después se cargan completas solo las de la página. El número de consultas no depende
de cuántas tareas haya.
"""

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from itertools import groupby

from flask import request
from flask_sqlalchemy.pagination import Pagination
from sqlalchemy import and_, func
from sqlalchemy.orm import aliased, joinedload

from ..cleaning import parse_decimal, parse_int
from ..extensions import db
from ..formatting import format_number
from ..models import (
    CampoPersonalizado,
    EstadoTareaProyecto,
    FieldType,
    OpcionCampo,
    Prioridad,
    Proyecto,
    Tarea,
    TareaResponsable,
    TipoTarea,
    User,
    ValorCampo,
)
from ..models.campo import MAX_FIELD_NUMBER, VALUE_COLUMNS
from ..projects.fields import active_fields
from ..query_params import page_arg, parse_date
from ..search import escape_like
from ..security import can_edit_task
from .custom import CHECKED, CUSTOM_OPTIONS
from .dates import with_calculated_dates
from .progress import project_progress
from .queries import ROW_OPTIONS
from .views import (
    WITHOUT,
    TaskFilters,
    project_tasks,
    task_conditions,
    text_relevance,
)

PAGE_SIZE = 100
NO_GROUP = "no"
DEFAULT_GROUP = "estado"
DEFAULT_ORDER = "termino"
# El de una búsqueda, mientras no se elija otro.
RELEVANCE = "relevancia"
UNTIL = "-hasta"


@dataclass(frozen=True)
class Column:
    """Una columna de la Tabla. `edit` es el dato que cambia (`changes.py`)."""

    key: str
    label: str
    edit: str
    custom: CampoPersonalizado | None = None
    sortable: bool = True

    @property
    def numeric(self) -> bool:
        """Si se suma al pie de cada grupo."""
        return self.key == "estimacion" or (
            self.custom is not None and self.custom.tipo == FieldType.NUMERO
        )


# Las que tienen todos los proyectos, en su orden.
BASE_COLUMNS = (
    Column("estado", "Estado", "status"),
    Column("responsable", "Responsable", "assignees"),
    Column("inicio", "Inicio", "dates"),
    Column("termino", "Término", "dates"),
    Column("prioridad", "Prioridad", "priority"),
    Column("tipo", "Tipo", "type"),
    Column("etiquetas", "Etiquetas", "labels", sortable=False),
    Column("estimacion", "Estimación", "estimate"),
    # Se calcula (RN-194): la base no puede ordenar por él.
    Column("avance", "Avance", "progress", sortable=False),
)
# Con los campos del proyecto, lo que se ve si no se eligen columnas.
DEFAULT_COLUMNS = {"estado", "responsable", "termino", "etiquetas"}
GROUPS = {
    "estado": "Estado",
    "responsable": "Responsable",
    "prioridad": "Prioridad",
    "tipo": "Tipo",
}
EMPTY_GROUPS = {
    "responsable": "Sin responsable",
    "prioridad": "Sin prioridad",
    "tipo": "Sin tipo",
}


def all_columns(project: Proyecto) -> list[Column]:
    return [
        *BASE_COLUMNS,
        *(Column(f.clave, f.nombre, f.clave, custom=f) for f in active_fields(project)),
    ]


# --- Lo que pide la dirección ----------------------------------------------------------------


@dataclass(frozen=True)
class TableOptions:
    columns: list[Column]
    group: str
    order: str
    descending: bool


def read_options(project: Proyecto, filters: TaskFilters) -> TableOptions:
    """Las columnas, el grupo y el orden de la URL. Lo que no corresponde se ignora."""
    columns = all_columns(project)
    by_key = {column.key: column for column in columns}
    group = request.args.get("agrupar", "")

    if group != NO_GROUP and group not in group_labels(project):
        group = DEFAULT_GROUP

    order = request.args.get("orden", "")
    key = order.removeprefix("-")
    known = key == "tarea" or (key in by_key and by_key[key].sortable)
    chosen = set(request.args.getlist("col")) & by_key.keys()

    if not chosen:
        # La columna por la que se agrupa ya se lee en el título de cada grupo.
        chosen = {c.key for c in columns if c.custom or c.key in DEFAULT_COLUMNS} - {group}

    return TableOptions(
        columns=[column for column in columns if column.key in chosen],
        group=group,
        order=key if known else RELEVANCE if filters.text else DEFAULT_ORDER,
        descending=known and order.startswith("-"),
    )


def group_labels(project: Proyecto) -> dict[str, str]:
    """Por qué se puede agrupar."""
    return GROUPS | {field.clave: field.nombre for field in active_fields(project)}


def custom_filters(project: Proyecto) -> dict:
    """Las condiciones de la URL sobre los campos personalizados, por la clave de cada uno:
    `(condición SQL, lo que se escribió)`."""
    found = {}

    for item in active_fields(project):
        texts = (
            request.args.get(item.clave, "").strip()[:100],
            request.args.get(item.clave + UNTIL, "").strip()[:100],
        )
        conditions = _value_conditions(item, *texts) if any(texts) else []

        if conditions:
            found[item.clave] = (_has_value(item, conditions), texts)

    return found


def _has_value(item: CampoPersonalizado, conditions: list):
    """La tarea tiene en el campo un valor que cumple las condiciones; `None`: no tiene valor."""
    row = db.exists().where(ValorCampo.tarea_id == Tarea.id, ValorCampo.campo_id == item.id)

    if conditions[0] is None:
        return ~row.correlate(Tarea)

    return row.where(*conditions).correlate(Tarea)


def _value_conditions(item: CampoPersonalizado, text: str, until: str) -> list:
    column = getattr(ValorCampo, VALUE_COLUMNS[item.tipo])

    if text == WITHOUT and item.tipo in (FieldType.LISTA, FieldType.PERSONA):
        return [None]

    if item.tipo in (FieldType.LISTA, FieldType.PERSONA):
        number = parse_int(text)

        return [column == number] if number else []

    if item.tipo == FieldType.CASILLA:
        return {CHECKED: [column.is_(True)], "no": [None]}.get(text, [])

    if item.tipo in (FieldType.NUMERO, FieldType.FECHA):
        parse = _number if item.tipo == FieldType.NUMERO else parse_date
        low, high = parse(text), parse(until)

        return ([column >= low] if low is not None else []) + (
            [column <= high] if high is not None else []
        )

    return [column.ilike(f"%{escape_like(text)}%", escape="\\")] if text else []


def _number(text: str) -> Decimal | None:
    value = parse_decimal(text)

    return value if value is not None and abs(value) <= MAX_FIELD_NUMBER else None


# --- La tabla --------------------------------------------------------------------------------


@dataclass(frozen=True)
class TableRow:
    task: Tarea
    can_edit: bool
    # None en un hito, que no tiene avance, y cuando no se muestra esa columna.
    percent: int | None = None
    can_report: bool = False
    # False si sus fechas se calculan con las de sus subtareas.
    can_date: bool = False


@dataclass
class Group:
    # None sin grupos.
    label: str | None
    tone: str | None
    count: int
    totals: dict[str, str]
    rows: list[TableRow] = field(default_factory=list)


@dataclass(frozen=True)
class Table:
    groups: list[Group]
    count: int
    totals: dict[str, str]
    pagination: Pagination


class _Pages(Pagination):
    """Las páginas de una lista que ya se conoce entera."""

    def _query_items(self):
        ids = self._query_args["ids"]

        return ids[self._query_offset : self._query_offset + self.per_page]

    def _query_count(self) -> int:
        return len(self._query_args["ids"])


def load_table(
    project: Proyecto,
    filters: TaskFilters,
    options: TableOptions,
    *,
    user: User,
    today: date,
    editable: bool,
) -> Table:
    found = _ordered(project, filters, options, today)
    numbers = _numbers(project, options.columns, found)
    pages = _Pages(
        ids=[row.id for row in found],
        page=min(page_arg(), max(1, -(-len(found) // PAGE_SIZE))),
        per_page=PAGE_SIZE,
        max_per_page=PAGE_SIZE,
    )
    rows = _rows(project, pages.items, options, user=user, editable=editable)
    names = _group_names(project, options.group, {row.grupo for row in found})
    groups = []

    for value, members in groupby(found, key=lambda row: row.grupo):
        ids = [row.id for row in members]
        shown = [rows[task_id] for task_id in ids if task_id in rows]

        # Los totales son del grupo entero, aunque siga en otra página.
        if shown:
            groups.append(Group(*names[value], len(ids), _totals(numbers, ids), shown))

    return Table(groups, len(found), _totals(numbers, [row.id for row in found]), pages)


def _ordered(project: Proyecto, filters: TaskFilters, options: TableOptions, today: date):
    """El id de cada tarea, el valor por el que se agrupa y su estimación, en orden."""
    statement = project_tasks(project, Tarea.id)
    group, group_order = db.literal(None), []

    if options.group != NO_GROUP:
        statement, group, group_order = _lens(statement, project, options.group)
        # Lo que no tiene valor, al final.
        group_order = [expression.asc().nulls_last() for expression in (group_order, group)]

    if options.order == RELEVANCE:
        order = text_relevance(filters.text).desc()
    else:
        statement, _value, order = _lens(statement, project, options.order)
        order = order.desc() if options.descending else order.asc()

    return db.session.execute(
        statement.add_columns(group.label("grupo"), Tarea.estimacion)
        .where(*task_conditions(filters, today))
        .order_by(*group_order, order.nulls_last(), Tarea.fecha_fin.asc().nulls_last(), Tarea.id)
    ).all()


def _lens(statement, project: Proyecto, key: str) -> tuple:
    """La consulta con lo que haga falta, el valor de esa columna y por qué se ordena."""
    simple = {
        "tarea": (Tarea.titulo, func.lower(Tarea.titulo)),
        "estado": (Tarea.estado_id, EstadoTareaProyecto.orden),
        "inicio": (Tarea.fecha_inicio, Tarea.fecha_inicio),
        "termino": (Tarea.fecha_fin, Tarea.fecha_fin),
        "estimacion": (Tarea.estimacion, Tarea.estimacion),
    }

    if key in simple:
        return statement, *simple[key]

    if key == "prioridad":
        level = aliased(Prioridad)

        return statement.outerjoin(level, level.id == Tarea.prioridad_id), level.id, level.nivel

    if key == "tipo":
        kind = aliased(TipoTarea)

        return (
            statement.outerjoin(kind, kind.id == Tarea.tipo_id),
            kind.id,
            func.lower(kind.nombre),
        )

    if key == "responsable":
        # Con varios responsables, la tarea va con el primero: no se repite, como en el Tablero.
        first = (
            db.select(TareaResponsable.usuario_id)
            .where(
                TareaResponsable.tarea_id == Tarea.id,
                TareaResponsable.fecha_desasignacion.is_(None),
            )
            .order_by(TareaResponsable.id)
            .limit(1)
            .correlate(Tarea)
            .scalar_subquery()
        )
        person = aliased(User)

        return statement.outerjoin(person, person.id == first), person.id, _by_name(person)

    return _custom_lens(statement, next(f for f in active_fields(project) if f.clave == key))


def _custom_lens(statement, item: CampoPersonalizado) -> tuple:
    row = aliased(ValorCampo)
    statement = statement.outerjoin(
        row, and_(row.tarea_id == Tarea.id, row.campo_id == item.id)
    )
    value = getattr(row, VALUE_COLUMNS[item.tipo])

    if item.tipo == FieldType.LISTA:
        option = aliased(OpcionCampo)

        return statement.outerjoin(option, option.id == value), value, option.orden

    if item.tipo == FieldType.PERSONA:
        person = aliased(User)

        return statement.outerjoin(person, person.id == value), value, _by_name(person)

    if item.tipo in (FieldType.TEXTO, FieldType.ENLACE):
        return statement, value, func.lower(value)

    return statement, value, value


def _by_name(person):
    return func.lower(person.nombre + " " + person.apellido)


def _group_names(project: Proyecto, group: str, values: set):
    """Cómo se llama cada uno de los grupos de `values` y, si lo tiene, su tono."""
    if group == NO_GROUP:
        return {None: (None, None)}

    if group == "estado":
        return {state.id: (state.nombre, state.tono) for state in project.estados_tarea}

    if group in ("prioridad", "tipo"):
        model = Prioridad if group == "prioridad" else TipoTarea
        items = db.session.scalars(db.select(model).where(model.id.in_(values - {None})))
        names = {
            item.id: (item.nombre, item.tono if group == "prioridad" else None) for item in items
        }

        return names | {None: (EMPTY_GROUPS[group], None)}

    if group == "responsable":
        return _people_names(values) | {None: (EMPTY_GROUPS[group], None)}

    item = next(f for f in active_fields(project) if f.clave == group)

    if item.tipo == FieldType.CASILLA:
        return {True: (f"{item.nombre}: sí", None), None: (f"{item.nombre}: no", None)}

    if item.tipo == FieldType.LISTA:
        names = {option.id: (option.nombre, None) for option in item.opciones}
    elif item.tipo == FieldType.PERSONA:
        names = _people_names(values)
    else:
        names = {value: (_plain(value), None) for value in values}

    return names | {None: (f"Sin {item.nombre}", None)}


def _people_names(ids: set) -> dict:
    people = db.session.scalars(db.select(User).where(User.id.in_(ids - {None})))

    return {person.id: (f"{person.nombre} {person.apellido}", None) for person in people}


def _plain(value) -> str:
    if isinstance(value, date):
        return value.strftime("%d-%m-%Y")

    return format_number(value) if isinstance(value, Decimal) else str(value)


def _numbers(project: Proyecto, columns: list[Column], found) -> dict[str, dict]:
    """Los números que se suman: por columna, el de cada tarea."""
    numbers = {
        column.key: {row.id: row.estimacion for row in found if row.estimacion is not None}
        for column in columns
        if column.key == "estimacion"
    }
    keys = {column.custom.id: column.key for column in columns if column.custom and column.numeric}

    if keys:
        numbers |= {key: {} for key in keys.values()}

        for task_id, field_id, number in db.session.execute(
            db.select(ValorCampo.tarea_id, ValorCampo.campo_id, ValorCampo.valor_numero).where(
                ValorCampo.proyecto_id == project.id, ValorCampo.campo_id.in_(keys)
            )
        ):
            numbers[keys[field_id]][task_id] = number

    return numbers


def _totals(numbers: dict[str, dict], ids: list[int]) -> dict[str, str]:
    """La suma de cada columna numérica en esas tareas. Sin ningún número, no hay suma."""
    totals = {}

    for key, by_task in numbers.items():
        values = [by_task[task_id] for task_id in ids if task_id in by_task]

        if values:
            totals[key] = format_number(sum(values))

    return totals


def _rows(
    project: Proyecto, ids: list[int], options: TableOptions, *, user: User, editable: bool
) -> dict[int, TableRow]:
    tasks = db.session.scalars(
        db.select(Tarea)
        .where(Tarea.id.in_(ids))
        .options(*ROW_OPTIONS, *CUSTOM_OPTIONS, joinedload(Tarea.prioridad))
    ).all()
    progress, parents = None, set()

    if any(column.key == "avance" for column in options.columns):
        progress = project_progress(project)
        parents = set(
            db.session.scalars(db.select(Tarea.tarea_padre_id).where(Tarea.tarea_padre_id.in_(ids)))
        )

    calculated = (
        with_calculated_dates(ids)
        if any(column.edit == "dates" for column in options.columns)
        else set()
    )
    found = {}

    for task in tasks:
        can_edit = editable and can_edit_task(user, task)
        found[task.id] = TableRow(
            task,
            can_edit,
            None if progress is None or task.es_hito else progress.percent_of(task.id),
            can_edit and task.id not in parents and not task.terminada,
            can_edit and task.id not in calculated,
        )

    return found
