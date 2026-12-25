"""Las etiquetas y los campos propios de cada tarea (docs/06, RN-199).

Quién los define es el proyecto (`projects/labels.py` y `projects/fields.py`). Aquí se valida lo
que llega para una tarea según el tipo de cada campo, se guarda en la columna de ese tipo y se
muestra. Quien llama ya bloqueó el proyecto. Nada hace commit.
"""

from collections.abc import Iterable
from datetime import date
from decimal import Decimal
from urllib.parse import urlsplit

from sqlalchemy import delete
from sqlalchemy.orm import joinedload, selectinload

from ..cleaning import parse_decimal, parse_int, single_line
from ..extensions import db
from ..formatting import format_number
from ..models import (
    CampoPersonalizado,
    FieldType,
    OpcionCampo,
    Proyecto,
    Tarea,
    TareaEtiqueta,
    User,
    ValorCampo,
)
from ..models.campo import (
    MAX_FIELD_LINK_LENGTH,
    MAX_FIELD_NUMBER,
    MAX_FIELD_TEXT_LENGTH,
    VALUE_COLUMNS,
)
from ..projects.base import ProjectDataError, lock_staff
from ..projects.fields import active_fields
from ..projects.labels import active_labels
from ..query_params import parse_date

LINK_SCHEMES = ("http", "https")

# Lo que lleva una casilla marcada en un formulario.
CHECKED = "si"

# Lo que hace falta para mostrar las etiquetas y los campos de varias tareas.
CUSTOM_OPTIONS = (
    selectinload(Tarea.etiquetas),
    selectinload(Tarea.valores).options(
        joinedload(ValorCampo.opcion), joinedload(ValorCampo.usuario)
    ),
)


def custom_field(project: Proyecto, key: str) -> CampoPersonalizado | None:
    """El campo en uso del proyecto que se llama `key` («custom-12»), o None."""
    return next((field for field in active_fields(project) if field.clave == key), None)


# --- Validar ---------------------------------------------------------------------------------


def clean_labels(project: Proyecto, label_ids: Iterable[int]) -> set[int]:
    """Las etiquetas elegidas. Una que no es del proyecto o está archivada es un error."""
    wanted = set(label_ids)

    if wanted - {label.id for label in active_labels(project)}:
        raise ProjectDataError({"etiquetas": "Elige etiquetas de la lista."})

    return wanted


def clean_custom(project: Proyecto, raw: dict[str, str], task: Tarea | None = None) -> dict:
    """El valor de cada campo en uso que viene en `raw`, por su clave: `{campo: valor}`.

    `task` es la tarea que se edita: conserva una opción que se quitó de la lista o una persona
    que ya no está activa, si ya las tenía.
    """
    problems: dict[str, str] = {}
    values = {}

    for field in active_fields(project):
        if field.clave not in raw:
            continue

        text = single_line(raw[field.clave])
        current = None if task is None else value_of_field(task, field)

        try:
            values[field] = None if text is None else _PARSERS[field.tipo](field, text, current)
        except ValueError as error:
            problems[field.clave] = str(error)

    if problems:
        raise ProjectDataError(problems)

    return values


def _text(field, text: str, current) -> str:
    if len(text) > MAX_FIELD_TEXT_LENGTH:
        raise ValueError(f"Máximo {MAX_FIELD_TEXT_LENGTH} caracteres.")

    return text


def _number(field, text: str, current) -> Decimal:
    value = parse_decimal(text)

    if value is None:
        raise ValueError("Escribe un número, por ejemplo 1.500 o 2,5.")

    if abs(value) > MAX_FIELD_NUMBER:
        raise ValueError("El número es demasiado grande.")

    if value != round(value, 4):
        raise ValueError("Usa como máximo cuatro decimales.")

    # Sin esto, «-0» se guardaría con su signo.
    return value + 0


def _date(field, text: str, current) -> date:
    value = parse_date(text)

    if value is None:
        raise ValueError("Escribe una fecha válida.")

    return value


def _option(field: CampoPersonalizado, text: str, current) -> int:
    value = parse_int(text)

    if value is None or (
        value != current and value not in {option.id for option in field.opciones_vigentes}
    ):
        raise ValueError("Elige una opción de la lista.")

    return value


def _person(field, text: str, current) -> int:
    value = parse_int(text)

    if value is None or (value != current and value not in lock_staff({value})):
        raise ValueError("Elige una persona de la lista.")

    return value


def _check(field, text: str, current) -> bool | None:
    if text != CHECKED:
        raise ValueError("Marca o desmarca la casilla.")

    return True


def _link(field, text: str, current) -> str:
    """Solo `http` y `https`: un enlace `javascript:` se ejecutaría al pulsarlo."""
    if len(text) > MAX_FIELD_LINK_LENGTH:
        raise ValueError(f"Máximo {MAX_FIELD_LINK_LENGTH} caracteres.")

    try:
        parts = urlsplit(text)
        valid = parts.scheme in LINK_SCHEMES and bool(parts.hostname) and " " not in text
    except ValueError:
        valid = False

    if not valid:
        raise ValueError("Escribe una dirección que empiece con http:// o https://.")

    return text


_PARSERS = {
    FieldType.TEXTO: _text,
    FieldType.NUMERO: _number,
    FieldType.FECHA: _date,
    FieldType.LISTA: _option,
    FieldType.PERSONA: _person,
    FieldType.CASILLA: _check,
    FieldType.ENLACE: _link,
}


# --- Guardar ---------------------------------------------------------------------------------


def set_labels(task: Tarea, wanted: set[int]) -> tuple[list[str], list[str]] | None:
    """Deja en la tarea esas etiquetas. Devuelve los nombres de antes y de ahora, o None si nada
    cambió. Las archivadas que tenga quedan como están."""
    current = {label.id for label in task.etiquetas}

    if wanted == current:
        return None

    before = [label.nombre for label in task.etiquetas]
    db.session.execute(
        delete(TareaEtiqueta).where(
            TareaEtiqueta.tarea_id == task.id, TareaEtiqueta.etiqueta_id.in_(current - wanted)
        )
    )
    db.session.add_all(
        TareaEtiqueta(tarea_id=task.id, etiqueta_id=label_id, proyecto_id=task.proyecto_id)
        for label_id in sorted(wanted - current)
    )
    db.session.flush()
    db.session.expire(task, ["etiquetas"])

    return before, [label.nombre for label in task.etiquetas]


def set_custom(task: Tarea, values: dict) -> tuple[dict, dict] | None:
    """Guarda los valores que cambian. Devuelve los de antes y los de ahora, como se muestran y
    con el nombre de su campo, o None si nada cambió."""
    changed = [
        field for field, value in values.items() if value != value_of_field(task, field)
    ]

    if not changed:
        return None

    before = {field.nombre: shown_custom(task, field) for field in changed}

    for field in changed:
        row, column = task.valores.get(field.id), VALUE_COLUMNS[field.tipo]

        if values[field] is None:
            db.session.delete(row)
        elif row is None:
            db.session.add(
                ValorCampo(
                    tarea_id=task.id,
                    campo_id=field.id,
                    proyecto_id=task.proyecto_id,
                    **{column: values[field]},
                )
            )
        else:
            setattr(row, column, values[field])

    db.session.flush()

    for field in changed:
        if values[field] is not None and (row := task.valores.get(field.id)):
            db.session.expire(row, ["opcion", "usuario"])

    db.session.expire(task, ["valores"])

    return before, {field.nombre: shown_custom(task, field) for field in changed}


# --- Leer ------------------------------------------------------------------------------------


def value_of_field(task: Tarea, field: CampoPersonalizado):
    """El valor como se guarda, o None."""
    row = task.valores.get(field.id)

    return None if row is None else getattr(row, VALUE_COLUMNS[field.tipo])


def raw_custom(task: Tarea, field: CampoPersonalizado) -> str:
    """El valor como lo escribiría su formulario."""
    value = value_of_field(task, field)

    if value is None:
        return ""

    if field.tipo == FieldType.CASILLA:
        return CHECKED

    return format_number(value) if field.tipo == FieldType.NUMERO else str(value)


def shown_custom(task: Tarea, field: CampoPersonalizado) -> str | None:
    """El valor como se lee en la pantalla y en el historial."""
    row = task.valores.get(field.id)

    if field.tipo == FieldType.CASILLA:
        return "No" if row is None else "Sí"

    return None if row is None else row.texto


def field_options(field: CampoPersonalizado, task: Tarea | None = None) -> list[OpcionCampo]:
    """Las opciones que se ofrecen, y la que la tarea ya tiene aunque se haya quitado."""
    current = None if task is None else value_of_field(task, field)

    return [option for option in field.opciones if option.activo or option.id == current]


def field_people(staff: list[User], rows: Iterable[ValorCampo]) -> list[tuple[int, str]]:
    """El personal activo y quienes ya están en esos valores, aunque su cuenta esté inactiva."""
    people = {user.id: f"{user.nombre} {user.apellido}" for user in staff}

    for row in rows:
        if row.usuario is not None and row.usuario.id not in people:
            people[row.usuario.id] = f"{row.usuario.nombre} {row.usuario.apellido} (inactiva)"

    return list(people.items())
