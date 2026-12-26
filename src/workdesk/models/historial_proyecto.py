from datetime import datetime
from enum import StrEnum

from sqlalchemy import (
    BigInteger,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Identity,
    Index,
    String,
    event,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..extensions import db


class ProjectEvent(StrEnum):
    """Lo que cuenta el historial de un proyecto y de sus tareas (docs/09, 13 ter).

    Vive en la aplicación, como `TicketEvent`. Los del proyecto se llaman igual que su acción de
    auditoría (`AuditAction`). Un evento nuevo necesita su frase en `projects/history.py` (un test
    lo exige).
    """

    PROYECTO_MODIFICADO = "PROYECTO_MODIFICADO"
    PROYECTO_ESTADO_CAMBIADO = "PROYECTO_ESTADO_CAMBIADO"
    PROYECTO_ARCHIVADO = "PROYECTO_ARCHIVADO"
    PROYECTO_DESARCHIVADO = "PROYECTO_DESARCHIVADO"
    PROYECTO_MIEMBRO_AGREGADO = "PROYECTO_MIEMBRO_AGREGADO"
    PROYECTO_MIEMBRO_CAMBIADO = "PROYECTO_MIEMBRO_CAMBIADO"
    PROYECTO_MIEMBRO_RETIRADO = "PROYECTO_MIEMBRO_RETIRADO"
    PROYECTO_ESTADOS_MODIFICADOS = "PROYECTO_ESTADOS_MODIFICADOS"
    PROYECTO_ETIQUETAS_MODIFICADAS = "PROYECTO_ETIQUETAS_MODIFICADAS"
    PROYECTO_CAMPOS_MODIFICADOS = "PROYECTO_CAMPOS_MODIFICADOS"

    TAREA_CREADA = "TAREA_CREADA"
    TAREA_MODIFICADA = "TAREA_MODIFICADA"
    TAREA_ESTADO_CAMBIADO = "TAREA_ESTADO_CAMBIADO"
    TAREA_AVANCE_CAMBIADO = "TAREA_AVANCE_CAMBIADO"
    TAREA_BLOQUEADA = "TAREA_BLOQUEADA"
    TAREA_DESBLOQUEADA = "TAREA_DESBLOQUEADA"
    TAREA_RESPONSABLES_CAMBIADOS = "TAREA_RESPONSABLES_CAMBIADOS"
    TAREA_VERIFICACION_CAMBIADA = "TAREA_VERIFICACION_CAMBIADA"

    DEPENDENCIA_AGREGADA = "DEPENDENCIA_AGREGADA"
    DEPENDENCIA_CAMBIADA = "DEPENDENCIA_CAMBIADA"
    DEPENDENCIA_QUITADA = "DEPENDENCIA_QUITADA"

    TICKET_VINCULADO = "TICKET_VINCULADO"
    TICKET_DESVINCULADO = "TICKET_DESVINCULADO"
    ACTIVO_VINCULADO = "ACTIVO_VINCULADO"
    ACTIVO_DESVINCULADO = "ACTIVO_DESVINCULADO"

    COMENTARIO_AGREGADO = "COMENTARIO_AGREGADO"
    COMENTARIO_EDITADO = "COMENTARIO_EDITADO"
    COMENTARIO_ELIMINADO = "COMENTARIO_ELIMINADO"
    ARCHIVO_ADJUNTADO = "ARCHIVO_ADJUNTADO"
    ARCHIVO_ELIMINADO = "ARCHIVO_ELIMINADO"


class ProjectHistoryImmutableError(Exception):
    """Se intentó modificar o eliminar un evento del historial."""


class ProjectHistory(db.Model):
    """El historial de un proyecto y de sus tareas, de solo añadir.

    Con `tarea_id`, el evento es de esa tarea. Una sola tabla: la actividad del proyecto es
    siempre la suya y la de sus tareas juntas.
    """

    __tablename__ = "historial_proyecto"
    __table_args__ = (
        ForeignKeyConstraint(
            ["proyecto_id", "tarea_id"],
            ["tareas.proyecto_id", "tareas.id"],
            name="fk_historial_proyecto_tarea_del_proyecto",
            ondelete="RESTRICT",
        ),
        Index("ix_historial_proyecto_proyecto_fecha", "proyecto_id", "fecha_hora", "id"),
        Index(
            "ix_historial_proyecto_tarea_fecha",
            "tarea_id",
            "fecha_hora",
            "id",
            postgresql_where=text("tarea_id IS NOT NULL"),
        ),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    proyecto_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("proyectos.id", ondelete="RESTRICT"), nullable=False
    )
    tarea_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    fecha_hora: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    actor_usuario_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("usuarios.id", ondelete="RESTRICT"), nullable=False
    )
    tipo_evento: Mapped[str] = mapped_column(String(50), nullable=False)
    # Lo que cambió, con nombres y no con ids.
    valor_anterior: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    valor_nuevo: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    # Lo demás: el motivo, o de qué comentario o archivo se trata.
    contexto: Mapped[dict | None] = mapped_column(JSONB, nullable=True)

    actor = relationship("User", foreign_keys=[actor_usuario_id])
    tarea = relationship(
        "Tarea",
        primaryjoin="foreign(ProjectHistory.tarea_id) == Tarea.id",
        viewonly=True,
    )


@event.listens_for(ProjectHistory, "before_update")
@event.listens_for(ProjectHistory, "before_delete")
def _reject_history_changes(mapper, connection, target):
    raise ProjectHistoryImmutableError(
        "Los eventos del historial no pueden modificarse ni eliminarse."
    )
