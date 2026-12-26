from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    Computed,
    Date,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Identity,
    Index,
    Integer,
    Numeric,
    Sequence,
    SmallInteger,
    String,
    Text,
    UniqueConstraint,
    false,
    func,
    text,
    true,
)
from sqlalchemy.dialects.postgresql import TSVECTOR
from sqlalchemy.orm import Mapped, attribute_keyed_dict, mapped_column, relationship

from ..extensions import db
from ..search import indexed_text_sql
from ._modification import ModificationMixin
from .proyecto import TaskCategory
from .tipo_tarea import DEFAULT_TASK_ICON, MILESTONE_CODE

MAX_TASK_TITLE_LENGTH = 200
MAX_TASK_DESCRIPTION_LENGTH = 10000
MAX_TASK_LEVEL = 3
MAX_BLOCK_REASON_LENGTH = 500
MAX_STEP_LENGTH = 200
MAX_ESTIMATE = Decimal("999999.99")

# El número que se muestra (`T-112`): uno solo para todos los proyectos, sin reutilizar.
TASK_NUMBER_SEQUENCE = Sequence("tareas_public_id_seq", metadata=db.metadata)

FINISHED_CATEGORIES = (TaskCategory.HECHA, TaskCategory.CANCELADA)


class Tarea(ModificationMixin, db.Model):
    """Una tarea, de un proyecto o de un ticket: uno solo de los dos (docs/09, 13 ter).

    **De un proyecto** (RN-193). No se elimina: se cancela. Las claves foráneas compuestas
    garantizan que su estado y la tarea que la contiene son del mismo proyecto. El avance de una
    tarea con subtareas no se guarda: se calcula (`tasks/progress.py`).

    **De un ticket** (RN-195). Solo título, una persona y una fecha; está pendiente o `hecha`, y
    quitarla la deja con `activo` en falso.
    """

    __tablename__ = "tareas"
    __table_args__ = (
        # Para que otras tablas puedan exigir «una tarea de este proyecto».
        UniqueConstraint("proyecto_id", "id", name="uq_tareas_proyecto_id_id"),
        ForeignKeyConstraint(
            ["proyecto_id", "estado_id"],
            ["estados_tarea_proyecto.proyecto_id", "estados_tarea_proyecto.id"],
            name="fk_tareas_estado_del_proyecto",
            ondelete="RESTRICT",
        ),
        ForeignKeyConstraint(
            ["proyecto_id", "tarea_padre_id"],
            ["tareas.proyecto_id", "tareas.id"],
            name="fk_tareas_padre_del_proyecto",
            ondelete="RESTRICT",
        ),
        CheckConstraint("titulo ~ '\\S'", name="ck_tareas_titulo_no_vacio"),
        CheckConstraint(
            f"nivel BETWEEN 1 AND {MAX_TASK_LEVEL} AND (nivel = 1) = (tarea_padre_id IS NULL)",
            name="ck_tareas_nivel",
        ),
        CheckConstraint("tarea_padre_id <> id", name="ck_tareas_no_es_su_padre"),
        CheckConstraint(
            "fecha_inicio IS NULL OR fecha_fin IS NULL OR fecha_fin >= fecha_inicio",
            name="ck_tareas_fechas",
        ),
        CheckConstraint("avance BETWEEN 0 AND 100", name="ck_tareas_avance"),
        CheckConstraint("estimacion > 0", name="ck_tareas_estimacion"),
        CheckConstraint("motivo_bloqueo ~ '\\S'", name="ck_tareas_motivo_bloqueo_no_vacio"),
        CheckConstraint("version >= 1", name="ck_tareas_version_gte_1"),
        CheckConstraint(
            "num_nonnulls(proyecto_id, ticket_id) = 1 "
            "AND (proyecto_id IS NULL) = (estado_id IS NULL)",
            name="ck_tareas_un_solo_contenedor",
        ),
        CheckConstraint(
            "ticket_id IS NOT NULL OR (activo AND NOT hecha)", name="ck_tareas_de_proyecto"
        ),
        # Las de un ticket no usan nada más de esta tabla.
        CheckConstraint(
            "ticket_id IS NULL OR (nivel = 1 AND avance = 0 AND num_nonnulls(descripcion, "
            "tipo_id, prioridad_id, fecha_inicio, estimacion, motivo_bloqueo) = 0)",
            name="ck_tareas_de_ticket",
        ),
        CheckConstraint(
            "ticket_id IS NULL OR NOT fecha_fija", name="ck_tareas_fecha_fija_de_proyecto"
        ),
        # El tablero (por estado) y la lista (por tarea superior).
        Index("ix_tareas_estado", "proyecto_id", "estado_id", "posicion"),
        Index("ix_tareas_padre", "proyecto_id", "tarea_padre_id", "posicion"),
        Index("ix_tareas_tipo_id", "tipo_id"),
        Index(
            "ix_tareas_ticket",
            "ticket_id",
            "posicion",
            postgresql_where=text("ticket_id IS NOT NULL"),
        ),
        # Los avisos de vencimiento.
        Index("ix_tareas_fecha_fin", "fecha_fin", postgresql_where=text("fecha_fin IS NOT NULL")),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    public_id: Mapped[int] = mapped_column(
        BigInteger,
        nullable=False,
        unique=True,
        server_default=text("nextval('tareas_public_id_seq')"),
    )
    proyecto_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("proyectos.id", ondelete="RESTRICT"), nullable=True
    )
    ticket_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("tickets.id", ondelete="RESTRICT"), nullable=True
    )
    tarea_padre_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    nivel: Mapped[int] = mapped_column(SmallInteger, nullable=False, default=1, server_default="1")
    posicion: Mapped[int] = mapped_column(Integer, nullable=False)

    titulo: Mapped[str] = mapped_column(String(MAX_TASK_TITLE_LENGTH), nullable=False)
    descripcion: Mapped[str | None] = mapped_column(Text, nullable=True)
    tipo_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("tipos_tarea.id", ondelete="RESTRICT"), nullable=True
    )
    estado_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    # Solo en las de un ticket.
    hecha: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, server_default=false()
    )
    activo: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default=true()
    )
    prioridad_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("prioridades.id", ondelete="RESTRICT"), nullable=True
    )

    fecha_inicio: Mapped[date | None] = mapped_column(Date, nullable=True)
    fecha_fin: Mapped[date | None] = mapped_column(Date, nullable=True)
    # La programación no la mueve (RN-204).
    fecha_fija: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, server_default=false()
    )
    # Las pone el sistema al empezarla y al terminarla.
    fecha_inicio_real: Mapped[date | None] = mapped_column(Date, nullable=True)
    fecha_fin_real: Mapped[date | None] = mapped_column(Date, nullable=True)
    # En horas o en puntos, según el proyecto (`Proyecto.unidad_estimacion`).
    estimacion: Mapped[Decimal | None] = mapped_column(Numeric(8, 2), nullable=True)
    avance: Mapped[int] = mapped_column(
        SmallInteger, nullable=False, default=0, server_default="0"
    )
    # Con texto, la tarea está bloqueada.
    motivo_bloqueo: Mapped[str | None] = mapped_column(
        String(MAX_BLOCK_REASON_LENGTH), nullable=True
    )

    # La fecha de término de la que ya se avisó, antes y después de cumplirse: si cambia, se
    # avisa otra vez (RN-197).
    proximidad_avisada: Mapped[date | None] = mapped_column(Date, nullable=True)
    vencimiento_avisado: Mapped[date | None] = mapped_column(Date, nullable=True)

    fecha_creacion: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    usuario_creacion_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("usuarios.id", ondelete="RESTRICT"), nullable=False
    )
    fecha_modificacion: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    usuario_modificacion_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("usuarios.id", ondelete="RESTRICT"), nullable=True
    )
    version: Mapped[int] = mapped_column(Integer, nullable=False, default=1, server_default="1")

    # Solo para buscar: la calcula la base de datos y no se carga al leer una tarea.
    vector_busqueda: Mapped[str] = mapped_column(
        TSVECTOR,
        Computed(
            f"{indexed_text_sql('titulo', 'A')} || "
            + indexed_text_sql("coalesce(descripcion, '')", "B"),
            persisted=True,
        ),
        deferred=True,
    )

    proyecto = relationship("Proyecto")
    ticket = relationship("Ticket")
    tipo = relationship("TipoTarea")
    prioridad = relationship("Prioridad")
    creador = relationship("User", foreign_keys=[usuario_creacion_id])
    estado = relationship(
        "EstadoTareaProyecto",
        primaryjoin="foreign(Tarea.estado_id) == EstadoTareaProyecto.id",
        viewonly=True,
    )
    padre = relationship(
        "Tarea",
        primaryjoin="foreign(Tarea.tarea_padre_id) == remote(Tarea.id)",
        viewonly=True,
    )
    responsables_vigentes = relationship(
        "TareaResponsable",
        primaryjoin="and_(Tarea.id == TareaResponsable.tarea_id, "
        "TareaResponsable.fecha_desasignacion.is_(None))",
        order_by="TareaResponsable.id",
        viewonly=True,
    )
    pasos = relationship(
        "TareaPaso", order_by="TareaPaso.orden, TareaPaso.id", viewonly=True
    )
    # Sin las archivadas.
    etiquetas = relationship(
        "Etiqueta",
        secondary="tareas_etiquetas",
        primaryjoin="Tarea.id == TareaEtiqueta.tarea_id",
        secondaryjoin="and_(TareaEtiqueta.etiqueta_id == Etiqueta.id, Etiqueta.activo)",
        order_by="func.lower(Etiqueta.nombre)",
        viewonly=True,
    )
    # Por el id de su campo, también los de un campo archivado.
    valores = relationship(
        "ValorCampo",
        primaryjoin="Tarea.id == foreign(ValorCampo.tarea_id)",
        collection_class=attribute_keyed_dict("campo_id"),
        viewonly=True,
    )

    @property
    def codigo(self) -> str:
        return f"T-{self.public_id}"

    @property
    def es_hito(self) -> bool:
        return self.tipo is not None and self.tipo.codigo == MILESTONE_CODE

    @property
    def icono(self) -> str:
        return self.tipo.icono if self.tipo is not None else DEFAULT_TASK_ICON

    @property
    def terminada(self) -> bool:
        """Hecha o cancelada: ya no hay nada que hacer en ella."""
        if self.ticket_id is not None:
            return self.hecha

        return self.estado.categoria in FINISHED_CATEGORIES

    @property
    def bloqueada(self) -> bool:
        return self.motivo_bloqueo is not None


class TareaResponsable(db.Model):
    """Quién hace una tarea y desde cuándo hasta cuándo, como los técnicos de un ticket."""

    __tablename__ = "tareas_responsables"
    __table_args__ = (
        CheckConstraint(
            "fecha_desasignacion IS NULL OR fecha_desasignacion >= fecha_asignacion",
            name="ck_tareas_responsables_fin_posterior",
        ),
        Index(
            "uq_tareas_responsables_vigente",
            "tarea_id",
            "usuario_id",
            unique=True,
            postgresql_where=text("fecha_desasignacion IS NULL"),
        ),
        Index("ix_tareas_responsables_tarea_id", "tarea_id"),
        Index(
            "ix_tareas_responsables_usuario_vigente",
            "usuario_id",
            "tarea_id",
            postgresql_where=text("fecha_desasignacion IS NULL"),
        ),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    tarea_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("tareas.id", ondelete="RESTRICT"), nullable=False
    )
    usuario_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("usuarios.id", ondelete="RESTRICT"), nullable=False
    )
    fecha_asignacion: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    fecha_desasignacion: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    asignado_por_usuario_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("usuarios.id", ondelete="RESTRICT"), nullable=False
    )
    desasignado_por_usuario_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("usuarios.id", ondelete="RESTRICT"), nullable=True
    )

    tarea = relationship("Tarea")
    usuario = relationship("User", foreign_keys=[usuario_id])


class _TaskLink:
    """Un vínculo de una tarea de proyecto (RN-196), con quién lo hizo y quién lo quitó. Un mismo
    par, una sola vez a la vez."""

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    tarea_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("tareas.id", ondelete="RESTRICT"), nullable=False
    )
    fecha_vinculo: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    fecha_desvinculo: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    vinculado_por_usuario_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("usuarios.id", ondelete="RESTRICT"), nullable=False
    )
    desvinculado_por_usuario_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("usuarios.id", ondelete="RESTRICT"), nullable=True
    )


def _link_args(table: str, target: str) -> tuple:
    current = text("fecha_desvinculo IS NULL")

    return (
        CheckConstraint(
            "fecha_desvinculo IS NULL OR fecha_desvinculo >= fecha_vinculo",
            name=f"ck_{table}_fin_posterior",
        ),
        CheckConstraint(
            "(fecha_desvinculo IS NULL) = (desvinculado_por_usuario_id IS NULL)",
            name=f"ck_{table}_fin_con_autor",
        ),
        Index(f"uq_{table}_vigente", "tarea_id", target, unique=True, postgresql_where=current),
        Index(f"ix_{table}_{target}_vigente", target, postgresql_where=current),
    )


class TareaTicket(_TaskLink, db.Model):
    __tablename__ = "tareas_tickets"
    __table_args__ = _link_args("tareas_tickets", "ticket_id")

    ticket_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("tickets.id", ondelete="RESTRICT"), nullable=False
    )

    tarea = relationship("Tarea")
    ticket = relationship("Ticket")


class TareaActivo(_TaskLink, db.Model):
    __tablename__ = "tareas_activos"
    __table_args__ = _link_args("tareas_activos", "activo_id")

    activo_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("activos.id", ondelete="RESTRICT"), nullable=False
    )

    tarea = relationship("Tarea")
    activo = relationship("Activo")


class TareaPaso(db.Model):
    """Un paso de la lista de verificación de una tarea. Quitarlo sí lo borra: lo que decía
    queda en el historial."""

    __tablename__ = "tareas_verificacion"
    __table_args__ = (
        CheckConstraint("texto ~ '\\S'", name="ck_tareas_verificacion_texto_no_vacio"),
        Index("ix_tareas_verificacion_tarea_id", "tarea_id", "orden"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    tarea_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("tareas.id", ondelete="RESTRICT"), nullable=False
    )
    texto: Mapped[str] = mapped_column(String(MAX_STEP_LENGTH), nullable=False)
    hecho: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, server_default=false()
    )
    orden: Mapped[int] = mapped_column(Integer, nullable=False)


class TareaObservador(db.Model):
    """Quién sigue una tarea: una preferencia de cada persona, sin historia."""

    __tablename__ = "tareas_observadores"

    tarea_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("tareas.id", ondelete="RESTRICT"), primary_key=True
    )
    usuario_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("usuarios.id", ondelete="RESTRICT"), primary_key=True, index=True
    )


class Mencion(db.Model):
    """A quién nombra un comentario con `@usuario`: evita avisarle dos veces."""

    __tablename__ = "menciones"

    comentario_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("comentarios.id", ondelete="RESTRICT"), primary_key=True
    )
    usuario_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("usuarios.id", ondelete="RESTRICT"), primary_key=True, index=True
    )
