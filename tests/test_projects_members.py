"""Quién participa en un proyecto, qué puede hacer cada uno y qué pasa si cambia su rol (RN-191)."""

from concurrent.futures import ThreadPoolExecutor

import pytest
from sqlalchemy.exc import IntegrityError

from src.workdesk.audit import AuditAction
from src.workdesk.extensions import db
from src.workdesk.models import (
    ProjectRole,
    ProjectVisibility,
    Proyecto,
    ProyectoMiembro,
)
from src.workdesk.projects.base import ProjectRuleError
from src.workdesk.projects.members import add_member, change_member_role, remove_member
from src.workdesk.projects.queries import visible_projects_condition
from src.workdesk.projects.service import ACTIONS, change_state
from src.workdesk.security import (
    PROJECT_LEAD,
    TEAM_PROJECT,
    can_manage_project,
    can_view_project,
)
from src.workdesk.users.service import activate_user, change_role, deactivate_user
from tests import group_helpers, project_helpers
from tests.group_helpers import (
    new_group,
    with_supervisor,
)
from tests.project_helpers import (
    join,
    member_of,
    new_project,
    project_audit,
    roles_of,
    team_project,
    who,
)
from tests.ticket_helpers import run_in_threads

# Los fixtures compartidos se enlazan por nombre: pytest los busca en el módulo del test.
people = group_helpers.people
team = project_helpers.team

EVERYONE = ("admin", "sup", "sup2", "tec", "tec2", "req")


@pytest.fixture()
def ctx(app, team):
    with app.app_context():
        yield team


def role(team, project, key, new_role, by="admin"):
    changed = change_member_role(
        project, member_of(project, team, key), new_role, actor=who(team, by)
    )
    db.session.commit()

    return changed


def leave(team, project, key):
    remove_member(project, member_of(project, team, key), actor=who(team, "admin"))
    db.session.commit()


def test_the_policies_repeat_the_codes_of_the_model():
    assert PROJECT_LEAD == ProjectRole.RESPONSABLE
    assert TEAM_PROJECT == ProjectVisibility.DE_EQUIPO


# --- Agregar, cambiar y quitar ----------------------------------------------------------------


def test_adding_and_removing_keeps_the_history(ctx):
    project = new_project(ctx)

    join(ctx, project, "tec2")
    leave(ctx, project, "tec2")
    join(ctx, project, "tec2")

    links = db.session.scalars(
        db.select(ProyectoMiembro)
        .where(ProyectoMiembro.usuario_id == ctx["tec2"]["id"])
        .order_by(ProyectoMiembro.id)
    ).all()
    assert [link.fecha_fin is None for link in links] == [False, True]
    assert links[0].retirado_por_usuario_id == ctx["admin"]["id"]
    assert [e.accion for e in project_audit()][1:] == [
        AuditAction.PROYECTO_MIEMBRO_AGREGADO,
        AuditAction.PROYECTO_MIEMBRO_RETIRADO,
        AuditAction.PROYECTO_MIEMBRO_AGREGADO,
    ]


@pytest.mark.parametrize("key", ["tec", "req", "nobody", "none"])
def test_who_cannot_be_added(ctx, key):
    project = new_project(ctx)
    user_id = {"nobody": 999_999, "none": None}.get(key) or ctx.get(key, {}).get("id")

    with pytest.raises(ProjectRuleError):
        add_member(project, user_id, "MIEMBRO", actor=who(ctx, "admin"))


def test_an_unknown_role_is_rejected(ctx):
    project = new_project(ctx)

    with pytest.raises(ProjectRuleError, match="papel"):
        add_member(project, ctx["tec2"]["id"], "JEFE", actor=who(ctx, "admin"))


def test_there_is_always_a_lead(ctx):
    project = new_project(ctx, members=("tec2",))

    with pytest.raises(ProjectRuleError, match="Responsable"):
        leave(ctx, project, "tec")

    db.session.rollback()

    with pytest.raises(ProjectRuleError, match="Responsable"):
        role(ctx, project, "tec", "MIEMBRO")

    db.session.rollback()
    assert role(ctx, project, "tec2", "RESPONSABLE")
    leave(ctx, project, "tec")
    assert roles_of(project) == {"tec2": "RESPONSABLE"}


def test_a_lead_with_an_inactive_account_does_not_count(ctx):
    project = new_project(ctx)
    join(ctx, project, "tec2", "RESPONSABLE")
    deactivate_user(who(ctx, "tec2"), actor=who(ctx, "admin"))
    db.session.commit()

    with pytest.raises(ProjectRuleError, match="cuenta activa"):
        leave(ctx, project, "tec")

    db.session.rollback()

    with pytest.raises(ProjectRuleError, match="desactivada"):
        leave_role = member_of(project, ctx, "tec2")
        db.session.execute(
            db.update(ProyectoMiembro)
            .where(ProyectoMiembro.id == leave_role.id)
            .values(rol="MIEMBRO")
        )
        role(ctx, project, "tec2", "RESPONSABLE")


def test_changing_to_the_same_role_does_nothing(ctx):
    project = new_project(ctx, members=("tec2",))

    assert not role(ctx, project, "tec2", "MIEMBRO")
    assert len(project_audit()) == 1


def test_a_technician_cannot_lead_a_team_project(ctx):
    project = team_project(ctx, members=("tec",))

    with pytest.raises(ProjectRuleError, match="Supervisor o Administrador"):
        role(ctx, project, "tec", "RESPONSABLE")

    db.session.rollback()

    with pytest.raises(ProjectRuleError, match="Supervisor o Administrador"):
        join(ctx, project, "tec2", "RESPONSABLE")

    db.session.rollback()
    join(ctx, project, "sup2", "RESPONSABLE")
    assert roles_of(project)["sup2"] == "RESPONSABLE"


def test_a_removed_membership_cannot_be_used_again(ctx):
    project = new_project(ctx, members=("tec2",))
    old = member_of(project, ctx, "tec2")
    leave(ctx, project, "tec2")

    for call in (
        lambda: remove_member(project, old, actor=who(ctx, "admin")),
        lambda: change_member_role(project, old, "RESPONSABLE", actor=who(ctx, "admin")),
    ):
        with pytest.raises(ProjectRuleError, match="ya no participa"):
            call()

        db.session.rollback()


def test_a_finished_project_keeps_its_people(ctx):
    project = new_project(ctx, members=("tec2",))
    change_state(project, ACTIONS["cancel"], actor=who(ctx, "tec"), reason="Error")
    db.session.commit()

    with pytest.raises(ProjectRuleError, match="cancelado"):
        leave(ctx, project, "tec2")


def test_the_database_admits_a_person_once_at_a_time(ctx):
    project = new_project(ctx)
    db.session.add(
        ProyectoMiembro(
            proyecto_id=project.id,
            usuario_id=ctx["tec"]["id"],
            rol="MIEMBRO",
            agregado_por_usuario_id=ctx["admin"]["id"],
        )
    )

    with pytest.raises(IntegrityError, match="uq_proyectos_miembros_vigente"):
        db.session.flush()

    db.session.rollback()


# --- Cambio de rol y desactivación ------------------------------------------------------------


def test_becoming_a_requester_leaves_every_project(ctx):
    private = new_project(ctx, "sup")
    shared = team_project(ctx, "sup2", members=("sup",))

    change_role(who(ctx, "sup"), "SOLICITANTE", actor=who(ctx, "admin"))
    db.session.commit()

    assert roles_of(private) == {}
    assert private.sin_responsable_activo
    assert roles_of(shared) == {"sup2": "RESPONSABLE"}
    assert [e.motivo for e in project_audit()][-2:] == ["Cambio de rol."] * 2


def test_becoming_a_technician_stops_leading_team_projects_only(ctx):
    private = new_project(ctx, "sup")
    shared = team_project(ctx, "sup")

    change_role(who(ctx, "sup"), "TECNICO", actor=who(ctx, "admin"))
    db.session.commit()

    assert roles_of(private) == {"sup1": "RESPONSABLE"}
    assert roles_of(shared) == {"sup1": "MIEMBRO"}
    assert project_audit()[-1].accion == AuditAction.PROYECTO_MIEMBRO_CAMBIADO


@pytest.mark.parametrize(
    ("key", "new_role"), [("tec", "SUPERVISOR"), ("tec", "ADMINISTRADOR"), ("sup", "ADMINISTRADOR")]
)
def test_a_wider_role_changes_nothing(ctx, key, new_role):
    project = new_project(ctx, key)

    change_role(who(ctx, key), new_role, actor=who(ctx, "admin"))
    db.session.commit()

    assert list(roles_of(project).values()) == ["RESPONSABLE"]


def test_deactivating_the_only_lead_marks_the_project(ctx):
    project = new_project(ctx, members=("tec2",))
    assert not project.sin_responsable_activo

    deactivate_user(who(ctx, "tec"), actor=who(ctx, "admin"))
    db.session.commit()
    assert roles_of(project)["tec1"] == "RESPONSABLE"
    assert project.sin_responsable_activo

    activate_user(who(ctx, "tec"), actor=who(ctx, "admin"))
    db.session.commit()
    db.session.expire_all()
    assert not project.sin_responsable_activo


def test_a_role_change_and_an_invitation_at_once_never_leave_a_requester_inside(app, team):
    with app.app_context():
        project_id = new_project(team).id

    def invite():
        add_member(
            db.session.get(Proyecto, project_id),
            team["tec2"]["id"],
            "MIEMBRO",
            actor=who(team, "admin"),
        )

    def demote():
        change_role(who(team, "tec2"), "SOLICITANTE", actor=who(team, "admin"))

    run_in_threads(app, [invite, demote], (ProjectRuleError,))

    with app.app_context():
        assert who(team, "tec2").rol.codigo == "SOLICITANTE"
        assert "tec2" not in roles_of(db.session.get(Proyecto, project_id))


def test_a_transaction_that_started_earlier_can_remove_who_joined_later(app, team):
    # `now()` es la hora en que empezó la transacción: aquí, antes de que la persona entrara.
    with app.app_context():
        project_id = new_project(team).id

    with app.app_context():
        db.session.execute(db.select(db.func.now()))

        with ThreadPoolExecutor(1) as pool:
            pool.submit(join_in_another_transaction, app, team, project_id).result(timeout=20)

        project = db.session.get(Proyecto, project_id)
        remove_member(project, member_of(project, team, "tec2"), actor=who(team, "admin"))
        db.session.commit()

        assert "tec2" not in roles_of(project)


def join_in_another_transaction(app, team, project_id):
    with app.app_context():
        join(team, db.session.get(Proyecto, project_id), "tec2")


def test_two_leads_leaving_at_once_never_leave_the_project_alone(app, team):
    with app.app_context():
        project = new_project(team)
        join(team, project, "tec2", "RESPONSABLE")
        project_id = project.id

    def leaving(key):
        def task():
            project = db.session.get(Proyecto, project_id)
            remove_member(project, member_of(project, team, key), actor=who(team, "admin"))

        return task

    outcomes = run_in_threads(app, [leaving("tec"), leaving("tec2")], (ProjectRuleError,))

    assert sorted(outcome == "ok" for outcome in outcomes) == [False, True]


# --- Quién ve y quién gestiona ----------------------------------------------------------------


@pytest.fixture()
def projects(ctx):
    """Un proyecto de cada caso: privado, de equipo, con otro grupo, y dirigido por alguien que
    después cambió de rol."""
    other = new_group(ctx, "Soporte Terreno")
    with_supervisor(ctx, other, "sup2")
    built = {
        "private": new_project(ctx, "tec", members=("tec2",)),
        "private_sup": new_project(ctx, "sup", members=("tec",)),
        "team": team_project(ctx, "admin", members=("tec",)),
        "other_team": new_project(
            ctx, "admin", ("sup",), visibilidad="DE_EQUIPO", grupo_id=str(other.id)
        ),
    }
    leave(ctx, built["private"], "tec2")

    return built


def allowed(ctx, projects, policy) -> dict[str, set[str]]:
    return {
        name: {key for key in EVERYONE if policy(who(ctx, key), project)}
        for name, project in projects.items()
    }


def test_who_sees_each_project(ctx, projects):
    assert allowed(ctx, projects, can_view_project) == {
        "private": {"admin", "tec"},
        "private_sup": {"admin", "sup", "tec"},
        "team": {"admin", "sup", "tec"},
        "other_team": {"admin", "sup", "sup2"},
    }


def test_who_manages_each_project(ctx, projects):
    assert allowed(ctx, projects, can_manage_project) == {
        "private": {"admin", "tec"},
        "private_sup": {"admin", "sup"},
        "team": {"admin", "sup"},
        "other_team": {"admin", "sup2"},
    }


@pytest.mark.parametrize("key", EVERYONE)
def test_the_query_and_the_policy_agree(ctx, projects, key):
    user = who(ctx, key)
    by_query = set(db.session.scalars(db.select(Proyecto.id).where(visible_projects_condition(user))))

    assert by_query == {p.id for p in projects.values() if can_view_project(user, p)}


def test_a_technician_never_manages_a_team_project(ctx):
    """Aunque quedara como Responsable (una carga a mano): el papel no amplía el rol."""
    project = team_project(ctx, members=("tec",))
    member_of(project, ctx, "tec").rol = "RESPONSABLE"
    db.session.commit()

    assert can_view_project(who(ctx, "tec"), project)
    assert not can_manage_project(who(ctx, "tec"), project)
