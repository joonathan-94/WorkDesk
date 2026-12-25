"""Limpieza de lo que escriben las personas y de lo que llega del navegador.

Lo comparten los formularios (que limpian lo que llega del navegador) y los
servicios (que no confían en que alguien ya lo haya hecho). Son funciones
pequeñas a propósito: tenerlas en un solo lugar evita que cada módulo escriba
su propia copia y que, con el tiempo, dejen de comportarse igual.
"""

import re
from decimal import Decimal

# Largo máximo del motivo que acompaña a una acción (cambiar la prioridad, reasignar,
# desactivar, cambiar la configuración...).
MAX_REASON_LENGTH = 500

# Los enteros que guarda PostgreSQL. Un número que llega del navegador y no cabe en la columna
# con la que se compara no es un dato válido: PostgreSQL rechazaría la consulta («bigint fuera
# de rango») y la persona vería un error 500. Los ids son `bigint`; las versiones, los órdenes
# y los parámetros, `integer`.
INTEGER_MAX = 2**31 - 1
BIGINT_MAX = 2**63 - 1

# Solo dígitos ASCII, con un signo opcional. `int()` acepta además «1_000» y dígitos de otros
# alfabetos («٣» es 3), que nadie escribe en un número de WorkDesk.
_INTEGER = re.compile(r"[+-]?[0-9]+")
_MAX_INTEGER_TEXT = 32


def is_integer_text(value: str) -> bool:
    """Si el texto (ya recortado) es un entero escrito con dígitos ASCII."""
    return _INTEGER.fullmatch(value) is not None


def parse_int(value: str | None, *, minimum: int = 1, maximum: int = BIGINT_MAX) -> int | None:
    """El entero que representa `value` si está entre `minimum` y `maximum`; si no, None.

    Por defecto, un id: positivo y dentro de `bigint`. Lo que no es un número, o no cabe,
    se trata como ausente, igual que un filtro con un valor que no corresponde.
    """
    if value is None:
        return None

    text = value.strip()

    # Un `bigint` tiene como mucho 19 cifras; un texto más largo ni se convierte (desde
    # Python 3.11, `int()` se niega con más de 4300 dígitos).
    if len(text) > _MAX_INTEGER_TEXT or not is_integer_text(text):
        return None

    number = int(text)

    return number if minimum <= number <= maximum else None


# Un número como se escribe aquí: «1.500», «2,5» o «1.234,56». También «2.5».
_GROUPED_NUMBER = re.compile(r"[+-]?[0-9]{1,3}(\.[0-9]{3})+(,[0-9]+)?")
_PLAIN_NUMBER = re.compile(r"[+-]?[0-9]+([.,][0-9]+)?")


def parse_decimal(text: str | None) -> Decimal | None:
    """El número escrito en `text`, con coma decimal y puntos de miles, o None si no lo es.

    «1.500» es mil quinientos; un punto que no separa miles («2.5») se toma como coma.
    """
    text = (text or "").strip()

    if len(text) > _MAX_INTEGER_TEXT:
        return None

    if _GROUPED_NUMBER.fullmatch(text):
        return Decimal(text.replace(".", "").replace(",", "."))

    return Decimal(text.replace(",", ".")) if _PLAIN_NUMBER.fullmatch(text) else None


def blank_to_none(value: str | None) -> str | None:
    """Recorta el texto y devuelve None si no queda nada.

    Sirve para los campos opcionales: un campo vacío o de solo espacios se
    guarda como «sin valor» y no como una cadena vacía.
    """
    if value is None:
        return None

    value = value.strip()

    return value or None


def single_line(value) -> str | None:
    """Un texto de una sola línea, sin espacios de más; None si queda vacío."""
    return " ".join(str(value or "").split()) or None


def strip_text(value):
    """Filtro de WTForms: recorta los espacios de los extremos de un texto.

    Deja pasar cualquier valor que no sea texto (por ejemplo, `None` cuando el
    campo no llegó en la petición) para que lo valide el campo.
    """
    return value.strip() if isinstance(value, str) else value


def normalize_newlines(value):
    """Filtro de WTForms para textos de varias líneas: unifica los saltos y recorta.

    Los navegadores envían los saltos de un textarea como CRLF: contarían como dos
    caracteres y el límite no coincidiría con el contador que ve la persona (que
    cuenta uno por salto).
    """
    if not isinstance(value, str):
        return value

    return value.replace("\r\n", "\n").replace("\r", "\n").strip()


def clean_long_text(value: str | None, error: type[Exception], *, what: str, maximum: int) -> str:
    """Un texto obligatorio de varias líneas. Lanza `error` si queda vacío o pasa de `maximum`.

    `what` lo nombra en el mensaje: «el comentario».
    """
    text = normalize_newlines(value or "")

    if not text:
        raise error(f"Escribe {what}.")

    if len(text) > maximum:
        raise error(f"{what.capitalize()} no puede superar los {maximum} caracteres.")

    return text


def clean_optional_reason(reason: str | None, error: type[Exception]) -> str | None:
    """Recorta un motivo opcional: None si queda vacío y `error` si supera el máximo.

    `error` es la excepción de reglas del área que llama, para que cada servicio siga
    informando con la suya.
    """
    reason = (reason or "").strip()

    if len(reason) > MAX_REASON_LENGTH:
        raise error(f"El motivo no puede superar los {MAX_REASON_LENGTH} caracteres.")

    return reason or None


def clean_required_reason(reason: str | None, error: type[Exception], missing: str) -> str:
    """Como `clean_optional_reason`, pero sin motivo lanza `error` con `missing`."""
    cleaned = clean_optional_reason(reason, error)

    if cleaned is None:
        raise error(missing)

    return cleaned
