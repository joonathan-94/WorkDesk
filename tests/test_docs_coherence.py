"""Coherencia entre el código y lo que dicen los documentos.

Los documentos se desfasan en silencio: se añade una variable de entorno, un comando o
una migración y nadie actualiza la guía de instalación. Estas comprobaciones fallan en ese momento, con
el nombre de lo que falta, en lugar de descubrirlo meses después.

Solo comprueban lo que se puede verificar sin interpretar prosa:

- cada variable de entorno que lee el código está en `.env.example`, en la guía de instalación
  (`docs/16_instalacion_y_operacion.md`) y en `PROJECT_CONTEXT.md`;
- cada comando propio (`flask --app src.workdesk <comando>`) tiene un ejemplo ejecutable en
  la guía de instalación y en `PROJECT_CONTEXT.md`;
- cada migración figura en la lista de `PROJECT_CONTEXT.md`;
- la lista «Rutas actuales» de la guía de instalación y de `PROJECT_CONTEXT.md` es el mapa de rutas real:
  ni falta una ruta, ni sobra una que ya no existe, ni se equivoca de métodos;
- la matriz de trazabilidad (`docs/15_trazabilidad_del_mvp.md`) tiene exactamente una fila por
  cada RF, RNF, CU y UI que definen los documentos, con un estado conocido, sin citar módulos
  de tests ni archivos que no existan, y su resumen es la cuenta real de sus filas; desde la
  versión 1.0.0, ninguna fila queda pendiente.

Si una falla, no se arregla el test: se actualiza el documento (o, si la variable, el
comando o la ruta de verdad ya no existen, se quita de ellos).
"""

import re
from pathlib import Path

import pytest

from src.workdesk.version import VERSION

ROOT = Path(__file__).resolve().parent.parent

# Variables de entorno que el código lee: `os.getenv("X")`, `get_bool_env("X")`, los parámetros
# de `settings.py` (`IntSetting("X", ...)` y `BoolSetting("X", ...)`, que se leen del
# entorno) y la de la
# contraseña de los usuarios demo (una constante que el comando lee con `os.getenv`).
_ENV_CALL = re.compile(r'(?:getenv|get_bool_env|IntSetting|BoolSetting)\(\s*"([A-Z][A-Z0-9_]*)"')
_ENV_CONSTANT = re.compile(r'[A-Z_]+_ENV = "([A-Z][A-Z0-9_]*)"')

# Una línea de la lista de rutas: `GET       /ruta`, `GET POST  /ruta` (guía de instalación) o
# `GET, POST  /ruta` (PROJECT_CONTEXT).
_ROUTE_LINE = re.compile(
    r"^\s*((?:GET|POST)(?:[,\s]+(?:GET|POST))*)\s+(/\S*)\s*$", re.MULTILINE
)


def _read(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def _environment_variables() -> set[str]:
    found: set[str] = set()

    for path in (ROOT / "src" / "workdesk").rglob("*.py"):
        text = path.read_text(encoding="utf-8")
        found |= set(_ENV_CALL.findall(text))
        found |= set(_ENV_CONSTANT.findall(text))

    return found


def _mentions(text: str, name: str) -> bool:
    return re.search(rf"\b{re.escape(name)}\b", text) is not None


def _normalized(path: str) -> str:
    """`<int:priority_id>`, `<id>` y `<path:filename>` son lo mismo: un parámetro."""
    return re.sub(r"<[^>]+>", "<x>", path)


def _methods_by_route(pairs) -> dict[str, tuple[str, ...]]:
    """Agrupa los métodos por ruta: una misma URL puede declararse en dos reglas.

    `/static` queda fuera: es el servidor de archivos de Flask, no una ruta de WorkDesk, y
    cada documento es libre de mencionarla o no.
    """
    routes: dict[str, set[str]] = {}

    for path, methods in pairs:
        if not path.startswith("/static"):
            routes.setdefault(_normalized(path), set()).update(methods)

    return {path: tuple(sorted(methods)) for path, methods in routes.items()}


def _registered_routes(app) -> dict[str, tuple[str, ...]]:
    return _methods_by_route(
        (rule.rule, rule.methods - {"HEAD", "OPTIONS"}) for rule in app.url_map.iter_rules()
    )


def _documented_routes(text: str) -> dict[str, tuple[str, ...]]:
    return _methods_by_route(
        (path, re.findall(r"GET|POST", methods)) for methods, path in _ROUTE_LINE.findall(text)
    )


def test_the_code_reads_the_environment_variables_this_test_expects():
    # Si el patrón de búsqueda dejara de encontrar variables, las demás pruebas pasarían en
    # vacío: este mínimo lo impide.
    found = _environment_variables()

    assert {"SECRET_KEY", "DATABASE_URL", "AUTO_CLOSE_HOURS", "SLA_ENABLED"} <= found
    assert len(found) >= 20


@pytest.mark.parametrize("document", [".env.example", "docs/16_instalacion_y_operacion.md", "PROJECT_CONTEXT.md"])
def test_every_environment_variable_is_documented(document):
    text = _read(document)
    missing = sorted(name for name in _environment_variables() if not _mentions(text, name))

    assert not missing, f"{document} no menciona: {missing}"


@pytest.mark.parametrize("document", ["docs/16_instalacion_y_operacion.md", "PROJECT_CONTEXT.md"])
def test_every_command_has_an_example_in_the_docs(app, document):
    text = _read(document)
    # `db` es el grupo de Flask-Migrate: tiene su propia sección en los documentos.
    commands = sorted(set(app.cli.commands) - {"db"})

    assert "run-scheduler" in commands, "el recorrido por los comandos no encuentra los propios"

    missing = [name for name in commands if f"--app src.workdesk {name}" not in text]

    assert not missing, f"{document} no tiene un ejemplo ejecutable de: {missing}"


@pytest.mark.parametrize("document", ["docs/16_instalacion_y_operacion.md", "PROJECT_CONTEXT.md"])
def test_the_route_list_is_the_real_route_map(app, document):
    registered = _registered_routes(app)
    documented = _documented_routes(_read(document))

    # Sin este mínimo, un patrón que dejara de reconocer las líneas haría pasar la prueba
    # en vacío.
    assert len(documented) >= 50, f"no se reconoce la lista de rutas de {document}"

    missing = sorted(set(registered) - set(documented))
    unknown = sorted(set(documented) - set(registered))
    different = sorted(
        path for path in set(registered) & set(documented) if registered[path] != documented[path]
    )

    assert not missing, f"{document} no lista las rutas: {missing}"
    assert not unknown, f"{document} lista rutas que no existen: {unknown}"
    assert not different, f"{document} se equivoca de métodos en: {different}"


def test_every_migration_is_listed_in_the_project_context():
    text = _read("PROJECT_CONTEXT.md")
    slugs = [
        path.stem.split("_", 1)[1]
        for path in sorted((ROOT / "migrations" / "versions").glob("*.py"))
    ]

    assert len(slugs) >= 20

    missing = [slug for slug in slugs if slug not in text]

    assert not missing, f"PROJECT_CONTEXT.md no lista las migraciones: {missing}"


# --- La matriz de trazabilidad (`docs/15_trazabilidad_del_mvp.md`) -------------------------

TRACEABILITY = "docs/15_trazabilidad_del_mvp.md"

# Dónde se define cada tipo de identificador, siempre como un encabezado «## RF-001 — Título».
_DEFINITIONS = {
    "RF": "docs/04_requisitos_funcionales.md",
    "RNF": "docs/05_requisitos_no_funcionales.md",
    "CU": "docs/07_casos_de_uso.md",
    "UI": "docs/11_diseno_de_pantallas.md",
}
_STATES = ("Hecho", "Acotado", "Fuera del MVP", "Pendiente de v1.0.0")
_ID = r"(?:RF|RNF|CU|UI)-\d{3}[A-Z]?"
_TEST_MODULE = re.compile(r"`(test_[a-z0-9_*]+?)(?:\.py)?`")
_SOURCE_FILE = re.compile(r"`([a-z0-9_/]+\.py)`")


def _defined_identifiers() -> set[str]:
    found: set[str] = set()

    for kind, document in _DEFINITIONS.items():
        pattern = rf"^#{{2,4}}\s+({kind}-\d{{3}}[A-Z]?)\s+[—-]"
        found |= set(re.findall(pattern, _read(document), re.MULTILINE))

    return found


def _matrix_rows() -> list[list[str]]:
    """Las filas de las tablas de la matriz: `[id, requisito, estado, dónde, pruebas]`."""
    rows = []

    for line in _read(TRACEABILITY).splitlines():
        if re.match(rf"^\|\s*{_ID}\s*\|", line):
            rows.append([cell.strip() for cell in line.strip().strip("|").split("|")])

    return rows


def test_every_requirement_has_exactly_one_row_in_the_traceability_matrix():
    defined = _defined_identifiers()
    listed = [row[0] for row in _matrix_rows()]

    # Sin este mínimo, un patrón que dejara de reconocer los encabezados o las filas haría
    # pasar la prueba en vacío.
    assert len(defined) >= 300, "no se reconocen los identificadores de los documentos"
    assert len(listed) >= 300, "no se reconocen las filas de la matriz"

    missing = sorted(defined - set(listed))
    invented = sorted(set(listed) - defined)
    repeated = sorted({ident for ident in listed if listed.count(ident) > 1})

    assert not missing, f"{TRACEABILITY} no tiene fila para: {missing}"
    assert not invented, f"{TRACEABILITY} cita identificadores que no existen: {invented}"
    assert not repeated, f"{TRACEABILITY} repite las filas de: {repeated}"


def test_every_row_of_the_traceability_matrix_has_a_known_state():
    wrong = {
        row[0]: row[2]
        for row in _matrix_rows()
        if row[2].replace("*", "") not in _STATES
    }

    assert not wrong, f"estados que no son uno de {_STATES}: {wrong}"


def test_a_released_version_leaves_nothing_pending_in_the_traceability_matrix():
    # «Pendiente de v1.0.0» es un estado de trabajo de la fase 10: con la versión 1.0.0
    # publicada, una fila así diría que se entregó algo que no estaba terminado.
    major = int(VERSION.split(".")[0])
    pending = [row[0] for row in _matrix_rows() if row[2].replace("*", "") == _STATES[-1]]

    assert major < 1 or not pending, f"siguen pendientes en la versión {VERSION}: {pending}"


def test_the_traceability_matrix_only_cites_tests_and_files_that_exist():
    unknown = []

    for row in _matrix_rows():
        where, tests = row[3], row[4]

        for name in _TEST_MODULE.findall(tests):
            if not list((ROOT / "tests").glob(f"{name}.py")):
                unknown.append((row[0], f"tests/{name}.py"))

        for path in _SOURCE_FILE.findall(where):
            if not (ROOT / "src" / "workdesk" / path).exists():
                unknown.append((row[0], f"src/workdesk/{path}"))

    assert not unknown, f"{TRACEABILITY} cita archivos que no existen: {unknown}"


def test_the_roadmap_matrices_cite_tests_that_exist():
    # Las matrices de cada fase se escribieron al cerrarla; un módulo de tests que se partió
    # o cambió de nombre después las dejaba apuntando a un archivo que ya no está. Una fila
    # puede citar un módulo (`test_exports`) o una función concreta.
    sources = "\n".join(
        path.read_text(encoding="utf-8") for path in (ROOT / "tests").glob("test_*.py")
    )
    unknown = []
    checked = 0

    for line in _read("docs/12_roadmap.md").splitlines():
        if not re.match(r"^\|\s*(?:RF|RNF|RN)-\d{2,3}", line):
            continue

        for name in _TEST_MODULE.findall(line.strip().strip("|").split("|")[-1]):
            checked += 1

            if not list((ROOT / "tests").glob(f"{name}.py")) and f"def {name}(" not in sources:
                unknown.append(name)

    assert checked >= 50, "no se reconocen las pruebas citadas en las matrices de docs/12"
    assert not unknown, f"docs/12_roadmap.md cita pruebas que no existen: {unknown}"


def test_the_traceability_summary_is_the_real_count_of_the_rows():
    rows = _matrix_rows()
    counted: dict[str, list[int]] = {}

    for kind in _DEFINITIONS:
        kind_rows = [row for row in rows if row[0].startswith(f"{kind}-")]
        counted[kind] = [len(kind_rows)] + [
            sum(1 for row in kind_rows if row[2].replace("*", "") == state) for state in _STATES
        ]

    written: dict[str, list[int]] = {}
    summary_row = re.compile(r"^\|\s*[^|]*\((RF|RNF|CU|UI)\)\s*\|((?:\s*\d+\s*\|){5})\s*$")

    for line in _read(TRACEABILITY).splitlines():
        match = summary_row.match(line)

        if match:
            written[match.group(1)] = [int(n) for n in re.findall(r"\d+", match.group(2))]

    assert sorted(written) == sorted(_DEFINITIONS), "no se reconoce la tabla del resumen"
    assert written == counted, f"el resumen de {TRACEABILITY} no es la cuenta de sus filas"


# --- Los enlaces de la portada y de las guías -----------------------------------------------

# Los documentos que se leen primero: un enlace roto ahí es lo primero que ve quien llega.
LINKED_DOCUMENTS = (
    "README.md",
    "docs/16_instalacion_y_operacion.md",
    "docs/17_calidad_y_pruebas.md",
    "docs/18_guia_de_uso.md",
)
_MARKDOWN_LINK = re.compile(r"\]\(([^)\s]+)\)")
_HTML_LINK = re.compile(r'(?:src|srcset|href)="([^"]+)"')


def _anchor(heading: str) -> str:
    """El ancla que GitHub da a un encabezado: minúsculas, sin signos y guiones por espacios."""
    text = heading.strip().lower().replace("`", "")
    text = "".join(ch for ch in text if ch.isalnum() or ch in " -_")

    return text.replace(" ", "-")


def _anchors_of(relative: str) -> set[str]:
    return {
        _anchor(match)
        for match in re.findall(r"^#{1,6}\s+(.+?)\s*$", _read(relative), re.MULTILINE)
    }


def _relative_links(relative: str) -> list[str]:
    text = _read(relative)
    links = _MARKDOWN_LINK.findall(text) + _HTML_LINK.findall(text)

    return [link for link in links if not re.match(r"^(?:https?|mailto):", link)]


@pytest.mark.parametrize("document", LINKED_DOCUMENTS)
def test_every_link_points_to_a_file_and_a_heading_that_exist(document):
    links = _relative_links(document)
    broken = []

    # Sin este mínimo, un patrón que dejara de reconocer los enlaces haría pasar la prueba
    # en vacío.
    assert len(links) >= 5, f"no se reconocen los enlaces de {document}"

    for link in links:
        target, _, anchor = link.partition("#")
        path = (ROOT / document).parent / target if target else ROOT / document

        missing_file = not path.exists()
        missing_heading = (
            not missing_file
            and anchor
            and path.suffix == ".md"
            and anchor not in _anchors_of(str(path.relative_to(ROOT)))
        )

        if missing_file or missing_heading:
            broken.append(link)

    assert not broken, f"{document} tiene enlaces rotos: {broken}"
