"""Lecturas de los proyectos: cuáles ve cada persona, la portada y sus cifras."""

from dataclasses import dataclass, replace
from datetime import date

from sqlalchemy import and_, case, false, func, or_, true
from sqlalchemy.orm import joinedload, selectinload

from ..extensions import db
from ..models import (
    Grupo,
    GrupoSupervisor,
    Prioridad,
    ProjectHistory,
    ProjectRole,
    ProjectState,
    ProjectVisibility,
    Proyecto,
    ProyectoFavorito,
    ProyectoMiembro,
    Role,
    TipoProyecto,
    User,
)
from ..models.proyecto import FINISHED_PROJECT_STATES
from ..search import escape_like
from ..security import (
    STAFF_ROLES,
    RoleCode,
    can_lead_team_projects,
    can_use_projects,
    has_any_role,
)

PAGE_SIZE = 12
MAX_SEARCH_LENGTH = 100

OPEN_STATES = tuple(state for state in ProjectState if state not in FINISHED_PROJECT_STATES)

VIEWS = {
    "abiertos": "Abiertos",
    "responsable": "Soy responsable",
    "favoritos": "Favoritos",
    "atrasados": "Atrasados",
    "terminados": "Terminados",
    "archivados": "Archivados",
    "todos": "Todos",
}
DEFAULT_VIEW = "abiertos"


def _participates(user, *conditions):
    return db.exists().where(
        ProyectoMiembro.proyecto_id == Proyecto.id,
        ProyectoMiembro.usuario_id == user.id,
        ProyectoMiembro.fecha_fin.is_(None),
        *conditions,
    ).correlate(Proyecto)


def visible_projects_condition(user):
    """Condición SQL con los proyectos que `user` puede ver.

    Es el mismo criterio que la política `can_view_project`; un test comprueba que coinciden.
    Si se cambia uno hay que cambiar el otro.
    """
    if has_any_role(user, RoleCode.ADMINISTRADOR):
        return true()

    if not can_use_projects(user):
        return false()

    return or_(_participates(user), _supervises(user))


def managed_projects_condition(user):
    """Los proyectos que `user` gestiona: el equivalente de `can_manage_project`."""
    if has_any_role(user, RoleCode.ADMINISTRADOR):
        return true()

    if not can_use_projects(user):
        return false()

    leads = _participates(user, ProyectoMiembro.rol == ProjectRole.RESPONSABLE.value)

    if not can_lead_team_projects(user):
        leads = and_(leads, Proyecto.visibilidad != ProjectVisibility.DE_EQUIPO.value)

    return or_(leads, _supervises(user))


def _supervises(user):
    if not has_any_role(user, RoleCode.SUPERVISOR):
        return false()

    return and_(
        Proyecto.visibilidad == ProjectVisibility.DE_EQUIPO.value,
        db.exists().where(
            GrupoSupervisor.grupo_id == Proyecto.grupo_id,
            GrupoSupervisor.supervisor_id == user.id,
            GrupoSupervisor.fecha_fin.is_(None),
        ),
    )


def editable_project_condition():
    """Los que admiten cambios: ni terminados ni archivados."""
    return and_(Proyecto.fecha_archivado.is_(None), _open())


def projects_for_new_tasks(user) -> list[Proyecto]:
    """Donde `user` puede crear tareas ahora (`can_create_task`)."""
    return list(
        db.session.scalars(
            db.select(Proyecto)
            .where(
                or_(managed_projects_condition(user), _participates(user))
                if can_use_projects(user)
                else false(),
                editable_project_condition(),
            )
            .order_by(func.lower(Proyecto.nombre), Proyecto.id)
        )
    )


@dataclass(frozen=True)
class ProjectFilters:
    """Los filtros de la portada, ya validados (un valor que no corresponde llega vacío)."""

    view: str = DEFAULT_VIEW
    text: str = ""
    state: str = ""
    method: str = ""
    visibility: str = ""
    type_id: int | None = None
    lead_id: int | None = None

    @property
    def narrowed(self) -> bool:
        """Si hay algún filtro además de la vista."""
        return self != ProjectFilters(view=self.view)

    def params(self, **changes) -> dict:
        """Como viajan en la URL, para los enlaces y la paginación."""
        chosen = replace(self, **changes)

        return {
            "vista": chosen.view if chosen.view != DEFAULT_VIEW else None,
            "q": chosen.text or None,
            "estado": chosen.state or None,
            "metodologia": chosen.method or None,
            "visibilidad": chosen.visibility or None,
            "tipo": chosen.type_id,
            "responsable": chosen.lead_id,
        }


def _open():
    return Proyecto.estado.in_([state.value for state in OPEN_STATES])


def _late(today: date):
    return and_(_open(), Proyecto.fecha_fin < today)


def _view_condition(view: str, user, today: date):
    current = Proyecto.fecha_archivado.is_(None)

    return {
        "abiertos": and_(current, _open()),
        "responsable": and_(
            current, _participates(user, ProyectoMiembro.rol == ProjectRole.RESPONSABLE.value)
        ),
        "favoritos": and_(current, _is_favorite(user)),
        "atrasados": and_(current, _late(today)),
        "terminados": and_(current, ~_open()),
        "archivados": ~current,
        "todos": current,
    }[view]


def _is_favorite(user):
    return db.exists().where(
        ProyectoFavorito.proyecto_id == Proyecto.id, ProyectoFavorito.usuario_id == user.id
    )


def list_projects(user, filters: ProjectFilters, page: int = 1, *, today: date):
    """Una página de la portada: primero los favoritos y después los que están en curso."""
    statement = (
        db.select(Proyecto)
        .where(visible_projects_condition(user), _view_condition(filters.view, user, today))
        .options(
            joinedload(Proyecto.tipo),
            selectinload(Proyecto.miembros_vigentes).joinedload(ProyectoMiembro.usuario),
        )
        .order_by(
            _is_favorite(user).desc(),
            case(
                {state.value: order for order, state in enumerate(_STATE_ORDER)},
                value=Proyecto.estado,
            ),
            Proyecto.fecha_fin.asc().nulls_last(),
            Proyecto.id.desc(),
        )
    )
    text = filters.text.strip()[:MAX_SEARCH_LENGTH]

    if text:
        pattern = f"%{escape_like(text)}%"
        statement = statement.where(
            or_(
                Proyecto.nombre.ilike(pattern, escape="\\"),
                Proyecto.objetivo.ilike(pattern, escape="\\"),
                func.concat("P-", Proyecto.public_id).ilike(escape_like(text), escape="\\"),
            )
        )

    if filters.state:
        statement = statement.where(Proyecto.estado == filters.state)

    if filters.method:
        statement = statement.where(Proyecto.metodologia == filters.method)

    if filters.visibility:
        statement = statement.where(Proyecto.visibilidad == filters.visibility)

    if filters.type_id is not None:
        statement = statement.where(Proyecto.tipo_id == filters.type_id)

    if filters.lead_id is not None:
        statement = statement.where(
            db.exists().where(
                ProyectoMiembro.proyecto_id == Proyecto.id,
                ProyectoMiembro.usuario_id == filters.lead_id,
                ProyectoMiembro.rol == ProjectRole.RESPONSABLE.value,
                ProyectoMiembro.fecha_fin.is_(None),
            )
        )

    return db.paginate(
        statement, page=page, per_page=PAGE_SIZE, max_per_page=PAGE_SIZE, error_out=False
    )


_STATE_ORDER = (
    ProjectState.EN_CURSO,
    ProjectState.PLANIFICADO,
    ProjectState.EN_PAUSA,
    ProjectState.COMPLETADO,
    ProjectState.CANCELADO,
)


@dataclass(frozen=True)
class ProjectTotals:
    active: int
    planned: int
    paused: int
    late: int


def project_totals(user, *, today: date) -> ProjectTotals:
    """Las cifras de la portada, sobre los proyectos que ve esa persona y no están archivados."""

    def count(condition):
        return func.count().filter(condition)

    row = db.session.execute(
        db.select(
            count(Proyecto.estado == ProjectState.EN_CURSO.value),
            count(Proyecto.estado == ProjectState.PLANIFICADO.value),
            count(Proyecto.estado == ProjectState.EN_PAUSA.value),
            count(_late(today)),
        ).where(visible_projects_condition(user), Proyecto.fecha_archivado.is_(None))
    ).one()

    return ProjectTotals(*row)


def latest_event_id(project: Proyecto, task=None) -> int:
    """El último evento del historial del proyecto, o de una de sus tareas; 0 si no hay. Todo lo
    que cambia lo que se ve deja un evento, así que otro número significa que hay algo nuevo.

    Sirve el id y no la fecha: los cambios de un proyecto pasan de a uno (`base.lock_project`), y
    el id se toma ya con el turno.
    """
    of = (
        ProjectHistory.proyecto_id == project.id
        if task is None
        else ProjectHistory.tarea_id == task.id
    )

    return db.session.scalar(db.select(func.max(ProjectHistory.id)).where(of)) or 0


def favorite_ids(user, projects) -> set[int]:
    return set(
        db.session.scalars(
            db.select(ProyectoFavorito.proyecto_id).where(
                ProyectoFavorito.usuario_id == user.id,
                ProyectoFavorito.proyecto_id.in_([project.id for project in projects]),
            )
        )
    )


def get_project(public_id: int) -> Proyecto | None:
    """Un proyecto con lo que muestran sus pantallas. No comprueba permisos."""
    return db.session.scalar(
        db.select(Proyecto)
        .where(Proyecto.public_id == public_id)
        .options(
            joinedload(Proyecto.tipo),
            joinedload(Proyecto.prioridad),
            joinedload(Proyecto.grupo),
            selectinload(Proyecto.miembros_vigentes)
            .joinedload(ProyectoMiembro.usuario)
            .joinedload(User.rol),
        )
    )


# --- Opciones de los formularios ------------------------------------------------------------


def list_staff() -> list[User]:
    """Las personas que pueden participar en un proyecto: el personal con la cuenta activa."""
    return list(
        db.session.scalars(
            db.select(User)
            .join(User.rol)
            .where(User.activo.is_(True), Role.codigo.in_(STAFF_ROLES))
            .order_by(User.apellido, User.nombre, User.id)
        )
    )


def list_leads(user) -> list[User]:
    """Los Responsables de los proyectos que ve `user`, para el filtro."""
    return list(
        db.session.scalars(
            db.select(User)
            .where(
                User.id.in_(
                    db.select(ProyectoMiembro.usuario_id)
                    .join(Proyecto, Proyecto.id == ProyectoMiembro.proyecto_id)
                    .where(
                        ProyectoMiembro.rol == ProjectRole.RESPONSABLE.value,
                        ProyectoMiembro.fecha_fin.is_(None),
                        visible_projects_condition(user),
                    )
                )
            )
            .order_by(User.apellido, User.nombre, User.id)
        )
    )


def _choices(model, current_id: int | None, *order):
    """Lo activo de un catálogo, y lo que el proyecto ya tiene aunque se haya desactivado."""
    condition = model.activo.is_(True)

    if current_id is not None:
        condition = or_(condition, model.id == current_id)

    return list(db.session.scalars(db.select(model).where(condition).order_by(*order)))


def list_types(current_id: int | None = None) -> list[TipoProyecto]:
    return _choices(
        TipoProyecto,
        current_id,
        TipoProyecto.orden.asc().nulls_last(),
        func.lower(TipoProyecto.nombre),
    )


def list_priorities(current_id: int | None = None) -> list[Prioridad]:
    return _choices(Prioridad, current_id, Prioridad.nivel)


def list_groups(current_id: int | None = None) -> list[Grupo]:
    return _choices(Grupo, current_id, func.lower(Grupo.nombre))
