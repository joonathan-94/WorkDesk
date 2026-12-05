"""Recorre el flujo principal de WorkDesk en un navegador de verdad.

Sirve para comprobar una instalación (la propia o una limpia recién hecha) sin hacer clic a
mano. Con WorkDesk en marcha y los datos de demostración cargados (`seed-demo`,
`seed-demo-tickets`):

    python scripts/check_main_flow.py --base http://127.0.0.1:5000 --password CONTRASEÑA_DEMO

Hace lo que haría un equipo de soporte, con las cuentas de demostración:

1. `/health` responde `ok` (la aplicación y PostgreSQL funcionan).
2. Una Solicitante crea un ticket (si la aplicación avisa de tickets parecidos, lo crea de
   todos modos).
3. Un Técnico se lo asigna, inicia el trabajo y lo resuelve.
4. La Solicitante confirma la solución y el ticket queda Cerrado.

Crea **un ticket de prueba** en la base a la que apunte `--base`: úsalo en una instalación de
demostración, no en una con datos reales. Usa Playwright y el Edge del equipo, como las
pruebas de navegador (`tests/test_browser.py`); no descarga navegadores. Termina con error si
algún paso falla.
"""

import argparse
import json
import re
import sys
import time
import urllib.request

from playwright.sync_api import sync_playwright

REQUESTER = "lorena.torres"
TECHNICIAN = "valentina.pizarro"


def health(base: str) -> None:
    with urllib.request.urlopen(f"{base}/health", timeout=10) as response:
        data = json.load(response)

    if data.get("status") != "ok":
        raise SystemExit(f"/health no responde ok: {data}")


def login(browser, base: str, username: str, password: str):
    page = browser.new_context(viewport={"width": 1280, "height": 900}).new_page()
    page.goto(f"{base}/login")
    page.get_by_label("Usuario").fill(username)
    page.locator("#password").fill(password)
    page.get_by_role("button", name="Iniciar sesión").click()
    page.wait_for_url("**/dashboard")

    return page


def confirm(page) -> None:
    """Pulsa el botón de envío de una pantalla de confirmación."""
    page.locator(
        "main form button[type=submit].btn-primary, "
        "main form button[type=submit].btn-success, "
        "main form button[type=submit].btn-danger"
    ).last.click()
    page.wait_for_load_state()


def expect(page, text: str, step: str) -> None:
    body = page.locator("body").inner_text()

    if text not in body:
        raise SystemExit(f"{step}: no aparece «{text}» en la pantalla.")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--base", default="http://127.0.0.1:5000", help="dirección de WorkDesk")
    parser.add_argument("--password", required=True, help="contraseña de las cuentas de demostración")
    args = parser.parse_args()
    base = args.base.rstrip("/")

    if not base.startswith(("http://", "https://")):
        parser.error("--base debe empezar por http:// o https://")
    started = time.perf_counter()

    health(base)
    print("ok  /health responde ok")

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="msedge", headless=True)

        requester = login(browser, base, REQUESTER, args.password)
        requester.goto(f"{base}/tickets/new")
        requester.get_by_label("Título").fill("Prueba del flujo principal: la impresora no imprime")
        requester.get_by_label("Descripción").fill("Comprobación automática de una instalación.")
        requester.get_by_label("Categoría").select_option(index=1)
        requester.get_by_role("button", name="Crear ticket").click()
        requester.wait_for_load_state()
        again = requester.get_by_role("button", name=re.compile("Crear de todos modos"))

        if again.count():
            again.click()

        requester.wait_for_url(re.compile(r".*/tickets/\d+$"))
        number = re.search(r"/tickets/(\d+)$", requester.url).group(1)
        print(f"ok  la Solicitante crea el ticket #{number}")

        technician = login(browser, base, TECHNICIAN, args.password)
        technician.goto(f"{base}/tickets/{number}")
        technician.get_by_role("button", name="Asignarme").click()
        technician.wait_for_load_state()
        expect(technician, "Asignado", "asignación")
        print("ok  el Técnico se asigna el ticket (Asignado)")

        technician.goto(f"{base}/tickets/{number}/status/start")
        confirm(technician)
        expect(technician, "En progreso", "inicio del trabajo")
        print("ok  el Técnico inicia el trabajo (En progreso)")

        technician.goto(f"{base}/tickets/{number}/status/resolve")
        technician.get_by_label(re.compile("solución", re.IGNORECASE)).first.fill("Resuelto durante la comprobación.")
        confirm(technician)
        expect(technician, "Resuelto", "resolución")
        print("ok  el Técnico resuelve el ticket (Resuelto)")

        requester.goto(f"{base}/tickets/{number}/status/confirm")
        confirm(requester)
        expect(requester, "Cerrado", "confirmación")
        print("ok  la Solicitante confirma la solución (Cerrado)")

        browser.close()

    print(f"El flujo principal funciona ({time.perf_counter() - started:.1f} s).")

    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    raise SystemExit(main())
