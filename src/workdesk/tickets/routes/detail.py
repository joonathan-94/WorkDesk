"""Detalle de un ticket (docs/11, UI-005).

`render_detail` arma todo lo que muestra la pantalla. Lo comparten el GET
del detalle y las rutas que vuelven a mostrarlo con errores (por ejemplo, un
comentario que no pasa la validación).
"""

from datetime import UTC, datetime

from flask import render_template, url_for
from flask_login import current_user, login_required

from ... import settings
from ...attached_files import shown_file
from ...catalogs.service import list_priorities
from ...configuration import value_of
from ...formatting import local_day
from ...models import StateAction
from ...models.comment import MAX_COMMENT_LENGTH
from ...security import (
    CLOSED_STATE,
    RESOLVED_STATE,
    STAFF_ROLES,
    can_assign_self,
    can_attach_files,
    can_change_priority,
    can_comment_publicly,
    can_delete_attachment,
    can_delete_comment,
    can_edit_comment,
    can_edit_ticket,
    can_link_articles,
    can_manage_assets,
    can_manage_assignments,
    can_manage_relations,
    can_manage_requesters,
    can_manage_ticket_tasks,
    can_revoke_edit_lock,
    can_write_internal_note,
    current_actor,
    has_any_role,
)
from ...sla.evaluation import evaluate_ticket_sla
from ...sla.periods import list_periods
from ...tasks.links import tasks_of_ticket
from ...tasks.progress import progress_of
from .. import bp
from ..asset_links import list_asset_links, suggested_assets
from ..attachments import list_attachments
from ..comments import list_comments
from ..forms import CommentForm
from ..history import describe_history_changes, event_style
from ..knowledge_links import list_links
from ..lifecycle import available_actions
from ..locking import current_edit_lock
from ..queries import requester_ticket_counts
from ..relations import KIND_DUPLICATE_OF, KIND_PRINCIPAL_OF, list_relations
from ..service import list_ticket_history
from ..storage import (
    MAX_FILES_PER_REQUEST,
    allowed_extensions,
    file_kinds,
)
from ..tasks import list_ticket_tasks
from .common import my_assignment, ticket_is_closed, visible_ticket_or_404


@bp.get("/<public_id>")
@login_required
def detail(public_id: str):
    return render_detail(visible_ticket_or_404(public_id), CommentForm())


def render_detail(ticket, comment_form):
    """Muestra el detalle del ticket. Lo comparten el GET del detalle y el
    envío de un comentario que no pasa la validación (para mostrar los errores
    sin perder lo escrito).

    Solo reúne lo que la plantilla necesita: qué ve cada rol lo deciden las
    consultas y las políticas, nunca la plantilla, y cada ruta vuelve a
    comprobar la autorización de lo que ofrece.
    """
    is_staff = has_any_role(current_user, *STAFF_ROLES)
    is_closed = ticket_is_closed(ticket)
    now = datetime.now(UTC)

    comments = _comment_rows(ticket, now)
    files = _attachment_rows(
        ticket,
        now,
        {row["comment"].id: row["comment"] for row in comments},
        is_closed=is_closed,
    )
    files_by_comment = _group_by_comment(files)
    history = _history_rows(ticket, is_staff)
    header_actions, validation_actions = _split_state_actions(
        available_actions(ticket, current_user)
    )
    show_relations = can_manage_relations(current_user)
    show_assets = can_manage_assets(current_user)
    asset_links = list_asset_links(ticket) if show_assets else []
    # Apagado el módulo, las tareas desaparecen también de los tickets (RN-190).
    show_tasks = can_manage_ticket_tasks(current_user) and value_of(settings.PROJECTS_ENABLED)
    project_links = tasks_of_ticket(ticket, current_user) if show_tasks else []

    return render_template(
        "tickets/detail.html",
        ticket=ticket,
        history=history,
        history_groups=_history_groups(history),
        is_staff=is_staff,
        is_closed=is_closed,
        # Solo para decidir qué botones mostrar; las rutas de edición
        # comprueban la autorización por sí mismas.
        show_edit=can_edit_ticket(current_user) and not is_closed,
        show_priority=can_change_priority(current_user) and not is_closed,
        state_actions=header_actions,
        validation_actions=validation_actions,
        # Asignación: lo que se ofrece según el rol (cada ruta lo comprueba).
        can_self_assign=can_assign_self(current_user) and not is_closed,
        my_assignment=my_assignment(ticket),
        show_assignment=can_manage_assignments(current_user) and not is_closed,
        show_requesters=can_manage_requesters(current_user) and not is_closed,
        # Comentarios: el formulario se ofrece mientras el ticket esté abierto y
        # el selector de nota interna solo al personal.
        comments=comments,
        files_by_comment=files_by_comment,
        # La pestaña Archivos reúne todos (los del ticket y los de cada comentario o nota
        # que esta persona ve), con su origen.
        all_files=files,
        file_kinds=file_kinds(),
        show_uploader=can_attach_files(current_user, ticket) and not is_closed,
        max_files=MAX_FILES_PER_REQUEST,
        max_upload=value_of(settings.UPLOAD_MAX_BYTES),
        allowed_extensions=allowed_extensions(),
        # Relaciones: solo el personal las ve (el Solicitante no recibe ni la
        # consulta).
        show_relations=show_relations,
        relation_views=list_relations(ticket) if show_relations else [],
        other_editor=_other_editor(ticket, is_closed),
        can_revoke_lock=can_revoke_edit_lock(current_user),
        can_edit_relations=show_relations and not is_closed,
        KIND_DUPLICATE_OF=KIND_DUPLICATE_OF,
        KIND_PRINCIPAL_OF=KIND_PRINCIPAL_OF,
        comment_form=comment_form,
        show_composer=can_comment_publicly(current_user, ticket) and not is_closed,
        can_write_note=can_write_internal_note(current_user),
        max_comment=MAX_COMMENT_LENGTH,
        # El SLA es solo del personal: el Solicitante no recibe ni la consulta.
        sla=evaluate_ticket_sla(ticket.id) if is_staff else None,
        # Artículos vinculados que esta persona puede leer (el filtro está en la consulta).
        article_links=list_links(ticket, current_user),
        can_link_articles=can_link_articles(current_user),
        # Equipos: solo el personal (el Solicitante no recibe ni la consulta).
        show_assets=show_assets,
        asset_links=asset_links,
        suggested_assets=suggested_assets(ticket, asset_links) if show_assets else [],
        # Sus tareas y las de proyectos vinculadas: solo el personal.
        show_tasks=show_tasks,
        tasks=list_ticket_tasks(ticket) if show_tasks else [],
        can_change_tasks=ticket.estado.codigo not in (RESOLVED_STATE, CLOSED_STATE),
        project_links=project_links,
        project_progress=progress_of({link.tarea.proyecto for link in project_links}),
        today=local_day(now),
        sla_period_rows=_sla_period_rows(ticket) if is_staff else [],
        # La tarjeta del solicitante (solo personal): sus datos de contacto y cuántos
        # tickets tiene.
        requester_counts=(
            requester_ticket_counts(r.solicitante_id for r in ticket.solicitantes_vigentes)
            if is_staff
            else {}
        ),
    )


def _sla_period_rows(ticket) -> list[dict]:
    """Los períodos de SLA del ticket con el nombre de su prioridad (solo personal)."""
    names = {priority.id: priority.nombre for priority in list_priorities("")}

    return [
        {"period": period, "priority": names.get(period.prioridad_id, "—")}
        for period in list_periods(ticket.id)
    ]


def _comment_rows(ticket, now) -> list[dict]:
    """Comentarios del ticket con lo que la plantilla necesita de cada uno.

    La lista sale de una consulta que ya filtra por tipo: la nota interna no
    llega nunca al Solicitante (docs/10, sección 57). Los permisos de editar y
    eliminar solo deciden qué enlaces se muestran; cada ruta vuelve a
    comprobarlos.
    """
    return [
        {
            "comment": comment,
            "can_edit": can_edit_comment(current_user, comment, now=now),
            "can_delete": can_delete_comment(current_user, comment, now=now),
        }
        for comment in list_comments(ticket, current_actor())
    ]


def _attachment_rows(ticket, now, comments: dict, *, is_closed: bool) -> list[dict]:
    """Archivos del ticket (ya filtrados por la consulta, igual que los
    comentarios) con cómo mostrarlos, sus enlaces (`delete` solo si esta persona
    puede eliminarlo) y de dónde viene. `comments` son
    los comentarios que esta persona ve, por id (el origen se lee de ahí, sin
    una consulta por archivo)."""

    def url(action: str, attachment) -> str:
        return url_for(
            f"tickets.{action}_ticket_attachment",
            public_id=ticket.public_id,
            attachment_id=attachment.id,
        )

    return [
        {
            **shown_file(attachment),
            "download": url("download", attachment),
            "preview": url("preview", attachment),
            "delete": (
                url("delete", attachment)
                if not is_closed
                and can_delete_attachment(current_user, attachment, now=now)
                else None
            ),
            "origin": _origin(attachment, comments),
        }
        for attachment in list_attachments(ticket, current_actor())
    ]


def _origin(attachment, comments: dict) -> str:
    """«Del ticket», «Comentario de Ana Díaz» o «Nota interna de Ana Díaz»."""
    comment = comments.get(attachment.comentario_id)

    if comment is None:
        return "Del ticket"

    author = f"{comment.autor.nombre} {comment.autor.apellido}"

    return f"Nota interna de {author}" if comment.es_nota_interna else f"Comentario de {author}"


def _group_by_comment(files: list[dict]) -> dict:
    """Los archivos agrupados por el comentario del que cuelgan. Los del ticket
    (sin comentario) quedan bajo la clave `None` y van en la tarjeta «Archivos»;
    los demás se muestran bajo su comentario."""
    grouped: dict = {}

    for row in files:
        grouped.setdefault(row["file"].comentario_id, []).append(row)

    return grouped


def _history_rows(ticket, is_staff: bool) -> list[dict]:
    """Eventos del historial con lo que cada rol puede ver de ellos.

    Las filas internas ya las descarta la consulta. Aquí solo se decide qué
    motivos acompañan a un evento visible:

    - el motivo de un cambio de prioridad, de una espera o de un cierre es una
      nota interna del equipo: el Solicitante ve qué cambió, pero no por qué
      (docs/06, RN-155);
    - el motivo de un rechazo es del propio solicitante: lo ve quien ve el
      ticket.
    """
    return [
        {
            "entry": entry,
            "changes": describe_history_changes(entry),
            "reason": (entry.contexto or {}).get("motivo") if is_staff else None,
            "wait_reason": (
                entry.motivo_espera.nombre
                if is_staff and entry.motivo_espera is not None
                else None
            ),
            "rejection": (entry.contexto or {}).get("motivo_rechazo"),
        }
        for entry in list_ticket_history(ticket, current_actor())
    ]


def _history_groups(rows: list[dict]) -> list[dict]:
    """La línea de tiempo: los eventos que hizo la misma persona en el mismo instante (la
    misma operación, por ejemplo cambiar el estado y dejar un comentario) van juntos en
    una sola entrada. Cada grupo lleva el icono y el tono de su primer evento, y en qué
    filtros aparece («conversación» o «cambios»)."""
    groups: list[dict] = []

    for row in rows:
        entry = row["entry"]
        icon, tone, kind = event_style(entry.tipo_evento)
        last = groups[-1] if groups else None

        if (
            last is not None
            and last["at"] == entry.fecha_hora
            and last["actor_id"] == entry.actor_usuario_id
        ):
            last["rows"].append(row)
            last["kinds"].add(kind)
            continue

        groups.append(
            {
                "at": entry.fecha_hora,
                "actor_id": entry.actor_usuario_id,
                "actor": entry.actor,
                "icon": icon,
                "tone": tone,
                "kinds": {kind},
                "rows": [row],
            }
        )

    return groups


def _split_state_actions(actions):
    """Separa las acciones de estado en las de la cabecera y las de validación.

    Confirmar o rechazar la solución no son botones de la cabecera: se muestran
    en el aviso de «Resuelto» (docs/11, UI-005A), en este orden. Las acciones
    ya llegan filtradas por transición activa y por política; cada ruta vuelve
    a comprobarlas.
    """
    order = (StateAction.RECHAZAR, StateAction.CONFIRMAR)
    validation = sorted(
        (a for a in actions if a.info.action in order),
        key=lambda a: order.index(a.info.action),
    )
    header = [a for a in actions if a not in validation]

    return header, validation


def _other_editor(ticket, is_closed: bool):
    """La persona que está editando el ticket ahora (RN-116), o None.

    Solo se muestra al personal que podría editar y nunca a quien tiene el
    bloqueo.
    """
    if is_closed or not can_edit_ticket(current_user):
        return None

    lock = current_edit_lock(ticket)

    if lock is None or lock.usuario_id == current_user.id:
        return None

    return lock.usuario
