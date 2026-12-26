"""Los proyectos de demostración (`seed-demo-projects`)."""

from collections import Counter
from datetime import timedelta

import pytest

from src.workdesk.extensions import db
from src.workdesk.formatting import local_day
from src.workdesk.models import (
    AdminAuditLog,
    Comment,
    Mencion,
    Notificacion,
    ProjectHistory,
    Proyecto,
    Tarea,
    TareaDependencia,
    TareaTicket,
    TaskCategory,
    Ticket,
    TicketHistory,
    User,
    VistaGuardada,
)
from src.workdesk.projects.service import ACTIONS, change_state
from src.workdesk.seeds import (
    DemoProjectsError,
    seed_demo_assets,
    seed_demo_groups,
    seed_demo_projects,
    seed_demo_tickets,
    seed_demo_users,
    seed_roles,
)
from src.workdesk.seeds.demo_assets_data import DEMO_ASSETS
from src.workdesk.seeds.demo_projects import _all_tasks
from src.workdesk.seeds.demo_projects_data import (
    CERTIFICATION,
    DEMO_PROJECTS,
    DEMO_TICKET_TASKS,
    DONE,
    INVENTORY,
    NETWORK,
    RENEWAL,
)
from src.workdesk.seeds.demo_tickets_data import DEMO_TICKETS
from src.workdesk.sla.work_calendar import resolve_work_calendar
from src.workdesk.tasks.dependencies import problem_of
from src.workdesk.tasks.dependency_changes import remove_dependency
from src.workdesk.tasks.scheduling import load_schedule
from src.workdesk.tasks.workdays import Workdays
from tests.conftest import NOW

ALL_TASKS = [task for item in DEMO_PROJECTS for task in _all_tasks(item.tasks)]
LINKS = sum(len(task.tickets) + len(task.assets) for task in ALL_TASKS)
WAITS = sum(len(task.waits) for task in ALL_TASKS)


def by_title() -> dict[str, Tarea]:
    return {task.titulo: task for task in db.session.scalars(db.select(Tarea))}


def project(item) -> Proyecto:
    return db.session.scalar(db.select(Proyecto).where(Proyecto.nombre == item.name))


@pytest.fixture()
def loaded(app, seeded):
    with app.app_context():
        seed_demo_assets(NOW)

        yield seed_demo_projects(NOW)


# --- Los datos -------------------------------------------------------------------------------


def test_the_data_points_to_tickets_and_assets_that_exist_and_repeats_no_title():
    tickets = {ticket.clave for ticket in DEMO_TICKETS}
    assets = {item.code for item in DEMO_ASSETS if item.retired is None}

    assert {key for task in ALL_TASKS for key in task.tickets} <= tickets
    assert {code for task in ALL_TASKS for code in task.assets} <= assets
    assert {item.ticket for item in DEMO_TICKET_TASKS} <= tickets

    for item in DEMO_PROJECTS:
        titles = [task.title for task in _all_tasks(item.tasks)]
        assert len(titles) == len(set(titles))


def test_what_already_happened_is_always_before_today():
    for item in DEMO_PROJECTS:
        assert item.created <= item.start < 0

        for task in _all_tasks(item.tasks):
            days = [day for day, *_ in (*task.moves, *task.comments)]
            days += [entry[0] for entry in (task.progress, task.blocked) if entry]
            assert all(item.created < day < 0 for day in days), task.title
            assert [day for day, _ in task.moves] == sorted(day for day, _ in task.moves)


# --- La carga --------------------------------------------------------------------------------


def test_it_loads_one_project_per_method_and_repeating_it_changes_nothing(loaded):
    audited = db.session.scalar(db.select(db.func.count(AdminAuditLog.id)))
    told = db.session.scalar(db.select(db.func.count(ProjectHistory.id)))
    second = seed_demo_projects(NOW)
    projects = db.session.scalars(db.select(Proyecto)).all()

    assert (loaded.created, loaded.skipped, loaded.warnings) == (4, 0, [])
    assert (loaded.tasks, loaded.linked) == (len(ALL_TASKS), LINKS)
    assert (loaded.ticket_tasks, loaded.dependencies) == (len(DEMO_TICKET_TASKS), WAITS)
    assert second.dependencies == 0
    assert (second.created, second.skipped, second.linked, second.ticket_tasks) == (0, 4, 0, 0)
    assert db.session.scalar(db.select(db.func.count(AdminAuditLog.id))) == audited
    assert db.session.scalar(db.select(db.func.count(ProjectHistory.id))) == told

    assert {p.metodologia for p in projects} == {"CLASICO", "KANBAN", "SCRUM", "PERSONAL"}
    assert {p.estado for p in projects} == {"EN_CURSO"}
    assert {p.nombre for p in projects if p.es_de_equipo} == {RENEWAL.name, NETWORK.name}
    assert [m.usuario.username for m in project(CERTIFICATION).miembros_vigentes] == [
        "valentina.pizarro"
    ]


def test_the_tasks_end_up_where_their_story_says(loaded):
    tasks = by_title()

    for item in ALL_TASKS:
        task = tasks[item.title]
        assert task.estado.nombre == (
            item.moves[-1][1] if item.moves else item.state or "Por hacer"
        )
        assert task.terminada == (bool(item.moves) and item.moves[-1][1] == DONE)
        assert task.bloqueada == (item.blocked is not None)
        assert [step.hecho for step in task.pasos] == [done for _, done in item.steps]
        assert {a.usuario.username for a in task.responsables_vigentes} == set(item.who)

    categories = Counter(task.estado.categoria for task in tasks.values() if task.proyecto_id)
    assert categories[TaskCategory.HECHA] and categories[TaskCategory.EN_CURSO]
    assert tasks["Entrega final a las sucursales"].es_hito


def test_every_date_belongs_to_the_story_and_not_to_the_load(loaded):
    clock = resolve_work_calendar().clock

    for entry in db.session.scalars(db.select(ProjectHistory)):
        assert entry.fecha_hora < NOW, entry.tipo_evento

    for task in db.session.scalars(db.select(Tarea).where(Tarea.proyecto_id.is_not(None))):
        moments = [task.fecha_creacion]
        moments += [a.fecha_asignacion for a in task.responsables_vigentes]
        moments += [task.fecha_modificacion] if task.fecha_modificacion else []
        assert max(moments) < NOW and min(moments) == task.fecha_creacion
        assert clock.is_workday(local_day(task.fecha_creacion))

        for planned in (task.fecha_inicio, task.fecha_fin):
            assert planned is None or clock.is_workday(planned)

        if task.terminada:
            assert task.fecha_inicio_real <= task.fecha_fin_real < local_day(NOW)
            # Nada termina antes que lo que contiene.
            assert all(child.fecha_fin_real <= task.fecha_fin_real for child in children(task))

    for item in db.session.scalars(db.select(Proyecto)):
        assert item.fecha_creacion < NOW - timedelta(days=20)
        assert item.fecha_inicio_real == item.fecha_inicio
        assert all(m.fecha_inicio == item.fecha_creacion for m in item.miembros_vigentes)


def children(task) -> list[Tarea]:
    return db.session.scalars(db.select(Tarea).where(Tarea.tarea_padre_id == task.id)).all()


def test_a_link_with_a_ticket_is_never_older_than_the_ticket(loaded):
    for link in db.session.scalars(db.select(TareaTicket)):
        assert link.ticket.fecha_creacion < link.fecha_vinculo <= NOW
        assert link.fecha_vinculo >= link.tarea.fecha_creacion

    events = db.session.scalars(
        db.select(TicketHistory).where(TicketHistory.tipo_evento.like("%TAREA%"))
    ).all()

    # Cada vínculo y cada tarea del ticket, más las dos que se terminaron.
    assert len(events) == sum(len(task.tickets) for task in ALL_TASKS) + len(DEMO_TICKET_TASKS) + 2
    assert all(event.fecha_hora <= NOW for event in events)


def test_the_conversation_has_its_mentions_but_leaves_no_notices(loaded):
    comments = db.session.scalars(db.select(Comment).where(Comment.tarea_id.is_not(None))).all()
    mentioned = {
        db.session.get(User, mention.usuario_id).username
        for mention in db.session.scalars(db.select(Mencion))
    }

    assert len(comments) == sum(len(task.comments) for task in ALL_TASKS)
    assert all(comment.fecha_creacion < NOW for comment in comments)
    assert mentioned == {"felipe.araya", "marcela.rojas"}
    assert not db.session.scalar(
        db.select(db.func.count(Notificacion.id)).where(Notificacion.tarea_id.is_not(None))
    )


def test_the_shared_views_open_with_the_fields_and_labels_of_their_project(loaded):
    views = {view.nombre: view for view in db.session.scalars(db.select(VistaGuardada))}
    renewal = project(RENEWAL)
    label = next(item for item in renewal.etiquetas if item.nombre == "Compras")
    site = next(item for item in renewal.campos if item.nombre == "Sede")

    assert set(views) == {view.name for item in DEMO_PROJECTS for view in item.views}
    assert all(view.compartida for view in views.values())
    assert views["Compras y entregas"].parametros["etiqueta"] == [str(label.id)]
    assert views["Compras y entregas"].parametros["agrupar"] == [site.clave]


def test_the_dependencies_hold_except_the_one_that_shows_a_problem(loaded):
    found = db.session.scalars(db.select(TareaDependencia)).all()
    problems = [item.sucesora.titulo for item in found if problem_of(item, Workdays())]

    assert len(found) == WAITS
    assert problems == ["Borrar los discos y dar de baja los equipos antiguos"]
    assert all(
        item.fecha_inicio == max(item.sucesora.fecha_creacion, item.predecesora.fecha_creacion)
        for item in found
    )


def test_the_renewal_shows_a_critical_path_and_a_fixed_date(app, loaded):
    renewal = project(RENEWAL)
    schedule = load_schedule(renewal, Workdays())
    tasks = db.session.scalars(
        db.select(Tarea).where(Tarea.proyecto_id == renewal.id).order_by(Tarea.fecha_fin)
    ).all()

    assert [task.titulo for task in tasks if schedule.slack(task.id) == 0][:2] == [
        "Preparar la imagen con los programas de cada área",
        "Renovar NB-0104 (bodega)",
    ]
    assert len(schedule.critical_links) == 4
    assert [task.titulo for task in tasks if task.fecha_fija] == ["Renovar PC-0201 (bodega)"]


def test_a_project_loaded_before_gets_its_dependencies_but_not_the_ones_somebody_removed(loaded):
    lead = db.session.scalar(db.select(User).where(User.username == RENEWAL.lead))
    kept, *lost = db.session.scalars(
        db.select(TareaDependencia).where(TareaDependencia.proyecto_id == project(RENEWAL).id)
    ).all()
    remove_dependency(kept, actor=lead)

    for item in lost:
        db.session.delete(item)

    db.session.commit()

    assert seed_demo_projects(NOW).dependencies == len(lost)


# --- Lo que falta, lo que ya estaba y lo que alguien cambió ------------------------------------


def test_without_tickets_or_assets_it_loads_and_explains_what_is_missing(app, seeded_catalogs):
    with app.app_context():
        seed_roles()
        seed_demo_users("ContraseñaDemo123!")
        seed_demo_groups()
        result = seed_demo_projects(NOW)

        assert (result.created, result.linked, result.ticket_tasks) == (4, 0, 0)
        assert ["seed-demo-tickets" in result.warnings[0], "seed-demo-assets" in result.warnings[1]] == [
            True,
            True,
        ]


def test_the_assets_loaded_later_are_linked_the_next_time(app, seeded):
    with app.app_context():
        first = seed_demo_projects(NOW)
        seed_demo_assets(NOW)
        second = seed_demo_projects(NOW)

        assert first.linked + second.linked == LINKS
        assert second.linked == sum(len(task.assets) for task in ALL_TASKS)


def test_a_finished_project_is_not_touched_again(loaded):
    lead = db.session.scalar(db.select(User).where(User.username == INVENTORY.lead))
    change_state(project(INVENTORY), ACTIONS["complete"], actor=lead)
    db.session.execute(db.delete(TareaTicket))
    db.session.commit()
    expected = sum(
        len(task.tickets)
        for item in DEMO_PROJECTS
        if item is not INVENTORY
        for task in _all_tasks(item.tasks)
    )

    assert seed_demo_projects(NOW).linked == expected


def test_loading_the_tickets_again_keeps_the_tasks_in_their_history(loaded):
    seed_demo_tickets(now=NOW + timedelta(days=3))
    tickets = db.session.scalars(
        db.select(Ticket).join(TareaTicket, TareaTicket.ticket_id == Ticket.id)
    ).all()

    assert tickets
    assert loaded.ticket_tasks == db.session.scalar(
        db.select(db.func.count(Tarea.id)).where(Tarea.ticket_id.is_not(None))
    )


def test_it_needs_the_demo_users_and_leaves_nothing_loaded(app, seeded_roles, seeded_catalogs):
    with app.app_context():
        with pytest.raises(DemoProjectsError, match="usuarios .* ejecuta antes seed-demo"):
            seed_demo_projects(NOW)

        seed_demo_users("ContraseñaDemo123!")

        with pytest.raises(DemoProjectsError, match="grupos .* ejecuta antes seed-demo"):
            seed_demo_projects(NOW)

        assert not db.session.scalar(db.select(db.func.count(Proyecto.id)))


def test_the_command_reports_and_refuses_production(app, seeded_catalogs):
    with app.app_context():
        seed_roles()
        seed_demo_users("ContraseñaDemo123!")
        seed_demo_groups()

    runner = app.test_cli_runner()
    result = runner.invoke(args=["seed-demo-projects"])

    assert result.exit_code == 0, result.output
    assert f"Proyectos demo creados: 4 (con {len(ALL_TASKS)} tareas)." in result.output

    app.config["APP_ENV"] = "production"
    result = runner.invoke(args=["seed-demo-projects"])

    assert result.exit_code != 0
    assert "producción" in result.output
