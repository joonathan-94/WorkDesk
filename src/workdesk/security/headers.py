"""Cabeceras de seguridad y de caché de todas las respuestas.

Se añaden en un único punto (`after_request`) para que ninguna ruta nueva se
quede sin ellas por olvido. Cada una usa `setdefault`: si una ruta ya fijó la
suya (la descarga de un adjunto, por ejemplo), esa manda.

- `X-Content-Type-Options: nosniff`: el navegador respeta el tipo declarado.
- `X-Frame-Options` y `frame-ancestors`: WorkDesk no se puede incrustar en otra
  página (evita el *clickjacking*).
- `Referrer-Policy: same-origin`: no se filtran direcciones internas a otros sitios.
- `Content-Security-Policy`: solo se ejecuta y se aplica lo que sirve WorkDesk. Las
  plantillas cargan sus scripts y sus estilos desde archivos propios: no hay JavaScript ni
  estilos en línea (el largo de una barra es una clase de `sizes.css`), así que ni los
  scripts ni los estilos admiten `'unsafe-inline'`. Si alguien lograra inyectar HTML,
  tampoco podría añadir estilos propios (con los que se puede, por ejemplo, leer datos de
  la página con selectores). Bootstrap sigue funcionando: cambia estilos desde su script
  (`element.style`), y eso la política no lo prohíbe. `tests/test_frontend_conventions.py`
  impide volver a escribir un `style=`.
- La descarga de un adjunto lleva además su propia política, `sandbox`
  (`ATTACHMENT_POLICY`): el archivo lo subió una persona y, si un navegador llegara a
  mostrarlo en lugar de descargarlo, no podría ejecutar nada en el origen de WorkDesk.
- `Cache-Control: no-store`: las páginas con datos de la sesión no se guardan en
  la caché del navegador (ni se muestran al volver atrás después de cerrar sesión).
  Los archivos estáticos conservan su caché normal.
- `Strict-Transport-Security`: solo con cookies seguras, es decir, cuando WorkDesk
  se sirve por HTTPS (`SESSION_COOKIE_SECURE=true`).
- `Cross-Origin-Opener-Policy` y `Cross-Origin-Resource-Policy: same-origin`: otra
  página no puede quedarse con una referencia a la ventana de WorkDesk ni incrustar
  sus respuestas (imágenes, descargas) desde otro sitio.
- `Permissions-Policy`: WorkDesk no usa cámara, micrófono, ubicación ni pagos, así que
  se le niegan al navegador desde el principio (si algún día se inyectara código,
  tampoco podría pedirlos).
- `X-Permitted-Cross-Domain-Policies: none`: ningún cliente antiguo (Flash, PDF) puede
  leer datos de WorkDesk desde otro dominio.
"""

from flask import Flask, request

CONTENT_SECURITY_POLICY = (
    "default-src 'self'; "
    "script-src 'self'; "
    "style-src 'self'; "
    "img-src 'self' data:; "
    "font-src 'self'; "
    "connect-src 'self'; "
    "form-action 'self'; "
    "frame-ancestors 'none'; "
    "base-uri 'self'; "
    "object-src 'none'"
)

# Lo que sirve un adjunto: nada se carga ni se ejecuta, y el documento queda aislado.
ATTACHMENT_POLICY = "default-src 'none'; sandbox"

# Un año, el valor habitual cuando ya se sirve por HTTPS.
HSTS = "max-age=31536000"

PERMISSIONS_POLICY = "camera=(), microphone=(), geolocation=(), payment=(), usb=()"


def register_security_headers(app: Flask) -> None:
    @app.after_request
    def add_security_headers(response):
        headers = response.headers

        headers.setdefault("X-Content-Type-Options", "nosniff")
        headers.setdefault("X-Frame-Options", "DENY")
        headers.setdefault("Referrer-Policy", "same-origin")
        headers.setdefault("Content-Security-Policy", CONTENT_SECURITY_POLICY)
        headers.setdefault("Cross-Origin-Opener-Policy", "same-origin")
        headers.setdefault("Cross-Origin-Resource-Policy", "same-origin")
        headers.setdefault("Permissions-Policy", PERMISSIONS_POLICY)
        headers.setdefault("X-Permitted-Cross-Domain-Policies", "none")

        if request.endpoint != "static":
            headers.setdefault("Cache-Control", "no-store")

        if app.config.get("SESSION_COOKIE_SECURE"):
            headers.setdefault("Strict-Transport-Security", HSTS)

        return response
