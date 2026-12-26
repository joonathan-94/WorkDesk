"""Quién participa en un proyecto (docs/06, RN-191).

Una participación es temporal: quitar a alguien, o cambiar su papel, cierra la que tenía y
conserva su historia.
"""

from ..audit import AuditAction
from ..database import closing_time
from ..extensions import db
from ..models import ProjectRole, ProjectVisibility, Proyecto, ProyectoMiembro, User
from ..models.proyecto import PROJECT_ROLE_LABELS
from ..security import STAFF_ROLES, RoleCode, can_lead_team_projects
from ..tasks.upkeep import hand_over, release_tasks, unfinished_tasks_of
from .base import (
    ProjectRuleError,
    audit_project,
    full_name,
    lock_project,
    lock_staff,
    require_editable,
)

TEAM_LEAD_MESSAGE = (
    "En un proyecto de equipo, el Responsable debe ser Supervisor o Administrador."
)


def open_membership(project: Proyecto, user: User, role: str, *, actor: User) -> ProyectoMiembro:
    member = ProyectoMiembro(
        proyecto_id=project.id,
        usuario_id=user.id,
        rol=str(role),
        agregado_por_usuario_id=actor.id,
    )
    db.session.add(member)

    return member


def can_be_lead(project: Proyecto, user: User) -> bool:
    """Un Técnico es Responsable de un proyecto privado, nunca de uno de equipo."""
    return not project.es_de_equipo or can_lead_team_projects(user)


def add_member(project: Proyecto, user_id: int | None, role: str, *, actor: User) -> User:
    _check_role(role)
    lock_project(project)
    require_editable(project)
    user = lock_staff([user_id]).get(user_id) if user_id else None

    if user is None:
        raise ProjectRuleError("Elige una persona de la lista.")

    if _current(project, user.id) is not None:
        raise ProjectRuleError(f"{full_name(user)} ya participa en el proyecto.")

    _check_lead(project, user, role)
    open_membership(project, user, role, actor=actor)
    db.session.flush()
    db.session.expire(project, ["miembros_vigentes"])
    audit_project(
        AuditAction.PROYECTO_MIEMBRO_AGREGADO, project, actor, new=_shown(user, role)
    )

    return user


def change_member_role(
    project: Proyecto, member: ProyectoMiembro, role: str, *, actor: User
) -> bool:
    """Cambia el papel: cierra la participación y abre otra. `False` si ya lo tenía."""
    _check_role(role)
    user = _lock_member(project, member)

    if member.rol == role:
        return False

    if role == ProjectRole.RESPONSABLE:
        if user.id not in lock_staff([user.id]):
            raise ProjectRuleError("La cuenta de esa persona está desactivada.")

        _check_lead(project, user, role)
    else:
        _require_another_lead(project, member)

    old = member.rol
    _replace(project, member, user, role, actor=actor)
    db.session.expire(project, ["miembros_vigentes"])
    audit_project(
        AuditAction.PROYECTO_MIEMBRO_CAMBIADO,
        project,
        actor,
        old=_shown(user, old),
        new=_shown(user, role),
    )

    return True


def remove_member(
    project: Proyecto,
    member: ProyectoMiembro,
    *,
    actor: User,
    reason=None,
    reassign_to: int | None = None,
) -> None:
    """Quita a una persona. Si tiene tareas sin terminar, pasan a `reassign_to`, que debe
    participar en el proyecto."""
    user = _lock_member(project, member)
    _require_another_lead(project, member)

    if unfinished_tasks_of(project, user):
        successor = _successor(project, member, reassign_to)
        hand_over(project, user, successor, actor=actor)

    _close(member, actor)
    db.session.flush()
    db.session.expire(project, ["miembros_vigentes"])
    audit_project(
        AuditAction.PROYECTO_MIEMBRO_RETIRADO,
        project,
        actor,
        old=_shown(user, member.rol),
        reason=reason,
    )


def successors(project: Proyecto, member: ProyectoMiembro) -> list[User]:
    """Quiénes pueden recibir las tareas de esa persona."""
    return [
        m.usuario for m in project.miembros_vigentes if m.id != member.id and m.usuario.activo
    ]


def _successor(project: Proyecto, member: ProyectoMiembro, user_id: int | None) -> User:
    if user_id in {user.id for user in successors(project, member)}:
        found = lock_staff([user_id]).get(user_id)

        if found is not None:
            return found

    raise ProjectRuleError(
        f"{full_name(member.usuario)} tiene tareas sin terminar: elige a quién pasan."
    )


def removal_blocker(project: Proyecto, member: ProyectoMiembro) -> str | None:
    """Por qué no se puede quitar a esa persona ni dejarla como Miembro, o None si se puede.

    Un proyecto que ya no tiene ningún Responsable activo se puede ordenar igual: primero se
    agrega uno y después se quita al anterior.
    """
    if not member.es_responsable:
        return None

    if any(
        m.id != member.id and m.es_responsable and m.usuario.activo
        for m in project.miembros_vigentes
    ):
        return None

    return "Siempre debe quedar un Responsable con la cuenta activa: agrega otro primero."


def adjust_memberships(user: User, *, actor: User, reason: str) -> None:
    """Ajusta las participaciones de `user` a su nuevo rol. Quien llama ya lo cambió.

    - Quien pasa a ser Solicitante deja todos sus proyectos y sus tareas sin terminar.
    - Quien pasa a ser Técnico sigue en los de equipo que dirigía, pero como Miembro.
    """
    # Escribe antes el cambio de rol: bloquea la cuenta y, si alguien la estaba agregando a un
    # proyecto, espera y la ve.
    db.session.flush()

    if user.rol.codigo in STAFF_ROLES and can_lead_team_projects(user):
        return

    leaves = user.rol.codigo not in STAFF_ROLES

    if leaves:
        release_tasks(user, actor=actor)

    statement = (
        db.select(ProyectoMiembro)
        .join(ProyectoMiembro.proyecto)
        .where(ProyectoMiembro.usuario_id == user.id, ProyectoMiembro.fecha_fin.is_(None))
        .order_by(ProyectoMiembro.proyecto_id)
    )

    if not leaves:
        statement = statement.where(
            ProyectoMiembro.rol == ProjectRole.RESPONSABLE.value,
            Proyecto.visibilidad == ProjectVisibility.DE_EQUIPO.value,
        )

    for member in db.session.scalars(statement).all():
        project = member.proyecto
        old = _shown(user, member.rol)

        if leaves:
            _close(member, actor)
            audit_project(
                AuditAction.PROYECTO_MIEMBRO_RETIRADO, project, actor, old=old, reason=reason
            )
        else:
            _replace(project, member, user, ProjectRole.MIEMBRO.value, actor=actor)
            audit_project(
                AuditAction.PROYECTO_MIEMBRO_CAMBIADO,
                project,
                actor,
                old=old,
                new=_shown(user, ProjectRole.MIEMBRO),
                reason=reason,
            )


def check_team_leads(project: Proyecto) -> bool:
    """Si todos los Responsables pueden dirigir un proyecto de equipo. Bloquea sus cuentas."""
    leads = [m.usuario for m in project.miembros_vigentes if m.es_responsable]
    lock_staff([user.id for user in leads])

    # Por rol y no con `can_lead_team_projects`: una cuenta desactivada conserva su papel.
    return all(user.rol.codigo in (RoleCode.SUPERVISOR, RoleCode.ADMINISTRADOR) for user in leads)


# --- Piezas comunes -------------------------------------------------------------------------


def _check_role(role: str) -> None:
    if role not in PROJECT_ROLE_LABELS:
        raise ProjectRuleError("Elige un papel de la lista.")


def _check_lead(project: Proyecto, user: User, role: str) -> None:
    if role == ProjectRole.RESPONSABLE and not can_be_lead(project, user):
        raise ProjectRuleError(TEAM_LEAD_MESSAGE)


def _current(project: Proyecto, user_id: int) -> ProyectoMiembro | None:
    return next((m for m in project.miembros_vigentes if m.usuario_id == user_id), None)


def _lock_member(project: Proyecto, member: ProyectoMiembro) -> User:
    """Bloquea el proyecto y comprueba que la persona sigue participando."""
    lock_project(project)
    require_editable(project)

    if all(m.id != member.id for m in project.miembros_vigentes):
        raise ProjectRuleError("Esa persona ya no participa con ese papel. Revisa la lista.")

    return member.usuario


def _require_another_lead(project: Proyecto, member: ProyectoMiembro) -> None:
    blocker = removal_blocker(project, member)

    if blocker is not None:
        raise ProjectRuleError(blocker)


def _close(member: ProyectoMiembro, actor: User) -> None:
    member.fecha_fin = closing_time(ProyectoMiembro.fecha_inicio)
    member.retirado_por_usuario_id = actor.id


def _replace(project, member, user, role, *, actor) -> None:
    _close(member, actor)
    # Primero el cierre: el índice único no admite dos participaciones vigentes.
    db.session.flush()
    open_membership(project, user, role, actor=actor)
    db.session.flush()


def _shown(user: User, role: str) -> dict:
    return {"username": user.username, "papel": PROJECT_ROLE_LABELS[ProjectRole(role)]}
