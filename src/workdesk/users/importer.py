"""Importar usuarios desde un CSV: qué columnas hay y cómo se crea una fila.

**Ninguna contraseña viaja en el archivo.** Cada cuenta recibe una temporal distinta, generada
aquí, que se muestra una sola vez al terminar y hay que cambiar en el primer ingreso, igual que
en un alta individual. Tampoco se crean Administradores: un archivo equivocado no debe poder
repartir ese rol, así que se da a mano, persona por persona.
"""

from werkzeug.datastructures import MultiDict

from .. import settings
from ..configuration import value_of
from ..extensions import db
from ..imports.reader import Column, ImportSpec, Row, normalized
from ..imports.runner import RowProblem
from ..models import Role
from ..security import RoleCode, generate_temporary_password, hash_password
from .forms import ContactForm
from .service import DuplicateUserError, InvalidUserDataError, create_user

# Calcular el hash de una contraseña cuesta a propósito unos 50 ms: 200 cuentas son unos 10 s.
MAX_ROWS = 200

CONTACT_FIELDS = ("telefono", "cargo", "departamento_area")

# En la vista previa no se calcula ningún hash: la cuenta se deshace antes de poder usarse, y
# este texto no es un hash válido, así que ninguna contraseña le corresponde.
_NO_HASH = "!"


def _roles() -> dict[str, Role]:
    roles = db.session.scalars(db.select(Role).where(Role.codigo != RoleCode.ADMINISTRADOR))

    return {normalized(text): role for role in roles for text in (role.nombre, role.codigo)}


def preview_context(rows) -> dict:
    minimum = value_of(settings.PASSWORD_MIN_LENGTH)
    password = generate_temporary_password(minimum)

    return {"roles": _roles(), "secrets": {row.number: (password, _NO_HASH) for row in rows}}


def import_context(rows) -> dict:
    """Las contraseñas y sus hashes, calculados **antes** de abrir la transacción que crea las
    cuentas: así no se retiene nada en la base durante esos segundos."""
    minimum = value_of(settings.PASSWORD_MIN_LENGTH)
    db.session.commit()
    passwords = {row.number: generate_temporary_password(minimum) for row in rows}
    secrets = {number: (value, hash_password(value)) for number, value in passwords.items()}

    return {"roles": _roles(), "secrets": secrets}


def _contact_problems(row: Row) -> dict[str, str]:
    """Las mismas reglas del formulario de contacto (largos máximos)."""
    form = ContactForm(
        MultiDict({name: row.values.get(name, "") for name in CONTACT_FIELDS}),
        meta={"csrf": False},
    )
    form.validate()

    return {name: errors[0] for name, errors in form.errors.items()}


def _build(row: Row, actor, context):
    values = row.values
    problems = _contact_problems(row)
    role = context["roles"].get(normalized(values.get("rol", "")))

    if role is None:
        problems["rol"] = "Usa Solicitante, Técnico o Supervisor (un Administrador se crea a mano)."

    password, password_hash = context["secrets"][row.number]

    try:
        user = create_user(
            actor=actor,
            nombre=values["nombre"],
            apellido=values["apellido"],
            username=values["username"],
            email=values["email"],
            # Con el rol equivocado se sigue, para informar también de los demás problemas.
            role_code=role.codigo if role else RoleCode.SOLICITANTE,
            temporary_password=password,
            password_hash=password_hash,
            **({} if problems else {name: values.get(name) for name in CONTACT_FIELDS}),
        )
    except InvalidUserDataError as error:
        raise RowProblem(problems | error.problems) from error
    except DuplicateUserError as error:
        field = error.field or "username"
        label = "correo" if field == "email" else "nombre de usuario"
        raise RowProblem(problems | {field: f"Ya existe una cuenta con ese {label}."}) from error

    if problems:
        raise RowProblem(problems)

    return (user, password), [f"{user.nombre} {user.apellido}", user.username, user.email, role.nombre]


USER_IMPORT = ImportSpec(
    key="usuarios",
    label="Usuarios",
    columns=(
        Column("nombre", "Nombre", "Texto.", required=True),
        Column("apellido", "Apellido", "Texto.", required=True),
        Column("username", "Usuario", "Con el que inicia sesión, por ejemplo ana.rojas.", required=True),
        Column("email", "Correo", "No se puede repetir.", required=True),
        Column("rol", "Rol", "Solicitante, Técnico o Supervisor.", required=True),
        Column("telefono", "Teléfono", "Hasta 30 caracteres."),
        Column("cargo", "Cargo", "Texto."),
        Column("departamento_area", "Departamento o área", "Texto."),
    ),
    max_rows=MAX_ROWS,
    unique_fields=("username", "email"),
    preview_headers=("Nombre", "Usuario", "Correo", "Rol"),
    build=_build,
)
