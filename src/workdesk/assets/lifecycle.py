"""El ciclo de vida de un activo: cuánto falla, si conviene reemplazarlo y qué vence (EVO-19;
docs/06, RN-189).

Un activo se marca **«revisar reemplazo»** si cumplió su vida útil estimada o si acumuló
`ASSET_REVIEW_TICKETS` tickets en los últimos 12 meses. Un ticket cerrado como duplicado no
cuenta: es la misma falla dos veces. De un activo dado de baja o extraviado no se marca ni se
avisa nada.

La marca existe dos veces, como condición SQL (el filtro del listado y los avisos) y en Python
(lo que muestra cada fila); los tests comprueban que coinciden.
"""

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date, datetime, timedelta

from sqlalchemy import Date, cast, false, func, update
from sqlalchemy.orm import joinedload

from .. import settings
from ..configuration import value_of
from ..extensions import db
from ..formatting import app_zone, start_of_local_day
from ..models import Activo, MotivoCierre, Ticket, TicketAsset
from ..models.activo import AssetCondition
from ..models.motivo_cierre import DUPLICATE_CLOSE_REASON

REVIEW_WINDOW = timedelta(days=365)

# Los valores del filtro «Ciclo de vida» del listado.
CYCLE_REVIEW = "revisar"
CYCLE_WARRANTY = "garantia"
CYCLE_FILTERS = {
    CYCLE_REVIEW: "Revisar reemplazo",
    CYCLE_WARRANTY: "Garantía por vencer",
}


def local_day(now: datetime) -> date:
    return now.astimezone(app_zone()).date()


# --- En SQL ---------------------------------------------------------------------------------


def life_end():
    """La fecha en que se cumple la vida útil (`Activo.fin_vida_util`); NULL si no se sabe."""
    return cast(Activo.fecha_entrega + func.make_interval(0, Activo.vida_util_meses), Date)


def _watched():
    return db.and_(Activo.activo.is_(True), Activo.estado != AssetCondition.EXTRAVIADO.value)


def _life_over(today: date):
    return db.and_(_watched(), life_end() <= today)


def _warranty_due(today: date):
    days = value_of(settings.ASSET_WARRANTY_NOTICE_DAYS)

    if days == 0:
        return false()

    return db.and_(
        _watched(), Activo.fecha_fin_garantia.between(today, today + timedelta(days=days))
    )


def _counted_tickets():
    """El JOIN con los tickets que cuentan como una falla del equipo."""
    return (
        db.select(TicketAsset)
        .join(Ticket, Ticket.id == TicketAsset.ticket_id)
        .outerjoin(MotivoCierre, MotivoCierre.id == Ticket.motivo_cierre_id)
        .where(MotivoCierre.codigo.is_distinct_from(DUPLICATE_CLOSE_REASON))
    )


def _is_recent(today: date):
    return Ticket.fecha_creacion >= start_of_local_day(today - REVIEW_WINDOW)


def cycle_condition(cycle: str, today: date):
    """La condición de cada opción de `CYCLE_FILTERS`."""
    if cycle == CYCLE_WARRANTY:
        return _warranty_due(today)

    threshold = value_of(settings.ASSET_REVIEW_TICKETS)

    if threshold == 0:
        return _life_over(today)

    recent = (
        _counted_tickets()
        .with_only_columns(func.count(TicketAsset.id))
        .where(TicketAsset.activo_id == Activo.id, _is_recent(today))
        .correlate(Activo)
        .scalar_subquery()
    )

    return db.or_(_life_over(today), db.and_(_watched(), recent >= threshold))


# --- Lo que se muestra ----------------------------------------------------------------------


@dataclass(frozen=True)
class AssetCycle:
    """La situación de un activo hoy."""

    # Tickets que cuentan: en total y en los últimos 12 meses.
    tickets: int = 0
    recent_tickets: int = 0
    # Días que pasan, en promedio, entre un ticket y el siguiente; None con menos de dos.
    days_between: int | None = None
    many_tickets: bool = False
    life_over: bool = False
    warranty_due: bool = False
    warranty_over: bool = False

    @property
    def needs_review(self) -> bool:
        return self.many_tickets or self.life_over


def cycles_of(assets: Iterable[Activo], today: date) -> dict[int, AssetCycle]:
    """La situación de cada activo, con una sola consulta para todos."""
    assets = list(assets)
    rows = db.session.execute(
        _counted_tickets()
        .with_only_columns(
            TicketAsset.activo_id,
            func.count(TicketAsset.id),
            func.count(TicketAsset.id).filter(_is_recent(today)),
            func.min(Ticket.fecha_creacion),
            func.max(Ticket.fecha_creacion),
        )
        .where(TicketAsset.activo_id.in_([asset.id for asset in assets]))
        .group_by(TicketAsset.activo_id)
    )
    counted = {asset_id: values for asset_id, *values in rows}

    return {
        asset.id: _cycle(asset, today, *counted.get(asset.id, (0, 0, None, None)))
        for asset in assets
    }


def _cycle(asset: Activo, today: date, total: int, recent: int, first, last) -> AssetCycle:
    threshold = value_of(settings.ASSET_REVIEW_TICKETS)
    warning = timedelta(days=value_of(settings.ASSET_WARRANTY_NOTICE_DAYS))
    watched = asset.activo and asset.estado != AssetCondition.EXTRAVIADO
    end, warranty = asset.fin_vida_util, asset.fecha_fin_garantia

    return AssetCycle(
        tickets=total,
        recent_tickets=recent,
        days_between=round((last - first) / timedelta(days=total - 1)) if total > 1 else None,
        many_tickets=watched and 0 < threshold <= recent,
        life_over=watched and end is not None and end <= today,
        warranty_due=bool(
            watched and warranty and warning and today <= warranty <= today + warning
        ),
        warranty_over=warranty is not None and warranty < today,
    )


def list_asset_tickets(asset: Activo, page: int = 1, per_page: int = 10):
    """Una página de los tickets vinculados al activo, del más reciente al más antiguo. Es solo
    del personal, que ve todos los tickets: quien llama debe comprobarlo antes."""
    return db.paginate(
        db.select(Ticket)
        .join(TicketAsset, TicketAsset.ticket_id == Ticket.id)
        .options(
            joinedload(Ticket.estado),
            joinedload(Ticket.prioridad),
            joinedload(Ticket.motivo_cierre),
        )
        .where(TicketAsset.activo_id == asset.id)
        .order_by(Ticket.fecha_creacion.desc(), Ticket.id.desc()),
        page=page,
        per_page=per_page,
        max_per_page=per_page,
        error_out=False,
    )


# --- Los avisos -----------------------------------------------------------------------------


def claim_life_over(today: date) -> list[Activo]:
    """Los activos cuya vida útil se cumplió y de los que todavía no se avisó; los deja
    marcados. No hace commit: la marca y el aviso se confirman juntos."""
    return _claim(_life_over(today), life_end(), Activo.vida_util_avisada)


def claim_warranty_due(today: date) -> list[Activo]:
    """Lo mismo, con la garantía que termina dentro del plazo de aviso."""
    return _claim(_warranty_due(today), Activo.fecha_fin_garantia, Activo.garantia_avisada)


def _claim(condition, due, mark) -> list[Activo]:
    # Una fila que alguien está editando, o que ya tomó otro planificador, se salta: la recoge
    # la siguiente pasada si todavía corresponde.
    assets = list(
        db.session.scalars(
            db.select(Activo)
            .where(condition, mark.is_distinct_from(due))
            .order_by(func.lower(Activo.codigo))
            .with_for_update(skip_locked=True, key_share=True, of=Activo)
            .execution_options(populate_existing=True)
        )
    )

    # No es un cambio de la ficha: ni la versión ni «Modificado» se tocan.
    if assets:
        db.session.execute(
            update(Activo)
            .where(Activo.id.in_([asset.id for asset in assets]))
            .values({mark: due})
            .execution_options(synchronize_session=False)
        )

    return assets
