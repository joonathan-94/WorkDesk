from datetime import date
from decimal import Decimal
from enum import StrEnum

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    Date,
    ForeignKey,
    ForeignKeyConstraint,
    Identity,
    Index,
    Integer,
    Numeric,
    String,
    UniqueConstraint,
    text,
    true,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..extensions import db
from ..formatting import format_number

MAX_FIELD_NAME_LENGTH = 50
MAX_OPTION_NAME_LENGTH = 80
MAX_FIELD_TEXT_LENGTH = 300
MAX_FIELD_LINK_LENGTH = 500
MAX_FIELD_NUMBER = Decimal("999999999999.9999")


class FieldType(StrEnum):
    """Los tipos de campo: una lista cerrada, sin fórmulas (docs/06, RN-199)."""

    TEXTO = "TEXTO"
    NUMERO = "NUMERO"
    FECHA = "FECHA"
    LISTA = "LISTA"
    PERSONA = "PERSONA"
    CASILLA = "CASILLA"
    ENLACE = "ENLACE"


FIELD_TYPE_LABELS = {
    FieldType.TEXTO: "Texto",
    FieldType.NUMERO: "Número",
    FieldType.FECHA: "Fecha",
    FieldType.LISTA: "Lista de opciones",
    FieldType.PERSONA: "Persona",
    FieldType.CASILLA: "Casilla",
    FieldType.ENLACE: "Enlace",
}

FIELD_TYPE_ICONS = {
    FieldType.TEXTO: "fonts",
    FieldType.NUMERO: "123",
    FieldType.FECHA: "calendar3",
    FieldType.LISTA: "list-ul",
    FieldType.PERSONA: "person",
    FieldType.CASILLA: "check-square",
    FieldType.ENLACE: "link-45deg",
}

# En qué columna de `valores_campo` guarda su valor cada tipo.
VALUE_COLUMNS = {
    FieldType.TEXTO: "valor_texto",
    FieldType.NUMERO: "valor_numero",
    FieldType.FECHA: "valor_fecha",
    FieldType.LISTA: "valor_opcion_id",
    FieldType.PERSONA: "valor_usuario_id",
    FieldType.CASILLA: "valor_casilla",
    FieldType.ENLACE: "valor_texto",
}


class CampoPersonalizado(db.Model):
    """Un dato propio de las tareas de un proyecto (RN-199). El tipo no cambia después de crearlo.
    Se archiva, no se borra: sus valores se conservan."""

    __tablename__ = "campos_personalizados"
    __table_args__ = (
        CheckConstraint("nombre ~ '\\S'", name="ck_campos_personalizados_nombre_no_vacio"),
        CheckConstraint(
            "tipo IN (" + ", ".join(f"'{kind.value}'" for kind in FieldType) + ")",
            name="ck_campos_personalizados_tipo",
        ),
        Index(
            "uq_campos_personalizados_nombre_lower",
            "proyecto_id",
            text("lower(nombre)"),
            unique=True,
            postgresql_where=text("activo"),
        ),
        # Para que una tarea solo pueda tener valores de los campos de su proyecto.
        UniqueConstraint("proyecto_id", "id", name="uq_campos_personalizados_proyecto_id_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    proyecto_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("proyectos.id", ondelete="RESTRICT"), nullable=False
    )
    nombre: Mapped[str] = mapped_column(String(MAX_FIELD_NAME_LENGTH), nullable=False)
    tipo: Mapped[str] = mapped_column(String(20), nullable=False)
    orden: Mapped[int] = mapped_column(Integer, nullable=False)
    activo: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default=true()
    )

    opciones = relationship(
        "OpcionCampo", order_by="OpcionCampo.orden, OpcionCampo.id", viewonly=True
    )

    @property
    def clave(self) -> str:
        """Cómo se llama en los formularios y en las direcciones."""
        return f"custom-{self.id}"

    @property
    def tipo_nombre(self) -> str:
        return FIELD_TYPE_LABELS[FieldType(self.tipo)]

    @property
    def icono(self) -> str:
        return FIELD_TYPE_ICONS[FieldType(self.tipo)]

    @property
    def opciones_vigentes(self) -> list["OpcionCampo"]:
        return [option for option in self.opciones if option.activo]


class OpcionCampo(db.Model):
    """Una opción de un campo de lista. Quitarla la deja de ofrecer; las tareas que la tienen la
    conservan."""

    __tablename__ = "opciones_campo"
    __table_args__ = (
        CheckConstraint("nombre ~ '\\S'", name="ck_opciones_campo_nombre_no_vacio"),
        Index(
            "uq_opciones_campo_nombre_lower",
            "campo_id",
            text("lower(nombre)"),
            unique=True,
            postgresql_where=text("activo"),
        ),
        # Para que un valor solo pueda ser una opción de su propio campo.
        UniqueConstraint("campo_id", "id", name="uq_opciones_campo_campo_id_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    campo_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("campos_personalizados.id", ondelete="RESTRICT"), nullable=False
    )
    nombre: Mapped[str] = mapped_column(String(MAX_OPTION_NAME_LENGTH), nullable=False)
    orden: Mapped[int] = mapped_column(Integer, nullable=False)
    activo: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default=true()
    )


class ValorCampo(db.Model):
    """Lo que una tarea tiene en un campo, en la columna de su tipo. Sin valor no hay fila: una
    casilla sin marcar tampoco la tiene."""

    __tablename__ = "valores_campo"
    __table_args__ = (
        ForeignKeyConstraint(
            ["proyecto_id", "tarea_id"],
            ["tareas.proyecto_id", "tareas.id"],
            name="fk_valores_campo_tarea_del_proyecto",
            ondelete="RESTRICT",
        ),
        ForeignKeyConstraint(
            ["proyecto_id", "campo_id"],
            ["campos_personalizados.proyecto_id", "campos_personalizados.id"],
            name="fk_valores_campo_campo_del_proyecto",
            ondelete="RESTRICT",
        ),
        ForeignKeyConstraint(
            ["campo_id", "valor_opcion_id"],
            ["opciones_campo.campo_id", "opciones_campo.id"],
            name="fk_valores_campo_opcion_del_campo",
            ondelete="RESTRICT",
        ),
        CheckConstraint(
            "num_nonnulls(valor_texto, valor_numero, valor_fecha, valor_opcion_id, "
            "valor_usuario_id, valor_casilla) = 1",
            name="ck_valores_campo_un_solo_valor",
        ),
        CheckConstraint("valor_texto ~ '\\S'", name="ck_valores_campo_texto_no_vacio"),
        CheckConstraint("valor_casilla", name="ck_valores_campo_casilla_marcada"),
        Index("ix_valores_campo_campo_id", "campo_id"),
    )

    tarea_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    campo_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    proyecto_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    valor_texto: Mapped[str | None] = mapped_column(String(MAX_FIELD_LINK_LENGTH), nullable=True)
    valor_numero: Mapped[Decimal | None] = mapped_column(Numeric(16, 4), nullable=True)
    valor_fecha: Mapped[date | None] = mapped_column(Date, nullable=True)
    valor_opcion_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    valor_usuario_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("usuarios.id", ondelete="RESTRICT"), nullable=True
    )
    valor_casilla: Mapped[bool | None] = mapped_column(Boolean, nullable=True)

    opcion = relationship(
        "OpcionCampo",
        primaryjoin="foreign(ValorCampo.valor_opcion_id) == OpcionCampo.id",
        viewonly=True,
    )
    usuario = relationship("User")

    @property
    def texto(self) -> str:
        """El valor como se lee en la pantalla y en el historial."""
        if self.valor_numero is not None:
            return format_number(self.valor_numero)

        if self.valor_fecha is not None:
            return self.valor_fecha.strftime("%d-%m-%Y")

        if self.opcion is not None:
            return self.opcion.nombre

        if self.usuario is not None:
            return f"{self.usuario.nombre} {self.usuario.apellido}"

        return self.valor_texto or "Sí"
