"""create assets tables

Los activos tecnológicos y sus asignaciones (`v1.2.0`, entrega 1; EVO-17). Una persona como
máximo por activo a la vez (índice único parcial); un código y un número de serie identifican
un solo equipo, sin distinguir mayúsculas.

Revision ID: e5b1f7a2c903
Revises: d2a7c5e9f418
Create Date: 2026-12-25 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'e5b1f7a2c903'
down_revision = 'd2a7c5e9f418'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'activos',
        sa.Column('id', sa.BigInteger(), sa.Identity(always=False), nullable=False),
        sa.Column('codigo', sa.String(length=50), nullable=False),
        sa.Column('tipo', sa.String(length=20), nullable=False),
        sa.Column('estado', sa.String(length=20), server_default='OPERATIVO', nullable=False),
        sa.Column('marca', sa.String(length=100), nullable=True),
        sa.Column('modelo', sa.String(length=100), nullable=True),
        sa.Column('numero_serie', sa.String(length=100), nullable=True),
        sa.Column('sistema_operativo', sa.String(length=100), nullable=True),
        sa.Column('procesador', sa.String(length=100), nullable=True),
        sa.Column('memoria', sa.String(length=50), nullable=True),
        sa.Column('direccion_ip', sa.String(length=45), nullable=True),
        sa.Column('ubicacion_id', sa.BigInteger(), nullable=True),
        sa.Column('fecha_entrega', sa.Date(), nullable=True),
        sa.Column('vida_util_meses', sa.Integer(), nullable=True),
        sa.Column('fecha_fin_garantia', sa.Date(), nullable=True),
        sa.Column('observaciones', sa.Text(), nullable=True),
        sa.Column('version', sa.Integer(), server_default='1', nullable=False),
        sa.Column('fecha_baja', sa.DateTime(timezone=True), nullable=True),
        sa.Column('usuario_baja_id', sa.BigInteger(), nullable=True),
        sa.Column('activo', sa.Boolean(), server_default=sa.text('true'), nullable=False),
        sa.Column('fecha_creacion', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('usuario_creacion_id', sa.BigInteger(), nullable=True),
        sa.Column('fecha_modificacion', sa.DateTime(timezone=True), nullable=True),
        sa.Column('usuario_modificacion_id', sa.BigInteger(), nullable=True),
        sa.CheckConstraint(
            "tipo IN ('PORTATIL', 'ESCRITORIO', 'MONITOR', 'IMPRESORA', 'TELEFONO', 'TABLETA', "
            "'SERVIDOR', 'RED', 'PERIFERICO', 'OTRO')",
            name='ck_activos_tipo',
        ),
        sa.CheckConstraint(
            "estado IN ('OPERATIVO', 'EN_REPARACION', 'EXTRAVIADO')", name='ck_activos_estado'
        ),
        sa.CheckConstraint("codigo ~ '\\S'", name='ck_activos_codigo_no_vacio'),
        sa.CheckConstraint(
            'vida_util_meses IS NULL OR vida_util_meses > 0', name='ck_activos_vida_util_positiva'
        ),
        sa.CheckConstraint(
            'fecha_fin_garantia IS NULL OR fecha_entrega IS NULL '
            'OR fecha_fin_garantia >= fecha_entrega',
            name='ck_activos_garantia_posterior',
        ),
        sa.CheckConstraint('version >= 1', name='ck_activos_version_gte_1'),
        sa.ForeignKeyConstraint(['ubicacion_id'], ['ubicaciones.id'], ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['usuario_baja_id'], ['usuarios.id'], ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['usuario_creacion_id'], ['usuarios.id'], ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['usuario_modificacion_id'], ['usuarios.id'], ondelete='RESTRICT'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('uq_activos_codigo_lower', 'activos', [sa.text('lower(codigo)')], unique=True)
    op.create_index(
        'uq_activos_numero_serie_lower',
        'activos',
        [sa.text('lower(numero_serie)')],
        unique=True,
        postgresql_where=sa.text('numero_serie IS NOT NULL'),
    )
    op.create_index('ix_activos_ubicacion_id', 'activos', ['ubicacion_id'])

    op.create_table(
        'activos_asignaciones',
        sa.Column('id', sa.BigInteger(), sa.Identity(always=False), nullable=False),
        sa.Column('activo_id', sa.BigInteger(), nullable=False),
        sa.Column('usuario_id', sa.BigInteger(), nullable=False),
        sa.Column('fecha_inicio', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('fecha_fin', sa.DateTime(timezone=True), nullable=True),
        sa.Column('asignado_por_usuario_id', sa.BigInteger(), nullable=True),
        sa.Column('retirado_por_usuario_id', sa.BigInteger(), nullable=True),
        sa.Column('motivo_retiro', sa.Text(), nullable=True),
        sa.CheckConstraint(
            'fecha_fin IS NULL OR fecha_fin >= fecha_inicio',
            name='ck_activos_asignaciones_fin_posterior',
        ),
        sa.ForeignKeyConstraint(['activo_id'], ['activos.id'], ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['usuario_id'], ['usuarios.id'], ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['asignado_por_usuario_id'], ['usuarios.id'], ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['retirado_por_usuario_id'], ['usuarios.id'], ondelete='RESTRICT'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(
        'uq_activos_asignaciones_vigente',
        'activos_asignaciones',
        ['activo_id'],
        unique=True,
        postgresql_where=sa.text('fecha_fin IS NULL'),
    )
    op.create_index('ix_activos_asignaciones_activo_id', 'activos_asignaciones', ['activo_id'])
    op.create_index('ix_activos_asignaciones_usuario_id', 'activos_asignaciones', ['usuario_id'])


def downgrade():
    op.drop_table('activos_asignaciones')
    op.drop_table('activos')
