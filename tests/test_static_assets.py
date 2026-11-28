"""La caché con huella de los archivos estáticos (`static_assets.py`).

Antes, cada navegación volvía a preguntar por unos 16 archivos (`Cache-Control: no-cache`).
Ahora la URL de cada estático lleva la huella de su contenido y el navegador lo guarda un
año; si el archivo cambia, cambia su URL. La prueba en un navegador de verdad está en
`test_browser.py` (de vuelta a una pantalla ya vista, el servidor no recibe ninguna petición
de un estático).
"""

import mimetypes
import re

from src.workdesk import static_assets
from src.workdesk.static_assets import IMMUTABLE, STATIC_TYPES, static_fingerprint
from tests.ticket_helpers import login

FONT = "vendor/bootstrap-icons/font/fonts/bootstrap-icons.woff2"


def _static_urls(html: str) -> list[str]:
    return re.findall(r'(?:href|src)="(/static/[^"]+)"', html)


def test_every_static_url_carries_the_fingerprint_of_its_content(client, app, make_user, seeded_catalogs):
    pages = [client.get("/login").get_data(as_text=True)]
    login(client, make_user("TECNICO"))
    pages += [client.get(page).get_data(as_text=True) for page in ("/dashboard", "/tickets")]

    for page in pages:
        urls = _static_urls(page)

        assert urls, page

        for url in urls:
            path, _, query = url.partition("?v=")
            filename = path.removeprefix("/static/")

            assert query == static_fingerprint(app.static_folder, filename), url


def test_a_fingerprinted_file_is_kept_for_a_year(client, app):
    fingerprint = static_fingerprint(app.static_folder, "css/app.css")
    response = client.get(f"/static/css/app.css?v={fingerprint}")

    assert response.status_code == 200
    assert response.headers["Cache-Control"] == IMMUTABLE

    revalidated = client.get(
        f"/static/css/app.css?v={fingerprint}", headers={"If-None-Match": response.headers["ETag"]}
    )

    assert revalidated.status_code == 304
    assert revalidated.headers["Cache-Control"] == IMMUTABLE


def test_an_old_or_invented_fingerprint_is_not_kept(client):
    """Una URL con otra huella recibe el archivo de hoy, pero no se fija por un año: si se
    guardara, una copia equivocada quedaría para siempre con ese nombre."""
    for url in ("/static/css/app.css", "/static/css/app.css?v=0123456789abcdef", "/static/css/app.css?x=1"):
        response = client.get(url)

        assert response.status_code == 200
        assert "immutable" not in response.headers.get("Cache-Control", ""), url


def test_the_icon_font_keeps_the_fingerprint_its_style_sheet_gives_it(client, app):
    sheet = client.get("/static/vendor/bootstrap-icons/font/bootstrap-icons.min.css").get_data(as_text=True)
    (query,) = set(re.findall(r'fonts/bootstrap-icons\.woff2\?([0-9a-f]+)"', sheet))

    assert client.get(f"/static/{FONT}?{query}").headers["Cache-Control"] == IMMUTABLE
    assert "immutable" not in client.get(f"/static/{FONT}").headers.get("Cache-Control", "")


def test_the_fingerprint_follows_the_content(tmp_path):
    sheet = tmp_path / "sheet.css"
    sheet.write_text("a { color: red; }", encoding="utf-8")
    first = static_fingerprint(str(tmp_path), "sheet.css")

    assert first == static_fingerprint(str(tmp_path), "sheet.css")

    sheet.write_text("a { color: blue; }", encoding="utf-8")

    assert static_fingerprint(str(tmp_path), "sheet.css") != first


def test_no_fingerprint_outside_the_static_folder(tmp_path):
    (tmp_path / "secret.txt").write_text("no", encoding="utf-8")
    static = tmp_path / "static"
    static.mkdir()

    assert static_fingerprint(str(static), "../secret.txt") is None
    assert static_fingerprint(str(static), "missing.css") is None


def test_the_type_of_each_static_file_does_not_depend_on_the_computer(app, client, monkeypatch):
    """En Windows, Python lee el tipo de cada extensión del registro del sistema, y hay
    equipos con `.js` como `text/plain`: un script así no se ejecuta. WorkDesk los fija."""
    monkeypatch.setitem(mimetypes.types_map, ".js", "text/plain")
    static_assets.register_static_caching(app)

    assert client.get("/static/js/common/layout.js").mimetype == "text/javascript"

    for extension, expected in STATIC_TYPES.items():
        assert mimetypes.guess_type(f"archivo{extension}")[0] == expected


def test_pages_and_downloads_keep_no_store(client):
    assert client.get("/login").headers["Cache-Control"] == "no-store"
