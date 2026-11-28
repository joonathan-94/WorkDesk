"""Reglas del frontend que ninguna otra prueba vigila (AGENTS.md, sección 11; docs/11, 41.1).

- **Colores solo con tokens `--wd-*`.** Se definen en `app.css`; ninguna otra hoja,
  plantilla ni script escribe un color a mano. Cuatro hojas anteriores a esa regla aún
  tienen colores escritos (pasan a tokens en `v0.9.0`, antes del tema oscuro): su número
  **solo puede bajar**.
- **Nada de JavaScript ni de estilos en línea** (la política de contenido de
  `security/headers.py` los bloquearía en el navegador, no en los tests). El largo de una
  barra es una clase de `sizes.css` (`wd-w-42`), no un `style="width: 42%"`.
- **Cada script es un módulo** (`type="module"`): un módulo tiene su propio ámbito, y dos
  scripts clásicos que declaraban el mismo nombre (`const toggle`) en la misma página hacían
  que el segundo no se ejecutara. Solo dos son clásicos, a propósito: el de Bootstrap (de
  terceros) y el que aplica la sidebar contraída antes de pintar.
- **Nada de Internet:** WorkDesk funciona sin conexión, así que no hay recursos externos.
- **Todo parcial incluido existe.**
"""

import re
from pathlib import Path

import pytest

PACKAGE = Path(__file__).resolve().parent.parent / "src" / "workdesk"
TEMPLATES = PACKAGE / "templates"
STATIC = PACKAGE / "static"
TOKENS_FILE = "app.css"

# Colores escritos a mano que quedan en hojas anteriores a los tokens. Al pasarlos a
# tokens hay que bajar la cifra; nunca subirla.
PENDING_COLORS = {"auth.css": 17, "errors.css": 2, "layout.css": 20, "theme.css": 56}

_COLOR = re.compile(
    r"(?<![\w&])#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3,4})\b"
    r"|\b(?:rgba?|hsla?)\(\s*\d"
)
_INLINE_SCRIPT = re.compile(r"<script(?![^>]*\bsrc=)[^>]*>")
_EVENT_HANDLER = re.compile(r"<[^<>{}]*\son[a-z]+\s*=")
_EXTERNAL = re.compile(r"(?:src|href|action)=[\"']https?://|url\([\"']?https?://|@import")
_INLINE_STYLE = re.compile(r"<[^<>{}]*\sstyle\s*=|<style\b")
_SCRIPT_TAG = re.compile(r"<script\b[^>]*>", re.DOTALL)
_SCRIPT_STYLE = re.compile(r"setAttribute\(\s*[\"']style|\.style\.cssText|style\s*=\s*[\"']")
# Los dos scripts clásicos (ver el docstring).
CLASSIC_SCRIPTS = {"vendor/bootstrap/js/bootstrap.bundle.min.js", "js/common/sidebar-state.js"}
_INCLUDE = re.compile(r"\{%-?\s*(?:include|extends|from|import)\s+[\"']([^\"']+)[\"']")


def _templates() -> list[Path]:
    return sorted(TEMPLATES.rglob("*.html"))


def _own(pattern: str) -> list[Path]:
    """Los archivos estáticos propios (los de `vendor` son de terceros y no se tocan)."""
    return sorted(p for p in STATIC.rglob(pattern) if "vendor" not in p.parts)


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _matching(paths, pattern) -> list[str]:
    return [p.relative_to(PACKAGE).as_posix() for p in paths if pattern.search(_read(p))]


def test_there_are_files_to_check():
    assert len(_templates()) > 50
    assert len(_own("*.css")) >= 8
    assert len(_own("*.js")) >= 8


def test_templates_and_scripts_write_no_colors():
    assert _matching(_templates() + _own("*.js"), _COLOR) == []


@pytest.mark.parametrize(
    "sheet", [p for p in _own("*.css") if p.name != TOKENS_FILE], ids=lambda p: p.name
)
def test_style_sheets_use_tokens(sheet):
    found = len(_COLOR.findall(_read(sheet)))
    allowed = PENDING_COLORS.get(sheet.name, 0)

    assert found <= allowed, (
        f"{sheet.name} tiene {found} colores escritos a mano (máximo {allowed}): usa un "
        "token --wd-* y, si falta, defínelo en app.css."
    )
    assert found == allowed, (
        f"{sheet.name} ya solo tiene {found}: baja su cifra en PENDING_COLORS."
    )


def test_the_tokens_file_only_writes_colors_in_tokens():
    sheet = next(p for p in _own("*.css") if p.name == TOKENS_FILE)
    content = re.sub(r"/\*.*?\*/", "", _read(sheet), flags=re.DOTALL)
    # Cada declaración (puede ocupar varias líneas, como una sombra).
    stray = [
        declaration.strip()
        for declaration in re.split(r"[;{}]", content)
        if _COLOR.search(declaration) and not declaration.strip().startswith("--wd-")
    ]

    assert stray == []


def test_templates_have_no_inline_javascript():
    assert _matching(_templates(), _INLINE_SCRIPT) == []
    assert _matching(_templates(), _EVENT_HANDLER) == []


def test_nothing_is_loaded_from_the_internet():
    assert _matching(_templates() + _own("*.css") + _own("*.js"), _EXTERNAL) == []


def test_every_referenced_template_exists():
    missing = sorted(
        f"{path.relative_to(TEMPLATES).as_posix()} → {name}"
        for path in _templates()
        for name in _INCLUDE.findall(_read(path))
        if not (TEMPLATES / name).is_file()
    )

    assert missing == []


def test_templates_have_no_inline_styles():
    assert _matching(_templates(), _INLINE_STYLE) == []


def test_scripts_never_write_inline_styles():
    assert _matching(_own("*.js"), _SCRIPT_STYLE) == []


def test_every_script_is_a_module_except_the_two_classic_ones():
    classic = sorted(
        f"{path.relative_to(TEMPLATES).as_posix()}: {re.search(r"filename='([^']+)'", tag).group(1)}"
        for path in _templates()
        for tag in _SCRIPT_TAG.findall(_read(path))
        if 'type="module"' not in tag
    )

    assert classic == [f"layouts/app.html: {name}" for name in sorted(CLASSIC_SCRIPTS)]


def test_the_size_classes_cover_every_percentage():
    sheet = _read(STATIC / "css" / "sizes.css")

    for axis, prop in (("w", "width"), ("h", "height")):
        for percent in range(101):
            assert f".wd-{axis}-{percent} {{ {prop}: {percent}%; }}" in sheet, (axis, percent)


def test_only_the_base_layout_writes_the_document_skeleton():
    """La cabecera (los favicons, la codificación, el `viewport`) se escribe una sola vez:
    el layout principal, el inicio de sesión, el cambio de contraseña obligatorio y las
    páginas de error heredan de `layouts/base.html`."""
    skeletons = [
        path.relative_to(TEMPLATES).as_posix()
        for path in _templates()
        if "<!doctype" in _read(path).lower()
    ]

    assert skeletons == ["layouts/base.html"]


def test_the_collapsed_sidebar_is_applied_before_the_page_is_painted():
    """Si la preferencia se aplicara al final de la página, la barra se pintaría ancha y se
    encogería con su transición en cada navegación. El script va en el `<head>`, clásico y
    sin `defer`: se ejecuta antes del primer pintado."""
    layout = _read(TEMPLATES / "layouts" / "app.html")
    head = layout[: layout.index("{% block body %}")]
    (tag,) = [t for t in _SCRIPT_TAG.findall(head) if "sidebar-state.js" in t]

    assert not re.search(r"\b(?:defer|async|type=)", tag)
    assert "documentElement" in _read(STATIC / "js" / "common" / "sidebar-state.js")
    assert "document.body.classList" not in _read(STATIC / "js" / "common" / "layout.js")
