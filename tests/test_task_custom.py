"""Las etiquetas y los campos personalizados de cada tarea (docs/06, RN-199)."""

import re

import pytest
from sqlalchemy.exc import IntegrityError

from src.workdesk.extensions import db
from src.workdesk.models import FieldType, TareaEtiqueta, User, ValorCampo
from src.workdesk.projects.base import ProjectDataError
from src.workdesk.projects.fields import archive_field, restore_field, update_field
from src.workdesk.projects.labels import archive_label
from src.workdesk.tasks import service
from src.workdesk.tasks.custom import raw_custom, shown_custom
from tests import group_helpers, project_helpers
from tests.project_helpers import new_project, who
from tests.task_helpers import (
    event_names,
    events,
    load_project,
    load_task,
    new_field,
    new_label,
    new_task,
)
from tests.ticket_helpers import login, plain_text, text

people = group_helpers.people
team = project_helpers.team


@pytest.fixture()
def project(app, team):
    with app.app_context():
        return new_project(team, "tec", members=("tec2",)).public_id


@pytest.fixture()
def fields(app, team, project):
    """Un campo de cada tipo: `{tipo: clave}`."""
    with app.app_context():
        found = load_project(project)

        return {
            kind: new_field(
                team, found, kind.value.title(), kind, "Norte\nSur" if kind == "LISTA" else ""
            ).clave
            for kind in FieldType
        }


def save(team, task, *, by="tec", labels=None, **custom):
    """Guarda solo las etiquetas y los campos que se le dan."""
    changed = service.update_task(
        task,
        {"titulo": task.titulo},
        actor=who(team, by),
        assignee_ids=[a.usuario_id for a in task.responsables_vigentes],
        expected_version=task.version,
        label_ids=labels,
        custom={key.replace("_", "-"): value for key, value in custom.items()},
    )
    db.session.commit()

    return changed


def shown(task) -> dict[str, str | None]:
    return {f.tipo: shown_custom(task, f) for f in task.proyecto.campos if f.activo}


# --- Valores ----------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("kind", "text_in", "text_out"),
    [
        ("TEXTO", "  Austral   Ltda. ", "Austral Ltda."),
        ("NUMERO", "1.500", "1.500"),
        ("NUMERO", "2,50", "2,5"),
        ("NUMERO", "2.5", "2,5"),
        ("NUMERO", "-0", "0"),
        ("FECHA", "2026-11-20", "20-11-2026"),
        ("CASILLA", "si", "Sí"),
        ("ENLACE", "https://intranet.local/compras?id=4", "https://intranet.local/compras?id=4"),
    ],
)
def test_each_type_keeps_and_shows_its_value(app, team, project, fields, kind, text_in, text_out):
    with app.app_context():
        task = new_task(team, load_project(project), custom={fields[kind]: text_in})
        assert shown(task)[kind] == text_out

        # Lo que muestra el formulario, vuelto a guardar, no cambia nada.
        field = next(f for f in task.proyecto.campos if f.tipo == kind)
        assert not save(team, task, **{fields[kind]: raw_custom(task, field)})

        # En blanco, no queda fila.
        assert save(team, task, **{fields[kind]: ""})
        assert db.session.scalar(db.select(db.func.count()).select_from(ValorCampo)) == 0


@pytest.mark.parametrize(
    ("kind", "value", "message"),
    [
        ("TEXTO", "x" * 301, "Máximo 300"),
        ("NUMERO", "mil", "Escribe un número"),
        ("NUMERO", "1e5", "Escribe un número"),
        ("NUMERO", "NaN", "Escribe un número"),
        ("NUMERO", "9999999999999", "demasiado grande"),
        ("NUMERO", "0,12345", "cuatro decimales"),
        ("FECHA", "20-11-2026", "fecha válida"),
        ("LISTA", "999999", "opción de la lista"),
        ("LISTA", "Norte", "opción de la lista"),
        ("PERSONA", "999999", "persona de la lista"),
        ("CASILLA", "tal vez", "Marca o desmarca"),
        ("ENLACE", "javascript:alert(1)", "http:// o https://"),
        ("ENLACE", "intranet.local", "http:// o https://"),
        ("ENLACE", "https://", "http:// o https://"),
        ("ENLACE", "http://[::1", "http:// o https://"),
        ("ENLACE", "https://a b.cl", "http:// o https://"),
    ],
)
def test_a_value_that_is_not_of_its_type_is_rejected(
    app, team, project, fields, kind, value, message
):
    with app.app_context(), pytest.raises(ProjectDataError) as error:
        new_task(team, load_project(project), custom={fields[kind]: value})

    assert message in error.value.problems[fields[kind]]


def test_an_option_and_a_person_that_left_stay_where_they_were(app, team, project, fields):
    with app.app_context():
        found = load_project(project)
        options = next(f for f in found.campos if f.tipo == "LISTA")
        north = options.opciones[0]
        values = {fields["LISTA"]: str(north.id), fields["PERSONA"]: str(team["tec2"]["id"])}
        task, other = new_task(team, found, custom=values), new_task(team, found, "Otra")

        update_field(found, options, "Lista", {north.id: ""}, "", actor=who(team, "tec"))
        db.session.get(User, team["tec2"]["id"]).activo = False
        db.session.commit()

        assert not save(team, task, **values)
        assert shown(task)["LISTA"] == "Norte"

        for key, value in values.items():
            with pytest.raises(ProjectDataError):
                save(team, other, **{key: value})

            db.session.rollback()


def test_a_requester_is_never_a_value(app, team, project, fields):
    with app.app_context(), pytest.raises(ProjectDataError):
        new_task(
            team,
            load_project(project),
            custom={fields["PERSONA"]: str(team["req"]["id"])},
        )


def test_the_form_shows_every_problem_at_once(app, team, project, fields):
    with app.app_context(), pytest.raises(ProjectDataError) as error:
        new_task(
            team,
            load_project(project),
            " ",
            label_ids=[999],
            custom={fields["NUMERO"]: "x", fields["FECHA"]: "x"},
        )

    assert set(error.value.problems) == {
        "titulo", "etiquetas", fields["NUMERO"], fields["FECHA"]
    }


def test_the_database_keeps_values_within_their_project(app, team, project, fields):
    """Las claves compuestas impiden mezclar proyectos aunque el código se equivoque."""
    with app.app_context():
        found = load_project(project)
        field = found.campos[0]
        label = new_label(team, found, "Compras")
        other = new_project(team, "tec", nombre="Otro")
        task, own = new_task(team, other), new_task(team, found)

        for row in (
            ValorCampo(
                tarea_id=task.id, campo_id=field.id, proyecto_id=other.id, valor_texto="x"
            ),
            TareaEtiqueta(tarea_id=task.id, etiqueta_id=label.id, proyecto_id=other.id),
            # Y dos valores en una fila.
            ValorCampo(
                tarea_id=own.id, campo_id=field.id, proyecto_id=found.id, valor_texto="x",
                valor_numero=1,
            ),
        ):
            with pytest.raises(IntegrityError), db.session.begin_nested():
                db.session.add(row)


# --- Etiquetas --------------------------------------------------------------------------------


def test_the_labels_of_a_task_change_without_losing_the_archived_ones(app, team, project):
    with app.app_context():
        found = load_project(project)
        one, two, three = (new_label(team, found, name) for name in ("Uno", "Dos", "Tres"))
        task = new_task(team, found, label_ids=[one.id, two.id])
        archive_label(found, two, actor=who(team, "tec"))
        db.session.commit()

        assert save(team, task, labels=[three.id])
        assert [label.nombre for label in task.etiquetas] == ["Tres"]
        rows = db.session.scalars(
            db.select(TareaEtiqueta.etiqueta_id).where(TareaEtiqueta.tarea_id == task.id)
        )
        assert set(rows) == {two.id, three.id}

        # Una archivada no se puede elegir, ni la de otro proyecto.
        with pytest.raises(ProjectDataError):
            save(team, task, labels=[two.id])


# --- Historial --------------------------------------------------------------------------------


def test_the_history_says_what_changed_with_the_name_it_had(client, app, team, project, fields):
    with app.app_context():
        found = load_project(project)
        label = new_label(team, found, "Compras")
        task = new_task(team, found)
        assert save(team, task, labels=[label.id], **{fields["NUMERO"]: "1500"})
        assert not save(team, task, labels=[label.id], **{fields["NUMERO"]: "1.500"})
        assert event_names(found).count("TAREA_MODIFICADA") == 1
        entry = events(found)[-1]
        assert entry.valor_nuevo["campos"] == {"Numero": "1.500"}
        update_field(
            found, next(f for f in found.campos if f.tipo == "NUMERO"), "Monto", {}, "",
            actor=who(team, "tec"),
        )
        db.session.commit()

    login(client, team["tec"])
    page = plain_text(client.get(f"/projects/{project}/history"))
    assert "Etiquetas: ninguna → Compras" in page
    assert "Numero: sin definir → 1.500" in page


# --- Pantallas --------------------------------------------------------------------------------


def test_creating_and_editing_from_the_form(client, app, team, project, fields):
    with app.app_context():
        label = new_label(team, load_project(project), "Compras").id

    login(client, team["tec2"])
    data = {
        "titulo": "Comprar",
        "etiquetas": [str(label)],
        fields["TEXTO"]: "Austral <i>",
        fields["CASILLA"]: "si",
        fields["ENLACE"]: "https://intranet.local/oc/12",
    }
    page = client.post(f"/projects/{project}/tasks/new", data=data, follow_redirects=True)
    assert "Austral &lt;i&gt;" in text(page)
    link = re.search(r'<a class="custom-link"[^>]*>', text(page))[0]
    assert 'rel="noopener noreferrer"' in link and 'href="https://intranet.local/oc/12"' in link

    form = text(client.get("/tasks/1/edit"))
    assert re.search(rf'name="{fields["CASILLA"]}"[^>]*checked', form)

    # Una casilla que no llega está desmarcada.
    with app.app_context():
        version = load_task(1).version

    del data[fields["CASILLA"]]
    client.post("/tasks/1/edit", data=data | {"version": version, "titulo": "Comprar ya"})

    with app.app_context():
        task = load_task(1)
        assert (shown(task)["CASILLA"], shown(task)["TEXTO"]) == ("No", "Austral <i>")
        assert [item.nombre for item in task.etiquetas] == ["Compras"]


def undo(client, page):
    form = re.search(r'action="(/tasks/\d+/undo)".*?</form>', page, re.DOTALL)
    data = dict(re.findall(r'name="([^"]+)" value="([^"]*)"', form[0]))

    return text(client.post(form[1], data=data, follow_redirects=True))


def test_each_field_changes_alone_and_can_be_undone(client, app, team, project, fields):
    with app.app_context():
        found = load_project(project)
        label = new_label(team, found, "Compras").id
        new_task(team, found)
        option = next(f for f in found.campos if f.tipo == "LISTA").opciones[1].id

    login(client, team["tec"])
    changes = {
        "labels": {"etiquetas": str(label)},
        "estimate": {"estimacion": "2,5"},
        fields["TEXTO"]: {fields["TEXTO"]: "Austral"},
        fields["NUMERO"]: {fields["NUMERO"]: "1.200"},
        fields["FECHA"]: {fields["FECHA"]: "2026-11-20"},
        fields["LISTA"]: {fields["LISTA"]: str(option)},
        fields["PERSONA"]: {fields["PERSONA"]: str(team["tec2"]["id"])},
        fields["CASILLA"]: {fields["CASILLA"]: "si"},
        fields["ENLACE"]: {fields["ENLACE"]: "http://intranet.local/"},
    }

    def state():
        with app.app_context():
            task = load_task(1)

            return [label.nombre for label in task.etiquetas], task.estimacion, shown(task)

    before = state()

    for field, data in changes.items():
        assert client.get(f"/tasks/1/fields/{field}").status_code == 200, field

        with app.app_context():
            version = load_task(1).version

        page = text(
            client.post(
                f"/tasks/1/fields/{field}", data=data | {"version": version}, follow_redirects=True
            )
        )
        assert state() != before, field
        undo(client, page)
        assert state() == before, field


def test_a_field_of_another_project_or_archived_does_not_exist(
    client, app, team, project, fields
):
    with app.app_context():
        found = load_project(project)
        new_task(team, found, custom={fields["TEXTO"]: "Austral"})
        other = new_field(team, new_project(team, "tec", nombre="Otro"), "Ajeno").clave
        field = found.campos[0]
        archive_field(found, field, actor=who(team, "tec"))
        db.session.commit()

    login(client, team["tec"])

    for key in (other, fields["TEXTO"], "custom-x", "custom-"):
        assert client.get(f"/tasks/1/fields/{key}").status_code == 404
        assert client.post(f"/tasks/1/fields/{key}", data={key: "x"}).status_code == 404

    assert "Austral" not in text(client.get("/tasks/1"))

    # Al restaurarlo, su valor vuelve.
    with app.app_context():
        found = load_project(project)
        restore_field(
            found, next(f for f in found.campos if not f.activo), actor=who(team, "tec")
        )
        db.session.commit()

    assert "Austral" in text(client.get("/tasks/1"))
