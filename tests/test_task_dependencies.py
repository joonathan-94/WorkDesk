"""Las dependencias entre tareas (docs/06, RN-203)."""

import re
from dataclasses import replace
from datetime import date
from types import SimpleNamespace

import pytest
from sqlalchemy.exc import IntegrityError

from src.workdesk.extensions import db
from src.workdesk.models import (
    DependencyType,
    ProjectEvent,
    TareaDependencia,
    TaskCategory,
)
from src.workdesk.projects.base import ProjectRuleError
from src.workdesk.projects.history import describe
from src.workdesk.projects.service import set_archived
from src.workdesk.tasks import service
from src.workdesk.tasks.dependencies import (
    list_dependencies,
    problem_of,
    wait_text,
)
from src.workdesk.tasks.dependency_changes import (
    add_dependency,
    find_tasks,
    remove_dependency,
    suggestions,
    update_dependency,
)
from src.workdesk.tasks.workdays import Workdays
from src.workdesk.worktime import DEMO_CALENDAR, BusinessClock
from tests import group_helpers, project_helpers
from tests.project_helpers import join, new_project, who
from tests.task_helpers import (
    events,
    load_project,
    load_task,
    move,
    new_task,
)
from tests.test_tasks_screens import send, switch
from tests.ticket_helpers import login, plain_text, run_in_threads, text

people = group_helpers.people
team = project_helpers.team

FI, II, FF, IF = (kind.value for kind in DependencyType)


@pytest.fixture()
def ctx(app, team):
    with app.app_context():
        yield team


@pytest.fixture()
def project(ctx):
    """El proyecto privado de Diego (`tec`), con Valentina (`tec2`) como Miembro."""
    return new_project(ctx, "tec", members=("tec2",))


def wait_for(team, task, other, kind=FI, days="0") -> TareaDependencia:
    """`task` espera a `other`."""
    found = add_dependency(task, other, kind, days, actor=who(team, "tec"))
    db.session.commit()

    return found


def listed(task):
    return list_dependencies(task, Workdays())


def refused(match, operation):
    with pytest.raises(ProjectRuleError, match=match):
        operation()

    db.session.rollback()


def several(team, project, *titles) -> list:
    return [new_task(team, project, title) for title in titles]


# --- Agregar, cambiar y quitar ------------------------------------------------------------------


def test_each_side_tells_the_same_dependency_with_its_own_words(ctx, project):
    buy, install = several(ctx, project, "Comprar", "Instalar")
    version = install.version
    wait_for(ctx, install, buy, days="3")

    (before,), after = listed(install)
    assert (before.other, before.phrase) == (buy, "Empieza cuando termina, 3 días después")
    assert after == []

    before, (after,) = listed(buy)
    assert (after.other, after.phrase) == (install, "Empieza cuando esta termina, 3 días después")
    assert before == []
    # Es aditivo: no estorba a quien edita la tarea.
    assert install.version == version


@pytest.mark.parametrize(
    ("days", "expected"),
    [(0, ""), (1, ", 1 día después"), (5, ", 5 días después"), (-1, ", 1 día antes"), (-2, ", 2 días antes")],
)
def test_the_waiting_days_are_told_with_words(days, expected):
    assert wait_text(days) == expected


def test_changing_and_removing_keep_what_there_was(ctx, project):
    buy, install = several(ctx, project, "Comprar", "Instalar")
    actor = who(ctx, "tec")
    first = wait_for(ctx, install, buy)

    assert update_dependency(first, FI, "0", actor=actor) is None
    changed = update_dependency(first, II, "-2", actor=actor)
    db.session.commit()

    (row,), _after = listed(install)
    second = row.dependency
    assert second is changed
    assert (second.tipo, second.dias_espera) == (II, -2)
    assert first.fecha_fin >= first.fecha_inicio and first.quitada_por_usuario_id == actor.id

    # Quien tenía abierta la anterior se entera de que ya no está.
    refused("ya no existe", lambda: update_dependency(first, FF, "0", actor=who(ctx, "tec")))
    refused("ya no existe", lambda: remove_dependency(first, actor=who(ctx, "tec")))

    remove_dependency(second, actor=who(ctx, "tec"))
    db.session.commit()

    assert listed(install) == ([], [])
    assert db.session.scalar(db.select(db.func.count(TareaDependencia.id))) == 2
    told = [(e.tipo_evento, e.tarea_id, describe(e)) for e in events(project)[-3:]]
    code = f"{buy.codigo} Comprar"
    assert told == [
        (
            ProjectEvent.DEPENDENCIA_AGREGADA,
            install.id,
            [f"Dependencia: Empieza cuando termina {code}"],
        ),
        (
            ProjectEvent.DEPENDENCIA_CAMBIADA,
            install.id,
            [f"Dependencia: Empieza cuando termina {code} → Empieza junto con {code}, 2 días antes"],
        ),
        (
            ProjectEvent.DEPENDENCIA_QUITADA,
            install.id,
            [f"Dependencia: Empieza junto con {code}, 2 días antes"],
        ),
    ]

    # Y se puede volver a poner.
    wait_for(ctx, install, buy)


@pytest.mark.parametrize(
    ("kind", "days"),
    [(None, "0"), ("XX", "0"), (FI, "tres"), (FI, "1,5"), (FI, "366"), (FI, "-61"), (FI, "9" * 40)],
)
def test_what_does_not_make_sense_is_refused(ctx, project, kind, days):
    buy, install = several(ctx, project, "Comprar", "Instalar")

    refused(".", lambda: wait_for(ctx, install, buy, kind, days))
    assert listed(install) == ([], [])


def test_empty_days_are_none(ctx, project):
    buy, install = several(ctx, project, "Comprar", "Instalar")

    assert wait_for(ctx, install, buy, days=" ").dias_espera == 0


def test_what_a_dependency_cannot_join(ctx, project):
    phase, task, dropped = several(ctx, project, "Fase", "Tarea", "Descartada")
    inside = new_task(ctx, project, "Dentro", parent=phase)
    foreign = new_task(ctx, new_project(ctx, "tec", nombre="Otro"), "Ajena")
    move(ctx, dropped, TaskCategory.CANCELADA)

    refused("a sí misma", lambda: wait_for(ctx, task, task))
    refused("otro proyecto", lambda: wait_for(ctx, task, foreign))
    refused("cancelada", lambda: wait_for(ctx, task, dropped))
    refused("tiene subtareas", lambda: wait_for(ctx, task, phase))
    refused("tiene subtareas", lambda: wait_for(ctx, phase, task))

    wait_for(ctx, task, inside)
    refused("ya espera a", lambda: wait_for(ctx, task, inside, II))
    # Con dependencias, no se divide: sus fechas pasarían a depender de lo de adentro.
    assert "tiene dependencias" in service.subtask_blocker(task)
    refused("tiene dependencias", lambda: new_task(ctx, project, parent=inside))


def test_a_circle_is_refused_and_told(ctx, project):
    a, b, c, d = several(ctx, project, "A", "B", "C", "D")
    wait_for(ctx, b, a)
    wait_for(ctx, c, b, II)
    wait_for(ctx, d, a)

    refused(
        re.escape(f"{c.codigo} → {a.codigo} → {b.codigo} → {c.codigo}."),
        lambda: wait_for(ctx, a, c, FF),
    )
    refused("en círculo", lambda: wait_for(ctx, a, b))

    # Dos caminos al mismo lugar no son un círculo.
    wait_for(ctx, d, c)

    # Una que se quitó ya no cierra ninguno.
    (row,), _after = listed(b)
    remove_dependency(row.dependency, actor=who(ctx, "tec"))
    db.session.commit()
    wait_for(ctx, a, c)


def test_two_people_at_once_do_not_close_a_circle(app, team):
    with app.app_context():
        project = new_project(team, "tec")
        a, b = (task.public_id for task in several(team, project, "A", "B"))

    outcomes = run_in_threads(
        app,
        [
            lambda: wait_for(team, load_task(a), load_task(b)),
            lambda: wait_for(team, load_task(b), load_task(a)),
        ],
        rule_errors=(ProjectRuleError,),
    )

    assert sorted(outcome == "ok" for outcome in outcomes) == [False, True]


def test_the_database_also_keeps_the_rules(ctx, project):
    a, b = several(ctx, project, "A", "B")
    other = new_task(ctx, new_project(ctx, "tec", nombre="Otro"), "Ajena")
    good = {
        "proyecto_id": project.id,
        "predecesora_id": a.id,
        "sucesora_id": b.id,
        "tipo": FI,
        "agregada_por_usuario_id": ctx["tec"]["id"],
    }
    wait_for(ctx, b, a)

    for wrong in (
        {},
        {"sucesora_id": a.id},
        {"predecesora_id": other.id},
        {"predecesora_id": b.id, "sucesora_id": a.id, "tipo": "XX"},
        {"predecesora_id": b.id, "sucesora_id": a.id, "dias_espera": 366},
    ):
        db.session.add(TareaDependencia(**good | wrong))

        with pytest.raises(IntegrityError):
            db.session.flush()

        db.session.rollback()


def test_a_finished_project_does_not_change(ctx, project):
    a, b = several(ctx, project, "A", "B")
    found = wait_for(ctx, b, a)
    set_archived(project, True, actor=who(ctx, "tec"))
    db.session.commit()

    refused(".", lambda: wait_for(ctx, a, b))
    refused(".", lambda: remove_dependency(found, actor=who(ctx, "tec")))


# --- Cuándo no se cumple ------------------------------------------------------------------------


@pytest.fixture()
def workdays():
    """De lunes a viernes, con el miércoles 11 de noviembre de 2026 feriado."""
    counter = Workdays()
    calendar = replace(DEMO_CALENDAR, feriados=(date(2026, 11, 11),))
    counter.__dict__["_clock"] = BusinessClock(calendar, None)

    return counter


def test_moving_by_workdays_skips_weekends_and_holidays(workdays):
    monday, friday = date(2026, 11, 9), date(2026, 11, 13)

    assert workdays.length(monday, friday) == 4
    assert workdays.between(friday, monday) == -3
    # Tres días después del comienzo del lunes: el martes, el jueves y, ya pasado, el viernes.
    assert workdays.moved(monday, 3) == friday
    assert workdays.moved(friday, -3) == monday
    assert workdays.starting(date(2026, 11, 14)) == date(2026, 11, 16)
    assert workdays.ending(date(2026, 11, 16)) == friday


def planned(start, end, category=TaskCategory.POR_HACER, code="T-1", milestone=False):
    def day(number):
        return None if number is None else date(2026, 11, number)

    return SimpleNamespace(
        codigo=code,
        fecha_inicio=day(start),
        fecha_fin=day(end),
        es_hito=milestone,
        estado=SimpleNamespace(categoria=category),
        terminada=category in (TaskCategory.HECHA, TaskCategory.CANCELADA),
    )


def told(workdays, before, kind, after, days=0) -> str | None:
    """La fecha que pide el aviso, o None si se cumple."""
    problem = problem_of(
        SimpleNamespace(predecesora=before, sucesora=after, tipo=kind, dias_espera=days), workdays
    )

    return problem and re.search(r"debería ser el (\d\d)-11", problem).group(1)


# Noviembre de 2026: el 9 es lunes, el 11 es feriado y el 14 y el 15, fin de semana.
@pytest.mark.parametrize(
    ("before", "kind", "after", "days", "expected"),
    [
        # Empieza cuando termina: al día siguiente, aunque sea sábado; nunca el mismo día.
        ((9, 13), FI, (16, 20), 0, None),
        ((9, 13), FI, (14, 20), 0, None),
        ((9, 13), FI, (13, 20), 0, "16"),
        ((9, 10), FI, (12, 20), 0, None),
        ((9, 10), FI, (10, 20), 0, "12"),
        # Con días de espera, y antes de tiempo.
        ((9, 13), FI, (17, 20), 1, None),
        ((9, 13), FI, (16, 20), 1, "17"),
        ((9, 13), FI, (12, 20), -2, None),
        ((9, 13), FI, (10, 20), -2, "12"),
        # Empieza junto con: el mismo día o después.
        ((9, 20), II, (9, 13), 0, None),
        ((10, 20), II, (9, 13), 0, "10"),
        ((9, 20), II, (10, 13), 2, "12"),
        # Termina junto con.
        ((9, 13), FF, (9, 13), 0, None),
        ((9, 13), FF, (9, 12), 0, "13"),
        ((9, 13), FF, (9, 13), 1, "16"),
        # Termina cuando empieza: el último día laboral antes.
        ((16, 20), IF, (9, 13), 0, None),
        ((16, 20), IF, (9, 12), 0, "13"),
        # Sin la fecha que hace falta no se sabe.
        ((9, None), FI, (9, 13), 0, None),
        ((9, 13), FI, (None, 13), 0, None),
        ((None, 13), II, (9, 13), 0, None),
    ],
)
def test_when_a_dependency_is_not_met(workdays, before, kind, after, days, expected):
    assert told(workdays, planned(*before), kind, planned(*after), days) == expected


@pytest.mark.parametrize(
    ("before", "kind", "after", "expected"),
    [
        # Un hito ocurre el mismo día en que termina la última tarea de la que depende.
        (planned(9, 13), FI, planned(None, 13, milestone=True), None),
        (planned(9, 13), FI, planned(None, 12, milestone=True), "13"),
        (planned(9, 13), II, planned(None, 9, milestone=True), None),
        # Lo que viene después de un hito empieza al día siguiente.
        (planned(None, 13, milestone=True), FI, planned(16, 20), None),
        (planned(None, 13, milestone=True), FI, planned(13, 20), "16"),
        (planned(None, 13, milestone=True), II, planned(13, 20), None),
    ],
)
def test_a_milestone_is_the_end_of_its_day(workdays, before, kind, after, expected):
    assert told(workdays, before, kind, after) == expected


def real(workdays, before, kind, after) -> str | None:
    return problem_of(
        SimpleNamespace(
            predecesora=planned(9, 13, before, "T-1"),
            sucesora=planned(9, 13, after, "T-2"),
            tipo=kind,
            dias_espera=0,
        ),
        workdays,
    )


def test_what_really_happened_counts_more_than_the_plan(workdays):
    todo, doing, done, dropped = (
        TaskCategory.POR_HACER, TaskCategory.EN_CURSO, TaskCategory.HECHA, TaskCategory.CANCELADA
    )

    assert real(workdays, doing, FI, doing) == "T-2 ya empezó y T-1 todavía no termina."
    assert real(workdays, todo, II, doing) == "T-2 ya empezó y T-1 todavía no empieza."
    assert real(workdays, doing, FF, done) == "T-2 ya terminó y T-1 todavía no termina."
    assert real(workdays, todo, IF, done) == "T-2 ya terminó y T-1 todavía no empieza."
    assert real(workdays, doing, II, doing) is None

    # Las fechas se pisan, pero la primera ya terminó o se canceló: no hay nada que esperar.
    for before in (done, dropped):
        assert real(workdays, before, FI, todo) is None
        assert real(workdays, before, FI, doing) is None

    assert real(workdays, todo, FI, dropped) is None


def test_starting_ahead_of_time_warns_but_is_allowed(ctx, project):
    buy, install, other = several(ctx, project, "Comprar", "Instalar", "Avisar")
    wait_for(ctx, install, buy)
    wait_for(ctx, install, other)

    warning = move(ctx, install, TaskCategory.EN_CURSO)
    assert install.estado.categoria == TaskCategory.EN_CURSO
    assert f"{buy.codigo} todavía no termina." in warning
    assert f"{other.codigo} todavía no termina." in warning

    # Terminar la que va antes no avisa nada, y volver atrás tampoco.
    assert move(ctx, buy, TaskCategory.HECHA) is None
    assert move(ctx, install, TaskCategory.POR_HACER) is None


# --- Encontrar la otra --------------------------------------------------------------------------


def test_the_other_task_is_found_by_code_or_title(ctx, project):
    task, buy, monitors, phase, dropped = several(
        ctx, project, "Instalar", "Comprar notebooks", "Comprar 2 monitores", "Comprar todo", "Comprar nada"
    )
    new_task(ctx, project, "Dentro", parent=phase)
    move(ctx, dropped, TaskCategory.CANCELADA)
    foreign = new_task(ctx, new_project(ctx, "tec", nombre="Otro"), "Comprar ajena")

    for written in (f"{buy.codigo} Comprar notebooks", buy.codigo.lower(), str(buy.public_id), "NOTEBOOKS"):
        assert find_tasks(task, written) == [buy], written

    # Solo las que se pueden unir: ni con subtareas, ni canceladas, ni de otro proyecto.
    assert find_tasks(task, "  comprar ") == [buy, monitors]
    assert find_tasks(task, "2 monitores") == [monitors]
    assert suggestions(task)[:2] == [f"{buy.codigo} Comprar notebooks", f"{monitors.codigo} Comprar 2 monitores"]

    for nothing in ("", "   ", None, "100%", "_", foreign.codigo, "9" * 30):
        assert find_tasks(task, nothing) == [], nothing

    wait_for(ctx, task, buy)
    assert find_tasks(task, "comprar") == [monitors]
    # Si la única que coincide no se puede unir, llega igual y al agregarla se dice por qué.
    assert find_tasks(buy, "instalar") == [task]
    assert find_tasks(buy, "comprar nada") == [dropped]
    assert find_tasks(buy, "todo") == [phase]


# --- Las pantallas ------------------------------------------------------------------------------


@pytest.fixture()
def pair(app, team):
    """Los números de «Comprar» y de «Instalar», del proyecto de Diego con Valentina."""
    with app.app_context():
        project = new_project(team, "tec", members=("tec2",))
        found = several(team, project, "Comprar", "Instalar")

        return tuple(task.public_id for task in found)


def current(app) -> list[TareaDependencia]:
    with app.app_context():
        return list(
            db.session.scalars(
                db.select(TareaDependencia).where(TareaDependencia.fecha_fin.is_(None))
            )
        )


def test_adding_changing_and_removing_from_the_task(client, app, team, pair):
    buy, install = pair
    login(client, team["tec"])
    url = f"/tasks/{install}/dependencies"

    page = text(client.get(f"/tasks/{install}"))
    assert f'<option value="T-{buy} Comprar">' in page

    answer = plain_text(
        send(client, f"{url}/add", tipo=FI, otra=f"T-{buy} Comprar", dias="1")
    )
    assert f"T-{install} ahora depende de T-{buy}." in answer
    assert "Antes de esta tarea" in answer and "Empieza cuando termina, 1 día después" in answer

    (found,) = current(app)
    edit = f"{url}/{found.id}/edit"
    assert 'value="1"' in text(client.get(edit))
    assert "quedarían" not in text(send(client, edit, tipo=II, dias="0"))

    (changed,) = current(app)
    assert (changed.tipo, changed.dias_espera) == (II, 0)
    # También desde la otra tarea.
    other_side = plain_text(client.get(f"/tasks/{buy}"))
    assert "Después de esta tarea" in other_side and "Empieza junto con esta" in other_side

    remove = f"/tasks/{buy}/dependencies/{changed.id}/remove"
    assert "Las fechas no cambian" in text(client.get(remove))
    assert "La dependencia se quitó." in text(send(client, remove))
    assert current(app) == []
    assert client.get(remove).status_code == 404
    assert client.get(edit).status_code == 404


def test_what_is_wrong_is_told_and_nothing_is_saved(client, app, team, pair):
    buy, install = pair
    login(client, team["tec"])
    url = f"/tasks/{install}/dependencies/add"

    for data, message in (
        ({"tipo": FI, "otra": "", "dias": "0"}, "Escribe el código o parte del título"),
        ({"tipo": FI, "otra": "<b>zzz", "dias": "0"}, "coincide con «&lt;b&gt;zzz»"),
        ({"tipo": "XX", "otra": f"T-{buy}", "dias": "0"}, "Elige de la lista"),
        ({"tipo": FI, "otra": f"T-{buy}", "dias": "mil"}, "Los días de espera van"),
        ({"tipo": FI, "otra": f"T-{install}"}, "a sí misma"),
        ({}, "Elige de la lista"),
    ):
        assert message in text(send(client, url, **data)), data

    assert current(app) == []

    # Al revés, escrita por su título: dice por qué no se puede, no que no la encontró.
    send(client, url, tipo=FI, otra="Comprar")
    answer = send(client, f"/tasks/{buy}/dependencies/add", tipo=FI, otra="Instalar")
    assert f"T-{install} → T-{buy} → T-{install}." in text(answer)


def test_a_text_that_matches_several_asks_which_one(client, app, team, pair):
    buy, install = pair

    with app.app_context():
        more = new_task(team, load_task(buy).proyecto, "Comprar cables").public_id

    login(client, team["tec"])
    url = f"/tasks/{install}/dependencies/add"
    page = text(send(client, url, tipo=FF, otra="comprar", dias="2"))

    assert "¿Cuál es la otra tarea?" in page
    assert re.findall(r'name="otra" value="(T-\d+)"', page) == [f"T-{buy}", f"T-{more}"]
    assert current(app) == []

    send(client, url, tipo=FF, otra=f"T-{more}", dias="2")
    (found,) = current(app)
    assert (found.tipo, found.dias_espera) == (FF, 2)


def test_only_who_manages_the_project_changes_them(client, app, team, pair):
    buy, install = pair

    with app.app_context():
        # Ni quien tiene la tarea asignada: la planificación es de todo el proyecto.
        found = wait_for(team, load_task(install), load_task(buy)).id
        service.update_task(
            load_task(install),
            {"titulo": "Instalar"},
            actor=who(team, "tec"),
            assignee_ids=[team["tec2"]["id"]],
            expected_version=load_task(install).version,
        )
        db.session.commit()

    paths = ("add", f"{found}/edit", f"{found}/remove")
    login(client, team["tec2"])
    page = text(client.get(f"/tasks/{install}"))
    assert "Empieza cuando termina" in page and "/dependencies/" not in page

    for key, status in (("tec2", 403), ("sup", 404), ("req", 403)):
        switch(client, team[key])

        for path in paths:
            answer = send(client, f"/tasks/{install}/dependencies/{path}", tipo=FI, otra=f"T-{buy}")
            assert answer.status_code == status, (key, path)

    assert len(current(app)) == 1

    with app.app_context():
        join(team, load_task(install).proyecto, "sup", "RESPONSABLE", by="tec")

    switch(client, team["sup"])
    assert client.get(f"/tasks/{install}/dependencies/{found}/edit").status_code == 200


def test_a_dependency_of_another_task_is_a_404(client, app, team, pair):
    buy, install = pair

    with app.app_context():
        found = wait_for(team, load_task(install), load_task(buy)).id
        alone = new_task(team, load_task(buy).proyecto, "Sola").public_id

    login(client, team["tec"])

    for path in (f"{found}/edit", f"{found}/remove", "99999999999999999999/edit"):
        assert client.get(f"/tasks/{alone}/dependencies/{path}").status_code == 404


def test_where_the_card_is_offered(client, app, team, pair):
    buy, install = pair

    with app.app_context():
        phase = new_task(team, load_task(buy).proyecto, "Fase")
        new_task(team, phase.proyecto, "Dentro", parent=phase)
        phase = phase.public_id
        move(team, load_task(buy))

    login(client, team["tec"])
    form = "/dependencies/add"

    assert form in text(client.get(f"/tasks/{install}"))
    # Ni en una fase ni en una terminada.
    assert form not in text(client.get(f"/tasks/{phase}"))
    assert form not in text(client.get(f"/tasks/{buy}"))

    with app.app_context():
        wait_for(team, load_task(install), load_task(buy))
        project = load_task(buy).proyecto
        number = project.public_id
        set_archived(project, True, actor=who(team, "tec"))
        db.session.commit()

    page = text(client.get(f"/tasks/{install}"))
    assert "Empieza cuando termina" in page and "/dependencies/" not in page

    with app.app_context():
        assert load_project(number).archivado


def test_the_panel_shows_them_and_sends_to_the_page_to_change_them(client, app, team, pair):
    buy, install = pair

    with app.app_context():
        wait_for(team, load_task(install), load_task(buy))

    login(client, team["tec"])
    panel = text(client.get(f"/tasks/{install}/panel", headers={"X-WorkDesk-Fetch": "1"}))

    assert "Empieza cuando termina" in panel
    assert f"/tasks/{install}#dependencias" in panel
    assert "/dependencies/" not in panel
