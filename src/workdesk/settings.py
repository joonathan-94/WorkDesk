"""Definición única de los parámetros configurables de WorkDesk (números e
interruptores).

Cada parámetro tiene aquí su nombre, su clave en la tabla `configuracion`, su valor por
defecto y el rango en que tiene sentido. La variable de entorno es solo el valor inicial:
rige mientras el Administrador no guarde otro (`configuration.py`). Las pantallas de
configuración y la validación al iniciar leen de aquí, sin repetir los números.

No usa Flask ni la base de datos: se importa desde `config.py` antes de que exista la
aplicación.
"""

import os
from dataclasses import dataclass

# Límites de la longitud mínima de contraseña. Viven aquí (y no en `security`) porque este
# módulo no puede depender de nada de la aplicación: `security` lee la configuración.
# Suelo absoluto: ninguna configuración puede exigir menos que esto.
PASSWORD_LENGTH_FLOOR = 8
# Tope para evitar que una entrada enorme encarezca el hashing sin motivo.
PASSWORD_LENGTH_CEILING = 128


@dataclass(frozen=True)
class IntSetting:
    """Un parámetro entero: su variable de entorno, su clave en la tabla, su valor inicial y su
    rango válido."""

    key: str
    # Nombre del parámetro en la tabla `configuracion` (docs/09, sección 26.1). `None` en los
    # de la conexión con la base (`ENGINE_SETTINGS`), que solo se leen del entorno al iniciar.
    table_key: str | None
    default: int
    minimum: int = 1
    maximum: int | None = None

    def problem(self, value: object) -> str | None:
        """Por qué `value` no es válido, o `None` si lo es."""
        # `bool` es un `int` para Python, pero `True` no es una cantidad.
        if not isinstance(value, int) or isinstance(value, bool):
            return f"{self.key} debe ser un entero."

        if self.maximum is not None and not self.minimum <= value <= self.maximum:
            return f"{self.key} debe estar entre {self.minimum} y {self.maximum}."

        if value < self.minimum:
            if self.minimum == 1:
                return f"{self.key} debe ser un entero mayor que cero."

            return f"{self.key} debe ser un entero mayor o igual que {self.minimum}."

        return None

    def from_environment(self) -> int:
        """El valor de la variable de entorno, o el de por defecto si no está definida."""
        raw = os.getenv(self.key)

        if raw is None or not raw.strip():
            return self.default

        try:
            return int(raw)
        except ValueError:
            raise RuntimeError(f"{self.key} debe ser un entero (se recibió «{raw}»).") from None


_TRUE_VALUES = ("1", "true", "yes", "on")
_FALSE_VALUES = ("0", "false", "no", "off")


@dataclass(frozen=True)
class BoolSetting:
    """Un interruptor: su variable de entorno, su clave en la tabla y su valor inicial."""

    key: str
    table_key: str
    default: bool

    def problem(self, value: object) -> str | None:
        """Por qué `value` no es válido, o `None` si lo es."""
        if not isinstance(value, bool):
            return f"{self.key} debe ser verdadero o falso."

        return None

    def from_environment(self) -> bool:
        """El valor de la variable de entorno, o el de por defecto si no está definida."""
        raw = os.getenv(self.key)

        if raw is None or not raw.strip():
            return self.default

        value = raw.strip().lower()

        if value in _TRUE_VALUES:
            return True

        if value in _FALSE_VALUES:
            return False

        raise RuntimeError(f"{self.key} debe ser true o false (se recibió «{raw}»).")


Setting = IntSetting | BoolSetting


# Autenticación y sesión.
#
# Los máximos existen porque el Administrador escribe estos números: sin ellos, un valor
# desmesurado (un plazo de 10**15 días) rompería el cálculo de fechas de cada pantalla.
LOGIN_MAX_FAILED_ATTEMPTS = IntSetting(
    "LOGIN_MAX_FAILED_ATTEMPTS", "autenticacion.max_intentos", 5, maximum=100
)
LOGIN_LOCK_MINUTES = IntSetting(
    "LOGIN_LOCK_MINUTES", "autenticacion.bloqueo_minutos", 15, maximum=10_080
)
# Intentos fallidos desde un mismo equipo (IP) dentro del tiempo de bloqueo, en cualquier
# cuenta, antes de rechazar los siguientes desde ese equipo. El bloqueo por cuenta no frena a
# quien prueba unas pocas contraseñas en muchas cuentas. 0 lo desactiva (por ejemplo, si
# todas las personas usan el mismo equipo y comparten la IP).
LOGIN_MAX_FAILED_PER_IP = IntSetting(
    "LOGIN_MAX_FAILED_PER_IP", "autenticacion.max_intentos_por_ip", 20, minimum=0, maximum=10_000
)
PASSWORD_MIN_LENGTH = IntSetting(
    "PASSWORD_MIN_LENGTH",
    "autenticacion.password_longitud_minima",
    12,
    PASSWORD_LENGTH_FLOOR,
    PASSWORD_LENGTH_CEILING,
)
SESSION_IDLE_MINUTES = IntSetting(
    "SESSION_IDLE_MINUTES", "sesion.inactividad_minutos", 30, maximum=1440
)
SESSION_MAX_HOURS = IntSetting("SESSION_MAX_HOURS", "sesion.duracion_maxima_horas", 8, maximum=720)

# Tickets: comentarios, reapertura, cierre automático y bloqueo de edición.
COMMENT_EDIT_WINDOW_MINUTES = IntSetting(
    "COMMENT_EDIT_WINDOW_MINUTES",
    "comentarios.ventana_edicion_minutos",
    30,
    maximum=43_200,
)
REOPEN_WINDOW_DAYS = IntSetting("REOPEN_WINDOW_DAYS", "reapertura.ventana_dias", 30, maximum=3650)
AUTO_CLOSE_HOURS = IntSetting("AUTO_CLOSE_HOURS", "cierre.auto_cierre_horas", 24, maximum=8760)
EDIT_LOCK_TTL_SECONDS = IntSetting(
    "EDIT_LOCK_TTL_SECONDS",
    "edicion.bloqueo_duracion_segundos",
    120,
    maximum=3600,
)
EDIT_LOCK_HEARTBEAT_SECONDS = IntSetting(
    "EDIT_LOCK_HEARTBEAT_SECONDS",
    "edicion.bloqueo_latido_segundos",
    45,
    maximum=3600,
)

# Planificador y carga de trabajo (0 desactiva la marca de carga alta).
SCHEDULER_INTERVAL_SECONDS = IntSetting(
    "SCHEDULER_INTERVAL_SECONDS",
    "planificador.intervalo_segundos",
    60,
    maximum=86_400,
)
WORKLOAD_HIGH_ACTIVE_TICKETS = IntSetting(
    "WORKLOAD_HIGH_ACTIVE_TICKETS",
    "carga.tickets_activos_carga_alta",
    10,
    minimum=0,
    maximum=10_000,
)

# Archivos adjuntos (10 MB por archivo).
UPLOAD_MAX_BYTES = IntSetting(
    "UPLOAD_MAX_BYTES",
    "archivos.tamano_maximo_bytes",
    10 * 1024 * 1024,
    maximum=1024 * 1024 * 1024,
)
UPLOAD_MAX_FILES_PER_TICKET = IntSetting(
    "UPLOAD_MAX_FILES_PER_TICKET",
    "archivos.cantidad_maxima_por_ticket",
    20,
    maximum=1000,
)

# Tickets «sin actividad reciente» (RN-27): en trabajo y sin ninguna acción del personal en
# este número de días corridos. Solo informa en la carga de trabajo; 0 lo desactiva.
INACTIVE_TICKET_DAYS = IntSetting(
    "INACTIVE_TICKET_DAYS", "carga.dias_sin_actividad", 7, minimum=0, maximum=365
)

# Posibles duplicados al crear un ticket: cuántos días atrás se mira (0 desactiva la
# advertencia) y cuántas palabras del título deben coincidir.
DUPLICATE_WINDOW_DAYS = IntSetting(
    "DUPLICATE_WINDOW_DAYS", "duplicados.ventana_dias", 30, minimum=0, maximum=365
)
DUPLICATE_MIN_WORDS = IntSetting(
    "DUPLICATE_MIN_WORDS", "duplicados.palabras_en_comun", 2, maximum=5
)

# Activos (RN-189): con cuántos tickets en los últimos 12 meses se sugiere revisar el reemplazo
# de un equipo y cuántos días antes se avisa del fin de su garantía. 0 desactiva cada uno.
ASSET_REVIEW_TICKETS = IntSetting(
    "ASSET_REVIEW_TICKETS", "activos.tickets_para_revisar", 3, minimum=0, maximum=100
)
ASSET_WARRANTY_NOTICE_DAYS = IntSetting(
    "ASSET_WARRANTY_NOTICE_DAYS", "activos.aviso_garantia_dias", 30, minimum=0, maximum=365
)

# Interruptores generales. Con el SLA apagado no se muestra ni se avisa; el reloj de cada
# ticket se sigue calculando para que al encenderlo los datos estén al día.
SLA_ENABLED = BoolSetting("SLA_ENABLED", "sla.habilitado", True)
AUTO_CLOSE_ENABLED = BoolSetting("AUTO_CLOSE_ENABLED", "cierre.auto_cierre_habilitado", True)
# Si la ubicación es obligatoria al crear un ticket (RF-019). Solo se exige mientras haya
# alguna ubicación activa: sin ninguna, nadie podría crear tickets.
LOCATION_REQUIRED = BoolSetting("LOCATION_REQUIRED", "ubicaciones.obligatoria", False)
# El módulo de proyectos (RN-190). Apagado desaparece del menú y sus rutas responden 404; los
# datos se conservan.
PROJECTS_ENABLED = BoolSetting("PROJECTS_ENABLED", "proyectos.habilitado", True)

# Retención (RF-110, RN-105 a RN-110): cuánto se conserva de lo que no forma parte de la
# historia de un ticket. Cada política está apagada hasta que el Administrador la enciende
# (RN-106); el plazo que traen es solo una sugerencia. Los tickets, su historial y la
# auditoría no tienen política: se conservan siempre.
RETENTION_NOTIFICATIONS_ENABLED = BoolSetting(
    "RETENTION_NOTIFICATIONS_ENABLED", "retencion.notificaciones_habilitada", False
)
RETENTION_NOTIFICATIONS_DAYS = IntSetting(
    "RETENTION_NOTIFICATIONS_DAYS", "retencion.notificaciones_dias", 90, maximum=3650
)
RETENTION_AUTH_EVENTS_ENABLED = BoolSetting(
    "RETENTION_AUTH_EVENTS_ENABLED", "retencion.accesos_habilitada", False
)
# Al menos 30 días: los accesos son la evidencia de un intento de intrusión reciente.
RETENTION_AUTH_EVENTS_DAYS = IntSetting(
    "RETENTION_AUTH_EVENTS_DAYS", "retencion.accesos_dias", 365, minimum=30, maximum=3650
)
RETENTION_DELETED_FILES_ENABLED = BoolSetting(
    "RETENTION_DELETED_FILES_ENABLED", "retencion.archivos_eliminados_habilitada", False
)
RETENTION_DELETED_FILES_DAYS = IntSetting(
    "RETENTION_DELETED_FILES_DAYS", "retencion.archivos_eliminados_dias", 90, maximum=3650
)
RETENTION_BACKUPS_ENABLED = BoolSetting(
    "RETENTION_BACKUPS_ENABLED", "retencion.respaldos_habilitada", False
)
RETENTION_BACKUPS_KEEP = IntSetting(
    "RETENTION_BACKUPS_KEEP", "retencion.respaldos_conservados", 14, maximum=1000
)

# Conexión con PostgreSQL (`database.py`). No son administrables: el motor de la base se crea
# una sola vez al iniciar, así que solo se leen del entorno (no tienen clave en la tabla ni
# pantalla) y cambiarlos pide reiniciar.
#
# Las conexiones que cada proceso mantiene abiertas y cuántas más puede abrir en un pico. Cada
# petición usa una mientras dura: la suma debe cubrir los hilos del servidor web. PostgreSQL
# admite 100 conexiones por defecto entre todos los procesos.
DATABASE_POOL_SIZE = IntSetting("DATABASE_POOL_SIZE", None, 10, maximum=100)
DATABASE_MAX_OVERFLOW = IntSetting("DATABASE_MAX_OVERFLOW", None, 10, minimum=0, maximum=100)
# Lo que una petición espera una conexión libre antes de responder «ocupado» (503) en lugar de
# quedarse colgada.
DATABASE_POOL_TIMEOUT_SECONDS = IntSetting("DATABASE_POOL_TIMEOUT_SECONDS", None, 10, maximum=120)
# Una conexión más antigua que esto se renueva (un cortafuegos puede cortar las que llevan
# mucho tiempo abiertas). 0: nunca.
DATABASE_POOL_RECYCLE_SECONDS = IntSetting(
    "DATABASE_POOL_RECYCLE_SECONDS", None, 1800, minimum=0, maximum=86_400
)
# Lo más que puede durar una consulta, esperar un bloqueo y quedar abierta una transacción sin
# hacer nada (que retendría sus bloqueos). 0: sin límite.
DATABASE_STATEMENT_TIMEOUT_SECONDS = IntSetting(
    "DATABASE_STATEMENT_TIMEOUT_SECONDS", None, 30, minimum=0, maximum=3600
)
DATABASE_LOCK_TIMEOUT_SECONDS = IntSetting(
    "DATABASE_LOCK_TIMEOUT_SECONDS", None, 10, minimum=0, maximum=3600
)
DATABASE_IDLE_TRANSACTION_TIMEOUT_SECONDS = IntSetting(
    "DATABASE_IDLE_TRANSACTION_TIMEOUT_SECONDS", None, 60, minimum=0, maximum=3600
)

ENGINE_SETTINGS: tuple[IntSetting, ...] = (
    DATABASE_POOL_SIZE,
    DATABASE_MAX_OVERFLOW,
    DATABASE_POOL_TIMEOUT_SECONDS,
    DATABASE_POOL_RECYCLE_SECONDS,
    DATABASE_STATEMENT_TIMEOUT_SECONDS,
    DATABASE_LOCK_TIMEOUT_SECONDS,
    DATABASE_IDLE_TRANSACTION_TIMEOUT_SECONDS,
)

BOOL_SETTINGS: tuple[BoolSetting, ...] = (
    SLA_ENABLED,
    AUTO_CLOSE_ENABLED,
    LOCATION_REQUIRED,
    PROJECTS_ENABLED,
    RETENTION_NOTIFICATIONS_ENABLED,
    RETENTION_AUTH_EVENTS_ENABLED,
    RETENTION_DELETED_FILES_ENABLED,
    RETENTION_BACKUPS_ENABLED,
)

INT_SETTINGS: tuple[IntSetting, ...] = (
    LOGIN_MAX_FAILED_ATTEMPTS,
    LOGIN_LOCK_MINUTES,
    LOGIN_MAX_FAILED_PER_IP,
    PASSWORD_MIN_LENGTH,
    SESSION_IDLE_MINUTES,
    SESSION_MAX_HOURS,
    COMMENT_EDIT_WINDOW_MINUTES,
    REOPEN_WINDOW_DAYS,
    AUTO_CLOSE_HOURS,
    EDIT_LOCK_TTL_SECONDS,
    EDIT_LOCK_HEARTBEAT_SECONDS,
    SCHEDULER_INTERVAL_SECONDS,
    WORKLOAD_HIGH_ACTIVE_TICKETS,
    INACTIVE_TICKET_DAYS,
    UPLOAD_MAX_BYTES,
    UPLOAD_MAX_FILES_PER_TICKET,
    DUPLICATE_WINDOW_DAYS,
    DUPLICATE_MIN_WORDS,
    ASSET_REVIEW_TICKETS,
    ASSET_WARRANTY_NOTICE_DAYS,
    RETENTION_NOTIFICATIONS_DAYS,
    RETENTION_AUTH_EVENTS_DAYS,
    RETENTION_DELETED_FILES_DAYS,
    RETENTION_BACKUPS_KEEP,
)


ALL_SETTINGS: tuple[Setting, ...] = INT_SETTINGS + BOOL_SETTINGS


def settings_problems(config) -> list[str]:
    """Todo lo que está mal en los valores de `config` (vacío si todo es válido).

    `config` es cualquier mapeo de nombre de variable a valor: la configuración de la
    aplicación al iniciar o los valores vigentes con un cambio propuesto. Informa todos los
    problemas a la vez, no solo el primero.
    """
    problems = [
        message
        for setting in ALL_SETTINGS
        if (message := setting.problem(config[setting.key]))
    ]

    # Con un latido igual o mayor que la duración, el bloqueo expiraría entre dos
    # renovaciones aunque la persona siga editando.
    if not problems and (
        config[EDIT_LOCK_HEARTBEAT_SECONDS.key] >= config[EDIT_LOCK_TTL_SECONDS.key]
    ):
        problems.append(
            f"{EDIT_LOCK_HEARTBEAT_SECONDS.key} debe ser menor que {EDIT_LOCK_TTL_SECONDS.key}."
        )

    return problems


def validate_settings(config) -> None:
    """Comprueba todos los parámetros de `config` y lanza `RuntimeError` con lo que falla.

    Informa todos los problemas a la vez para que quien configura no tenga que reiniciar la
    aplicación una vez por cada error.
    """
    if problems := settings_problems(config):
        raise RuntimeError(" ".join(problems))


def engine_settings_problems(config) -> list[str]:
    """Lo que está mal en los parámetros de la conexión con la base (vacío si nada)."""
    problems = [
        message for setting in ENGINE_SETTINGS if (message := setting.problem(config[setting.key]))
    ]
    statement = config[DATABASE_STATEMENT_TIMEOUT_SECONDS.key]
    lock = config[DATABASE_LOCK_TIMEOUT_SECONDS.key]

    # Una espera de bloqueo que no es más corta que la consulta nunca llegaría a cortar: la
    # consulta se cancelaría antes, con un error que no dice que esperaba a otra transacción.
    if not problems and statement and lock >= statement:
        problems.append(
            f"{DATABASE_LOCK_TIMEOUT_SECONDS.key} debe ser menor que "
            f"{DATABASE_STATEMENT_TIMEOUT_SECONDS.key}."
        )

    return problems
