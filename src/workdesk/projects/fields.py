"""Los campos personalizados de un proyecto (docs/06, RN-199).

Un campo es de un tipo cerrado, que no cambia después de crearlo, y no hay fórmulas. No se borra:
se archiva y conserva sus valores. Los valores de cada tarea los pone `tasks/custom.py`.
"""

from sqlalchemy import func

from ..audit import AuditAction
from ..cleaning import single_line
from ..extensions import db
from ..models import CampoPersonalizado, FieldType, OpcionCampo, Proyecto, ValorCampo
from ..models.campo import (
    FIELD_TYPE_LABELS,
    MAX_FIELD_NAME_LENGTH,
    MAX_OPTION_NAME_LENGTH,
)
from .base import (
    ProjectDataError,
    ProjectRuleError,
    audit_project,
    flush_unique,
    lock_editable,
)

MAX_FIELDS = 30
MAX_OPTIONS = 100


def active_fields(project: Proyecto) -> list[CampoPersonalizado]:
    return [field for field in project.campos if field.activo]


def tasks_per_field(project: Proyecto) -> dict[int, int]:
    """Cuántas tareas tienen algo en cada campo, por id. Uno sin valores no aparece."""
    return dict(
        db.session.execute(
            db.select(ValorCampo.campo_id, func.count())
            .where(ValorCampo.proyecto_id == project.id)
            .group_by(ValorCampo.campo_id)
        ).all()
    )


def add_field(
    project: Proyecto, name: str | None, kind: str | None, options: str | None, *, actor
) -> CampoPersonalizado:
    """Crea un campo. `options` son las de una lista, una por línea."""
    problems = _name_problems(name)
    names = []

    if kind not in FIELD_TYPE_LABELS:
        problems["tipo"] = "Elige un tipo de la lista."
    elif kind == FieldType.LISTA:
        names = _option_names(options, problems)

        if not names:
            problems.setdefault("nuevas", "Escribe al menos una opción.")

    if problems:
        raise ProjectDataError(problems)

    lock_editable(project)
    _check_room(project)
    field = CampoPersonalizado(
        proyecto_id=project.id,
        nombre=single_line(name),
        tipo=FieldType(kind).value,
        orden=_next_order(project),
        activo=True,
    )

    with db.session.begin_nested():
        db.session.add(field)
        _flush_name()

    _add_options(field, names, start=1)
    _audit(
        project,
        actor,
        new={"campo": field.nombre, "tipo": field.tipo_nombre, "opciones": names or None},
    )

    return field


def update_field(
    project: Proyecto,
    field: CampoPersonalizado,
    name: str | None,
    renamed: dict[int, str],
    options: str | None,
    *,
    actor,
) -> bool:
    """Cambia el nombre y, en una lista, sus opciones: `renamed` trae el texto de cada una (en
    blanco, se quita) y `options`, las que se agregan. `False`, sin auditar, si nada cambió."""
    problems = _name_problems(name)
    new_names = _option_names(options, problems) if field.tipo == FieldType.LISTA else []

    if problems:
        raise ProjectDataError(problems)

    lock_editable(project, field)
    before = _described(field)

    with db.session.begin_nested():
        field.nombre = single_line(name)
        _flush_name()

        if field.tipo == FieldType.LISTA:
            _update_options(field, renamed, new_names)

    after = _described(field)

    if after == before:
        return False

    _audit(project, actor, old=before, new=after)

    return True


def move_field(project: Proyecto, field: CampoPersonalizado, *, up: bool, actor) -> bool:
    """Intercambia el campo con su vecino en uso. `False` si ya está en ese extremo."""
    lock_editable(project, field)
    fields = active_fields(project)

    if field not in fields:
        raise ProjectRuleError("Este campo está archivado.")

    index = fields.index(field)
    target = index + (-1 if up else 1)

    if not 0 <= target < len(fields):
        return False

    other = fields[target]
    old = [f.nombre for f in fields]
    field.orden, other.orden = other.orden, field.orden
    db.session.flush()
    fields[index], fields[target] = other, field
    _audit(project, actor, old={"orden": old}, new={"orden": [f.nombre for f in fields]})

    return True


def archive_field(project: Proyecto, field: CampoPersonalizado, *, actor, reason=None) -> None:
    lock_editable(project, field)

    if not field.activo:
        raise ProjectRuleError("Este campo ya está archivado.")

    field.activo = False
    _audit(project, actor, new={"archivado": field.nombre}, reason=reason)


def restore_field(project: Proyecto, field: CampoPersonalizado, *, actor) -> None:
    lock_editable(project, field)

    if field.activo:
        raise ProjectRuleError("Este campo ya está en uso.")

    _check_room(project)

    try:
        with db.session.begin_nested():
            field.activo = True
            field.orden = _next_order(project)
            _flush_name()
    except ProjectDataError as error:
        raise ProjectRuleError(
            f"No se puede restaurar: ya hay otro campo en uso llamado «{field.nombre}»."
        ) from error

    _audit(project, actor, new={"restaurado": field.nombre})


# --- Opciones de una lista -------------------------------------------------------------------


def _option_names(text: str | None, problems: dict) -> list[str]:
    """Una opción por línea, sin repetir."""
    names = [name for line in (text or "").splitlines() if (name := single_line(line))]

    if any(len(name) > MAX_OPTION_NAME_LENGTH for name in names):
        problems["nuevas"] = f"Cada opción admite hasta {MAX_OPTION_NAME_LENGTH} caracteres."
    elif len(names) > MAX_OPTIONS:
        problems["nuevas"] = f"Una lista admite hasta {MAX_OPTIONS} opciones."
    elif len({name.lower() for name in names}) < len(names):
        problems["nuevas"] = "Hay una opción repetida."

    return names


def _update_options(
    field: CampoPersonalizado, renamed: dict[int, str], new_names: list[str]
) -> None:
    db.session.expire(field, ["opciones"])
    current = field.opciones_vigentes
    kept = {
        option.id: single_line(renamed.get(option.id, option.nombre)) for option in current
    }
    names = [name for name in kept.values() if name] + new_names

    if not names:
        raise ProjectDataError({"nuevas": "Debe quedar al menos una opción."})

    if len(names) > MAX_OPTIONS:
        raise ProjectDataError({"nuevas": f"Una lista admite hasta {MAX_OPTIONS} opciones."})

    if any(len(name) > MAX_OPTION_NAME_LENGTH for name in names):
        raise ProjectDataError(
            {"nuevas": f"Cada opción admite hasta {MAX_OPTION_NAME_LENGTH} caracteres."}
        )

    if len({name.lower() for name in names}) < len(names):
        raise ProjectDataError({"nuevas": "Hay una opción repetida."})

    renames = [option for option in current if kept[option.id] not in (None, option.nombre)]

    # Primero se liberan los nombres: así dos opciones pueden intercambiarlos.
    for option in current:
        option.activo = kept[option.id] is not None and option not in renames

    db.session.flush()

    for option in renames:
        option.nombre = kept[option.id]
        option.activo = True

    _add_options(field, new_names, start=max((o.orden for o in field.opciones), default=0) + 1)


def _add_options(field: CampoPersonalizado, names: list[str], *, start: int) -> None:
    """Una que se había quitado y vuelve a escribirse es la misma: las tareas la conservan."""
    removed = {o.nombre.lower(): o for o in field.opciones if not o.activo}

    for order, name in enumerate(names, start=start):
        option = removed.get(name.lower())

        if option is None:
            db.session.add(
                OpcionCampo(campo_id=field.id, nombre=name, orden=order, activo=True)
            )
        else:
            option.nombre, option.orden, option.activo = name, order, True

    db.session.flush()
    db.session.expire(field, ["opciones"])


# --- Piezas comunes --------------------------------------------------------------------------


def _check_room(project: Proyecto) -> None:
    if len(active_fields(project)) >= MAX_FIELDS:
        raise ProjectRuleError(f"Un proyecto admite hasta {MAX_FIELDS} campos en uso.")


def _next_order(project: Proyecto) -> int:
    return max((field.orden for field in project.campos), default=0) + 1


def _name_problems(name: str | None) -> dict[str, str]:
    name = single_line(name)

    if name is None:
        return {"nombre": "Escribe el nombre del campo."}

    if len(name) > MAX_FIELD_NAME_LENGTH:
        return {"nombre": f"Máximo {MAX_FIELD_NAME_LENGTH} caracteres."}

    return {}


def _described(field: CampoPersonalizado) -> dict:
    data = {"campo": field.nombre}

    if field.tipo == FieldType.LISTA:
        data["opciones"] = [option.nombre for option in field.opciones_vigentes]

    return data


def _flush_name() -> None:
    flush_unique(
        "uq_campos_personalizados_nombre_lower",
        {"nombre": "Ya hay un campo en uso con ese nombre."},
    )


def _audit(project: Proyecto, actor, *, old=None, new=None, reason=None) -> None:
    db.session.expire(project, ["campos"])
    audit_project(
        AuditAction.PROYECTO_CAMPOS_MODIFICADOS,
        project,
        actor,
        old=old,
        new=None if new is None else {k: v for k, v in new.items() if v is not None},
        reason=reason,
    )
