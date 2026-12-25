"""Ayudantes que comparten los módulos de tests de las tareas."""

from datetime import date

from src.workdesk.extensions import db
from src.workdesk.models import (
    FieldType,
    Notificacion,
    ProjectHistory,
    Proyecto,
    Tarea,
    TaskCategory,
    TipoTarea,
)
from src.workdesk.projects.fields import add_field
from src.workdesk.projects.labels import add_label
from src.workdesk.tasks import service
from tests.project_helpers import who

MONDAY = date(2026, 11, 9)


def new_task(
    team,
    project,
    title="Revisar la red",
    *,
    by="tec",
    to=(),
    parent=None,
    label_ids=(),
    custom=None,
    **changes,
):
    task = service.create_task(
        project,
        {"titulo": title, **changes},
        actor=who(team, by),
        assignee_ids=[team[key]["id"] for key in to],
        parent=parent,
        label_ids=label_ids,
        custom=custom,
    )
    db.session.commit()

    return task


def new_label(team, project, name, tone="blue", *, by="tec"):
    label = add_label(project, {"nombre": name, "tono": tone}, actor=who(team, by))
    db.session.commit()

    return label


def new_field(team, project, name, kind=FieldType.TEXTO, options="", *, by="tec"):
    field = add_field(project, name, kind, options, actor=who(team, by))
    db.session.commit()

    return field


def state_of(project, category) -> int:
    return next(s.id for s in project.estados_tarea if s.activo and s.categoria == category)


def move(team, task, category=TaskCategory.HECHA, *, by="tec"):
    """Lleva la tarea al primer estado de esa categoría y devuelve el aviso, si lo hay."""
    warning = service.change_state(task, state_of(task.proyecto, category), actor=who(team, by))
    db.session.commit()

    return warning


def update(team, task, *, by="tec", to=None, version=None, **changes) -> bool:
    """Guarda la tarea como lo haría su formulario, con `changes` encima de lo que tiene."""
    raw = {
        "titulo": task.titulo,
        "descripcion": task.descripcion,
        "tipo_id": str(task.tipo_id or ""),
        "prioridad_id": str(task.prioridad_id or ""),
        "fecha_inicio": str(task.fecha_inicio or ""),
        "fecha_fin": str(task.fecha_fin or ""),
        "estimacion": str(task.estimacion or ""),
        **changes,
    }
    assignees = (
        [a.usuario_id for a in task.responsables_vigentes]
        if to is None
        else [team[key]["id"] for key in to]
    )
    changed = service.update_task(
        task,
        raw,
        actor=who(team, by),
        assignee_ids=assignees,
        expected_version=version or task.version,
    )
    db.session.commit()

    return changed


def milestone_type() -> str:
    return str(db.session.scalar(db.select(TipoTarea.id).where(TipoTarea.codigo == "HITO")))


def assignees(task) -> list[str]:
    return [a.usuario.username for a in task.responsables_vigentes]


def events(project=None) -> list[ProjectHistory]:
    statement = db.select(ProjectHistory).order_by(ProjectHistory.id)

    if project is not None:
        statement = statement.where(ProjectHistory.proyecto_id == project.id)

    return list(db.session.scalars(statement))


def event_names(project=None) -> list[str]:
    return [entry.tipo_evento for entry in events(project)]


def notices(team, key) -> list[Notificacion]:
    return list(
        db.session.scalars(
            db.select(Notificacion)
            .where(Notificacion.usuario_id == team[key]["id"])
            .order_by(Notificacion.id)
        )
    )


def notice_types(team, key) -> list[str]:
    return [notice.tipo_evento for notice in notices(team, key)]


def load_task(number) -> Tarea:
    return db.session.scalar(db.select(Tarea).where(Tarea.public_id == number))


def load_project(number) -> Proyecto:
    return db.session.scalar(db.select(Proyecto).where(Proyecto.public_id == number))
