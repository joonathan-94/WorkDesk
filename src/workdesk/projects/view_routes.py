"""Las vistas de las tareas de un proyecto: Lista y Tablero."""

from flask import render_template, request
from flask_login import current_user

from ..models.tarea import MAX_TASK_TITLE_LENGTH
from ..security import current_actor
from ..tasks.views import (
    DUE_LABELS,
    LANE_LABELS,
    NOBODY,
    UNFINISHED,
    board_lanes,
    list_rows,
    read_filters,
)
from . import bp
from .access import staff_only, visible_project
from .base import full_name
from .routes import page_context
from .states import active_states


@bp.get("/<int:public_id>/list")
@staff_only
def list_page(public_id: int):
    return _view(public_id, "projects/list.html", rows=list_rows)


@bp.get("/<int:public_id>/board")
@staff_only
def board_page(public_id: int):
    return _view(public_id, "projects/board.html", lanes=board_lanes)


def _view(public_id: int, template: str, **loaders):
    project = visible_project(public_id)
    context = page_context(project)
    filters = read_filters(project)

    return render_template(
        template,
        **context,
        **{
            name: load(
                project,
                filters,
                user=current_actor(),
                today=context["today"],
                editable=not project.solo_lectura,
            )
            for name, load in loaders.items()
        },
        filters=filters,
        # A dónde vuelve cada acción: esta misma vista, con sus filtros.
        here=request.full_path.rstrip("?"),
        people=[(NOBODY, "Sin responsable")]
        + sorted(
            (
                (member.usuario_id, full_name(member.usuario))
                for member in project.miembros_vigentes
            ),
            # Uno mismo, primero.
            key=lambda option: (option[0] != current_user.id, option[1].lower()),
        ),
        states=[(UNFINISHED, "Sin terminar")]
        + [(state.id, state.nombre) for state in active_states(project)],
        due_labels=DUE_LABELS,
        lane_labels=LANE_LABELS,
        max_title=MAX_TASK_TITLE_LENGTH,
    )
