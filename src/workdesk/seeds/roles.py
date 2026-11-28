from ..extensions import db
from ..models import Role
from .codes import insert_missing_by_code

INITIAL_ROLES = (
    {
        "codigo": "SOLICITANTE",
        "nombre": "Solicitante",
        "descripcion": "Usuario que registra y consulta solicitudes autorizadas.",
    },
    {
        "codigo": "TECNICO",
        "nombre": "Técnico",
        "descripcion": "Usuario encargado de la atención operativa de tickets.",
    },
    {
        "codigo": "SUPERVISOR",
        "nombre": "Supervisor",
        "descripcion": "Usuario responsable de supervisión y gestión operativa.",
    },
    {
        "codigo": "ADMINISTRADOR",
        "nombre": "Administrador",
        "descripcion": "Usuario con acceso a la administración del sistema.",
    },
)


def seed_roles() -> int:
    created = insert_missing_by_code(Role, INITIAL_ROLES)

    db.session.commit()

    return created