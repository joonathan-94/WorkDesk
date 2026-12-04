"""`scripts/measure_scale.py`: la medición de rendimiento se puede repetir y es segura.

El script carga una instalación de demostración en un esquema desechable de `workdesk_test`,
multiplica los tickets y recorre las pantallas con un usuario de cada rol. Aquí se comprueba,
con muy pocos datos, que funciona de punta a punta, que no deja nada en la base y que se
niega a trabajar sobre cualquier base que no sea `workdesk_test`.
"""

import os
import subprocess
import sys
from pathlib import Path

from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

from tests.database import checked_database_url

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "measure_scale.py"


def run_script(*args, **env):
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        cwd=ROOT,
        env={**os.environ, "PYTHONUTF8": "1", **env},
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=300,
        check=False,
    )


def test_the_measurement_runs_end_to_end_and_leaves_nothing_behind():
    engine = create_engine(checked_database_url())

    result = run_script("--tickets", "300", "--repeats", "1")

    assert result.returncode == 0, f"{result.stdout[-800:]}\n{result.stderr[-1500:]}"

    for role in ("Solicitante", "Técnico", "Supervisor", "Administrador"):
        assert role in result.stdout

    assert "Todas las pantallas: mediana" in result.stdout
    assert "ERROR" not in result.stdout

    with engine.connect() as connection:
        left = connection.scalar(
            text("SELECT count(*) FROM information_schema.schemata WHERE schema_name = 'wd_scale'")
        )

    engine.dispose()

    assert left == 0


def test_the_measurement_refuses_any_database_but_the_test_one():
    # La protección es la de las pruebas (`checked_database_url`): se detiene antes de
    # conectarse, así que no hace falta que la base exista.
    other = make_url(checked_database_url()).set(database="workdesk_dev")
    url = other.render_as_string(hide_password=False)

    result = run_script("--tickets", "300", TEST_DATABASE_URL=url)

    assert result.returncode != 0
    assert "workdesk_test" in result.stderr
