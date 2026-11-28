"""La caché de los archivos estáticos (hojas de estilo, scripts, imágenes y fuentes).

Flask sirve los estáticos con `Cache-Control: no-cache`: el navegador los guarda, pero en
cada navegación vuelve a preguntar si cambiaron. Son unas 16 preguntas por pantalla, cada una
con su respuesta 304 y su paso por la aplicación.

Con la **caché con huella**, la URL de cada estático lleva la huella de su contenido
(`/static/css/app.css?v=3f2a9c0d1e4b5a67`). Si el archivo cambia, cambia su URL, así que el
navegador puede guardarlo un año sin volver a preguntar (`immutable`) y nunca usa una copia
vieja:

- **La huella la pone `url_for` sola** (`url_defaults`): ninguna plantilla cambia.
- **Solo se guarda un año lo que coincide.** Una URL con una huella vieja o inventada recibe
  el archivo de hoy con la caché de siempre, así que nada equivocado queda fijado.
- **Las fuentes de Bootstrap Icons** ya traen su propia huella en la URL (la escribe su hoja
  de estilos, `?e348…`), y los archivos de `vendor/` nunca se modifican en su lugar (ver
  `static/vendor/README.md`): con cualquier parámetro también se guardan un año.
- La huella se calcula una vez por archivo y se vuelve a calcular si el archivo cambia (al
  editar una hoja en desarrollo no hace falta reiniciar).

**El tipo de cada archivo no se deja al azar.** Python lo deduce de la extensión y, en
Windows, consulta el registro del sistema, donde algunos programas dejan `.js` como
`text/plain`. Un script con ese tipo no se ejecuta (los módulos lo exigen, y la cabecera
`nosniff` también), así que en un equipo así WorkDesk se quedaría sin JavaScript sin ningún
error visible. Los tipos de lo que sirve `static/` se fijan aquí.
"""

import hashlib
import mimetypes
import os

from flask import Flask, request
from werkzeug.security import safe_join

VERSION_ARG = "v"
ONE_YEAR_SECONDS = 365 * 24 * 60 * 60
IMMUTABLE = f"public, max-age={ONE_YEAR_SECONDS}, immutable"
_VENDOR = "vendor/"

STATIC_TYPES = {
    ".js": "text/javascript",
    ".css": "text/css",
    ".svg": "image/svg+xml",
    ".woff2": "font/woff2",
    ".woff": "font/woff",
    ".png": "image/png",
    ".ico": "image/x-icon",
}

# Ruta del archivo → (instante de modificación, tamaño, huella).
_fingerprints: dict[str, tuple[int, int, str]] = {}


def static_fingerprint(static_folder: str, filename: str) -> str | None:
    """La huella del contenido de un estático (16 cifras de su SHA-256), o None si no existe."""
    path = safe_join(static_folder, filename)

    if path is None:
        return None

    try:
        stat = os.stat(path)
    except OSError:
        return None

    cached = _fingerprints.get(path)

    if cached is not None and cached[:2] == (stat.st_mtime_ns, stat.st_size):
        return cached[2]

    with open(path, "rb") as file:
        fingerprint = hashlib.sha256(file.read()).hexdigest()[:16]

    _fingerprints[path] = (stat.st_mtime_ns, stat.st_size, fingerprint)

    return fingerprint


def register_static_caching(app: Flask) -> None:
    for extension, mimetype in STATIC_TYPES.items():
        mimetypes.add_type(mimetype, extension)

    @app.url_defaults
    def add_fingerprint(endpoint, values):
        if endpoint == "static" and "filename" in values and VERSION_ARG not in values:
            fingerprint = static_fingerprint(app.static_folder, values["filename"])

            if fingerprint is not None:
                values[VERSION_ARG] = fingerprint

    @app.after_request
    def cache_fingerprinted_files(response):
        if request.endpoint == "static" and response.status_code in (200, 304) and _fingerprinted():
            response.headers["Cache-Control"] = IMMUTABLE

        return response

    def _fingerprinted() -> bool:
        filename = (request.view_args or {}).get("filename", "")

        if filename.startswith(_VENDOR) and request.query_string:
            return True

        version = request.args.get(VERSION_ARG)

        return version is not None and version == static_fingerprint(app.static_folder, filename)
