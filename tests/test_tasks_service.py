"""Las reglas de las tareas (docs/06, RN-191 y RN-193)."""

from datetime import timedelta
from decimal import Decimal

import pytest
from sqlalchemy.exc import IntegrityError

from src.workdesk.extensions import db
from src.workdesk.formatting import local_day
from src.workdesk.models import Tarea, TareaResponsable, TaskCategory, TipoTarea
from src.workdesk.projects.base import ProjectDataError, ProjectRuleError
from src.workdesk.projects.service import ACTIONS, change_state, set_archived
from src.workdesk.projects.states import update_state
from src.workdesk.security import can_create_task, can_edit_task
from src.workdesk.sla.periods import current_time
from src.workdesk.tasks import service
from tests import group_helpers, project_helpers
from tests.project_helpers import (
    join,
    member_of,
    new_project,
    project_audit,
    roles_of,
    team_project,
    who,
)
from tests.task_helpers import (
    assignees,
    event_names,
    events,
    milestone_type,
    move,
    new_task,
    notice_types,
    state_of,
    update,
)
from tests.ticket_helpers import run_in_threads

people = group_helpers.people
team = project_helpers.team


@pytest.fixture()
def ctx(app, team):
    with app.app_context():
        yield team


@pytest.fixture()
def project(ctx):
    """Un proyecto de Diego (`tec`), con Valentina (`tec2`) como Miembro."""
    return new_project(ctx, "tec", members=("tec2",))


def today():
    return local_day(current_time())


def finish(team, project, slug="complete"):
    if project.estado == "PLANIFICADO":
        change_state(project, ACTIONS["start"], actor=who(team, "tec"))

    change_state(project, ACTIONS[slug], actor=who(team, "tec"), reason="Motivo")
    db.session.commit()


# --- Alta -------------------------------------------------------------------------------------


def test_a_task_only_needs_its_title(ctx, project):
    task = new_task(ctx, project)

    assert task.codigo == f"T-{task.public_id}"
    assert (task.nivel, task.posicion, task.avance, task.version) == (1, 1, 0, 1)
    assert task.estado.nombre == "Por hacer"
    assert task.fecha_inicio_real is None
    assert assignees(task) == []
    assert event_names(project) == ["TAREA_CREADA"]


def test_every_datum_is_kept(ctx, project):
    kind = db.session.scalar(db.select(TipoTarea).where(TipoTarea.codigo != "HITO"))
    task = new_task(
        ctx,
        project,
        "  Cambiar   el router ",
        to=("tec2",),
        descripcion="Dos\r\nlíneas",
        tipo_id=str(kind.id),
        fecha_inicio="2026-11-09",
        fecha_fin="2026-11-12",
        estimacion="2,5",
    )

    assert task.titulo == "Cambiar el router"
    assert task.descripcion == "Dos\nlíneas"
    assert task.tipo.id == kind.id
    assert task.estimacion == Decimal("2.5")
    assert assignees(task) == ["tec2"]
    assert event_names(project) == ["TAREA_CREADA", "TAREA_RESPONSABLES_CAMBIADOS"]


@pytest.mark.parametrize(
    ("changes", "field"),
    [
        ({"titulo": "   "}, "titulo"),
        ({"titulo": "x" * 201}, "titulo"),
        ({"descripcion": "x" * 10001}, "descripcion"),
        ({"tipo_id": "9999"}, "tipo_id"),
        ({"tipo_id": "abc"}, "tipo_id"),
        ({"prioridad_id": "9999"}, "prioridad_id"),
        ({"fecha_inicio": "2026-13-01"}, "fecha_inicio"),
        ({"fecha_inicio": "2026-11-10", "fecha_fin": "2026-11-09"}, "fecha_fin"),
        ({"estimacion": "mucho"}, "estimacion"),
        ({"estimacion": "0"}, "estimacion"),
        ({"estimacion": "-1"}, "estimacion"),
        ({"estimacion": "NaN"}, "estimacion"),
        ({"estimacion": "1,255"}, "estimacion"),
        ({"estimacion": "9999999"}, "estimacion"),
    ],
)
def test_every_problem_is_told_with_its_field(ctx, project, changes, field):
    with pytest.raises(ProjectDataError) as error:
        service.create_task(project, {"titulo": "Tarea", **changes}, actor=who(ctx, "tec"))

    assert list(error.value.problems) == [field]


def test_a_task_may_start_in_progress_but_not_finished(ctx, project):
    doing = state_of(project, TaskCategory.EN_CURSO)
    task = service.create_task(
        project, {"titulo": "Ya empezada"}, actor=who(ctx, "tec"), state_id=doing
    )
    assert task.fecha_inicio_real == today()

    for category in (TaskCategory.HECHA, TaskCategory.CANCELADA):
        with pytest.raises(ProjectDataError):
            service.create_task(
                project,
                {"titulo": "Terminada"},
                actor=who(ctx, "tec"),
                state_id=state_of(project, category),
            )


def test_a_state_of_another_project_is_rejected(ctx, project):
    other = new_project(ctx, "tec", nombre="Otro")

    with pytest.raises(ProjectDataError):
        service.create_task(
            project,
            {"titulo": "Tarea"},
            actor=who(ctx, "tec"),
            state_id=state_of(other, TaskCategory.POR_HACER),
        )


# --- Subtareas e hitos ------------------------------------------------------------------------


def test_subtasks_reach_three_levels(ctx, project):
    first = new_task(ctx, project)
    second = new_task(ctx, project, parent=first)
    third = new_task(ctx, project, parent=second)

    assert (second.nivel, third.nivel) == (2, 3)
    assert new_task(ctx, project, parent=first).posicion == 2
    assert events(project)[1].valor_nuevo["dentro_de"] == f"{first.codigo} {first.titulo}"

    with pytest.raises(ProjectRuleError, match="3 niveles"):
        new_task(ctx, project, parent=third)


def test_a_milestone_is_a_single_date(ctx, project):
    task = new_task(
        ctx,
        project,
        tipo_id=milestone_type(),
        fecha_inicio="2026-11-09",
        fecha_fin="2026-11-12",
        estimacion="4",
    )

    assert task.es_hito
    assert (task.fecha_inicio, task.estimacion) == (None, None)

    with pytest.raises(ProjectRuleError, match="hito"):
        new_task(ctx, project, parent=task)

    with pytest.raises(ProjectRuleError, match="hito"):
        service.set_progress(task, 50, actor=who(ctx, "tec"))

    with pytest.raises(ProjectDataError) as error:
        new_task(ctx, project, tipo_id=milestone_type())

    assert list(error.value.problems) == ["fecha_fin"]


def test_a_task_with_subtasks_cannot_become_a_milestone(ctx, project):
    task = new_task(ctx, project)
    new_task(ctx, project, parent=task)

    with pytest.raises(ProjectDataError) as error:
        update(ctx, task, tipo_id=milestone_type(), fecha_fin="2026-11-12")

    assert list(error.value.problems) == ["tipo_id"]


def test_a_task_is_done_when_everything_inside_is_finished(ctx, project):
    parent = new_task(ctx, project)
    first, second = (new_task(ctx, project, parent=parent) for _ in range(2))
    move(ctx, first)

    for category in (TaskCategory.HECHA, TaskCategory.CANCELADA):
        with pytest.raises(ProjectRuleError, match="terminar o cancelar una subtarea"):
            move(ctx, parent, category)

    move(ctx, second, TaskCategory.CANCELADA)
    move(ctx, parent)
    assert parent.terminada

    with pytest.raises(ProjectRuleError, match="reábrela"):
        new_task(ctx, project, parent=parent)

    with pytest.raises(ProjectRuleError, match="primero reabre esa"):
        move(ctx, first, TaskCategory.EN_CURSO)

    move(ctx, parent, TaskCategory.EN_CURSO)
    move(ctx, first, TaskCategory.EN_CURSO)


# --- Estado, avance y bloqueo -----------------------------------------------------------------


def test_the_system_writes_the_real_dates(ctx, project):
    task = new_task(ctx, project)
    move(ctx, task, TaskCategory.EN_CURSO)
    assert (task.fecha_inicio_real, task.fecha_fin_real) == (today(), None)

    task.fecha_inicio_real = started = today() - timedelta(days=3)
    move(ctx, task)
    assert (task.fecha_inicio_real, task.fecha_fin_real) == (started, today())

    move(ctx, task, TaskCategory.POR_HACER)
    assert (task.fecha_inicio_real, task.fecha_fin_real) == (started, None)


def test_a_task_cancelled_before_starting_never_started(ctx, project):
    task = new_task(ctx, project)
    move(ctx, task, TaskCategory.CANCELADA)

    assert (task.fecha_inicio_real, task.fecha_fin_real) == (None, today())


def test_the_same_or_an_unknown_state_is_rejected(ctx, project):
    task = new_task(ctx, project)

    for state_id in (task.estado_id, 99999, None):
        with pytest.raises(ProjectRuleError):
            service.change_state(task, state_id, actor=who(ctx, "tec"))


def test_the_limit_warns_but_does_not_stop(ctx, project):
    doing = next(s for s in project.estados_tarea if s.nombre == "En curso")
    update_state(
        project,
        doing,
        {"nombre": "En curso", "tono": "blue", "limite_en_curso": 1},
        actor=who(ctx, "tec"),
    )
    parent = new_task(ctx, project, "Con subtareas")
    child = new_task(ctx, project, "Dentro", parent=parent)

    assert move(ctx, child, TaskCategory.EN_CURSO) is None
    # La que contiene a otra no ocupa lugar.
    assert move(ctx, parent, TaskCategory.EN_CURSO) is None

    warning = move(ctx, new_task(ctx, project, "Otra"), TaskCategory.EN_CURSO)
    assert "tiene 2 tareas y su límite es 1" in warning


def test_the_progress_is_reported_by_hand(ctx, project):
    task = new_task(ctx, project)
    actor = who(ctx, "tec")

    assert service.set_progress(task, 40, actor=actor) is True
    assert service.set_progress(task, 40, actor=actor) is False
    assert events(project)[-1].valor_nuevo == {"avance": "40 %"}

    for wrong in (None, -1, 101):
        with pytest.raises(ProjectRuleError):
            service.set_progress(task, wrong, actor=actor)

    move(ctx, task)

    with pytest.raises(ProjectRuleError, match="terminada"):
        service.set_progress(task, 50, actor=actor)


def test_the_progress_of_a_task_with_subtasks_is_not_edited(ctx, project):
    task = new_task(ctx, project)
    new_task(ctx, project, parent=task)

    with pytest.raises(ProjectRuleError, match="se calcula solo"):
        service.set_progress(task, 50, actor=who(ctx, "tec"))


def test_blocking_needs_a_reason_and_ends_when_the_task_does(ctx, project):
    task = new_task(ctx, project)
    actor = who(ctx, "tec")

    with pytest.raises(ProjectRuleError, match="qué la bloquea"):
        service.block_task(task, "  ", actor=actor)

    service.block_task(task, "Falta la llave", actor=actor)
    assert task.bloqueada

    with pytest.raises(ProjectRuleError):
        service.block_task(task, "Otra vez", actor=actor)

    service.unblock_task(task, actor=actor)
    assert not task.bloqueada

    with pytest.raises(ProjectRuleError):
        service.unblock_task(task, actor=actor)

    service.block_task(task, "Falta la llave", actor=actor)
    move(ctx, task)
    assert not task.bloqueada
    assert events(project)[-1].contexto == {"bloqueo_levantado": "Falta la llave"}

    with pytest.raises(ProjectRuleError):
        service.block_task(task, "Tarde", actor=actor)


# --- Edición ----------------------------------------------------------------------------------


def test_editing_records_only_what_changed(ctx, project):
    task = new_task(ctx, project, fecha_fin="2026-11-12")
    assert update(ctx, task, titulo="Otro título", fecha_fin="") is True

    entry = events(project)[-1]
    assert entry.valor_anterior == {"titulo": "Revisar la red", "fecha_fin": "2026-11-12"}
    assert entry.valor_nuevo == {"titulo": "Otro título", "fecha_fin": None}
    assert task.version == 2


def test_saving_without_changes_does_nothing(ctx, project):
    task = new_task(ctx, project, to=("tec2",), estimacion="2,50")
    before = event_names(project)

    assert update(ctx, task) is False
    assert (event_names(project), task.version) == (before, 1)


def test_saving_over_a_change_by_someone_else_is_rejected(ctx, project):
    task = new_task(ctx, project)
    service.set_progress(task, 10, actor=who(ctx, "tec"))

    with pytest.raises(service.TaskConflictError):
        update(ctx, task, titulo="Otro", version=1)


def test_a_retired_type_stays_in_the_task_that_has_it(ctx, project):
    kind = db.session.scalar(db.select(TipoTarea).where(TipoTarea.codigo != "HITO"))
    task = new_task(ctx, project, tipo_id=str(kind.id))
    kind.activo = False
    db.session.commit()

    assert update(ctx, task, titulo="Otro") is True

    with pytest.raises(ProjectDataError):
        new_task(ctx, project, tipo_id=str(kind.id))


def test_two_people_saving_at_once_do_not_overwrite_each_other(app, team):
    with app.app_context():
        task = new_task(team, new_project(team, "tec", members=("tec2",)))
        task_id = task.id

    def save(key):
        def run():
            task = db.session.get(Tarea, task_id)
            service.update_task(
                task,
                {"titulo": f"De {key}"},
                actor=who(team, key),
                assignee_ids=[],
                expected_version=1,
            )

        return run

    results = run_in_threads(app, [save("tec"), save("tec2")], rule_errors=(ProjectRuleError,))

    with app.app_context():
        assert results.count("ok") == 1
        assert db.session.get(Tarea, task_id).version == 2


# --- Responsables -----------------------------------------------------------------------------


def test_changing_the_people_keeps_the_history(ctx, project):
    task = new_task(ctx, project, to=("tec2",))
    update(ctx, task, to=("tec",))

    assert assignees(task) == ["tec1"]
    entry = events(project)[-1]
    assert entry.valor_anterior == {"quitados": ["Valentina Pizarro"]}
    assert entry.valor_nuevo == {"agregados": ["Diego Soto"]}
    assert db.session.scalar(db.select(db.func.count(TareaResponsable.id))) == 2


def test_a_member_only_assigns_people_of_the_project(ctx, project):
    with pytest.raises(ProjectDataError) as error:
        new_task(ctx, project, by="tec2", to=("sup",))

    assert list(error.value.problems) == ["responsables"]


def test_whoever_manages_the_project_brings_new_people(ctx, project):
    task = new_task(ctx, project, to=("sup2",))

    assert assignees(task) == ["sup2"]
    assert roles_of(project)["sup2"] == "MIEMBRO"
    assert project_audit()[-1].accion == "PROYECTO_MIEMBRO_AGREGADO"
    assert notice_types(ctx, "sup2") == ["TAREA_ASIGNADA"]


def test_a_requester_is_never_assigned(ctx, project):
    with pytest.raises(ProjectDataError):
        new_task(ctx, project, to=("req",))


def test_the_database_admits_a_person_once_at_a_time(ctx, project):
    task = new_task(ctx, project, to=("tec2",))
    db.session.add(
        TareaResponsable(
            tarea_id=task.id,
            usuario_id=ctx["tec2"]["id"],
            asignado_por_usuario_id=ctx["tec"]["id"],
        )
    )

    with pytest.raises(IntegrityError):
        db.session.commit()

    db.session.rollback()


# --- Verificación -----------------------------------------------------------------------------


def test_the_checklist(ctx, project):
    task = new_task(ctx, project)
    actor = who(ctx, "tec")
    first = service.add_step(task, " Puestos de  recepción ", actor=actor)
    service.add_step(task, "Sala de reuniones", actor=actor)

    assert [(s.texto, s.orden, s.hecho) for s in task.pasos] == [
        ("Puestos de recepción", 1, False),
        ("Sala de reuniones", 2, False),
    ]
    assert service.set_step(task, first.id, True, actor=actor) is True
    assert service.set_step(task, first.id, True, actor=actor) is False

    service.remove_step(task, first.id, actor=actor)
    db.session.commit()
    assert [s.texto for s in task.pasos] == ["Sala de reuniones"]
    # Lo que se quitó sigue escrito en el historial, y nada de esto cambia la versión.
    assert events(project)[-1].valor_nuevo == {"paso_quitado": "Puestos de recepción"}
    assert task.version == 1

    with pytest.raises(ProjectRuleError):
        service.set_step(task, first.id, True, actor=actor)


@pytest.mark.parametrize("wrong", [None, "  ", "x" * 201])
def test_a_step_needs_a_text(ctx, project, wrong):
    with pytest.raises(ProjectRuleError):
        service.add_step(new_task(ctx, project), wrong, actor=who(ctx, "tec"))


def test_the_checklist_has_a_limit(ctx, project, monkeypatch):
    monkeypatch.setattr(service, "MAX_STEPS", 1)
    task = new_task(ctx, project)
    service.add_step(task, "Uno", actor=who(ctx, "tec"))

    with pytest.raises(ProjectRuleError, match="hasta 1"):
        service.add_step(task, "Dos", actor=who(ctx, "tec"))


# --- Solo lectura y permisos ------------------------------------------------------------------


@pytest.mark.parametrize("how", ["complete", "cancel", "archive"])
def test_the_tasks_of_a_closed_project_do_not_change(ctx, project, how):
    task = new_task(ctx, project)
    actor = who(ctx, "tec")

    if how == "archive":
        set_archived(project, True, actor=actor)
    else:
        finish(ctx, project, how)

    for operation in (
        lambda: new_task(ctx, project),
        lambda: update(ctx, task, titulo="Otro"),
        lambda: move(ctx, task),
        lambda: service.set_progress(task, 10, actor=actor),
        lambda: service.block_task(task, "Motivo", actor=actor),
        lambda: service.add_step(task, "Paso", actor=actor),
    ):
        with pytest.raises(ProjectRuleError):
            operation()

    # Seguir una tarea es de cada persona, no del proyecto.
    service.set_following(task, False, user=actor)


def test_who_creates_and_edits_tasks(ctx):
    project = team_project(ctx, "sup", members=("tec", "tec2"))
    own = new_task(ctx, project, by="tec")
    assigned = new_task(ctx, project, by="sup", to=("tec",))
    other = new_task(ctx, project, by="tec2")

    creators = {key for key in ctx if key != "group_id" and can_create_task(who(ctx, key), project)}
    assert creators == {"admin", "sup", "tec", "tec2"}

    def edits(key):
        return [can_edit_task(who(ctx, key), task) for task in (own, assigned, other)]

    assert edits("tec") == [True, True, False]
    assert edits("tec2") == [False, False, True]
    assert edits("sup") == edits("admin") == [True, True, True]
    assert edits("sup2") == edits("req") == [False, False, False]


def test_leaving_the_project_ends_the_right_to_edit(ctx, project):
    from src.workdesk.projects.members import remove_member

    task = new_task(ctx, project, by="tec2")
    remove_member(project, member_of(project, ctx, "tec2"), actor=who(ctx, "tec"))
    db.session.commit()

    assert not can_edit_task(who(ctx, "tec2"), task)
    join(ctx, project, "tec2")
    assert can_edit_task(who(ctx, "tec2"), task)
