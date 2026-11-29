"""replace state and priority colors with tones

El color de los estados y las prioridades pasa de un hexadecimal a un tono de una paleta
cerrada (RF-118; docs/11, 27.2 y 28): `estados.color` y `prioridades.color` se reemplazan
por `tono`, obligatorio y limitado a la paleta. Un estado no puede compartir tono con otro.

El hexadecimal nunca se usó para pintar: cada insignia elegía su color por el código. Por
eso cada fila recibe el tono que corresponde a su código, que es el que ya se veía, salvo
«Nuevo», que pasa de gris a azul grisáceo para no confundirse con «Cerrado» (decisión de
la fase). El mapa está copiado aquí a propósito: una migración debe dar siempre el mismo
resultado, aunque el código de la aplicación cambie después.

Revision ID: b6f2c8d41e57
Revises: a3d7e91c4b20
Create Date: 2026-11-29 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'b6f2c8d41e57'
down_revision = 'a3d7e91c4b20'
branch_labels = None
depends_on = None

TONES = ('gray', 'slate', 'blue', 'purple', 'amber', 'orange', 'green', 'red')
TONE_CHECK = "tono IN (" + ", ".join(f"'{tone}'" for tone in TONES) + ")"

STATE_TONES = {
    'NUEVO': 'slate',
    'ASIGNADO': 'purple',
    'EN_PROGRESO': 'blue',
    'EN_ESPERA': 'amber',
    'RESUELTO': 'green',
    'CERRADO': 'gray',
}
PRIORITY_TONES = {'BAJA': 'gray', 'MEDIA': 'blue', 'ALTA': 'orange', 'CRITICA': 'red'}

# Para volver atrás: el hexadecimal que traían los datos iniciales.
TONE_HEX = {
    'gray': '#94A3B8',
    'slate': '#64748B',
    'blue': '#1D4ED8',
    'purple': '#7C3AED',
    'amber': '#F59E0B',
    'orange': '#EA580C',
    'green': '#16A34A',
    'red': '#EF4444',
}


def _case(column, mapping, default):
    """Un `CASE` de SQL que traduce cada valor de `column` con `mapping`."""
    branches = " ".join(f"WHEN '{key}' THEN '{value}'" for key, value in mapping.items())

    return f"CASE {column} {branches} ELSE {default} END"


def upgrade():
    for table in ('estados', 'prioridades'):
        with op.batch_alter_table(table, schema=None) as batch_op:
            batch_op.add_column(sa.Column('tono', sa.String(), nullable=True))

    # Un estado que no sea de los seis no tendría tono y la migración se detendría al
    # exigirlo: es lo correcto, porque esos seis son los únicos que existen (RN-164).
    op.execute(f"UPDATE estados SET tono = {_case('codigo', STATE_TONES, 'NULL')}")
    op.execute(f"UPDATE prioridades SET tono = {_case('codigo', PRIORITY_TONES, repr('gray'))}")

    with op.batch_alter_table('estados', schema=None) as batch_op:
        batch_op.alter_column('tono', existing_type=sa.String(), nullable=False)
        batch_op.create_check_constraint('ck_estados_tono', TONE_CHECK)
        batch_op.create_index('uq_estados_tono', ['tono'], unique=True)
        batch_op.drop_column('color')

    with op.batch_alter_table('prioridades', schema=None) as batch_op:
        batch_op.alter_column('tono', existing_type=sa.String(), nullable=False)
        batch_op.create_check_constraint('ck_prioridades_tono', TONE_CHECK)
        batch_op.drop_column('color')


def downgrade():
    for table in ('estados', 'prioridades'):
        with op.batch_alter_table(table, schema=None) as batch_op:
            batch_op.add_column(sa.Column('color', sa.String(), nullable=True))

        op.execute(f"UPDATE {table} SET color = {_case('tono', TONE_HEX, 'NULL')}")

    with op.batch_alter_table('estados', schema=None) as batch_op:
        batch_op.drop_index('uq_estados_tono')
        batch_op.drop_constraint('ck_estados_tono', type_='check')
        batch_op.drop_column('tono')

    with op.batch_alter_table('prioridades', schema=None) as batch_op:
        batch_op.drop_constraint('ck_prioridades_tono', type_='check')
        batch_op.drop_column('tono')
