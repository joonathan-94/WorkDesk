"""Las reglas de los proyectos: datos, estado, archivo, eliminación y favoritos (RN-190 y RN-192)."""

from datetime import date, timedelta

import pytest
from sqlalchemy import text as sql
from sqlalchemy.exc import IntegrityError

from src.workdesk.audit import AuditAction
from src.workdesk.extensions import db
from src.workdesk.formatting import local_day
from src.workdesk.models import (
    EstadoTareaProyecto,
    Prioridad,
    Proyecto,
    ProyectoFavorito,
    ProyectoMiembro,
    TipoProyecto,
)
from src.workdesk.projects.base import ProjectDataError, ProjectRuleError
from src.workdesk.projects.service import (
    ACTIONS,
    ProjectConflictError,
    available_actions,
    change_state,
    delete_project,
    set_archived,
    set_favorite,
    update_project,
)
from src.workdesk.sla.periods import current_time
from tests import group_helpers, project_helpers
from tests.project_helpers import (
    join,
    new_project,
    project_audit,
    raw,
    roles_of,
    team_project,
    who,
)
from tests.ticket_helpers import run_in_threads

# Los fixtures compartidos se enlazan por nombre: pytest los busca en el módulo del test.
people = group_helpers.people
team = project_helpers.team


@pytest.fixture()
def ctx(app, team):
    with app.app_context():
        yield team


def problems(call) -> dict:
    with pytest.raises(ProjectDataError) as error:
        call()

    db.session.rollback()

    return error.value.problems


def run(team, project, slug, by="admin", reason=None):
    change_state(project, ACTIONS[slug], actor=who(team, by), reason=reason)
    db.session.commit()


# --- Alta -------------------------------------------------------------------------------------


def test_a_new_project_belongs_to_whoever_creates_it(ctx):
    project = new_project(ctx, "tec", members=("tec2",), objetivo="  Sin cortes.\r\nEn enero. ")

    assert project.codigo == f"P-{project.public_id}"
    assert (project.estado, project.visibilidad) == ("PLANIFICADO", "PRIVADO")
    assert project.objetivo == "Sin cortes.\nEn enero."
    assert (project.version, project.fecha_inicio_real) == (1, None)
    assert roles_of(project) == {"tec1": "RESPONSABLE", "tec2": "MIEMBRO"}

    (entry,) = project_audit()
    assert entry.accion == AuditAction.PROYECTO_CREADO
    assert entry.detalle == f"{project.codigo} · Renovación de equipos"
    assert entry.valor_nuevo["metodologia"] == "Clásico"
    assert entry.valor_nuevo["miembros"] == ["tec2"]


@pytest.mark.parametrize(
    ("method", "names"),
    [
        ("CLASICO", ["Pendiente", "Por hacer", "En curso", "En revisión", "Hecha", "Cancelada"]),
        ("KANBAN", ["Ideas", "Por hacer", "En curso", "Hecha", "Cancelada"]),
        ("SCRUM", ["Por planificar", "Por hacer", "En curso", "En pruebas", "Hecha", "Cancelada"]),
        ("PERSONAL", ["Por hacer", "En curso", "Hecha", "Cancelada"]),
    ],
)
def test_the_method_decides_the_first_states(ctx, method, names):
    project = new_project(ctx, metodologia=method)

    assert [state.nombre for state in project.estados_tarea] == names


def test_every_problem_is_told_with_its_field(ctx):
    found = problems(
        lambda: new_project(
            ctx,
            nombre="  ",
            objetivo="x" * 2001,
            metodologia="MAGIA",
            tipo_id="999",
            prioridad_id="abc",
            fecha_inicio="ayer",
            fecha_fin="2027-01-01",
        )
    )

    assert set(found) == {
        "nombre",
        "objetivo",
        "metodologia",
        "tipo_id",
        "prioridad_id",
        "fecha_inicio",
    }
    assert db.session.scalar(db.select(db.func.count(Proyecto.id))) == 0


def test_the_end_cannot_come_before_the_start(ctx):
    found = problems(
        lambda: new_project(ctx, fecha_inicio="2027-02-05", fecha_fin="2027-02-04")
    )

    assert set(found) == {"fecha_fin"}
    assert new_project(ctx, fecha_inicio="2027-02-05", fecha_fin="2027-02-05").fecha_fin == date(
        2027, 2, 5
    )


def test_a_team_project_needs_its_group_and_a_supervisor(ctx):
    group = str(ctx["group_id"])

    assert set(problems(lambda: new_project(ctx, "sup", visibilidad="DE_EQUIPO"))) == {"grupo_id"}
    assert set(
        problems(lambda: new_project(ctx, "tec", visibilidad="DE_EQUIPO", grupo_id=group))
    ) == {"visibilidad"}
    assert team_project(ctx).grupo_id == ctx["group_id"]


def test_a_private_project_has_no_group(ctx):
    assert new_project(ctx, "sup", grupo_id=str(ctx["group_id"])).grupo_id is None


@pytest.mark.parametrize("key", ["req", "off", "nobody"])
def test_only_active_staff_can_take_part(ctx, make_user, key):
    ctx["off"] = make_user("TECNICO", username="off1", activo=False)
    ctx["nobody"] = {"id": 999_999}

    assert set(problems(lambda: new_project(ctx, members=(key,)))) == {"miembros"}


# --- Edición ----------------------------------------------------------------------------------


def test_editing_audits_only_what_changed(ctx):
    kind = db.session.scalar(db.select(TipoProyecto).where(TipoProyecto.codigo == "TI"))
    project = new_project(ctx)

    assert update_project(
        project, raw(tipo_id=str(kind.id)), actor=who(ctx, "tec"), expected_version=1
    )
    db.session.commit()

    entry = project_audit()[-1]
    assert (entry.valor_anterior, entry.valor_nuevo) == ({"tipo_id": None}, {"tipo_id": "TI"})
    assert (project.version, project.usuario_modificacion_id) == (2, ctx["tec"]["id"])


def test_saving_without_changes_does_nothing(ctx):
    project = new_project(ctx)

    assert not update_project(project, raw(), actor=who(ctx, "tec"), expected_version=1)
    assert project.version == 1
    assert len(project_audit()) == 1


@pytest.mark.parametrize("version", [None, 7])
def test_saving_over_a_change_by_someone_else_is_rejected(ctx, version):
    project = new_project(ctx)

    with pytest.raises(ProjectConflictError):
        update_project(
            project, raw(nombre="Otro"), actor=who(ctx, "tec"), expected_version=version
        )

    db.session.rollback()
    assert project.nombre == "Renovación de equipos"


def test_changing_the_method_keeps_the_states(ctx):
    project = new_project(ctx)
    before = [state.id for state in project.estados_tarea]

    update_project(project, raw(metodologia="KANBAN"), actor=who(ctx, "tec"), expected_version=1)
    db.session.commit()

    assert [state.id for state in project.estados_tarea] == before


def test_a_retired_option_stays_in_the_project_that_has_it(ctx):
    priority = db.session.scalar(db.select(Prioridad).where(Prioridad.codigo == "ALTA"))
    chosen = {"prioridad_id": str(priority.id)}
    project = new_project(ctx, **chosen)
    priority.activo = False
    db.session.commit()

    assert update_project(
        project, raw(nombre="Otro", **chosen), actor=who(ctx, "tec"), expected_version=1
    )
    db.session.commit()
    assert set(problems(lambda: new_project(ctx, **chosen))) == {"prioridad_id"}


def test_a_project_led_by_a_technician_cannot_become_a_team_project(ctx):
    project = new_project(ctx, "tec")
    team_data = raw(visibilidad="DE_EQUIPO", grupo_id=str(ctx["group_id"]))

    def to_team():
        update_project(
            project, team_data, actor=who(ctx, "admin"), expected_version=project.version
        )

    assert set(problems(to_team)) == {"visibilidad"}

    from src.workdesk.projects.members import change_member_role

    join(ctx, project, "sup", "RESPONSABLE")
    lead = next(m for m in project.miembros_vigentes if m.usuario_id == ctx["tec"]["id"])
    change_member_role(project, lead, "MIEMBRO", actor=who(ctx, "admin"))
    db.session.commit()
    to_team()
    db.session.commit()

    assert project.es_de_equipo


# --- Estado y archivo -------------------------------------------------------------------------


def test_the_life_of_a_project(ctx):
    project = new_project(ctx)
    today = local_day(current_time())

    run(ctx, project, "start")
    assert (project.estado, project.fecha_inicio_real) == ("EN_CURSO", today)

    run(ctx, project, "pause")
    run(ctx, project, "resume")
    run(ctx, project, "complete")
    assert (project.estado, project.fecha_fin_real) == ("COMPLETADO", today)

    run(ctx, project, "reopen")
    assert (project.estado, project.fecha_fin_real) == ("EN_CURSO", None)

    changes = [e for e in project_audit() if e.accion == AuditAction.PROYECTO_ESTADO_CAMBIADO]
    assert [e.valor_nuevo["estado"] for e in changes] == [
        "En curso",
        "En pausa",
        "En curso",
        "Completado",
        "En curso",
    ]


def test_resuming_keeps_the_day_it_started(ctx):
    project = new_project(ctx)
    run(ctx, project, "start")
    project.fecha_inicio_real = first = local_day(current_time()) - timedelta(days=9)
    db.session.commit()

    run(ctx, project, "pause")
    run(ctx, project, "resume")

    assert project.fecha_inicio_real == first


@pytest.mark.parametrize("reason", [None, "", "   "])
def test_cancelling_needs_a_reason(ctx, reason):
    project = new_project(ctx)

    with pytest.raises(ProjectRuleError, match="motivo"):
        run(ctx, project, "cancel", reason=reason)


def test_cancelling_and_reopening(ctx):
    project = new_project(ctx)

    run(ctx, project, "cancel", reason=" Sin presupuesto ")
    assert (project.estado, project.motivo_cancelacion) == ("CANCELADO", "Sin presupuesto")
    assert project.fecha_inicio_real is None

    run(ctx, project, "reopen")
    assert (project.estado, project.motivo_cancelacion) == ("EN_CURSO", None)


@pytest.mark.parametrize(
    ("state", "slugs"),
    [
        ("PLANIFICADO", {"start", "cancel"}),
        ("EN_CURSO", {"complete", "pause", "cancel"}),
        ("EN_PAUSA", {"resume", "complete", "cancel"}),
        ("COMPLETADO", {"reopen"}),
        ("CANCELADO", {"reopen"}),
    ],
)
def test_each_state_offers_its_actions(ctx, state, slugs):
    project = Proyecto(estado=state)

    assert {action.slug for action in available_actions(project)} == slugs

    project.fecha_archivado = current_time()
    assert available_actions(project) == []


def test_an_action_that_no_longer_applies_is_rejected(ctx):
    project = new_project(ctx)

    with pytest.raises(ProjectRuleError, match="ya no corresponde"):
        run(ctx, project, "complete")


def test_a_finished_or_archived_project_is_read_only(ctx):
    project = new_project(ctx)
    run(ctx, project, "cancel", reason="Error")

    def edit():
        update_project(
            project,
            raw(nombre="Otro"),
            actor=who(ctx, "tec"),
            expected_version=project.version,
        )

    with pytest.raises(ProjectRuleError, match="cancelado"):
        edit()

    db.session.rollback()
    run(ctx, project, "reopen")
    set_archived(project, True, actor=who(ctx, "tec"))
    db.session.commit()

    with pytest.raises(ProjectRuleError, match="archivado"):
        edit()

    with pytest.raises(ProjectRuleError):
        run(ctx, project, "pause")


def test_archiving_is_reversible_and_keeps_the_state(ctx):
    project = new_project(ctx)
    run(ctx, project, "start")

    set_archived(project, True, actor=who(ctx, "tec"), reason="Fin de año")
    db.session.commit()
    assert project.archivado
    assert (project.estado, project.usuario_archivado_id) == ("EN_CURSO", ctx["tec"]["id"])

    with pytest.raises(ProjectRuleError):
        set_archived(project, True, actor=who(ctx, "tec"))

    db.session.rollback()
    set_archived(project, False, actor=who(ctx, "tec"))
    db.session.commit()
    assert (project.archivado, project.usuario_archivado_id) == (False, None)
    assert [e.accion for e in project_audit()][-2:] == [
        AuditAction.PROYECTO_ARCHIVADO,
        AuditAction.PROYECTO_DESARCHIVADO,
    ]


# --- Eliminación ------------------------------------------------------------------------------


def test_an_empty_project_is_deleted_with_its_settings(ctx):
    kept = new_project(ctx, nombre="Se queda")
    project = new_project(ctx, members=("tec2",), nombre="Creado por error")
    set_favorite(project, True, user=who(ctx, "tec2"))
    number, code = project.public_id, project.codigo
    db.session.commit()

    delete_project(project, actor=who(ctx, "admin"), reason="Duplicado")
    db.session.commit()

    assert db.session.scalars(db.select(Proyecto.id)).all() == [kept.id]

    for model in (ProyectoMiembro, EstadoTareaProyecto, ProyectoFavorito):
        owners = set(db.session.scalars(db.select(model.proyecto_id)))
        assert owners <= {kept.id}, model

    entry = project_audit()[-1]
    assert entry.accion == AuditAction.PROYECTO_ELIMINADO
    assert (entry.detalle, entry.motivo) == (f"{code} · Creado por error", "Duplicado")
    # El número no se reutiliza.
    assert new_project(ctx).public_id > number


def test_the_database_refuses_to_delete_a_project_with_content(ctx):
    """Las tablas con contenido (tareas, vínculos...) llegan después. Aquí, una cualquiera que
    apunta al proyecto con RESTRICT: la eliminación se deshace entera."""
    project = new_project(ctx)
    db.session.execute(
        sql(
            "CREATE TABLE contenido_de_prueba "
            "(proyecto_id bigint REFERENCES proyectos (id) ON DELETE RESTRICT)"
        )
    )
    db.session.execute(
        sql("INSERT INTO contenido_de_prueba VALUES (:id)"), {"id": project.id}
    )

    with pytest.raises(ProjectRuleError, match="contenido"):
        delete_project(project, actor=who(ctx, "admin"))

    assert db.session.scalar(db.select(db.func.count(ProyectoMiembro.id))) == 1
    # También se deshace la tabla de la prueba: el esquema es de toda la sesión.
    db.session.rollback()


# --- Favoritos y restricciones ----------------------------------------------------------------


def test_a_favourite_is_personal_and_repeating_it_is_harmless(ctx):
    project = new_project(ctx, members=("tec2",))

    for value in (True, True):
        set_favorite(project, value, user=who(ctx, "tec"))

    db.session.commit()
    assert db.session.scalars(db.select(ProyectoFavorito.usuario_id)).all() == [ctx["tec"]["id"]]

    for value in (False, False):
        set_favorite(project, value, user=who(ctx, "tec"))

    db.session.commit()
    assert db.session.scalars(db.select(ProyectoFavorito.usuario_id)).all() == []


@pytest.mark.parametrize(
    ("change", "constraint"),
    [
        ("estado = 'CANCELADO', fecha_fin_real = now()", "ck_proyectos_motivo_cancelacion"),
        ("estado = 'COMPLETADO'", "ck_proyectos_fin_real_coherente"),
        ("estado = 'OTRO'", "ck_proyectos_estado"),
        ("metodologia = 'OTRA'", "ck_proyectos_metodologia"),
        ("visibilidad = 'DE_EQUIPO'", "ck_proyectos_grupo_solo_de_equipo"),
        ("nombre = '  '", "ck_proyectos_nombre_no_vacio"),
        ("fecha_archivado = now()", "ck_proyectos_archivado_coherente"),
        ("fecha_inicio = '2027-01-02', fecha_fin = '2027-01-01'", "ck_proyectos_fechas"),
        ("version = 0", "ck_proyectos_version_gte_1"),
    ],
)
def test_the_database_keeps_a_project_coherent(ctx, change, constraint):
    new_project(ctx)

    with pytest.raises(IntegrityError, match=constraint):
        db.session.execute(sql(f"UPDATE proyectos SET {change}"))

    db.session.rollback()


def test_two_people_saving_at_once_do_not_overwrite_each_other(app, team):
    with app.app_context():
        project_id = new_project(team).id

    def save(name):
        def task():
            update_project(
                db.session.get(Proyecto, project_id),
                raw(nombre=name),
                actor=who(team, "tec"),
                expected_version=1,
            )

        return task

    outcomes = run_in_threads(app, [save("Uno"), save("Dos")], (ProjectRuleError,))

    assert sorted(outcome == "ok" for outcome in outcomes) == [False, True]
