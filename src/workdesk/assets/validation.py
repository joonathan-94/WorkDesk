"""Las reglas de los datos de una ficha de activo, en un solo lugar.

Las usan el formulario y el importador: una fila de un CSV se valida igual que una ficha
escrita a mano. Por eso recibe textos, tal como llegan, y devuelve los valores ya limpios o
un `AssetDataError` con **todos** los problemas, cada uno junto a su campo.
"""

import ipaddress
from collections.abc import Mapping
from datetime import date

from ..cleaning import normalize_newlines, parse_int
from ..models.activo import AssetCondition, AssetType
from ..query_params import FIRST_DATE, LAST_DATE

# Textos de una línea: el largo de su columna.
TEXT_LENGTHS = {
    "codigo": 50,
    "marca": 100,
    "modelo": 100,
    "numero_serie": 100,
    "sistema_operativo": 100,
    "procesador": 100,
    "memoria": 50,
}
MAX_NOTES_LENGTH = 1000
# Cincuenta años: más que la vida de cualquier equipo.
MAX_LIFE_MONTHS = 600

FIELDS = (
    *TEXT_LENGTHS,
    "tipo",
    "estado",
    "direccion_ip",
    "ubicacion_id",
    "fecha_entrega",
    "vida_util_meses",
    "fecha_fin_garantia",
    "observaciones",
)


class AssetRuleError(ValueError):
    """Una regla de los activos impide la operación. El mensaje se muestra a la persona."""


class AssetDataError(AssetRuleError):
    """Algún dato de la ficha no vale: `problems` dice qué campo y por qué."""

    def __init__(self, problems: dict[str, str]) -> None:
        self.problems = problems

        super().__init__(" ".join(problems.values()))


def _line(value) -> str | None:
    """Un texto de una sola línea, sin espacios de más; None si queda vacío."""
    return " ".join(str(value or "").split()) or None


def _date(raw, name: str, problems: dict[str, str]) -> date | None:
    text = _line(raw)

    if text is None:
        return None

    try:
        value = date.fromisoformat(text)
    except ValueError:
        value = None

    if value is None or not FIRST_DATE <= value <= LAST_DATE:
        problems[name] = "Escribe una fecha válida."
        return None

    return value


def _ip(raw, problems: dict[str, str]) -> str | None:
    text = _line(raw)

    if text is None:
        return None

    try:
        address = ipaddress.ip_address(text)
    except ValueError:
        problems["direccion_ip"] = "Escribe una dirección IP válida, por ejemplo 192.168.1.25."
        return None

    # Una IPv6 con zona («fe80::1%eth0») solo tiene sentido dentro de un equipo concreto.
    if getattr(address, "scope_id", None):
        problems["direccion_ip"] = "Escribe la dirección IP sin la zona (lo que va después de «%»)."
        return None

    return str(address)


def clean_asset_data(raw: Mapping[str, object]) -> dict:
    """Los valores listos para guardar, o `AssetDataError` con todos los problemas.

    No mira la base de datos: que el código o la serie estén repetidos, o que la ubicación
    exista, lo comprueba el servicio.
    """
    problems: dict[str, str] = {}
    values: dict[str, object] = {}

    for name, limit in TEXT_LENGTHS.items():
        values[name] = _line(raw.get(name))

        if values[name] is not None and len(values[name]) > limit:
            problems[name] = f"Máximo {limit} caracteres."

    if values["codigo"] is None:
        problems["codigo"] = "Ingresa el código de inventario."

    for name, options, message in (
        ("tipo", AssetType, "Elige un tipo de la lista."),
        ("estado", AssetCondition, "Elige una condición de la lista."),
    ):
        values[name] = _line(raw.get(name))

        if values[name] not in {option.value for option in options}:
            problems[name] = message

    values["direccion_ip"] = _ip(raw.get("direccion_ip"), problems)

    location = _line(raw.get("ubicacion_id"))
    values["ubicacion_id"] = parse_int(location)

    if location is not None and values["ubicacion_id"] is None:
        problems["ubicacion_id"] = "Elige una ubicación de la lista."

    values["fecha_entrega"] = _date(raw.get("fecha_entrega"), "fecha_entrega", problems)
    values["fecha_fin_garantia"] = _date(
        raw.get("fecha_fin_garantia"), "fecha_fin_garantia", problems
    )

    if (
        values["fecha_entrega"]
        and values["fecha_fin_garantia"]
        and values["fecha_fin_garantia"] < values["fecha_entrega"]
    ):
        problems["fecha_fin_garantia"] = "La garantía no puede terminar antes de la entrega."

    life = _line(raw.get("vida_util_meses"))
    values["vida_util_meses"] = parse_int(life, maximum=MAX_LIFE_MONTHS)

    if life is not None and values["vida_util_meses"] is None:
        problems["vida_util_meses"] = f"Usa un número entero entre 1 y {MAX_LIFE_MONTHS}."

    values["observaciones"] = normalize_newlines(raw.get("observaciones")) or None

    if values["observaciones"] and len(values["observaciones"]) > MAX_NOTES_LENGTH:
        problems["observaciones"] = f"Máximo {MAX_NOTES_LENGTH} caracteres."

    if problems:
        raise AssetDataError(problems)

    return values
