"""add fixed dates to tasks

`tareas.fecha_fija` (`v2.1.0`, entrega 4; docs/06, RN-204): la programación no mueve esas tareas.
Las que ya existen quedan sin fijar.

Revision ID: c5e9a2d7f418
Revises: b7d2f5a9c381
Create Date: 2026-12-26 20:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'c5e9a2d7f418'
down_revision = 'b7d2f5a9c381'
branch_labels = None
depends_on = None

NAME = 'ck_tareas_fecha_fija_de_proyecto'


def upgrade():
    op.add_column(
        'tareas',
        sa.Column('fecha_fija', sa.Boolean(), server_default=sa.false(), nullable=False),
    )
    op.create_check_constraint(NAME, 'tareas', 'ticket_id IS NULL OR NOT fecha_fija')


def downgrade():
    op.drop_constraint(NAME, 'tareas', type_='check')
    op.drop_column('tareas', 'fecha_fija')
