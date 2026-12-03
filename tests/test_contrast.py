"""El contraste de los colores que el diseño combina (WCAG 2.2 AA; entrega 4 de `v0.9.0`).

Sin navegador: lee los tokens de `app.css` y calcula el contraste de cada par que la interfaz
pinta junto. Cambiar un color sin cuidado falla aquí, antes de recorrer ninguna pantalla. La
auditoría de cada pantalla en un navegador de verdad está en `test_browser.py`
(`accessibility_audit.js`).

- texto: 4,5:1;
- lo que no es texto pero hace falta ver (el borde de un campo, el anillo de foco, una barra
  de un gráfico): 3:1 (WCAG 1.4.11).
"""

import re
from pathlib import Path

import pytest

APP_CSS = Path(__file__).resolve().parent.parent / "src" / "workdesk" / "static" / "css" / "app.css"

TEXT = 4.5
NON_TEXT = 3.0

# (color, fondo, mínimo, qué es)
PAIRS = [
    ("--wd-text-primary", "--wd-background", TEXT, "texto sobre el fondo"),
    ("--wd-text-primary", "--wd-surface", TEXT, "texto sobre una tarjeta"),
    ("--wd-text-secondary", "--wd-surface", TEXT, "texto secundario sobre una tarjeta"),
    ("--wd-text-secondary", "--wd-control-bg", TEXT, "texto secundario sobre un campo"),
    ("--wd-text-secondary-on-background", "--wd-background", TEXT, "texto secundario sobre el fondo"),
    ("--wd-primary", "--wd-surface", TEXT, "un enlace sobre una tarjeta"),
    ("--wd-primary", "--wd-background", TEXT, "un enlace sobre el fondo"),
    ("--wd-on-primary", "--wd-primary", TEXT, "el texto del botón principal"),
    ("--wd-on-primary", "--wd-primary-hover", TEXT, "el botón principal bajo el ratón"),
    ("--wd-on-primary", "--wd-danger-strong", TEXT, "el texto del botón destructivo"),
    ("--wd-on-primary", "--wd-danger-hover", TEXT, "el botón destructivo bajo el ratón"),
    ("--wd-on-primary", "--wd-success-strong", TEXT, "el texto del botón de confirmar"),
    ("--wd-on-primary", "--wd-success-hover", TEXT, "el botón de confirmar bajo el ratón"),
    ("--wd-danger-text", "--wd-surface", TEXT, "un error sobre una tarjeta"),
    ("--wd-danger-text", "--wd-background", TEXT, "un error sobre el fondo"),
    ("--wd-code-text", "--wd-surface", TEXT, "un comando"),
    ("--wd-sidebar-text", "--wd-sidebar-bg", TEXT, "una opción de la barra lateral"),
    ("--wd-sidebar-text-strong", "--wd-sidebar-bg", TEXT, "la opción activa"),
    ("--wd-on-brand-muted", "--wd-sidebar-bg", TEXT, "el texto del panel de marca del login"),
    ("--wd-tone-amber-text", "--wd-warning-soft", TEXT, "el texto de una tarjeta de advertencia"),
    ("--wd-tone-red-text", "--wd-danger-soft", TEXT, "el texto de una tarjeta de peligro"),
    ("--wd-border-control", "--wd-control-bg", NON_TEXT, "el borde de un campo"),
    ("--wd-border-control", "--wd-surface", NON_TEXT, "el borde de un campo sobre una tarjeta"),
    ("--wd-focus-ring", "--wd-surface", NON_TEXT, "el anillo de foco sobre una tarjeta"),
    ("--wd-focus-ring", "--wd-background", NON_TEXT, "el anillo de foco sobre el fondo"),
    ("--wd-sidebar-focus", "--wd-sidebar-bg", NON_TEXT, "el foco en la barra lateral"),
]
# Las barras de los gráficos y los avisos tienen, cada tono, su par.
TONES = ("gray", "slate", "blue", "purple", "amber", "orange", "green", "red")
PAIRS += [(f"--wd-tone-{t}-strong", "--wd-surface", NON_TEXT, f"una barra {t}") for t in TONES]
PAIRS += [
    (f"--wd-tone-{t}-text", f"--wd-tone-{t}-subtle", TEXT, f"un aviso {t}")
    for t in ("gray", "blue", "green", "amber", "red")
]


def _tokens() -> dict[str, str]:
    css = re.sub(r"/\*.*?\*/", "", APP_CSS.read_text(encoding="utf-8"), flags=re.DOTALL)

    return {name: value.strip() for name, value in re.findall(r"^\s*(--wd-[\w-]+)\s*:\s*([^;]+);", css, re.MULTILINE)}


def _contrast(first: str, second: str) -> float:
    def luminance(color):
        channels = [int(color[i : i + 2], 16) / 255 for i in (1, 3, 5)]
        linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]

        return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]

    light, dark = sorted((luminance(first), luminance(second)), reverse=True)

    return (light + 0.05) / (dark + 0.05)


@pytest.mark.parametrize(("color", "background", "minimum", "what"), PAIRS, ids=[p[3] for p in PAIRS])
def test_the_colours_the_design_combines_reach_aa(color, background, minimum, what):
    tokens = _tokens()
    ratio = _contrast(tokens[color], tokens[background])

    assert ratio >= minimum, f"{what}: {tokens[color]} sobre {tokens[background]} da {ratio:.2f}:1"


def test_the_contrast_formula_is_the_one_of_wcag():
    assert round(_contrast("#000000", "#ffffff"), 1) == 21.0
    assert round(_contrast("#777777", "#ffffff"), 2) == 4.48
