from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    Identity,
    Index,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column

from ..extensions import db
from .tone import TONE_CHECK

# Código del estado en que el SLA puede pausarse (docs/06, RN-89). Es
# estructural: lo que el Administrador renombra es el nombre visible.
ON_HOLD_STATE_CODE = "EN_ESPERA"
IN_PROGRESS_STATE_CODE = "EN_PROGRESO"


class Estado(db.Model):
    """Estados estructurales del ticket (docs/09, 12.1).

    Son exactamente seis y su `codigo` es inmutable. Solo los atributos
    visibles (`nombre_visible`, `descripcion` y `tono`) son configurables, por
    eso no lleva las columnas de vigencia de los demás catálogos. El orden es el
    del ciclo de vida y no se configura (docs/12, fase 9).
    """

    __tablename__ = "estados"
    __table_args__ = (
        CheckConstraint(TONE_CHECK, name="ck_estados_tono"),
        # Cada estado se distingue de los demás por su tono, no solo por su nombre.
        Index("uq_estados_tono", "tono", unique=True),
    )

    id: Mapped[int] = mapped_column(
        BigInteger,
        Identity(),
        primary_key=True,
    )

    codigo: Mapped[str] = mapped_column(
        String,
        nullable=False,
        unique=True,
    )

    nombre_visible: Mapped[str] = mapped_column(
        String,
        nullable=False,
    )

    descripcion: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    # Un tono de la paleta cerrada (`models/tone.py`), no un color.
    tono: Mapped[str] = mapped_column(
        String,
        nullable=False,
    )

    orden: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )
