"""Las tareas de un ticket (docs/06, RN-195): lo que se puede hacer con ellas, la regla al resolver
y que el Solicitante no se entera."""

import re

import pytest
from sqlalchemy.exc import IntegrityError

from src.workdesk.configuration import value_of
from src.workdesk.extensions import db
from src.workdesk.models import EstadoTareaProyecto, StateAction, Tarea, TicketHistory
from src.workdesk.notifications.service import count_unread
from src.workdesk.projects.base import ProjectDataError
from src.workdesk.scheduler import run_task_notices
from src.workdesk.settings import PROJECTS_ENABLED
from src.workdesk.tickets.assignment import assign_technician
from src.workdesk.tickets.history import describe_history_changes
from src.workdesk.tickets.relations import mark_duplicate
from src.workdesk.tickets.service import TicketRuleError, list_ticket_history
from src.workdesk.tickets.tasks import (
    MAX_TICKET_TASKS,
    PendingTasksError,
    add_task,
    edit_task,
    list_ticket_tasks,
    remove_task,
    set_done,
)
from src.workdesk.tickets.versioning import TicketClosedError
from src.workdesk.users.service import change_role, deactivate_user
from tests import group_helpers, project_helpers
from tests.project_helpers import new_project, who
from tests.resolution_helpers import act, close_reason
from tests.task_helpers import assignees, notices
from tests.test_tasks_notices import at
from tests.test_tasks_screens import send, switch
from tests.ticket_helpers import (
    login,
    make_ticket,
    plain_text,
    run_in_threads,
    text,
    ticket_by_public_id,
)

people = group_helpers.people
team = project_helpers.team

Action = StateAction


@pytest.fixture()
def number(app, team, catalog):
    """Un ticket que pidió Lorena (`req`)."""
    return make_ticket(app, catalog, team["req"]["id"], requester_ids=[team["req"]["id"]])


@pytest.fixture()
def ctx(app, team, number):
    with app.app_context():
        yield team


def add(team, number, title="Pedir el repuesto", *, by="tec", to=None, due=None) -> Tarea:
    task = add_task(
        ticket_by_public_id(number),
        {"titulo": title, "fecha_fin": due},
        assignee_id=None if to is None else team[to]["id"],
        actor=who(team, by),
    )
    db.session.commit()

    return task


def finish(team, number, task, done=True, by="tec"):
    set_done(ticket_by_public_id(number), task.public_id, done, actor=who(team, by))
    db.session.commit()


def change(team, number, task, *, title=None, to=None, due=None, version=None) -> bool:
    changed = edit_task(
        ticket_by_public_id(number),
        task.public_id,
        {"titulo": title or task.titulo, "fecha_fin": due},
        assignee_id=None if to is None else team[to]["id"],
        actor=who(team, "tec"),
        expected_version=version or task.version,
    )
    db.session.commit()

    return changed


def switch_module(app, on: bool):
    app.config["PROJECTS_ENABLED"] = on


def lines(number, viewer) -> list:
    return [
        (entry.tipo_evento, describe_history_changes(entry))
        for entry in list_ticket_history(ticket_by_public_id(number), viewer)
        if entry.tipo_evento.startswith("TAREA_")
    ]


# --- Agregar, editar, terminar y quitar ---------------------------------------------------------


def test_the_life_of_a_task_is_told_only_to_the_staff(ctx, number):
    before = ticket_by_public_id(number).version
    task = add(ctx, number, to="tec2", due="2026-12-28")
    change(ctx, number, task, title="Pedir la fuente", due="2026-12-30")
    finish(ctx, number, task)
    finish(ctx, number, task)
    finish(ctx, number, task, done=False)
    remove_task(ticket_by_public_id(number), task.public_id, actor=who(ctx, "tec"))
    db.session.commit()

    assert lines(number, who(ctx, "tec")) == [
        (
            "TAREA_AGREGADA",
            ["Tarea: «Pedir el repuesto»", "Responsable: Valentina Pizarro", "Fecha: 28-12-2026"],
        ),
        (
            "TAREA_MODIFICADA",
            [
                "Tarea: «Pedir la fuente»",
                "Título: «Pedir el repuesto» → «Pedir la fuente»",
                "Responsable: «Valentina Pizarro» → —",
                "Fecha: «28-12-2026» → «30-12-2026»",
            ],
        ),
        # Marcarla dos veces no cuenta dos veces.
        ("TAREA_TERMINADA", ["Tarea: «Pedir la fuente»"]),
        ("TAREA_REABIERTA", ["Tarea: «Pedir la fuente»"]),
        ("TAREA_QUITADA", ["Tarea: «Pedir la fuente»"]),
    ]
    assert lines(number, who(ctx, "req")) == []
    assert list_ticket_tasks(ticket_by_public_id(number)) == []
    # Quitarla no la borra, y nada de esto cambia el ticket.
    assert db.session.get(Tarea, task.id).activo is False
    assert ticket_by_public_id(number).version == before


def test_the_real_end_date_follows_the_mark(ctx, number):
    task = add(ctx, number)
    finish(ctx, number, task)
    assert task.fecha_fin_real is not None

    finish(ctx, number, task, done=False)
    assert task.fecha_fin_real is None


def test_what_is_not_valid(ctx, number):
    ticket = ticket_by_public_id(number)
    actor = who(ctx, "tec")

    for raw, field in (
        ({"titulo": "  "}, "titulo"),
        ({"titulo": "x" * 201}, "titulo"),
        ({"titulo": "Bien", "fecha_fin": "31-02-2026"}, "fecha_fin"),
    ):
        with pytest.raises(ProjectDataError) as error:
            add_task(ticket, raw, assignee_id=None, actor=actor)

        assert list(error.value.problems) == [field]

    # Solo el personal con la cuenta activa.
    deactivate_user(who(ctx, "tec2"), actor=who(ctx, "admin"))
    db.session.commit()

    for key in ("req", "tec2"):
        with pytest.raises(ProjectDataError):
            add_task(ticket, {"titulo": "Bien"}, assignee_id=ctx[key]["id"], actor=actor)

    with pytest.raises(TicketRuleError):
        set_done(ticket, 999999, True, actor=actor)


def test_there_is_a_limit_per_ticket(ctx, number):
    for index in range(MAX_TICKET_TASKS):
        task = add_task(
            ticket_by_public_id(number),
            {"titulo": f"Paso {index}"},
            assignee_id=None,
            actor=who(ctx, "tec"),
        )

    with pytest.raises(TicketRuleError):
        add(ctx, number)

    db.session.rollback()
    assert task.public_id


def test_editing_what_another_person_changed_saves_nothing(ctx, number):
    task = add(ctx, number)
    seen = task.version
    assert change(ctx, number, task, title="Llamar al proveedor")
    assert not change(ctx, number, task)

    with pytest.raises(TicketRuleError):
        change(ctx, number, task, title="Otra cosa", version=seen)


def test_an_inactive_person_keeps_the_task_when_it_is_edited(ctx, number):
    task = add(ctx, number, to="tec2")
    deactivate_user(who(ctx, "tec2"), actor=who(ctx, "admin"))
    db.session.commit()

    assert change(ctx, number, task, title="Otro título", to="tec2")
    assert assignees(task) == [ctx["tec2"]["username"]]


def test_whoever_leaves_the_staff_leaves_the_pending_ones(ctx, number):
    pending = add(ctx, number, to="tec2")
    done = add(ctx, number, "Ya hecha", to="tec2")
    finish(ctx, number, done)
    change_role(who(ctx, "tec2"), "SOLICITANTE", actor=who(ctx, "admin"))
    db.session.commit()

    assert assignees(pending) == []
    assert assignees(done) == [ctx["tec2"]["username"]]
    assert lines(number, who(ctx, "tec"))[-1] == (
        "TAREA_MODIFICADA",
        ["Tarea: «Pedir el repuesto»", "Responsable: «Valentina Pizarro» → —"],
    )


@pytest.mark.parametrize(
    "values",
    [
        {"avance": 10},
        {"descripcion": "No va"},
        {"motivo_bloqueo": "No va"},
        {"fecha_fija": True},
        {"ticket_id": None},
        {"hecha": True, "activo": False, "proyecto_id": 1},
    ],
)
def test_the_database_keeps_ticket_and_project_tasks_apart(ctx, number, values):
    task = add(ctx, number)

    for name, value in values.items():
        setattr(task, name, value)

    with pytest.raises(IntegrityError):
        db.session.flush()

    db.session.rollback()


def test_a_project_task_uses_none_of_it(ctx):
    project = new_project(ctx)
    state = db.session.scalar(
        db.select(EstadoTareaProyecto.id).where(EstadoTareaProyecto.proyecto_id == project.id)
    )

    for wrong in ({"hecha": True}, {"activo": False}, {"estado_id": None}):
        values = {"estado_id": state, **wrong}
        db.session.add(
            Tarea(
                titulo="x",
                proyecto_id=project.id,
                posicion=1,
                usuario_creacion_id=ctx["tec"]["id"],
                **values,
            )
        )

        with pytest.raises(IntegrityError):
            db.session.flush()

        db.session.rollback()


# --- La regla al resolver -----------------------------------------------------------------------


def start(team, number):
    act(number, team["tec"]["id"], Action.INICIAR)


def test_a_ticket_with_pending_tasks_is_not_resolved(ctx, number):
    start(ctx, number)
    first, second = add(ctx, number), add(ctx, number, "Probar con Lorena")

    with pytest.raises(PendingTasksError) as error:
        act(number, ctx["tec"]["id"], Action.RESOLVER)

    assert str(error.value) == (
        "Este ticket todavía no se puede resolver. Quedan 2 tareas pendientes: «Pedir el "
        "repuesto», «Probar con Lorena». Termínalas o quítalas e inténtalo de nuevo."
    )
    db.session.rollback()
    finish(ctx, number, first)

    with pytest.raises(PendingTasksError, match="Queda 1 tarea pendiente: «Probar con Lorena»"):
        act(number, ctx["tec"]["id"], Action.RESOLVER)

    db.session.rollback()
    remove_task(ticket_by_public_id(number), second.public_id, actor=who(ctx, "tec"))

    assert act(number, ctx["tec"]["id"], Action.RESOLVER).codigo == "RESUELTO"


def test_the_message_names_only_the_first_ones(ctx, number):
    start(ctx, number)

    for name in "abcde":
        add(ctx, number, name)

    with pytest.raises(PendingTasksError, match="«a», «b», «c» y 2 más"):
        act(number, ctx["tec"]["id"], Action.RESOLVER)


def test_closing_directly_is_the_same_unless_the_work_was_not_done(ctx, number):
    start(ctx, number)
    add(ctx, number)

    with pytest.raises(PendingTasksError, match="todavía no se puede cerrar"):
        act(number, ctx["tec"]["id"], Action.CIERRE_DIRECTO)

    db.session.rollback()
    state = act(
        number,
        ctx["tec"]["id"],
        Action.CIERRE_DIRECTO,
        close_reason_id=close_reason("CANCELACION").id,
    )

    assert state.codigo == "CERRADO"


def test_a_duplicate_is_closed_with_its_tasks_pending(app, ctx, number, catalog):
    main = make_ticket(app, catalog, ctx["req"]["id"])
    add(ctx, number)
    ticket = ticket_by_public_id(number)
    mark_duplicate(
        ticket,
        main,
        actor=who(ctx, "tec"),
        expected_version=ticket.version,
    )
    db.session.commit()

    assert ticket_by_public_id(number).estado.codigo == "CERRADO"


def test_with_the_module_off_the_tasks_do_not_stop_anything(app, ctx, number):
    start(ctx, number)
    add(ctx, number)
    switch_module(app, False)
    assert not value_of(PROJECTS_ENABLED)

    assert act(number, ctx["tec"]["id"], Action.RESOLVER).codigo == "RESUELTO"


def test_the_tasks_of_a_finished_ticket_do_not_change(ctx, number):
    start(ctx, number)
    task = add(ctx, number)
    finish(ctx, number, task)
    act(number, ctx["tec"]["id"], Action.RESOLVER)

    for operation in (
        lambda: add(ctx, number),
        lambda: finish(ctx, number, task, done=False),
        lambda: change(ctx, number, task, title="Otra"),
        lambda: remove_task(ticket_by_public_id(number), task.public_id, actor=who(ctx, "tec")),
    ):
        with pytest.raises(TicketRuleError, match="El ticket está resuelto"):
            operation()

        db.session.rollback()

    act(number, ctx["sup"]["id"], Action.CIERRE_EXCEPCIONAL, text="Sin respuesta")

    with pytest.raises(TicketClosedError):
        add(ctx, number)

    db.session.rollback()
    act(number, ctx["tec"]["id"], Action.REABRIR)
    finish(ctx, number, task, done=False)

    assert not task.hecha


def test_nobody_resolves_it_while_a_task_is_being_added(app, ctx, number):
    """Las dos a la vez: pase lo que pase primero, nunca queda resuelto con algo pendiente."""
    start(ctx, number)
    db.session.remove()

    outcomes = run_in_threads(
        app,
        [
            lambda: add(ctx, number),
            lambda: act(number, ctx["tec"]["id"], Action.RESOLVER),
        ],
    )
    db.session.remove()
    ticket = ticket_by_public_id(number)
    resolved = ticket.estado.codigo == "RESUELTO"

    assert len(outcomes) == 2
    assert resolved != bool(list_ticket_tasks(ticket))


# --- Los avisos ---------------------------------------------------------------------------------


def scan(day):
    announced, failures = run_task_notices(at(day))
    assert failures == 0

    return announced


def test_the_notices_of_a_ticket_task(ctx, number):
    task = add(ctx, number, to="tec2", due="2026-11-16")
    label = f"La tarea {task.codigo} «Pedir el repuesto» del ticket #{number}"

    assert scan("2026-11-13") == 1
    assert scan("2026-11-17") == 1
    assert [n.mensaje for n in notices(ctx, "tec2")] == [
        f"Diego Soto te asignó la tarea {task.codigo} «Pedir el repuesto» del ticket #{number}.",
        f"{label} vence el 16-11-2026.",
        f"{label} venció el 16-11-2026 sin terminar.",
    ]
    assert {n.ticket.public_id for n in notices(ctx, "tec2")} == {number}


def test_without_anyone_in_charge_the_technicians_of_the_ticket_know(ctx, number):
    assign_technician(
        ticket_by_public_id(number), ctx["tec2"]["id"], actor=who(ctx, "sup")
    )
    db.session.commit()
    already = len(notices(ctx, "tec2"))
    add(ctx, number, due="2026-11-16")

    assert scan("2026-11-17") == 1
    assert len(notices(ctx, "tec2")) == already + 1


@pytest.mark.parametrize("ending", ["done", "removed", "closed"])
def test_what_is_over_is_not_announced(ctx, number, ending):
    task = add(ctx, number, to="tec2", due="2026-11-16")

    if ending == "done":
        finish(ctx, number, task)
    elif ending == "removed":
        remove_task(ticket_by_public_id(number), task.public_id, actor=who(ctx, "tec"))
        db.session.commit()
    else:
        act(
            number,
            ctx["tec"]["id"],
            Action.CIERRE_DIRECTO,
            close_reason_id=close_reason("CANCELACION").id,
        )

    assert scan("2026-11-17") == 0


def test_the_requester_hears_nothing(ctx, number):
    task = add(ctx, number, to="tec2", due="2026-11-16")
    finish(ctx, number, task)
    scan("2026-11-17")

    assert count_unread(who(ctx, "req")) == 0


# --- Las pantallas ------------------------------------------------------------------------------


@pytest.fixture()
def task(app, team, number):
    """El número de una tarea de Valentina (`tec2`)."""
    with app.app_context():
        return add(team, number, to="tec2", due="2026-11-16").public_id


def test_the_card_and_every_form(client, team, number):
    login(client, team["tec"])
    base = f"/tickets/{number}"
    assert "Divide el trabajo del ticket" in plain_text(client.get(base))

    page = send(client, f"{base}/tasks/new", titulo="", responsable="", fecha_fin="mañana")
    assert "Escribe el título de la tarea." in text(page)
    assert "Escribe una fecha válida." in text(page)

    page = send(
        client,
        f"{base}/tasks/new",
        titulo="Pedir el repuesto",
        responsable=str(team["tec2"]["id"]),
        fecha_fin="2026-11-16",
    )
    assert "Tarea agregada." in text(page)
    assert "Tareas 0 de 1 hecha" in plain_text(page)
    number_of = re.search(r"/tasks/(\d+)/done", page.get_data(as_text=True)).group(1)
    url = f"{base}/tasks/{number_of}"

    form = client.get(f"{url}/edit").get_data(as_text=True)
    assert 'value="Pedir el repuesto"' in form
    version = re.search(r'name="version" value="(\d+)"', form).group(1)
    page = send(client, f"{url}/edit", titulo="Pedir la fuente", responsable="", version=version)
    assert "La tarea se actualizó." in text(page)

    page = send(client, f"{url}/done", valor="si")
    assert "Tareas 1 de 1 hecha" in plain_text(page)

    assert "dejará de mostrarse" in text(client.get(f"{url}/remove"))
    assert "Tarea quitada del ticket." in text(send(client, f"{url}/remove"))
    assert client.get(f"{url}/edit").status_code == 404


def test_resolving_explains_what_is_missing(app, client, team, number, task):
    with app.app_context():
        start(team, number)

    login(client, team["tec"])
    page = client.get(f"/tickets/{number}/status/resolve", follow_redirects=True)

    assert "Este ticket todavía no se puede resolver. Queda 1 tarea pendiente" in text(page)

    # Un formulario que ya estaba abierto llega a la misma respuesta.
    page = send(client, f"/tickets/{number}/status/close", version="2")
    assert "Este ticket todavía no se puede cerrar" in text(page)


def test_the_requester_sees_none_of_it(app, client, team, number, task):
    login(client, team["req"])
    page = client.get(f"/tickets/{number}")

    assert page.status_code == 200
    assert "Pedir el repuesto" not in text(page)
    assert 'id="tareas"' not in text(page)
    assert 'id="proyecto"' not in text(page)

    for path in ("tasks/new", f"tasks/{task}/edit", f"tasks/{task}/remove", "project-tasks"):
        assert client.get(f"/tickets/{number}/{path}").status_code == 403

    assert client.post(f"/tickets/{number}/tasks/{task}/done").status_code == 403
    # Tampoco por su número.
    assert client.get(f"/tasks/{task}").status_code == 403


def test_with_the_module_off_there_is_nothing_to_see(app, client, team, number, task):
    switch_module(app, False)
    login(client, team["tec"])

    assert 'id="tareas"' not in text(client.get(f"/tickets/{number}"))
    assert client.get(f"/tickets/{number}/tasks/new").status_code == 404
    assert client.get(f"/tickets/{number}/project-tasks").status_code == 404
    assert client.get("/my-tasks").status_code == 404


def test_the_task_lives_in_its_ticket(client, team, catalog, app, number, task):
    login(client, team["tec"])
    response = client.get(f"/tasks/{task}")

    assert response.status_code == 302
    assert response.location == f"/tickets/{number}#tareas"

    # Las rutas de las tareas de proyecto no la conocen, ni las de otro ticket.
    for path in ("edit", "panel", "links", "fields/status"):
        assert client.get(f"/tasks/{task}/{path}").status_code == 404

    other = make_ticket(app, catalog, team["req"]["id"])
    assert client.get(f"/tickets/{other}/tasks/{task}/edit").status_code == 404
    assert send(client, f"/tickets/{other}/tasks/{task}/done", valor="si").status_code == 404


def test_its_notice_opens_the_ticket(app, client, team, number, task):
    switch(client, team["tec2"])

    with app.app_context():
        notice = notices(team, "tec2")[0].id

    assert client.post(f"/notifications/{notice}/open").location == f"/tickets/{number}#tareas"


def test_a_finished_ticket_shows_its_tasks_without_buttons(app, client, team, number, task):
    with app.app_context():
        start(team, number)
        finish(team, number, db.session.scalar(db.select(Tarea)))
        act(number, team["tec"]["id"], Action.RESOLVER)

    login(client, team["tec"])
    page = text(client.get(f"/tickets/{number}"))

    assert "Pedir el repuesto" in page
    assert f"/tasks/{task}/done" not in page
    assert f"/tickets/{number}/tasks/new" not in page


def test_no_event_of_a_task_is_public(app, ctx, number):
    task = add(ctx, number)
    finish(ctx, number, task)
    entries = db.session.scalars(
        db.select(TicketHistory).where(TicketHistory.tipo_evento.like("TAREA_%"))
    ).all()

    assert len(entries) == 2
    assert {entry.visibilidad for entry in entries} == {"INTERNO"}
