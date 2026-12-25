from datetime import datetime
from enum import StrEnum

from flask_login import UserMixin
from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Identity,
    Integer,
    String,
    false,
    func,
    true,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..extensions import db
from ._modification import ModificationMixin


class ThemePreference(StrEnum):
    """El tema que eligió cada persona (`v1.1.0`). «Según el sistema» sigue al tema claro u
    oscuro del equipo (`prefers-color-scheme`), y es lo que tiene quien no eligió nada."""

    SISTEMA = "SISTEMA"
    CLARO = "CLARO"
    OSCURO = "OSCURO"


class User(UserMixin, ModificationMixin, db.Model):
    __tablename__ = "usuarios"
    __table_args__ = (
        CheckConstraint(
            "token_version >= 1",
            name="ck_usuarios_token_version_gte_1",
        ),
        CheckConstraint(
            "intentos_fallidos >= 0",
            name="ck_usuarios_intentos_fallidos_gte_0",
        ),
        CheckConstraint(
            "preferencia_tema IN ('SISTEMA', 'CLARO', 'OSCURO')",
            name="ck_usuarios_preferencia_tema",
        ),
    )

    id: Mapped[int] = mapped_column(
        BigInteger,
        Identity(),
        primary_key=True,
    )

    nombre: Mapped[str] = mapped_column(
        String,
        nullable=False,
    )

    apellido: Mapped[str] = mapped_column(
        String,
        nullable=False,
    )

    username: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        unique=True,
    )

    email: Mapped[str] = mapped_column(
        String(254),
        nullable=False,
        unique=True,
    )

    telefono: Mapped[str | None] = mapped_column(
        String(30),
        nullable=True,
    )

    cargo: Mapped[str | None] = mapped_column(
        String,
        nullable=True,
    )

    departamento_area: Mapped[str | None] = mapped_column(
        String,
        nullable=True,
    )

    password_hash: Mapped[str] = mapped_column(
        String,
        nullable=False,
    )

    rol_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("roles.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    token_version: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=1,
        server_default="1",
    )

    intentos_fallidos: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
        server_default="0",
    )

    bloqueado_hasta: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    # TRUE mientras el usuario tenga una contraseña temporal: hasta que la
    # cambie, solo puede acceder al cambio de contraseña y cerrar sesión.
    debe_cambiar_password: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default=false(),
    )

    # Una preferencia de la propia persona, como el idioma de un programa: no la auditoría ni
    # la fecha de modificación, que son de los datos que administra el Administrador.
    preferencia_tema: Mapped[str] = mapped_column(
        String(10),
        nullable=False,
        default=ThemePreference.SISTEMA.value,
        server_default=ThemePreference.SISTEMA.value,
    )
    # Igual: si las vistas de un proyecto responden a los atajos de teclado (RN-201).
    atajos_teclado: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default=true()
    )

    activo: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default=true(),
    )

    fecha_creacion: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    usuario_creacion_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("usuarios.id", ondelete="RESTRICT"),
        nullable=True,
    )

    fecha_modificacion: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    usuario_modificacion_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("usuarios.id", ondelete="RESTRICT"),
        nullable=True,
    )

    fecha_desactivacion: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    usuario_desactivacion_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("usuarios.id", ondelete="RESTRICT"),
        nullable=True,
    )

    rol = relationship("Role")
    
    @property
    def is_active(self) -> bool:
        return self.activo

    def get_id(self) -> str:
        return f"{self.id}:{self.token_version}"
