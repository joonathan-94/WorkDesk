"""create saved views and task search

La productividad de los proyectos (`v2.0.0`, entrega 7):

- `vistas_guardadas` (EVO-42): los filtros de una vista, con nombre, de una persona o compartidos
  con el proyecto.
- Las columnas de búsqueda de texto completo de `tareas` y `comentarios` (EVO-40), que calcula la
  base de datos. Agregarlas reescribe las dos tablas.
- `usuarios.atajos_teclado` (EVO-43): si la persona usa los atajos de teclado.

Revision ID: f4b1d7e93c58
Revises: e2a8c4f06b19
Create Date: 2026-12-25 23:55:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision = 'f4b1d7e93c58'
down_revision = 'e2a8c4f06b19'
branch_labels = None
depends_on = None


# Una copia de `search.indexed_text_sql` como era al escribir esta migración: si esa función
# cambia, esta debe seguir creando lo mismo.
def _indexed(column, weight):
    plain = f"translate(lower({column}), 'áàäâéèëêíìïîóòöôúùüûñ', 'aaaaeeeeiiiioooouuuun')"

    return (
        f"setweight(to_tsvector('spanish'::regconfig, {column}), '{weight}') || "
        f"setweight(to_tsvector('simple'::regconfig, {plain}), '{weight}')"
    )


def upgrade():
    op.create_table(
        'vistas_guardadas',
        sa.Column('id', sa.BigInteger(), sa.Identity(always=False), nullable=False),
        sa.Column('proyecto_id', sa.BigInteger(), nullable=False),
        sa.Column('usuario_id', sa.BigInteger(), nullable=False),
        sa.Column('compartida', sa.Boolean(), server_default=sa.text('false'), nullable=False),
        sa.Column('nombre', sa.String(length=60), nullable=False),
        sa.Column('vista', sa.String(length=10), nullable=False),
        sa.Column('parametros', postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column(
            'fecha_creacion',
            sa.DateTime(timezone=True),
            server_default=sa.text('now()'),
            nullable=False,
        ),
        sa.CheckConstraint("nombre ~ '\\S'", name='ck_vistas_guardadas_nombre_no_vacio'),
        sa.CheckConstraint(
            "vista IN ('lista', 'tablero', 'tabla')", name='ck_vistas_guardadas_vista'
        ),
        sa.CheckConstraint(
            "jsonb_typeof(parametros) = 'object'", name='ck_vistas_guardadas_parametros'
        ),
        sa.ForeignKeyConstraint(['proyecto_id'], ['proyectos.id'], ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['usuario_id'], ['usuarios.id'], ondelete='RESTRICT'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(
        'uq_vistas_guardadas_propia',
        'vistas_guardadas',
        ['proyecto_id', 'usuario_id', sa.literal_column('lower(nombre)')],
        unique=True,
        postgresql_where=sa.text('NOT compartida'),
    )
    op.create_index(
        'uq_vistas_guardadas_compartida',
        'vistas_guardadas',
        ['proyecto_id', sa.literal_column('lower(nombre)')],
        unique=True,
        postgresql_where=sa.text('compartida'),
    )

    op.add_column(
        'tareas',
        sa.Column(
            'vector_busqueda',
            postgresql.TSVECTOR(),
            sa.Computed(
                _indexed('titulo', 'A') + ' || ' + _indexed("coalesce(descripcion, '')", 'B'),
                persisted=True,
            ),
            nullable=False,
        ),
    )
    op.add_column(
        'comentarios',
        sa.Column(
            'vector_busqueda',
            postgresql.TSVECTOR(),
            sa.Computed(_indexed('contenido', 'C'), persisted=True),
            nullable=False,
        ),
    )
    op.create_index(
        'ix_comentarios_busqueda_tarea',
        'comentarios',
        ['vector_busqueda'],
        postgresql_using='gin',
        postgresql_where=sa.text('tarea_id IS NOT NULL'),
    )

    op.add_column(
        'usuarios',
        sa.Column('atajos_teclado', sa.Boolean(), server_default=sa.text('true'), nullable=False),
    )


def downgrade():
    op.drop_column('usuarios', 'atajos_teclado')
    op.drop_index('ix_comentarios_busqueda_tarea', table_name='comentarios')
    op.drop_column('comentarios', 'vector_busqueda')
    op.drop_column('tareas', 'vector_busqueda')
    op.drop_table('vistas_guardadas')
