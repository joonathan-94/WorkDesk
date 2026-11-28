"""Lo que se rechaza de una petición antes de que llegue a una ruta.

**El carácter nulo (`\\x00`).** PostgreSQL no admite el carácter nulo dentro de un texto:
una búsqueda, un formulario o un nombre de usuario que lo traían hacían fallar la consulta
con un error 500 (el login incluido). Nadie lo escribe con el teclado, solo llega en una
petición fabricada, así que no se limpia campo por campo: la petición entera se rechaza con
400 («la solicitud no es válida») antes de que ninguna ruta, formulario o consulta lo lea.

Se comprueban la ruta, los parámetros de la URL y los campos del formulario (nombres y
valores). Los archivos subidos no: su contenido es binario y nunca se guarda como texto.
"""

from flask import Flask, abort, request

NUL = "\x00"


def has_nul_character() -> bool:
    """Si la petición actual trae el carácter nulo en la ruta, la URL o el formulario."""
    if NUL in request.path:
        return True

    return any(
        NUL in key or NUL in value
        for values in (request.args, request.form)
        for key, value in values.items(multi=True)
    )


def register_request_checks(app: Flask) -> None:
    """Debe registrarse **después** del tope de las subidas (`_limit_upload_requests`):
    leer el formulario lee el cuerpo entero de la petición."""

    @app.before_request
    def reject_nul_characters():
        if has_nul_character():
            abort(400)
