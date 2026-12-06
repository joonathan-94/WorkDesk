"""Los archivos de marca (`static/img/brand/`) pesan poco y su geometría no cambia.

Los SVG de marca llevan el isotipo como un PNG incrustado en base64. Hasta `v1.0.0` ese PNG
aparecía repetido (en `href` y en `xlink:href`, y anidado como un SVG dentro de otro SVG) y el
del Login pesaba 3,2 MB, que se descargaban en cada instalación y en cada tema. Ahora cada
archivo lleva el PNG una sola vez, con los mismos bytes que el original (se comprobó pixel a
pixel, a los tamaños con que se usa, que el resultado se pinta igual).
"""

import re
from pathlib import Path

import pytest

BRAND = Path(__file__).resolve().parents[1] / "src" / "workdesk" / "static" / "img" / "brand"

SVG_FILES = sorted(path.name for path in BRAND.glob("workdesk-*.svg"))

# El isotipo es un PNG de 1213 x 1170 y no se reduce (el aspecto de la marca no cambia); el
# tope deja holgura sobre el mayor de hoy (unos 615 KB) y falla si alguien vuelve a duplicarlo.
MAX_BYTES = 700 * 1024

DATA_URI = re.compile(r'href="data:([a-z+/]+);base64,')


def _text(name: str) -> str:
    return (BRAND / name).read_bytes().decode("utf-8")


def test_the_brand_files_are_found():
    assert len(SVG_FILES) == 6


@pytest.mark.parametrize("name", SVG_FILES)
def test_a_brand_file_stays_under_its_size_cap(name):
    size = (BRAND / name).stat().st_size

    assert size <= MAX_BYTES, f"{name} pesa {size:,} bytes (tope {MAX_BYTES:,})"


@pytest.mark.parametrize("name", SVG_FILES)
def test_a_brand_file_embeds_its_image_once_and_directly(name):
    text = _text(name)
    kinds = [match.group(1) for match in DATA_URI.finditer(text)]

    assert "xlink:href" not in text, f"{name} repite la imagen en xlink:href"
    assert kinds == ["image/png"], f"{name} debe llevar un solo PNG incrustado, no {kinds}"


def test_the_sidebar_window_depends_on_the_geometry_of_the_inverse_logo():
    # `layout.css` recorta el logotipo inverso con las coordenadas de su interior (el isotipo
    # en x 24-474 e y 30-464 de un lienzo de 1800 x 520): cambiarlas desplazaría «WorkDesk».
    text = _text("workdesk-logo-inverse.svg")

    assert 'viewBox="0 0 1800 520"' in text
    assert re.search(r'<image\s+x="24"\s+y="30"\s+width="450"\s+height="434"', text)
