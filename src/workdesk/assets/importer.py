"""Importar activos desde un CSV: qué columnas hay y cómo se crea una fila.

Traduce lo que escribe una persona en una hoja de cálculo («Notebook», «15/01/2026», el nombre
de una ubicación) a los textos que espera la ficha. Las reglas son las de siempre: la crea
`create_asset` y la entrega `assign_asset`.
"""

import re

from sqlalchemy import func

from ..extensions import db
from ..imports.reader import Column, ImportSpec, Row, normalized
from ..imports.runner import RowProblem
from ..models import Ubicacion, User
from ..models.activo import (
    ASSET_CONDITION_LABELS,
    ASSET_TYPE_LABELS,
    AssetCondition,
)
from .service import assign_asset, create_asset
from .validation import AssetDataError, AssetRuleError

MAX_ROWS = 500

_DAY_FIRST = re.compile(r"(\d{1,2})[-/.](\d{1,2})[-/.](\d{4})")


def _options(labels) -> dict[str, str]:
    """Cada opción por su nombre visible o por su código, como se escriba."""
    return {
        normalized(text): code.value
        for code, label in labels.items()
        for text in (label, code.value)
    }


TYPES = _options(ASSET_TYPE_LABELS)
CONDITIONS = _options(ASSET_CONDITION_LABELS)


def _iso_date(text: str) -> str:
    """«15-01-2026» o «15/1/2026» como «2026-01-15»; lo demás, tal cual (lo juzga la ficha)."""
    match = _DAY_FIRST.fullmatch(text)

    if match is None:
        return text

    day, month, year = match.groups()

    return f"{year}-{int(month):02}-{int(day):02}"


def build_context(rows) -> dict:
    """Las ubicaciones activas y las personas nombradas, leídas una vez para todo el archivo."""
    usernames = {row.values.get("asignado_a", "").lower() for row in rows} - {""}

    return {
        "locations": {
            " ".join(name.split()).lower(): location_id
            for location_id, name in db.session.execute(
                db.select(Ubicacion.id, Ubicacion.nombre).where(Ubicacion.activo.is_(True))
            )
        },
        "people": dict(
            db.session.execute(
                db.select(User.username, User.id).where(
                    User.activo.is_(True), func.lower(User.username).in_(usernames)
                )
            ).all()
        ),
    }


def _build(row: Row, actor, context):
    raw = dict(row.values)
    problems = {}
    kind = raw.get("tipo", "")
    condition = raw.get("estado", "")
    # Lo que no se reconoce pasa tal cual y lo rechaza la validación de la ficha.
    raw["tipo"] = TYPES.get(normalized(kind), kind)
    raw["estado"] = (
        CONDITIONS.get(normalized(condition), condition) or AssetCondition.OPERATIVO.value
    )

    for name in ("fecha_entrega", "fecha_fin_garantia"):
        raw[name] = _iso_date(raw.get(name, ""))

    location = " ".join(raw.pop("ubicacion", "").split())
    raw["ubicacion_id"] = context["locations"].get(location.lower())

    if location and raw["ubicacion_id"] is None:
        problems["ubicacion"] = "No hay una ubicación activa con ese nombre."

    username = raw.pop("asignado_a", "").lower()
    person_id = context["people"].get(username)

    if username and person_id is None:
        problems["asignado_a"] = "No hay una cuenta activa con ese usuario."

    try:
        asset = create_asset(raw, actor=actor)
    except AssetDataError as error:
        raise RowProblem(problems | error.problems) from error

    if problems:
        raise RowProblem(problems)

    if person_id is not None:
        try:
            assign_asset(asset, person_id, actor=actor, seen_assignment_id=None)
        except AssetRuleError as error:
            raise RowProblem({"asignado_a": str(error)}) from error

    return asset, [asset.codigo, asset.descripcion_corta, asset.estado_nombre, username or "Sin asignar"]


ASSET_IMPORT = ImportSpec(
    key="activos",
    label="Activos",
    columns=(
        Column("codigo", "Código", "El código de inventario. No se puede repetir.", required=True),
        Column("tipo", "Tipo", ", ".join(ASSET_TYPE_LABELS.values()) + ".", required=True),
        Column("estado", "Condición", "Operativo, En reparación o Extraviado. Vacía, Operativo."),
        Column("marca", "Marca", "Texto."),
        Column("modelo", "Modelo", "Texto."),
        Column("numero_serie", "Número de serie", "No se puede repetir."),
        Column("sistema_operativo", "Sistema operativo", "Texto."),
        Column("procesador", "Procesador", "Texto."),
        Column("memoria", "Memoria", "Texto, por ejemplo 16 GB."),
        Column("direccion_ip", "Dirección IP", "Por ejemplo 192.168.1.25."),
        Column("ubicacion", "Ubicación", "El nombre de una ubicación que ya exista."),
        Column("fecha_entrega", "Fecha de entrega", "dd-mm-aaaa."),
        Column("vida_util_meses", "Vida útil (meses)", "Un número entero."),
        Column("fecha_fin_garantia", "Fin de la garantía", "dd-mm-aaaa."),
        Column("asignado_a", "Asignado a", "El usuario de quien lo tiene, por ejemplo lorena.torres."),
        Column("observaciones", "Observaciones", "Texto. Solo lo ve el personal."),
    ),
    max_rows=MAX_ROWS,
    unique_fields=("codigo", "numero_serie"),
    preview_headers=("Código", "Equipo", "Condición", "Asignado a"),
    build=_build,
)
