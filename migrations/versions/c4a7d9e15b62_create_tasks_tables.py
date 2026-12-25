"""create tasks tables

Las tareas de los proyectos (`v2.0.0`, entrega 3; EVO-23): sus tipos, las tareas, quién las
hace, su lista de verificación, quién las sigue y las menciones, y el historial de cada proyecto.
Los comentarios y los archivos dejan de ser solo de un ticket. Alembic no detecta las
secuencias: la del número público se crea y se elimina a mano.

Revision ID: c4a7d9e15b62
Revises: b8e2f4a91c36
Create Date: 2026-12-25 18:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision = 'c4a7d9e15b62'
down_revision = 'b8e2f4a91c36'
branch_labels = None
depends_on = None


def _id():
    return sa.Column('id', sa.BigInteger(), sa.Identity(always=False), nullable=False)


def _ref(name, *, nullable=False):
    return sa.Column(name, sa.BigInteger(), nullable=nullable)


def _now(name):
    return sa.Column(name, sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False)


def _fk(column, target='usuarios.id'):
    return sa.ForeignKeyConstraint([column], [target], ondelete='RESTRICT')


def upgrade():
    op.create_table(
        'tipos_tarea',
        _id(),
        sa.Column('codigo', sa.String(), nullable=True),
        sa.Column('nombre', sa.String(), nullable=False),
        sa.Column('descripcion', sa.Text(), nullable=True),
        sa.Column('icono', sa.String(length=40), nullable=False),
        sa.Column('tono', sa.String(length=20), nullable=False),
        sa.Column('orden', sa.Integer(), nullable=True),
        sa.Column('activo', sa.Boolean(), server_default=sa.text('true'), nullable=False),
        _now('fecha_creacion'),
        _ref('usuario_creacion_id', nullable=True),
        sa.Column('fecha_modificacion', sa.DateTime(timezone=True), nullable=True),
        _ref('usuario_modificacion_id', nullable=True),
        sa.CheckConstraint(
            "tono IN ('gray', 'slate', 'blue', 'purple', 'amber', 'orange', 'green', 'red')",
            name='ck_tipos_tarea_tono',
        ),
        _fk('usuario_creacion_id'),
        _fk('usuario_modificacion_id'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('codigo'),
    )
    op.create_index(
        'uq_tipos_tarea_nombre_lower', 'tipos_tarea', [sa.text('lower(nombre)')], unique=True
    )

    op.create_unique_constraint(
        'uq_estados_tarea_proyecto_id_id', 'estados_tarea_proyecto', ['proyecto_id', 'id']
    )

    op.execute(sa.schema.CreateSequence(sa.Sequence('tareas_public_id_seq')))
    op.create_table(
        'tareas',
        _id(),
        sa.Column(
            'public_id',
            sa.BigInteger(),
            server_default=sa.text("nextval('tareas_public_id_seq')"),
            nullable=False,
        ),
        _ref('proyecto_id'),
        _ref('tarea_padre_id', nullable=True),
        sa.Column('nivel', sa.SmallInteger(), server_default='1', nullable=False),
        sa.Column('posicion', sa.Integer(), nullable=False),
        sa.Column('titulo', sa.String(length=200), nullable=False),
        sa.Column('descripcion', sa.Text(), nullable=True),
        _ref('tipo_id', nullable=True),
        _ref('estado_id'),
        _ref('prioridad_id', nullable=True),
        sa.Column('fecha_inicio', sa.Date(), nullable=True),
        sa.Column('fecha_fin', sa.Date(), nullable=True),
        sa.Column('fecha_inicio_real', sa.Date(), nullable=True),
        sa.Column('fecha_fin_real', sa.Date(), nullable=True),
        sa.Column('estimacion', sa.Numeric(precision=8, scale=2), nullable=True),
        sa.Column('avance', sa.SmallInteger(), server_default='0', nullable=False),
        sa.Column('motivo_bloqueo', sa.String(length=500), nullable=True),
        sa.Column('proximidad_avisada', sa.Date(), nullable=True),
        sa.Column('vencimiento_avisado', sa.Date(), nullable=True),
        _now('fecha_creacion'),
        _ref('usuario_creacion_id'),
        sa.Column('fecha_modificacion', sa.DateTime(timezone=True), nullable=True),
        _ref('usuario_modificacion_id', nullable=True),
        sa.Column('version', sa.Integer(), server_default='1', nullable=False),
        sa.CheckConstraint("titulo ~ '\\S'", name='ck_tareas_titulo_no_vacio'),
        sa.CheckConstraint(
            'nivel BETWEEN 1 AND 3 AND (nivel = 1) = (tarea_padre_id IS NULL)',
            name='ck_tareas_nivel',
        ),
        sa.CheckConstraint('tarea_padre_id <> id', name='ck_tareas_no_es_su_padre'),
        sa.CheckConstraint(
            'fecha_inicio IS NULL OR fecha_fin IS NULL OR fecha_fin >= fecha_inicio',
            name='ck_tareas_fechas',
        ),
        sa.CheckConstraint('avance BETWEEN 0 AND 100', name='ck_tareas_avance'),
        sa.CheckConstraint('estimacion > 0', name='ck_tareas_estimacion'),
        sa.CheckConstraint("motivo_bloqueo ~ '\\S'", name='ck_tareas_motivo_bloqueo_no_vacio'),
        sa.CheckConstraint('version >= 1', name='ck_tareas_version_gte_1'),
        _fk('proyecto_id', 'proyectos.id'),
        _fk('tipo_id', 'tipos_tarea.id'),
        _fk('prioridad_id', 'prioridades.id'),
        _fk('usuario_creacion_id'),
        _fk('usuario_modificacion_id'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('public_id'),
        sa.UniqueConstraint('proyecto_id', 'id', name='uq_tareas_proyecto_id_id'),
        # El estado y la tarea que la contiene son siempre del mismo proyecto.
        sa.ForeignKeyConstraint(
            ['proyecto_id', 'estado_id'],
            ['estados_tarea_proyecto.proyecto_id', 'estados_tarea_proyecto.id'],
            name='fk_tareas_estado_del_proyecto',
            ondelete='RESTRICT',
        ),
        sa.ForeignKeyConstraint(
            ['proyecto_id', 'tarea_padre_id'],
            ['tareas.proyecto_id', 'tareas.id'],
            name='fk_tareas_padre_del_proyecto',
            ondelete='RESTRICT',
        ),
    )
    op.create_index('ix_tareas_estado', 'tareas', ['proyecto_id', 'estado_id', 'posicion'])
    op.create_index('ix_tareas_padre', 'tareas', ['proyecto_id', 'tarea_padre_id', 'posicion'])
    op.create_index('ix_tareas_tipo_id', 'tareas', ['tipo_id'])
    op.create_index(
        'ix_tareas_fecha_fin',
        'tareas',
        ['fecha_fin'],
        postgresql_where=sa.text('fecha_fin IS NOT NULL'),
    )

    op.create_table(
        'tareas_responsables',
        _id(),
        _ref('tarea_id'),
        _ref('usuario_id'),
        _now('fecha_asignacion'),
        sa.Column('fecha_desasignacion', sa.DateTime(timezone=True), nullable=True),
        _ref('asignado_por_usuario_id'),
        _ref('desasignado_por_usuario_id', nullable=True),
        sa.CheckConstraint(
            'fecha_desasignacion IS NULL OR fecha_desasignacion >= fecha_asignacion',
            name='ck_tareas_responsables_fin_posterior',
        ),
        _fk('tarea_id', 'tareas.id'),
        _fk('usuario_id'),
        _fk('asignado_por_usuario_id'),
        _fk('desasignado_por_usuario_id'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(
        'uq_tareas_responsables_vigente',
        'tareas_responsables',
        ['tarea_id', 'usuario_id'],
        unique=True,
        postgresql_where=sa.text('fecha_desasignacion IS NULL'),
    )
    op.create_index('ix_tareas_responsables_tarea_id', 'tareas_responsables', ['tarea_id'])
    op.create_index(
        'ix_tareas_responsables_usuario_vigente',
        'tareas_responsables',
        ['usuario_id', 'tarea_id'],
        postgresql_where=sa.text('fecha_desasignacion IS NULL'),
    )

    op.create_table(
        'tareas_verificacion',
        _id(),
        _ref('tarea_id'),
        sa.Column('texto', sa.String(length=200), nullable=False),
        sa.Column('hecho', sa.Boolean(), server_default=sa.text('false'), nullable=False),
        sa.Column('orden', sa.Integer(), nullable=False),
        sa.CheckConstraint("texto ~ '\\S'", name='ck_tareas_verificacion_texto_no_vacio'),
        _fk('tarea_id', 'tareas.id'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(
        'ix_tareas_verificacion_tarea_id', 'tareas_verificacion', ['tarea_id', 'orden']
    )

    op.create_table(
        'tareas_observadores',
        _ref('tarea_id'),
        _ref('usuario_id'),
        _fk('tarea_id', 'tareas.id'),
        _fk('usuario_id'),
        sa.PrimaryKeyConstraint('tarea_id', 'usuario_id'),
    )
    op.create_index('ix_tareas_observadores_usuario_id', 'tareas_observadores', ['usuario_id'])

    op.create_table(
        'menciones',
        _ref('comentario_id'),
        _ref('usuario_id'),
        _fk('comentario_id', 'comentarios.id'),
        _fk('usuario_id'),
        sa.PrimaryKeyConstraint('comentario_id', 'usuario_id'),
    )
    op.create_index('ix_menciones_usuario_id', 'menciones', ['usuario_id'])

    op.create_table(
        'historial_proyecto',
        _id(),
        _ref('proyecto_id'),
        _ref('tarea_id', nullable=True),
        _now('fecha_hora'),
        _ref('actor_usuario_id'),
        sa.Column('tipo_evento', sa.String(length=50), nullable=False),
        sa.Column('valor_anterior', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('valor_nuevo', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('contexto', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        _fk('proyecto_id', 'proyectos.id'),
        _fk('actor_usuario_id'),
        sa.ForeignKeyConstraint(
            ['proyecto_id', 'tarea_id'],
            ['tareas.proyecto_id', 'tareas.id'],
            name='fk_historial_proyecto_tarea_del_proyecto',
            ondelete='RESTRICT',
        ),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(
        'ix_historial_proyecto_proyecto_fecha',
        'historial_proyecto',
        ['proyecto_id', 'fecha_hora', 'id'],
    )
    op.create_index(
        'ix_historial_proyecto_tarea_fecha',
        'historial_proyecto',
        ['tarea_id', 'fecha_hora', 'id'],
        postgresql_where=sa.text('tarea_id IS NOT NULL'),
    )

    # Un comentario es de un ticket o de una tarea; un archivo, además, puede ser de un proyecto.
    # Lo que ya existe no cambia: todo es de un ticket.
    op.alter_column('comentarios', 'ticket_id', existing_type=sa.BigInteger(), nullable=True)
    op.add_column('comentarios', _ref('tarea_id', nullable=True))
    op.create_foreign_key(
        'comentarios_tarea_id_fkey', 'comentarios', 'tareas', ['tarea_id'], ['id'], ondelete='RESTRICT'
    )
    op.create_check_constraint(
        'ck_comentarios_un_solo_dueno', 'comentarios', 'num_nonnulls(ticket_id, tarea_id) = 1'
    )
    op.create_check_constraint(
        'ck_comentarios_tarea_interno', 'comentarios', "ticket_id IS NOT NULL OR tipo = 'INTERNO'"
    )
    op.create_index(
        'ix_comentarios_tarea_fecha',
        'comentarios',
        ['tarea_id', 'fecha_creacion'],
        postgresql_where=sa.text('tarea_id IS NOT NULL'),
    )

    op.alter_column('archivos', 'ticket_id', existing_type=sa.BigInteger(), nullable=True)

    for column, table, name in (
        ('tarea_id', 'tareas', 'tarea'),
        ('proyecto_id', 'proyectos', 'proyecto'),
    ):
        op.add_column('archivos', _ref(column, nullable=True))
        op.create_foreign_key(
            f'archivos_{column}_fkey', 'archivos', table, [column], ['id'], ondelete='RESTRICT'
        )
        op.create_index(
            f'ix_archivos_{name}_fecha',
            'archivos',
            [column, 'fecha_subida'],
            postgresql_where=sa.text(f'{column} IS NOT NULL'),
        )

    op.create_check_constraint(
        'ck_archivos_un_solo_dueno',
        'archivos',
        'num_nonnulls(ticket_id, tarea_id, proyecto_id) = 1',
    )

    op.add_column('notificaciones', _ref('tarea_id', nullable=True))
    op.create_foreign_key(
        'notificaciones_tarea_id_fkey',
        'notificaciones',
        'tareas',
        ['tarea_id'],
        ['id'],
        ondelete='RESTRICT',
    )


def downgrade():
    # Volver atrás elimina las tareas con todo lo suyo: las tablas anteriores no pueden guardar un
    # comentario o un archivo sin ticket.
    op.drop_column('notificaciones', 'tarea_id')
    op.drop_table('menciones')
    op.execute('DELETE FROM archivos WHERE ticket_id IS NULL')
    op.execute('DELETE FROM comentarios WHERE ticket_id IS NULL')

    op.drop_constraint('ck_archivos_un_solo_dueno', 'archivos', type_='check')
    op.drop_index('ix_archivos_proyecto_fecha', table_name='archivos')
    op.drop_index('ix_archivos_tarea_fecha', table_name='archivos')
    op.drop_column('archivos', 'proyecto_id')
    op.drop_column('archivos', 'tarea_id')
    op.alter_column('archivos', 'ticket_id', existing_type=sa.BigInteger(), nullable=False)

    op.drop_index('ix_comentarios_tarea_fecha', table_name='comentarios')
    op.drop_constraint('ck_comentarios_tarea_interno', 'comentarios', type_='check')
    op.drop_constraint('ck_comentarios_un_solo_dueno', 'comentarios', type_='check')
    op.drop_column('comentarios', 'tarea_id')
    op.alter_column('comentarios', 'ticket_id', existing_type=sa.BigInteger(), nullable=False)

    op.drop_table('historial_proyecto')
    op.drop_table('tareas_observadores')
    op.drop_table('tareas_verificacion')
    op.drop_table('tareas_responsables')
    op.drop_table('tareas')
    op.execute(sa.schema.DropSequence(sa.Sequence('tareas_public_id_seq')))
    op.drop_constraint(
        'uq_estados_tarea_proyecto_id_id', 'estados_tarea_proyecto', type_='unique'
    )
    op.drop_table('tipos_tarea')
