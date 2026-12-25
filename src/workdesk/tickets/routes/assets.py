"""Los activos vinculados a un ticket; solo para el personal (docs/06, RN-188)."""

from flask import abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from flask_wtf import FlaskForm

from ...assets.queries import MAX_SEARCH_LENGTH, AssetFilters, list_assets
from ...query_params import int_arg
from ...security import can_manage_assets, current_actor
from .. import bp
from ..asset_links import (
    get_asset_link,
    link_asset,
    list_asset_links,
    suggested_assets,
    unlink_asset,
)
from .common import run_ticket_operation, visible_ticket_or_404

PAGE_ENDPOINT = "tickets.assets_page"


def _staff_ticket(public_id: str):
    ticket = visible_ticket_or_404(public_id)

    if not can_manage_assets(current_user):
        abort(403)

    return ticket


@bp.get("/<public_id>/assets")
@login_required
def assets_page(public_id: str):
    ticket = _staff_ticket(public_id)
    links = list_asset_links(ticket)
    query = request.args.get("q", "").strip()[:MAX_SEARCH_LENGTH]
    linked = {link.activo_id for link in links}

    return render_template(
        "tickets/assets.html",
        ticket=ticket,
        links=links,
        suggested=suggested_assets(ticket, links),
        query=query,
        query_max=MAX_SEARCH_LENGTH,
        results=(
            [a for a in list_assets(AssetFilters(text=query)).items if a.id not in linked]
            if query
            else []
        ),
        form=FlaskForm(),
    )


@bp.post("/<public_id>/assets/add")
@login_required
def add_ticket_asset(public_id: str):
    ticket = _staff_ticket(public_id)
    # Se vincula desde el detalle o desde la pantalla de gestión: se vuelve a la misma.
    back = "tickets.detail" if request.form.get("volver") == "detalle" else PAGE_ENDPOINT
    asset_id = int_arg("activo", request.form)

    if asset_id is None or not FlaskForm().validate_on_submit():
        flash("No se pudo vincular el equipo.", "error")

        return redirect(url_for(back, public_id=ticket.public_id))

    return run_ticket_operation(
        ticket,
        lambda: link_asset(ticket, asset_id, actor=current_actor()),
        "Equipo vinculado al ticket.",
        back=back,
    )


@bp.route("/<public_id>/assets/<int:link_id>/remove", methods=["GET", "POST"])
@login_required
def remove_ticket_asset(public_id: str, link_id: int):
    ticket = _staff_ticket(public_id)
    link = get_asset_link(ticket, link_id)

    if link is None:
        abort(404)

    form = FlaskForm()

    if form.validate_on_submit():
        return run_ticket_operation(
            ticket,
            lambda: unlink_asset(ticket, link_id, actor=current_actor()),
            "Equipo desvinculado del ticket.",
            back=PAGE_ENDPOINT,
        )

    return render_template("tickets/asset_remove.html", ticket=ticket, link=link, form=form)
