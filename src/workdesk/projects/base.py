"""Lo que comparten las reglas de un proyecto, de sus miembros y de sus estados.

**Concurrencia.** Toda operación bloquea primero la fila del proyecto (`lock_project`) y, si
depende del rol de una persona, después su cuenta (`lock_staff`): un cambio de rol simultáneo
espera, y al continuar ve el resultado de la otra.

Ninguna función del paquete hace commit: el cambio y su auditoría se confirman o se deshacen
juntos, y el commit lo hace quien llama.
"""

from collections.abc import Iterable

from sqlalchemy.exc import IntegrityError

from ..audit import record_admin_event
from ..extensions import db
from ..models import ProjectEvent, Proyecto, Role, User
from ..security import STAFF_ROLES
from .history import has_content, record_event

ENTITY = "proyecto"


class ProjectRuleError(ValueError):
    """Una regla de los proyectos impide la operación. El mensaje se muestra a la persona."""


class ProjectDataError(ProjectRuleError):
    """Los datos no sirven: `problems` dice qué pasa con cada campo."""

    def __init__(self, problems: dict[str, str]):
        self.problems = problems
        super().__init__(" ".join(problems.values()))


def lock_project(project: Proyecto) -> Proyecto:
    """Bloquea la fila y la relee: lo que se decide a partir de aquí es sobre lo actual.

    `key_share` deja que otra transacción escriba filas que apuntan al proyecto: sin eso, un
    cambio de rol simultáneo podría quedar esperando a esta y esta a él.
    """
    found = db.session.scalar(
        db.select(Proyecto)
        .where(Proyecto.id == project.id)
        .with_for_update(of=Proyecto, key_share=True)
        .execution_options(populate_existing=True)
    )

    if found is None:
        raise ProjectRuleError("El proyecto ya no existe.")

    db.session.expire(project, ["miembros_vigentes", "estados_tarea", "etiquetas", "campos"])

    return project


def require_editable(project: Proyecto) -> None:
    if project.archivado:
        raise ProjectRuleError("El proyecto está archivado: primero hay que desarchivarlo.")

    if project.terminado:
        raise ProjectRuleError(
            f"El proyecto está {project.estado_nombre.lower()}: primero hay que reabrirlo."
        )


def lock_editable(project: Proyecto, item=None) -> None:
    """Bloquea un proyecto que admite cambios y relee `item`, lo suyo que se va a cambiar."""
    lock_project(project)
    require_editable(project)

    if item is not None:
        db.session.refresh(item)


def flush_unique(constraint: str, problems: dict[str, str]) -> None:
    """Escribe los cambios; si repiten algo que el índice `constraint` impide, lanza
    `ProjectDataError` con `problems`. Se llama dentro de un `begin_nested`."""
    try:
        db.session.flush()
    except IntegrityError as error:
        name = getattr(getattr(error.orig, "diag", None), "constraint_name", None)

        if name != constraint:
            raise

        raise ProjectDataError(problems) from error


def lock_staff(user_ids: Iterable[int]) -> dict[int, User]:
    """Las cuentas activas del personal entre `user_ids`, bloqueadas contra un cambio de rol."""
    people = db.session.scalars(
        db.select(User)
        .where(User.id.in_(set(user_ids)))
        .order_by(User.id)
        .with_for_update(read=True, of=User)
        .execution_options(populate_existing=True)
    ).all()

    for person in people:
        # Su rol pudo cambiar mientras se esperaba el bloqueo.
        db.session.expire(person, ["rol"])

    staff_roles = set(
        db.session.scalars(db.select(Role.id).where(Role.codigo.in_(STAFF_ROLES)))
    )

    return {p.id: p for p in people if p.activo and p.rol_id in staff_roles}


def full_name(user: User) -> str:
    return f"{user.nombre} {user.apellido}"


def audit_project(action, project: Proyecto, actor, *, old=None, new=None, reason=None) -> None:
    """Anota un cambio del proyecto en la auditoría y, si ya tiene contenido, en su historial."""
    record_admin_event(
        action,
        actor=actor,
        entity_type=ENTITY,
        entity_id=project.id,
        detail=f"{project.codigo} · {project.nombre}",
        old_value=old,
        new_value=new,
        reason=reason,
    )

    if action.value in ProjectEvent and has_content(project):
        record_event(
            ProjectEvent(action.value),
            project=project,
            actor=actor,
            old=old,
            new=new,
            context={"motivo": reason} if reason else None,
        )
