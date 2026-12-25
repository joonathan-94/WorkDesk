"""create projects tables

El núcleo de los proyectos (`v2.0.0`, entrega 2; EVO-22): sus tipos, los proyectos, quién
participa, los favoritos y los estados de tarea de cada proyecto. Alembic no detecta las
secuencias: la del número público se crea y se elimina a mano.

Revision ID: b8e2f4a91c36
Revises: a7d4e2c8f915
Create Date: 2026-12-25 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'b8e2f4a91c36'
down_revision = 'a7d4e2c8f915'
branch_labels = None
depends_on = None


def _user(name, *, nullable=True):
    return sa.Column(name, sa.BigInteger(), nullable=nullable)


def _fk(column, target='usuarios.id'):
    return sa.ForeignKeyConstraint([column], [target], ondelete='RESTRICT')


def upgrade():
    op.create_table(
        'tipos_proyecto',
        sa.Column('id', sa.BigInteger(), sa.Identity(always=False), nullable=False),
        sa.Column('codigo', sa.String(), nullable=True),
        sa.Column('nombre', sa.String(), nullable=False),
        sa.Column('descripcion', sa.Text(), nullable=True),
        sa.Column('orden', sa.Integer(), nullable=True),
        sa.Column('activo', sa.Boolean(), server_default=sa.text('true'), nullable=False),
        sa.Column('fecha_creacion', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        _user('usuario_creacion_id'),
        sa.Column('fecha_modificacion', sa.DateTime(timezone=True), nullable=True),
        _user('usuario_modificacion_id'),
        _fk('usuario_creacion_id'),
        _fk('usuario_modificacion_id'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('codigo'),
    )
    op.create_index(
        'uq_tipos_proyecto_nombre_lower', 'tipos_proyecto', [sa.text('lower(nombre)')], unique=True
    )

    op.execute(sa.schema.CreateSequence(sa.Sequence('proyectos_public_id_seq')))
    op.create_table(
        'proyectos',
        sa.Column('id', sa.BigInteger(), sa.Identity(always=False), nullable=False),
        sa.Column(
            'public_id',
            sa.BigInteger(),
            server_default=sa.text("nextval('proyectos_public_id_seq')"),
            nullable=False,
        ),
        sa.Column('nombre', sa.String(length=150), nullable=False),
        sa.Column('objetivo', sa.Text(), nullable=True),
        sa.Column('tipo_id', sa.BigInteger(), nullable=True),
        sa.Column('metodologia', sa.String(length=20), nullable=False),
        sa.Column('estado', sa.String(length=20), server_default='PLANIFICADO', nullable=False),
        sa.Column('visibilidad', sa.String(length=20), server_default='PRIVADO', nullable=False),
        sa.Column('prioridad_id', sa.BigInteger(), nullable=True),
        sa.Column('grupo_id', sa.BigInteger(), nullable=True),
        sa.Column('fecha_inicio', sa.Date(), nullable=True),
        sa.Column('fecha_fin', sa.Date(), nullable=True),
        sa.Column('fecha_inicio_real', sa.Date(), nullable=True),
        sa.Column('fecha_fin_real', sa.Date(), nullable=True),
        sa.Column('motivo_cancelacion', sa.Text(), nullable=True),
        sa.Column('fecha_archivado', sa.DateTime(timezone=True), nullable=True),
        _user('usuario_archivado_id'),
        sa.Column('fecha_creacion', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        _user('usuario_creacion_id', nullable=False),
        sa.Column('fecha_modificacion', sa.DateTime(timezone=True), nullable=True),
        _user('usuario_modificacion_id'),
        sa.Column('version', sa.Integer(), server_default='1', nullable=False),
        sa.CheckConstraint("nombre ~ '\\S'", name='ck_proyectos_nombre_no_vacio'),
        sa.CheckConstraint(
            "metodologia IN ('CLASICO', 'KANBAN', 'SCRUM', 'PERSONAL')",
            name='ck_proyectos_metodologia',
        ),
        sa.CheckConstraint(
            "estado IN ('PLANIFICADO', 'EN_CURSO', 'EN_PAUSA', 'COMPLETADO', 'CANCELADO')",
            name='ck_proyectos_estado',
        ),
        sa.CheckConstraint(
            "visibilidad IN ('PRIVADO', 'DE_EQUIPO')", name='ck_proyectos_visibilidad'
        ),
        sa.CheckConstraint(
            "(visibilidad = 'DE_EQUIPO') = (grupo_id IS NOT NULL)",
            name='ck_proyectos_grupo_solo_de_equipo',
        ),
        sa.CheckConstraint(
            'fecha_inicio IS NULL OR fecha_fin IS NULL OR fecha_fin >= fecha_inicio',
            name='ck_proyectos_fechas',
        ),
        sa.CheckConstraint(
            "(estado IN ('COMPLETADO', 'CANCELADO')) = (fecha_fin_real IS NOT NULL)",
            name='ck_proyectos_fin_real_coherente',
        ),
        sa.CheckConstraint(
            "(estado = 'CANCELADO') = (motivo_cancelacion IS NOT NULL)",
            name='ck_proyectos_motivo_cancelacion',
        ),
        sa.CheckConstraint(
            '(fecha_archivado IS NULL) = (usuario_archivado_id IS NULL)',
            name='ck_proyectos_archivado_coherente',
        ),
        sa.CheckConstraint('version >= 1', name='ck_proyectos_version_gte_1'),
        _fk('tipo_id', 'tipos_proyecto.id'),
        _fk('prioridad_id', 'prioridades.id'),
        _fk('grupo_id', 'grupos.id'),
        _fk('usuario_archivado_id'),
        _fk('usuario_creacion_id'),
        _fk('usuario_modificacion_id'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('public_id'),
    )
    op.create_index('ix_proyectos_grupo_id', 'proyectos', ['grupo_id'])
    op.create_index('ix_proyectos_tipo_id', 'proyectos', ['tipo_id'])
    op.create_index('ix_proyectos_estado', 'proyectos', ['estado'])

    op.create_table(
        'proyectos_miembros',
        sa.Column('id', sa.BigInteger(), sa.Identity(always=False), nullable=False),
        sa.Column('proyecto_id', sa.BigInteger(), nullable=False),
        _user('usuario_id', nullable=False),
        sa.Column('rol', sa.String(length=20), nullable=False),
        sa.Column('fecha_inicio', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('fecha_fin', sa.DateTime(timezone=True), nullable=True),
        _user('agregado_por_usuario_id', nullable=False),
        _user('retirado_por_usuario_id'),
        sa.CheckConstraint("rol IN ('RESPONSABLE', 'MIEMBRO')", name='ck_proyectos_miembros_rol'),
        sa.CheckConstraint(
            'fecha_fin IS NULL OR fecha_fin >= fecha_inicio',
            name='ck_proyectos_miembros_fin_posterior',
        ),
        _fk('proyecto_id', 'proyectos.id'),
        _fk('usuario_id'),
        _fk('agregado_por_usuario_id'),
        _fk('retirado_por_usuario_id'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(
        'uq_proyectos_miembros_vigente',
        'proyectos_miembros',
        ['proyecto_id', 'usuario_id'],
        unique=True,
        postgresql_where=sa.text('fecha_fin IS NULL'),
    )
    op.create_index('ix_proyectos_miembros_proyecto_id', 'proyectos_miembros', ['proyecto_id'])
    op.create_index(
        'ix_proyectos_miembros_usuario_vigente',
        'proyectos_miembros',
        ['usuario_id', 'proyecto_id'],
        postgresql_where=sa.text('fecha_fin IS NULL'),
    )

    op.create_table(
        'proyectos_favoritos',
        _user('usuario_id', nullable=False),
        sa.Column('proyecto_id', sa.BigInteger(), nullable=False),
        _fk('usuario_id'),
        _fk('proyecto_id', 'proyectos.id'),
        sa.PrimaryKeyConstraint('usuario_id', 'proyecto_id'),
    )
    op.create_index('ix_proyectos_favoritos_proyecto_id', 'proyectos_favoritos', ['proyecto_id'])

    op.create_table(
        'estados_tarea_proyecto',
        sa.Column('id', sa.BigInteger(), sa.Identity(always=False), nullable=False),
        sa.Column('proyecto_id', sa.BigInteger(), nullable=False),
        sa.Column('nombre', sa.String(length=50), nullable=False),
        sa.Column('categoria', sa.String(length=20), nullable=False),
        sa.Column('tono', sa.String(length=20), nullable=False),
        sa.Column('orden', sa.Integer(), nullable=False),
        sa.Column('limite_en_curso', sa.Integer(), nullable=True),
        sa.Column('activo', sa.Boolean(), server_default=sa.text('true'), nullable=False),
        sa.CheckConstraint("nombre ~ '\\S'", name='ck_estados_tarea_proyecto_nombre_no_vacio'),
        sa.CheckConstraint(
            "categoria IN ('SIN_EMPEZAR', 'POR_HACER', 'EN_CURSO', 'HECHA', 'CANCELADA')",
            name='ck_estados_tarea_proyecto_categoria',
        ),
        sa.CheckConstraint(
            "tono IN ('gray', 'slate', 'blue', 'purple', 'amber', 'orange', 'green', 'red')",
            name='ck_estados_tarea_proyecto_tono',
        ),
        sa.CheckConstraint(
            'limite_en_curso IS NULL OR limite_en_curso BETWEEN 1 AND 999',
            name='ck_estados_tarea_proyecto_limite',
        ),
        _fk('proyecto_id', 'proyectos.id'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(
        'uq_estados_tarea_proyecto_nombre_lower',
        'estados_tarea_proyecto',
        ['proyecto_id', sa.text('lower(nombre)')],
        unique=True,
        postgresql_where=sa.text('activo'),
    )
    op.create_index(
        'ix_estados_tarea_proyecto_proyecto_id', 'estados_tarea_proyecto', ['proyecto_id', 'orden']
    )


def downgrade():
    op.drop_table('estados_tarea_proyecto')
    op.drop_table('proyectos_favoritos')
    op.drop_table('proyectos_miembros')
    op.drop_table('proyectos')
    op.execute(sa.schema.DropSequence(sa.Sequence('proyectos_public_id_seq')))
    op.drop_table('tipos_proyecto')
