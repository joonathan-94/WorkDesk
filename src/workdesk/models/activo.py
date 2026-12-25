from calendar import monthrange
from datetime import date, datetime
from enum import StrEnum

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Identity,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    event,
    func,
    inspect,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..extensions import db
from ._catalog import CatalogAuditMixin


class AssetType(StrEnum):
    """Tipos de activo que acepta la aplicación (docs/06, RN-186).

    Como los tipos de ubicación, la lista vive en la aplicación: evita variantes del mismo
    tipo («Notebook», «notebook», «Laptop») sin una tabla ni una pantalla más.
    """

    PORTATIL = "PORTATIL"
    ESCRITORIO = "ESCRITORIO"
    MONITOR = "MONITOR"
    IMPRESORA = "IMPRESORA"
    TELEFONO = "TELEFONO"
    TABLETA = "TABLETA"
    SERVIDOR = "SERVIDOR"
    RED = "RED"
    PERIFERICO = "PERIFERICO"
    OTRO = "OTRO"


ASSET_TYPE_LABELS = {
    AssetType.PORTATIL: "Notebook",
    AssetType.ESCRITORIO: "Computador de escritorio",
    AssetType.MONITOR: "Monitor",
    AssetType.IMPRESORA: "Impresora",
    AssetType.TELEFONO: "Teléfono",
    AssetType.TABLETA: "Tableta",
    AssetType.SERVIDOR: "Servidor",
    AssetType.RED: "Equipo de red",
    AssetType.PERIFERICO: "Periférico",
    AssetType.OTRO: "Otro",
}


class AssetCondition(StrEnum):
    """En qué condición está un activo.

    Si está asignado o disponible no es un estado: se deduce de la asignación vigente, así
    los dos datos no pueden contradecirse. La baja tampoco: es `activo = FALSE`.
    """

    OPERATIVO = "OPERATIVO"
    EN_REPARACION = "EN_REPARACION"
    EXTRAVIADO = "EXTRAVIADO"


ASSET_CONDITION_LABELS = {
    AssetCondition.OPERATIVO: "Operativo",
    AssetCondition.EN_REPARACION: "En reparación",
    AssetCondition.EXTRAVIADO: "Extraviado",
}


class AssetAssignmentImmutableError(Exception):
    """Se intentó cambiar una asignación ya cerrada, o eliminar una."""


def _sql_list(codes: type[StrEnum]) -> str:
    return ", ".join(f"'{code.value}'" for code in codes)


class Activo(CatalogAuditMixin, db.Model):
    """Un equipo del inventario (docs/09, 13 bis; EVO-17).

    No se elimina: se da de baja (`activo = FALSE`) y conserva sus asignaciones. `version`
    detecta que otra persona editó la ficha mientras tanto.
    """

    __tablename__ = "activos"
    __table_args__ = (
        CheckConstraint(f"tipo IN ({_sql_list(AssetType)})", name="ck_activos_tipo"),
        CheckConstraint(f"estado IN ({_sql_list(AssetCondition)})", name="ck_activos_estado"),
        CheckConstraint("codigo ~ '\\S'", name="ck_activos_codigo_no_vacio"),
        CheckConstraint(
            "vida_util_meses IS NULL OR vida_util_meses > 0",
            name="ck_activos_vida_util_positiva",
        ),
        CheckConstraint(
            "fecha_fin_garantia IS NULL OR fecha_entrega IS NULL "
            "OR fecha_fin_garantia >= fecha_entrega",
            name="ck_activos_garantia_posterior",
        ),
        CheckConstraint("version >= 1", name="ck_activos_version_gte_1"),
        # Sin distinguir mayúsculas y también contra los dados de baja: un código de
        # inventario identifica un solo equipo para siempre.
        Index("uq_activos_codigo_lower", text("lower(codigo)"), unique=True),
        Index(
            "uq_activos_numero_serie_lower",
            text("lower(numero_serie)"),
            unique=True,
            postgresql_where=text("numero_serie IS NOT NULL"),
        ),
        Index("ix_activos_ubicacion_id", "ubicacion_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)

    codigo: Mapped[str] = mapped_column(String(50), nullable=False)
    tipo: Mapped[str] = mapped_column(String(20), nullable=False)
    estado: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default=AssetCondition.OPERATIVO.value,
        server_default=AssetCondition.OPERATIVO.value,
    )

    marca: Mapped[str | None] = mapped_column(String(100), nullable=True)
    modelo: Mapped[str | None] = mapped_column(String(100), nullable=True)
    numero_serie: Mapped[str | None] = mapped_column(String(100), nullable=True)

    # Texto informativo: no se calcula nada con ellos.
    sistema_operativo: Mapped[str | None] = mapped_column(String(100), nullable=True)
    procesador: Mapped[str | None] = mapped_column(String(100), nullable=True)
    memoria: Mapped[str | None] = mapped_column(String(50), nullable=True)

    # 45 caracteres cubren la representación textual máxima de IPv6.
    direccion_ip: Mapped[str | None] = mapped_column(String(45), nullable=True)

    ubicacion_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("ubicaciones.id", ondelete="RESTRICT"),
        nullable=True,
    )

    fecha_entrega: Mapped[date | None] = mapped_column(Date, nullable=True)
    vida_util_meses: Mapped[int | None] = mapped_column(Integer, nullable=True)
    fecha_fin_garantia: Mapped[date | None] = mapped_column(Date, nullable=True)

    # El vencimiento del que ya se avisó (RN-189). Se guarda la fecha y no un «ya avisado»: si
    # la ficha se corrige o la garantía se extiende, la fecha nueva se avisa sola.
    vida_util_avisada: Mapped[date | None] = mapped_column(Date, nullable=True)
    garantia_avisada: Mapped[date | None] = mapped_column(Date, nullable=True)

    observaciones: Mapped[str | None] = mapped_column(Text, nullable=True)

    version: Mapped[int] = mapped_column(
        Integer, nullable=False, default=1, server_default="1"
    )

    fecha_baja: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    usuario_baja_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("usuarios.id", ondelete="RESTRICT"),
        nullable=True,
    )

    ubicacion = relationship("Ubicacion")
    asignaciones = relationship(
        "ActivoAsignacion",
        back_populates="activo",
        order_by="ActivoAsignacion.id.desc()",
    )
    # La asignación actual (o None): el índice único parcial garantiza que hay como mucho una.
    asignacion_vigente = relationship(
        "ActivoAsignacion",
        primaryjoin="and_(Activo.id == ActivoAsignacion.activo_id, "
        "ActivoAsignacion.fecha_fin.is_(None))",
        uselist=False,
        viewonly=True,
    )

    @property
    def tipo_nombre(self) -> str:
        return ASSET_TYPE_LABELS[AssetType(self.tipo)]

    @property
    def estado_nombre(self) -> str:
        return ASSET_CONDITION_LABELS[AssetCondition(self.estado)]

    @property
    def descripcion_corta(self) -> str:
        """«Notebook Dell Latitude 5440»: el tipo con la marca y el modelo que se sepan."""
        return " ".join(part for part in (self.tipo_nombre, self.marca, self.modelo) if part)

    @property
    def fin_vida_util(self) -> date | None:
        """Cuándo se cumple la vida útil estimada; None si falta la entrega o la duración.

        Suma meses como PostgreSQL (`life_end` en `assets/lifecycle.py`): un mes después del
        31 de enero es el último día de febrero.
        """
        if self.fecha_entrega is None or self.vida_util_meses is None:
            return None

        years, month = divmod(self.fecha_entrega.month - 1 + self.vida_util_meses, 12)
        year, month = self.fecha_entrega.year + years, month + 1

        if year > date.max.year:
            return date.max

        return date(year, month, min(self.fecha_entrega.day, monthrange(year, month)[1]))


class ActivoAsignacion(db.Model):
    """Quién tuvo un activo y desde cuándo hasta cuándo (EVO-17).

    La vigente es la que no tiene `fecha_fin`. Devolver o reasignar la cierra; una cerrada ya
    no cambia y ninguna se elimina.
    """

    __tablename__ = "activos_asignaciones"
    __table_args__ = (
        CheckConstraint(
            "fecha_fin IS NULL OR fecha_fin >= fecha_inicio",
            name="ck_activos_asignaciones_fin_posterior",
        ),
        # Un equipo está en manos de una sola persona a la vez.
        Index(
            "uq_activos_asignaciones_vigente",
            "activo_id",
            unique=True,
            postgresql_where=text("fecha_fin IS NULL"),
        ),
        Index("ix_activos_asignaciones_activo_id", "activo_id"),
        Index("ix_activos_asignaciones_usuario_id", "usuario_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)

    activo_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("activos.id", ondelete="RESTRICT"),
        nullable=False,
    )
    usuario_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("usuarios.id", ondelete="RESTRICT"),
        nullable=False,
    )

    fecha_inicio: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    # `active_history`: al cambiarla se lee siempre el valor anterior, que es lo que decide si la
    # asignación ya estaba cerrada (`_reject_changes_to_a_closed_assignment`).
    fecha_fin: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, active_history=True
    )

    # NULL cuando lo hizo el sistema.
    asignado_por_usuario_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("usuarios.id", ondelete="RESTRICT"),
        nullable=True,
    )
    retirado_por_usuario_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("usuarios.id", ondelete="RESTRICT"),
        nullable=True,
    )
    motivo_retiro: Mapped[str | None] = mapped_column(Text, nullable=True)

    activo = relationship("Activo", back_populates="asignaciones")
    usuario = relationship("User", foreign_keys=[usuario_id])
    asignado_por = relationship("User", foreign_keys=[asignado_por_usuario_id])
    retirado_por = relationship("User", foreign_keys=[retirado_por_usuario_id])


class TicketAsset(db.Model):
    """Un ticket vinculado a un activo (EVO-18). Un mismo par, una sola vez."""

    __tablename__ = "tickets_activos"
    __table_args__ = (
        UniqueConstraint("ticket_id", "activo_id", name="uq_tickets_activos_par"),
        Index("ix_tickets_activos_activo_id", "activo_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    ticket_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("tickets.id", ondelete="RESTRICT"), nullable=False
    )
    activo_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("activos.id", ondelete="RESTRICT"), nullable=False
    )
    usuario_creacion_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("usuarios.id", ondelete="RESTRICT"), nullable=False
    )
    fecha_creacion: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    activo = relationship("Activo")
    ticket = relationship("Ticket")


@event.listens_for(ActivoAsignacion, "before_update")
def _reject_changes_to_a_closed_assignment(mapper, connection, target):
    """Solo se puede cerrar una asignación vigente: `fecha_fin` pasa de NULL a una fecha."""
    history = inspect(target).attrs.fecha_fin.history
    # Un valor anterior NULL llega como `[None]` o como una lista vacía, según cómo se cargó.
    before = history.deleted if history.has_changes() else [target.fecha_fin]

    if any(value is not None for value in before):
        raise AssetAssignmentImmutableError("Una asignación cerrada no puede modificarse.")


@event.listens_for(ActivoAsignacion, "before_delete")
def _reject_assignment_deletion(mapper, connection, target):
    raise AssetAssignmentImmutableError("Las asignaciones no pueden eliminarse.")
