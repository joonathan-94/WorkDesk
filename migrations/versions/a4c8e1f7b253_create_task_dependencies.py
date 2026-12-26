"""create task dependencies

Las dependencias entre las tareas de un proyecto (`v2.1.0`, entrega 2; docs/06, RN-203).

Además, las fechas de una tarea con subtareas pasan a calcularse (RN-202): las que ya existen toman
las de sus subtareas, de adentro hacia afuera.

Revision ID: a4c8e1f7b253
Revises: f4b1d7e93c58
Create Date: 2026-12-26 11:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'a4c8e1f7b253'
down_revision = 'f4b1d7e93c58'
branch_labels = None
depends_on = None


def upgrade():
    current = sa.text('fecha_fin IS NULL')
    op.create_table(
        'tareas_dependencias',
        sa.Column('id', sa.BigInteger(), sa.Identity(always=False), nullable=False),
        sa.Column('proyecto_id', sa.BigInteger(), nullable=False),
        sa.Column('predecesora_id', sa.BigInteger(), nullable=False),
        sa.Column('sucesora_id', sa.BigInteger(), nullable=False),
        sa.Column('tipo', sa.String(length=2), nullable=False),
        sa.Column('dias_espera', sa.SmallInteger(), server_default='0', nullable=False),
        sa.Column(
            'fecha_inicio',
            sa.DateTime(timezone=True),
            server_default=sa.text('now()'),
            nullable=False,
        ),
        sa.Column('fecha_fin', sa.DateTime(timezone=True), nullable=True),
        sa.Column('agregada_por_usuario_id', sa.BigInteger(), nullable=False),
        sa.Column('quitada_por_usuario_id', sa.BigInteger(), nullable=True),
        sa.CheckConstraint(
            'predecesora_id <> sucesora_id', name='ck_tareas_dependencias_dos_tareas'
        ),
        sa.CheckConstraint(
            "tipo IN ('FI', 'II', 'FF', 'IF')", name='ck_tareas_dependencias_tipo'
        ),
        sa.CheckConstraint(
            'dias_espera BETWEEN -60 AND 365', name='ck_tareas_dependencias_dias_espera'
        ),
        sa.CheckConstraint(
            'fecha_fin IS NULL OR fecha_fin >= fecha_inicio',
            name='ck_tareas_dependencias_fin_posterior',
        ),
        sa.CheckConstraint(
            '(fecha_fin IS NULL) = (quitada_por_usuario_id IS NULL)',
            name='ck_tareas_dependencias_fin_con_autor',
        ),
        sa.ForeignKeyConstraint(['proyecto_id'], ['proyectos.id'], ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(
            ['proyecto_id', 'predecesora_id'],
            ['tareas.proyecto_id', 'tareas.id'],
            name='fk_tareas_dependencias_predecesora',
            ondelete='RESTRICT',
        ),
        sa.ForeignKeyConstraint(
            ['proyecto_id', 'sucesora_id'],
            ['tareas.proyecto_id', 'tareas.id'],
            name='fk_tareas_dependencias_sucesora',
            ondelete='RESTRICT',
        ),
        sa.ForeignKeyConstraint(['agregada_por_usuario_id'], ['usuarios.id'], ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['quitada_por_usuario_id'], ['usuarios.id'], ondelete='RESTRICT'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(
        'uq_tareas_dependencias_vigente',
        'tareas_dependencias',
        ['predecesora_id', 'sucesora_id'],
        unique=True,
        postgresql_where=current,
    )
    op.create_index(
        'ix_tareas_dependencias_sucesora_vigente',
        'tareas_dependencias',
        ['sucesora_id'],
        unique=False,
        postgresql_where=current,
    )
    op.create_index(
        'ix_tareas_dependencias_proyecto_vigente',
        'tareas_dependencias',
        ['proyecto_id'],
        unique=False,
        postgresql_where=current,
    )

    # Primero las del segundo nivel: las del primero dependen de ellas.
    for level in (2, 1):
        op.execute(
            f"""
            UPDATE tareas AS contenedora
            SET fecha_inicio = dentro.inicio, fecha_fin = dentro.fin
            FROM (
                SELECT t.tarea_padre_id,
                       CASE WHEN count(t.fecha_inicio) > 0
                            THEN least(min(t.fecha_inicio), min(t.fecha_fin)) END AS inicio,
                       CASE WHEN count(t.fecha_fin) > 0
                            THEN greatest(max(t.fecha_inicio), max(t.fecha_fin)) END AS fin
                FROM tareas AS t
                JOIN estados_tarea_proyecto AS e ON e.id = t.estado_id
                WHERE t.tarea_padre_id IS NOT NULL
                  AND e.categoria <> 'CANCELADA'
                  AND num_nonnulls(t.fecha_inicio, t.fecha_fin) > 0
                GROUP BY t.tarea_padre_id
            ) AS dentro
            WHERE dentro.tarea_padre_id = contenedora.id AND contenedora.nivel = {level}
            """
        )


def downgrade():
    # Las fechas calculadas se quedan: son válidas también en la versión anterior.
    op.drop_table('tareas_dependencias')
