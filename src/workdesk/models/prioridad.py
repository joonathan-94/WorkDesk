from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    Identity,
    Index,
    Integer,
    String,
    Text,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from ..extensions import db
from ._catalog import CatalogAuditMixin
from .tone import TONE_CHECK

# Código de la prioridad que cuentan como «crítica» los dashboards y la carga de trabajo.
# Es estructural: lo que el Administrador renombra es el nombre visible.
CRITICAL_PRIORITY_CODE = "CRITICA"


class Prioridad(CatalogAuditMixin, db.Model):
    """Niveles de prioridad (docs/09, 11.2). La prioridad es siempre manual."""

    __tablename__ = "prioridades"
    __table_args__ = (
        CheckConstraint(
            "nivel > 0",
            name="ck_prioridades_nivel_gt_0",
        ),
        CheckConstraint(TONE_CHECK, name="ck_prioridades_tono"),
        # Dos prioridades activas no pueden compartir nivel; una desactivada
        # sí, para poder reutilizar el nivel sin perder el histórico.
        Index(
            "uq_prioridades_nivel_activo",
            "nivel",
            unique=True,
            postgresql_where=text("activo"),
        ),
        # Nombre único sin distinguir mayúsculas, como en las categorías.
        Index(
            "uq_prioridades_nombre_lower",
            text("lower(nombre)"),
            unique=True,
        ),
    )

    id: Mapped[int] = mapped_column(
        BigInteger,
        Identity(),
        primary_key=True,
    )

    codigo: Mapped[str | None] = mapped_column(
        String,
        nullable=True,
        unique=True,
    )

    nombre: Mapped[str] = mapped_column(
        String,
        nullable=False,
    )

    descripcion: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    # Valor ordinal para ordenar y comparar; no impone una cola rígida.
    nivel: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    # Un tono de la paleta cerrada (`models/tone.py`). Es fijo: forma parte de la semántica
    # visual de la prioridad (docs/11, UI-019).
    tono: Mapped[str] = mapped_column(
        String,
        nullable=False,
    )
