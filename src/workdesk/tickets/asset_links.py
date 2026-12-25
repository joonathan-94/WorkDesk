"""El vínculo entre tickets y activos (EVO-18; docs/06, RN-188; docs/09, 13 bis.3).

Nada hace commit. Como con los artículos, **vincular se permite también en un ticket cerrado**:
no cambia el ticket (ni su versión ni «Actualizado») y a veces solo al terminar se sabe qué
equipo fallaba. Queda en el historial como evento interno.
"""

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import joinedload

from ..assets.queries import assets_held_by
from ..extensions import db
from ..models import Activo, ActivoAsignacion, Ticket, TicketAsset, TicketEvent
from ..security import can_manage_assets
from .service import TicketRuleError, record_ticket_event
from .versioning import lock_ticket


def list_asset_links(ticket: Ticket) -> list[TicketAsset]:
    """Los activos vinculados, en el orden en que se vincularon, con quién tiene cada uno. Es
    solo del personal: quien llama debe comprobarlo antes."""
    return list(
        db.session.scalars(
            db.select(TicketAsset)
            .options(
                joinedload(TicketAsset.activo)
                .joinedload(Activo.asignacion_vigente)
                .joinedload(ActivoAsignacion.usuario)
            )
            .where(TicketAsset.ticket_id == ticket.id)
            .order_by(TicketAsset.id)
        )
    )


def suggested_assets(ticket: Ticket, links: list[TicketAsset]) -> list[Activo]:
    """Los equipos que tienen ahora los solicitantes del ticket y todavía no están vinculados."""
    linked = {link.activo_id for link in links}
    people = [requester.solicitante_id for requester in ticket.solicitantes_vigentes]

    return [asset for asset in assets_held_by(people) if asset.id not in linked]


def _require(actor) -> None:
    if not can_manage_assets(actor):
        raise PermissionError("No puedes vincular activos a un ticket.")


def _snapshot(asset: Activo) -> dict:
    return {
        "activo_id": asset.id,
        "codigo": asset.codigo,
        "descripcion": asset.descripcion_corta,
    }


def link_asset(ticket: Ticket, asset_id: int, *, actor) -> TicketAsset:
    """Vincula un activo en servicio. Un mismo par, una sola vez."""
    _require(actor)
    lock_ticket(ticket)
    asset = db.session.get(Activo, asset_id)

    if asset is None or not asset.activo:
        raise TicketRuleError("Ese equipo no está disponible.")

    link = TicketAsset(
        ticket_id=ticket.id, activo_id=asset.id, usuario_creacion_id=actor.id
    )

    try:
        with db.session.begin_nested():
            db.session.add(link)
    except IntegrityError as error:
        raise TicketRuleError("Ese equipo ya está vinculado a este ticket.") from error

    record_ticket_event(
        ticket,
        TicketEvent.ACTIVO_VINCULADO,
        actor=actor,
        new_value=_snapshot(asset),
        context={"vinculo_id": link.id},
    )

    return link


def get_asset_link(ticket: Ticket, link_id: int) -> TicketAsset | None:
    return db.session.scalar(
        db.select(TicketAsset)
        .options(joinedload(TicketAsset.activo))
        .where(TicketAsset.id == link_id, TicketAsset.ticket_id == ticket.id)
    )


def unlink_asset(ticket: Ticket, link_id: int, *, actor) -> None:
    """Quita un vínculo; el activo y el ticket no cambian."""
    _require(actor)
    lock_ticket(ticket)
    link = get_asset_link(ticket, link_id)

    if link is None:
        raise TicketRuleError("Ese equipo ya no está vinculado.")

    snapshot = _snapshot(link.activo)
    db.session.delete(link)
    db.session.flush()

    record_ticket_event(
        ticket,
        TicketEvent.ACTIVO_DESVINCULADO,
        actor=actor,
        old_value=snapshot,
        context={"vinculo_id": link_id},
    )
