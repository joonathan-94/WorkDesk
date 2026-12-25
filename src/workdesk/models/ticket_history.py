from datetime import datetime
from enum import StrEnum

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Identity,
    Index,
    String,
    Text,
    event,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..extensions import db
from .admin_audit_log import ActorType


class TicketEvent(StrEnum):
    """Vocabulario controlado de eventos del historial de un ticket.

    El vocabulario vive solo en la aplicación (`record_ticket_event` rechaza
    cualquier evento que no esté aquí), igual que `AuditAction` en la
    auditoría administrativa: la base de datos no lo restringe, así que añadir
    un evento no requiere una migración (docs/09, 24.1).

    Un evento nuevo obliga a decidir tres cosas, y un test comprueba que no
    falte ninguna: cómo se llama (`TICKET_EVENT_LABELS`), quién lo ve
    (`DEFAULT_EVENT_VISIBILITY`) y qué cuenta su línea del historial
    (`tickets/history.py`).
    """

    TICKET_CREADO = "TICKET_CREADO"
    TICKET_MODIFICADO = "TICKET_MODIFICADO"
    CATEGORIA_CAMBIADA = "CATEGORIA_CAMBIADA"
    PRIORIDAD_CAMBIADA = "PRIORIDAD_CAMBIADA"
    ESTADO_CAMBIADO = "ESTADO_CAMBIADO"
    TECNICO_ASIGNADO = "TECNICO_ASIGNADO"
    TECNICO_DESASIGNADO = "TECNICO_DESASIGNADO"
    GRUPO_CAMBIADO = "GRUPO_CAMBIADO"
    TICKET_ESCALADO = "TICKET_ESCALADO"
    SOLICITANTE_AGREGADO = "SOLICITANTE_AGREGADO"
    SOLICITANTE_RETIRADO = "SOLICITANTE_RETIRADO"
    COMENTARIO_AGREGADO = "COMENTARIO_AGREGADO"
    COMENTARIO_EDITADO = "COMENTARIO_EDITADO"
    COMENTARIO_ELIMINADO = "COMENTARIO_ELIMINADO"
    ARCHIVO_ADJUNTADO = "ARCHIVO_ADJUNTADO"
    ARCHIVO_ELIMINADO = "ARCHIVO_ELIMINADO"
    TICKET_RESUELTO = "TICKET_RESUELTO"
    VALIDACION_ACEPTADA = "VALIDACION_ACEPTADA"
    VALIDACION_RECHAZADA = "VALIDACION_RECHAZADA"
    TICKET_CERRADO = "TICKET_CERRADO"
    TICKET_REABIERTO = "TICKET_REABIERTO"
    RELACION_AGREGADA = "RELACION_AGREGADA"
    RELACION_ELIMINADA = "RELACION_ELIMINADA"
    SLA_VENCIDO = "SLA_VENCIDO"
    ARTICULO_VINCULADO = "ARTICULO_VINCULADO"
    ARTICULO_DESVINCULADO = "ARTICULO_DESVINCULADO"
    ACTIVO_VINCULADO = "ACTIVO_VINCULADO"
    ACTIVO_DESVINCULADO = "ACTIVO_DESVINCULADO"
    TAREA_AGREGADA = "TAREA_AGREGADA"
    TAREA_MODIFICADA = "TAREA_MODIFICADA"
    TAREA_TERMINADA = "TAREA_TERMINADA"
    TAREA_REABIERTA = "TAREA_REABIERTA"
    TAREA_QUITADA = "TAREA_QUITADA"
    TAREA_PROYECTO_VINCULADA = "TAREA_PROYECTO_VINCULADA"
    TAREA_PROYECTO_DESVINCULADA = "TAREA_PROYECTO_DESVINCULADA"


class HistoryVisibility(StrEnum):
    """Quién puede ver un evento del historial (docs/13, sección 9).

    - `PUBLICO`: lo ven todas las personas con acceso al ticket, incluido el
      Solicitante.
    - `INTERNO`: solo el personal (Técnico, Supervisor y Administrador). Una
      nota interna y todo lo que la rodea nunca llega al Solicitante.
    """

    PUBLICO = "PUBLICO"
    INTERNO = "INTERNO"


# Visibilidad con la que se registra cada evento si quien lo registra no
# indica otra. Cada evento del vocabulario debe aparecer aquí: así, al añadir
# uno nuevo hay que decidir explícitamente quién puede verlo (un test lo
# comprueba).
DEFAULT_EVENT_VISIBILITY = {
    TicketEvent.TICKET_CREADO: HistoryVisibility.PUBLICO,
    TicketEvent.TICKET_MODIFICADO: HistoryVisibility.PUBLICO,
    TicketEvent.CATEGORIA_CAMBIADA: HistoryVisibility.PUBLICO,
    TicketEvent.PRIORIDAD_CAMBIADA: HistoryVisibility.PUBLICO,
    # El cambio de estado lo ve el Solicitante; el motivo de espera y su
    # texto, no (se muestran solo al personal, como el motivo de prioridad).
    TicketEvent.ESTADO_CAMBIADO: HistoryVisibility.PUBLICO,
    # Quién atiende el ticket es público ("Atendido por", docs/11, UI-005).
    # El grupo y el escalamiento son internos: el Solicitante no conoce la
    # estructura de grupos (docs/11, UI-005).
    TicketEvent.TECNICO_ASIGNADO: HistoryVisibility.PUBLICO,
    TicketEvent.TECNICO_DESASIGNADO: HistoryVisibility.PUBLICO,
    TicketEvent.GRUPO_CAMBIADO: HistoryVisibility.INTERNO,
    TicketEvent.TICKET_ESCALADO: HistoryVisibility.INTERNO,
    # El Solicitante no ve a las demás personas que figuran en el ticket
    # (docs/06, RN-153; docs/11, UI-005): quién se agrega o se retira como
    # solicitante es solo del personal.
    TicketEvent.SOLICITANTE_AGREGADO: HistoryVisibility.INTERNO,
    TicketEvent.SOLICITANTE_RETIRADO: HistoryVisibility.INTERNO,
    # La visibilidad de un evento de comentario depende del tipo del
    # comentario (una nota interna nunca llega al Solicitante), así que quien
    # lo registra la indica siempre; el valor por defecto es el seguro.
    TicketEvent.COMENTARIO_AGREGADO: HistoryVisibility.INTERNO,
    TicketEvent.COMENTARIO_EDITADO: HistoryVisibility.INTERNO,
    TicketEvent.COMENTARIO_ELIMINADO: HistoryVisibility.INTERNO,
    # Como los de comentario: la visibilidad depende de si el archivo cuelga de
    # una nota interna, así que quien lo registra la indica siempre.
    TicketEvent.ARCHIVO_ADJUNTADO: HistoryVisibility.INTERNO,
    TicketEvent.ARCHIVO_ELIMINADO: HistoryVisibility.INTERNO,
    # Resolución, validación, cierre y reapertura son el hilo que el
    # Solicitante necesita ver. Los textos de apoyo (motivo de un cierre
    # directo o excepcional) viajan en `contexto["motivo"]`, que solo ve el
    # personal; el motivo de un rechazo es del propio Solicitante y se muestra.
    TicketEvent.TICKET_RESUELTO: HistoryVisibility.PUBLICO,
    TicketEvent.VALIDACION_ACEPTADA: HistoryVisibility.PUBLICO,
    TicketEvent.VALIDACION_RECHAZADA: HistoryVisibility.PUBLICO,
    TicketEvent.TICKET_CERRADO: HistoryVisibility.PUBLICO,
    TicketEvent.TICKET_REABIERTO: HistoryVisibility.PUBLICO,
    # Las relaciones entre tickets son del personal: el Solicitante no las ve
    # (docs/06, RN-162). El cierre de un duplicado sí es el evento público
    # TICKET_CERRADO, con el motivo «Duplicado».
    TicketEvent.RELACION_AGREGADA: HistoryVisibility.INTERNO,
    TicketEvent.RELACION_ELIMINADA: HistoryVisibility.INTERNO,
    # El vínculo con un artículo es trabajo del personal: puede apuntar a un borrador o
    # a un artículo privado.
    TicketEvent.ARTICULO_VINCULADO: HistoryVisibility.INTERNO,
    TicketEvent.ARTICULO_DESVINCULADO: HistoryVisibility.INTERNO,
    # Qué equipo falló es del personal, como todo el inventario (docs/06, RN-186).
    TicketEvent.ACTIVO_VINCULADO: HistoryVisibility.INTERNO,
    TicketEvent.ACTIVO_DESVINCULADO: HistoryVisibility.INTERNO,
    TicketEvent.TAREA_AGREGADA: HistoryVisibility.INTERNO,
    TicketEvent.TAREA_MODIFICADA: HistoryVisibility.INTERNO,
    TicketEvent.TAREA_TERMINADA: HistoryVisibility.INTERNO,
    TicketEvent.TAREA_REABIERTA: HistoryVisibility.INTERNO,
    TicketEvent.TAREA_QUITADA: HistoryVisibility.INTERNO,
    TicketEvent.TAREA_PROYECTO_VINCULADA: HistoryVisibility.INTERNO,
    TicketEvent.TAREA_PROYECTO_DESVINCULADA: HistoryVisibility.INTERNO,
    # El SLA es solo del personal (docs/06, RN-169): el Solicitante no ve que un
    # ticket venció ni cuándo. Lo registra el planificador (RN-91 y RN-170).
    TicketEvent.SLA_VENCIDO: HistoryVisibility.INTERNO,
}


TICKET_EVENT_LABELS = {
    TicketEvent.TICKET_CREADO: "Ticket creado",
    TicketEvent.TICKET_MODIFICADO: "Ticket modificado",
    TicketEvent.CATEGORIA_CAMBIADA: "Categoría cambiada",
    TicketEvent.PRIORIDAD_CAMBIADA: "Prioridad cambiada",
    TicketEvent.ESTADO_CAMBIADO: "Estado cambiado",
    TicketEvent.TECNICO_ASIGNADO: "Técnico asignado",
    TicketEvent.TECNICO_DESASIGNADO: "Técnico desasignado",
    TicketEvent.GRUPO_CAMBIADO: "Grupo cambiado",
    TicketEvent.TICKET_ESCALADO: "Ticket escalado",
    TicketEvent.SOLICITANTE_AGREGADO: "Solicitante agregado",
    TicketEvent.SOLICITANTE_RETIRADO: "Solicitante retirado",
    TicketEvent.COMENTARIO_AGREGADO: "Comentario agregado",
    TicketEvent.COMENTARIO_EDITADO: "Comentario editado",
    TicketEvent.COMENTARIO_ELIMINADO: "Comentario eliminado",
    TicketEvent.ARCHIVO_ADJUNTADO: "Archivo adjuntado",
    TicketEvent.ARCHIVO_ELIMINADO: "Archivo eliminado",
    TicketEvent.TICKET_RESUELTO: "Ticket resuelto",
    TicketEvent.VALIDACION_ACEPTADA: "Solución confirmada",
    TicketEvent.VALIDACION_RECHAZADA: "Solución rechazada",
    TicketEvent.TICKET_CERRADO: "Ticket cerrado",
    TicketEvent.TICKET_REABIERTO: "Ticket reabierto",
    TicketEvent.RELACION_AGREGADA: "Relación agregada",
    TicketEvent.RELACION_ELIMINADA: "Relación eliminada",
    TicketEvent.ARTICULO_VINCULADO: "Artículo vinculado",
    TicketEvent.ARTICULO_DESVINCULADO: "Artículo desvinculado",
    TicketEvent.ACTIVO_VINCULADO: "Equipo vinculado",
    TicketEvent.ACTIVO_DESVINCULADO: "Equipo desvinculado",
    TicketEvent.TAREA_AGREGADA: "Tarea agregada",
    TicketEvent.TAREA_MODIFICADA: "Tarea editada",
    TicketEvent.TAREA_TERMINADA: "Tarea terminada",
    TicketEvent.TAREA_REABIERTA: "Tarea pendiente otra vez",
    TicketEvent.TAREA_QUITADA: "Tarea quitada",
    TicketEvent.TAREA_PROYECTO_VINCULADA: "Vinculado a una tarea de proyecto",
    TicketEvent.TAREA_PROYECTO_DESVINCULADA: "Desvinculado de una tarea de proyecto",
    TicketEvent.SLA_VENCIDO: "SLA vencido",
}


class TicketHistoryImmutableError(Exception):
    """Se intentó modificar o eliminar un evento del historial."""


def _sql_list(codes: type[StrEnum]) -> str:
    return ", ".join(f"'{code.value}'" for code in codes)


class TicketHistory(db.Model):
    """Historial operativo de un ticket, append-only (docs/09, 24.1).

    Es la fuente cronológica para reconstruir la vida del ticket. Una
    corrección se registra como un evento nuevo, nunca editando el original.
    """

    __tablename__ = "historial_ticket"
    __table_args__ = (
        CheckConstraint(
            f"actor_tipo IN ({_sql_list(ActorType)})",
            name="ck_historial_ticket_actor_tipo",
        ),
        CheckConstraint(
            "(actor_tipo = 'SISTEMA' AND actor_usuario_id IS NULL) "
            "OR (actor_tipo = 'USUARIO' AND actor_usuario_id IS NOT NULL)",
            name="ck_historial_ticket_actor_coherente",
        ),
        CheckConstraint(
            f"visibilidad IN ({_sql_list(HistoryVisibility)})",
            name="ck_historial_ticket_visibilidad",
        ),
        Index(
            "ix_historial_ticket_ticket_fecha",
            "ticket_id",
            "fecha_hora",
        ),
        # Los últimos eventos de todos los tickets (la actividad reciente del dashboard
        # del personal): sin este índice cada visita ordena toda la tabla.
        Index(
            "ix_historial_ticket_fecha_hora",
            "fecha_hora",
            "id",
        ),
    )

    id: Mapped[int] = mapped_column(
        BigInteger,
        Identity(),
        primary_key=True,
    )

    ticket_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("tickets.id", ondelete="RESTRICT"),
        nullable=False,
    )

    fecha_hora: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    # NULL para eventos del sistema; no existe un usuario ficticio "Sistema".
    actor_usuario_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("usuarios.id", ondelete="RESTRICT"),
        nullable=True,
    )

    actor_tipo: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    # Código de `TicketEvent`. Sin CHECK en la base de datos: lo valida el
    # servicio que registra el evento.
    tipo_evento: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    # Quién puede ver el evento. Lo filtra la consulta (nunca la plantilla):
    # ver `visible_history_condition` en `tickets/service.py`.
    visibilidad: Mapped[str] = mapped_column(
        String(10),
        nullable=False,
        default=HistoryVisibility.PUBLICO.value,
        server_default=HistoryVisibility.PUBLICO.value,
    )

    estado_anterior_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("estados.id", ondelete="RESTRICT"),
        nullable=True,
    )

    estado_nuevo_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("estados.id", ondelete="RESTRICT"),
        nullable=True,
    )

    # Motivo del catálogo cuando el evento es la entrada a `En espera`
    # (docs/09, 12.3). Un motivo desactivado después sigue referenciado.
    motivo_espera_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("motivos_espera.id", ondelete="RESTRICT"),
        nullable=True,
    )

    detalle: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    valor_anterior: Mapped[dict | None] = mapped_column(
        JSONB,
        nullable=True,
    )

    valor_nuevo: Mapped[dict | None] = mapped_column(
        JSONB,
        nullable=True,
    )

    # Datos variables del evento, por ejemplo el motivo de un cambio.
    contexto: Mapped[dict | None] = mapped_column(
        JSONB,
        nullable=True,
    )

    # None cuando el evento lo generó el sistema.
    actor = relationship("User", foreign_keys=[actor_usuario_id])

    # Solo cuando el evento es la entrada a `En espera` con un motivo.
    motivo_espera = relationship("MotivoEspera")

    @property
    def evento_nombre(self) -> str:
        """Nombre visible del evento; devuelve el código si es desconocido."""
        try:
            return TICKET_EVENT_LABELS[TicketEvent(self.tipo_evento)]
        except ValueError:
            return self.tipo_evento


@event.listens_for(TicketHistory, "before_update")
@event.listens_for(TicketHistory, "before_delete")
def _reject_history_changes(mapper, connection, target):
    raise TicketHistoryImmutableError(
        "Los eventos del historial no pueden modificarse ni eliminarse."
    )
