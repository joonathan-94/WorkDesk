"""Los datos de un proyecto: limpia lo que llega del formulario y dice qué está mal en cada
campo (docs/06, RN-190)."""

from datetime import date

from ..cleaning import normalize_newlines, parse_int, single_line
from ..extensions import db
from ..models import Grupo, Prioridad, ProjectVisibility, Proyecto, TipoProyecto, User
from ..models.proyecto import (
    MAX_PROJECT_GOAL_LENGTH,
    MAX_PROJECT_NAME_LENGTH,
    PROJECT_METHOD_LABELS,
    PROJECT_VISIBILITY_LABELS,
)
from ..query_params import parse_date
from ..security import can_lead_team_projects
from .base import ProjectDataError

FIELDS = (
    "nombre",
    "objetivo",
    "tipo_id",
    "metodologia",
    "prioridad_id",
    "visibilidad",
    "grupo_id",
    "fecha_inicio",
    "fecha_fin",
)

_CATALOG_FIELDS = {
    "tipo_id": (TipoProyecto, "Elige un tipo de la lista."),
    "prioridad_id": (Prioridad, "Elige una prioridad de la lista."),
    "grupo_id": (Grupo, "Elige un grupo de la lista."),
}


def clean_project_data(raw: dict, *, actor: User, current: Proyecto | None = None) -> dict:
    """Los valores limpios de los textos de `raw`, o `ProjectDataError` con cada problema.

    `current` es el proyecto que se edita: conserva un tipo, una prioridad o un grupo que ya
    tenía aunque se hayan desactivado.
    """
    problems: dict[str, str] = {}
    values = _texts(raw, problems)
    values["visibilidad"] = visibility = _visibility(raw, actor, problems)

    for field in _CATALOG_FIELDS:
        values[field] = _catalog_id(field, raw.get(field), current, problems)

    if visibility == ProjectVisibility.PRIVADO:
        # El grupo es solo de un proyecto de equipo: en uno privado no significa nada.
        values["grupo_id"] = None
        problems.pop("grupo_id", None)
    elif values["grupo_id"] is None:
        problems.setdefault("grupo_id", "Elige el grupo del proyecto.")

    start, end = (_day(field, raw.get(field), problems) for field in ("fecha_inicio", "fecha_fin"))
    values.update(fecha_inicio=start, fecha_fin=end)

    if start is not None and end is not None and end < start:
        problems["fecha_fin"] = "El término no puede ser anterior al inicio."

    if problems:
        raise ProjectDataError(problems)

    return values


def _texts(raw: dict, problems: dict) -> dict:
    name = single_line(raw.get("nombre"))
    goal = normalize_newlines(raw.get("objetivo") or "") or None
    method = raw.get("metodologia")

    if name is None:
        problems["nombre"] = "Escribe el nombre del proyecto."
    elif len(name) > MAX_PROJECT_NAME_LENGTH:
        problems["nombre"] = f"Máximo {MAX_PROJECT_NAME_LENGTH} caracteres."

    if goal is not None and len(goal) > MAX_PROJECT_GOAL_LENGTH:
        problems["objetivo"] = f"Máximo {MAX_PROJECT_GOAL_LENGTH} caracteres."

    if method not in PROJECT_METHOD_LABELS:
        problems["metodologia"] = "Elige una forma de trabajo."

    return {"nombre": name, "objetivo": goal, "metodologia": method}


def _visibility(raw: dict, actor: User, problems: dict) -> str:
    visibility = raw.get("visibilidad") or ProjectVisibility.PRIVADO.value

    if visibility not in PROJECT_VISIBILITY_LABELS:
        problems["visibilidad"] = "Elige una opción de la lista."
    elif visibility == ProjectVisibility.DE_EQUIPO and not can_lead_team_projects(actor):
        problems["visibilidad"] = (
            "Solo un Supervisor o un Administrador puede hacer un proyecto de equipo."
        )

    return visibility


def _catalog_id(field: str, raw, current: Proyecto | None, problems: dict) -> int | None:
    """El id elegido, si existe y está activo (o es el que el proyecto ya tiene)."""
    if not (raw or "").strip():
        return None

    model, message = _CATALOG_FIELDS[field]
    value = parse_int(raw)
    item = db.session.get(model, value) if value else None

    if item is None or (
        not item.activo and (current is None or getattr(current, field) != item.id)
    ):
        problems[field] = message
        return None

    return item.id


def _day(field: str, raw, problems: dict) -> date | None:
    text = single_line(raw)

    if text is None:
        return None

    value = parse_date(text)

    if value is None:
        problems[field] = "Escribe una fecha válida."

    return value


def shown_value(field: str, value):
    """Un valor como se guarda en la auditoría: con nombres, no con ids."""
    if value is None:
        return None

    if field in _CATALOG_FIELDS:
        return db.session.get(_CATALOG_FIELDS[field][0], value).nombre

    if isinstance(value, date):
        return value.isoformat()

    labels = {
        "metodologia": PROJECT_METHOD_LABELS,
        "visibilidad": PROJECT_VISIBILITY_LABELS,
    }.get(field)

    return labels[value] if labels else value
