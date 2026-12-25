"""Cómo se cuenta cada evento del historial de un ticket (docs/11, UI-005).

El historial guarda datos (`valor_anterior`, `valor_nuevo` y `contexto`); aquí
se convierten en las líneas legibles que ve quien consulta el ticket. Es solo
presentación: quién puede ver cada evento lo decide la consulta
(`list_ticket_history`) y quién puede ver su motivo, la ruta del detalle. Por
eso **ninguna línea incluye un motivo** (docs/06, RN-155).

Para describir un evento nuevo basta con escribir una función y registrarla con
`@describes(...)`. Un test comprueba que todo evento del vocabulario tiene su
descriptor, aunque sea para no decir nada.
"""

from collections.abc import Callable

from ..formatting import format_duration
from ..models import TicketEvent, TicketHistory

# Recibe `(valor_anterior, valor_nuevo, evento)` y devuelve las líneas.
Describer = Callable[[dict, dict, TicketHistory], list[str]]

_DESCRIBERS: dict[TicketEvent, Describer] = {}


def describes(*events: TicketEvent):
    """Registra la función como descriptor de esos eventos."""

    def register(function: Describer) -> Describer:
        for event in events:
            _DESCRIBERS[event] = function

        return function

    return register


def describe_history_changes(entry: TicketHistory) -> list[str]:
    """Líneas legibles con lo que cambió en un evento del historial.

    **Nunca incluye el motivo** de un cambio de prioridad, de una espera, de un
    cierre ni de un escalamiento: quién puede verlo lo decide la ruta. Un
    evento que no es del vocabulario (o que no tiene nada que contar) devuelve
    una lista vacía.
    """
    try:
        event = TicketEvent(entry.tipo_evento)
    except ValueError:
        return []

    describer = _DESCRIBERS.get(event)

    if describer is None:
        return []

    return describer(entry.valor_anterior or {}, entry.valor_nuevo or {}, entry)


def described_events() -> frozenset[TicketEvent]:
    """Los eventos que tienen descriptor (para el test de completitud)."""
    return frozenset(_DESCRIBERS)


# --- Cómo se ve cada evento en la línea de tiempo ---------------------------------------

# El icono (Bootstrap Icons), el tono de su ficha (`models/tone.py`) y el grupo del filtro
# del historial: «conversación» (comentarios y archivos) o «cambios» (todo lo demás). Un
# test exige que todo evento del vocabulario tenga el suyo.
_CONVERSATION = "conversacion"
_CHANGE = "cambios"

EVENT_STYLES: dict[TicketEvent, tuple[str, str, str]] = {
    TicketEvent.TICKET_CREADO: ("plus-circle", "blue", _CHANGE),
    TicketEvent.TICKET_MODIFICADO: ("pencil", "gray", _CHANGE),
    TicketEvent.CATEGORIA_CAMBIADA: ("folder2", "gray", _CHANGE),
    TicketEvent.PRIORIDAD_CAMBIADA: ("flag", "orange", _CHANGE),
    TicketEvent.ESTADO_CAMBIADO: ("arrow-left-right", "blue", _CHANGE),
    TicketEvent.TECNICO_ASIGNADO: ("person-check", "slate", _CHANGE),
    TicketEvent.TECNICO_DESASIGNADO: ("person-dash", "gray", _CHANGE),
    TicketEvent.GRUPO_CAMBIADO: ("people", "slate", _CHANGE),
    TicketEvent.TICKET_ESCALADO: ("arrow-up-right-circle", "purple", _CHANGE),
    TicketEvent.SOLICITANTE_AGREGADO: ("person-plus", "slate", _CHANGE),
    TicketEvent.SOLICITANTE_RETIRADO: ("person-dash", "gray", _CHANGE),
    TicketEvent.COMENTARIO_AGREGADO: ("chat-left-text", "blue", _CONVERSATION),
    TicketEvent.COMENTARIO_EDITADO: ("chat-left-dots", "gray", _CONVERSATION),
    TicketEvent.COMENTARIO_ELIMINADO: ("chat-left", "gray", _CONVERSATION),
    TicketEvent.ARCHIVO_ADJUNTADO: ("paperclip", "slate", _CONVERSATION),
    TicketEvent.ARCHIVO_ELIMINADO: ("file-earmark-x", "gray", _CONVERSATION),
    TicketEvent.TICKET_RESUELTO: ("check-circle", "green", _CHANGE),
    TicketEvent.VALIDACION_ACEPTADA: ("hand-thumbs-up", "green", _CHANGE),
    TicketEvent.VALIDACION_RECHAZADA: ("hand-thumbs-down", "amber", _CHANGE),
    TicketEvent.TICKET_CERRADO: ("lock", "gray", _CHANGE),
    TicketEvent.TICKET_REABIERTO: ("unlock", "amber", _CHANGE),
    TicketEvent.RELACION_AGREGADA: ("link-45deg", "slate", _CHANGE),
    TicketEvent.RELACION_ELIMINADA: ("link", "gray", _CHANGE),
    TicketEvent.SLA_VENCIDO: ("alarm", "red", _CHANGE),
    TicketEvent.ARTICULO_VINCULADO: ("journal-plus", "slate", _CHANGE),
    TicketEvent.ARTICULO_DESVINCULADO: ("journal-minus", "gray", _CHANGE),
    TicketEvent.ACTIVO_VINCULADO: ("pc-display", "slate", _CHANGE),
    TicketEvent.ACTIVO_DESVINCULADO: ("pc-display", "gray", _CHANGE),
    TicketEvent.TAREA_AGREGADA: ("plus-square", "blue", _CHANGE),
    TicketEvent.TAREA_MODIFICADA: ("pencil", "blue", _CHANGE),
    TicketEvent.TAREA_TERMINADA: ("check2-square", "green", _CHANGE),
    TicketEvent.TAREA_REABIERTA: ("square", "slate", _CHANGE),
    TicketEvent.TAREA_QUITADA: ("dash-square", "gray", _CHANGE),
    TicketEvent.TAREA_PROYECTO_VINCULADA: ("kanban", "slate", _CHANGE),
    TicketEvent.TAREA_PROYECTO_DESVINCULADA: ("kanban", "gray", _CHANGE),
}
_UNKNOWN_STYLE = ("dot", "gray", _CHANGE)


def event_style(event_type: str) -> tuple[str, str, str]:
    """`(icono, tono, grupo)` de un tipo de evento; uno neutro si no es del vocabulario."""
    try:
        return EVENT_STYLES.get(TicketEvent(event_type), _UNKNOWN_STYLE)
    except ValueError:
        return _UNKNOWN_STYLE


def _shown(value) -> str:
    return "—" if value is None else f"«{value}»"


def _arrow(label: str, old: dict, new: dict, key: str = "nombre") -> list[str]:
    """«Etiqueta: «antes» → «después»» con los nombres guardados."""
    return [f"{label}: {_shown(old.get(key))} → {_shown(new.get(key))}"]


# --- Datos del ticket -------------------------------------------------------


@describes(TicketEvent.TICKET_CREADO)
def _nothing(old, new, entry):
    # El título y la descripción ya están en el propio ticket.
    return []


@describes(TicketEvent.TICKET_MODIFICADO)
def _modified(old, new, entry):
    lines = []

    if "titulo" in new:
        lines.append(f"Título: {_shown(old.get('titulo'))} → {_shown(new['titulo'])}")

    if "descripcion" in new:
        # El texto completo no se repite en el historial.
        lines.append("Descripción modificada.")

    if "ubicacion" in new:
        lines.append(
            "Ubicación: "
            f"{_shown(old.get('ubicacion'))} → {_shown(new['ubicacion'])}"
        )

    return lines


@describes(TicketEvent.CATEGORIA_CAMBIADA)
def _category_changed(old, new, entry):
    return _arrow("Categoría", old, new)


@describes(TicketEvent.PRIORIDAD_CAMBIADA)
def _priority_changed(old, new, entry):
    return _arrow("Prioridad", old, new)


# --- Estado, resolución y cierre -----------------------------------------------


@describes(
    TicketEvent.ESTADO_CAMBIADO,
    TicketEvent.TICKET_RESUELTO,
    TicketEvent.TICKET_CERRADO,
    TicketEvent.TICKET_REABIERTO,
)
def _state_changed(old, new, entry):
    lines = _arrow("Estado", old, new)

    # La explicación de la solución es pública y solo sobrevive aquí cuando el
    # ticket se reabre y se resuelve de nuevo.
    if new.get("resolucion"):
        lines.append(f"Resolución: {_shown(new['resolucion'])}")

    if new.get("motivo_cierre"):
        lines.append(
            f"Motivo de cierre: {_shown(new['motivo_cierre'].get('nombre'))}"
        )

    return lines


@describes(TicketEvent.VALIDACION_ACEPTADA, TicketEvent.VALIDACION_RECHAZADA)
def _validation(old, new, entry):
    # El motivo de un rechazo lo muestra la ruta (es público); aquí no hay nada
    # más que decir que lo que indica el nombre del evento.
    return []


# --- Personas y organización ----------------------------------------------------


@describes(TicketEvent.TECNICO_ASIGNADO)
def _technician_assigned(old, new, entry):
    return [f"Técnico asignado: {_shown(new.get('nombre'))}"]


@describes(TicketEvent.TECNICO_DESASIGNADO)
def _technician_unassigned(old, new, entry):
    return [f"Técnico desasignado: {_shown(old.get('nombre'))}"]


@describes(TicketEvent.SOLICITANTE_AGREGADO)
def _requester_added(old, new, entry):
    return [f"Solicitante agregado: {_shown(new.get('nombre'))}"]


@describes(TicketEvent.SOLICITANTE_RETIRADO)
def _requester_removed(old, new, entry):
    return [f"Solicitante retirado: {_shown(old.get('nombre'))}"]


@describes(TicketEvent.GRUPO_CAMBIADO)
def _group_changed(old, new, entry):
    return _arrow("Grupo", old, new)


@describes(TicketEvent.TICKET_ESCALADO)
def _escalated(old, new, entry):
    lines = []
    old_group = (old.get("grupo") or {}).get("nombre")
    new_group = (new.get("grupo") or {}).get("nombre")
    old_techs = [t.get("nombre") for t in old.get("tecnicos") or []]
    new_techs = [t.get("nombre") for t in new.get("tecnicos") or []]

    if old_group != new_group:
        lines.append(f"Grupo: {_shown(old_group)} → {_shown(new_group)}")

    if old_techs != new_techs:
        lines.append(
            f"Técnicos: {_shown(', '.join(old_techs) or None)} → "
            f"{_shown(', '.join(new_techs) or None)}"
        )

    return lines


# --- Comentarios, archivos y relaciones ---------------------------------------------


@describes(
    TicketEvent.COMENTARIO_AGREGADO,
    TicketEvent.COMENTARIO_EDITADO,
    TicketEvent.COMENTARIO_ELIMINADO,
)
def _comment(old, new, entry):
    # Solo el tipo: el texto nunca se repite en el historial.
    kind = (new or old).get("tipo") or (entry.contexto or {}).get("tipo")

    return ["Nota interna" if kind == "INTERNO" else "Comentario público"]


@describes(TicketEvent.ARCHIVO_ADJUNTADO, TicketEvent.ARCHIVO_ELIMINADO)
def _file(old, new, entry):
    return [f"Archivo: {_shown((new or old).get('nombre'))}"]


@describes(TicketEvent.RELACION_AGREGADA)
def _relation_added(old, new, entry):
    other = f"#{new.get('ticket', '?')}"

    if new.get("tipo") == "DUPLICADO":
        return [f"Duplicado de {other}"]

    return [f"Relacionado con {other}"]


@describes(TicketEvent.RELACION_ELIMINADA)
def _relation_removed(old, new, entry):
    return [f"Relación con #{old.get('ticket', '?')} eliminada"]


# --- Base de conocimiento ---------------------------------------------------------


@describes(TicketEvent.ARTICULO_VINCULADO, TicketEvent.ARTICULO_DESVINCULADO)
def _article_link(old, new, entry):
    data = new or old
    lines = [f"Artículo: {_shown(data.get('titulo'))}"]

    if data.get("tipo") == "ORIGEN_RESOLUCION":
        lines.append("Creado desde la resolución")

    return lines


# --- Activos --------------------------------------------------------------------------


@describes(TicketEvent.ACTIVO_VINCULADO, TicketEvent.ACTIVO_DESVINCULADO)
def _asset_link(old, new, entry):
    data = new or old

    return [f"Equipo: {_shown(data.get('codigo'))} ({data.get('descripcion') or '—'})"]


# --- Tareas -----------------------------------------------------------------


@describes(
    TicketEvent.TAREA_AGREGADA,
    TicketEvent.TAREA_MODIFICADA,
    TicketEvent.TAREA_TERMINADA,
    TicketEvent.TAREA_REABIERTA,
    TicketEvent.TAREA_QUITADA,
)
def _task(old, new, entry):
    name = (entry.contexto or {}).get("tarea")
    lines = [f"Tarea: {_shown(name)}"]

    for field, label in (("titulo", "Título"), ("responsable", "Responsable"), ("fecha", "Fecha")):
        if field in old:
            lines.append(f"{label}: {_shown(old[field])} → {_shown(new.get(field))}")
        elif new.get(field):
            lines.append(f"{label}: {new[field]}")

    return lines


@describes(TicketEvent.TAREA_PROYECTO_VINCULADA, TicketEvent.TAREA_PROYECTO_DESVINCULADA)
def _project_task(old, new, entry):
    # Solo el número: quien lee el ticket puede no ver ese proyecto.
    return [f"Tarea: {_shown((new or old).get('codigo'))}"]


# --- SLA --------------------------------------------------------------------


@describes(TicketEvent.SLA_VENCIDO)
def _sla_breached(old, new, entry):
    minutes = (entry.contexto or {}).get("objetivo_minutos")

    if minutes is None:
        return ["Venció el objetivo de resolución"]

    return [f"Venció el objetivo de resolución de {format_duration(minutes)}"]
