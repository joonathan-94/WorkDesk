"""create ticket tasks and task links

Las tareas de un ticket (`v2.0.0`, entrega 5; EVO-10) usan la misma tabla que las de un proyecto:
cada fila es de uno de los dos. Y los vínculos de una tarea de proyecto con tickets y con activos
(EVO-24).

Revision ID: d9f3b7c21a46
Revises: c4a7d9e15b62
Create Date: 2026-12-25 21:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'd9f3b7c21a46'
down_revision = 'c4a7d9e15b62'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column('tareas', sa.Column('ticket_id', sa.BigInteger(), nullable=True))
    op.add_column(
        'tareas',
        sa.Column('hecha', sa.Boolean(), server_default=sa.text('false'), nullable=False),
    )
    op.add_column(
        'tareas',
        sa.Column('activo', sa.Boolean(), server_default=sa.text('true'), nullable=False),
    )
    op.alter_column('tareas', 'proyecto_id', existing_type=sa.BigInteger(), nullable=True)
    op.alter_column('tareas', 'estado_id', existing_type=sa.BigInteger(), nullable=True)
    op.create_foreign_key(
        'tareas_ticket_id_fkey', 'tareas', 'tickets', ['ticket_id'], ['id'], ondelete='RESTRICT'
    )
    op.create_check_constraint(
        'ck_tareas_un_solo_contenedor',
        'tareas',
        'num_nonnulls(proyecto_id, ticket_id) = 1 '
        'AND (proyecto_id IS NULL) = (estado_id IS NULL)',
    )
    op.create_check_constraint(
        'ck_tareas_de_proyecto', 'tareas', 'ticket_id IS NOT NULL OR (activo AND NOT hecha)'
    )
    op.create_check_constraint(
        'ck_tareas_de_ticket',
        'tareas',
        'ticket_id IS NULL OR (nivel = 1 AND avance = 0 AND num_nonnulls(descripcion, '
        'tipo_id, prioridad_id, fecha_inicio, estimacion, motivo_bloqueo) = 0)',
    )
    op.create_index(
        'ix_tareas_ticket',
        'tareas',
        ['ticket_id', 'posicion'],
        unique=False,
        postgresql_where=sa.text('ticket_id IS NOT NULL'),
    )

    _create_links('tareas_tickets', 'ticket_id', 'tickets.id')
    _create_links('tareas_activos', 'activo_id', 'activos.id')


def _create_links(table, column, target):
    current = sa.text('fecha_desvinculo IS NULL')
    now = sa.text('now()')
    op.create_table(
        table,
        sa.Column(column, sa.BigInteger(), nullable=False),
        sa.Column('id', sa.BigInteger(), sa.Identity(always=False), nullable=False),
        sa.Column('tarea_id', sa.BigInteger(), nullable=False),
        sa.Column('fecha_vinculo', sa.DateTime(timezone=True), server_default=now, nullable=False),
        sa.Column('fecha_desvinculo', sa.DateTime(timezone=True), nullable=True),
        sa.Column('vinculado_por_usuario_id', sa.BigInteger(), nullable=False),
        sa.Column('desvinculado_por_usuario_id', sa.BigInteger(), nullable=True),
        sa.CheckConstraint(
            'fecha_desvinculo IS NULL OR fecha_desvinculo >= fecha_vinculo',
            name=f'ck_{table}_fin_posterior',
        ),
        sa.CheckConstraint(
            '(fecha_desvinculo IS NULL) = (desvinculado_por_usuario_id IS NULL)',
            name=f'ck_{table}_fin_con_autor',
        ),
        sa.ForeignKeyConstraint([column], [target], ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['tarea_id'], ['tareas.id'], ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['vinculado_por_usuario_id'], ['usuarios.id'], ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(
            ['desvinculado_por_usuario_id'], ['usuarios.id'], ondelete='RESTRICT'
        ),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(
        f'uq_{table}_vigente', table, ['tarea_id', column], unique=True, postgresql_where=current
    )
    op.create_index(
        f'ix_{table}_{column}_vigente', table, [column], unique=False, postgresql_where=current
    )


def downgrade():
    # Volver atrás elimina las tareas de los tickets y todos los vínculos: las tablas anteriores no
    # pueden guardarlos. Lo que ya cuenta el historial de cada ticket se conserva.
    op.drop_table('tareas_activos')
    op.drop_table('tareas_tickets')

    of_tickets = 'IN (SELECT id FROM tareas WHERE ticket_id IS NOT NULL)'
    op.execute(f'UPDATE notificaciones SET tarea_id = NULL WHERE tarea_id {of_tickets}')
    op.execute(f'DELETE FROM tareas_responsables WHERE tarea_id {of_tickets}')
    op.execute('DELETE FROM tareas WHERE ticket_id IS NOT NULL')

    op.drop_index('ix_tareas_ticket', table_name='tareas')
    op.drop_constraint('ck_tareas_de_ticket', 'tareas', type_='check')
    op.drop_constraint('ck_tareas_de_proyecto', 'tareas', type_='check')
    op.drop_constraint('ck_tareas_un_solo_contenedor', 'tareas', type_='check')
    op.drop_constraint('tareas_ticket_id_fkey', 'tareas', type_='foreignkey')
    op.alter_column('tareas', 'estado_id', existing_type=sa.BigInteger(), nullable=False)
    op.alter_column('tareas', 'proyecto_id', existing_type=sa.BigInteger(), nullable=False)
    op.drop_column('tareas', 'activo')
    op.drop_column('tareas', 'hecha')
    op.drop_column('tareas', 'ticket_id')
