"""Formato de datos para las plantillas."""

from datetime import UTC, date, datetime
from decimal import Decimal
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from flask import current_app


def app_zone():
    """Zona horaria de la aplicación; UTC si la configurada no existe."""
    try:
        return ZoneInfo(current_app.config["APP_TIMEZONE"])
    except ZoneInfoNotFoundError:
        return UTC


def local_day(now: datetime) -> date:
    """Qué día es en la zona horaria de la aplicación."""
    return now.astimezone(app_zone()).date()


def start_of_local_day(value: date) -> datetime:
    """Primer instante del día `value` en la zona horaria de la aplicación.

    Sirve para filtrar por fecha: quien elige "5 de marzo" piensa en su día
    local, no en el día UTC.
    """
    return datetime(value.year, value.month, value.day, tzinfo=app_zone())


def format_duration(minutes: int | None) -> str:
    """Una duración como la lee una persona: «30 min», «4 h» o «1 h 30 min».

    Sin valor (por ejemplo, un objetivo que no se definió) muestra «—». Una
    duración negativa es un error de quien llama, no algo que mostrar.
    """
    if minutes is None:
        return "—"

    if minutes < 0:
        raise ValueError("Una duración no puede ser negativa.")

    hours, rest = divmod(minutes, 60)

    if hours == 0:
        return f"{rest} min"

    if rest == 0:
        return f"{hours} h"

    return f"{hours} h {rest} min"


# Palabras por minuto de una lectura tranquila en pantalla.
WORDS_PER_MINUTE = 200


def reading_time(text: str | None) -> str:
    """«Lectura de N min» de un texto (al menos un minuto): ayuda a decidir si leerlo ahora."""
    minutes = max(1, round(len((text or "").split()) / WORDS_PER_MINUTE))

    return f"Lectura de {minutes} min"


def format_elapsed(seconds: float | None) -> str:
    """Un tiempo corrido como lo lee una persona: «45 min», «3 h 42 min» o «2 d 19 h».

    Es el tiempo de reloj (por ejemplo, de la creación a la resolución de un ticket), así
    que desde un día se cuenta en días y horas; los objetivos de SLA, que son tiempo
    laboral, usan `format_duration`. Se redondea al minuto más cercano y lo que no llega a
    un minuto se dice así. Sin valor muestra «—».
    """
    if seconds is None:
        return "—"

    if seconds < 0:
        raise ValueError("Un tiempo no puede ser negativo.")

    minutes = round(seconds / 60)

    if minutes == 0:
        return "menos de 1 min"

    if minutes < 24 * 60:
        return format_duration(minutes)

    days, rest = divmod(round(minutes / 60), 24)

    return f"{days} d" if rest == 0 else f"{days} d {rest} h"


def format_size(size: int) -> str:
    """Un tamaño en bytes como lo lee una persona: «500 KB», «1,5 MB» o «931,3 GB».

    Desde 1 MB se muestran megabytes (y desde 1 GB, gigabytes, para un disco o un respaldo)
    con un decimal **hacia abajo** (un límite nunca aparenta ser mayor de lo que es); por
    debajo, kilobytes **hacia arriba** (un archivo de pocos bytes es «1 KB», no «0 KB»).
    """
    if size < 0:
        raise ValueError("Un tamaño no puede ser negativo.")

    for unit, factor in (("GB", 1024**3), ("MB", 1024**2)):
        if size >= factor:
            whole, decimal = divmod(size * 10 // factor, 10)

            return f"{whole} {unit}" if decimal == 0 else f"{whole},{decimal} {unit}"

    return f"{max(1, -(-size // 1024))} KB"


def local_datetime(value: datetime | None) -> str:
    """Muestra una fecha y hora en la zona horaria de la aplicación.

    La base de datos guarda las fechas con zona horaria (UTC); aquí se
    convierten a `APP_TIMEZONE` (docs/10, sección 79) para mostrarlas, con el
    formato día-mes-año hora:minuto. Si la zona configurada no existe, se
    muestra en UTC en lugar de fallar.
    """
    if value is None:
        return "—"

    if value.tzinfo is None:
        value = value.replace(tzinfo=UTC)

    return value.astimezone(app_zone()).strftime("%d-%m-%Y %H:%M")


def format_number(value: Decimal | int) -> str:
    """«1.500» o «2,5»: puntos de miles, coma decimal y sin ceros de más."""
    text = f"{value:,f}" if isinstance(value, Decimal) else f"{value:,}"
    whole, _, decimals = text.partition(".")
    decimals = decimals.rstrip("0")

    return whole.replace(",", ".") + (f",{decimals}" if decimals else "")


# --- Barras dibujadas en el servidor -----------------------------------------------------
#
# La política de contenido no admite estilos en línea (`style="width: 42%"`), así que el largo
# de una barra es una clase (`wd-w-42` o `wd-h-42`, en `static/css/sizes.css`): un entero
# entre 0 y 100.


def percent_step(value: float | None) -> int:
    """Un porcentaje como el entero de su clase de tamaño: entre 0 y 100, y nunca 0 si el
    valor no es 0 (una barra con algo nunca desaparece)."""
    number = float(value or 0)

    if number <= 0:
        return 0

    return min(100, max(1, round(number)))


def percent_shares(counts: list[int]) -> list[int]:
    """El porcentaje entero de cada parte de un total, sumando exactamente 100.

    Redondear cada parte por separado puede sumar 99 o 101 (tres tercios dan 33 + 33 + 33)
    y dejar un hueco al final de la barra. Con el método del mayor resto, cada parte recibe
    su parte entera y los puntos que faltan van a las de mayor fracción.
    """
    total = sum(counts)

    if total <= 0:
        return [0] * len(counts)

    exact = [count * 100 / total for count in counts]
    shares = [int(value) for value in exact]
    by_remainder = sorted(range(len(counts)), key=lambda i: exact[i] - shares[i], reverse=True)

    for index in by_remainder[: 100 - sum(shares)]:
        shares[index] += 1

    return shares
