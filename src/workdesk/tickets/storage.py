"""Almacenamiento local de adjuntos (docs/10, secciones 61 a 69).

Solo se ocupa de los archivos: valida, escribe por bloques calculando el
SHA-256 y resuelve rutas. No toca la base de datos (eso es `attachments.py`).

Reglas:

- El nombre que entrega el usuario nunca es una ruta: se depura y solo se
  guarda como metadato. El archivo físico lleva un nombre UUID impredecible.
- Solo se aceptan las extensiones de `ALLOWED_TYPES` (lista blanca) y el
  contenido debe coincidir con su tipo (firma de bytes); no se confía en el
  nombre ni en el tipo MIME que declara el cliente.
- Se escribe primero en un archivo temporal, se comprueba el tamaño mientras
  se lee y solo entonces se mueve a su ubicación final: un archivo rechazado
  no queda disponible.
- Las rutas se resuelven siempre contra la raíz configurada y se comprueba
  que no salgan de ella.
"""

import contextlib
import hashlib
import os
import re
import time
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from ..formatting import format_size

# Máximo de archivos que se aceptan en un mismo envío.
MAX_FILES_PER_REQUEST = 5

CHUNK_SIZE = 64 * 1024
MAX_NAME_LENGTH = 150
TEMP_DIR = "_tmp"

_PNG = b"\x89PNG\r\n\x1a\n"

# extensión -> (tipo MIME, comprobación del contenido). Lista blanca: todo lo
# que no esté aquí se rechaza (ejecutables, scripts, HTML, SVG...). El MIME se
# deduce de la extensión validada.
#
# Los comprimidos (zip, 7z, rar, tar y sus variantes gz, bz2, xz y zst, de Windows,
# macOS y Linux) se guardan y se descargan tal cual: WorkDesk nunca los abre, así
# que lo que lleven dentro no lo ejecuta ni lo descomprime el servidor. Un
# `.tar.gz` se reconoce por su última extensión (`gz`).
ALLOWED_TYPES = {
    "png": ("image/png", "png"),
    "jpg": ("image/jpeg", "jpeg"),
    "jpeg": ("image/jpeg", "jpeg"),
    "gif": ("image/gif", "gif"),
    "webp": ("image/webp", "webp"),
    "pdf": ("application/pdf", "pdf"),
    "txt": ("text/plain", "text"),
    "log": ("text/plain", "text"),
    "csv": ("text/csv", "text"),
    "docx": (
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "zip",
    ),
    "xlsx": (
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        "zip",
    ),
    "pptx": (
        "application/vnd.openxmlformats-officedocument.presentationml.presentation",
        "zip",
    ),
    "zip": ("application/zip", "zip"),
    "7z": ("application/x-7z-compressed", "7z"),
    "rar": ("application/vnd.rar", "rar"),
    "tar": ("application/x-tar", "tar"),
    "gz": ("application/gzip", "gzip"),
    "tgz": ("application/gzip", "gzip"),
    "bz2": ("application/x-bzip2", "bzip2"),
    "xz": ("application/x-xz", "xz"),
    "zst": ("application/zstd", "zstd"),
}

# Las imágenes que el navegador muestra por sí mismo: tienen vista previa y se abren en
# el visor del ticket. Las demás solo se descargan.
PREVIEWABLE_TYPES = frozenset({"image/png", "image/jpeg", "image/gif", "image/webp"})

# Para la interfaz: el grupo de cada tipo (el filtro de la pestaña Archivos) y su icono
# de Bootstrap Icons.
_KINDS = {
    "image": ("Imágenes", "file-earmark-image"),
    "document": ("Documentos", "file-earmark-text"),
    "archive": ("Comprimidos", "file-earmark-zip"),
}
_KIND_OF_EXTENSION = {
    **dict.fromkeys(("png", "jpg", "jpeg", "gif", "webp"), "image"),
    **dict.fromkeys(("pdf", "txt", "log", "csv", "docx", "xlsx", "pptx"), "document"),
    **dict.fromkeys(("zip", "7z", "rar", "tar", "gz", "tgz", "bz2", "xz", "zst"), "archive"),
}
_ICON_OF_EXTENSION = {
    "pdf": "file-earmark-pdf",
    "docx": "file-earmark-word",
    "xlsx": "file-earmark-excel",
    "csv": "file-earmark-spreadsheet",
    "pptx": "file-earmark-ppt",
}

_CONTROL_CHARS = re.compile(r"[\x00-\x1f\x7f]")


class UploadError(ValueError):
    """Un archivo no cumple las reglas. El mensaje es para el usuario."""


@dataclass(frozen=True)
class StoredFile:
    original_name: str
    internal_name: str
    relative_path: str
    mime_type: str
    size: int
    sha256: str


def allowed_extensions() -> list[str]:
    return sorted(ALLOWED_TYPES)


def clean_filename(name: str | None) -> str:
    """Nombre depurado para guardarlo como metadato: sin directorios, sin
    caracteres de control y de largo acotado. Nunca se usa como ruta."""
    name = (name or "").replace("\\", "/").split("/")[-1]
    name = _CONTROL_CHARS.sub("", name).strip().strip(".").strip()

    if len(name) > MAX_NAME_LENGTH:
        stem, dot, ext = name.rpartition(".")
        keep = MAX_NAME_LENGTH - len(ext) - 1

        name = f"{stem[:keep]}.{ext}" if dot and keep > 0 else name[:MAX_NAME_LENGTH]

    return name or "archivo"


def extension_of(name: str) -> str:
    return name.rpartition(".")[2].lower() if "." in name else ""


def file_kind(name: str) -> str:
    """`image`, `document` o `archive`, por la extensión del nombre guardado."""
    return _KIND_OF_EXTENSION.get(extension_of(name), "document")


def file_icon(name: str) -> str:
    """El icono de Bootstrap Icons de un archivo, por su extensión."""
    return _ICON_OF_EXTENSION.get(extension_of(name)) or _KINDS[file_kind(name)][1]


def file_kinds() -> list[tuple[str, str]]:
    """Los grupos del filtro de la pestaña Archivos: (código, nombre)."""
    return [(code, label) for code, (label, _icon) in _KINDS.items()]


def is_previewable(mime_type: str) -> bool:
    return mime_type in PREVIEWABLE_TYPES


def store_upload(upload, root: str | Path, max_bytes: int) -> StoredFile:
    """Valida y guarda un archivo subido (`FileStorage`). Lanza `UploadError`.

    Lee por bloques: calcula el SHA-256 y cuenta los bytes sin cargar el
    archivo entero en memoria, y deja el resultado en `root/AAAA/MM/<uuid>`.
    """
    original = clean_filename(getattr(upload, "filename", None))
    extension = extension_of(original)

    if extension not in ALLOWED_TYPES:
        raise UploadError(
            f"«{original}»: el tipo de archivo no está permitido. Se aceptan: "
            f"{', '.join(allowed_extensions())}."
        )

    mime_type, kind = ALLOWED_TYPES[extension]
    root = Path(root)
    temp_dir = root / TEMP_DIR
    temp_dir.mkdir(parents=True, exist_ok=True)

    internal = uuid.uuid4().hex
    temp_path = temp_dir / internal
    digest = hashlib.sha256()
    size = 0

    try:
        with temp_path.open("wb") as target:
            while chunk := upload.stream.read(CHUNK_SIZE):
                if size == 0:
                    _check_signature(original, kind, chunk)

                size += len(chunk)

                if size > max_bytes:
                    raise UploadError(
                        f"«{original}» supera el tamaño máximo de "
                        f"{format_size(max_bytes)}."
                    )

                if kind == "text" and b"\x00" in chunk:
                    raise UploadError(
                        f"«{original}» no parece un archivo de texto."
                    )

                digest.update(chunk)
                target.write(chunk)

        if size == 0:
            raise UploadError(f"«{original}» está vacío.")

        now = datetime.now(UTC)
        relative = f"{now:%Y}/{now:%m}/{internal}"
        final = root / relative
        final.parent.mkdir(parents=True, exist_ok=True)
        os.replace(temp_path, final)
    except BaseException:
        # Un archivo rechazado (o un fallo a medias) no queda disponible.
        temp_path.unlink(missing_ok=True)
        raise

    return StoredFile(
        original_name=original,
        internal_name=internal,
        relative_path=relative,
        mime_type=mime_type,
        size=size,
        sha256=digest.hexdigest(),
    )


def absolute_path(root: str | Path, relative: str) -> Path:
    """Ruta física de un adjunto. Lanza `ValueError` si saldría de la raíz."""
    base = Path(root).resolve()
    path = (base / relative).resolve()

    if not path.is_relative_to(base):
        raise ValueError("Ruta fuera del almacenamiento de adjuntos.")

    return path


def remove_file(root: str | Path, relative: str) -> None:
    """Elimina un archivo físico (compensación si falla la base de datos)."""
    with contextlib.suppress(ValueError, OSError):
        absolute_path(root, relative).unlink(missing_ok=True)


# La firma de los formatos comprimidos que se reconocen por sus primeros bytes.
_SIGNATURES = {
    "7z": b"7z\xbc\xaf\x27\x1c",
    "rar": b"Rar!\x1a\x07",
    "gzip": b"\x1f\x8b",
    "bzip2": b"BZh",
    "xz": b"\xfd7zXZ\x00",
    "zstd": b"\x28\xb5\x2f\xfd",
}


def _check_signature(name: str, kind: str, first_chunk: bytes) -> None:
    if kind in _SIGNATURES:
        ok = first_chunk.startswith(_SIGNATURES[kind])
    else:
        ok = {
            "png": first_chunk.startswith(_PNG),
            "jpeg": first_chunk.startswith(b"\xff\xd8\xff"),
            "gif": first_chunk[:6] in (b"GIF87a", b"GIF89a"),
            "webp": first_chunk[:4] == b"RIFF" and first_chunk[8:12] == b"WEBP",
            "pdf": first_chunk.startswith(b"%PDF-"),
            # Un zip vacío empieza directamente por el final de su directorio.
            "zip": first_chunk[:4] in (b"PK\x03\x04", b"PK\x05\x06"),
            # La marca de un tar está en el byte 257 de su primera cabecera.
            "tar": first_chunk[257:262] == b"ustar",
            "text": True,
        }[kind]

    if not ok:
        raise UploadError(
            f"«{name}»: el contenido no coincide con su extensión."
        )


# Un archivo temporal más viejo que esto es el resto de una subida que se cortó.
STALE_TEMP_SECONDS = 60 * 60


def remove_stale_temp_files(
    root, *, max_age_seconds: int = STALE_TEMP_SECONDS, now: float | None = None
) -> int:
    """Borra los archivos de `root/_tmp` que lleven más de `max_age_seconds` sin cambios.

    `store_upload` borra su temporal ante cualquier error, pero si el proceso muere a mitad
    de una subida (se corta la luz, se mata el servidor) el archivo queda para siempre.
    Una subida real tarda segundos: pasada una hora, el temporal es un resto. Devuelve
    cuántos borró; si la carpeta no existe no hace nada.
    """
    temp_dir = Path(root) / TEMP_DIR
    limit = (time.time() if now is None else now) - max_age_seconds
    removed = 0

    if not temp_dir.is_dir():
        return 0

    for path in temp_dir.iterdir():
        try:
            if path.is_file() and path.stat().st_mtime < limit:
                path.unlink()
                removed += 1
        except FileNotFoundError:
            # Otra pasada (u otro planificador) lo borró entre el listado y el borrado.
            continue

    return removed
