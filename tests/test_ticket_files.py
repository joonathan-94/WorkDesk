"""Archivos de un ticket, rediseño de `v0.9.0` (docs/06, RN-160).

Cubre lo que se añadió sobre los adjuntos de siempre (`test_ticket_attachments`):

- los comprimidos y las imágenes webp, cada uno con su firma de bytes;
- la vista previa de las imágenes (autorización, cabeceras y revalidación con `ETag`);
- «Descargar todo»: un ZIP con lo que esa persona ve, sin nombres repetidos;
- la tarjeta del solicitante y su filtro del listado (`solicitante=<id>`, solo personal);
- la línea de tiempo: el icono de cada evento y la agrupación de una misma operación.
"""

import re
import zipfile
from datetime import UTC, datetime
from io import BytesIO
from types import SimpleNamespace

import pytest

from src.workdesk.models import CommentType, TicketEvent
from src.workdesk.models.tone import Tone
from src.workdesk.tickets import attachments as attachment_service
from src.workdesk.tickets import storage
from src.workdesk.tickets.history import EVENT_STYLES, event_style
from src.workdesk.tickets.queries import requester_ticket_counts
from src.workdesk.tickets.routes.detail import _history_groups
from tests.test_ticket_attachments import (
    PDF,
    PNG,
    attach,
    comment_on,
    files_in,
    new_ticket,
    upload,
)
from tests.ticket_helpers import login, make_ticket, set_state

TAR = b"x" * 257 + b"ustar\x0000" + b"\x00" * 250
WEBP = b"RIFF\x24\x00\x00\x00WEBPVP8 " + b"fake-webp" * 10


@pytest.fixture()
def team(make_user, catalog):
    return {
        "req": make_user("SOLICITANTE", username="req1", nombre="Javiera", apellido="Torres"),
        "other": make_user("SOLICITANTE", username="req2", nombre="Paula", apellido="Contreras"),
        "tec": make_user("TECNICO", username="tec1", nombre="Diego", apellido="Soto"),
        "sup": make_user("SUPERVISOR", username="sup1", nombre="Camila", apellido="Rojas"),
    }


# --- Tipos y firmas ---------------------------------------------------------


@pytest.mark.parametrize(
    ("name", "data", "mime_type"),
    [
        ("respaldo.zip", b"PK\x03\x04" + b"data" * 10, "application/zip"),
        ("vacio.zip", b"PK\x05\x06" + b"\x00" * 18, "application/zip"),
        ("fotos.7z", b"7z\xbc\xaf\x27\x1c" + b"data" * 10, "application/x-7z-compressed"),
        ("logs.rar", b"Rar!\x1a\x07\x01\x00" + b"data" * 10, "application/vnd.rar"),
        ("carpeta.tar", TAR, "application/x-tar"),
        ("carpeta.tar.gz", b"\x1f\x8b\x08" + b"data" * 10, "application/gzip"),
        ("carpeta.tgz", b"\x1f\x8b\x08" + b"data" * 10, "application/gzip"),
        ("datos.bz2", b"BZh91AY" + b"data" * 10, "application/x-bzip2"),
        ("datos.xz", b"\xfd7zXZ\x00" + b"data" * 10, "application/x-xz"),
        ("datos.zst", b"\x28\xb5\x2f\xfd" + b"data" * 10, "application/zstd"),
        ("foto.webp", WEBP, "image/webp"),
    ],
)
def test_compressed_files_and_webp_images_are_accepted(tmp_path, name, data, mime_type):
    stored = storage.store_upload(upload(name, data), tmp_path, 10_000)

    assert stored.mime_type == mime_type
    assert len(files_in(tmp_path)) == 1


@pytest.mark.parametrize(
    ("name", "data"),
    [
        # Un ejecutable renombrado no pasa por comprimido.
        ("instalador.zip", b"MZ\x90\x00" + b"exe" * 10),
        ("fotos.7z", b"PK\x03\x04" + b"data" * 10),
        ("logs.rar", b"\x1f\x8b\x08" + b"data" * 10),
        ("carpeta.tar", b"x" * 600),
        ("datos.xz", b"BZh91AY" + b"data" * 10),
        ("foto.webp", PNG),
    ],
)
def test_a_file_whose_content_does_not_match_its_extension_is_rejected(tmp_path, name, data):
    with pytest.raises(storage.UploadError, match="no coincide"):
        storage.store_upload(upload(name, data), tmp_path, 10_000)

    assert files_in(tmp_path) == []


def test_each_file_has_its_group_and_icon():
    assert storage.file_kind("captura.PNG") == "image"
    assert storage.file_kind("informe.pdf") == "document"
    assert storage.file_kind("respaldo.tar.gz") == "archive"
    assert storage.file_icon("informe.pdf") == "file-earmark-pdf"
    assert storage.file_icon("planilla.xlsx") == "file-earmark-excel"
    assert storage.file_icon("respaldo.7z") == "file-earmark-zip"
    assert [code for code, _label in storage.file_kinds()] == ["image", "document", "archive"]
    assert storage.is_previewable("image/webp")
    assert not storage.is_previewable("application/pdf")


# --- Vista previa ----------------------------------------------------------


def _preview(public_id, file_id):
    return f"/tickets/{public_id}/attachments/{file_id}/preview"


def test_an_image_preview_is_shown_inline_and_revalidated(client, app, catalog, team):
    public_id = new_ticket(app, catalog, team)

    with app.app_context():
        (image,) = attach(public_id, team)
        file_id, digest = image.id, image.hash

    login(client, team["req"])
    response = client.get(_preview(public_id, file_id))

    assert response.status_code == 200
    assert response.mimetype == "image/png"
    assert "attachment" not in response.headers.get("Content-Disposition", "")
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["Content-Security-Policy"] == "default-src 'none'; sandbox"
    assert response.headers["Cache-Control"] == "private, no-cache"
    assert response.headers["ETag"].strip('"') == digest
    assert response.get_data() == PNG

    # Si no cambió, el navegador recibe un 304 vacío (la autorización se comprobó igual).
    again = client.get(_preview(public_id, file_id), headers={"If-None-Match": f'"{digest}"'})

    assert again.status_code == 304
    assert again.get_data() == b""


def test_only_images_have_a_preview(client, app, catalog, team):
    public_id = new_ticket(app, catalog, team)

    with app.app_context():
        (document,) = attach(public_id, team, files=[upload("informe.pdf", PDF)])
        file_id = document.id

    login(client, team["req"])

    assert client.get(_preview(public_id, file_id)).status_code == 404


def test_the_preview_follows_who_can_see_the_file(client, app, catalog, team):
    public_id = new_ticket(app, catalog, team)

    with app.app_context():
        note = comment_on(public_id, team, kind=CommentType.INTERNO, text="Solo el equipo")
        (internal,) = attach(public_id, team, who="tec", comment=note)
        file_id = internal.id

    login(client, team["req"])
    assert client.get(_preview(public_id, file_id)).status_code == 404

    client.post("/logout")
    login(client, team["other"])
    assert client.get(_preview(public_id, file_id)).status_code == 404

    client.post("/logout")
    login(client, team["tec"])
    assert client.get(_preview(public_id, file_id)).status_code == 200


# --- Descargar todo ---------------------------------------------------------


def _archive(public_id):
    return f"/tickets/{public_id}/attachments/archive"


def _names(response) -> list[str]:
    with zipfile.ZipFile(BytesIO(response.get_data())) as archive:
        return sorted(archive.namelist())


def test_download_all_brings_only_what_that_person_sees(client, app, catalog, team):
    public_id = new_ticket(app, catalog, team)

    with app.app_context():
        attach(public_id, team, files=[upload("captura.png"), upload("informe.pdf", PDF)])
        attach(public_id, team, files=[upload("captura.png")])
        note = comment_on(public_id, team, kind=CommentType.INTERNO, text="Solo el equipo")
        attach(public_id, team, who="tec", files=[upload("interno.png")], comment=note)

    login(client, team["req"])
    response = client.get(_archive(public_id))

    assert response.status_code == 200
    assert response.mimetype == "application/zip"
    assert f"ticket-{public_id}-archivos.zip" in response.headers["Content-Disposition"]
    assert response.headers["Cache-Control"] == "private, no-store"
    # La nota interna no llega, y dos archivos con el mismo nombre no se pisan.
    assert _names(response) == ["captura (2).png", "captura.png", "informe.pdf"]

    client.post("/logout")
    login(client, team["tec"])

    assert "interno.png" in _names(client.get(_archive(public_id)))


def test_download_all_works_on_a_closed_ticket(client, app, catalog, team):
    public_id = new_ticket(app, catalog, team)

    with app.app_context():
        attach(public_id, team)

    set_state(app, public_id, "CERRADO")
    login(client, team["req"])

    assert _names(client.get(_archive(public_id))) == ["captura.png"]


def test_without_files_there_is_nothing_to_download(client, app, catalog, team):
    public_id = new_ticket(app, catalog, team)
    login(client, team["req"])

    response = client.get(_archive(public_id))

    assert response.status_code == 302
    assert response.headers["Location"].endswith(f"/tickets/{public_id}#archivos")
    assert "no tiene archivos" in client.get(f"/tickets/{public_id}").get_data(as_text=True)


def test_a_too_large_set_is_refused_with_a_message(client, app, catalog, team, monkeypatch):
    public_id = new_ticket(app, catalog, team)

    with app.app_context():
        attach(public_id, team)

    monkeypatch.setattr(attachment_service, "MAX_ARCHIVE_BYTES", 10)
    login(client, team["req"])

    response = client.get(_archive(public_id))

    assert response.status_code == 302
    assert "descárgalos de a uno" in client.get(f"/tickets/{public_id}").get_data(as_text=True)


def test_a_stranger_cannot_download_the_set(client, app, catalog, team):
    public_id = new_ticket(app, catalog, team)

    with app.app_context():
        attach(public_id, team)

    login(client, team["other"])

    assert client.get(_archive(public_id)).status_code == 404


def test_repeated_names_get_a_number():
    used: set[str] = set()

    assert attachment_service._unique_name("Informe.pdf", used) == "Informe.pdf"
    assert attachment_service._unique_name("informe.PDF", used) == "informe (2).PDF"
    assert attachment_service._unique_name("informe.pdf", used) == "informe (3).pdf"
    assert attachment_service._unique_name("LEEME", used) == "LEEME"
    assert attachment_service._unique_name("leeme", used) == "leeme (2)"


# --- El solicitante en el detalle y su filtro del listado ---------------------


def test_staff_sees_the_requester_card_and_the_requester_does_not(client, app, catalog, team):
    public_id = new_ticket(app, catalog, team)

    login(client, team["tec"])
    staff = client.get(f"/tickets/{public_id}").get_data(as_text=True)

    assert "Ver sus tickets" in staff
    assert f"solicitante={team['req']['id']}" in staff
    assert "mailto:" in staff

    client.post("/logout")
    login(client, team["req"])
    requester = client.get(f"/tickets/{public_id}").get_data(as_text=True)

    assert "Ver sus tickets" not in requester
    assert "mailto:" not in requester


def test_the_requester_filter_lists_their_tickets_and_matches_the_count(
    client, app, catalog, team
):
    mine = new_ticket(app, catalog, team)
    other = make_ticket(app, catalog, team["other"]["id"], requester_ids=[team["other"]["id"]])

    with app.app_context():
        counts = requester_ticket_counts([team["req"]["id"]])

    assert counts == {team["req"]["id"]: (1, 1)}

    login(client, team["sup"])
    page = client.get(f"/tickets?vista=todos&solicitante={team['req']['id']}").get_data(
        as_text=True
    )

    assert f"/tickets/{mine}" in page
    assert f"/tickets/{other}" not in page


def test_the_requester_filter_does_not_exist_for_a_requester(client, app, catalog, team):
    """Un Solicitante ve sus tickets con o sin el parámetro: no le sirve para deducir nada."""
    mine = new_ticket(app, catalog, team)
    login(client, team["req"])

    plain = _listed(client.get("/tickets?vista=todos"))
    filtered = _listed(client.get(f"/tickets?vista=todos&solicitante={team['other']['id']}"))

    assert plain == filtered == {mine}


def _listed(response) -> set[str]:
    return set(re.findall(r'href="/tickets/(\d+)"', response.get_data(as_text=True)))


# --- La línea de tiempo -------------------------------------------------------


def test_every_event_has_an_icon_a_tone_and_a_group():
    assert set(EVENT_STYLES) == set(TicketEvent)

    for icon, tone, group in EVENT_STYLES.values():
        assert icon
        assert tone in {t.value for t in Tone}
        assert group in {"conversacion", "cambios"}

    assert event_style("EVENTO_QUE_NO_EXISTE") == ("dot", "gray", "cambios")


def _row(event, actor_id, at):
    return {
        "entry": SimpleNamespace(
            tipo_evento=event, actor_usuario_id=actor_id, actor=None, fecha_hora=at
        )
    }


def test_the_events_of_one_operation_go_together():
    at = datetime(2026, 12, 1, 10, 0, tzinfo=UTC)
    later = datetime(2026, 12, 1, 10, 5, tzinfo=UTC)
    groups = _history_groups(
        [
            _row("ESTADO_CAMBIADO", 1, at),
            _row("COMENTARIO_AGREGADO", 1, at),
            _row("TECNICO_ASIGNADO", 2, at),
            _row("TICKET_RESUELTO", 1, later),
        ]
    )

    assert [len(group["rows"]) for group in groups] == [2, 1, 1]
    assert groups[0]["kinds"] == {"cambios", "conversacion"}
    assert groups[0]["icon"] == EVENT_STYLES[TicketEvent.ESTADO_CAMBIADO][0]


def test_the_history_shows_the_timeline_with_its_filters(client, app, catalog, team):
    public_id = new_ticket(app, catalog, team)

    with app.app_context():
        comment_on(public_id, team, text="Revisando")

    login(client, team["tec"])
    page = client.get(f"/tickets/{public_id}").get_data(as_text=True)

    assert 'class="timeline"' in page
    assert 'data-history-kinds="conversacion"' in page
    assert 'data-history-kind="cambios"' in page


def test_the_screens_with_files_load_their_styles(client, app, catalog, team):
    """La subida de archivos y el visor viven en `files.css`, que solo cargan las pantallas
    que los usan (cierre de `v0.9.0`). Si una la perdiera, seguiría funcionando pero se
    vería sin estilos: ninguna otra prueba lo notaría."""
    public_id = new_ticket(app, catalog, team)
    login(client, team["tec"])

    for url in (f"/tickets/{public_id}", "/tickets/new"):
        page = client.get(url).get_data(as_text=True)

        assert "/static/css/ticket.css" in page, url
        assert "/static/css/files.css" in page, url
