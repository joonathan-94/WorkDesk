"""La versión de WorkDesk (`src/workdesk/version.py`): un solo número, el mismo en todas partes.

La ve el Administrador en «Estado del sistema» y la dice el README. No aparece en `/health`,
que es público: la versión exacta solo le sirve a quien busca un fallo conocido de ella.
"""

import re
from pathlib import Path

from src.workdesk.version import VERSION
from tests.ticket_helpers import login

ROOT = Path(__file__).resolve().parent.parent


def test_the_version_is_semantic():
    assert re.fullmatch(r"\d+\.\d+\.\d+", VERSION)


def test_the_readme_states_the_version_of_the_code():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")

    assert f"Versión {VERSION}" in readme


def test_the_administrator_sees_the_version_in_the_system_status(app, client, make_user):
    login(client, make_user("ADMINISTRADOR", "admin_version"))

    page = client.get("/admin/system").get_data(as_text=True)

    assert "Versión" in page
    assert VERSION in page


def test_the_public_health_check_does_not_reveal_the_version(client):
    response = client.get("/health")

    assert VERSION not in response.get_data(as_text=True)
    assert "version" not in response.get_data(as_text=True).lower()
