"""La vista Tabla de un proyecto y el filtro por etiqueta de las tres vistas (docs/06, RN-199)."""

import re
from decimal import Decimal

import pytest

from src.workdesk.cleaning import parse_decimal
from src.workdesk.extensions import db
from src.workdesk.formatting import format_number
from src.workdesk.models import FieldType, Prioridad, TaskCategory
from src.workdesk.projects.fields import archive_field
from src.workdesk.projects.labels import archive_label
from src.workdesk.projects.service import set_archived
from src.workdesk.tasks import table
from tests import group_helpers, project_helpers
from tests.project_helpers import new_project, who
from tests.task_helpers import (
    load_project,
    load_task,
    milestone_type,
    move,
    new_field,
    new_label,
    new_task,
)
from tests.test_pages_smoke import QueryCounter
from tests.ticket_helpers import login, text

people = group_helpers.people
team = project_helpers.team


@pytest.mark.parametrize(
    ("typed", "number"),
    [
        ("1.500", "1500"),
        ("1.234.567,89", "1234567.89"),
        ("2,5", "2.5"),
        ("2.5", "2.5"),
        ("-3", "-3"),
        (" 7 ", "7"),
        ("1.50.0", None),
        ("1,5,0", None),
        ("1e3", None),
        ("Infinity", None),
        ("", None),
        (None, None),
        ("9" * 40, None),
    ],
)
def test_a_number_is_read_as_it_is_written_here(typed, number):
    assert parse_decimal(typed) == (None if number is None else Decimal(number))


@pytest.mark.parametrize(
    ("number", "shown"),
    [
        (Decimal("1500.0000"), "1.500"),
        (Decimal("2.5000"), "2,5"),
        (Decimal("-1234567.8900"), "-1.234.567,89"),
        (Decimal(100), "100"),
        (0, "0"),
        (12000, "12.000"),
    ],
)
def test_a_number_is_shown_as_it_is_written_here(number, shown):
    assert format_number(number) == shown


@pytest.fixture()
def data(app, team):
    """Un proyecto con cuatro tareas y un campo de cada tipo que se agrupa, suma o filtra."""
    with app.app_context():
        project = new_project(team, "tec", members=("tec2",))
        fields = {
            "cost": new_field(team, project, "Costo", FieldType.NUMERO),
            "site": new_field(team, project, "Sede", FieldType.LISTA, "Sur\nNorte"),
            "ok": new_field(team, project, "Aprobada", FieldType.CASILLA),
            "due": new_field(team, project, "Entrega", FieldType.FECHA),
            "note": new_field(team, project, "Nota", FieldType.TEXTO),
            "boss": new_field(team, project, "Revisa", FieldType.PERSONA),
        }
        south, north = (str(option.id) for option in fields["site"].opciones)
        keys = {name: field.clave for name, field in fields.items()}
        label = new_label(team, project, "Compras")
        high = db.session.scalar(db.select(Prioridad).order_by(Prioridad.nivel).limit(1))

        new_task(
            team, project, "Beta", to=("tec2",), fecha_fin="2026-11-20", estimacion="2,5",
            prioridad_id=str(high.id), label_ids=[label.id],
            custom={
                keys["cost"]: "1.000", keys["site"]: north, keys["ok"]: "si",
                keys["due"]: "2026-11-10", keys["note"]: "100% listo",
                keys["boss"]: str(team["tec2"]["id"]),
            },
        )
        new_task(
            team, project, "Alfa", to=("tec", "tec2"), fecha_fin="2026-11-18", estimacion="4",
            custom={
                keys["cost"]: "250,5", keys["site"]: south, keys["due"]: "2026-12-01",
                keys["note"]: "100 cajas",
            },
        )
        new_task(team, project, "Gama", custom={keys["cost"]: "-50"})
        move(team, new_task(team, project, "Delta", fecha_fin="2026-11-10"), TaskCategory.HECHA)

        return keys | {
            "project": project.public_id,
            "label": label.id,
            "north": north,
            "url": f"/projects/{project.public_id}/table",
            "tec2": str(team["tec2"]["id"]),
        }


def titles(page) -> list[str]:
    return re.findall(r'data-open-task="\d+"[^>]*>([^<]+)<', page)


def cells(row: str) -> list[str]:
    return [
        " ".join(re.sub(r"<[^>]+>", " ", cell).split())
        for cell in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", row)
    ]


def groups(page) -> list[tuple[str, list[str]]]:
    """Cada grupo (con sus totales) y los títulos que tiene debajo."""
    found = []

    for row in re.findall(r"<tr[^>]*>.*?</tr>", page.split("<tbody>")[1]):
        if "data-table__group" in row:
            found.append((" | ".join(cell for cell in cells(row) if cell), []))
        elif found:
            found[-1][1].extend(titles(row))

    return found


def get(client, data, **params) -> str:
    response = client.get(data["url"], query_string=params)
    assert response.status_code == 200, params

    return text(response)


def headers(page) -> list[str]:
    return cells(re.search(r"<thead>(.*?)</thead>", page)[1])


# --- Acceso y presentación --------------------------------------------------------------------


@pytest.mark.parametrize(
    ("key", "status"),
    [("tec", 200), ("tec2", 200), ("admin", 200), ("sup", 404), ("req", 403)],
)
def test_who_opens_the_table(client, team, data, key, status):
    login(client, team[key])
    assert client.get(data["url"]).status_code == status


def test_by_default_it_groups_by_state_with_every_field(client, team, data):
    login(client, team["tec"])
    page = get(client, data)

    assert headers(page) == [
        "Tarea", "Responsable", "Término", "Etiquetas", "Costo", "Sede", "Aprobada", "Entrega",
        "Nota", "Revisa",
    ]
    assert groups(page) == [
        ("Por hacer 3 tareas | Suma: 1.200,5", ["Alfa", "Beta", "Gama"]),
        ("Hecha 1 tarea", ["Delta"]),
        ("Total 4 tareas | Suma: 1.200,5", []),
    ]


def test_an_empty_project_and_a_filter_without_results(client, app, team, data):
    with app.app_context():
        empty = new_project(team, "tec", nombre="Vacío").public_id

    login(client, team["tec"])
    assert "Todavía no hay tareas" in text(client.get(f"/projects/{empty}/table"))
    page = get(client, data, q="nada así", orden="tarea", agrupar="no")
    assert "Ninguna tarea coincide" in page
    # Limpiar los filtros conserva el orden y el grupo.
    clear = re.search(r'href="([^"]+)">Ver todas', page)[1].replace("&amp;", "&")
    assert "orden=tarea" in clear and "agrupar=no" in clear and "q=" not in clear


# --- Grupos y orden ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("group", "expected"),
    [
        (
            "responsable",
            [("Diego Soto 1 tarea", ["Alfa"]), ("Valentina Pizarro 1 tarea", ["Beta"]),
             ("Sin responsable 2 tareas", ["Delta", "Gama"])],
        ),
        ("tipo", [("Sin tipo 4 tareas", ["Delta", "Alfa", "Beta", "Gama"])]),
        (
            "site",
            [("Sur 1 tarea", ["Alfa"]), ("Norte 1 tarea", ["Beta"]),
             ("Sin Sede 2 tareas", ["Delta", "Gama"])],
        ),
        (
            "ok",
            [("Aprobada: sí 1 tarea", ["Beta"]),
             ("Aprobada: no 3 tareas", ["Delta", "Alfa", "Gama"])],
        ),
        (
            "due",
            [("10-11-2026 1 tarea", ["Beta"]), ("01-12-2026 1 tarea", ["Alfa"]),
             ("Sin Entrega 2 tareas", ["Delta", "Gama"])],
        ),
        (
            "boss",
            [("Valentina Pizarro 1 tarea", ["Beta"]),
             ("Sin Revisa 3 tareas", ["Delta", "Alfa", "Gama"])],
        ),
        (
            "cost",
            [("-50 1 tarea", ["Gama"]), ("250,5 1 tarea", ["Alfa"]), ("1.000 1 tarea", ["Beta"]),
             ("Sin Costo 1 tarea", ["Delta"])],
        ),
    ],
)
def test_each_way_of_grouping(client, team, data, group, expected):
    login(client, team["tec"])
    page = get(client, data, agrupar=data.get(group, group), col="termino")
    assert groups(page) == expected


def test_the_priority_groups_from_the_most_urgent(client, team, data):
    login(client, team["tec"])
    found = groups(get(client, data, agrupar="prioridad", col="termino"))
    assert [names for _label, names in found] == [["Beta"], ["Delta", "Alfa", "Gama"]]
    assert found[1][0].startswith("Sin prioridad")


@pytest.mark.parametrize(
    ("order", "expected"),
    [
        ("tarea", "Alfa Beta Delta Gama"),
        ("-tarea", "Gama Delta Beta Alfa"),
        ("-termino", "Beta Alfa Delta Gama"),
        ("estimacion", "Beta Alfa Delta Gama"),
        ("-estimacion", "Alfa Beta Delta Gama"),
        ("cost", "Gama Alfa Beta Delta"),
        ("-cost", "Beta Alfa Gama Delta"),
        ("site", "Alfa Beta Delta Gama"),
        ("note", "Alfa Beta Delta Gama"),
        # Lo que no se conoce, el orden de siempre.
        ("avance", "Delta Alfa Beta Gama"),
        ("1; DROP TABLE tareas", "Delta Alfa Beta Gama"),
    ],
)
def test_each_way_of_ordering(client, team, data, order, expected):
    key = order.removeprefix("-")
    login(client, team["tec"])
    page = get(client, data, agrupar="no", orden=order.replace(key, data.get(key, key)))
    assert titles(page) == expected.split()


def test_the_heading_says_the_order_and_turns_it(client, team, data):
    login(client, team["tec"])
    page = get(client, data, orden="tarea", q="a")
    assert page.count("aria-sort=") == 1 and 'aria-sort="ascending"' in page
    link = re.search(r'data-table__sort" href="([^"]+)"', page)[1].replace("&amp;", "&")
    assert "orden=-tarea" in link and "q=a" in link
    assert 'aria-sort="descending"' in text(client.get(link))


# --- Columnas y totales -----------------------------------------------------------------------


def test_the_chosen_columns_and_their_totals(client, team, data):
    login(client, team["tec"])
    page = get(client, data, col=["estimacion", data["cost"], "avance", "no-existe"])
    assert headers(page) == ["Tarea", "Estimación", "Avance", "Costo"]
    assert groups(page)[0][0] == "Por hacer 3 tareas | Suma: 6,5 | Suma: 1.200,5"
    assert "Avance de T-1" in page


def test_the_totals_are_of_the_whole_group_on_every_page(client, team, data, monkeypatch):
    monkeypatch.setattr(table, "PAGE_SIZE", 2)
    login(client, team["tec"])
    first, second = get(client, data), get(client, data, page=2)
    assert groups(first)[0] == ("Por hacer 3 tareas | Suma: 1.200,5", ["Alfa", "Beta"])
    assert groups(second)[0] == ("Por hacer 3 tareas | Suma: 1.200,5", ["Gama"])
    assert groups(second)[1][1] == ["Delta"]
    # Una página que ya no existe lleva a la última.
    assert titles(get(client, data, page=99)) == ["Gama", "Delta"]


# --- Filtros ----------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("filters", "expected"),
    [
        ({"q": "ALF"}, "Alfa"),
        ({"etiqueta": "label"}, "Beta"),
        ({"etiqueta": "sin"}, "Delta Alfa Gama"),
        ({"estado": "sin-terminar"}, "Alfa Beta Gama"),
        ({"site": "north"}, "Beta"),
        ({"site": "sin"}, "Delta Gama"),
        ({"boss": "tec2"}, "Beta"),
        ({"ok": "si"}, "Beta"),
        ({"ok": "no"}, "Delta Alfa Gama"),
        ({"cost": "0"}, "Alfa Beta"),
        ({"cost-hasta": "250,5"}, "Alfa Gama"),
        ({"cost": "1", "cost-hasta": "999"}, "Alfa"),
        ({"due": "2026-11-11"}, "Alfa"),
        ({"due-hasta": "2026-11-10"}, "Beta"),
        # «%» es un carácter más, no un comodín.
        ({"note": "100%"}, "Beta"),
        ({"note": "100"}, "Alfa Beta"),
        ({"ok": "si", "cost-hasta": "1"}, ""),
        # Lo que no corresponde se ignora.
        ({"cost": "mucho", "due": "ayer", "site": "x", "ok": "x"}, "Delta Alfa Beta Gama"),
        ({"cost": "9" * 30}, "Delta Alfa Beta Gama"),
        ({"etiqueta": "999999"}, "Delta Alfa Beta Gama"),
    ],
)
def test_each_filter(client, team, data, filters, expected):
    params = {"agrupar": "no"}

    for name, value in filters.items():
        key, suffix = name.removesuffix("-hasta"), "-hasta" if name.endswith("-hasta") else ""
        params[data.get(key, key) + suffix if key != "label" else key] = data.get(value, value)

    login(client, team["tec"])
    page = get(client, data, **params)
    assert titles(page) == expected.split()


def test_an_archived_field_is_not_a_column_a_group_nor_a_filter(client, app, team, data):
    with app.app_context():
        project = load_project(data["project"])
        field = next(f for f in project.campos if f.clave == data["ok"])
        archive_field(project, field, actor=who(team, "tec"))
        db.session.commit()

    login(client, team["tec"])
    page = get(client, data, **{data["ok"]: "si", "agrupar": data["ok"], "orden": data["ok"]})
    assert len(titles(page)) == 4 and "Aprobada" not in page
    assert groups(page)[0][0].startswith("Por hacer")


def test_the_links_only_carry_what_the_table_knows(client, team, data):
    """`url_for` acepta parámetros que cambian la dirección entera (`_external`, `_scheme`)."""
    login(client, team["tec"])
    page = get(client, data, _external="1", _scheme="javascript", public_id="9", otra="x", q="a")
    links = re.findall(r'data-table__sort" href="([^"]+)"', page)
    assert links

    for link in links:
        assert link.startswith(data["url"] + "?")
        assert not re.search(r"_external|_scheme|public_id|otra", link)


def test_the_label_filter_is_the_same_in_the_three_views(client, app, team, data):
    login(client, team["tec"])
    base = f"/projects/{data['project']}"

    for view in ("list", "board", "table"):
        page = text(client.get(f"{base}/{view}?etiqueta={data['label']}"))
        assert titles(page) == ["Beta"], view
        assert len(titles(text(client.get(f"{base}/{view}?etiqueta=sin")))) == 3, view

    assert '<span class="label-list">' in text(client.get(f"{base}/board"))

    # Sin etiquetas en uso, no hay filtro y nada queda escondido.
    with app.app_context():
        project = load_project(data["project"])
        archive_label(project, project.etiquetas[0], actor=who(team, "tec"))
        db.session.commit()

    for view in ("list", "board", "table"):
        page = text(client.get(f"{base}/{view}?etiqueta={data['label']}"))
        assert len(titles(page)) == 4, view
        assert not re.search(r'<select[^>]*name="etiqueta"', page), view


# --- Cambiar desde la tabla -------------------------------------------------------------------


def test_who_can_change_each_row(client, app, team, data):
    login(client, team["tec2"])
    page = get(client, data, col=["termino", data["ok"]])

    for row in re.findall(r"<tr class=.task-table__row.*?</tr>", page):
        editable = titles(row)[0] in ("Alfa", "Beta")
        assert ("field-link" in row) is editable
        assert ('role="checkbox"' in row) is editable

    with app.app_context():
        set_archived(load_project(data["project"]), True, actor=who(team, "tec"))
        db.session.commit()

    page = get(client, data)
    assert "field-link" not in page and 'role="checkbox"' not in page


def test_a_checkbox_changes_with_one_click_and_comes_back(client, app, team, data):
    login(client, team["tec"])
    page = get(client, data, agrupar="no", orden="tarea")
    form = re.search(r'<form method="post" action="(/tasks/[^"]+)">.*?</form>', page)
    fields = dict(re.findall(r'name="([^"]+)" value="([^"]*)"', form[0].replace("\n", " ")))
    fields[data["ok"]] = "si"
    fields["volver"] = fields["volver"].replace("&amp;", "&")
    response = client.post(form[1], data=fields)
    assert response.status_code == 302 and "orden=tarea" in response.location

    with app.app_context():
        assert len(load_task(2).valores) == 5


def test_a_milestone_has_no_estimate_progress_nor_start_to_change(client, app, team, data):
    with app.app_context():
        new_task(
            team, load_project(data["project"]), "Entrega final", tipo_id=milestone_type(),
            fecha_fin="2026-11-30",
        )

    login(client, team["tec"])
    page = get(client, data, q="Entrega final", col=["inicio", "termino", "estimacion", "avance"])
    row = re.search(r'<tr class="task-table__row.*?</tr>', page)[0]
    assert row.count("field-link") == 1 and "/fields/dates" in row


def test_the_number_of_queries_does_not_grow_with_the_tasks(client, app, team, data):
    login(client, team["tec"])
    columns = [column.key for column in table.BASE_COLUMNS] + [
        data[name] for name in ("cost", "site", "ok", "due", "note", "boss")
    ]

    def count(**params):
        with app.app_context(), QueryCounter() as counter:
            get(client, data, col=columns, **params)

        return counter.count

    before = count(), count(agrupar=data["boss"])

    with app.app_context():
        project = load_project(data["project"])
        custom = {data["site"]: data["north"], data["cost"]: "5"}

        for index in range(12):
            new_task(
                team, project, f"Más {index}", to=("tec", "tec2"), label_ids=[data["label"]],
                custom=custom | {data["boss"]: str(team[("tec", "sup")[index % 2]]["id"])},
            )

    after = count(), count(agrupar=data["boss"])
    assert after == before
    assert max(after) <= 24, after
