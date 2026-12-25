"""Las reglas de los activos y sus asignaciones (`v1.2.0`, entrega 1; docs/06, RN-186)."""

import threading

import pytest
from sqlalchemy.exc import IntegrityError

from src.workdesk.assets.queries import AssetFilters, assets_of, get_asset, list_assets
from src.workdesk.assets.service import (
    REASSIGNED_REASON,
    AssetConflictError,
    assign_asset,
    create_asset,
    restore_asset,
    retire_asset,
    return_asset,
    update_asset,
)
from src.workdesk.assets.validation import (
    FIELDS,
    AssetDataError,
    AssetRuleError,
    clean_asset_data,
)
from src.workdesk.extensions import db
from src.workdesk.models import Activo, ActivoAsignacion, AdminAuditLog, Ubicacion, User
from src.workdesk.models.activo import AssetAssignmentImmutableError


def raw(**overrides) -> dict:
    return {
        **dict.fromkeys(FIELDS, ""),
        "codigo": "NB-001",
        "tipo": "PORTATIL",
        "estado": "OPERATIVO",
        **overrides,
    }


@pytest.fixture()
def people(app, make_user):
    ids = {
        "actor": make_user("TECNICO", "tecnico")["id"],
        "ana": make_user("SOLICITANTE", "ana", nombre="Ana", apellido="Rojas")["id"],
        "beto": make_user("SOLICITANTE", "beto", nombre="Beto", apellido="Soto")["id"],
        "inactiva": make_user("SOLICITANTE", "inactiva", activo=False)["id"],
    }

    with app.app_context():
        yield {name: db.session.get(User, user_id) for name, user_id in ids.items()}


def assign(asset, person, actor, seen=None):
    return assign_asset(asset, person.id, actor=actor, seen_assignment_id=seen)


def actions() -> list[str]:
    return list(db.session.scalars(db.select(AdminAuditLog.accion).order_by(AdminAuditLog.id)))


# --- Los datos de la ficha ------------------------------------------------------------------


def test_the_texts_are_cleaned_and_converted():
    values = clean_asset_data(
        raw(
            codigo="  NB   001 ",
            direccion_ip=" 192.168.1.25 ",
            fecha_entrega="2026-01-15",
            fecha_fin_garantia="2028-01-15",
            vida_util_meses="48",
            observaciones="uno\r\ndos",
        )
    )

    assert values["codigo"] == "NB 001"
    assert values["direccion_ip"] == "192.168.1.25"
    assert values["fecha_entrega"].isoformat() == "2026-01-15"
    assert values["vida_util_meses"] == 48
    assert values["observaciones"] == "uno\ndos"
    assert values["marca"] is None and values["ubicacion_id"] is None


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("codigo", "   "),
        ("codigo", "x" * 51),
        ("tipo", ""),
        ("tipo", "NAVE"),
        ("estado", "ROTO"),
        ("direccion_ip", "300.1.1.1"),
        ("direccion_ip", "fe80::1%eth0"),
        ("ubicacion_id", "norte"),
        ("fecha_entrega", "15/01/2026"),
        ("fecha_entrega", "0001-01-01"),
        ("vida_util_meses", "0"),
        ("vida_util_meses", "4,5"),
        ("vida_util_meses", "601"),
        ("observaciones", "x" * 1001),
    ],
)
def test_a_wrong_value_is_reported_next_to_its_field(field, value):
    with pytest.raises(AssetDataError) as error:
        clean_asset_data(raw(**{field: value}))

    assert set(error.value.problems) == {field}


def test_every_problem_is_reported_at_once():
    with pytest.raises(AssetDataError) as error:
        clean_asset_data(
            raw(codigo="", tipo="", fecha_entrega="2026-02-01", fecha_fin_garantia="2026-01-01")
        )

    assert set(error.value.problems) == {"codigo", "tipo", "fecha_fin_garantia"}


# --- Alta y edición -------------------------------------------------------------------------


def test_creating_an_asset_audits_what_was_written(app, people):
    location = Ubicacion(nombre="Casa matriz")
    db.session.add(location)
    db.session.flush()
    asset = create_asset(
        raw(marca="Dell", ubicacion_id=str(location.id), fecha_entrega="2026-01-15"),
        actor=people["actor"],
    )
    db.session.commit()
    entry = db.session.scalar(db.select(AdminAuditLog))

    assert asset.descripcion_corta == "Notebook Dell"
    assert (entry.accion, entry.entidad_tipo, entry.entidad_id, entry.detalle) == (
        "ACTIVO_CREADO",
        "activo",
        asset.id,
        "NB-001",
    )
    assert entry.valor_nuevo["ubicacion_id"] == "Casa matriz"
    assert entry.valor_nuevo["fecha_entrega"] == "2026-01-15"


@pytest.mark.parametrize(
    ("field", "first", "second"),
    [("codigo", "NB-001", "nb-001"), ("numero_serie", "ABC123", "abc123")],
)
def test_the_code_and_the_serial_number_identify_one_asset(app, people, field, first, second):
    create_asset(raw(**{"codigo": "A-1", field: first}), actor=people["actor"])

    with pytest.raises(AssetDataError) as error:
        create_asset(raw(**{"codigo": "A-2", field: second}), actor=people["actor"])

    assert set(error.value.problems) == {field}
    # El fallo solo deshace ese intento: la sesión sigue sirviendo.
    assert db.session.scalar(db.select(db.func.count(Activo.id))) == 1


def test_several_assets_may_lack_a_serial_number(app, people):
    create_asset(raw(codigo="A-1"), actor=people["actor"])
    create_asset(raw(codigo="A-2"), actor=people["actor"])


def test_an_inactive_location_is_only_kept(app, people):
    location = Ubicacion(nombre="Bodega")
    db.session.add(location)
    db.session.flush()
    asset = create_asset(raw(ubicacion_id=str(location.id)), actor=people["actor"])
    location.activo = False
    db.session.commit()

    assert update_asset(
        asset, raw(ubicacion_id=str(location.id), marca="HP"), actor=people["actor"], expected_version=1
    )

    for bad in (str(location.id), "999999"):
        with pytest.raises(AssetDataError):
            create_asset(raw(codigo="A-9", ubicacion_id=bad), actor=people["actor"])


def test_editing_audits_only_what_changed_and_detects_a_stale_page(app, people):
    asset = create_asset(raw(marca="Dell", modelo="A"), actor=people["actor"])
    db.session.commit()

    assert update_asset(asset, raw(marca="HP", modelo="A"), actor=people["actor"], expected_version=1)
    db.session.commit()
    entry = db.session.scalars(db.select(AdminAuditLog).order_by(AdminAuditLog.id.desc())).first()

    assert (entry.valor_anterior, entry.valor_nuevo) == ({"marca": "Dell"}, {"marca": "HP"})
    assert asset.version == 2
    assert update_asset(asset, raw(marca="HP", modelo="A"), actor=people["actor"], expected_version=2) is False

    with pytest.raises(AssetConflictError):
        update_asset(asset, raw(marca="Lenovo"), actor=people["actor"], expected_version=1)

    assert actions() == ["ACTIVO_CREADO", "ACTIVO_MODIFICADO"]


# --- Asignación -----------------------------------------------------------------------------


def test_assigning_reassigning_and_returning_keep_the_whole_history(app, people):
    actor, ana, beto = people["actor"], people["ana"], people["beto"]
    asset = create_asset(raw(), actor=actor)
    db.session.commit()
    first = assign(asset, ana, actor)
    db.session.commit()

    assert [a.codigo for a in assets_of(ana)] == ["NB-001"]

    second = assign(asset, beto, actor, seen=first.id)
    db.session.commit()

    assert assets_of(ana) == []
    assert return_asset(asset, actor=actor, seen_assignment_id=second.id, reason=" Se cambia ") is beto
    db.session.commit()

    history = get_asset(asset.id).asignaciones

    assert [(h.usuario_id, h.motivo_retiro) for h in history] == [
        (beto.id, "Se cambia"),
        (ana.id, REASSIGNED_REASON),
    ]
    assert all(h.fecha_fin and h.retirado_por_usuario_id == actor.id for h in history)
    assert asset.asignacion_vigente is None
    assert actions() == ["ACTIVO_CREADO", "ACTIVO_ASIGNADO", "ACTIVO_ASIGNADO", "ACTIVO_DEVUELTO"]
    # Asignar no compite con editar la ficha: no sube su versión.
    assert asset.version == 1


def test_what_cannot_be_assigned(app, people):
    actor, ana = people["actor"], people["ana"]
    asset = create_asset(raw(), actor=actor)

    for user_id in (None, 999_999, people["inactiva"].id):
        with pytest.raises(AssetRuleError):
            assign_asset(asset, user_id, actor=actor, seen_assignment_id=None)

    current = assign(asset, ana, actor)

    with pytest.raises(AssetRuleError, match="ya tiene"):
        assign(asset, ana, actor, seen=current.id)

    broken = create_asset(raw(codigo="NB-2", estado="EN_REPARACION"), actor=actor)

    with pytest.raises(AssetRuleError, match="operativo"):
        assign(broken, ana, actor)

    with pytest.raises(AssetRuleError, match="no está asignado"):
        return_asset(broken, actor=actor, seen_assignment_id=None)


def test_acting_on_an_assignment_that_already_changed_is_a_conflict(app, people):
    actor = people["actor"]
    asset = create_asset(raw(), actor=actor)
    old = assign(asset, people["ana"], actor)
    assign(asset, people["beto"], actor, seen=old.id)

    with pytest.raises(AssetConflictError):
        assign(asset, people["ana"], actor, seen=None)

    with pytest.raises(AssetConflictError):
        return_asset(asset, actor=actor, seen_assignment_id=old.id)

    assert asset.asignacion_vigente.usuario_id == people["beto"].id


def test_two_people_assigning_at_once_leave_one_holder(app, people):
    """El segundo espera la fila bloqueada y descubre que la pantalla que veía ya no vale."""
    asset_id = create_asset(raw(), actor=people["actor"]).id
    db.session.commit()
    actor_id = people["actor"].id
    barrier = threading.Barrier(2)
    results = []

    def run(user_id):
        with app.app_context():
            asset, actor = db.session.get(Activo, asset_id), db.session.get(User, actor_id)
            barrier.wait()

            try:
                assign_asset(asset, user_id, actor=actor, seen_assignment_id=None)
                db.session.commit()
                results.append("ok")
            except AssetConflictError:
                db.session.rollback()
                results.append("conflicto")

    threads = [threading.Thread(target=run, args=(people[p].id,)) for p in ("ana", "beto")]
    [t.start() for t in threads]
    [t.join(30) for t in threads]

    assert sorted(results) == ["conflicto", "ok"]
    assert db.session.scalar(db.select(db.func.count(ActivoAsignacion.id))) == 1


def test_the_database_allows_a_single_current_holder(app, people):
    asset = create_asset(raw(), actor=people["actor"])
    assign(asset, people["ana"], people["actor"])
    db.session.add(ActivoAsignacion(activo_id=asset.id, usuario_id=people["beto"].id))

    with pytest.raises(IntegrityError, match="uq_activos_asignaciones_vigente"):
        db.session.flush()

    db.session.rollback()


def test_a_closed_assignment_never_changes_and_none_is_deleted(app, people):
    actor = people["actor"]
    asset = create_asset(raw(), actor=actor)
    current = assign(asset, people["ana"], actor)
    db.session.commit()
    db.session.delete(current)

    with pytest.raises(AssetAssignmentImmutableError):
        db.session.flush()

    db.session.rollback()
    return_asset(asset, actor=actor, seen_assignment_id=current.id)
    db.session.commit()

    for field, value in (("motivo_retiro", "otro"), ("fecha_fin", None)):
        setattr(current, field, value)

        with pytest.raises(AssetAssignmentImmutableError):
            db.session.flush()

        db.session.rollback()


# --- Baja -----------------------------------------------------------------------------------


def test_retiring_closes_the_assignment_and_blocks_the_asset_until_restored(app, people):
    actor, ana = people["actor"], people["ana"]
    asset = create_asset(raw(), actor=actor)
    assign(asset, ana, actor)
    retire_asset(asset, actor=actor, reason="Pantalla rota")
    db.session.commit()

    assert not asset.activo and asset.fecha_baja and asset.asignacion_vigente is None
    assert asset.asignaciones[0].motivo_retiro == "Pantalla rota"
    assert assets_of(ana) == []

    for attempt in (
        lambda: assign(asset, ana, actor),
        lambda: update_asset(asset, raw(marca="X"), actor=actor, expected_version=asset.version),
        lambda: retire_asset(asset, actor=actor),
    ):
        with pytest.raises(AssetRuleError, match="dado de baja"):
            attempt()

    restore_asset(asset, actor=actor)
    db.session.commit()

    assert asset.activo and asset.fecha_baja is None and asset.usuario_baja_id is None

    with pytest.raises(AssetRuleError, match="ya está en servicio"):
        restore_asset(asset, actor=actor)

    assert actions()[-2:] == ["ACTIVO_DADO_DE_BAJA", "ACTIVO_REACTIVADO"]


# --- El listado -----------------------------------------------------------------------------


def test_the_list_filters_by_every_criterion(app, people):
    actor = people["actor"]
    location = Ubicacion(nombre="Casa matriz")
    db.session.add(location)
    db.session.flush()
    laptop = create_asset(
        raw(codigo="NB-1", marca="Dell", ubicacion_id=str(location.id), direccion_ip="10.0.0.7"),
        actor=actor,
    )
    create_asset(raw(codigo="IMP_1", tipo="IMPRESORA", estado="EN_REPARACION"), actor=actor)
    gone = create_asset(raw(codigo="MON-1", tipo="MONITOR"), actor=actor)
    assign(laptop, people["ana"], actor)
    retire_asset(gone, actor=actor)
    db.session.commit()

    def codes(**filters):
        return [asset.codigo for asset in list_assets(AssetFilters(**filters)).items]

    assert codes() == ["IMP_1", "NB-1"]
    assert codes(status="inactivo") == ["MON-1"]
    assert codes(status="todos") == ["IMP_1", "MON-1", "NB-1"]
    assert codes(kind="IMPRESORA") == codes(condition="EN_REPARACION") == ["IMP_1"]
    assert codes(assignment="asignado") == codes(location_id=location.id) == ["NB-1"]
    assert codes(assignment="disponible") == ["IMP_1"]

    for text in ("dell", "10.0.0", "ana rojas", "nb-"):
        assert codes(text=text) == ["NB-1"], text

    # `_` y `%` se buscan tal cual, no como comodines.
    assert codes(text="_") == ["IMP_1"]
    assert codes(text="%") == []
