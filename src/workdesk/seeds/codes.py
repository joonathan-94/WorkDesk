"""Cargar registros identificados por su `codigo` sin repetir los que ya existen."""

from ..extensions import db


def insert_missing_by_code(model, rows) -> int:
    """Añade a la sesión los registros de `rows` cuyo `codigo` aún no existe y devuelve
    cuántos añadió. Un registro existente no se toca (lo que el Administrador cambió se
    respeta).

    Una sola consulta por catálogo: antes se buscaba cada código por separado, y como cada
    consulta vacía la sesión antes de ejecutarse, cada registro nuevo se insertaba también
    por separado (62 consultas para los roles y los catálogos; ahora se insertan en lote).
    """
    codes = [row["codigo"] for row in rows]
    existing = set(db.session.scalars(db.select(model.codigo).where(model.codigo.in_(codes))))
    new = [model(**row) for row in rows if row["codigo"] not in existing]

    db.session.add_all(new)

    return len(new)
