"""Genera las capturas de pantalla de la documentación (`docs/assets/screenshots/`).

Con WorkDesk en marcha sobre una instalación de demostración (`seed-demo`,
`seed-demo-tickets`, `seed-demo-articles`, `seed-demo-assets`, `seed-demo-projects` y
`seed-demo-notifications`, más un Administrador):

    python scripts/capture_screenshots.py --base http://127.0.0.1:5000 \\
        --demo-password CONTRASEÑA_DEMO --admin elliot.alderson --admin-password CONTRASEÑA_ADMIN

Trabaja en dos pasos:

1. **Fotografía la aplicación de verdad**, con la persona de cada rol y los datos de
   demostración: escritorio de 1440 × 900 y celular de 390 × 844 (con el doble de
   píxeles), sin animaciones, de modo que dos ejecuciones den lo mismo. Algunas capturas son
   un momento de uso (un modal abierto, el visor de imágenes, una tarea en el panel). Algunas
   se hacen en el tema oscuro: el navegador pide el oscuro al sistema y las cuentas de la
   demostración siguen al sistema («Según el sistema»), así que no se cambia nada en la base.
2. **Las presenta**: cada pantalla de escritorio va dentro de un marco de navegador sobre un
   fondo con los colores de la marca, los celulares van en un marco de teléfono y la
   portada junta las dos cosas. La presentación se dibuja con HTML en el mismo navegador:
   no hay que editar nada a mano ni instalar nada.

Antes de guardar cada captura se comprueba que la pantalla no muestre nada que no deba llevar
una documentación pública: rutas de carpetas, el nombre de usuario de Windows de quien la
genera o un texto de error.

Usa Playwright y el Edge del equipo (como `tests/test_browser.py`). Para mostrar el visor de
imágenes, la Solicitante adjunta al ticket de ejemplo una captura del error que describe (la
dibuja el propio script), una sola vez.
"""

import argparse
import base64
import getpass
import re
import sys
import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent

DESKTOP = {"width": 1440, "height": 900}
PHONE = {"width": 390, "height": 844}
JPEG_QUALITY = 84
BASE_LABEL = "localhost:5000"

# Las personas de la demostración (`seed-demo`) y el ticket que se usa de ejemplo.
SUPERVISOR = "marcela.rojas"
TECHNICIAN = "valentina.pizarro"
REQUESTER = "lorena.torres"
EXAMPLE_TICKET = "64"  # conversación, nota interna, archivos y un historial completo
ATTACHMENT_NAME = "captura-error-contabilidad.png"
EXAMPLE_ASSET = "IMP-0401"  # acumuló tres fallas: «Revisar reemplazo» (`seed-demo-assets`)
# Los proyectos de `seed-demo-projects`, una vista guardada y una tarea con conversación.
CLASSIC_PROJECT = "Renovación de equipos de la sucursal"
KANBAN_PROJECT = "Mejoras de la red y el wifi"
SCRUM_PROJECT = "Sistema de inventario de la bodega"
SAVED_VIEW = "Compras y entregas"
EXAMPLE_TASK = "Comprar los notebooks de Ventas y Bodega"

# --- Presentación ---------------------------------------------------------------------------

STAGE_CSS = """
* { box-sizing: border-box; margin: 0; }
body {
  font-family: "Segoe UI", Inter, system-ui, sans-serif;
  background:
    radial-gradient(900px 520px at 8% -10%, rgba(37, 99, 235, 0.45), transparent 62%),
    radial-gradient(760px 480px at 105% 110%, rgba(6, 182, 212, 0.32), transparent 60%),
    linear-gradient(160deg, #0b1220 0%, #0f1a33 55%, #0b1220 100%);
}
.stage { display: flex; align-items: center; justify-content: center; position: relative; }
.window {
  border-radius: 14px; overflow: hidden; background: #0f172a;
  box-shadow: 0 40px 90px rgba(2, 6, 23, 0.65), 0 0 0 1px rgba(148, 163, 184, 0.18);
}
.bar { height: 44px; display: flex; align-items: center; gap: 8px; padding: 0 18px; background: #111827; }
.dot { width: 12px; height: 12px; border-radius: 50%; }
.url {
  margin-left: 18px; flex: 1; max-width: 560px; height: 26px; border-radius: 13px;
  background: #1f2937; color: #9ca3af; font-size: 13px; display: flex; align-items: center;
  padding: 0 14px; letter-spacing: 0.01em;
}
.window img, .phone img { display: block; }
.phone {
  padding: 12px; border-radius: 52px; background: #0b1020;
  box-shadow: 0 36px 80px rgba(2, 6, 23, 0.7), 0 0 0 1px rgba(148, 163, 184, 0.22);
}
.phone .screen { border-radius: 40px; overflow: hidden; }
"""


def data_uri(path: Path) -> str:
    return f"data:image/png;base64,{base64.b64encode(path.read_bytes()).decode()}"


def window_html(image: Path, url: str, width: int, height: int) -> str:
    return (
        f'<div class="window" style="width:{width}px">'
        '<div class="bar"><span class="dot" style="background:#ff5f57"></span>'
        '<span class="dot" style="background:#febc2e"></span>'
        '<span class="dot" style="background:#28c840"></span>'
        f'<span class="url">{BASE_LABEL}{url}</span></div>'
        f'<img src="{data_uri(image)}" width="{width}" height="{height}" alt=""></div>'
    )


def phone_html(image: Path, width: int = 390, height: int = 844, style: str = "") -> str:
    return (
        f'<div class="phone" style="{style}"><div class="screen">'
        f'<img src="{data_uri(image)}" width="{width}" height="{height}" alt=""></div></div>'
    )


def image_size(path: Path) -> tuple[int, int]:
    """Ancho y alto en píxeles de una captura PNG (lee la cabecera del archivo)."""
    header = path.read_bytes()[16:24]

    return int.from_bytes(header[:4], "big"), int.from_bytes(header[4:], "big")


# --- Comprobaciones -------------------------------------------------------------------------


def forbidden_in(text: str) -> list[str]:
    """Lo que una captura pública no puede mostrar."""
    found = []
    user = getpass.getuser()

    if user and len(user) > 2 and user.lower() in text.lower():
        found.append("el nombre de usuario del sistema")

    for pattern, what in (
        (r"[A-Za-z]:\\", "una ruta de Windows"),
        (r"/(?:Users|home)/", "una ruta de usuario"),
        (r"Traceback|Internal Server Error", "un error del servidor"),
    ):
        if re.search(pattern, text):
            found.append(what)

    return found


# --- La captura de la aplicación ------------------------------------------------------------


class Capture:
    def __init__(self, browser, base: str, raw: Path, out: Path):
        self.browser = browser
        self.base = base
        self.raw = raw
        self.out = out
        self.saved: list[Path] = []

    def context(self, viewport, *, mobile=False, scheme="light"):
        options = {
            "viewport": viewport,
            "reduced_motion": "reduce",
            "locale": "es-CL",
            "color_scheme": scheme,
        }

        if mobile:
            options |= {"device_scale_factor": 2, "is_mobile": True, "has_touch": True}

        return self.browser.new_context(**options)

    def login(self, username: str, password: str, viewport=DESKTOP, *, mobile=False, scheme="light"):
        page = self.context(viewport, mobile=mobile, scheme=scheme).new_page()
        page.goto(f"{self.base}/login")
        page.get_by_label("Usuario").fill(username)
        page.locator("#password").fill(password)
        page.get_by_role("button", name="Iniciar sesión").click()
        page.wait_for_url("**/dashboard")

        return page

    def take(self, page, name: str) -> Path:
        """Fotografía la pantalla tal cual (sin marco) en la carpeta de trabajo."""
        page.wait_for_load_state("networkidle")
        page.wait_for_timeout(500)
        problems = forbidden_in(page.locator("body").inner_text())

        if problems:
            raise SystemExit(f"{name}: la pantalla muestra {', '.join(problems)}.")

        path = self.raw / f"{name}.png"
        page.screenshot(path=str(path))

        return path

    def present(self, html: str, width: int, height: int, name: str) -> None:
        """Dibuja la presentación y la guarda en la carpeta de la documentación."""
        page = self.context({"width": width, "height": height}).new_page()
        page.set_content(f"<style>{STAGE_CSS}</style>{html}")
        page.wait_for_load_state("networkidle")
        path = self.out / name
        page.screenshot(path=str(path), type="jpeg", quality=JPEG_QUALITY)
        page.context.close()
        self.saved.append(path)
        print(f"ok  {name}  ({path.stat().st_size // 1024} KB)")

    def framed(self, raw: Path, name: str, url: str) -> None:
        width, height = image_size(raw)
        pad = 64
        stage_w, stage_h = width + 2 * pad, height + 44 + 2 * pad
        html = (
            f'<div class="stage" style="width:{stage_w}px;height:{stage_h}px">'
            f"{window_html(raw, url, width, height)}</div>"
        )
        self.present(html, stage_w, stage_h, name)


ERROR_SCREEN = """
<style>
* { box-sizing: border-box; margin: 0; font-family: "Segoe UI", sans-serif; }
body { background: #dfe6ee; padding: 26px; }
.app { background: #fff; border: 1px solid #b8c2cf; height: 628px; position: relative; }
.title { background: #2b5797; color: #fff; padding: 9px 14px; font-size: 14px; }
.menu { background: #f3f5f8; border-bottom: 1px solid #d5dbe3; padding: 7px 14px; font-size: 13px;
  color: #334155; display: flex; gap: 22px; }
.form { padding: 24px 28px; display: grid; grid-template-columns: 160px 1fr 160px 1fr; gap: 14px 18px;
  font-size: 13px; color: #334155; align-items: center; }
.form input { border: 1px solid #c7d0db; padding: 6px 8px; font-size: 13px; width: 100%; }
table { margin: 6px 28px; width: calc(100% - 56px); border-collapse: collapse; font-size: 13px; }
th, td { border: 1px solid #d5dbe3; padding: 6px 8px; text-align: left; }
th { background: #eef2f7; color: #334155; }
.veil { position: absolute; inset: 0; background: rgba(15, 23, 42, 0.28); }
.dialog { position: absolute; left: 50%; top: 52%; transform: translate(-50%, -50%); width: 520px;
  background: #fff; border: 1px solid #94a3b8; box-shadow: 0 18px 50px rgba(15, 23, 42, 0.35); }
.dialog .head { background: #f8fafc; border-bottom: 1px solid #e2e8f0; padding: 10px 14px; font-size: 13px;
  color: #0f172a; }
.dialog .body { display: flex; gap: 16px; padding: 20px 20px 8px; font-size: 14px; color: #0f172a; }
.icon { flex: none; width: 42px; height: 42px; border-radius: 50%; background: #dc2626; color: #fff;
  display: flex; align-items: center; justify-content: center; font-size: 26px; font-weight: 700; }
.small { color: #475569; font-size: 12px; margin-top: 10px; }
.actions { display: flex; justify-content: flex-end; gap: 10px; padding: 16px 20px 18px; }
.btn { border: 1px solid #94a3b8; background: #f1f5f9; padding: 6px 18px; font-size: 13px; }
.btn.primary { background: #2b5797; border-color: #2b5797; color: #fff; }
</style>
<div class="app">
  <div class="title">Contabilidad · Asientos contables</div>
  <div class="menu"><span>Archivo</span><span>Asientos</span><span>Informes</span><span>Ayuda</span></div>
  <div class="form">
    <span>N.º de asiento</span><input value="2026-1184">
    <span>Fecha</span><input value="03-12-2026">
    <span>Glosa</span><input value="Pago proveedores noviembre">
    <span>Centro de costo</span><input value="Finanzas">
  </div>
  <table>
    <tr><th>Cuenta</th><th>Descripción</th><th>Debe</th><th>Haber</th></tr>
    <tr><td>2101</td><td>Proveedores nacionales</td><td>1.250.000</td><td></td></tr>
    <tr><td>1102</td><td>Banco cuenta corriente</td><td></td><td>1.250.000</td></tr>
  </table>
  <div class="veil"></div>
  <div class="dialog">
    <div class="head">Contabilidad</div>
    <div class="body">
      <div class="icon">!</div>
      <div>No se pudo guardar el asiento 2026-1184. La aplicación se cerrará.
        <div class="small">Código ACC-5012 · Permiso denegado en la carpeta compartida
        «Contabilidad».</div></div>
    </div>
    <div class="actions"><span class="btn">Ver detalles</span><span class="btn primary">Aceptar</span></div>
  </div>
</div>
"""


def error_attachment(cap: Capture) -> Path:
    """Una captura verosímil del error del ticket de ejemplo: la dibuja el script."""
    page = cap.context({"width": 1100, "height": 680}).new_page()
    page.set_content(ERROR_SCREEN)
    path = cap.raw / ATTACHMENT_NAME
    page.screenshot(path=str(path))
    page.context.close()

    return path


def open_example_ticket(page, base: str, tab: str | None = None) -> None:
    page.goto(f"{base}/tickets/{EXAMPLE_TICKET}")

    if tab:
        page.get_by_role("tab", name=re.compile(tab)).click()
        page.wait_for_timeout(300)


def ensure_error_attached(cap: Capture, page) -> None:
    """La Solicitante adjunta la captura del error si todavía no está (para el visor)."""
    open_example_ticket(page, cap.base, "Archivos")

    if ATTACHMENT_NAME in page.locator("body").inner_text():
        return

    image = error_attachment(cap)
    # La pestaña también tiene el adjunto del compositor: se usa el de la pestaña a la vista.
    page.locator("[role=tabpanel]:visible input[type=file]").first.set_input_files(str(image))
    # La subida va con progreso y después recarga la página: se espera esa recarga, porque el
    # nombre del archivo ya aparece antes, en la fila del progreso.
    with page.expect_navigation(timeout=20000):
        page.get_by_role("button", name="Subir").click()

    page.wait_for_load_state("networkidle")
    open_example_ticket(page, cap.base, "Archivos")
    page.get_by_text(ATTACHMENT_NAME).first.wait_for()


def capture_supervisor(cap: Capture, password: str, shots: dict[str, Path]) -> None:
    base = cap.base
    supervisor = cap.login(SUPERVISOR, password)
    shots["dashboard"] = cap.take(supervisor, "dashboard")

    supervisor.goto(f"{base}/workload")
    shots["workload"] = cap.take(supervisor, "workload")

    supervisor.goto(f"{base}/reports?periodo=90")
    supervisor.get_by_text("Tickets por estado", exact=True).scroll_into_view_if_needed()
    supervisor.mouse.wheel(0, -260)
    shots["reports"] = cap.take(supervisor, "reports")


def capture_requester(cap: Capture, password: str, shots: dict[str, Path]) -> None:
    base = cap.base
    requester = cap.login(REQUESTER, password)
    ensure_error_attached(cap, requester)
    requester.goto(f"{base}/dashboard")
    shots["requester"] = cap.take(requester, "requester")

    requester.goto(f"{base}/knowledge")
    shots["knowledge"] = cap.take(requester, "knowledge")

    requester.goto(f"{base}/tickets/new")
    requester.get_by_label("Título").fill("La impresora no imprime")
    requester.wait_for_selector(".kb-suggest__item", timeout=5000)
    shots["suggest"] = cap.take(requester, "suggest")


def capture_technician(cap: Capture, password: str, shots: dict[str, Path]) -> None:
    base = cap.base
    technician = cap.login(TECHNICIAN, password)
    technician.goto(f"{base}/tickets")
    shots["list"] = cap.take(technician, "list")

    open_example_ticket(technician, base)
    shots["conversation"] = cap.take(technician, "conversation")

    technician.locator("[data-confirm-modal]", has_text="Resolver").first.click()
    technician.wait_for_selector("dialog[open] textarea")
    technician.locator("dialog[open] textarea").first.fill(
        "Se restituyó el permiso de escritura en la carpeta compartida de Contabilidad."
    )
    shots["modal"] = cap.take(technician, "modal")
    technician.keyboard.press("Escape")

    open_example_ticket(technician, base, "Archivos")
    technician.locator(".file-card__thumb[data-viewer]:visible").first.click()
    technician.wait_for_timeout(500)
    shots["viewer"] = cap.take(technician, "viewer")
    technician.keyboard.press("Escape")

    open_example_ticket(technician, base, "Historial")
    shots["history"] = cap.take(technician, "history")


def capture_assets(cap: Capture, password: str, shots: dict[str, Path]) -> None:
    """Los activos (`v1.2.0`): el inventario y la ficha de un equipo que falla seguido."""
    technician = cap.login(TECHNICIAN, password)
    technician.goto(f"{cap.base}/assets")
    shots["assets"] = cap.take(technician, "assets")

    technician.goto(f"{cap.base}/assets?q={EXAMPLE_ASSET}")
    technician.get_by_role("link", name=EXAMPLE_ASSET).first.click()
    technician.wait_for_url(re.compile(r"/assets/\d+$"))
    shots["asset"] = cap.take(technician, "asset")


def open_project(page, base: str, name: str, tab: str) -> None:
    page.goto(f"{base}/projects?q={name}")
    page.get_by_role("link", name=name).first.click()
    page.wait_for_url(re.compile(r"/projects/\d+$"))
    page.goto(f"{page.url}/{tab}")


def capture_projects(cap: Capture, password: str, shots: dict[str, Path]) -> None:
    """Los proyectos (`v2.0.0`): la portada, las tres vistas, una tarea y «Mis tareas»."""
    supervisor = cap.login(SUPERVISOR, password)
    supervisor.goto(f"{cap.base}/projects")
    shots["projects"] = cap.take(supervisor, "projects")

    open_project(supervisor, cap.base, KANBAN_PROJECT, "board")
    shots["board"] = cap.take(supervisor, "board")

    open_project(supervisor, cap.base, CLASSIC_PROJECT, "list")
    shots["task_list"] = cap.take(supervisor, "task-list")

    supervisor.get_by_role("link", name=EXAMPLE_TASK, exact=True).click()
    supervisor.get_by_role("heading", name=EXAMPLE_TASK).wait_for()
    shots["task_panel"] = cap.take(supervisor, "task-panel")

    open_project(supervisor, cap.base, CLASSIC_PROJECT, "table")
    supervisor.goto(
        cap.base + supervisor.get_by_role("link", name=SAVED_VIEW, include_hidden=True)
        .first.get_attribute("href")
    )
    shots["task_table"] = cap.take(supervisor, "task-table")

    technician = cap.login(TECHNICIAN, password)
    technician.goto(f"{cap.base}/my-tasks")
    shots["my_tasks"] = cap.take(technician, "my-tasks")

    dark = cap.login(SUPERVISOR, password, scheme="dark")
    open_project(dark, cap.base, SCRUM_PROJECT, "board")
    shots["dark_board"] = cap.take(dark, "dark-board")

    phone = cap.login(TECHNICIAN, password, PHONE, mobile=True)
    phone.goto(f"{cap.base}/my-tasks")
    shots["phone_my_tasks"] = cap.take(phone, "phone-my-tasks")
    open_project(phone, cap.base, KANBAN_PROJECT, "board")
    shots["phone_board"] = cap.take(phone, "phone-board")


def capture_admin(cap: Capture, username: str, password: str, shots: dict[str, Path]) -> None:
    base = cap.base
    admin = cap.login(username, password)
    admin.goto(f"{base}/admin")
    shots["admin"] = cap.take(admin, "admin")

    admin.goto(f"{base}/admin/sla")
    shots["sla"] = cap.take(admin, "sla")

    admin.goto(f"{base}/admin/audit")
    shots["audit"] = cap.take(admin, "audit")


def capture_phone(cap: Capture, password: str, shots: dict[str, Path]) -> None:
    phone = cap.login(REQUESTER, password, PHONE, mobile=True)
    shots["phone_dashboard"] = cap.take(phone, "phone-dashboard")
    phone.goto(f"{cap.base}/tickets")
    shots["phone_list"] = cap.take(phone, "phone-list")
    open_example_ticket(phone, cap.base)
    shots["phone_ticket"] = cap.take(phone, "phone-ticket")


def capture_dark(cap: Capture, password: str, shots: dict[str, Path]) -> None:
    """El tema oscuro (`v1.1.0`): el dashboard del personal, un ticket y el celular."""
    supervisor = cap.login(SUPERVISOR, password, scheme="dark")
    shots["dark_dashboard"] = cap.take(supervisor, "dark-dashboard")

    technician = cap.login(TECHNICIAN, password, scheme="dark")
    open_example_ticket(technician, cap.base)
    shots["dark_ticket"] = cap.take(technician, "dark-ticket")

    phone = cap.login(REQUESTER, password, PHONE, mobile=True, scheme="dark")
    shots["dark_phone_dashboard"] = cap.take(phone, "dark-phone-dashboard")
    open_example_ticket(phone, cap.base)
    shots["dark_phone_ticket"] = cap.take(phone, "dark-phone-ticket")


def capture(cap: Capture, args) -> dict[str, Path]:
    shots: dict[str, Path] = {}
    page = cap.context(DESKTOP).new_page()
    page.goto(f"{cap.base}/login")
    shots["login"] = cap.take(page, "login")

    capture_supervisor(cap, args.demo_password, shots)
    capture_requester(cap, args.demo_password, shots)
    capture_technician(cap, args.demo_password, shots)
    capture_assets(cap, args.demo_password, shots)
    capture_projects(cap, args.demo_password, shots)
    capture_admin(cap, args.admin, args.admin_password, shots)
    capture_phone(cap, args.demo_password, shots)
    capture_dark(cap, args.demo_password, shots)

    return shots


# Las capturas enmarcadas en un navegador: (archivo, captura, dirección que se muestra).
FRAMED = (
    ("02-inicio-de-sesion", "login", "/login"),
    ("03-dashboard-personal", "dashboard", "/dashboard"),
    ("04-listado-de-tickets", "list", "/tickets"),
    ("05-ticket-conversacion", "conversation", f"/tickets/{EXAMPLE_TICKET}"),
    ("06-ticket-resolver-en-un-modal", "modal", f"/tickets/{EXAMPLE_TICKET}"),
    ("07-ticket-visor-de-imagenes", "viewer", f"/tickets/{EXAMPLE_TICKET}#archivos"),
    ("08-ticket-historial", "history", f"/tickets/{EXAMPLE_TICKET}#historial"),
    ("09-carga-de-trabajo", "workload", "/workload"),
    ("10-reportes", "reports", "/reports"),
    ("11-base-de-conocimiento", "knowledge", "/knowledge"),
    ("12-crear-ticket-con-sugerencias", "suggest", "/tickets/new"),
    ("13-dashboard-solicitante", "requester", "/dashboard"),
    ("14-administracion", "admin", "/admin"),
    ("15-configuracion-de-sla", "sla", "/admin/sla"),
    ("16-auditoria", "audit", "/admin/audit"),
    ("18-dashboard-oscuro", "dark_dashboard", "/dashboard"),
    ("19-ticket-oscuro", "dark_ticket", f"/tickets/{EXAMPLE_TICKET}"),
    ("21-activos", "assets", "/assets"),
    ("22-ficha-de-un-activo", "asset", "/assets"),
    ("23-proyectos", "projects", "/projects"),
    ("24-tablero", "board", "/projects/2/board"),
    ("25-lista-de-tareas", "task_list", "/projects/1/list"),
    ("26-tarea-en-el-panel", "task_panel", "/projects/1/list"),
    ("27-tabla-con-campos", "task_table", "/projects/1/table"),
    ("28-mis-tareas", "my_tasks", "/my-tasks"),
    ("29-tablero-oscuro", "dark_board", "/projects/3/board"),
)


def present(cap: Capture, s: dict[str, Path]) -> None:
    # Portada: el dashboard del personal en el navegador y el de la Solicitante en el celular.
    hero_w, hero_h = 1600, 1000
    html = (
        f'<div class="stage" style="width:{hero_w}px;height:{hero_h}px">'
        '<div style="position:absolute;left:72px;top:88px">'
        f"{window_html(s['dashboard'], '/dashboard', 1232, 770)}</div>"
        f"{phone_html(s['phone_dashboard'], 312, 675, 'position:absolute;right:86px;bottom:64px')}"
        "</div>"
    )
    cap.present(html, hero_w, hero_h, "01-portada.jpg")

    for name, key, url in FRAMED:
        cap.framed(s[key], f"{name}.jpg", url)

    # Celular: tres pantallas de la Solicitante, la del centro un poco más alta.
    stage_w, stage_h = 1568, 1072
    phones = "".join(
        phone_html(s[key], 390, 844, f"margin:0 26px;transform:translateY({shift}px)")
        for key, shift in (("phone_dashboard", 22), ("phone_list", -22), ("phone_ticket", 22))
    )
    cap.present(
        f'<div class="stage" style="width:{stage_w}px;height:{stage_h}px">{phones}</div>',
        stage_w,
        stage_h,
        "17-movil.jpg",
    )

    # Dos celulares: en oscuro, el dashboard y un ticket de la Solicitante; y los proyectos.
    stage_w = 1060

    for name, keys in (
        ("20-movil-oscuro", ("dark_phone_dashboard", "dark_phone_ticket")),
        ("30-proyectos-en-el-celular", ("phone_my_tasks", "phone_board")),
    ):
        phones = "".join(
            phone_html(s[key], 390, 844, f"margin:0 26px;transform:translateY({shift}px)")
            for key, shift in zip(keys, (-22, 22), strict=True)
        )
        cap.present(
            f'<div class="stage" style="width:{stage_w}px;height:{stage_h}px">{phones}</div>',
            stage_w,
            stage_h,
            f"{name}.jpg",
        )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--base", default="http://127.0.0.1:5000", help="dirección de WorkDesk")
    parser.add_argument("--demo-password", required=True, help="contraseña de las cuentas de demostración")
    parser.add_argument("--admin", required=True, help="usuario del Administrador")
    parser.add_argument("--admin-password", required=True, help="contraseña del Administrador")
    parser.add_argument("--out", default=str(ROOT / "docs" / "assets" / "screenshots"))
    args = parser.parse_args()

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="wd-capturas-") as raw, sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="msedge", headless=True)
        cap = Capture(browser, args.base.rstrip("/"), Path(raw), out)
        shots = capture(cap, args)

        # Las anteriores se borran cuando las nuevas ya están: un fallo no deja la carpeta vacía.
        for old in out.iterdir():
            if old.suffix in (".png", ".jpg"):
                old.unlink()

        present(cap, shots)
        browser.close()

    total = sum(path.stat().st_size for path in cap.saved)
    print(f"{len(cap.saved)} capturas, {total / 1024 / 1024:.1f} MB, en {out}")

    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    raise SystemExit(main())
