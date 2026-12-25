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

# El único tipo con reglas propias: una sola fecha, sin estimación, avance ni subtareas.
MILESTONE_CODE = "HITO"
DEFAULT_TASK_ICON = "check2-square"

# Los iconos que se pueden elegir (de Bootstrap Icons), con el nombre que ve el Administrador.
TASK_ICONS = {
    DEFAULT_TASK_ICON: "Casilla",
    "flag": "Bandera",
    "box-seam": "Paquete",
    "layers": "Capas",
    "bookmark": "Marcador",
    "bug": "Error",
    "stars": "Mejora",
    "lightbulb": "Idea",
    "tools": "Herramientas",
    "file-earmark-text": "Documento",
    "cart": "Compra",
    "people": "Reunión",
    "telephone": "Llamada",
}


class TipoTarea(CatalogAuditMixin, db.Model):
    """Qué clase de tarea es: Tarea, Hito, Entregable, Error... (docs/09, 13 ter).

    Catálogo administrable como los demás: se desactiva, no se borra. Lleva un icono y un tono.
    """

    __tablename__ = "tipos_tarea"
    __table_args__ = (
        CheckConstraint(TONE_CHECK, name="ck_tipos_tarea_tono"),
        Index("uq_tipos_tarea_nombre_lower", text("lower(nombre)"), unique=True),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)

    # Solo los de la carga inicial tienen código, como en las categorías.
    codigo: Mapped[str | None] = mapped_column(String, nullable=True, unique=True)
    nombre: Mapped[str] = mapped_column(String, nullable=False)
    descripcion: Mapped[str | None] = mapped_column(Text, nullable=True)
    icono: Mapped[str] = mapped_column(String(40), nullable=False)
    tono: Mapped[str] = mapped_column(String(20), nullable=False)
    orden: Mapped[int | None] = mapped_column(Integer, nullable=True)
