"""add theme preference to users

El tema que elige cada persona (`v1.1.0`, entrega 6): «Según el sistema», «Claro» u «Oscuro».
Quien ya existía queda con «Según el sistema», el valor por defecto: con el equipo en claro,
WorkDesk se sigue viendo como siempre.

Revision ID: d2a7c5e9f418
Revises: b6f2c8d41e57
Create Date: 2026-12-07 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'd2a7c5e9f418'
down_revision = 'b6f2c8d41e57'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        'usuarios',
        sa.Column(
            'preferencia_tema',
            sa.String(length=10),
            server_default='SISTEMA',
            nullable=False,
        ),
    )
    op.create_check_constraint(
        'ck_usuarios_preferencia_tema',
        'usuarios',
        "preferencia_tema IN ('SISTEMA', 'CLARO', 'OSCURO')",
    )


def downgrade():
    op.drop_constraint('ck_usuarios_preferencia_tema', 'usuarios', type_='check')
    op.drop_column('usuarios', 'preferencia_tema')
