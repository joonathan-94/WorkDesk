"""Comentarios, menciones y archivos de las tareas (docs/06, RN-197)."""

import zipfile
from datetime import UTC, datetime, timedelta
from io import BytesIO

import pytest
from sqlalchemy.exc import IntegrityError
from werkzeug.datastructures import FileStorage

from src.workdesk.attached_files import attachment_path
from src.workdesk.extensions import db
from src.workdesk.models import Attachment, Comment, Mencion, Notificacion
from src.workdesk.projects.base import ProjectRuleError
from src.workdesk.projects.history import shown_event
from src.workdesk.projects.service import set_archived
from src.workdesk.retention import run_retention
from src.workdesk.tasks import files
from src.workdesk.tasks.comments import (
    add_comment,
    delete_comment,
    edit_comment,
    list_comments,
)
from src.workdesk.tasks.mentions import highlight, mentioned_people
from tests import group_helpers, project_helpers
from tests.project_helpers import new_project, who
from tests.task_helpers import event_names, events, new_task, notice_types, notices
from tests.test_ticket_attachments import PDF, PNG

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


def upload(name="plano.pdf", data=PDF) -> FileStorage:
    return FileStorage(stream=BytesIO(data), filename=name)


def comment(ctx, task, text="Listo", *, by="tec"):
    created = add_comment(task, text, actor=who(ctx, by))
    db.session.commit()

    return created


# --- Comentarios ------------------------------------------------------------------------------


def test_a_comment_is_always_internal(ctx, project):
    task = new_task(ctx, project)
    created = comment(ctx, task, " Hola\r\nqué tal ")

    assert (created.ticket_id, created.tarea_id, created.tipo) == (None, task.id, "INTERNO")
    assert created.contenido == "Hola\nqué tal"
    assert [c.id for c in list_comments(task)] == [created.id]


@pytest.mark.parametrize("wrong", [None, "   ", "x" * 10001])
def test_a_comment_needs_a_text(ctx, project, wrong):
    with pytest.raises(ProjectRuleError):
        add_comment(new_task(ctx, project), wrong, actor=who(ctx, "tec"))


def test_editing_and_deleting_keep_what_it_said(ctx, project):
    task = new_task(ctx, project)
    created = comment(ctx, task, "Antes")
    actor = who(ctx, "tec")

    assert edit_comment(task, created.id, "Antes", actor=actor) is False
    assert edit_comment(task, created.id, "Después", actor=actor) is True
    assert created.editado

    delete_comment(task, created.id, actor=actor)
    db.session.commit()
    assert list_comments(task) == []

    with pytest.raises(ProjectRuleError):
        edit_comment(task, created.id, "Tarde", actor=actor)

    added, edited, deleted = events(project)[1:]
    assert edited.valor_anterior == {"contenido": "Antes"}
    assert deleted.valor_anterior == {"contenido": "Después"}
    # Se conserva, pero el historial nunca lo muestra.
    assert [shown_event(e)["lines"] for e in (added, edited, deleted)] == [[], [], []]


def test_a_comment_belongs_to_one_place(ctx, project):
    db.session.add(Comment(autor_usuario_id=ctx["tec"]["id"], tipo="INTERNO", contenido="Solo"))

    with pytest.raises(IntegrityError):
        db.session.commit()

    db.session.rollback()


# --- Menciones --------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("text", "names"),
    [
        ("@tec2 mira esto", ["tec2"]),
        ("(@tec2), ¿puedes?", ["tec2"]),
        ("Avísale a @TEC2.", ["tec2"]),
        ("@tec2 y @admin1, @tec2", ["admin1", "tec2"]),
        ("correo ana@tec2.cl", []),
        ("@nadie @", []),
        # No ve el proyecto: nombrarlo no le avisa.
        ("@sup2 @req1", []),
    ],
)
def test_who_is_mentioned(ctx, project, text, names):
    assert sorted(user.username for user in mentioned_people(text, project)) == names


def test_only_real_mentions_are_highlighted():
    assert (
        highlight("<b> @Tec2. y @otro", {"tec2"})
        == '&lt;b&gt; <span class="mention">@Tec2</span>. y @otro'
    )
    assert highlight("Sin nadie", set()) == "Sin nadie"
    assert highlight("@ana.rojas.", {"ana.rojas"}) == '<span class="mention">@ana.rojas</span>.'


def test_a_mention_is_told_once(ctx, project):
    task = new_task(ctx, project, to=("tec2",))
    created = comment(ctx, task, "@tec2 revisa")

    # Sigue la tarea, pero la mención ya se lo dice.
    assert notice_types(ctx, "tec2") == ["TAREA_ASIGNADA", "TAREA_MENCION"]
    assert "revisa" not in notices(ctx, "tec2")[-1].mensaje

    edit_comment(task, created.id, "@tec2 y @admin1, revisen", actor=who(ctx, "tec"))
    db.session.commit()
    assert notice_types(ctx, "tec2") == ["TAREA_ASIGNADA", "TAREA_MENCION"]
    assert notice_types(ctx, "admin") == ["TAREA_MENCION"]
    assert db.session.scalar(db.select(db.func.count()).select_from(Mencion)) == 2


def test_mentioning_yourself_tells_nobody(ctx, project):
    comment(ctx, new_task(ctx, project), "@tec1 pendiente")

    assert db.session.scalar(db.select(db.func.count(Notificacion.id))) == 0


# --- Archivos ---------------------------------------------------------------------------------


def test_the_files_of_a_task_and_of_the_project(ctx, project):
    task, actor = new_task(ctx, project), who(ctx, "tec")
    note = comment(ctx, task)
    files.add_task_files(task, [upload("uno.pdf")], actor=actor)
    files.add_task_files(task, [upload("dos.png", PNG)], actor=actor, comment=note)
    files.add_project_files(project, [upload("tres.pdf")], actor=actor)
    db.session.commit()

    def names(found):
        return sorted(file.nombre_original for file in found)

    assert names(files.list_task_files(task)) == ["dos.png", "uno.pdf"]
    assert names(files.list_project_files(project)) == ["dos.png", "tres.pdf", "uno.pdf"]
    assert event_names(project).count("ARCHIVO_ADJUNTADO") == 3

    archive, count = files.project_archive(project)
    with archive, zipfile.ZipFile(archive) as opened:
        assert (count, len(opened.namelist())) == (3, 3)

    # Al eliminar el comentario, su archivo deja de verse.
    delete_comment(task, note.id, actor=actor)
    assert names(files.list_project_files(project)) == ["tres.pdf", "uno.pdf"]


def test_a_file_is_deleted_logically(ctx, project):
    actor = who(ctx, "tec")
    [file] = files.add_project_files(project, [upload()], actor=actor)
    db.session.commit()

    files.delete_file(project, file.id, actor=actor)
    db.session.commit()
    assert files.get_file(project, file.id) is None
    assert db.session.get(Attachment, file.id).usuario_eliminacion_id == actor.id

    with pytest.raises(ProjectRuleError):
        files.delete_file(project, file.id, actor=actor)


def test_a_file_of_another_project_does_not_exist(ctx, project):
    other = new_project(ctx, "tec", nombre="Otro")
    [file] = files.add_project_files(project, [upload()], actor=who(ctx, "tec"))
    db.session.commit()

    assert files.get_file(other, file.id) is None


def test_the_limits_are_those_of_the_tickets(ctx, app, project):
    task, actor = new_task(ctx, project), who(ctx, "tec")

    with pytest.raises(ProjectRuleError):
        files.add_task_files(task, [upload("virus.exe", b"MZ")], actor=actor)

    app.config["UPLOAD_MAX_FILES_PER_TICKET"] = 1
    files.add_task_files(task, [upload()], actor=actor)

    with pytest.raises(ProjectRuleError, match="hasta 1 archivos"):
        files.add_task_files(task, [upload()], actor=actor)

    assert files.add_task_files(task, [], actor=actor) == []


def test_a_closed_project_admits_neither_comments_nor_files(ctx, project):
    task, actor = new_task(ctx, project), who(ctx, "tec")
    created = comment(ctx, task)
    set_archived(project, True, actor=actor)

    for operation in (
        lambda: add_comment(task, "Tarde", actor=actor),
        lambda: edit_comment(task, created.id, "Tarde", actor=actor),
        lambda: delete_comment(task, created.id, actor=actor),
        lambda: files.add_task_files(task, [upload()], actor=actor),
        lambda: files.add_project_files(project, [upload()], actor=actor),
    ):
        with pytest.raises(ProjectRuleError):
            operation()


# --- Lo que comparten con los tickets ---------------------------------------------------------


def test_the_retention_also_removes_their_files(ctx, app, project):
    task, actor = new_task(ctx, project), who(ctx, "tec")
    [file] = files.add_task_files(task, [upload()], actor=actor)
    files.delete_file(project, file.id, actor=actor)
    db.session.commit()
    path = attachment_path(file)
    assert path.is_file()

    app.config["RETENTION_DELETED_FILES_ENABLED"] = True
    app.config["RETENTION_DELETED_FILES_DAYS"] = 30
    result = run_retention(datetime.now(UTC) + timedelta(days=60))

    assert (result.failures, result.removed) == (0, 1)
    assert not path.exists()
    # El registro y el historial se conservan.
    assert events(project)[-1].valor_anterior == {"archivo": "plano.pdf"}
    assert db.session.get(Attachment, file.id) is not None
