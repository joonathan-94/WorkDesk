from sqlalchemy import BigInteger, Identity, Index, Integer, String, Text, text
from sqlalchemy.orm import Mapped, mapped_column

from ..extensions import db
from ._catalog import CatalogAuditMixin


class TipoProyecto(CatalogAuditMixin, db.Model):
    """De qué trata un proyecto: TI, Logística, Personal... (docs/09, 13 ter).

    Catálogo administrable como los demás: se desactiva, no se borra.
    """

    __tablename__ = "tipos_proyecto"
    __table_args__ = (
        Index("uq_tipos_proyecto_nombre_lower", text("lower(nombre)"), unique=True),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)

    # Solo los de la carga inicial tienen código, como en las categorías.
    codigo: Mapped[str | None] = mapped_column(String, nullable=True, unique=True)
    nombre: Mapped[str] = mapped_column(String, nullable=False)
    descripcion: Mapped[str | None] = mapped_column(Text, nullable=True)
    orden: Mapped[int | None] = mapped_column(Integer, nullable=True)
