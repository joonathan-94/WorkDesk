"""allow saving gantt views

El Gantt (`v2.1.0`, entrega 3; docs/06, RN-206) también se puede guardar como vista.

Revision ID: b7d2f5a9c381
Revises: a4c8e1f7b253
Create Date: 2026-12-26 18:00:00.000000

"""
from alembic import op


# revision identifiers, used by Alembic.
revision = 'b7d2f5a9c381'
down_revision = 'a4c8e1f7b253'
branch_labels = None
depends_on = None

NAME = 'ck_vistas_guardadas_vista'


def upgrade():
    op.drop_constraint(NAME, 'vistas_guardadas', type_='check')
    op.create_check_constraint(
        NAME, 'vistas_guardadas', "vista IN ('lista', 'tablero', 'tabla', 'gantt')"
    )


def downgrade():
    # La versión anterior no sabe abrirlas. Son una preferencia, no un dato del trabajo.
    op.execute("DELETE FROM vistas_guardadas WHERE vista = 'gantt'")
    op.drop_constraint(NAME, 'vistas_guardadas', type_='check')
    op.create_check_constraint(
        NAME, 'vistas_guardadas', "vista IN ('lista', 'tablero', 'tabla')"
    )
