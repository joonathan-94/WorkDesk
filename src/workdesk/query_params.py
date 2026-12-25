"""Lectura de los números y las fechas que llegan en la URL (y en algunos formularios).

Todo lo que llega del navegador puede venir manipulado. Un valor que no corresponde se
**ignora**, como en el resto de los filtros, y nunca llega crudo a una consulta: un número
que no cabe en la columna con la que se compara, o una fecha en el límite del calendario de
Python, harían fallar la consulta (o el cálculo de «el día siguiente») con un error 500.

- `int_arg`: un id (positivo y dentro de `bigint`).
- `page_arg`: una página entre 1 y `MAX_PAGE`.
- `date_arg`: una fecha entre `FIRST_DATE` y `LAST_DATE`.
- `IdConverter`: lo mismo para los números de las rutas (`/users/<int:user_id>`); fuera de
  rango, la ruta no coincide y la respuesta es 404, como con un id que no existe.
"""

from datetime import date

from flask import request
from werkzeug.datastructures import MultiDict
from werkzeug.routing import IntegerConverter

from .cleaning import BIGINT_MAX, parse_int

# Más allá no hay ningún listado real (100 000 páginas de 20 son dos millones de filas), y
# el desplazamiento que PostgreSQL recibe siempre cabe en un `bigint`.
MAX_PAGE = 100_000

# Fuera de este rango una fecha no es un filtro sino un error de escritura. El margen con
# los extremos de Python (años 1 y 9999) deja calcular el día siguiente y pasar a UTC desde
# cualquier zona horaria sin desbordar.
FIRST_DATE = date(1900, 1, 1)
LAST_DATE = date(9998, 12, 31)


def int_arg(name: str, source: MultiDict | None = None) -> int | None:
    """El id recibido en `name` (de la URL, o de `source`), o None si no es uno."""
    return parse_int((request.args if source is None else source).get(name))


def page_arg(name: str = "page", source: MultiDict | None = None) -> int:
    """La página pedida; 1 si falta, si no es un número o si se sale del rango."""
    return parse_int((request.args if source is None else source).get(name), maximum=MAX_PAGE) or 1


def parse_date(text: str | None) -> date | None:
    """La fecha `AAAA-MM-DD` escrita en `text`, o None si no lo es o se sale del rango
    razonable."""
    try:
        value = date.fromisoformat(text or "")
    except ValueError:
        return None

    return value if FIRST_DATE <= value <= LAST_DATE else None


def date_arg(name: str) -> date | None:
    """La fecha recibida en `name` (ver `parse_date`)."""
    return parse_date(request.args.get(name))


def choice_arg(name: str, options) -> int | None:
    """El id recibido en `name` si corresponde a una de las opciones; si no, None (un
    valor inválido se ignora, como en todos los filtros)."""
    value = int_arg(name)

    return value if value in {option.id for option in options} else None


class IdConverter(IntegerConverter):
    """El conversor `int` de las rutas, acotado a `bigint`.

    El de Werkzeug acepta cualquier cantidad de cifras: `/users/99999999999999999999` llegaba
    a la consulta y PostgreSQL respondía «bigint fuera de rango» (un 500). Reemplaza al `int`
    de Werkzeug en `create_app`, así que vale para todas las rutas sin tocarlas.
    """

    # La misma firma que el conversor de Werkzeug (que nombra así sus parámetros), con otro
    # máximo por defecto.
    def __init__(self, map, fixed_digits=0, min=None, max=BIGINT_MAX, signed=False):
        super().__init__(map, fixed_digits=fixed_digits, min=min, max=max, signed=signed)
