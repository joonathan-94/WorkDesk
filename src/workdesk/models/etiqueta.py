from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    ForeignKey,
    ForeignKeyConstraint,
    Identity,
    Index,
    String,
    UniqueConstraint,
    text,
    true,
)
from sqlalchemy.orm import Mapped, mapped_column

from ..extensions import db
from .tone import TONE_CHECK

MAX_LABEL_NAME_LENGTH = 40


class Etiqueta(db.Model):
    """Una etiqueta de las tareas de un proyecto (RN-197). Se archiva, no se borra: deja de verse
    y de ofrecerse, y al restaurarla vuelve a estar en las mismas tareas."""

    __tablename__ = "etiquetas"
    __table_args__ = (
        CheckConstraint("nombre ~ '\\S'", name="ck_etiquetas_nombre_no_vacio"),
        CheckConstraint(TONE_CHECK, name="ck_etiquetas_tono"),
        Index(
            "uq_etiquetas_nombre_lower",
            "proyecto_id",
            text("lower(nombre)"),
            unique=True,
            postgresql_where=text("activo"),
        ),
        # Para que una tarea solo pueda llevar etiquetas de su proyecto.
        UniqueConstraint("proyecto_id", "id", name="uq_etiquetas_proyecto_id_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    proyecto_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("proyectos.id", ondelete="RESTRICT"), nullable=False
    )
    nombre: Mapped[str] = mapped_column(String(MAX_LABEL_NAME_LENGTH), nullable=False)
    tono: Mapped[str] = mapped_column(String(20), nullable=False)
    activo: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default=true()
    )


class TareaEtiqueta(db.Model):
    """Qué etiquetas tiene cada tarea ahora. Los cambios quedan en el historial de la tarea."""

    __tablename__ = "tareas_etiquetas"
    __table_args__ = (
        ForeignKeyConstraint(
            ["proyecto_id", "tarea_id"],
            ["tareas.proyecto_id", "tareas.id"],
            name="fk_tareas_etiquetas_tarea_del_proyecto",
            ondelete="RESTRICT",
        ),
        ForeignKeyConstraint(
            ["proyecto_id", "etiqueta_id"],
            ["etiquetas.proyecto_id", "etiquetas.id"],
            name="fk_tareas_etiquetas_etiqueta_del_proyecto",
            ondelete="RESTRICT",
        ),
        Index("ix_tareas_etiquetas_etiqueta_id", "etiqueta_id"),
    )

    tarea_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    etiqueta_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    proyecto_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
