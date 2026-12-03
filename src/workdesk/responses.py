"""Respuestas JSON de los endpoints internos (renovar el bloqueo de edición, el
contador de la campana...).

WorkDesk no tiene una API pública: son consultas que hace su propio JavaScript.
Aun así comparten una forma de error, para que quien las consuma (hoy dos scripts)
pueda distinguir qué pasó sin adivinar:

    {"ok": false, "error": "<código>", "message": "<texto para mostrar>"}

El código es estable (`session_expired`, `lock_held`, `ticket_closed`...) y el mensaje
está pensado para la persona. Las respuestas correctas conservan su forma propia
(`{"ok": true}`, `{"unread": 3}`...). Ninguna se guarda en caché.
"""

import json

from flask import Flask, jsonify, request


def json_error(code: str, message: str, status: int):
    """Una respuesta de error JSON con la forma común."""
    response = jsonify(ok=False, error=code, message=message)
    response.status_code = status
    response.headers["Cache-Control"] = "no-store"

    return response


# Lo envía el JavaScript propio cuando hace por su cuenta lo que haría un formulario o un
# enlace (la subida con progreso, el modal de confirmación).
FETCH_HEADER = "X-WorkDesk-Fetch"

_REDIRECTS = {301, 302, 303, 307, 308}


def register_fetch_redirects(app: Flask) -> None:
    """Una redirección pedida por el JavaScript propio llega como `{"redirect": "/..."}`.

    `fetch` y `XMLHttpRequest` siguen las redirecciones solos y no dejan ver adónde
    llevaban. Siguiéndola, la página de destino se pediría en segundo plano: su aviso
    («Ticket cerrado.») se consumiría ahí y nunca se vería, y para mostrarla habría que
    reemplazar el documento a mano, donde los scripts no vuelven a ejecutarse. Con la
    dirección, el script navega de verdad a esa página.

    Solo cambia la forma de la respuesta, no lo que pasó: el servidor hizo lo mismo que con
    un envío normal. Se modifica la misma respuesta (no una nueva) para conservar la cookie
    de la sesión, que guarda el aviso pendiente, y las cabeceras de seguridad.
    """

    @app.after_request
    def redirect_as_json(response):
        if request.headers.get(FETCH_HEADER) != "1" or response.status_code not in _REDIRECTS:
            return response

        location = response.headers.pop("Location", "")
        response.status_code = 200
        response.set_data(json.dumps({"redirect": location}))
        response.mimetype = "application/json"
        response.headers["Cache-Control"] = "no-store"
        response.vary.add(FETCH_HEADER)

        return response
