"""WorkDesk es una aplicación 100 % local o de intranet (docs/13, principio P1).

No depende de Internet ni de servicios externos: ni correo, ni SMS, ni nube, ni APIs de
terceros. La plantilla y la hoja de estilos ya se vigilan en `test_frontend_conventions`
(ningún recurso remoto); estas pruebas vigilan el lado de Python: que el código de la
aplicación no importe ninguna biblioteca de red y que `requirements.txt` no traiga un
cliente de servicios externos.

Si un test falla porque hace falta de verdad algo de esto, no se «arregla» el test: es una
decisión de arquitectura que se explica y se aprueba antes (docs/10 y docs/13, principio P1).
"""

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "src" / "workdesk"

# Módulos con los que un programa habla con otra máquina (`urllib.parse` y `ipaddress` no:
# solo interpretan texto).
NETWORK_MODULES = (
    "requests",
    "urllib.request",
    "urllib3",
    "httpx",
    "aiohttp",
    "websockets",
    "socket",
    "http.client",
    "smtplib",
    "imaplib",
    "poplib",
    "ftplib",
    "telnetlib",
    "xmlrpc.client",
    "paramiko",
)

# Clientes de servicios externos: correo, SMS, nube, colas y cachés de red.
EXTERNAL_SERVICE_PACKAGES = {
    "requests",
    "httpx",
    "aiohttp",
    "urllib3",
    "boto3",
    "botocore",
    "google-cloud-storage",
    "azure-storage-blob",
    "sendgrid",
    "twilio",
    "slack-sdk",
    "redis",
    "celery",
    "kombu",
    "pika",
    "paramiko",
    "flask-mail",
    "authlib",
    "flask-socketio",
}

# El nombre del paquete es lo que hay antes del primer carácter de versión o de extras.
PACKAGE_NAME = re.compile(r"[A-Za-z0-9_.-]+")


def imported_modules(path: Path) -> set[str]:
    names = set()

    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            names.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            names.add(node.module)
            names.update(f"{node.module}.{alias.name}" for alias in node.names)

    return names


def network_imports() -> list[str]:
    found = []

    for path in sorted(SOURCE.rglob("*.py")):
        for name in imported_modules(path):
            if any(name == module or name.startswith(f"{module}.") for module in NETWORK_MODULES):
                found.append(f"{path.relative_to(ROOT).as_posix()} importa {name}")

    return found


def test_the_application_code_imports_no_network_library():
    assert network_imports() == [], (
        "WorkDesk es local o de intranet: el código de la aplicación no abre conexiones "
        "(docs/13, principio P1)."
    )


def test_the_runtime_requirements_have_no_client_for_an_external_service():
    names = {
        PACKAGE_NAME.match(line.strip()).group(0).lower()
        for line in (ROOT / "requirements.txt").read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith(("#", "-"))
    }

    assert names, "requirements.txt no se pudo leer"
    assert names & EXTERNAL_SERVICE_PACKAGES == set()


def test_the_check_would_catch_a_network_import(tmp_path):
    # El recorrido no es decorativo: sobre un archivo con un import de red, lo encuentra.
    sample = tmp_path / "envia.py"
    sample.write_text("import smtplib\nfrom urllib.request import urlopen\n", encoding="utf-8")

    names = imported_modules(sample)

    assert "smtplib" in names
    assert "urllib.request" in names
