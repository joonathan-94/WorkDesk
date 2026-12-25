"""La página «Mis tareas» (docs/11, 41.1 ter). Tiene su propio blueprint porque reúne las de
proyectos y las de tickets."""

from flask import Blueprint, render_template, request, url_for

from ..formatting import local_day
from ..projects.access import require_module_on, staff_only
from ..security import current_actor
from ..sla.periods import current_time
from . import mine

bp = Blueprint("my_tasks", __name__)
bp.before_request(require_module_on)

SHOWN = (mine.PENDING, mine.PROJECTS, mine.TICKETS, mine.DONE)


@bp.get("/my-tasks")
@staff_only
def index():
    user = current_actor()
    shown = request.args.get("ver", "")
    shown = shown if shown in SHOWN else mine.PENDING
    today = local_day(current_time())
    totals = mine.totals(user)

    if shown == mine.DONE:
        tasks, sections = mine.done_tasks(user), []
    else:
        tasks = mine.pending_tasks(user, shown)
        sections = mine.sections(tasks, today)

    count = {mine.PROJECTS: totals.projects, mine.TICKETS: totals.tickets}.get(
        shown, totals.pending
    )

    return render_template(
        "tasks/mine.html",
        shown=shown,
        totals=totals,
        tasks=tasks,
        sections=sections,
        hidden=0 if shown == mine.DONE else count - len(tasks),
        done_shown=mine.DONE_SHOWN,
        finish_states=mine.finish_states(tasks) if sections else {},
        today=today,
        # A dónde vuelven sus acciones, también «Deshacer».
        here=url_for("my_tasks.index", ver=None if shown == mine.PENDING else shown),
    )
