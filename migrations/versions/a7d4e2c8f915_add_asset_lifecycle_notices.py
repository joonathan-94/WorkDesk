"""add asset lifecycle notices

Los avisos de vida útil y de garantía de los activos (`v1.2.0`, entrega 4; EVO-19): de qué
vencimiento se avisó ya, y a qué activo lleva una notificación.

Revision ID: a7d4e2c8f915
Revises: f3c9a1d6b820
Create Date: 2026-12-25 18:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'a7d4e2c8f915'
down_revision = 'f3c9a1d6b820'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column('activos', sa.Column('vida_util_avisada', sa.Date(), nullable=True))
    op.add_column('activos', sa.Column('garantia_avisada', sa.Date(), nullable=True))
    op.add_column('notificaciones', sa.Column('activo_id', sa.BigInteger(), nullable=True))
    op.create_foreign_key(
        'notificaciones_activo_id_fkey', 'notificaciones', 'activos', ['activo_id'], ['id'],
        ondelete='RESTRICT',
    )


def downgrade():
    op.drop_constraint('notificaciones_activo_id_fkey', 'notificaciones', type_='foreignkey')
    op.drop_column('notificaciones', 'activo_id')
    op.drop_column('activos', 'garantia_avisada')
    op.drop_column('activos', 'vida_util_avisada')
