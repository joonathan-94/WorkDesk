"""Las etiquetas de un proyecto (docs/06, RN-199).

Las define quien gestiona el proyecto y las usa quien edita cada tarea (`tasks/custom.py`). Una
etiqueta no se borra: se archiva, y al restaurarla vuelve a estar en las mismas tareas.
"""

from sqlalchemy import func

from ..audit import AuditAction
from ..cleaning import single_line
from ..extensions import db
from ..models import Etiqueta, Proyecto, TareaEtiqueta
from ..models.etiqueta import MAX_LABEL_NAME_LENGTH
from ..models.tone import STATE_TONES
from .base import (
    ProjectDataError,
    ProjectRuleError,
    audit_project,
    flush_unique,
    lock_editable,
)

MAX_LABELS = 50


def active_labels(project: Proyecto) -> list[Etiqueta]:
    return [label for label in project.etiquetas if label.activo]


def tasks_per_label(project: Proyecto) -> dict[int, int]:
    """Cuántas tareas tiene cada etiqueta, por id. Una sin tareas no aparece."""
    return dict(
        db.session.execute(
            db.select(TareaEtiqueta.etiqueta_id, func.count())
            .where(TareaEtiqueta.proyecto_id == project.id)
            .group_by(TareaEtiqueta.etiqueta_id)
        ).all()
    )


def add_label(project: Proyecto, raw: dict, *, actor) -> Etiqueta:
    values = _clean(raw)
    lock_editable(project)
    _check_room(project)
    label = Etiqueta(proyecto_id=project.id, activo=True, **values)

    with db.session.begin_nested():
        db.session.add(label)
        _flush_name()

    _audit(project, actor, new={"etiqueta": label.nombre})

    return label


def update_label(project: Proyecto, label: Etiqueta, raw: dict, *, actor) -> bool:
    """Cambia nombre y tono. `False`, sin auditar, si nada cambió."""
    values = _clean(raw)
    lock_editable(project, label)
    changed = {field: v for field, v in values.items() if getattr(label, field) != v}

    if not changed:
        return False

    # Si solo cambió el tono, basta con decir de cuál se trata.
    old = {"etiqueta": label.nombre} if "nombre" in changed else None

    with db.session.begin_nested():
        for field, value in changed.items():
            setattr(label, field, value)

        _flush_name()

    _audit(project, actor, old=old, new={"etiqueta": label.nombre})

    return True


def archive_label(project: Proyecto, label: Etiqueta, *, actor, reason=None) -> None:
    lock_editable(project, label)

    if not label.activo:
        raise ProjectRuleError("Esta etiqueta ya está archivada.")

    label.activo = False
    _audit(project, actor, new={"archivado": label.nombre}, reason=reason)


def restore_label(project: Proyecto, label: Etiqueta, *, actor) -> None:
    lock_editable(project, label)

    if label.activo:
        raise ProjectRuleError("Esta etiqueta ya está en uso.")

    _check_room(project)

    try:
        with db.session.begin_nested():
            label.activo = True
            _flush_name()
    except ProjectDataError as error:
        raise ProjectRuleError(
            f"No se puede restaurar: ya hay otra etiqueta en uso llamada «{label.nombre}»."
        ) from error

    _audit(project, actor, new={"restaurado": label.nombre})


def _check_room(project: Proyecto) -> None:
    if len(active_labels(project)) >= MAX_LABELS:
        raise ProjectRuleError(f"Un proyecto admite hasta {MAX_LABELS} etiquetas en uso.")


def _clean(raw: dict) -> dict:
    problems: dict[str, str] = {}
    name = single_line(raw.get("nombre"))

    if name is None:
        problems["nombre"] = "Escribe el nombre de la etiqueta."
    elif len(name) > MAX_LABEL_NAME_LENGTH:
        problems["nombre"] = f"Máximo {MAX_LABEL_NAME_LENGTH} caracteres."

    if raw.get("tono") not in STATE_TONES:
        problems["tono"] = "Elige uno de los tonos de la lista."

    if problems:
        raise ProjectDataError(problems)

    return {"nombre": name, "tono": raw["tono"]}


def _flush_name() -> None:
    flush_unique(
        "uq_etiquetas_nombre_lower", {"nombre": "Ya hay una etiqueta en uso con ese nombre."}
    )


def _audit(project: Proyecto, actor, *, old=None, new=None, reason=None) -> None:
    db.session.expire(project, ["etiquetas"])
    audit_project(
        AuditAction.PROYECTO_ETIQUETAS_MODIFICADAS,
        project,
        actor,
        old=old,
        new=new,
        reason=reason,
    )
