from datetime import datetime
from enum import StrEnum

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Identity,
    Index,
    String,
    false,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from ..extensions import db

MAX_VIEW_NAME_LENGTH = 60


class ViewKind(StrEnum):
    """La vista que se guardó. El valor es el de su pestaña (`projects/_header.html`)."""

    LISTA = "lista"
    TABLERO = "tablero"
    TABLA = "tabla"
    GANTT = "gantt"


class VistaGuardada(db.Model):
    """Una vista de un proyecto con sus filtros, su grupo, su orden y sus columnas (RN-197).

    Es de quien la creó o, si está `compartida`, de todo el proyecto. Es una preferencia, no un
    dato del trabajo: se borra de verdad y no tiene historial.
    """

    __tablename__ = "vistas_guardadas"
    __table_args__ = (
        CheckConstraint("nombre ~ '\\S'", name="ck_vistas_guardadas_nombre_no_vacio"),
        CheckConstraint(
            "vista IN (" + ", ".join(f"'{kind.value}'" for kind in ViewKind) + ")",
            name="ck_vistas_guardadas_vista",
        ),
        CheckConstraint(
            "jsonb_typeof(parametros) = 'object'", name="ck_vistas_guardadas_parametros"
        ),
        # Dos con el mismo nombre no se distinguirían: ni entre las propias ni entre las
        # compartidas.
        Index(
            "uq_vistas_guardadas_propia",
            "proyecto_id",
            "usuario_id",
            text("lower(nombre)"),
            unique=True,
            postgresql_where=text("NOT compartida"),
        ),
        Index(
            "uq_vistas_guardadas_compartida",
            "proyecto_id",
            text("lower(nombre)"),
            unique=True,
            postgresql_where=text("compartida"),
        ),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    proyecto_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("proyectos.id", ondelete="RESTRICT"), nullable=False
    )
    # Quién la creó.
    usuario_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("usuarios.id", ondelete="RESTRICT"), nullable=False
    )
    compartida: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, server_default=false()
    )
    nombre: Mapped[str] = mapped_column(String(MAX_VIEW_NAME_LENGTH), nullable=False)
    vista: Mapped[str] = mapped_column(String(10), nullable=False)
    # Los de su dirección, cada uno con la lista de sus valores.
    parametros: Mapped[dict] = mapped_column(JSONB, nullable=False)
    fecha_creacion: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
