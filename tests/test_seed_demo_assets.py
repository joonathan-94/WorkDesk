"""El inventario de demostración (`seed-demo-assets`)."""

from datetime import date, datetime, timedelta

import pytest

from src.workdesk.assets.lifecycle import cycles_of
from src.workdesk.assets.service import create_asset, retire_asset
from src.workdesk.extensions import db
from src.workdesk.formatting import app_zone, local_day, start_of_local_day
from src.workdesk.models import (
    Activo,
    ActivoAsignacion,
    AdminAuditLog,
    TicketAsset,
    User,
)
from src.workdesk.seeds import (
    DemoAssetsError,
    seed_demo_assets,
    seed_demo_users,
    seed_roles,
)
from src.workdesk.seeds.demo_assets import _handover, _months_after, _raw
from src.workdesk.seeds.demo_assets_data import DEMO_ASSETS
from src.workdesk.seeds.demo_tickets_data import DEMO_TICKETS
from tests.conftest import NOW
from tests.test_assets_service import raw


def by_code() -> dict[str, Activo]:
    return {asset.codigo: asset for asset in db.session.scalars(db.select(Activo))}


def test_the_data_points_to_tickets_that_exist_and_repeats_nothing():
    keys = {ticket.clave for ticket in DEMO_TICKETS}
    linked = [key for item in DEMO_ASSETS for key in item.tickets]

    assert set(linked) <= keys
    assert len(linked) == len(set(linked))
    assert len({item.code for item in DEMO_ASSETS}) == len(DEMO_ASSETS)
    assert len({item.serial for item in DEMO_ASSETS}) == len(DEMO_ASSETS)
    addresses = [item.ip for item in DEMO_ASSETS if item.ip]
    assert len(set(addresses)) == len(addresses)


@pytest.mark.parametrize("start", [date(2026, 12, 25), date(2028, 2, 27)])
def test_every_story_is_in_order_whatever_day_it_is_loaded(app, start):
    # Un año entero de días de carga: los fines de semana y los meses cortos corren las fechas.
    with app.app_context():
        for offset in range(366):
            today = start + timedelta(days=offset)

            for item in DEMO_ASSETS:
                moments = [start_of_local_day(date.fromisoformat(_raw(item, {}, today)["fecha_entrega"]))]

                for holder in item.holders:
                    moments.append(_handover(today, holder.since))

                    if holder.until is not None:
                        moments.append(_handover(today, holder.until))

                if item.retired is not None:
                    moments.append(_handover(today, item.retired))

                assert moments == sorted(moments), (item.code, today)
                assert moments[-1].date() < today, (item.code, today)


def test_months_are_added_across_years_and_short_months():
    assert _months_after(date(2026, 1, 31), 1) == date(2026, 2, 28)
    assert _months_after(date(2026, 3, 15), -3) == date(2025, 12, 15)
    assert _months_after(date(2026, 12, 25), 12) == date(2027, 12, 25)


def test_the_inventory_shows_every_situation_and_is_idempotent(app, seeded):
    with app.app_context():
        today = local_day(NOW)
        first = seed_demo_assets(NOW)
        audited = db.session.scalar(db.select(db.func.count(AdminAuditLog.id)))
        second = seed_demo_assets(NOW)
        assets = by_code()
        cycles = cycles_of(assets.values(), today)
        review = {code for code, asset in assets.items() if cycles[asset.id].needs_review}
        due = {code for code, asset in assets.items() if cycles[asset.id].warranty_due}

        assert (first.created, first.skipped) == (len(DEMO_ASSETS), 0)
        assert first.linked == sum(len(item.tickets) for item in DEMO_ASSETS)
        assert first.warnings == []
        # La segunda vez no crea, no vincula y no deja más auditoría.
        assert (second.created, second.skipped, second.linked) == (0, len(DEMO_ASSETS), 0)
        assert db.session.scalar(db.select(db.func.count(AdminAuditLog.id))) == audited

        assert review == {"NB-0104", "NB-0106", "IMP-0401", "SRV-0801"}
        assert cycles[assets["IMP-0401"].id].many_tickets
        assert due == {"MON-0301", "RED-0702"}
        assert {asset.estado for asset in assets.values()} == {
            "OPERATIVO", "EN_REPARACION", "EXTRAVIADO",
        }
        assert {code for code, asset in assets.items() if not asset.activo} == {"NB-0111", "IMP-0390"}
        assert assets["NB-0112"].asignacion_vigente is None


def test_the_deliveries_keep_their_dates_and_their_reasons(app, seeded):
    with app.app_context():
        seed_demo_assets(NOW)
        history = by_code()["NB-0102"].asignaciones

        assert [item.usuario.username for item in history] == ["sebastian.vargas", "constanza.herrera"]
        assert history[1].motivo_retiro == "Cambio de puesto"
        assert history[1].fecha_fin == history[0].fecha_inicio
        assert history[0].fecha_fin is None
        assert timedelta(days=299) < NOW - history[0].fecha_inicio < timedelta(days=304)

        for assignment in db.session.scalars(db.select(ActivoAsignacion)):
            local = assignment.fecha_inicio.astimezone(app_zone())
            assert (local.weekday() < 5, local.hour) == (True, 10)


def test_without_the_demo_tickets_it_loads_the_inventory_and_explains_what_is_missing(app, seeded_roles):
    with app.app_context():
        seed_demo_users("ContraseñaDemo123!")
        result = seed_demo_assets()

        assert (result.created, result.linked) == (len(DEMO_ASSETS), 0)
        assert len(result.warnings) == 2 and "seed-demo-tickets" in result.warnings[0]


def test_the_tickets_loaded_later_are_linked_the_next_time_except_to_a_retired_asset(app, seeded):
    with app.app_context():
        seed_demo_assets(NOW)
        keeper = db.session.scalar(db.select(User).where(User.username == "marcela.rojas"))
        db.session.execute(db.delete(TicketAsset))
        retire_asset(by_code()["IMP-0401"], actor=keeper)
        db.session.commit()

        assert seed_demo_assets(NOW).linked == sum(
            len(item.tickets) for item in DEMO_ASSETS if item.code != "IMP-0401"
        )


def test_it_needs_the_demo_users(app, seeded_roles):
    with app.app_context(), pytest.raises(DemoAssetsError, match="ejecuta antes seed-demo"):
        seed_demo_assets()


def test_a_serial_number_already_in_the_inventory_leaves_nothing_loaded(app, seeded_roles):
    with app.app_context():
        seed_demo_users("ContraseñaDemo123!")
        keeper = db.session.scalar(db.select(User).where(User.username == "marcela.rojas"))
        create_asset(raw(codigo="PROPIO-1", numero_serie=DEMO_ASSETS[5].serial.lower()), actor=keeper)
        db.session.commit()

        with pytest.raises(DemoAssetsError, match="número de serie"):
            seed_demo_assets()

        assert list(by_code()) == ["PROPIO-1"]


def test_the_command_reports_and_refuses_production(app):
    with app.app_context():
        seed_roles()
        seed_demo_users("ContraseñaDemo123!")

    runner = app.test_cli_runner()
    result = runner.invoke(args=["seed-demo-assets"])

    assert result.exit_code == 0
    assert f"Activos demo creados: {len(DEMO_ASSETS)}." in result.output

    app.config["APP_ENV"] = "production"
    result = runner.invoke(args=["seed-demo-assets"])

    assert result.exit_code != 0
    assert "producción" in result.output


def test_the_handover_is_a_working_morning(app):
    with app.app_context():
        # El 25 de diciembre de 2026 es viernes: dos días antes del domingo 27.
        assert _handover(date(2026, 12, 27), 0) == datetime(2026, 12, 25, 10, tzinfo=app_zone())
        assert _handover(date(2026, 12, 28), 0) == datetime(2026, 12, 28, 10, tzinfo=app_zone())
