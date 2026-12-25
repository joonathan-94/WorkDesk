"""Los archivos adjuntos, sean de un ticket, de una tarea o de un proyecto.

Aquí está lo que no depende de su dueño: guardar los que se suben, armar el ZIP de «Descargar
todo» y las respuestas de descarga y de vista previa. Quién puede subir, ver y eliminar, y el
historial, los pone cada área (`tickets/attachments.py` y `tasks/files.py`).

Nada hace commit: si la transacción falla después de guardar los archivos, quien llama borra los
físicos con `discard_files`.
"""

import tempfile
import zipfile
from collections.abc import Iterable

from flask import abort, current_app, send_file

from . import settings
from .configuration import value_of
from .extensions import db
from .models import Attachment, User
from .security.headers import ATTACHMENT_POLICY
from .tickets.storage import (
    MAX_FILES_PER_REQUEST,
    UploadError,
    absolute_path,
    file_icon,
    file_kind,
    is_previewable,
    remove_file,
    store_upload,
)

# Tope del ZIP de «Descargar todo»: se arma en el servidor (en memoria hasta 32 MB y en un
# temporal del disco por encima), así que no puede crecer sin límite.
MAX_ARCHIVE_BYTES = 500 * 1024 * 1024
_ARCHIVE_IN_MEMORY = 32 * 1024 * 1024


# --- Subir -----------------------------------------------------------------------------------


def upload_request_limit() -> int:
    """Cuántos bytes admite como máximo una petición que sube archivos, con los valores de
    hoy: el máximo de archivos por envío con su tamaño máximo cada uno, más un margen para
    el resto del formulario. Flask la usa para rechazar con 413 antes de leer el cuerpo."""
    return value_of(settings.UPLOAD_MAX_BYTES) * MAX_FILES_PER_REQUEST + 1024 * 1024


def chosen_files(uploads: Iterable) -> list:
    """Sin las partes vacías que envía el navegador cuando no se elige ningún archivo."""
    return [upload for upload in uploads if getattr(upload, "filename", "")]


def save_uploads(
    files: list,
    *,
    actor: User,
    owner: dict,
    already: int,
    full_message: str,
    error: type[Exception],
) -> list[Attachment]:
    """Guarda `files` y los registra con su dueño (`owner`, por ejemplo `{"tarea_id": 7}`).

    Valida cada archivo (tipo, firma y tamaño), la cantidad por envío y el máximo de quien los
    recibe, que ya tiene `already`. Si algo falla lanza `error` y no queda ningún archivo físico
    de este envío. `full_message` recibe `{max}` y `{current}`.
    """
    if len(files) > MAX_FILES_PER_REQUEST:
        raise error(f"Puedes adjuntar hasta {MAX_FILES_PER_REQUEST} archivos a la vez.")

    max_files = value_of(settings.UPLOAD_MAX_FILES_PER_TICKET)
    max_bytes = value_of(settings.UPLOAD_MAX_BYTES)
    root = current_app.config["UPLOADS_DIR"]

    if already + len(files) > max_files:
        raise error(full_message.format(max=max_files, current=already))

    stored = []
    attachments = []

    try:
        for upload in files:
            try:
                stored.append(store_upload(upload, root, max_bytes))
            except UploadError as problem:
                raise error(str(problem)) from problem

        for item in stored:
            attachment = Attachment(
                **owner,
                nombre_original=item.original_name,
                nombre_interno=item.internal_name,
                ruta_archivo=item.relative_path,
                mime_type=item.mime_type,
                tamano_bytes=item.size,
                hash=item.sha256,
                usuario_subida_id=actor.id,
            )
            db.session.add(attachment)
            attachments.append(attachment)

        db.session.flush()
    except BaseException:
        # Lo ya guardado de este envío no debe quedar disponible.
        for item in stored:
            remove_file(root, item.relative_path)

        raise

    return attachments


def discard_files(relative_paths: Iterable[str]) -> None:
    """Borra los archivos físicos de adjuntos cuya transacción no se confirmó
    (compensación, docs/10, sección 67). Recibe las rutas relativas, porque tras
    un rollback los objetos ya no se pueden leer."""
    root = current_app.config["UPLOADS_DIR"]

    for relative in relative_paths:
        remove_file(root, relative)


# --- Mostrar y descargar ---------------------------------------------------------------------


def attachment_path(attachment: Attachment):
    """Ruta física de un adjunto, resuelta contra la raíz configurada."""
    return absolute_path(
        current_app.config["UPLOADS_DIR"],
        attachment.ruta_archivo,
    )


def shown_file(attachment: Attachment) -> dict:
    """Cómo se muestra un archivo: su grupo, su icono y si tiene vista previa."""
    return {
        "file": attachment,
        "kind": file_kind(attachment.nombre_original),
        "icon": file_icon(attachment.nombre_original),
        "previewable": is_previewable(attachment.mime_type),
    }


def download_response(attachment: Attachment):
    """El archivo, siempre como descarga: nunca se interpreta en el navegador."""
    response = send_file(
        _physical_file_or_404(attachment),
        mimetype=attachment.mime_type,
        as_attachment=True,
        download_name=attachment.nombre_original,
    )
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Cache-Control"] = "private, no-store"
    # Más estricta que la general: el contenido lo subió una persona (`security/headers.py`).
    response.headers["Content-Security-Policy"] = ATTACHMENT_POLICY

    return response


def preview_response(attachment: Attachment):
    """La imagen tal cual, para las miniaturas y el visor. Solo las imágenes que el navegador
    sabe mostrar (`PREVIEWABLE_TYPES`): cualquier otro archivo responde 404.

    - Se sirve con el tipo guardado (validado al subir por su firma) y `nosniff`: el
      navegador no puede tomarla por otra cosa. La política `default-src 'none'; sandbox`
      impide que haga nada aunque alguien la abra sola.
    - `private, no-cache` con la huella guardada como `ETag`: el navegador la conserva,
      pero pregunta cada vez. Si no cambió, la respuesta es un 304 vacío y la autorización
      se comprueba igual en cada petición.
    """
    if not is_previewable(attachment.mime_type):
        abort(404)

    response = send_file(
        _physical_file_or_404(attachment),
        mimetype=attachment.mime_type,
        as_attachment=False,
        etag=attachment.hash,
        conditional=True,
        max_age=0,
    )
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Cache-Control"] = "private, no-cache"
    response.headers["Content-Security-Policy"] = ATTACHMENT_POLICY

    return response


def _physical_file_or_404(attachment: Attachment):
    """La ruta del archivo de un adjunto; 404 si no está (y se anota en el log)."""
    try:
        path = attachment_path(attachment)
    except ValueError:
        abort(404)

    if not path.is_file():
        current_app.logger.error("Adjunto sin archivo físico: archivo_id=%s", attachment.id)
        abort(404)

    return path


# --- Descargar todo --------------------------------------------------------------------------


def build_zip(attachments: list[Attachment], *, place: str, error: type[Exception]):
    """Un ZIP con esos adjuntos, que quien llama ya filtró según quién los pide.

    Devuelve `(archivo, cantidad)`, con el archivo al principio y listo para enviarse;
    quien llama lo cierra. Lanza `error` si no hay nada que descargar o si la suma pasa de
    `MAX_ARCHIVE_BYTES`. `place` es de quién son, para el mensaje: «este ticket».

    - Los nombres van sin carpetas (los guardados ya vienen depurados por `clean_filename`)
      y sin repetirse: «informe.pdf» e «informe (2).pdf».
    - Solo se comprime el texto; una imagen, un PDF, un documento de Office o un comprimido
      ya vienen comprimidos y volver a hacerlo solo gasta tiempo (como en los respaldos).
    - Un adjunto sin su archivo físico se omite y se anota en el log.
    """
    if not attachments:
        raise error(f"{place.capitalize()} no tiene archivos para descargar.")

    if sum(attachment.tamano_bytes for attachment in attachments) > MAX_ARCHIVE_BYTES:
        raise error(
            f"Los archivos de {place} son demasiados para descargarlos juntos: "
            "descárgalos de a uno."
        )

    # Se devuelve abierto a propósito: lo cierra la respuesta que lo envía.
    target = tempfile.SpooledTemporaryFile(max_size=_ARCHIVE_IN_MEMORY)  # noqa: SIM115
    used: set[str] = set()
    count = 0

    try:
        with zipfile.ZipFile(target, "w") as archive:
            for attachment in attachments:
                try:
                    path = attachment_path(attachment)
                except ValueError:
                    path = None

                if path is None or not path.is_file():
                    current_app.logger.error(
                        "Adjunto sin archivo físico: archivo_id=%s", attachment.id
                    )
                    continue

                archive.write(
                    path,
                    arcname=_unique_name(attachment.nombre_original, used),
                    compress_type=(
                        zipfile.ZIP_DEFLATED
                        if attachment.mime_type.startswith("text/")
                        else zipfile.ZIP_STORED
                    ),
                )
                count += 1
    except BaseException:
        target.close()
        raise

    if count == 0:
        target.close()
        raise error(f"Los archivos de {place} no están disponibles.")

    target.seek(0)

    return target, count


def zip_response(archive, name: str):
    response = send_file(
        archive, mimetype="application/zip", as_attachment=True, download_name=name
    )
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Cache-Control"] = "private, no-store"

    return response


def _unique_name(name: str, used: set[str]) -> str:
    """`name` o, si ya está en el ZIP, «nombre (2).ext», «nombre (3).ext»..."""
    candidate = name
    # La extensión tal como se subió («Informe.PDF» sigue siendo «.PDF»).
    stem, dot, extension = name.rpartition(".")
    stem, suffix = (stem, f".{extension}") if dot and stem else (name, "")
    number = 2

    while candidate.lower() in used:
        candidate = f"{stem} ({number}){suffix}"
        number += 1

    used.add(candidate.lower())

    return candidate
