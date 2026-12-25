"""create ticket assets table

El vínculo entre tickets y activos (`v1.2.0`, entrega 3; EVO-18): N:M, un mismo par una sola
vez.

Revision ID: f3c9a1d6b820
Revises: e5b1f7a2c903
Create Date: 2026-12-25 14:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'f3c9a1d6b820'
down_revision = 'e5b1f7a2c903'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'tickets_activos',
        sa.Column('id', sa.BigInteger(), sa.Identity(always=False), nullable=False),
        sa.Column('ticket_id', sa.BigInteger(), nullable=False),
        sa.Column('activo_id', sa.BigInteger(), nullable=False),
        sa.Column('usuario_creacion_id', sa.BigInteger(), nullable=False),
        sa.Column('fecha_creacion', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['ticket_id'], ['tickets.id'], ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['activo_id'], ['activos.id'], ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['usuario_creacion_id'], ['usuarios.id'], ondelete='RESTRICT'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('ticket_id', 'activo_id', name='uq_tickets_activos_par'),
    )
    op.create_index('ix_tickets_activos_activo_id', 'tickets_activos', ['activo_id'])


def downgrade():
    op.drop_table('tickets_activos')
