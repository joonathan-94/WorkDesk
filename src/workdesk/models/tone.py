"""La paleta cerrada de tonos de los estados y las prioridades (RF-118; docs/11, 27.2 y 28).

Un estado o una prioridad no guarda un color, guarda un **tono**: un nombre de esta lista.
Cada tono es un trío de tokens de `static/css/app.css` (`--wd-tone-<tono>-bg`, `-text` y
`-strong`), así que se ve igual en todas las pantallas y el tema oscuro solo tendrá que dar
otros valores a esos tokens. Un hexadecimal elegido a mano no podría hacer ninguna de las
dos cosas. `tests/test_tones.py` comprueba que cada tono tiene sus tokens y sus clases y que
su texto se lee sobre su fondo (contraste AA).
"""

from enum import StrEnum


class Tone(StrEnum):
    GRAY = "gray"
    SLATE = "slate"
    BLUE = "blue"
    PURPLE = "purple"
    AMBER = "amber"
    ORANGE = "orange"
    GREEN = "green"
    RED = "red"


TONE_LABELS = {
    Tone.GRAY: "Gris",
    Tone.SLATE: "Azul grisáceo",
    Tone.BLUE: "Azul",
    Tone.PURPLE: "Morado",
    Tone.AMBER: "Ámbar",
    Tone.ORANGE: "Naranja",
    Tone.GREEN: "Verde",
    Tone.RED: "Rojo",
}

# Los tonos que puede tener un estado. El rojo queda fuera: en WorkDesk el rojo dice
# «peligro» (una acción destructiva, un SLA vencido, la prioridad crítica) y un estado del
# flujo no lo es.
STATE_TONES = tuple(tone for tone in Tone if tone is not Tone.RED)

# El tono de cada estado y prioridad estructural (docs/11, 27.2 y 28). Lo usan los datos
# iniciales y la migración que pasó del color al tono; después, el de cada estado lo elige
# el Administrador.
STATE_TONE_BY_CODE = {
    "NUEVO": Tone.SLATE,
    "ASIGNADO": Tone.PURPLE,
    "EN_PROGRESO": Tone.BLUE,
    "EN_ESPERA": Tone.AMBER,
    "RESUELTO": Tone.GREEN,
    "CERRADO": Tone.GRAY,
}
PRIORITY_TONE_BY_CODE = {
    "BAJA": Tone.GRAY,
    "MEDIA": Tone.BLUE,
    "ALTA": Tone.ORANGE,
    "CRITICA": Tone.RED,
}

# La restricción de la base de datos: solo un tono de la lista.
TONE_CHECK = "tono IN (" + ", ".join(f"'{tone.value}'" for tone in Tone) + ")"
