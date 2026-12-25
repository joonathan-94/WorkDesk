"""Datos iniciales de los catálogos de tickets (docs/09, sección 40).

Es idempotente, igual que `seed_roles`: cada registro se identifica por su
`codigo` y, si ya existe, no se toca. Así volver a ejecutarlo nunca pisa lo
que un Administrador haya renombrado o desactivado. Las políticas de SLA, que
no tienen código, se identifican por su prioridad.

Las ubicaciones no se cargan aquí: no hay ninguna obligatoria para operar y
dependen de cada organización (los datos de ejemplo no van aquí: ver
`seed-demo` y `seed-demo-tickets`).
"""

from ..extensions import db
from ..models import (
    Categoria,
    Estado,
    MotivoCierre,
    MotivoEspera,
    PoliticaSla,
    Prioridad,
    StateAction,
    TipoProyecto,
    TipoRelacionTicket,
    TipoTarea,
    TransicionEstado,
)
from ..models.categoria import FALLBACK_CATEGORY_CODE
from ..models.tipo_tarea import DEFAULT_TASK_ICON, MILESTONE_CODE
from ..models.tone import PRIORITY_TONE_BY_CODE, STATE_TONE_BY_CODE, Tone
from .codes import insert_missing_by_code

# Estructurales protegidos. El tono de cada uno sigue docs/11 (27.2 y 28).
INITIAL_STATES = (
    {
        "codigo": "NUEVO",
        "nombre_visible": "Nuevo",
        "descripcion": "Ticket registrado, pendiente de atención.",
        "tono": STATE_TONE_BY_CODE["NUEVO"].value,
        "orden": 1,
    },
    {
        "codigo": "ASIGNADO",
        "nombre_visible": "Asignado",
        "descripcion": "Ticket con técnico asignado, sin iniciar el trabajo.",
        "tono": STATE_TONE_BY_CODE["ASIGNADO"].value,
        "orden": 2,
    },
    {
        "codigo": "EN_PROGRESO",
        "nombre_visible": "En progreso",
        "descripcion": "Ticket en atención.",
        "tono": STATE_TONE_BY_CODE["EN_PROGRESO"].value,
        "orden": 3,
    },
    {
        "codigo": "EN_ESPERA",
        "nombre_visible": "En espera",
        "descripcion": "Atención detenida a la espera de un tercero o dato.",
        "tono": STATE_TONE_BY_CODE["EN_ESPERA"].value,
        "orden": 4,
    },
    {
        "codigo": "RESUELTO",
        "nombre_visible": "Resuelto",
        "descripcion": "Solución aplicada, pendiente de validación.",
        "tono": STATE_TONE_BY_CODE["RESUELTO"].value,
        "orden": 5,
    },
    {
        "codigo": "CERRADO",
        "nombre_visible": "Cerrado",
        "descripcion": "Ticket finalizado.",
        "tono": STATE_TONE_BY_CODE["CERRADO"].value,
        "orden": 6,
    },
)

INITIAL_PRIORITIES = (
    {
        "codigo": "BAJA",
        "nombre": "Baja",
        "descripcion": "Sin urgencia ni impacto relevante.",
        "nivel": 1,
        "tono": PRIORITY_TONE_BY_CODE["BAJA"].value,
    },
    {
        "codigo": "MEDIA",
        "nombre": "Media",
        "descripcion": "Prioridad habitual.",
        "nivel": 2,
        "tono": PRIORITY_TONE_BY_CODE["MEDIA"].value,
    },
    {
        "codigo": "ALTA",
        "nombre": "Alta",
        "descripcion": "Afecta el trabajo y debe atenderse pronto.",
        "nivel": 3,
        "tono": PRIORITY_TONE_BY_CODE["ALTA"].value,
    },
    {
        "codigo": "CRITICA",
        "nombre": "Crítica",
        "descripcion": "Impide operar o afecta a muchas personas.",
        "nivel": 4,
        "tono": PRIORITY_TONE_BY_CODE["CRITICA"].value,
    },
)

# Objetivos de SLA iniciales por prioridad (docs/09, 40.9), para que el SLA
# funcione desde el primer uso. Son los valores de ejemplo de docs/11 (UI-022):
# configurables, no constantes del sistema. Los tiempos son minutos laborales (se
# miden con el calendario vigente) y todas las políticas pausan el reloj mientras
# el ticket está en espera.
#
# (código de la prioridad, primera respuesta, resolución, umbral de aviso en %)
INITIAL_SLA_POLICIES = (
    ("BAJA", 8 * 60, 24 * 60, 80),
    ("MEDIA", 4 * 60, 12 * 60, 80),
    ("ALTA", 2 * 60, 6 * 60, 75),
    ("CRITICA", 30, 4 * 60, 75),
)

INITIAL_CATEGORIES = (
    {
        "codigo": FALLBACK_CATEGORY_CODE,
        "nombre": "Sin clasificar",
        "descripcion": "Clasificación pendiente o desconocida.",
        "orden": 0,
    },
)

INITIAL_CLOSE_REASONS = (
    {
        "codigo": "RESOLUCION_VALIDADA",
        "nombre": "Resolución validada",
        "descripcion": "El solicitante confirmó la solución.",
        "orden": 1,
    },
    {
        "codigo": "CIERRE_DIRECTO",
        "nombre": "Cierre directo",
        "descripcion": "Cerrado sin pasar por la validación del solicitante.",
        "orden": 2,
    },
    {
        "codigo": "INACTIVIDAD",
        "nombre": "Inactividad",
        "descripcion": "Cierre automático por falta de respuesta.",
        "orden": 3,
    },
    {
        "codigo": "DUPLICADO",
        "nombre": "Duplicado",
        "descripcion": "El ticket repite otro ya registrado.",
        "orden": 4,
    },
    {
        "codigo": "CANCELACION",
        "nombre": "Cancelación",
        "descripcion": "La solicitud ya no es necesaria.",
        "orden": 5,
    },
    {
        "codigo": "CIERRE_EXCEPCIONAL",
        "nombre": "Cierre excepcional",
        "descripcion": "Cierre autorizado fuera del flujo normal.",
        "orden": 6,
    },
)

# Motivos opcionales de espera (docs/08, 6.4). "Otro motivo" es la alternativa
# genérica (RF-044): permite escribir un texto y va siempre al final.
INITIAL_WAIT_REASONS = (
    {
        "codigo": "INFORMACION_PENDIENTE",
        "nombre": "Información pendiente",
        "descripcion": "Se espera un dato o una respuesta del solicitante.",
        "orden": 1,
    },
    {
        "codigo": "ESPERA_TERCERO",
        "nombre": "Espera de un tercero",
        "descripcion": "Depende de un proveedor u otra área.",
        "orden": 2,
    },
    {
        "codigo": "APROBACION_PENDIENTE",
        "nombre": "Aprobación pendiente",
        "descripcion": "Falta una autorización para continuar.",
        "orden": 3,
    },
    {
        "codigo": "RECURSO_PENDIENTE",
        "nombre": "Recurso pendiente",
        "descripcion": "Falta un equipo, repuesto o licencia.",
        "orden": 4,
    },
    {
        "codigo": "OTRO",
        "nombre": "Otro motivo",
        "descripcion": "Otra causa de espera, que se describe con un texto.",
        "orden": 5,
        "permite_texto_otro": True,
    },
)

# De qué trata un proyecto (docs/09, 13 ter.1).
INITIAL_PROJECT_TYPES = tuple(
    {"codigo": code, "nombre": name, "orden": order}
    for order, (code, name) in enumerate(
        (
            ("TI", "TI"),
            ("INFRAESTRUCTURA", "Infraestructura"),
            ("DESARROLLO", "Desarrollo"),
            ("LOGISTICA", "Logística"),
            ("PERSONAL", "Personal"),
            ("OTRO", "Otro"),
        ),
        start=1,
    )
)

# Qué clase de tarea es (docs/09, 13 ter.2). El hito es el único con reglas propias.
INITIAL_TASK_TYPES = tuple(
    {"codigo": code, "nombre": name, "icono": icon, "tono": tone.value, "orden": order}
    for order, (code, name, icon, tone) in enumerate(
        (
            ("TAREA", "Tarea", DEFAULT_TASK_ICON, Tone.BLUE),
            (MILESTONE_CODE, "Hito", "flag", Tone.PURPLE),
            ("ENTREGABLE", "Entregable", "box-seam", Tone.GREEN),
            ("EPICA", "Épica", "layers", Tone.SLATE),
            ("HISTORIA", "Historia", "bookmark", Tone.BLUE),
            ("ERROR", "Error", "bug", Tone.ORANGE),
            ("MEJORA", "Mejora", "stars", Tone.AMBER),
        ),
        start=1,
    )
)

# Tipos de relación entre tickets (docs/09, 19.1). `DUPLICADO` va del ticket
# duplicado al principal; `RELACIONADO` no tiene dirección.
INITIAL_RELATION_TYPES = (
    {
        "codigo": "DUPLICADO",
        "nombre": "Duplicado",
        "descripcion": "El ticket repite otro ya registrado (el principal).",
        "es_simetrica": False,
    },
    {
        "codigo": "RELACIONADO",
        "nombre": "Relacionado",
        "descripcion": "Los tickets tratan temas conectados.",
        "es_simetrica": True,
    },
)

# Transiciones estructuralmente válidas del flujo (docs/08, sección 34; docs/09,
# 12.2): (origen, destino, acción, descripción). Quién ejecuta cada acción lo
# decide el código de autorización, no esta tabla.
#
# `DESASIGNACION` (quitar al último técnico de un ticket `Asignado` lo deja en
# `Nuevo`) no figura en docs/08: se añade porque `Asignado` significa tener
# responsables. `AUTO_CIERRE` la ejecuta el planificador (cierre automático, v0.5.0).
S = StateAction
INITIAL_TRANSITIONS = (
    ("NUEVO", "ASIGNADO", S.ASIGNAR, "Se asigna un técnico."),
    ("NUEVO", "EN_PROGRESO", S.INICIAR, "Se inicia el trabajo."),
    ("NUEVO", "RESUELTO", S.RESOLVER, "Se resuelve sin pasos previos."),
    ("NUEVO", "CERRADO", S.CIERRE_DIRECTO, "Cierre directo."),
    ("ASIGNADO", "NUEVO", S.DESASIGNACION, "Se quita al último técnico."),
    ("ASIGNADO", "EN_PROGRESO", S.INICIAR, "Se inicia el trabajo."),
    ("ASIGNADO", "RESUELTO", S.RESOLVER, "Se resuelve."),
    ("ASIGNADO", "CERRADO", S.CIERRE_DIRECTO, "Cierre directo."),
    ("EN_PROGRESO", "EN_ESPERA", S.PONER_EN_ESPERA, "Depende de un tercero."),
    ("EN_PROGRESO", "RESUELTO", S.RESOLVER, "Se resuelve."),
    ("EN_PROGRESO", "CERRADO", S.CIERRE_DIRECTO, "Cierre directo."),
    ("EN_ESPERA", "EN_PROGRESO", S.REACTIVAR, "Se retoma el trabajo."),
    ("EN_ESPERA", "RESUELTO", S.RESOLVER, "Se resuelve desde la espera."),
    ("EN_ESPERA", "CERRADO", S.CIERRE_DIRECTO, "Cierre directo."),
    ("RESUELTO", "CERRADO", S.CONFIRMAR, "El solicitante confirma."),
    ("RESUELTO", "CERRADO", S.AUTO_CIERRE, "Cierre automático del sistema."),
    ("RESUELTO", "CERRADO", S.CIERRE_EXCEPCIONAL, "Cierre excepcional."),
    ("RESUELTO", "EN_PROGRESO", S.RECHAZAR, "El solicitante rechaza."),
    ("RESUELTO", "EN_PROGRESO", S.REABRIR, "Reapertura desde Resuelto."),
    ("CERRADO", "EN_PROGRESO", S.REABRIR, "Reapertura desde Cerrado."),
)


def _seed_transitions() -> int:
    """Inserta las transiciones que faltan; devuelve cuántas creó.

    Cada una se identifica por (origen, destino, acción). Si ya existe no se
    toca, así que no se pisa una transición que el Administrador haya
    deshabilitado.
    """
    # Los estados se acaban de añadir a la sesión: hay que volcarlos para
    # poder consultar sus ids.
    db.session.flush()

    state_ids = dict(db.session.execute(db.select(Estado.codigo, Estado.id)).all())
    existing = set(
        db.session.execute(
            db.select(
                TransicionEstado.estado_origen_id,
                TransicionEstado.estado_destino_id,
                TransicionEstado.accion,
            )
        ).all()
    )
    created = 0

    for origin, destination, action, description in INITIAL_TRANSITIONS:
        key = (state_ids[origin], state_ids[destination], action.value)

        if key in existing:
            continue

        db.session.add(
            TransicionEstado(
                estado_origen_id=key[0],
                estado_destino_id=key[1],
                accion=key[2],
                descripcion=description,
            )
        )
        created += 1

    return created


def _seed_sla_policies() -> int:
    """Crea la política de las prioridades que todavía no tienen ninguna;
    devuelve cuántas creó.

    Cada política se identifica por su prioridad. Si ya hay una fila para ella
    (activa o no) no se toca: no se pisa lo que el Administrador haya editado ni
    se reactiva lo que haya desactivado.
    """
    # Las prioridades se acaban de añadir a la sesión: hay que volcarlas para
    # poder consultar sus ids.
    db.session.flush()

    priority_ids = dict(
        db.session.execute(db.select(Prioridad.codigo, Prioridad.id)).all()
    )
    with_policy = set(db.session.scalars(db.select(PoliticaSla.prioridad_id)))
    created = 0

    for code, response, resolution, warning in INITIAL_SLA_POLICIES:
        priority_id = priority_ids.get(code)

        if priority_id is None or priority_id in with_policy:
            continue

        db.session.add(
            PoliticaSla(
                prioridad_id=priority_id,
                tiempo_objetivo_respuesta_minutos=response,
                tiempo_objetivo_resolucion_minutos=resolution,
                umbral_aviso_consumo_porcentaje=warning,
                pausa_en_espera=True,
            )
        )
        created += 1

    return created


def seed_catalogs() -> dict[str, int]:
    """Carga estados, sus transiciones, prioridades con sus políticas de SLA,
    categoría de respaldo, motivos de cierre, motivos de espera, tipos de
    relación entre tickets, tipos de proyecto y tipos de tarea.

    Devuelve cuántos registros creó de cada catálogo. Confirma una sola vez
    al final: o se cargan todos o ninguno.
    """
    created = {
        "estados": insert_missing_by_code(Estado, INITIAL_STATES),
        "transiciones": _seed_transitions(),
        "prioridades": insert_missing_by_code(Prioridad, INITIAL_PRIORITIES),
        "politicas_sla": _seed_sla_policies(),
        "categorias": insert_missing_by_code(Categoria, INITIAL_CATEGORIES),
        "motivos_cierre": insert_missing_by_code(MotivoCierre, INITIAL_CLOSE_REASONS),
        "motivos_espera": insert_missing_by_code(MotivoEspera, INITIAL_WAIT_REASONS),
        "tipos_relacion": insert_missing_by_code(TipoRelacionTicket, INITIAL_RELATION_TYPES),
        "tipos_proyecto": insert_missing_by_code(TipoProyecto, INITIAL_PROJECT_TYPES),
        "tipos_tarea": insert_missing_by_code(TipoTarea, INITIAL_TASK_TYPES),
    }

    db.session.commit()

    return created
