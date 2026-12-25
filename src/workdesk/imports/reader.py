"""Del archivo que sube una persona a filas de texto con nombre.

Un CSV de verdad casi nunca viene «bien»: Excel en español lo guarda separado por punto y
coma y con las tildes de Windows, y una exportación de WorkDesk, con comas y en UTF-8. Se
aceptan los dos sin preguntar. Lo que no se perdona es un encabezado desconocido: ignorarlo en
silencio perdería una columna entera de datos.
"""

import csv
import io
import re
from collections.abc import Callable, Sequence
from dataclasses import dataclass

from ..exports import FORMULA_STARTS
from ..search import without_accents

# Basta de sobra para el máximo de filas, y cabe en el formulario con que se confirma (Flask
# admite 500 000 bytes de texto por petición, y un archivo de Windows crece al pasar a UTF-8).
MAX_FILE_BYTES = 200_000
DELIMITERS = (";", ",", "\t")


class ImportFileError(ValueError):
    """El archivo no se puede leer como el CSV que se espera. El mensaje se muestra tal cual."""


@dataclass(frozen=True)
class Column:
    """Una columna del archivo: `field` es el nombre del dato en el código."""

    field: str
    header: str
    help: str
    required: bool = False


@dataclass(frozen=True)
class ImportSpec:
    """Lo que distingue a una importación de otra."""

    key: str
    label: str
    columns: Sequence[Column]
    max_rows: int
    # Datos que no pueden repetirse dentro del propio archivo.
    unique_fields: Sequence[str]
    preview_headers: Sequence[str]
    # Crea lo que describe una fila; ver `runner.run_rows`.
    build: Callable

    def header_of(self, field: str) -> str:
        return next((c.header for c in self.columns if c.field == field), "")


@dataclass(frozen=True)
class Row:
    """Una fila con datos. `number` es su número en la hoja de cálculo (la 1 es el encabezado)."""

    number: int
    values: dict[str, str]


def normalized(text: str) -> str:
    """Un encabezado o una opción sin tildes, mayúsculas ni signos: «N.º de Serie» → «n de serie»."""
    return " ".join(re.sub(r"[^a-z0-9ñ]+", " ", without_accents(text.replace("º", ""))).split())


def decode(content: bytes) -> str:
    """El texto del archivo: UTF-8 (con o sin BOM) o, si no lo es, el de Windows."""
    if len(content) > MAX_FILE_BYTES:
        raise ImportFileError(
            f"El archivo supera los {MAX_FILE_BYTES // 1000} KB. Divídelo en varios."
        )

    for encoding in ("utf-8-sig", "cp1252"):
        try:
            text = content.decode(encoding)
        except UnicodeDecodeError:
            continue

        break
    else:
        text = "\x00"

    # Un libro de Excel o un texto en UTF-16 traen caracteres nulos; un CSV, nunca.
    if "\x00" in text:
        raise ImportFileError(
            "El archivo no es un CSV. En Excel, usa «Guardar como» y elige «CSV UTF-8»."
        )

    return text


def read_rows(spec: ImportSpec, text: str) -> list[Row]:
    """Las filas con datos, o `ImportFileError` si la estructura del archivo no vale."""
    if not text.strip():
        raise ImportFileError("El archivo está vacío.")

    first_line = text.lstrip("\r\n").split("\n", 1)[0]
    delimiter = max(DELIMITERS, key=first_line.count)

    try:
        records = list(csv.reader(io.StringIO(text, newline=""), delimiter=delimiter, strict=True))
    except csv.Error as error:
        raise ImportFileError(
            "El archivo tiene unas comillas sin cerrar o mal puestas. Ábrelo en una hoja de "
            "cálculo y vuelve a guardarlo como CSV."
        ) from error

    header_index = next(i for i, record in enumerate(records) if any(c.strip() for c in record))
    fields = _fields(spec, records[header_index])
    rows = []

    for number, record in enumerate(records[header_index + 1 :], start=header_index + 2):
        cells = [_cell(value) for value in record]

        if not any(cells):
            continue

        if any(cells[len(fields) :]):
            raise ImportFileError(f"La fila {number} tiene más celdas que el encabezado.")

        cells += [""] * (len(fields) - len(cells))
        rows.append(Row(number, {f: c for f, c in zip(fields, cells, strict=False) if f}))

    if not rows:
        raise ImportFileError("El archivo solo tiene el encabezado: no hay filas que importar.")

    if len(rows) > spec.max_rows:
        raise ImportFileError(
            f"El archivo tiene {len(rows)} filas y el máximo por importación es {spec.max_rows}."
        )

    return rows


def _fields(spec: ImportSpec, headers: Sequence[str]) -> list[str | None]:
    """El dato de cada columna del archivo (None en una columna sin título)."""
    known = {normalized(c.header): c.field for c in spec.columns}
    fields = [known.get(normalized(h)) for h in headers]
    unknown = [
        h.strip() for h, f in zip(headers, fields, strict=True) if f is None and h.strip()
    ]
    missing = [c.header for c in spec.columns if c.required and c.field not in fields]
    used = [f for f in fields if f]

    if missing:
        raise ImportFileError(f"Falta la columna {_quoted(missing)}. Usa los títulos de la plantilla.")

    if unknown:
        raise ImportFileError(
            f"No se reconoce la columna {_quoted(unknown)}. Usa los títulos de la plantilla o "
            "quítala del archivo."
        )

    if len(used) != len(set(used)):
        raise ImportFileError("Hay columnas repetidas en el encabezado.")

    return fields


def _cell(value: str) -> str:
    """La celda sin espacios sobrantes ni el apóstrofo que las exportaciones de WorkDesk ponen
    delante de lo que parece una fórmula («'+56 9…»)."""
    value = value.strip()

    return value[1:] if value[:1] == "'" and value[1:].startswith(FORMULA_STARTS) else value


def _quoted(names: Sequence[str]) -> str:
    return ", ".join(f"«{name[:40]}»" for name in names[:5])


def template_csv(spec: ImportSpec) -> bytes:
    """La plantilla: solo el encabezado, separado como lo abre Excel en español."""
    return ("\ufeff" + ";".join(c.header for c in spec.columns) + "\r\n").encode("utf-8")
