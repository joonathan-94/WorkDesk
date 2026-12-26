"""Los datos de una tarea: limpia lo que llega del formulario y dice qué está mal en cada campo
(docs/06, RN-193)."""

from datetime import date
from decimal import Decimal

from ..cleaning import normalize_newlines, parse_decimal, parse_int, single_line
from ..extensions import db
from ..formatting import format_number
from ..models import Prioridad, Tarea, TipoTarea
from ..models.tarea import (
    MAX_ESTIMATE,
    MAX_TASK_DESCRIPTION_LENGTH,
    MAX_TASK_TITLE_LENGTH,
)
from ..models.tipo_tarea import MILESTONE_CODE
from ..projects.base import ProjectDataError
from ..query_params import parse_date

FIELDS = (
    "titulo",
    "descripcion",
    "tipo_id",
    "prioridad_id",
    "fecha_inicio",
    "fecha_fin",
    "fecha_fija",
    "estimacion",
)

_CATALOG_FIELDS = {
    "tipo_id": (TipoTarea, "Elige un tipo de la lista."),
    "prioridad_id": (Prioridad, "Elige una prioridad de la lista."),
}


# Fuera de estos años es un error al escribir, y contar sus días laborales no tendría sentido.
FIRST_YEAR, LAST_YEAR = 2000, 2100


def clean_task_data(raw: dict, *, current: Tarea | None = None, has_subtasks=False) -> dict:
    """Los valores limpios de los textos de `raw`, o `ProjectDataError` con cada problema.

    `current` es la tarea que se edita: conserva un tipo o una prioridad que ya tenía aunque se
    hayan desactivado.
    """
    problems: dict[str, str] = {}
    values = _texts(raw, problems)
    values["tipo_id"] = kind = _catalog_item("tipo_id", raw, current, problems)
    values["prioridad_id"] = _catalog_item("prioridad_id", raw, current, problems)
    values["fecha_inicio"] = _day("fecha_inicio", raw, problems)
    values["fecha_fin"] = _day("fecha_fin", raw, problems)
    values["estimacion"] = _estimate(raw, problems)

    if kind is not None and kind.codigo == MILESTONE_CODE:
        _check_milestone(values, has_subtasks, problems)

    start, end = values["fecha_inicio"], values["fecha_fin"]

    if start is not None and end is not None and end < start:
        problems["fecha_fin"] = "El término no puede ser anterior al inicio."

    # Sin fechas no hay nada que fijar.
    values["fecha_fija"] = bool(raw.get("fecha_fija") and (start or end))

    if problems:
        raise ProjectDataError(problems)

    for field in _CATALOG_FIELDS:
        values[field] = None if values[field] is None else values[field].id

    return values


def clean_ticket_task(raw: dict) -> dict:
    """Los datos de una tarea de un ticket: solo su título y su fecha."""
    problems: dict[str, str] = {}
    values = {
        "titulo": _texts(raw, problems)["titulo"],
        "fecha_fin": _day("fecha_fin", raw, problems),
    }

    if problems:
        raise ProjectDataError(problems)

    return values


def _check_milestone(values: dict, has_subtasks: bool, problems: dict) -> None:
    """Un hito es un momento: una sola fecha, sin estimación ni subtareas."""
    if has_subtasks:
        problems["tipo_id"] = "Una tarea con subtareas no puede ser un hito."

    if values["fecha_fin"] is None:
        problems.setdefault("fecha_fin", "Un hito necesita su fecha: escríbela en el término.")

    values["fecha_inicio"] = None
    values["estimacion"] = None
    problems.pop("fecha_inicio", None)
    problems.pop("estimacion", None)


def _texts(raw: dict, problems: dict) -> dict:
    title = single_line(raw.get("titulo"))
    description = normalize_newlines(raw.get("descripcion") or "") or None

    if title is None:
        problems["titulo"] = "Escribe el título de la tarea."
    elif len(title) > MAX_TASK_TITLE_LENGTH:
        problems["titulo"] = f"Máximo {MAX_TASK_TITLE_LENGTH} caracteres."

    if description is not None and len(description) > MAX_TASK_DESCRIPTION_LENGTH:
        problems["descripcion"] = f"Máximo {MAX_TASK_DESCRIPTION_LENGTH} caracteres."

    return {"titulo": title, "descripcion": description}


def _catalog_item(field: str, raw: dict, current: Tarea | None, problems: dict):
    """El registro elegido, si existe y está activo (o es el que la tarea ya tiene)."""
    text = (raw.get(field) or "").strip()

    if not text:
        return None

    model, message = _CATALOG_FIELDS[field]
    value = parse_int(text)
    item = db.session.get(model, value) if value else None

    if item is None or (
        not item.activo and (current is None or getattr(current, field) != item.id)
    ):
        problems[field] = message
        return None

    return item


def _day(field: str, raw: dict, problems: dict) -> date | None:
    text = single_line(raw.get(field))

    if text is None:
        return None

    value = parse_date(text)

    if value is None:
        problems[field] = "Escribe una fecha válida."
    elif not FIRST_YEAR <= value.year <= LAST_YEAR:
        problems[field] = f"Escribe una fecha entre los años {FIRST_YEAR} y {LAST_YEAR}."

    return value


def _estimate(raw: dict, problems: dict) -> Decimal | None:
    text = single_line(raw.get("estimacion"))

    if text is None:
        return None

    value = parse_decimal(text)

    if value is None or not 0 < value <= MAX_ESTIMATE:
        problems["estimacion"] = "Escribe un número mayor que cero, por ejemplo 4 o 2,5."
        return None

    if value != value.quantize(Decimal("0.01")):
        problems["estimacion"] = "Usa como máximo dos decimales."
        return None

    return value


def current_raw(task: Tarea) -> dict:
    """Los datos de la tarea como los escribiría su formulario: para cambiar uno solo."""
    return {
        "titulo": task.titulo,
        "descripcion": task.descripcion,
        "tipo_id": str(task.tipo_id or ""),
        "prioridad_id": str(task.prioridad_id or ""),
        "fecha_inicio": str(task.fecha_inicio or ""),
        "fecha_fin": str(task.fecha_fin or ""),
        "fecha_fija": task.fecha_fija,
        "estimacion": "" if task.estimacion is None else format_number(task.estimacion),
    }


def shown_value(field: str, value):
    """Un valor como se guarda en el historial: con nombres, no con ids."""
    if value is None:
        return None

    if field in _CATALOG_FIELDS:
        return db.session.get(_CATALOG_FIELDS[field][0], value).nombre

    if isinstance(value, bool):
        return "Sí" if value else "No"

    if isinstance(value, date):
        return value.isoformat()

    if isinstance(value, Decimal):
        return format_number(value)

    return value
