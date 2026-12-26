from datetime import datetime
from enum import StrEnum

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Identity,
    Index,
    SmallInteger,
    String,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..extensions import db

# Los días de espera, en días laborales. Negativos: antes de tiempo.
MIN_WAIT_DAYS = -60
MAX_WAIT_DAYS = 365


class DependencyType(StrEnum):
    """Qué une una dependencia: primero la tarea que va antes y después la que espera."""

    FIN_INICIO = "FI"
    INICIO_INICIO = "II"
    FIN_FIN = "FF"
    INICIO_FIN = "IF"

    @property
    def from_start(self) -> bool:
        """Si cuenta desde el inicio de la que va antes, y no desde su término."""
        return self in (DependencyType.INICIO_INICIO, DependencyType.INICIO_FIN)

    @property
    def to_start(self) -> bool:
        """Si condiciona el inicio de la que espera, y no su término."""
        return self in (DependencyType.FIN_INICIO, DependencyType.INICIO_INICIO)


_CURRENT = text("fecha_fin IS NULL")


class TareaDependencia(db.Model):
    """Una tarea que espera a otra del mismo proyecto (docs/06, RN-203; docs/09, 13 ter.7).

    Quitarla la cierra y cambiarla la cierra y abre otra: nada se pierde. Las claves foráneas
    compuestas impiden unir tareas de proyectos distintos. Los círculos los rechaza el servicio,
    con el proyecto bloqueado.
    """

    __tablename__ = "tareas_dependencias"
    __table_args__ = (
        ForeignKeyConstraint(
            ["proyecto_id", "predecesora_id"],
            ["tareas.proyecto_id", "tareas.id"],
            name="fk_tareas_dependencias_predecesora",
            ondelete="RESTRICT",
        ),
        ForeignKeyConstraint(
            ["proyecto_id", "sucesora_id"],
            ["tareas.proyecto_id", "tareas.id"],
            name="fk_tareas_dependencias_sucesora",
            ondelete="RESTRICT",
        ),
        CheckConstraint("predecesora_id <> sucesora_id", name="ck_tareas_dependencias_dos_tareas"),
        CheckConstraint(
            f"tipo IN ({', '.join(repr(kind.value) for kind in DependencyType)})",
            name="ck_tareas_dependencias_tipo",
        ),
        CheckConstraint(
            f"dias_espera BETWEEN {MIN_WAIT_DAYS} AND {MAX_WAIT_DAYS}",
            name="ck_tareas_dependencias_dias_espera",
        ),
        CheckConstraint(
            "fecha_fin IS NULL OR fecha_fin >= fecha_inicio",
            name="ck_tareas_dependencias_fin_posterior",
        ),
        CheckConstraint(
            "(fecha_fin IS NULL) = (quitada_por_usuario_id IS NULL)",
            name="ck_tareas_dependencias_fin_con_autor",
        ),
        Index(
            "uq_tareas_dependencias_vigente",
            "predecesora_id",
            "sucesora_id",
            unique=True,
            postgresql_where=_CURRENT,
        ),
        Index(
            "ix_tareas_dependencias_sucesora_vigente", "sucesora_id", postgresql_where=_CURRENT
        ),
        Index(
            "ix_tareas_dependencias_proyecto_vigente", "proyecto_id", postgresql_where=_CURRENT
        ),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    proyecto_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("proyectos.id", ondelete="RESTRICT"), nullable=False
    )
    # La que va antes y la que espera.
    predecesora_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    sucesora_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    tipo: Mapped[str] = mapped_column(String(2), nullable=False)
    dias_espera: Mapped[int] = mapped_column(
        SmallInteger, nullable=False, default=0, server_default="0"
    )
    fecha_inicio: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    fecha_fin: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    agregada_por_usuario_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("usuarios.id", ondelete="RESTRICT"), nullable=False
    )
    quitada_por_usuario_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("usuarios.id", ondelete="RESTRICT"), nullable=True
    )

    predecesora = relationship(
        "Tarea",
        primaryjoin="foreign(TareaDependencia.predecesora_id) == Tarea.id",
        viewonly=True,
    )
    sucesora = relationship(
        "Tarea",
        primaryjoin="foreign(TareaDependencia.sucesora_id) == Tarea.id",
        viewonly=True,
    )
