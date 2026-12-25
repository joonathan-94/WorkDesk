"""El ciclo de vida de los activos (`v1.2.0`, entrega 4; EVO-19; docs/06, RN-189)."""

from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

import pytest

from src.workdesk import scheduler, settings
from src.workdesk.assets.lifecycle import (
    CYCLE_FILTERS,
    CYCLE_REVIEW,
    CYCLE_WARRANTY,
    claim_life_over,
    cycle_condition,
    cycles_of,
    life_end,
)
from src.workdesk.assets.service import create_asset, retire_asset, update_asset
from src.workdesk.extensions import db
from src.workdesk.models import (
    Activo,
    Notificacion,
    NotificationEvent,
    TicketAsset,
    User,
)
from src.workdesk.notifications.preferences import save_disabled_keys
from tests.relation_helpers import duplicate
from tests.test_assets_service import raw
from tests.ticket_helpers import (
    login,
    make_ticket,
    plain_text,
    set_created,
    ticket_by_public_id,
)

TODAY = date(2026, 12, 25)
NOW = datetime(2026, 12, 25, 12, tzinfo=ZoneInfo("America/Santiago"))
E = NotificationEvent


@pytest.fixture()
def team(make_user, catalog):
    return {
        "tecnico": make_user("TECNICO", "tecnico")["id"],
        "supervisor": make_user("SUPERVISOR", "supervisor")["id"],
        "admin": make_user("ADMINISTRADOR", "jefa")["id"],
        "ana": make_user("SOLICITANTE", "ana")["id"],
    }


@pytest.fixture()
def context(app):
    with app.app_context():
        yield app


def new_asset(team, code="NB-1", **data) -> Activo:
    asset = create_asset(raw(codigo=code, **data), actor=db.session.get(User, team["tecnico"]))
    db.session.commit()

    return asset


def with_tickets(app, catalog, team, asset, *days_ago) -> list[str]:
    """Un ticket vinculado al activo por cada antigüedad, en días."""
    numbers = []

    for days in days_ago:
        number = make_ticket(app, catalog, team["ana"])
        set_created(app, number, NOW - timedelta(days=days))
        db.session.add(
            TicketAsset(
                ticket_id=ticket_by_public_id(number).id,
                activo_id=asset.id,
                usuario_creacion_id=team["tecnico"],
            )
        )
        numbers.append(number)

    db.session.commit()

    return numbers


def cycle(asset):
    return cycles_of([asset], TODAY)[asset.id]


def notices():
    return db.session.scalars(db.select(Notificacion).order_by(Notificacion.id)).all()


# --- La marca y la frecuencia ---------------------------------------------------------------


@pytest.mark.parametrize(
    ("delivered", "months", "expected"),
    [
        ("2026-01-15", 36, date(2029, 1, 15)),
        ("2026-01-31", 1, date(2026, 2, 28)),
        ("2027-08-31", 6, date(2028, 2, 29)),
        ("2025-12-10", 12, date(2026, 12, 10)),
        ("2026-11-30", 1, date(2026, 12, 30)),
    ],
)
def test_the_end_of_life_is_the_same_in_python_and_in_postgresql(context, team, delivered, months, expected):
    asset = new_asset(team, fecha_entrega=delivered, vida_util_meses=str(months))

    assert asset.fin_vida_util == expected
    assert db.session.scalar(db.select(life_end()).where(Activo.id == asset.id)) == expected


def test_an_absurd_end_of_life_does_not_break_the_record(context, team):
    asset = new_asset(team, fecha_entrega="9998-12-31", vida_util_meses="600")

    assert asset.fin_vida_util == date.max


def test_the_frequency_ignores_duplicates_and_old_tickets_do_not_mark(context, catalog, team):
    asset = new_asset(team)
    numbers = with_tickets(context, catalog, team, asset, 500, 365, 100, 0)
    found = cycle(asset)

    assert (found.tickets, found.recent_tickets, found.days_between) == (4, 3, 167)
    assert found.many_tickets and found.needs_review and not found.life_over

    duplicate(numbers[2], numbers[3], team["supervisor"])
    db.session.commit()
    found = cycle(asset)

    assert (found.tickets, found.recent_tickets) == (3, 2)
    assert not found.needs_review


def test_a_single_ticket_has_no_frequency(context, catalog, team):
    asset = new_asset(team)
    with_tickets(context, catalog, team, asset, 10)

    assert cycle(asset).days_between is None


@pytest.mark.parametrize("threshold", [0, 1, 3])
@pytest.mark.parametrize("warning", [0, 30])
def test_the_filter_finds_exactly_what_each_row_shows(context, catalog, team, threshold, warning):
    """La misma regla está en SQL (el filtro y los avisos) y en Python (la insignia)."""
    context.config[settings.ASSET_REVIEW_TICKETS.key] = threshold
    context.config[settings.ASSET_WARRANTY_NOTICE_DAYS.key] = warning
    old = {"fecha_entrega": "2023-12-25", "vida_util_meses": "36"}
    almost = {"fecha_entrega": "2023-12-26", "vida_util_meses": "36"}
    new_asset(team, "VIDA-CUMPLIDA", **old)
    new_asset(team, "VIDA-MANANA", **almost)
    new_asset(team, "SIN-DATOS")
    new_asset(team, "EXTRAVIADO", estado="EXTRAVIADO", fecha_fin_garantia="2026-12-30", **old)
    retired = new_asset(team, "BAJA", fecha_fin_garantia="2026-12-30", **old)

    for code, day in (("G-AYER", "2026-12-24"), ("G-HOY", "2026-12-25"), ("G-30", "2027-01-24"), ("G-31", "2027-01-25")):
        new_asset(team, code, fecha_fin_garantia=day)

    for code, ages in (("T-1", [5]), ("T-3", [1, 2, 365]), ("T-VIEJOS", [1, 2, 366])):
        with_tickets(context, catalog, team, new_asset(team, code), *ages)

    with_tickets(context, catalog, team, retired, 1, 2, 3)
    retire_asset(retired, actor=db.session.get(User, team["supervisor"]))
    db.session.commit()

    assets = db.session.scalars(db.select(Activo)).all()
    cycles = cycles_of(assets, TODAY)

    def by_sql(name):
        return set(db.session.scalars(db.select(Activo.codigo).where(cycle_condition(name, TODAY))))

    review = {a.codigo for a in assets if cycles[a.id].needs_review}
    warranty = {a.codigo for a in assets if cycles[a.id].warranty_due}

    assert set(CYCLE_FILTERS) == {CYCLE_REVIEW, CYCLE_WARRANTY}
    assert by_sql(CYCLE_REVIEW) == review
    assert by_sql(CYCLE_WARRANTY) == warranty
    assert review == {"VIDA-CUMPLIDA"} | {0: set(), 1: {"T-1", "T-3", "T-VIEJOS"}, 3: {"T-3"}}[threshold]
    assert warranty == ({"G-HOY", "G-30"} if warning else set())


# --- Los avisos -----------------------------------------------------------------------------


def test_supervision_is_told_once_and_the_notice_opens_the_asset(context, client, team):
    asset = new_asset(team, marca="Dell", fecha_entrega="2023-12-25", vida_util_meses="36")
    before = (asset.version, asset.fecha_modificacion)

    assert scheduler.run_asset_notices(NOW) == (1, 0)
    assert scheduler.run_asset_notices(NOW) == (0, 0)

    found = notices()

    assert {n.usuario_id for n in found} == {team["supervisor"], team["admin"]}
    assert {n.tipo_evento for n in found} == {E.ACTIVO_VIDA_UTIL_CUMPLIDA}
    assert found[0].mensaje == (
        "NB-1 (Notebook Dell) cumplió su vida útil estimada el 25-12-2026: conviene revisar su "
        "reemplazo."
    )
    assert found[0].activo_id == asset.id
    db.session.refresh(asset)
    assert (asset.version, asset.fecha_modificacion) == before


def test_many_assets_are_a_single_notice(context, team):
    for number in range(5):
        new_asset(team, f"NB-{number}", fecha_fin_garantia="2027-01-10")

    assert scheduler.run_asset_notices(NOW) == (5, 0)

    found = notices()

    assert len(found) == 2 and found[0].activo_id is None
    assert found[0].mensaje == (
        "La garantía de 5 activos está por terminar: NB-0, NB-1, NB-2 y 2 más."
    )


def test_a_corrected_date_is_announced_again(context, team):
    asset = new_asset(team, fecha_fin_garantia="2026-12-30")
    actor = db.session.get(User, team["tecnico"])
    scheduler.run_asset_notices(NOW)

    update_asset(asset, raw(codigo="NB-1", marca="Dell", fecha_fin_garantia="2026-12-30"), actor=actor, expected_version=1)
    db.session.commit()
    assert scheduler.run_asset_notices(NOW) == (0, 0)

    update_asset(asset, raw(codigo="NB-1", fecha_fin_garantia="2027-12-30"), actor=actor, expected_version=2)
    db.session.commit()
    assert scheduler.run_asset_notices(NOW) == (0, 0)
    assert scheduler.run_asset_notices(NOW + timedelta(days=350)) == (1, 0)


def test_a_failure_leaves_nothing_marked_and_does_not_stop_the_other_notice(context, team, monkeypatch):
    new_asset(team, fecha_entrega="2020-01-01", vida_util_meses="12", fecha_fin_garantia="2026-12-30")

    def broken(_assets):
        raise RuntimeError("falla de prueba")

    with monkeypatch.context() as patch:
        patch.setattr(scheduler, "notify_assets_life_over", broken)
        assert scheduler.run_asset_notices(NOW) == (1, 1)

    assert scheduler.run_asset_notices(NOW) == (1, 0)


def test_two_schedulers_do_not_announce_the_same_asset(context, team):
    """El segundo se salta lo que el primero tiene tomado y, al confirmarse, ya está marcado."""
    asset_id = new_asset(team, fecha_entrega="2020-01-01", vida_util_meses="12").id

    assert [asset.id for asset in claim_life_over(TODAY)] == [asset_id]

    with context.app_context():
        assert claim_life_over(TODAY) == []
        db.session.rollback()

    db.session.commit()

    with context.app_context():
        assert claim_life_over(TODAY) == []


def test_the_administrator_can_turn_the_notices_off(context, team):
    save_disabled_keys(
        ["ACTIVO_VIDA_UTIL_CUMPLIDA:ADMINISTRADORES"], actor=db.session.get(User, team["admin"])
    )
    new_asset(team, fecha_entrega="2020-01-01", vida_util_meses="12")
    scheduler.run_asset_notices(NOW)

    assert [n.usuario_id for n in notices()] == [team["supervisor"]]


def test_a_whole_pass_includes_the_asset_notices(app, context, team):
    new_asset(team, fecha_entrega="2020-01-01", vida_util_meses="12")
    result = scheduler.run_once()

    assert (result.assets, result.failures) == (1, 0)


# --- Las pantallas --------------------------------------------------------------------------


def test_the_record_shows_its_tickets_and_why_it_should_be_reviewed(app, client, make_user, catalog, team):
    with app.app_context():
        asset = new_asset(team, fecha_entrega="2020-01-31", vida_util_meses="1", fecha_fin_garantia="2021-01-31")
        asset_id = asset.id
        numbers = [make_ticket(app, catalog, team["ana"]) for _ in range(12)]

        for number in numbers:
            db.session.add(
                TicketAsset(
                    ticket_id=ticket_by_public_id(number).id,
                    activo_id=asset_id,
                    usuario_creacion_id=team["tecnico"],
                )
            )

        db.session.commit()
        duplicate(numbers[0], numbers[1], team["supervisor"])
        db.session.commit()

    login(client, make_user("TECNICO", "otra"))
    page = plain_text(client.get(f"/assets/{asset_id}"))
    second = plain_text(client.get(f"/assets/{asset_id}?page=2"))

    assert "cumplió su vida útil estimada y tuvo 11 tickets en los últimos 12 meses" in page
    assert "29-02-2020 (cumplida)" in page and "31-01-2021 (vencida)" in page
    assert "Los cerrados como duplicados no se cuentan" in page
    assert f"#{numbers[-1]}" in page and f"#{numbers[0]} Problema" not in page
    assert f"#{numbers[0]} Problema" in second and "Duplicado" in second


def test_the_listing_filters_what_needs_attention(app, client, make_user, team):
    with app.app_context():
        new_asset(team, "VIEJO", fecha_entrega="2020-01-01", vida_util_meses="12")
        new_asset(team, "NUEVO")

    login(client, make_user("TECNICO", "otra"))
    listing = plain_text(client.get("/assets?ciclo=revisar"))

    assert "VIEJO" in listing and "NUEVO" not in listing and "1 activo" in listing
    assert "2 activos" in plain_text(client.get("/assets?ciclo=inventado"))


@pytest.mark.parametrize(
    ("codes", "target"), [(["A"], "/assets/{id}"), (["A", "B"], "/assets?ciclo=revisar")]
)
def test_opening_a_notice_leads_to_the_asset_or_to_the_filtered_list(app, client, make_user, team, codes, target):
    boss = make_user("SUPERVISOR", "otra_jefa")

    with app.app_context():
        ids = [new_asset(team, code, fecha_entrega="2020-01-01", vida_util_meses="12").id for code in codes]
        scheduler.run_asset_notices(NOW)
        notice = next(n.id for n in notices() if n.usuario_id == boss["id"])

    login(client, boss)
    listing = client.get("/notifications").get_data(as_text=True)
    response = client.post(f"/notifications/{notice}/open")

    assert f"/notifications/{notice}/open" in listing
    assert response.headers["Location"] == target.format(id=ids[0])
