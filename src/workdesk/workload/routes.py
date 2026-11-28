"""La pantalla de carga de trabajo (docs/11, UI-006). Solo la ven Técnico, Supervisor y
Administrador: es información de todo el equipo, y la autorización real está aquí, en el
backend (la entrada del menú solo es presentación).

Es una pantalla para *analizar*, no un ranking: cada cifra enlaza con el listado de tickets
que la explica y su valor es el total de ese listado.
"""

from flask import render_template, request, url_for

from ..catalogs.service import list_priorities, list_states
from ..formatting import percent_shares
from ..models.estado import IN_PROGRESS_STATE_CODE, ON_HOLD_STATE_CODE
from ..models.prioridad import CRITICAL_PRIORITY_CODE
from ..query_params import choice_arg
from ..security import (
    RESOLVED_STATE,
    STAFF_ROLES,
    can_manage_assignments,
    current_actor,
    roles_required,
)
from ..sla.periods import STOPPING_STATES, sla_enabled
from ..tickets.queries import list_group_options
from . import bp
from .queries import WorkloadFilters, workload_overview

staff_only = roles_required(*STAFF_ROLES)

MAX_SEARCH_LENGTH = 100

# Orden de la tabla por técnico: (clave de la URL, nombre, función de orden).
SORTS = {
    "activos": "Más tickets activos",
    "criticos": "Más críticos",
    "riesgo": "Más SLA en riesgo",
    "nombre": "Nombre",
}
DEFAULT_SORT = "activos"


@bp.get("")
@staff_only
def workload_page():
    groups = list_group_options()
    priorities = list_priorities("")
    # Solo los estados en los que un ticket cuenta como carga.
    all_states = list_states()
    states = [state for state in all_states if state.codigo not in STOPPING_STATES]

    filters = WorkloadFilters(
        group_id=choice_arg("grupo", groups),
        priority_id=choice_arg("prioridad", priorities),
        state_id=choice_arg("estado", states),
    )
    data = workload_overview(current_actor(), filters)

    # Filtros que solo afectan a la tabla por técnico: los indicadores siguen siendo los
    # del equipo completo.
    technician_id = choice_arg("tecnico", [row.user for row in data.technicians])
    search = request.args.get("q", "").strip()[:MAX_SEARCH_LENGTH]
    sort = request.args.get("orden", DEFAULT_SORT)
    sorts = dict(SORTS)

    if not sla_enabled():
        del sorts["riesgo"]

    sort = sort if sort in sorts else DEFAULT_SORT

    rows = _filter_and_sort(data.technicians, technician_id, search, sort)

    # Los enlaces al listado conservan los filtros de grupo, prioridad y estado: así el
    # total del listado sigue coincidiendo con la cifra.
    carried = {
        "grupo": filters.group_id,
        "prioridad": filters.priority_id,
        "estado": filters.state_id,
    }

    def list_link(**params) -> str:
        merged = {**carried, **params, "vista": "todos"}

        return url_for(
            "tickets.list_tickets_page",
            **{key: value for key, value in merged.items() if value is not None},
        )

    state_ids = {state.codigo: state.id for state in all_states}
    critical = next(
        (p.id for p in priorities if p.codigo == CRITICAL_PRIORITY_CODE), None
    )
    max_active = max((row.active for row in data.technicians), default=0)

    return render_template(
        "workload/index.html",
        data=data,
        rows=rows,
        max_active=max_active,
        distribution=lambda row: distribution_segments(row.by_priority, data.priorities),
        list_link=list_link,
        critical_id=critical,
        in_progress_id=state_ids.get(IN_PROGRESS_STATE_CODE),
        on_hold_id=state_ids.get(ON_HOLD_STATE_CODE),
        resolved_id=state_ids.get(RESOLVED_STATE),
        can_reassign=can_manage_assignments(current_actor()),
        groups=groups,
        priorities=priorities,
        states=states,
        technician_options=[row.user for row in data.technicians],
        selected={
            "grupo": filters.group_id,
            "prioridad": filters.priority_id,
            "estado": filters.state_id,
            "tecnico": technician_id,
            "q": search,
            "orden": sort,
        },
        sorts=sorts,
        filtered=any((filters.group_id, filters.priority_id, filters.state_id, technician_id, search)),
    )


def distribution_segments(by_priority: dict[int, int], priorities) -> list:
    """Los segmentos de la barra de un técnico, de la prioridad más alta a la más baja:
    (prioridad, tickets, ancho en porcentaje). Los anchos suman 100 (`percent_shares`)."""
    present = [(priority, by_priority[priority.id]) for priority in reversed(priorities) if by_priority.get(priority.id)]
    shares = percent_shares([count for _, count in present])

    return [(priority, count, share) for (priority, count), share in zip(present, shares, strict=True)]


def _filter_and_sort(rows, technician_id, search, sort):
    if technician_id is not None:
        rows = [row for row in rows if row.user.id == technician_id]

    if search:
        needle = search.casefold()
        rows = [
            row
            for row in rows
            if needle
            in f"{row.user.nombre} {row.user.apellido} {row.user.username}".casefold()
        ]

    keys = {
        "activos": lambda row: (-row.active, row.user.apellido.casefold()),
        "criticos": lambda row: (-row.critical, -row.active, row.user.apellido.casefold()),
        "riesgo": lambda row: (-row.at_risk, -row.active, row.user.apellido.casefold()),
        "nombre": lambda row: (
            row.user.apellido.casefold(),
            row.user.nombre.casefold(),
        ),
    }

    return sorted(rows, key=keys[sort])
