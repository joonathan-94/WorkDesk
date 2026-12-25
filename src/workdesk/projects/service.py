"""Alta, edición, estado, archivo y eliminación de un proyecto (docs/06, RN-190 y RN-192)."""

from dataclasses import dataclass

from sqlalchemy import delete
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import IntegrityError

from ..audit import AuditAction
from ..cleaning import clean_optional_reason, clean_required_reason
from ..extensions import db
from ..formatting import local_day
from ..models import (
    CampoPersonalizado,
    EstadoTareaProyecto,
    Etiqueta,
    OpcionCampo,
    ProjectRole,
    ProjectState,
    ProjectVisibility,
    Proyecto,
    ProyectoFavorito,
    ProyectoMiembro,
    User,
    VistaGuardada,
)
from ..models.proyecto import FINISHED_PROJECT_STATES
from ..sla.periods import current_time
from .base import (
    ProjectDataError,
    ProjectRuleError,
    audit_project,
    lock_project,
    lock_staff,
    require_editable,
)
from .history import has_content
from .members import TEAM_LEAD_MESSAGE, check_team_leads, open_membership
from .states import add_default_states
from .validation import clean_project_data, shown_value


class ProjectConflictError(ProjectRuleError):
    """Otra persona cambió el proyecto mientras tanto."""


@dataclass(frozen=True)
class ProjectAction:
    """Un cambio de estado: desde cuáles se puede, a cuál lleva y cómo se cuenta."""

    slug: str
    label: str
    icon: str
    sources: tuple[ProjectState, ...]
    target: ProjectState
    message: str
    done: str
    needs_reason: bool = False


_FINISHABLE = (ProjectState.EN_CURSO, ProjectState.EN_PAUSA)

ACTIONS = {
    action.slug: action
    for action in (
        ProjectAction(
            "start",
            "Empezar",
            "play-fill",
            (ProjectState.PLANIFICADO,),
            ProjectState.EN_CURSO,
            "El proyecto pasa a «En curso» y queda anotado el día en que empezó.",
            "El proyecto está en curso.",
        ),
        ProjectAction(
            "resume",
            "Reanudar",
            "play-fill",
            (ProjectState.EN_PAUSA,),
            ProjectState.EN_CURSO,
            "El proyecto vuelve a «En curso».",
            "El proyecto está otra vez en curso.",
        ),
        ProjectAction(
            "reopen",
            "Reabrir",
            "arrow-counterclockwise",
            FINISHED_PROJECT_STATES,
            ProjectState.EN_CURSO,
            "El proyecto vuelve a «En curso» y se puede cambiar otra vez.",
            "El proyecto se reabrió.",
        ),
        ProjectAction(
            "complete",
            "Completar",
            "check2-circle",
            _FINISHABLE,
            ProjectState.COMPLETADO,
            "El proyecto queda terminado y no admite cambios. Se puede reabrir.",
            "El proyecto quedó completado.",
        ),
        ProjectAction(
            "pause",
            "Poner en pausa",
            "pause-fill",
            (ProjectState.EN_CURSO,),
            ProjectState.EN_PAUSA,
            "El proyecto queda detenido hasta que alguien lo reanude.",
            "El proyecto quedó en pausa.",
        ),
        ProjectAction(
            "cancel",
            "Cancelar proyecto",
            "x-circle",
            (ProjectState.PLANIFICADO, *_FINISHABLE),
            ProjectState.CANCELADO,
            "El proyecto no se hará. Se conserva todo, no admite cambios y se puede reabrir.",
            "El proyecto quedó cancelado.",
            needs_reason=True,
        ),
    )
}


def available_actions(project: Proyecto) -> list[ProjectAction]:
    """Los cambios de estado posibles ahora. Archivado no admite ninguno."""
    if project.archivado:
        return []

    return [action for action in ACTIONS.values() if project.estado in action.sources]


# --- Alta y edición -------------------------------------------------------------------------


def create_project(raw: dict, *, actor: User, member_ids: list[int]) -> Proyecto:
    """Crea un proyecto con los textos de `raw`. Quien lo crea queda como Responsable."""
    values = clean_project_data(raw, actor=actor)
    invited = set(member_ids) - {actor.id}
    people = lock_staff(invited)

    if len(people) != len(invited):
        raise ProjectDataError({"miembros": "Elige personas de la lista."})

    project = Proyecto(**values, usuario_creacion_id=actor.id)
    db.session.add(project)
    db.session.flush()
    add_default_states(project)
    open_membership(project, actor, ProjectRole.RESPONSABLE.value, actor=actor)

    for user in people.values():
        open_membership(project, user, ProjectRole.MIEMBRO.value, actor=actor)

    db.session.flush()
    audit_project(
        AuditAction.PROYECTO_CREADO,
        project,
        actor,
        new={
            **{k: shown_value(k, v) for k, v in values.items() if v is not None},
            "miembros": sorted(user.username for user in people.values()),
        },
    )

    return project


def update_project(
    project: Proyecto, raw: dict, *, actor: User, expected_version: int | None
) -> bool:
    """Cambia los datos. `False`, sin auditar, si nada cambió."""
    lock_project(project)
    require_editable(project)

    if project.version != expected_version:
        raise ProjectConflictError(
            "Otra persona cambió este proyecto mientras lo editabas. No se guardó nada: "
            "revisa los datos actuales y vuelve a intentarlo."
        )

    values = clean_project_data(raw, actor=actor, current=project)
    changed = {field: v for field, v in values.items() if getattr(project, field) != v}

    if not changed:
        return False

    if (
        changed.get("visibilidad") == ProjectVisibility.DE_EQUIPO
        and not check_team_leads(project)
    ):
        raise ProjectDataError({"visibilidad": TEAM_LEAD_MESSAGE})

    old = {field: shown_value(field, getattr(project, field)) for field in changed}

    for field, value in changed.items():
        setattr(project, field, value)

    _touch(project, actor)
    audit_project(
        AuditAction.PROYECTO_MODIFICADO,
        project,
        actor,
        old=old,
        new={field: shown_value(field, value) for field, value in changed.items()},
    )

    return True


# --- Estado y archivo -----------------------------------------------------------------------


def change_state(project: Proyecto, action: ProjectAction, *, actor: User, reason=None) -> None:
    """Único camino que cambia el estado y las fechas reales."""
    if action.needs_reason:
        reason = clean_required_reason(reason, ProjectRuleError, "Escribe el motivo.")
    else:
        reason = clean_optional_reason(reason, ProjectRuleError)

    lock_project(project)

    if action not in available_actions(project):
        raise ProjectRuleError("El proyecto cambió y esa acción ya no corresponde.")

    today = local_day(current_time())
    old = project.estado_nombre
    project.estado = action.target.value

    if action.target == ProjectState.EN_CURSO and project.fecha_inicio_real is None:
        project.fecha_inicio_real = today

    project.fecha_fin_real = today if project.terminado else None
    project.motivo_cancelacion = reason if action.needs_reason else None
    _touch(project, actor)
    audit_project(
        AuditAction.PROYECTO_ESTADO_CAMBIADO,
        project,
        actor,
        old={"estado": old},
        new={"estado": project.estado_nombre},
        reason=reason,
    )


def set_archived(project: Proyecto, archived: bool, *, actor: User, reason=None) -> None:
    """Archiva o desarchiva. No cambia el estado del proyecto."""
    reason = clean_optional_reason(reason, ProjectRuleError)
    lock_project(project)

    if project.archivado == archived:
        raise ProjectRuleError(
            "El proyecto ya está archivado." if archived else "El proyecto no está archivado."
        )

    # Los dos valores antes de tocar el proyecto: leer uno podría escribir el otro a medias.
    moment, actor_id = (current_time(), actor.id) if archived else (None, None)
    project.fecha_archivado, project.usuario_archivado_id = moment, actor_id
    _touch(project, actor)
    audit_project(
        AuditAction.PROYECTO_ARCHIVADO if archived else AuditAction.PROYECTO_DESARCHIVADO,
        project,
        actor,
        reason=reason,
    )


# --- Eliminar un proyecto vacío -------------------------------------------------------------


HAS_CONTENT_MESSAGE = (
    "El proyecto ya tuvo contenido y no se puede eliminar: cancélalo o archívalo."
)


def delete_project(project: Proyecto, *, actor: User, reason=None) -> None:
    """Elimina un proyecto sin contenido con toda su configuración (RN-192).

    Es la única eliminación física del módulo. Las tablas con contenido apuntan al proyecto con
    `ON DELETE RESTRICT`: la base de datos la rechaza aunque alguien agregara algo en ese momento.
    """
    reason = clean_optional_reason(reason, ProjectRuleError)
    lock_project(project)

    if has_content(project):
        raise ProjectRuleError(HAS_CONTENT_MESSAGE)

    audit_project(
        AuditAction.PROYECTO_ELIMINADO,
        project,
        actor,
        old={
            "estado": project.estado_nombre,
            "miembros": sorted(m.usuario.username for m in project.miembros_vigentes),
        },
        reason=reason,
    )

    try:
        with db.session.begin_nested():
            fields = db.select(CampoPersonalizado.id).where(
                CampoPersonalizado.proyecto_id == project.id
            )
            db.session.execute(
                delete(OpcionCampo)
                .where(OpcionCampo.campo_id.in_(fields))
                .execution_options(synchronize_session=False)
            )

            for model in (
                ProyectoFavorito,
                ProyectoMiembro,
                EstadoTareaProyecto,
                Etiqueta,
                CampoPersonalizado,
                VistaGuardada,
            ):
                db.session.execute(
                    delete(model)
                    .where(model.proyecto_id == project.id)
                    .execution_options(synchronize_session=False)
                )

            db.session.execute(
                delete(Proyecto)
                .where(Proyecto.id == project.id)
                .execution_options(synchronize_session=False)
            )
    except IntegrityError as error:
        raise ProjectRuleError(HAS_CONTENT_MESSAGE) from error


# --- Favoritos ------------------------------------------------------------------------------


def set_favorite(project: Proyecto, favorite: bool, *, user: User) -> None:
    """Marca o desmarca el proyecto. Repetirlo no cambia nada."""
    if favorite:
        db.session.execute(
            insert(ProyectoFavorito)
            .values(usuario_id=user.id, proyecto_id=project.id)
            .on_conflict_do_nothing()
        )
    else:
        db.session.execute(
            delete(ProyectoFavorito).where(
                ProyectoFavorito.usuario_id == user.id,
                ProyectoFavorito.proyecto_id == project.id,
            )
        )


# --- Piezas comunes -------------------------------------------------------------------------


def _touch(project: Proyecto, actor: User) -> None:
    project.version += 1
    project.mark_modified(actor)
    db.session.flush()
