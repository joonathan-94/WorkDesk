"""Las vistas de las tareas de un proyecto: Lista, Tablero, Tabla y Gantt."""

from flask import render_template, request, url_for
from flask_login import current_user

from ..models import FieldType, ViewKind
from ..models.tarea import MAX_TASK_TITLE_LENGTH
from ..query_params import int_arg
from ..security import current_actor
from ..tasks.custom import field_people
from ..tasks.gantt import load_gantt
from ..tasks.queries import people_in_fields
from ..tasks.table import (
    NO_GROUP,
    UNTIL,
    all_columns,
    custom_filters,
    group_labels,
    load_table,
    read_options,
)
from ..tasks.views import (
    ALL,
    DUE_LABELS,
    LANE_LABELS,
    NOBODY,
    UNFINISHED,
    WITHOUT,
    board_lanes,
    read_filters,
    task_list,
)
from . import bp
from .access import staff_only, visible_project
from .base import full_name
from .fields import active_fields
from .labels import active_labels
from .queries import latest_event_id
from .routes import page_context
from .saved_views import CURRENT, load_menu, saved_view_url, view_params
from .states import active_states


@bp.get("/<int:public_id>/list")
@staff_only
def list_page(public_id: int):
    return _view(public_id, ViewKind.LISTA, "projects/list.html", tasks=task_list)


@bp.get("/<int:public_id>/board")
@staff_only
def board_page(public_id: int):
    return _view(public_id, ViewKind.TABLERO, "projects/board.html", lanes=board_lanes)


@bp.get("/<int:public_id>/gantt")
@staff_only
def gantt_page(public_id: int):
    return _view(public_id, ViewKind.GANTT, "projects/gantt.html", chart=load_gantt)


def _view(public_id: int, kind: ViewKind, template: str, **loaders):
    project = visible_project(public_id)
    context = page_context(project)
    filters = read_filters(project)

    return render_template(
        template,
        **context,
        **_view_context(project, filters, kind),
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
        lane_labels=LANE_LABELS,
        all_tasks=ALL,
    )


@bp.get("/<int:public_id>/table")
@staff_only
def table_page(public_id: int):
    project = visible_project(public_id)
    context = page_context(project)
    filters = read_filters(project, custom_filters(project))
    options = read_options(project, filters)
    fields = active_fields(project)
    view = _view_context(project, filters, ViewKind.TABLA)
    params = view["params"]

    if view["saved_views"].current is not None:
        # Filtrar u ordenar no cierra la vista guardada: se puede guardar encima.
        params = {**params, CURRENT: [str(view["saved_views"].current.id)]}

    def link(**changes) -> str:
        """Esta misma vista con otros parámetros; None quita uno."""
        return url_for("projects.table_page", public_id=public_id, **{**params, **changes})

    return render_template(
        "projects/table.html",
        **context,
        **{**view, "params": params},
        table=load_table(
            project,
            filters,
            options,
            user=current_actor(),
            today=context["today"],
            editable=not project.solo_lectura,
        ),
        options=options,
        all_columns=all_columns(project),
        groups=[(NO_GROUP, "Sin agrupar"), *group_labels(project).items()],
        # Limpiar los filtros no cambia las columnas, el grupo ni el orden.
        clear_url=link(**dict.fromkeys(params.keys() - {"col", "agrupar", "orden"})),
        sort_urls={
            key: link(orden=f"-{key}" if options.order == key and not options.descending else key)
            for key in ["tarea", *(c.key for c in options.columns if c.sortable)]
        },
        fields=fields,
        field_filters=_field_filters(fields),
        until=UNTIL,
    )


def _field_filters(fields) -> dict:
    """Las opciones de los filtros de lista y de persona, por la clave de cada campo."""
    person_fields = [item.id for item in fields if item.tipo == FieldType.PERSONA]
    people = people_in_fields(person_fields) if person_fields else {}

    return {
        item.clave: [(WITHOUT, "Sin valor")]
        + [
            (str(number), name)
            for number, name in (
                [(option.id, option.nombre) for option in item.opciones]
                if item.tipo == FieldType.LISTA
                else field_people(people.get(item.id, ()), ())
            )
        ]
        for item in fields
        if item.tipo in (FieldType.LISTA, FieldType.PERSONA)
    }


def _view_context(project, filters, kind: ViewKind) -> dict:
    """Lo que comparten las cuatro vistas."""
    labels = active_labels(project)
    params = view_params(project, kind, request.args)
    views = load_menu(
        project, current_actor(), kind=kind, params=params, current_id=int_arg(CURRENT)
    )

    return {
        "filters": filters,
        # Antes de leer las tareas: lo que cambie mientras tanto se avisará.
        "latest_event": latest_event_id(project),
        "params": params,
        "saved_views": views,
        "saved_view_urls": {
            view.id: saved_view_url(project, view) for view in (*views.shared, *views.own)
        },
        # A dónde vuelve cada acción: esta misma vista, con sus filtros.
        "here": request.full_path.rstrip("?"),
        "people": [(NOBODY, "Sin responsable")]
        + sorted(
            (
                (member.usuario_id, full_name(member.usuario))
                for member in project.miembros_vigentes
            ),
            # Uno mismo, primero.
            key=lambda option: (option[0] != current_user.id, option[1].lower()),
        ),
        "states": [(UNFINISHED, "Sin terminar")]
        + [(state.id, state.nombre) for state in active_states(project)],
        # Sin etiquetas en el proyecto, no hay filtro.
        "labels": [(WITHOUT, "Sin etiqueta")] + [(label.id, label.nombre) for label in labels]
        if labels
        else [],
        "due_labels": DUE_LABELS,
        "max_title": MAX_TASK_TITLE_LENGTH,
    }
