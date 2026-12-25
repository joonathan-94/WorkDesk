from datetime import date, datetime
from enum import StrEnum

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Identity,
    Index,
    Integer,
    Sequence,
    String,
    Text,
    UniqueConstraint,
    func,
    text,
    true,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..extensions import db
from ._modification import ModificationMixin
from .tone import TONE_CHECK

MAX_PROJECT_NAME_LENGTH = 150
MAX_PROJECT_GOAL_LENGTH = 2000
MAX_TASK_STATE_NAME_LENGTH = 50
MAX_WORK_LIMIT = 999

# El número que se muestra (`P-12`): propio y sin reutilizar, también si se elimina el proyecto.
PROJECT_NUMBER_SEQUENCE = Sequence("proyectos_public_id_seq", metadata=db.metadata)


class ProjectMethod(StrEnum):
    """Cómo se trabaja: decide los estados de partida (docs/06, RN-190)."""

    CLASICO = "CLASICO"
    KANBAN = "KANBAN"
    SCRUM = "SCRUM"
    PERSONAL = "PERSONAL"


PROJECT_METHOD_LABELS = {
    ProjectMethod.CLASICO: "Clásico",
    ProjectMethod.KANBAN: "Kanban",
    ProjectMethod.SCRUM: "Scrum",
    ProjectMethod.PERSONAL: "Personal",
}


class ProjectState(StrEnum):
    PLANIFICADO = "PLANIFICADO"
    EN_CURSO = "EN_CURSO"
    EN_PAUSA = "EN_PAUSA"
    COMPLETADO = "COMPLETADO"
    CANCELADO = "CANCELADO"


PROJECT_STATE_LABELS = {
    ProjectState.PLANIFICADO: "Planificado",
    ProjectState.EN_CURSO: "En curso",
    ProjectState.EN_PAUSA: "En pausa",
    ProjectState.COMPLETADO: "Completado",
    ProjectState.CANCELADO: "Cancelado",
}

PROJECT_STATE_TONES = {
    ProjectState.PLANIFICADO: "slate",
    ProjectState.EN_CURSO: "blue",
    ProjectState.EN_PAUSA: "amber",
    ProjectState.COMPLETADO: "green",
    ProjectState.CANCELADO: "gray",
}

FINISHED_PROJECT_STATES = (ProjectState.COMPLETADO, ProjectState.CANCELADO)


class ProjectVisibility(StrEnum):
    PRIVADO = "PRIVADO"
    DE_EQUIPO = "DE_EQUIPO"


PROJECT_VISIBILITY_LABELS = {
    ProjectVisibility.PRIVADO: "Privado",
    ProjectVisibility.DE_EQUIPO: "De equipo",
}


class ProjectRole(StrEnum):
    """El papel de una persona en un proyecto. No amplía el rol de su cuenta."""

    RESPONSABLE = "RESPONSABLE"
    MIEMBRO = "MIEMBRO"


PROJECT_ROLE_LABELS = {
    ProjectRole.RESPONSABLE: "Responsable",
    ProjectRole.MIEMBRO: "Miembro",
}


class TaskCategory(StrEnum):
    """Las cinco categorías fijas de los estados de una tarea (docs/06, RN-193).

    Cada proyecto pone nombre a sus estados; el avance y los avisos leen la categoría.
    """

    SIN_EMPEZAR = "SIN_EMPEZAR"
    POR_HACER = "POR_HACER"
    EN_CURSO = "EN_CURSO"
    HECHA = "HECHA"
    CANCELADA = "CANCELADA"


TASK_CATEGORY_LABELS = {
    TaskCategory.SIN_EMPEZAR: "Sin empezar",
    TaskCategory.POR_HACER: "Por hacer",
    TaskCategory.EN_CURSO: "En curso",
    TaskCategory.HECHA: "Hecha",
    TaskCategory.CANCELADA: "Cancelada",
}


def _in(column: str, codes: type[StrEnum]) -> str:
    return f"{column} IN (" + ", ".join(f"'{code.value}'" for code in codes) + ")"


class Proyecto(ModificationMixin, db.Model):
    """Un trabajo planificado (docs/09, 13 ter; docs/06, RN-190).

    Archivar es aparte del estado (`fecha_archivado`). `version` detecta que otra persona lo
    cambió mientras se editaba.
    """

    __tablename__ = "proyectos"
    __table_args__ = (
        CheckConstraint("nombre ~ '\\S'", name="ck_proyectos_nombre_no_vacio"),
        CheckConstraint(_in("metodologia", ProjectMethod), name="ck_proyectos_metodologia"),
        CheckConstraint(_in("estado", ProjectState), name="ck_proyectos_estado"),
        CheckConstraint(_in("visibilidad", ProjectVisibility), name="ck_proyectos_visibilidad"),
        # El grupo es quien, además de los miembros, ve un proyecto de equipo.
        CheckConstraint(
            "(visibilidad = 'DE_EQUIPO') = (grupo_id IS NOT NULL)",
            name="ck_proyectos_grupo_solo_de_equipo",
        ),
        CheckConstraint(
            "fecha_inicio IS NULL OR fecha_fin IS NULL OR fecha_fin >= fecha_inicio",
            name="ck_proyectos_fechas",
        ),
        # Un proyecto terminado sabe cuándo, y uno cancelado, además, por qué.
        CheckConstraint(
            "(estado IN ('COMPLETADO', 'CANCELADO')) = (fecha_fin_real IS NOT NULL)",
            name="ck_proyectos_fin_real_coherente",
        ),
        CheckConstraint(
            "(estado = 'CANCELADO') = (motivo_cancelacion IS NOT NULL)",
            name="ck_proyectos_motivo_cancelacion",
        ),
        CheckConstraint(
            "(fecha_archivado IS NULL) = (usuario_archivado_id IS NULL)",
            name="ck_proyectos_archivado_coherente",
        ),
        CheckConstraint("version >= 1", name="ck_proyectos_version_gte_1"),
        Index("ix_proyectos_grupo_id", "grupo_id"),
        Index("ix_proyectos_tipo_id", "tipo_id"),
        Index("ix_proyectos_estado", "estado"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    public_id: Mapped[int] = mapped_column(
        BigInteger,
        nullable=False,
        unique=True,
        server_default=text("nextval('proyectos_public_id_seq')"),
    )

    nombre: Mapped[str] = mapped_column(String(MAX_PROJECT_NAME_LENGTH), nullable=False)
    objetivo: Mapped[str | None] = mapped_column(Text, nullable=True)
    tipo_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("tipos_proyecto.id", ondelete="RESTRICT"), nullable=True
    )
    metodologia: Mapped[str] = mapped_column(String(20), nullable=False)
    estado: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default=ProjectState.PLANIFICADO.value,
        server_default=ProjectState.PLANIFICADO.value,
    )
    visibilidad: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default=ProjectVisibility.PRIVADO.value,
        server_default=ProjectVisibility.PRIVADO.value,
    )
    prioridad_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("prioridades.id", ondelete="RESTRICT"), nullable=True
    )
    grupo_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("grupos.id", ondelete="RESTRICT"), nullable=True
    )

    fecha_inicio: Mapped[date | None] = mapped_column(Date, nullable=True)
    fecha_fin: Mapped[date | None] = mapped_column(Date, nullable=True)
    # Las pone el sistema al empezar y al terminar.
    fecha_inicio_real: Mapped[date | None] = mapped_column(Date, nullable=True)
    fecha_fin_real: Mapped[date | None] = mapped_column(Date, nullable=True)
    motivo_cancelacion: Mapped[str | None] = mapped_column(Text, nullable=True)

    fecha_archivado: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    usuario_archivado_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("usuarios.id", ondelete="RESTRICT"), nullable=True
    )

    fecha_creacion: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    usuario_creacion_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("usuarios.id", ondelete="RESTRICT"), nullable=False
    )
    fecha_modificacion: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    usuario_modificacion_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("usuarios.id", ondelete="RESTRICT"), nullable=True
    )
    version: Mapped[int] = mapped_column(Integer, nullable=False, default=1, server_default="1")

    tipo = relationship("TipoProyecto")
    prioridad = relationship("Prioridad")
    grupo = relationship("Grupo")
    # Solo los que participan ahora. La historia de quién participó queda en la tabla.
    miembros_vigentes = relationship(
        "ProyectoMiembro",
        primaryjoin="and_(Proyecto.id == ProyectoMiembro.proyecto_id, "
        "ProyectoMiembro.fecha_fin.is_(None))",
        order_by="ProyectoMiembro.rol.desc(), ProyectoMiembro.id",
        viewonly=True,
    )
    estados_tarea = relationship(
        "EstadoTareaProyecto",
        order_by="EstadoTareaProyecto.orden, EstadoTareaProyecto.id",
        viewonly=True,
    )
    etiquetas = relationship("Etiqueta", order_by="func.lower(Etiqueta.nombre)", viewonly=True)
    campos = relationship(
        "CampoPersonalizado",
        order_by="CampoPersonalizado.orden, CampoPersonalizado.id",
        viewonly=True,
    )

    @property
    def codigo(self) -> str:
        return f"P-{self.public_id}"

    @property
    def estado_nombre(self) -> str:
        return PROJECT_STATE_LABELS[ProjectState(self.estado)]

    @property
    def estado_tono(self) -> str:
        return PROJECT_STATE_TONES[ProjectState(self.estado)]

    @property
    def metodologia_nombre(self) -> str:
        return PROJECT_METHOD_LABELS[ProjectMethod(self.metodologia)]

    @property
    def visibilidad_nombre(self) -> str:
        return PROJECT_VISIBILITY_LABELS[ProjectVisibility(self.visibilidad)]

    @property
    def unidad_estimacion(self) -> str:
        """En Scrum las tareas se estiman en puntos; en los demás, en horas."""
        return "puntos" if self.metodologia == ProjectMethod.SCRUM else "horas"

    @property
    def es_de_equipo(self) -> bool:
        return self.visibilidad == ProjectVisibility.DE_EQUIPO

    @property
    def terminado(self) -> bool:
        return self.estado in FINISHED_PROJECT_STATES

    @property
    def archivado(self) -> bool:
        return self.fecha_archivado is not None

    @property
    def sin_responsable_activo(self) -> bool:
        """Todas las cuentas de sus Responsables se desactivaron: lo atiende un Administrador."""
        return not any(m.es_responsable and m.usuario.activo for m in self.miembros_vigentes)

    @property
    def solo_lectura(self) -> bool:
        """Completado, cancelado o archivado: hay que reabrirlo para cambiarlo (RN-190)."""
        return self.terminado or self.archivado


class ProyectoMiembro(db.Model):
    """Quién participa en un proyecto, con qué papel y desde cuándo hasta cuándo (RN-191).

    Cambiar el papel cierra la participación y abre otra: así se sabe quién fue Responsable y
    cuándo.
    """

    __tablename__ = "proyectos_miembros"
    __table_args__ = (
        CheckConstraint(_in("rol", ProjectRole), name="ck_proyectos_miembros_rol"),
        CheckConstraint(
            "fecha_fin IS NULL OR fecha_fin >= fecha_inicio",
            name="ck_proyectos_miembros_fin_posterior",
        ),
        Index(
            "uq_proyectos_miembros_vigente",
            "proyecto_id",
            "usuario_id",
            unique=True,
            postgresql_where=text("fecha_fin IS NULL"),
        ),
        Index("ix_proyectos_miembros_proyecto_id", "proyecto_id"),
        # Los proyectos de una persona: decide qué ve en cada consulta.
        Index(
            "ix_proyectos_miembros_usuario_vigente",
            "usuario_id",
            "proyecto_id",
            postgresql_where=text("fecha_fin IS NULL"),
        ),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    proyecto_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("proyectos.id", ondelete="RESTRICT"), nullable=False
    )
    usuario_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("usuarios.id", ondelete="RESTRICT"), nullable=False
    )
    rol: Mapped[str] = mapped_column(String(20), nullable=False)
    fecha_inicio: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    fecha_fin: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    agregado_por_usuario_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("usuarios.id", ondelete="RESTRICT"), nullable=False
    )
    retirado_por_usuario_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("usuarios.id", ondelete="RESTRICT"), nullable=True
    )

    proyecto = relationship("Proyecto")
    usuario = relationship("User", foreign_keys=[usuario_id])

    @property
    def rol_nombre(self) -> str:
        return PROJECT_ROLE_LABELS[ProjectRole(self.rol)]

    @property
    def es_responsable(self) -> bool:
        return self.rol == ProjectRole.RESPONSABLE


class ProyectoFavorito(db.Model):
    """Los proyectos que cada persona marcó con una estrella: una preferencia, sin historia."""

    __tablename__ = "proyectos_favoritos"

    usuario_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("usuarios.id", ondelete="RESTRICT"), primary_key=True
    )
    proyecto_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("proyectos.id", ondelete="RESTRICT"), primary_key=True, index=True
    )


class EstadoTareaProyecto(db.Model):
    """Un estado de las tareas de un proyecto (RN-193). Se desactiva, no se borra."""

    __tablename__ = "estados_tarea_proyecto"
    __table_args__ = (
        CheckConstraint("nombre ~ '\\S'", name="ck_estados_tarea_proyecto_nombre_no_vacio"),
        CheckConstraint(_in("categoria", TaskCategory), name="ck_estados_tarea_proyecto_categoria"),
        CheckConstraint(TONE_CHECK, name="ck_estados_tarea_proyecto_tono"),
        CheckConstraint(
            f"limite_en_curso IS NULL OR limite_en_curso BETWEEN 1 AND {MAX_WORK_LIMIT}",
            name="ck_estados_tarea_proyecto_limite",
        ),
        # Dos estados en uso con el mismo nombre serían indistinguibles; uno desactivado no estorba.
        Index(
            "uq_estados_tarea_proyecto_nombre_lower",
            "proyecto_id",
            text("lower(nombre)"),
            unique=True,
            postgresql_where=text("activo"),
        ),
        Index("ix_estados_tarea_proyecto_proyecto_id", "proyecto_id", "orden"),
        # Para que una tarea solo pueda tener un estado de su propio proyecto.
        UniqueConstraint("proyecto_id", "id", name="uq_estados_tarea_proyecto_id_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    proyecto_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("proyectos.id", ondelete="RESTRICT"), nullable=False
    )
    nombre: Mapped[str] = mapped_column(String(MAX_TASK_STATE_NAME_LENGTH), nullable=False)
    categoria: Mapped[str] = mapped_column(String(20), nullable=False)
    tono: Mapped[str] = mapped_column(String(20), nullable=False)
    orden: Mapped[int] = mapped_column(Integer, nullable=False)
    limite_en_curso: Mapped[int | None] = mapped_column(Integer, nullable=True)
    activo: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default=true()
    )

    @property
    def categoria_nombre(self) -> str:
        return TASK_CATEGORY_LABELS[TaskCategory(self.categoria)]
