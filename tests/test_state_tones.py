"""El tono de los estados y las prioridades (RF-118; docs/11, 27.2 y 28; entrega 3 de `v0.9.0`).

Antes, cada estado guardaba un hexadecimal que nadie usaba: la insignia, las barras de los
reportes y las de la carga de trabajo elegían su color cada una por su cuenta, por el código
(y no coincidían: «Alta» era naranja en su insignia y ámbar en los gráficos). «Nuevo» y
«Cerrado» compartían la insignia gris. Ahora cada uno guarda un tono de una paleta cerrada
(`models/tone.py`) y todo lo que lo pinta lo lee de ahí:

- cada tono tiene sus tokens y sus clases, y su texto se lee sobre su fondo (AA);
- el Administrador elige el tono de cada estado, nunca el de otro estado y nunca el rojo;
- la insignia, las barras de los reportes y las de la carga de trabajo siguen al tono
  guardado, no al código.
"""

import re
import threading
from pathlib import Path

import pytest

from src.workdesk.audit import AuditAction
from src.workdesk.catalogs.flow import ToneInUseError, update_state
from src.workdesk.catalogs.service import CatalogRuleError
from src.workdesk.extensions import db
from src.workdesk.models import AdminAuditLog, Estado, Prioridad
from src.workdesk.models.tone import (
    PRIORITY_TONE_BY_CODE,
    STATE_TONE_BY_CODE,
    STATE_TONES,
    TONE_CHECK,
    TONE_LABELS,
    Tone,
)
from tests.ticket_helpers import login, make_ticket, person, text

CSS = Path(__file__).resolve().parent.parent / "src" / "workdesk" / "static" / "css"
STATES_URL = "/admin/states"


def _tokens() -> dict[str, str]:
    css = re.sub(r"/\*.*?\*/", "", (CSS / "app.css").read_text(encoding="utf-8"), flags=re.DOTALL)

    return dict(re.findall(r"^\s*(--wd-[\w-]+)\s*:\s*([^;]+);", css, re.MULTILINE))


def _contrast(first: str, second: str) -> float:
    """El contraste de dos colores #rrggbb según WCAG 2.2."""

    def luminance(color):
        channels = [int(color[i : i + 2], 16) / 255 for i in (1, 3, 5)]
        linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]

        return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]

    light, dark = sorted((luminance(first), luminance(second)), reverse=True)

    return (light + 0.05) / (dark + 0.05)


# --- La paleta (sin base de datos) ---------------------------------------------------------


def test_every_tone_has_its_tokens_and_its_classes():
    tokens = _tokens()
    theme = (CSS / "theme.css").read_text(encoding="utf-8")

    for tone in Tone:
        for part in ("bg", "text", "strong"):
            assert f"--wd-tone-{tone}-{part}" in tokens, f"falta --wd-tone-{tone}-{part}"

        badge = re.search(rf"\.badge-tone-{tone} \{{([^}}]*)\}}", theme)
        fill = re.search(rf"\.wd-fill-{tone} \{{([^}}]*)\}}", theme)

        assert badge and f"var(--wd-tone-{tone}-bg)" in badge[1] and f"var(--wd-tone-{tone}-text)" in badge[1]
        assert fill and f"var(--wd-tone-{tone}-strong)" in fill[1]


@pytest.mark.parametrize("tone", list(Tone))
def test_the_text_of_every_tone_reads_on_its_background(tone):
    tokens = _tokens()

    assert _contrast(tokens[f"--wd-tone-{tone}-text"], tokens[f"--wd-tone-{tone}-bg"]) >= 4.5


def test_the_palette_is_closed_and_complete():
    assert set(TONE_LABELS) == set(Tone)
    assert TONE_CHECK == "tono IN (" + ", ".join(f"'{tone}'" for tone in Tone) + ")"
    # El rojo dice «peligro»: no es el tono de ningún estado.
    assert Tone.RED not in STATE_TONES
    assert set(STATE_TONE_BY_CODE.values()) <= set(STATE_TONES)
    # Los seis estados estructurales, cada uno con un tono distinto.
    assert len(set(STATE_TONE_BY_CODE.values())) == len(STATE_TONE_BY_CODE) == 6
    assert set(PRIORITY_TONE_BY_CODE) == {"BAJA", "MEDIA", "ALTA", "CRITICA"}


def test_the_tones_are_the_ones_of_the_design_system():
    """docs/11 (27.2 y 28), escrito aquí a mano: el mapa de `models/tone.py` es la fuente de
    los datos iniciales, así que compararlo consigo mismo no probaría nada."""
    assert STATE_TONE_BY_CODE == {
        "NUEVO": "slate",
        "ASIGNADO": "purple",
        "EN_PROGRESO": "blue",
        "EN_ESPERA": "amber",
        "RESUELTO": "green",
        "CERRADO": "gray",
    }
    assert PRIORITY_TONE_BY_CODE == {"BAJA": "gray", "MEDIA": "blue", "ALTA": "orange", "CRITICA": "red"}


def test_new_and_closed_no_longer_look_the_same():
    """docs/11 (27.2): «Nuevo» es azul grisáceo y «Cerrado», gris."""
    assert (STATE_TONE_BY_CODE["NUEVO"], STATE_TONE_BY_CODE["CERRADO"]) == (Tone.SLATE, Tone.GRAY)

    tokens = _tokens()

    assert tokens["--wd-tone-slate-bg"] != tokens["--wd-tone-gray-bg"]
    assert tokens["--wd-tone-slate-text"] != tokens["--wd-tone-gray-text"]


def test_no_template_or_module_decides_a_colour_by_the_code_any_more():
    """La insignia, los reportes y la carga de trabajo leían el código para elegir el color;
    ahora solo `models/tone.py` (los datos iniciales) relaciona un código con un tono."""
    package = CSS.parent.parent
    sources = [*(package / "templates").rglob("*.html"), *package.rglob("*.py")]
    allowed = {package / "models" / "tone.py", package / "seeds" / "catalogs.py"}
    pattern = re.compile(r"""['"](?:EN_PROGRESO|EN_ESPERA|CRITICA)['"]\s*:\s*['"](?:primary|warning|danger|neutral|orange)""")

    offenders = [str(path.relative_to(package)) for path in sources if path not in allowed and pattern.search(path.read_text(encoding="utf-8"))]

    assert offenders == []


# --- El servicio ---------------------------------------------------------------------------


def state(code) -> Estado:
    return db.session.scalar(db.select(Estado).where(Estado.codigo == code))


@pytest.fixture()
def admin(make_user, catalog):
    return make_user("ADMINISTRADOR", username="admin")


def _change(code, tone, *, actor_id, name=None):
    target = state(code)
    changed = update_state(
        target,
        actor=person(actor_id),
        nombre_visible=name or target.nombre_visible,
        descripcion=target.descripcion,
        tono=tone,
    )
    db.session.commit()

    return changed


def test_the_initial_data_gives_every_state_and_priority_its_tone(app, catalog):
    with app.app_context():
        assert {s.codigo: s.tono for s in db.session.scalars(db.select(Estado))} == STATE_TONE_BY_CODE
        assert {p.codigo: p.tono for p in db.session.scalars(db.select(Prioridad))} == PRIORITY_TONE_BY_CODE


def test_a_state_takes_a_free_tone_and_the_change_is_audited(app, admin):
    with app.app_context():
        assert _change("EN_PROGRESO", "orange", actor_id=admin["id"]) is True
        assert state("EN_PROGRESO").tono == "orange"

        (entry,) = db.session.scalars(
            db.select(AdminAuditLog).where(AdminAuditLog.accion == AuditAction.ESTADO_MODIFICADO)
        )

        assert entry.detalle == "EN_PROGRESO"
        assert (entry.valor_anterior, entry.valor_nuevo) == ({"tono": "blue"}, {"tono": "orange"})


def test_the_same_tone_is_not_a_change(app, admin):
    with app.app_context():
        assert _change("EN_PROGRESO", "blue", actor_id=admin["id"]) is False
        # Sin tono, el estado conserva el suyo.
        assert _change("EN_PROGRESO", None, actor_id=admin["id"]) is False
        assert state("EN_PROGRESO").tono == "blue"


def test_a_state_cannot_take_the_tone_of_another(app, admin):
    with app.app_context():
        with pytest.raises(ToneInUseError, match="«Cerrado»"):
            _change("NUEVO", "gray", actor_id=admin["id"])

        db.session.rollback()

        assert state("NUEVO").tono == "slate"


@pytest.mark.parametrize("tone", ["red", "pink", "#000000", ""])
def test_a_state_only_takes_a_tone_of_its_palette(app, admin, tone):
    with app.app_context(), pytest.raises(CatalogRuleError, match="tonos de la lista"):
        _change("NUEVO", tone, actor_id=admin["id"])


def test_the_database_refuses_a_tone_outside_the_palette_or_a_repeated_one(app, catalog):
    from sqlalchemy.exc import IntegrityError

    with app.app_context():
        for statement in (
            "UPDATE estados SET tono = 'pink' WHERE codigo = 'NUEVO'",
            "UPDATE estados SET tono = 'gray' WHERE codigo = 'NUEVO'",
            "UPDATE prioridades SET tono = 'pink' WHERE codigo = 'BAJA'",
        ):
            with pytest.raises(IntegrityError):
                db.session.execute(db.text(statement))

            db.session.rollback()


def test_two_states_given_the_same_free_tone_at_once_keep_different_tones(app, make_user, admin):
    """Las seis filas se bloquean mientras se comprueba: dos Administradores que dan a la
    vez el mismo tono libre a dos estados no pueden dejarlos iguales."""
    other = make_user("ADMINISTRADOR", username="otro_admin")
    barrier = threading.Barrier(2)
    outcomes = []

    def attempt(code, user_id):
        with app.app_context():
            actor = person(user_id)
            target = state(code)
            barrier.wait(timeout=10)

            try:
                update_state(
                    target,
                    actor=actor,
                    nombre_visible=target.nombre_visible,
                    descripcion=target.descripcion,
                    tono="orange",
                )
                db.session.commit()
                outcomes.append("ok")
            except ToneInUseError:
                db.session.rollback()
                outcomes.append("en uso")
            finally:
                db.session.remove()

    threads = [
        threading.Thread(target=attempt, args=("NUEVO", admin["id"])),
        threading.Thread(target=attempt, args=("ASIGNADO", other["id"])),
    ]

    for thread in threads:
        thread.start()

    for thread in threads:
        thread.join(timeout=30)

    assert sorted(outcomes) == ["en uso", "ok"]

    with app.app_context():
        assert [s.tono for s in db.session.scalars(db.select(Estado))].count("orange") == 1


# --- La pantalla ---------------------------------------------------------------------------


def _edit_url(app, code):
    with app.app_context():
        return f"{STATES_URL}/{state(code).id}/edit"


def test_the_edit_screen_offers_the_tones_and_marks_the_ones_in_use(client, app, admin):
    login(client, admin)
    page = client.get(_edit_url(app, "NUEVO")).get_data(as_text=True)
    options = re.findall(r'<input\s[^>]*name="tono"[^>]*>', page)

    assert len(options) == len(STATE_TONES)
    assert 'value="red"' not in page
    # El suyo, marcado; los de los otros cinco estados, deshabilitados y con su dueño.
    assert [o for o in options if "checked" in o] == [o for o in options if 'value="slate"' in o]
    assert sum("disabled" in o for o in options) == 5
    assert "en uso por «Cerrado»" in text(client.get(_edit_url(app, "NUEVO")))


def test_the_edit_screen_saves_the_tone(client, app, admin):
    login(client, admin)
    response = client.post(
        _edit_url(app, "EN_ESPERA"),
        data={"nombre_visible": "En espera", "descripcion": "", "tono": "orange"},
        follow_redirects=True,
    )

    assert "se actualizó" in text(response)

    with app.app_context():
        assert state("EN_ESPERA").tono == "orange"


@pytest.mark.parametrize(
    ("tone", "message"),
    [("gray", "ya es el de «Cerrado»"), ("red", "Elige uno de los tonos de la lista.")],
)
def test_the_edit_screen_explains_a_tone_that_cannot_be_chosen(client, app, admin, tone, message):
    login(client, admin)
    response = client.post(_edit_url(app, "NUEVO"), data={"nombre_visible": "Nuevo", "descripcion": "", "tono": tone})

    assert response.status_code == 200
    assert message in text(response)

    with app.app_context():
        assert state("NUEVO").tono == "slate"


# --- Lo que lo pinta sigue al tono guardado -------------------------------------------------


def test_badges_and_bars_follow_the_stored_tone_not_the_code(client, app, admin, catalog):
    make_ticket(app, catalog, admin["id"])

    with app.app_context():
        _change("NUEVO", "orange", actor_id=admin["id"])
        db.session.execute(db.text("UPDATE prioridades SET tono = 'purple' WHERE codigo = 'MEDIA'"))
        db.session.commit()

    login(client, admin)
    listing = client.get("/tickets").get_data(as_text=True)
    report = client.get("/reports").get_data(as_text=True)
    workload = client.get("/workload").get_data(as_text=True)

    # La insignia del estado «Nuevo» y la de la prioridad «Media», en el listado.
    assert "badge-tone-orange" in listing
    assert "badge-tone-purple" in listing
    assert "badge-tone-slate" not in listing
    # Las barras de los reportes (por estado y por prioridad) y la leyenda de la carga.
    assert "report-bar wd-fill-orange" in report
    assert "report-bar wd-fill-purple" in report
    assert "wd-fill-purple legend-swatch" in workload


def test_new_and_closed_are_told_apart_on_the_states_screen(client, app, admin):
    login(client, admin)
    page = client.get(STATES_URL).get_data(as_text=True)

    assert "badge-tone-slate" in page
    assert "badge-tone-gray" in page
