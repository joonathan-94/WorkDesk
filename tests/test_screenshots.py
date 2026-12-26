"""Las capturas de la documentación y el script que las genera (`scripts/capture_screenshots.py`).

No abren un navegador: comprueban lo que se puede romper sin que nadie lo vea. Que las
cuentas que usa el script sigan existiendo en la demostración (si se renombra a una persona,
el script fallaría al ejecutarse mucho después), que la defensa contra publicar una ruta o un
error funcione, y que las imágenes guardadas en `docs/assets/screenshots/` sean imágenes de
verdad y pesen poco.
"""

import importlib.util
import sys
from pathlib import Path

import pytest

from src.workdesk.seeds.demo import DEMO_USERS
from src.workdesk.seeds.demo_assets_data import DEMO_ASSETS
from src.workdesk.seeds.demo_projects_data import (
    DEMO_PROJECTS,
    INVENTORY,
    NETWORK,
    RENEWAL,
)

ROOT = Path(__file__).resolve().parent.parent
SHOTS = ROOT / "docs" / "assets" / "screenshots"
PNG = b"\x89PNG\r\n\x1a\n"
JPEG = b"\xff\xd8\xff"

# El tamaño máximo de todas las capturas juntas y de cada una (una imagen de más de 1 MB casi
# siempre es una foto o un degradado que conviene guardar como JPEG). El total subió de 3 a 4 MB
# con las tres capturas del tema oscuro (`v1.1.0`).
MAX_TOTAL_BYTES = 4 * 1024 * 1024
MAX_EACH_BYTES = 1024 * 1024


def load_script(name: str):
    pytest.importorskip("playwright")
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)

    return module


def demo_role(username: str) -> str | None:
    return next((user.rol for user in DEMO_USERS if user.username == username), None)


def test_the_accounts_the_scripts_use_exist_in_the_demonstration_with_the_right_role():
    capture = load_script("capture_screenshots")
    flow = load_script("check_main_flow")

    assert demo_role(capture.SUPERVISOR) == "SUPERVISOR"
    assert demo_role(capture.TECHNICIAN) == "TECNICO"
    assert demo_role(capture.REQUESTER) == "SOLICITANTE"
    assert capture.EXAMPLE_ASSET in {asset.code for asset in DEMO_ASSETS}
    assert demo_role(flow.REQUESTER) == "SOLICITANTE"
    assert demo_role(flow.TECHNICIAN) == "TECNICO"


@pytest.mark.parametrize(
    "text",
    [
        "Archivo guardado en C:\\Users\\alguien\\Desktop\\informe.pdf",
        "Ruta: /home/alguien/proyecto",
        "Ruta: /Users/alguien/proyecto",
        "Traceback (most recent call last):",
        "Internal Server Error",
    ],
)
def test_a_screen_with_a_path_or_an_error_is_never_captured(text):
    capture = load_script("capture_screenshots")

    assert capture.forbidden_in(text)


def test_the_projects_the_script_opens_exist_in_the_demonstration():
    capture = load_script("capture_screenshots")
    tasks = {task.title for item in RENEWAL.tasks for task in item.children}

    assert DEMO_PROJECTS[:3] == (RENEWAL, NETWORK, INVENTORY)
    assert capture.CLASSIC_PROJECT == RENEWAL.name
    assert capture.KANBAN_PROJECT == NETWORK.name
    assert capture.SCRUM_PROJECT == INVENTORY.name
    assert capture.SAVED_VIEW in {view.name for view in RENEWAL.views}
    assert capture.EXAMPLE_TASK in tasks


def test_a_screen_with_the_name_of_the_system_user_is_never_captured(monkeypatch):
    capture = load_script("capture_screenshots")
    monkeypatch.setattr(capture.getpass, "getuser", lambda: "usuariosecreto")

    assert capture.forbidden_in("Respaldo hecho por UsuarioSecreto")


def test_an_ordinary_screen_is_captured():
    capture = load_script("capture_screenshots")

    assert capture.forbidden_in("Hola, Marcela. Tienes 3 tickets críticos sin asignar.") == []


def test_the_screenshots_exist_are_real_images_and_weigh_little():
    files = sorted(path for path in SHOTS.iterdir() if path.suffix in (".png", ".jpg"))

    assert len(files) >= 12

    for path in files:
        head = path.read_bytes()[:8]

        assert head.startswith(PNG if path.suffix == ".png" else JPEG), path.name
        assert path.stat().st_size <= MAX_EACH_BYTES, f"{path.name} pesa demasiado"

    assert sum(path.stat().st_size for path in files) <= MAX_TOTAL_BYTES


def test_the_screenshots_are_numbered_without_gaps():
    numbers = sorted(int(path.name[:2]) for path in SHOTS.iterdir() if path.suffix in (".png", ".jpg"))

    assert numbers == list(range(1, len(numbers) + 1))
