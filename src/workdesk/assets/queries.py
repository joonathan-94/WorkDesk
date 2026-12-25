"""Lecturas de los activos: el listado del personal, la ficha y los equipos de una persona."""

from dataclasses import dataclass
from datetime import date

from sqlalchemy import func
from sqlalchemy.orm import contains_eager, joinedload, selectinload

from ..extensions import db
from ..formatting import local_day
from ..models import Activo, ActivoAsignacion, Ubicacion, User
from ..search import escape_like
from ..sla.periods import current_time
from ..status_filter import STATUS_ACTIVE, STATUS_INACTIVE
from .lifecycle import cycle_condition

PAGE_SIZE = 20
MAX_SEARCH_LENGTH = 100

ASSIGNED = "asignado"
AVAILABLE = "disponible"
ASSIGNMENT_FILTERS = frozenset({ASSIGNED, AVAILABLE})


@dataclass(frozen=True)
class AssetFilters:
    """Los filtros del listado, ya validados (un valor que no corresponde llega vacío)."""

    text: str = ""
    kind: str = ""
    condition: str = ""
    assignment: str = ""
    location_id: int | None = None
    cycle: str = ""
    status: str = STATUS_ACTIVE

    def params(self) -> dict:
        """Como viajan en la URL, para la paginación."""
        return {
            "q": self.text or None,
            "tipo": self.kind or None,
            "condicion": self.condition or None,
            "asignacion": self.assignment or None,
            "ubicacion": self.location_id,
            "ciclo": self.cycle or None,
            "estado": self.status,
        }


def list_assets(
    filters: AssetFilters, page: int = 1, *, today: date | None = None, per_page: int = PAGE_SIZE
):
    """Una página de activos con quién los tiene y dónde están, en una sola consulta.

    `today` decide el filtro del ciclo de vida: la pantalla pasa el mismo que usa para las
    insignias."""
    statement = (
        db.select(Activo)
        .outerjoin(Activo.asignacion_vigente)
        .outerjoin(ActivoAsignacion.usuario)
        .outerjoin(Activo.ubicacion)
        .options(
            contains_eager(Activo.asignacion_vigente).contains_eager(ActivoAsignacion.usuario),
            contains_eager(Activo.ubicacion),
        )
        .order_by(func.lower(Activo.codigo), Activo.id)
    )
    text = filters.text.strip()[:MAX_SEARCH_LENGTH]

    if text:
        pattern = f"%{escape_like(text)}%"
        statement = statement.where(
            db.or_(
                *(
                    column.ilike(pattern, escape="\\")
                    for column in (
                        Activo.codigo,
                        Activo.marca,
                        Activo.modelo,
                        Activo.numero_serie,
                        Activo.direccion_ip,
                        User.username,
                        User.nombre + " " + User.apellido,
                    )
                )
            )
        )

    if filters.kind:
        statement = statement.where(Activo.tipo == filters.kind)

    if filters.condition:
        statement = statement.where(Activo.estado == filters.condition)

    if filters.location_id is not None:
        statement = statement.where(Activo.ubicacion_id == filters.location_id)

    if filters.cycle:
        statement = statement.where(cycle_condition(filters.cycle, today or local_day(current_time())))

    if filters.assignment == ASSIGNED:
        statement = statement.where(ActivoAsignacion.id.is_not(None))
    elif filters.assignment == AVAILABLE:
        statement = statement.where(ActivoAsignacion.id.is_(None))

    if filters.status == STATUS_ACTIVE:
        statement = statement.where(Activo.activo.is_(True))
    elif filters.status == STATUS_INACTIVE:
        statement = statement.where(Activo.activo.is_(False))

    return db.paginate(
        statement, page=page, per_page=per_page, max_per_page=per_page, error_out=False
    )


def get_asset(asset_id: int) -> Activo | None:
    """Un activo con todas sus asignaciones y las personas de cada una."""
    return db.session.scalar(
        db.select(Activo)
        .where(Activo.id == asset_id)
        .options(
            joinedload(Activo.ubicacion),
            selectinload(Activo.asignaciones).options(
                joinedload(ActivoAsignacion.usuario),
                joinedload(ActivoAsignacion.asignado_por),
                joinedload(ActivoAsignacion.retirado_por),
            ),
        )
    )


def assets_of(user: User) -> list[Activo]:
    """Los activos que tiene ahora una persona. Es lo único que ve quien no es del personal
    (docs/06, RN-186), y solo los suyos."""
    return assets_held_by([user.id])


def assets_held_by(user_ids) -> list[Activo]:
    """Los activos que tienen ahora esas personas, con quién tiene cada uno."""
    return list(
        db.session.scalars(
            db.select(Activo)
            .join(ActivoAsignacion, ActivoAsignacion.activo_id == Activo.id)
            .where(
                ActivoAsignacion.usuario_id.in_(user_ids),
                ActivoAsignacion.fecha_fin.is_(None),
            )
            .options(
                joinedload(Activo.asignacion_vigente).joinedload(ActivoAsignacion.usuario)
            )
            .order_by(func.lower(Activo.codigo))
        )
    )


def list_people() -> list[User]:
    """Las personas que pueden recibir un activo: cualquier cuenta activa."""
    return list(
        db.session.scalars(
            db.select(User)
            .where(User.activo.is_(True))
            .order_by(User.apellido, User.nombre, User.id)
        )
    )


def list_locations(current: Activo | None = None) -> list[Ubicacion]:
    """Las ubicaciones activas, y la que ya tiene el activo aunque se haya desactivado."""
    condition = Ubicacion.activo.is_(True)

    if current is not None and current.ubicacion_id is not None:
        condition = db.or_(condition, Ubicacion.id == current.ubicacion_id)

    return list(
        db.session.scalars(
            db.select(Ubicacion).where(condition).order_by(func.lower(Ubicacion.nombre))
        )
    )
