"""Las etiquetas y los campos personalizados que define cada proyecto (docs/06, RN-199)."""

import re

import pytest

from src.workdesk.audit import AuditAction
from src.workdesk.extensions import db
from src.workdesk.models import (
    CampoPersonalizado,
    Etiqueta,
    FieldType,
    ProjectEvent,
    Proyecto,
)
from src.workdesk.projects import fields, labels
from src.workdesk.projects.base import ProjectDataError, ProjectRuleError
from src.workdesk.projects.service import delete_project, set_archived
from src.workdesk.projects.states import active_states
from tests import group_helpers, project_helpers
from tests.project_helpers import join, new_project, project_audit, who
from tests.task_helpers import event_names, load_project, new_field, new_label, new_task
from tests.ticket_helpers import login, plain_text, text

people = group_helpers.people
team = project_helpers.team


@pytest.fixture()
def project(app, team):
    with app.app_context():
        return new_project(team, "tec", members=("tec2",)).public_id


def names(items) -> list[str]:
    return [item.nombre for item in items]


# --- Etiquetas --------------------------------------------------------------------------------


def test_a_label_is_unique_within_its_project(app, team, project):
    with app.app_context():
        found = load_project(project)
        new_label(team, found, "  Redes   y cables ", "green")
        assert names(found.etiquetas) == ["Redes y cables"]

        with pytest.raises(ProjectDataError) as error:
            new_label(team, found, "REDES Y CABLES")

        assert error.value.problems == {"nombre": "Ya hay una etiqueta en uso con ese nombre."}

        # En otro proyecto, sí.
        new_label(team, new_project(team, "tec", nombre="Otro"), "Redes y cables")


@pytest.mark.parametrize(
    ("raw", "field"),
    [
        ({"nombre": " ", "tono": "blue"}, "nombre"),
        ({"nombre": "x" * 41, "tono": "blue"}, "nombre"),
        ({"nombre": "Redes", "tono": "red"}, "tono"),
        ({"nombre": "Redes", "tono": None}, "tono"),
    ],
)
def test_the_data_of_a_label_is_checked(app, team, project, raw, field):
    with app.app_context(), pytest.raises(ProjectDataError) as error:
        labels.add_label(load_project(project), raw, actor=who(team, "tec"))

    assert list(error.value.problems) == [field]


def test_an_archived_label_comes_back_with_its_tasks(app, team, project):
    with app.app_context():
        found, actor = load_project(project), who(team, "tec")
        label = new_label(team, found, "Compras")
        task = new_task(team, found, label_ids=[label.id])

        labels.archive_label(found, label, actor=actor)
        db.session.commit()
        assert task.etiquetas == []

        # Su nombre queda libre, y mientras otra lo use no puede volver.
        other = new_label(team, found, "compras")

        with pytest.raises(ProjectRuleError, match="ya hay otra etiqueta en uso"):
            labels.restore_label(found, label, actor=actor)

        labels.archive_label(found, other, actor=actor)
        labels.restore_label(found, label, actor=actor)
        db.session.commit()
        assert names(task.etiquetas) == ["Compras"]
        assert labels.tasks_per_label(found) == {label.id: 1}


def test_a_project_has_a_limit_of_labels_and_fields(app, team, project, monkeypatch):
    monkeypatch.setattr(labels, "MAX_LABELS", 1)
    monkeypatch.setattr(fields, "MAX_FIELDS", 1)

    with app.app_context():
        found = load_project(project)
        new_label(team, found, "Una")
        new_field(team, found, "Uno")

        with pytest.raises(ProjectRuleError, match="hasta 1 etiquetas"):
            new_label(team, found, "Dos")

        with pytest.raises(ProjectRuleError, match="hasta 1 campos"):
            new_field(team, found, "Dos")


# --- Campos -----------------------------------------------------------------------------------


def test_a_list_field_needs_options(app, team, project):
    with app.app_context():
        found = load_project(project)

        for options, message in (
            ("", "Escribe al menos una opción."),
            ("Uno\nuno", "Hay una opción repetida."),
            ("x" * 81, "Cada opción admite hasta 80 caracteres."),
        ):
            with pytest.raises(ProjectDataError) as error:
                new_field(team, found, "Sede", FieldType.LISTA, options)

            assert error.value.problems == {"nuevas": message}

        with pytest.raises(ProjectDataError) as error:
            new_field(team, found, "Sede", "FORMULA")

        assert list(error.value.problems) == ["tipo"]
        assert found.campos == []


def test_the_options_of_a_list_are_renamed_swapped_removed_and_added(app, team, project):
    with app.app_context():
        found, actor = load_project(project), who(team, "tec")
        field = new_field(team, found, "Sede", FieldType.LISTA, "Norte\nSur\nCentro")
        north, south, center = field.opciones

        assert fields.update_field(
            found, field, "Sede", {north.id: "Sur", south.id: "Norte", center.id: ""}, "Oriente",
            actor=actor,
        )
        db.session.commit()
        assert names(field.opciones_vigentes) == ["Sur", "Norte", "Oriente"]

        # Escribirla otra vez recupera la misma.
        fields.update_field(found, field, "Sede", {}, "centro", actor=actor)
        db.session.commit()
        assert field.opciones_vigentes[-1].id == center.id
        assert not fields.update_field(found, field, "Sede", {}, "", actor=actor)

        with pytest.raises(ProjectDataError, match="Debe quedar al menos una"):
            fields.update_field(
                found, field, "Sede", {o.id: "" for o in field.opciones_vigentes}, "", actor=actor
            )

        # Nada quedó a medias.
        db.session.rollback()
        assert len(field.opciones_vigentes) == 4


def test_fields_are_ordered_archived_and_restored_at_the_end(app, team, project):
    with app.app_context():
        found, actor = load_project(project), who(team, "tec")
        first, second = (new_field(team, found, name) for name in ("Proveedor", "Factura"))

        assert fields.move_field(found, second, up=True, actor=actor)
        assert not fields.move_field(found, second, up=True, actor=actor)
        assert names(fields.active_fields(found)) == ["Factura", "Proveedor"]

        fields.archive_field(found, second, actor=actor, reason="Ya no se usa")
        assert names(fields.active_fields(found)) == ["Proveedor"]

        with pytest.raises(ProjectRuleError, match="archivado"):
            fields.move_field(found, second, up=True, actor=actor)

        fields.restore_field(found, second, actor=actor)
        db.session.commit()
        assert names(fields.active_fields(found)) == ["Proveedor", "Factura"]
        assert first.orden < second.orden


# --- Registro y borrado -----------------------------------------------------------------------


def test_the_changes_go_to_the_audit_and_then_to_the_history(app, team, project):
    """Un proyecto vacío registra en la auditoría; con contenido, en su historial (RN-192)."""
    with app.app_context():
        found = load_project(project)
        new_label(team, found, "Compras")
        actions = [entry.accion for entry in project_audit()]
        assert AuditAction.PROYECTO_ETIQUETAS_MODIFICADAS in actions

        new_task(team, found)
        new_field(team, found, "Sede", FieldType.LISTA, "Norte")
        assert event_names(found)[-1] == ProjectEvent.PROYECTO_CAMPOS_MODIFICADOS


def test_an_empty_project_is_deleted_with_its_labels_and_fields(app, team, project):
    with app.app_context():
        found = load_project(project)
        new_label(team, found, "Compras")
        new_field(team, found, "Sede", FieldType.LISTA, "Norte")
        delete_project(found, actor=who(team, "admin"), reason=None)
        db.session.commit()

        for model in (Proyecto, Etiqueta, CampoPersonalizado):
            assert db.session.scalar(db.select(db.func.count(model.id))) == 0


# --- Pantallas --------------------------------------------------------------------------------


def paths(app, team, project) -> list[str]:
    with app.app_context():
        found = load_project(project)
        label, field = new_label(team, found, "Compras"), new_field(team, found, "Proveedor")
        base = f"/projects/{project}"

        return [
            f"{base}/labels/new",
            f"{base}/labels/{label.id}/edit",
            f"{base}/labels/{label.id}/archive",
            f"{base}/fields/new",
            f"{base}/fields/{field.id}/edit",
            f"{base}/fields/{field.id}/archive",
        ]


@pytest.mark.parametrize(
    ("key", "status"), [("tec", 200), ("tec2", 403), ("admin", 200), ("sup", 404), ("req", 403)]
)
def test_only_who_manages_the_project_defines_them(client, app, team, project, key, status):
    urls = paths(app, team, project)
    login(client, team[key])

    for url in urls:
        assert client.get(url).status_code == status, url

        if status != 200:
            assert client.post(url).status_code == status, url


def test_another_project_does_not_reach_them(client, app, team, project):
    urls = paths(app, team, project)

    with app.app_context():
        other = new_project(team, "tec", nombre="Otro").public_id

    login(client, team["tec"])

    for url in urls:
        if not url.endswith("/new"):
            changed = url.replace(f"/projects/{project}/", f"/projects/{other}/")
            assert client.get(changed).status_code == 404


def test_labels_from_the_settings_page(client, app, team, project):
    login(client, team["tec"])
    base = f"/projects/{project}"
    page = plain_text(
        client.post(
            f"{base}/labels/new",
            data={"nombre": "Compras <b>", "tono": "green"},
            follow_redirects=True,
        )
    )
    assert "La etiqueta fue creada." in page
    assert "Compras &lt;b&gt; Sin usar" in page

    response = client.post(f"{base}/labels/new", data={"nombre": "compras <B>", "tono": "green"})
    assert "Ya hay una etiqueta en uso con ese nombre." in text(response)

    with app.app_context():
        label = load_project(project).etiquetas[0].id

    page = plain_text(client.post(f"{base}/labels/{label}/archive", follow_redirects=True))
    assert "quedó archivada" in page and "Archivado" in page
    page = plain_text(client.post(f"{base}/labels/{label}/restore", follow_redirects=True))
    assert "volvió a estar en uso" in page
    page = plain_text(
        client.post(
            f"{base}/labels/{label}/edit",
            data={"nombre": "Compras <b>", "tono": "green"},
            follow_redirects=True,
        )
    )
    assert "No había cambios que guardar." in page


def test_fields_from_the_settings_page(client, app, team, project):
    login(client, team["tec"])
    base = f"/projects/{project}/fields"
    data = {"nombre": "Sede", "tipo": "LISTA", "nuevas": "Norte\r\nSur"}
    assert "El campo fue creado." in text(
        client.post(f"{base}/new", data=data, follow_redirects=True)
    )
    page = text(client.post(f"{base}/new", data=data | {"nombre": "", "nuevas": "a\na"}))
    assert "Escribe el nombre del campo." in page and "Hay una opción repetida." in page

    with app.app_context():
        field = load_project(project).campos[0]
        number, options = field.id, [o.id for o in field.opciones]

    # Lo que se escribió no se pierde si el formulario vuelve con un error.
    page = text(
        client.post(
            f"{base}/{number}/edit",
            data={"nombre": "Sede", f"opcion-{options[0]}": "Austral", "nuevas": "Sur"},
        )
    )
    assert "Hay una opción repetida." in page and 'value="Austral"' in page

    page = plain_text(
        client.post(
            f"{base}/{number}/edit",
            data={"nombre": "Sucursal", f"opcion-{options[0]}": "Austral", "nuevas": "Oriente"},
            follow_redirects=True,
        )
    )
    assert "El campo se actualizó." in page and "Sucursal" in page

    with app.app_context():
        field = db.session.get(CampoPersonalizado, number)
        assert names(field.opciones_vigentes) == ["Austral", "Sur", "Oriente"]


def test_a_read_only_project_does_not_change_them(client, app, team, project):
    urls = paths(app, team, project)

    with app.app_context():
        found = load_project(project)
        new_task(team, found)
        set_archived(found, True, actor=who(team, "tec"))
        db.session.commit()

    login(client, team["tec"])
    page = text(client.get(f"/projects/{project}/settings"))
    assert "Nueva etiqueta" not in page and "Nuevo campo" not in page

    for url in urls:
        response = client.post(url, data={"nombre": "Otro", "tono": "blue", "tipo": "TEXTO"})
        assert response.status_code == 302, url

    with app.app_context():
        found = load_project(project)
        assert names(found.etiquetas) + names(found.campos) == ["Compras", "Proveedor"]
        assert all(item.activo for item in (*found.etiquetas, *found.campos))
        assert active_states(found)


def test_a_member_uses_them_and_does_not_define_them(client, app, team, project):
    paths(app, team, project)

    with app.app_context():
        join(team, load_project(project), "sup")

    login(client, team["sup"])
    page = text(client.get(f"/projects/{project}/tasks/new"))
    assert "Compras" in page and "Proveedor" in page
    assert not re.search(r"/labels/\d+/edit", text(client.get(f"/projects/{project}/settings")))
