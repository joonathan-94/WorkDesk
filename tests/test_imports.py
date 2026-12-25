"""El importador CSV de activos y usuarios (`v1.2.0`, entrega 2; docs/06, RN-187)."""

import html
import io
import re

import pytest

from src.workdesk.assets.importer import ASSET_IMPORT
from src.workdesk.assets.importer import MAX_ROWS as MAX_ASSETS
from src.workdesk.extensions import db
from src.workdesk.imports.reader import (
    MAX_FILE_BYTES,
    ImportFileError,
    decode,
    read_rows,
    template_csv,
)
from src.workdesk.models import (
    Activo,
    ActivoAsignacion,
    AdminAuditLog,
    Role,
    Ubicacion,
    User,
)
from src.workdesk.security import verify_password
from src.workdesk.users.importer import MAX_ROWS as MAX_USERS
from src.workdesk.users.importer import USER_IMPORT
from tests.ticket_helpers import login, text

ASSETS = "/assets/import"
USERS = "/users/import"
USER_HEADER = "Nombre;Apellido;Usuario;Correo;Rol\n"


def upload(client, url, content):
    data = content.encode() if isinstance(content, str) else content

    return client.post(url, data={"archivo": (io.BytesIO(data), "datos.csv")})


def content_of(response) -> str:
    """El archivo que la vista previa devuelve para confirmar."""
    page = response.get_data(as_text=True)

    return html.unescape(re.search(r'name="contenido" value="([^"]*)"', page).group(1))


def confirm(client, url, content, **kwargs):
    return client.post(url, data={"accion": "confirmar", "contenido": content}, **kwargs)


def count(app, model) -> int:
    with app.app_context():
        return db.session.scalar(db.select(db.func.count()).select_from(model))


@pytest.fixture()
def staff(client, make_user):
    login(client, make_user("TECNICO", "tecnico"))


@pytest.fixture()
def admin(app, client, make_user):
    with app.app_context():
        for code, name in (("SOLICITANTE", "Solicitante"), ("TECNICO", "Técnico")):
            db.session.add(Role(codigo=code, nombre=name, descripcion="x"))

        db.session.commit()

    login(client, make_user("ADMINISTRADOR", "jefa", email="jefa@workdesk.local"))


# --- Leer el archivo ------------------------------------------------------------------------


@pytest.mark.parametrize("delimiter", [";", ",", "\t"])
@pytest.mark.parametrize("encoding", ["utf-8", "utf-8-sig", "cp1252"])
def test_it_reads_what_spreadsheets_really_write(delimiter, encoding):
    content = f"CÓDIGO{delimiter}tipo{delimiter}N° de serie\r\nNB-1{delimiter}Teléfono{delimiter}\r\n"
    content = content.replace("N° de", "Número de").encode(encoding)
    (row,) = read_rows(ASSET_IMPORT, decode(content))

    assert row.number == 2
    assert row.values == {"codigo": "NB-1", "tipo": "Teléfono", "numero_serie": ""}


def test_quotes_blank_rows_and_neutralized_formulas_are_understood():
    rows = read_rows(
        USER_IMPORT,
        "Nombre,Apellido,Usuario,Correo,Rol,Teléfono,Cargo\n"
        "Ana,Rojas,ana.r,a@x.cl,Solicitante,'+56 9 1234,\"Jefa, \"\"TI\"\"\"\n"
        ",,,,,,\n\n"
        "Beto,Soto,beto.s,b@x.cl,Solicitante\n",
    )

    assert [row.number for row in rows] == [2, 5]
    assert rows[0].values["telefono"] == "+56 9 1234"
    assert rows[0].values["cargo"] == 'Jefa, "TI"'
    assert rows[1].values["cargo"] == ""


@pytest.mark.parametrize(
    ("content", "message"),
    [
        (b"", "vacío"),
        (b"  \n ", "vacío"),
        (b"PK\x03\x04\x00\x00", "no es un CSV"),
        ("Código;Tipo\n".encode("utf-16"), "no es un CSV"),
        (b"Marca\nDell\n", "Falta la columna «Código», «Tipo»"),
        ("Código;Tipo;Precio\nA;Monitor;1\n".encode(), "No se reconoce la columna «Precio»"),
        ("Código;Tipo;codigo\nA;Monitor;B\n".encode(), "columnas repetidas"),
        ("Código;Tipo\n".encode(), "solo tiene el encabezado"),
        ("Código;Tipo\nA;Monitor;sobra\n".encode(), "La fila 2 tiene más celdas"),
        ('Código;Tipo\n"A;Monitor\n'.encode(), "comillas"),
        (("Código;Tipo\n" + "A;Monitor\n" * (MAX_ASSETS + 1)).encode(), "el máximo por importación"),
        (b"x" * (MAX_FILE_BYTES + 1), "supera los 200 KB"),
    ],
)
def test_a_file_that_cannot_be_read_says_why(content, message):
    with pytest.raises(ImportFileError, match=message):
        read_rows(ASSET_IMPORT, decode(content))


@pytest.mark.parametrize("spec", [ASSET_IMPORT, USER_IMPORT])
def test_the_template_has_every_column_and_can_be_read_back(spec):
    header = decode(template_csv(spec)).strip()

    assert header.split(";") == [column.header for column in spec.columns]

    with pytest.raises(ImportFileError, match="solo tiene el encabezado"):
        read_rows(spec, header)


# --- Activos --------------------------------------------------------------------------------


def test_assets_are_previewed_without_saving_and_then_imported(app, client, make_user, staff):
    ana = make_user("SOLICITANTE", "ana.rojas")

    with app.app_context():
        db.session.add(Ubicacion(nombre="Casa Matriz"))
        db.session.commit()

    review = upload(
        client,
        ASSETS,
        "Código;Tipo;Condición;Ubicación;Fecha de entrega;Asignado a\n"
        "NB-1;notebook;;casa matriz;5/1/2026;ANA.ROJAS\n"
        "IMP-1;IMPRESORA;En reparación;;2026-02-01;\n",
    )
    page = text(review)

    assert "Todavía no se guardó nada" in page and "Importar 2 filas" in page
    assert "Notebook" in page and "ana.rojas" in page
    assert count(app, Activo) == count(app, ActivoAsignacion) == 0

    answer = confirm(client, ASSETS, content_of(review), follow_redirects=True)

    assert "Se importaron 2 activos." in text(answer)

    with app.app_context():
        laptop = db.session.scalar(db.select(Activo).where(Activo.codigo == "NB-1"))
        entry = db.session.scalars(db.select(AdminAuditLog).order_by(AdminAuditLog.id.desc())).first()

        assert laptop.fecha_entrega.isoformat() == "2026-01-05"
        assert laptop.ubicacion.nombre == "Casa Matriz"
        assert laptop.asignacion_vigente.usuario_id == ana["id"]
        assert (entry.accion, entry.valor_nuevo["filas"]) == ("IMPORTACION_REALIZADA", 2)


def test_every_problem_is_listed_and_nothing_is_saved(app, client, make_user, staff):
    make_user("SOLICITANTE", "ausente", activo=False)
    client.post("/assets/new", data={"codigo": "YA-1", "tipo": "MONITOR", "estado": "OPERATIVO"})
    content = (
        "Código;Tipo;Condición;Ubicación;Dirección IP;Fecha de entrega;Asignado a\n"
        "OK-1;Monitor;;;;;\n"
        "ya-1;Monitor;;;;;\n"
        "B-1;Nave;;Luna;300.1.1.1;31-02-2026;nadie\n"
        "OK-1;Monitor;;;;;\n"
        "C-1;Monitor;;;;;ausente\n"
        "D-1;Monitor;Extraviado;;;;tecnico\n"
    )
    page = upload(client, ASSETS, content).get_data(as_text=True)
    page = " ".join(re.sub(r"<[^>]+>", " ", page).split())

    for expected in (
        "Hay 9 problemas",
        "3 Código Ya existe un activo con ese código.",
        "4 Tipo Elige un tipo",
        "4 Dirección IP Escribe",
        "4 Fecha de entrega Escribe",
        "4 Ubicación No hay una ubicación",
        "4 Asignado a No hay una cuenta",
        "5 Código Está repetido en este archivo (fila 2).",
        "6 Asignado a No hay una cuenta",
        "7 Asignado a Solo se puede asignar un activo operativo.",
    ):
        assert expected in page, expected

    # Confirmarlo a mano tampoco guarda las filas buenas.
    confirm(client, ASSETS, content)

    assert count(app, Activo) == 1


def test_what_changed_between_the_review_and_the_confirmation_stops_the_import(app, client, staff):
    review = upload(client, ASSETS, "Código;Tipo\nA-1;Monitor\nA-2;Monitor\n")
    client.post("/assets/new", data={"codigo": "a-2", "tipo": "MONITOR", "estado": "OPERATIVO"})
    page = text(confirm(client, ASSETS, content_of(review)))

    assert "Algo cambió desde que revisaste" in page
    assert count(app, Activo) == 1


def test_a_file_from_windows_near_the_limit_can_be_confirmed(app, client, staff):
    """Sus tildes ocupan el doble al volver en el formulario, que va en UTF-8."""
    notes = "ñ" * 950
    content = ("Código;Tipo;Observaciones\n" + "".join(f"A-{i};Monitor;{notes}\n" for i in range(200))).encode("cp1252")

    assert MAX_FILE_BYTES * 0.95 < len(content) <= MAX_FILE_BYTES

    review = upload(client, ASSETS, content)

    assert confirm(client, ASSETS, content_of(review)).status_code == 302
    assert count(app, Activo) == 200


def test_the_largest_file_is_imported_with_a_bounded_cost(app, client, staff):
    content = "Código;Tipo;Asignado a\n" + "".join(f"A-{i};Monitor;tecnico\n" for i in range(MAX_ASSETS))
    review = upload(client, ASSETS, content)

    assert f"Se muestran las primeras 100 de {MAX_ASSETS}" in text(review)
    assert confirm(client, ASSETS, content_of(review)).status_code == 302
    assert count(app, ActivoAsignacion) == MAX_ASSETS


def test_without_a_file_or_with_a_broken_one_the_page_explains_it(client, staff):
    assert "Elige un archivo CSV." in text(client.post(ASSETS, data={}))
    assert "no es un CSV" in text(upload(client, ASSETS, b"PK\x00\x00"))
    assert "está vacío" in text(client.post(ASSETS, data={"accion": "confirmar"}))
    assert client.get(f"{ASSETS}/template").headers["Content-Disposition"].endswith('plantilla-activos.csv"')


# --- Usuarios -------------------------------------------------------------------------------


def test_users_get_a_different_password_shown_only_once(app, client, admin):
    review = upload(
        client,
        USERS,
        "Nombre;Apellido;Usuario;Correo;Rol;Cargo\n"
        "Ana;Rojas;Ana.Rojas;ANA@x.cl;solicitante;Analista\n"
        "Beto;Soto;beto.soto;beto@x.cl;Técnico;\n",
    )

    assert "Importar 2 filas" in text(review)
    assert count(app, User) == 1

    answer = confirm(client, USERS, content_of(review))
    passwords = re.findall(r"<code[^>]*>([^<]+)</code>", answer.get_data(as_text=True))

    assert "2 cuentas creadas." in text(answer)
    assert answer.headers["Cache-Control"] == "no-store"
    assert len(set(passwords)) == 2

    with app.app_context():
        ana = db.session.scalar(db.select(User).where(User.username == "ana.rojas"))
        beto = db.session.scalar(db.select(User).where(User.username == "beto.soto"))

        assert (ana.email, ana.cargo, ana.rol.codigo) == ("ana@x.cl", "Analista", "SOLICITANTE")
        assert beto.rol.codigo == "TECNICO"
        assert ana.debe_cambiar_password and beto.debe_cambiar_password
        assert verify_password(ana.password_hash, passwords[0])
        assert not verify_password(ana.password_hash, passwords[1])

        # Ni la auditoría guarda una contraseña.
        trail = " ".join(str((e.detalle, e.valor_nuevo)) for e in db.session.scalars(db.select(AdminAuditLog)))

        assert not any(password in trail for password in passwords)

    client.post("/logout")
    first = login(client, {"username": "ana.rojas", "password": passwords[0]})

    assert first.status_code == 302
    assert client.get("/dashboard").headers["Location"].endswith("/account/password")


@pytest.mark.parametrize(
    ("line", "message"),
    [
        ("Ana;Rojas;ana.r;a@x.cl;Administrador", "Administrador se crea a mano"),
        ("Ana;Rojas;ana.r;a@x.cl;Jefe", "Usa Solicitante, Técnico o Supervisor"),
        ("Ana;Rojas;jefa;a@x.cl;Solicitante", "Ya existe una cuenta con ese nombre de usuario."),
        ("Ana;Rojas;ana.r;JEFA@workdesk.local;Solicitante", "Ya existe una cuenta con ese correo."),
        (";Rojas;ana.r;a@x.cl;Solicitante", "nombre"),
        ("Ana;Rojas;á b;a@x.cl;Solicitante", "Usuario"),
        ("Ana;Rojas;ana.r;correo;Solicitante", "Correo"),
        ("Ana;Rojas;ana.r;a@x.cl;Solicitante\nEva;Paz;ANA.R;e@x.cl;Solicitante", "repetido en este archivo (fila 2)"),
    ],
)
def test_a_wrong_user_row_stops_the_import(app, client, admin, line, message):
    page = text(upload(client, USERS, USER_HEADER + line + "\n"))

    assert "Hay 1 problema" in page and message in page

    confirm(client, USERS, USER_HEADER + line + "\n")

    assert count(app, User) == 1


def test_a_phone_that_is_too_long_is_a_problem_and_not_an_error(client, admin):
    page = text(
        upload(client, USERS, USER_HEADER.strip() + ";Teléfono\nAna;Rojas;ana.r;a@x.cl;Solicitante;" + "9" * 31)
    )

    assert "Máximo 30 caracteres." in page


def test_the_preview_never_computes_a_password_hash(client, admin, monkeypatch):
    """El hash es lento a propósito: con el máximo de cuentas, la vista previa tardaría 10 s."""

    def fail(_password):
        raise AssertionError("se calculó un hash")

    monkeypatch.setattr("src.workdesk.users.importer.hash_password", fail)
    monkeypatch.setattr("src.workdesk.auth.credentials.hash_password", fail)
    content = USER_HEADER + "".join(f"Ana;Rojas;ana.{i};a{i}@x.cl;Solicitante\n" for i in range(MAX_USERS))

    assert f"Importar {MAX_USERS} filas" in text(upload(client, USERS, content))


@pytest.mark.parametrize("role", ["SOLICITANTE", "TECNICO", "SUPERVISOR"])
def test_only_the_administrator_imports_users(client, make_user, role):
    login(client, make_user(role, "persona"))

    for path in (USERS, f"{USERS}/template"):
        assert client.get(path).status_code == 403

    assert client.post(USERS, data={}).status_code == 403
