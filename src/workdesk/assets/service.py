"""Reglas de los activos y de sus asignaciones (docs/06, RN-186; docs/09, 13 bis).

**Concurrencia.** Toda operación bloquea primero la fila del activo (`_lock`). Editar compara
además la `version` que la persona tenía delante, y asignar o devolver, la asignación que
estaba viendo: si otra persona se adelantó, se avisa en lugar de pisar su cambio.

Ninguna función hace commit: el cambio y su auditoría se confirman o se deshacen juntos, y el
commit lo hace quien llama.
"""

from datetime import date

from sqlalchemy import func
from sqlalchemy.exc import IntegrityError

from ..audit import AuditAction, record_admin_event
from ..cleaning import clean_optional_reason
from ..extensions import db
from ..models import Activo, ActivoAsignacion, Ubicacion, User
from ..models.activo import AssetCondition
from .validation import AssetDataError, AssetRuleError, clean_asset_data

ENTITY = "activo"
REASSIGNED_REASON = "Reasignado a otra persona"

# El índice único que se violó dice qué dato está repetido.
_UNIQUE_FIELDS = {
    "uq_activos_codigo_lower": ("codigo", "Ya existe un activo con ese código."),
    "uq_activos_numero_serie_lower": (
        "numero_serie",
        "Ya existe un activo con ese número de serie.",
    ),
}


class AssetConflictError(AssetRuleError):
    """Otra persona cambió el activo mientras tanto."""


def _lock(asset: Activo) -> Activo:
    """Bloquea la fila y la relee: lo que se decide a partir de aquí es sobre lo actual."""
    db.session.scalar(
        db.select(Activo)
        .where(Activo.id == asset.id)
        .with_for_update(of=Activo)
        .execution_options(populate_existing=True)
    )
    db.session.expire(asset, ["asignacion_vigente", "asignaciones"])

    return asset


def _check_location(values: dict, *, current: int | None = None) -> None:
    """La ubicación existe y está activa (salvo que sea la que el activo ya tiene)."""
    location_id = values["ubicacion_id"]

    if location_id is None:
        return

    location = db.session.get(Ubicacion, location_id)

    if location is None or (not location.activo and location.id != current):
        raise AssetDataError({"ubicacion_id": "Elige una ubicación de la lista."})


def _flush_unique() -> None:
    """Escribe el cambio pendiente; un código o una serie repetidos son un error de ese campo.

    Lo decide el índice único y no una consulta previa: así dos altas simultáneas tampoco
    pueden repetirlo. Quien llama lo ejecuta dentro de un savepoint.
    """
    try:
        db.session.flush()
    except IntegrityError as error:
        name = getattr(getattr(error.orig, "diag", None), "constraint_name", None)

        if name not in _UNIQUE_FIELDS:
            raise

        field, message = _UNIQUE_FIELDS[name]
        raise AssetDataError({field: message}) from error


def _shown(field: str, value):
    """Un valor de la ficha como se guarda en la auditoría (JSON)."""
    if isinstance(value, date):
        return value.isoformat()

    if field == "ubicacion_id" and value is not None:
        return db.session.get(Ubicacion, value).nombre

    return value


def _audit(action, asset: Activo, actor, *, old=None, new=None, reason=None) -> None:
    record_admin_event(
        action,
        actor=actor,
        entity_type=ENTITY,
        entity_id=asset.id,
        detail=asset.codigo,
        old_value=old,
        new_value=new,
        reason=reason,
    )


def _person(user: User) -> dict:
    return {"usuario_id": user.id, "username": user.username}


# --- Alta y edición -------------------------------------------------------------------------


def create_asset(raw, *, actor: User) -> Activo:
    """Da de alta un activo con los textos de `raw` (ver `clean_asset_data`)."""
    values = clean_asset_data(raw)
    _check_location(values)
    asset = Activo(**values, usuario_creacion_id=actor.id)

    with db.session.begin_nested():
        db.session.add(asset)
        _flush_unique()

    _audit(
        AuditAction.ACTIVO_CREADO,
        asset,
        actor,
        new={k: _shown(k, v) for k, v in values.items() if v is not None},
    )

    return asset


def update_asset(asset: Activo, raw, *, actor: User, expected_version: int | None) -> bool:
    """Cambia la ficha. `False`, sin auditar, si nada cambió."""
    values = clean_asset_data(raw)
    _lock(asset)
    _require_in_service(asset)

    if asset.version != expected_version:
        raise AssetConflictError(
            "Otra persona modificó este activo mientras lo editabas. Revisa los datos actuales "
            "y vuelve a hacer tu cambio."
        )

    _check_location(values, current=asset.ubicacion_id)
    changed = {k: v for k, v in values.items() if getattr(asset, k) != v}

    if not changed:
        return False

    old = {k: _shown(k, getattr(asset, k)) for k in changed}

    with db.session.begin_nested():
        for field, value in changed.items():
            setattr(asset, field, value)

        asset.version += 1
        asset.mark_modified(actor)
        _flush_unique()

    _audit(
        AuditAction.ACTIVO_MODIFICADO,
        asset,
        actor,
        old=old,
        new={k: _shown(k, v) for k, v in changed.items()},
    )

    return True


# --- Asignación -----------------------------------------------------------------------------


def assign_asset(
    asset: Activo, user_id: int | None, *, actor: User, seen_assignment_id: int | None
) -> ActivoAsignacion:
    """Entrega el activo a una persona; si lo tenía otra, cierra antes esa asignación.

    `seen_assignment_id` es la asignación vigente que mostraba la pantalla (None si ninguna).
    """
    _lock(asset)
    _require_in_service(asset)

    if asset.estado != AssetCondition.OPERATIVO:
        raise AssetRuleError("Solo se puede asignar un activo operativo.")

    current = asset.asignacion_vigente
    _require_same_assignment(current, seen_assignment_id)
    person = db.session.get(User, user_id) if user_id is not None else None

    if person is None or not person.activo:
        raise AssetRuleError("Elige una persona activa de la lista.")

    if current is not None:
        if current.usuario_id == person.id:
            raise AssetRuleError("Esa persona ya tiene este activo.")

        _close(current, actor, REASSIGNED_REASON)

    assignment = ActivoAsignacion(
        activo_id=asset.id, usuario_id=person.id, asignado_por_usuario_id=actor.id
    )
    db.session.add(assignment)
    db.session.flush()
    db.session.expire(asset, ["asignacion_vigente", "asignaciones"])

    _audit(
        AuditAction.ACTIVO_ASIGNADO,
        asset,
        actor,
        old=_person(current.usuario) if current is not None else None,
        new=_person(person),
    )

    return assignment


def return_asset(
    asset: Activo, *, actor: User, seen_assignment_id: int | None, reason: str | None = None
) -> User:
    """Registra la devolución: el activo queda disponible. Devuelve quién lo tenía."""
    reason = clean_optional_reason(reason, AssetRuleError)
    _lock(asset)
    current = asset.asignacion_vigente

    if current is None:
        raise AssetRuleError("Este activo no está asignado a nadie.")

    _require_same_assignment(current, seen_assignment_id)
    _close(current, actor, reason)
    db.session.expire(asset, ["asignacion_vigente", "asignaciones"])
    _audit(
        AuditAction.ACTIVO_DEVUELTO, asset, actor, old=_person(current.usuario), reason=reason
    )

    return current.usuario


def _close(assignment: ActivoAsignacion, actor: User, reason: str | None) -> None:
    assignment.retirado_por_usuario_id = actor.id
    assignment.motivo_retiro = reason
    # Lo último, para que el cierre sea un solo UPDATE: leer `actor.id` puede adelantar uno, y
    # una asignación con fecha de fin ya no admite cambios. Es la hora de PostgreSQL, la misma
    # que puso el inicio: el fin nunca queda antes.
    assignment.fecha_fin = func.now()
    # Antes de añadir la siguiente: el índice único admite una sola vigente.
    db.session.flush()


def _require_same_assignment(current, seen_id: int | None) -> None:
    if (current.id if current is not None else None) != seen_id:
        raise AssetConflictError(
            "Otra persona cambió la asignación de este activo mientras tanto. Revisa quién lo "
            "tiene ahora."
        )


# --- Baja -----------------------------------------------------------------------------------


def retire_asset(asset: Activo, *, actor: User, reason: str | None = None) -> None:
    """Da de baja el activo. Si alguien lo tenía, su asignación se cierra en el mismo acto."""
    reason = clean_optional_reason(reason, AssetRuleError)
    _lock(asset)
    _require_in_service(asset)
    current = asset.asignacion_vigente

    if current is not None:
        _close(current, actor, reason or "Baja del activo")

    asset.activo = False
    asset.fecha_baja = func.now()
    asset.usuario_baja_id = actor.id
    asset.version += 1
    asset.mark_modified(actor)
    db.session.flush()
    db.session.expire(asset, ["asignacion_vigente", "asignaciones"])

    _audit(
        AuditAction.ACTIVO_DADO_DE_BAJA,
        asset,
        actor,
        old=_person(current.usuario) if current is not None else None,
        reason=reason,
    )


def restore_asset(asset: Activo, *, actor: User, reason: str | None = None) -> None:
    """Vuelve a poner en servicio un activo dado de baja; queda disponible."""
    reason = clean_optional_reason(reason, AssetRuleError)
    _lock(asset)

    if asset.activo:
        raise AssetRuleError("Este activo ya está en servicio.")

    asset.activo = True
    asset.fecha_baja = None
    asset.usuario_baja_id = None
    asset.version += 1
    asset.mark_modified(actor)
    db.session.flush()

    _audit(AuditAction.ACTIVO_REACTIVADO, asset, actor, reason=reason)


def _require_in_service(asset: Activo) -> None:
    if not asset.activo:
        raise AssetRuleError("Este activo está dado de baja: primero hay que reactivarlo.")
