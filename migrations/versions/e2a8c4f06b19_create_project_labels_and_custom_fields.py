"""create project labels and custom fields

Los datos propios de cada proyecto (`v2.0.0`, entrega 6; EVO-51): sus etiquetas y sus campos
personalizados, con un valor tipado por tarea y campo. Las claves foráneas compuestas garantizan
que una tarea solo use los de su proyecto, y una lista, sus propias opciones.

Revision ID: e2a8c4f06b19
Revises: d9f3b7c21a46
Create Date: 2026-12-25 23:30:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'e2a8c4f06b19'
down_revision = 'd9f3b7c21a46'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'etiquetas',
        sa.Column('id', sa.BigInteger(), sa.Identity(always=False), nullable=False),
        sa.Column('proyecto_id', sa.BigInteger(), nullable=False),
        sa.Column('nombre', sa.String(length=40), nullable=False),
        sa.Column('tono', sa.String(length=20), nullable=False),
        sa.Column('activo', sa.Boolean(), server_default=sa.text('true'), nullable=False),
        sa.CheckConstraint("nombre ~ '\\S'", name='ck_etiquetas_nombre_no_vacio'),
        sa.CheckConstraint(
            "tono IN ('gray', 'slate', 'blue', 'purple', 'amber', 'orange', 'green', 'red')",
            name='ck_etiquetas_tono',
        ),
        sa.ForeignKeyConstraint(['proyecto_id'], ['proyectos.id'], ondelete='RESTRICT'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('proyecto_id', 'id', name='uq_etiquetas_proyecto_id_id'),
    )
    op.create_index(
        'uq_etiquetas_nombre_lower',
        'etiquetas',
        ['proyecto_id', sa.text('lower(nombre)')],
        unique=True,
        postgresql_where=sa.text('activo'),
    )
    op.create_table(
        'tareas_etiquetas',
        sa.Column('tarea_id', sa.BigInteger(), autoincrement=False, nullable=False),
        sa.Column('etiqueta_id', sa.BigInteger(), autoincrement=False, nullable=False),
        sa.Column('proyecto_id', sa.BigInteger(), nullable=False),
        sa.ForeignKeyConstraint(
            ['proyecto_id', 'tarea_id'],
            ['tareas.proyecto_id', 'tareas.id'],
            name='fk_tareas_etiquetas_tarea_del_proyecto',
            ondelete='RESTRICT',
        ),
        sa.ForeignKeyConstraint(
            ['proyecto_id', 'etiqueta_id'],
            ['etiquetas.proyecto_id', 'etiquetas.id'],
            name='fk_tareas_etiquetas_etiqueta_del_proyecto',
            ondelete='RESTRICT',
        ),
        sa.PrimaryKeyConstraint('tarea_id', 'etiqueta_id'),
    )
    op.create_index('ix_tareas_etiquetas_etiqueta_id', 'tareas_etiquetas', ['etiqueta_id'])

    op.create_table(
        'campos_personalizados',
        sa.Column('id', sa.BigInteger(), sa.Identity(always=False), nullable=False),
        sa.Column('proyecto_id', sa.BigInteger(), nullable=False),
        sa.Column('nombre', sa.String(length=50), nullable=False),
        sa.Column('tipo', sa.String(length=20), nullable=False),
        sa.Column('orden', sa.Integer(), nullable=False),
        sa.Column('activo', sa.Boolean(), server_default=sa.text('true'), nullable=False),
        sa.CheckConstraint("nombre ~ '\\S'", name='ck_campos_personalizados_nombre_no_vacio'),
        sa.CheckConstraint(
            "tipo IN ('TEXTO', 'NUMERO', 'FECHA', 'LISTA', 'PERSONA', 'CASILLA', 'ENLACE')",
            name='ck_campos_personalizados_tipo',
        ),
        sa.ForeignKeyConstraint(['proyecto_id'], ['proyectos.id'], ondelete='RESTRICT'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint(
            'proyecto_id', 'id', name='uq_campos_personalizados_proyecto_id_id'
        ),
    )
    op.create_index(
        'uq_campos_personalizados_nombre_lower',
        'campos_personalizados',
        ['proyecto_id', sa.text('lower(nombre)')],
        unique=True,
        postgresql_where=sa.text('activo'),
    )
    op.create_table(
        'opciones_campo',
        sa.Column('id', sa.BigInteger(), sa.Identity(always=False), nullable=False),
        sa.Column('campo_id', sa.BigInteger(), nullable=False),
        sa.Column('nombre', sa.String(length=80), nullable=False),
        sa.Column('orden', sa.Integer(), nullable=False),
        sa.Column('activo', sa.Boolean(), server_default=sa.text('true'), nullable=False),
        sa.CheckConstraint("nombre ~ '\\S'", name='ck_opciones_campo_nombre_no_vacio'),
        sa.ForeignKeyConstraint(
            ['campo_id'], ['campos_personalizados.id'], ondelete='RESTRICT'
        ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('campo_id', 'id', name='uq_opciones_campo_campo_id_id'),
    )
    op.create_index(
        'uq_opciones_campo_nombre_lower',
        'opciones_campo',
        ['campo_id', sa.text('lower(nombre)')],
        unique=True,
        postgresql_where=sa.text('activo'),
    )
    op.create_table(
        'valores_campo',
        sa.Column('tarea_id', sa.BigInteger(), autoincrement=False, nullable=False),
        sa.Column('campo_id', sa.BigInteger(), autoincrement=False, nullable=False),
        sa.Column('proyecto_id', sa.BigInteger(), nullable=False),
        sa.Column('valor_texto', sa.String(length=500), nullable=True),
        sa.Column('valor_numero', sa.Numeric(precision=16, scale=4), nullable=True),
        sa.Column('valor_fecha', sa.Date(), nullable=True),
        sa.Column('valor_opcion_id', sa.BigInteger(), nullable=True),
        sa.Column('valor_usuario_id', sa.BigInteger(), nullable=True),
        sa.Column('valor_casilla', sa.Boolean(), nullable=True),
        sa.CheckConstraint(
            'num_nonnulls(valor_texto, valor_numero, valor_fecha, valor_opcion_id, '
            'valor_usuario_id, valor_casilla) = 1',
            name='ck_valores_campo_un_solo_valor',
        ),
        sa.CheckConstraint("valor_texto ~ '\\S'", name='ck_valores_campo_texto_no_vacio'),
        sa.CheckConstraint('valor_casilla', name='ck_valores_campo_casilla_marcada'),
        sa.ForeignKeyConstraint(
            ['proyecto_id', 'tarea_id'],
            ['tareas.proyecto_id', 'tareas.id'],
            name='fk_valores_campo_tarea_del_proyecto',
            ondelete='RESTRICT',
        ),
        sa.ForeignKeyConstraint(
            ['proyecto_id', 'campo_id'],
            ['campos_personalizados.proyecto_id', 'campos_personalizados.id'],
            name='fk_valores_campo_campo_del_proyecto',
            ondelete='RESTRICT',
        ),
        sa.ForeignKeyConstraint(
            ['campo_id', 'valor_opcion_id'],
            ['opciones_campo.campo_id', 'opciones_campo.id'],
            name='fk_valores_campo_opcion_del_campo',
            ondelete='RESTRICT',
        ),
        sa.ForeignKeyConstraint(['valor_usuario_id'], ['usuarios.id'], ondelete='RESTRICT'),
        sa.PrimaryKeyConstraint('tarea_id', 'campo_id'),
    )
    op.create_index('ix_valores_campo_campo_id', 'valores_campo', ['campo_id'])


def downgrade():
    op.drop_table('valores_campo')
    op.drop_table('opciones_campo')
    op.drop_table('campos_personalizados')
    op.drop_table('tareas_etiquetas')
    op.drop_table('etiquetas')
