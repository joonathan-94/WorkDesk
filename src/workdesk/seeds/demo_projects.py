"""Carga de los proyectos de demostración (solo desarrollo).

Usa los servicios reales, así que cada tarea, comentario y cambio pasa por las mismas reglas que en
la aplicación. La historia se cuenta **en el orden en que ocurrió**: se reúnen los hechos de un
proyecto, se ordenan por su día y se ejecutan uno a uno (una tarea madre no puede terminar antes que
las suyas). Como los servicios anotan la hora actual, cada hecho se fecha en cuanto ocurre.

Un proyecto se reconoce por su nombre: volver a ejecutarla no duplica ni toca lo que ya existe. Solo
completa lo que se pudo cargar después: los vínculos con los tickets y los equipos de demostración y
las dependencias entre las tareas.
"""

from collections import defaultdict
from collections.abc import Callable, Iterator
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta

from sqlalchemy import delete, func, update
from werkzeug.datastructures import MultiDict

from ..extensions import db
from ..formatting import local_day, start_of_local_day
from ..models import (
    Activo,
    Comment,
    Grupo,
    Notificacion,
    Prioridad,
    ProjectHistory,
    ProjectRole,
    ProjectVisibility,
    Proyecto,
    ProyectoMiembro,
    Tarea,
    TareaActivo,
    TareaDependencia,
    TareaResponsable,
    TareaTicket,
    Ticket,
    TicketHistory,
    TipoProyecto,
    TipoTarea,
    User,
    ViewKind,
    VistaGuardada,
)
from ..projects.base import ProjectDataError, ProjectRuleError
from ..projects.fields import active_fields, add_field
from ..projects.labels import active_labels, add_label
from ..projects.members import add_member
from ..projects.saved_views import save_view, view_params
from ..projects.service import ACTIONS, create_project, set_favorite
from ..projects.service import change_state as change_project_state
from ..projects.states import active_states
from ..security import CLOSED_STATE, RESOLVED_STATE
from ..sla.periods import current_time
from ..sla.work_calendar import resolve_work_calendar
from ..tasks import service
from ..tasks.comments import add_comment
from ..tasks.dependency_changes import add_dependency
from ..tasks.links import link_asset, link_ticket
from ..tickets.service import TicketRuleError
from ..tickets.tasks import add_task, set_done
from .demo_projects_data import (
    DEMO_PROJECTS,
    DEMO_TICKET_TASKS,
    DONE,
    DemoProject,
    DemoTask,
)
from .demo_tickets.loader import find_demo_tickets

# La jornada en la que se reparten los hechos de un mismo día.
DAY_START = timedelta(hours=9)
DAY_LENGTH = timedelta(hours=8)

# Cuándo quedó cada fila. Todas nacen con la hora en que empezó la transacción (`now()`).
_STAMPED = (
    Proyecto.fecha_creacion,
    ProyectoMiembro.fecha_inicio,
    ProjectHistory.fecha_hora,
    VistaGuardada.fecha_creacion,
    Tarea.fecha_creacion,
    TareaResponsable.fecha_asignacion,
    Comment.fecha_creacion,
    TareaTicket.fecha_vinculo,
    TareaActivo.fecha_vinculo,
    TareaDependencia.fecha_inicio,
    TicketHistory.fecha_hora,
)


class DemoProjectsError(RuntimeError):
    """No se pudo cargar la demostración; el mensaje dice por qué."""


@dataclass
class DemoProjectsResult:
    created: int = 0
    skipped: int = 0
    tasks: int = 0
    ticket_tasks: int = 0
    linked: int = 0
    dependencies: int = 0
    warnings: list[str] = field(default_factory=list)


def seed_demo_projects(now: datetime | None = None) -> DemoProjectsResult:
    """Crea los proyectos que falten, en una sola transacción. `now` lo fijan las pruebas."""
    result = DemoProjectsResult()
    now = now or current_time()

    try:
        base = _Base(_users(), _Days(local_day(now)))
        existing = set(db.session.scalars(db.select(Proyecto.nombre)))

        for item in DEMO_PROJECTS:
            if item.name in existing:
                result.skipped += 1
                continue

            result.tasks += _Story(item, base).tell()
            result.created += 1

        stored = _stored_tasks()
        result.linked = _link(base.users, now, result, stored)
        result.dependencies = _add_dependencies(base.users, stored)
        result.ticket_tasks = _add_ticket_tasks(base, now)
        db.session.commit()
    except (ProjectDataError, ProjectRuleError, TicketRuleError) as error:
        db.session.rollback()
        raise DemoProjectsError(f"No se cargó ningún proyecto. {error}") from error
    except Exception:
        db.session.rollback()
        raise

    return result


# --- Lo que hace falta antes ------------------------------------------------------------------


def _users() -> dict[str, User]:
    wanted = {person for item in DEMO_PROJECTS for person in (item.lead, *item.leads, *item.members)}
    found = {
        user.username: user
        for user in db.session.scalars(db.select(User).where(User.username.in_(wanted)))
        if user.activo
    }

    if missing := sorted(wanted - set(found)):
        raise DemoProjectsError(
            f"Faltan usuarios de demostración activos ({', '.join(missing)}): "
            "ejecuta antes seed-demo."
        )

    return found


class _Days:
    """Los días hábiles alrededor de hoy, según el calendario laboral de la organización."""

    def __init__(self, today: date) -> None:
        self._clock = resolve_work_calendar().clock
        self._first = self._clock.next_workday(today)

    def __getitem__(self, offset: int) -> date:
        """0 es hoy (o el próximo día hábil), -1 el anterior y 1 el siguiente."""
        day = self._first
        move, step = self._clock.next_workday, timedelta(days=1)

        if offset < 0:
            move, step = self._clock.previous_workday, -step

        for _ in range(abs(offset)):
            day = move(day + step)

        return day

    def text(self, offset: int | None) -> str | None:
        """Como llega de un formulario."""
        return None if offset is None else self[offset].isoformat()


class _Base:
    """Lo común a todos los proyectos."""

    def __init__(self, users: dict[str, User], days: _Days) -> None:
        self.users = users
        self.days = days
        self.project_types = _ids(TipoProyecto.codigo, TipoProyecto.id)
        self.task_types = _ids(TipoTarea.codigo, TipoTarea.id)
        self.priorities = _ids(Prioridad.codigo, Prioridad.id)
        self.groups = _ids(Grupo.nombre, Grupo.id)

        if missing := sorted({item.group for item in DEMO_PROJECTS if item.group} - set(self.groups)):
            raise DemoProjectsError(
                f"Faltan grupos de demostración ({', '.join(missing)}): ejecuta antes seed-demo."
            )


def _ids(name, row_id) -> dict[str, str]:
    """El número de cada uno por su nombre, en texto: como llega de un formulario."""
    return {key: str(value) for key, value in db.session.execute(db.select(name, row_id))}


# --- Las fechas -------------------------------------------------------------------------------


def _stamp(moment: datetime) -> None:
    """Pasa a `moment` lo que esta transacción acaba de escribir: es lo único que todavía lleva la
    hora exacta en que empezó."""
    db.session.flush()

    for column in _STAMPED:
        _write(column.class_, column == func.now(), {column.key: moment})


def _write(model, condition, values: dict) -> None:
    db.session.execute(
        update(model)
        .where(condition)
        .values(values)
        .execution_options(synchronize_session=False)
    )


# --- Un proyecto con su historia --------------------------------------------------------------


@dataclass(frozen=True)
class _Fact:
    """Algo que ocurrió un día. `order` decide entre los de un mismo día."""

    day: int
    order: int
    run: Callable[[], None]
    task: DemoTask | None = None


class _Story:
    """Crea un proyecto y repite, en orden, lo que pasó con él."""

    def __init__(self, item: DemoProject, base: _Base) -> None:
        self.item = item
        self.base = base
        self.users = base.users
        self.lead = base.users[item.lead]
        self.project: Proyecto | None = None
        self.tasks: dict[DemoTask | int, Tarea] = {}

    def tell(self) -> int:
        """Cuántas tareas creó."""
        by_day = defaultdict(list)

        for fact in sorted(self._facts(), key=lambda fact: (fact.day, fact.order)):
            by_day[fact.day].append(fact)

        for day, facts in by_day.items():
            opening = start_of_local_day(self.base.days[day]) + DAY_START

            for number, fact in enumerate(facts):
                fact.run()
                moment = opening + DAY_LENGTH * number / len(facts)
                _stamp(moment)
                self._stamp_change(fact, moment)

        new_ids = [task.id for task in self.tasks.values()]
        # Son avisos de una historia que ya pasó.
        db.session.execute(delete(Notificacion).where(Notificacion.tarea_id.in_(new_ids)))
        db.session.expire_all()

        return len(new_ids)

    def _stamp_change(self, fact: _Fact, moment: datetime) -> None:
        """La última modificación: la escribe la aplicación, no `now()`."""
        changed = self.project if fact.task is None else self.tasks[id(fact.task)]
        model = type(changed)
        _write(
            model,
            (model.id == changed.id) & model.fecha_modificacion.is_not(None),
            {"fecha_modificacion": moment},
        )

    # --- Los hechos ---

    def _facts(self) -> Iterator[_Fact]:
        item = self.item
        yield _Fact(item.created, 0, self._create_project)
        yield _Fact(item.start, 2, self._start_project)

        for task in item.tasks:
            yield from self._task_facts(task, None, item.created + 1)

    def _task_facts(self, task: DemoTask, parent: DemoTask | None, created: int) -> Iterator[_Fact]:
        created = created if task.created is None else task.created
        level = 0 if parent is None else 1
        yield _Fact(created, 1, lambda: self._create_task(task, parent), task)

        for day, state in task.moves:
            # Las subtareas terminan antes que la suya, y todo lo demás ocurre antes de terminar.
            order = 9 - level if state == DONE else 3
            yield _Fact(day, order, lambda d=day, s=state: self._move(task, d, s), task)

        if task.progress is not None:
            day, percent = task.progress
            yield _Fact(day, 4, lambda: self._progress(task, percent), task)

        if task.blocked is not None:
            day, reason = task.blocked
            yield _Fact(day, 5, lambda: self._block(task, reason), task)

        for day, author, text in task.comments:
            yield _Fact(
                day, 6, lambda a=author, t=text: self._comment(task, a, t), task
            )

        for child in task.children:
            yield from self._task_facts(child, task, created)

    def _create_project(self) -> None:
        item, base = self.item, self.base
        self.project = project = create_project(
            {
                "nombre": item.name,
                "objetivo": item.goal,
                "metodologia": item.method,
                "tipo_id": base.project_types.get(item.kind),
                "prioridad_id": base.priorities.get(item.priority),
                "visibilidad": (
                    ProjectVisibility.DE_EQUIPO if item.group else ProjectVisibility.PRIVADO
                ).value,
                "grupo_id": base.groups.get(item.group),
                "fecha_inicio": base.days.text(item.start),
                "fecha_fin": base.days.text(item.end),
            },
            actor=self.lead,
            member_ids=[self.users[name].id for name in item.members],
        )

        for name in item.leads:
            add_member(
                project, self.users[name].id, ProjectRole.RESPONSABLE.value, actor=self.lead
            )

        for name, tone in item.labels:
            add_label(project, {"nombre": name, "tono": tone}, actor=self.lead)

        for name, kind, options in item.fields:
            add_field(project, name, kind, options, actor=self.lead)

        for name in item.favorite_of:
            set_favorite(project, True, user=self.users[name])

        db.session.flush()
        db.session.expire(project)
        self.labels = {label.nombre: label.id for label in active_labels(project)}
        self.fields = {campo.nombre: campo for campo in active_fields(project)}
        self.states = {state.nombre: state.id for state in active_states(project)}

        for view in item.views:
            self._save_view(view)

    def _save_view(self, view) -> None:
        kind = ViewKind(view.kind)
        chosen = MultiDict(
            [
                (name, self._reference(text))
                for name, texts in view.params.items()
                for text in texts
            ]
        )
        save_view(
            self.project,
            view.name,
            kind=kind,
            params=view_params(self.project, kind, chosen),
            shared=True,
            actor=self.lead,
        )

    def _reference(self, text: str) -> str:
        """«campo:Sede» es la clave de ese campo y «etiqueta:Compras», el número de esa etiqueta."""
        what, _, name = text.partition(":")

        if what == "campo":
            return self.fields[name].clave

        return str(self.labels[name]) if what == "etiqueta" else text

    def _start_project(self) -> None:
        change_project_state(self.project, ACTIONS["start"], actor=self.lead)
        db.session.flush()
        _write(
            Proyecto,
            Proyecto.id == self.project.id,
            {"fecha_inicio_real": self.base.days[self.item.start]},
        )

    def _create_task(self, item: DemoTask, parent: DemoTask | None) -> None:
        base = self.base
        task = service.create_task(
            self.project,
            {
                "titulo": item.title,
                "descripcion": item.description,
                "tipo_id": base.task_types.get(item.kind),
                "prioridad_id": base.priorities.get(item.priority),
                "fecha_inicio": base.days.text(item.start),
                "fecha_fin": base.days.text(item.end),
                "fecha_fija": item.fixed,
                "estimacion": item.hours,
            },
            actor=self.lead,
            assignee_ids=[self.users[name].id for name in item.who],
            state_id=None if item.state is None else self.states[item.state],
            parent=None if parent is None else self.tasks[id(parent)],
            label_ids=[self.labels[name] for name in item.labels],
            custom={
                self.fields[name].clave: self._field_text(self.fields[name], value)
                for name, value in item.values.items()
            },
            notify=False,
        )
        self.tasks[id(item)] = task

        for text, done in item.steps:
            step = service.add_step(task, text, actor=self.lead)

            if done:
                service.set_step(task, step.id, True, actor=self._worker(item))

    def _field_text(self, campo, value: str | int) -> str:
        """El texto que llegaría del formulario para ese campo."""
        if campo.tipo == "FECHA":
            return self.base.days.text(value)

        if campo.tipo == "PERSONA":
            return str(self.users[value].id)

        if campo.tipo == "LISTA":
            return next(str(option.id) for option in campo.opciones_vigentes if option.nombre == value)

        return value

    def _worker(self, item: DemoTask) -> User:
        """Quien mueve la tarea: su primer responsable o, si no tiene, quien lleva el proyecto."""
        return self.users[item.who[0]] if item.who else self.lead

    def _move(self, item: DemoTask, day: int, state: str) -> None:
        task = self.tasks[id(item)]
        first = task.fecha_inicio_real is None
        service.change_state(task, self.states[state], actor=self._worker(item), notify=False)
        db.session.flush()
        real = {}

        if first and task.fecha_inicio_real is not None:
            real["fecha_inicio_real"] = self.base.days[day]

        if task.fecha_fin_real is not None:
            real["fecha_fin_real"] = self.base.days[day]

        if real:
            _write(Tarea, Tarea.id == task.id, real)

    def _progress(self, item: DemoTask, percent: int) -> None:
        service.set_progress(self.tasks[id(item)], percent, actor=self._worker(item))

    def _block(self, item: DemoTask, reason: str) -> None:
        service.block_task(self.tasks[id(item)], reason, actor=self._worker(item))

    def _comment(self, item: DemoTask, author: str, text: str) -> None:
        add_comment(self.tasks[id(item)], text, actor=self.users[author])


# --- Los tickets y los equipos ----------------------------------------------------------------


def _all_tasks(tasks: tuple[DemoTask, ...]) -> Iterator[DemoTask]:
    for task in tasks:
        yield task
        yield from _all_tasks(task.children)


def _stored_tasks() -> dict[tuple[str, str], Tarea]:
    """Las tareas de los proyectos de demostración, por su proyecto y su título."""
    return {
        (task.proyecto.nombre, task.titulo): task
        for task in db.session.scalars(
            db.select(Tarea)
            .join(Tarea.proyecto)
            .where(Proyecto.nombre.in_([item.name for item in DEMO_PROJECTS]))
        )
    }


def _add_dependencies(users: dict[str, User], stored: dict[tuple[str, str], Tarea]) -> int:
    """Une las tareas; devuelve cuántas dependencias nuevas hizo. Una que alguien quitó no vuelve."""
    existing = _pairs(TareaDependencia.sucesora_id, TareaDependencia.predecesora_id)
    added = 0

    for item in DEMO_PROJECTS:
        for demo_task in _all_tasks(item.tasks):
            task = stored.get((item.name, demo_task.title))

            for title, kind, days in demo_task.waits:
                other = stored.get((item.name, title))

                # Alguien pudo renombrar la tarea, o terminar o archivar el proyecto.
                if task is None or other is None or task.proyecto.solo_lectura:
                    continue

                if (task.id, other.id) in existing:
                    continue

                try:
                    add_dependency(task, other, kind, str(days), actor=users[item.lead])
                except ProjectRuleError:
                    # O cancelarla, o unirla de otra forma: la demostración no lo discute.
                    continue

                _stamp(max(task.fecha_creacion, other.fecha_creacion))
                added += 1

    return added


def _link(
    users: dict[str, User],
    now: datetime,
    result: DemoProjectsResult,
    stored: dict[tuple[str, str], Tarea],
) -> int:
    """Vincula cada tarea con sus tickets y equipos; devuelve cuántos vínculos nuevos hizo. Uno que
    alguien quitó no vuelve."""
    wanted = [(item, task) for item in DEMO_PROJECTS for task in _all_tasks(item.tasks)]
    tickets = find_demo_tickets([key for _, task in wanted for key in task.tickets])
    codes = [code for _, task in wanted for code in task.assets]
    assets = {
        asset.codigo: asset
        for asset in db.session.scalars(
            db.select(Activo).where(Activo.codigo.in_(codes), Activo.activo.is_(True))
        )
    }
    with_ticket = _pairs(TareaTicket.tarea_id, TareaTicket.ticket_id)
    with_asset = _pairs(TareaActivo.tarea_id, TareaActivo.activo_id)
    linked = 0

    if not tickets:
        result.warnings.append(
            "No están los tickets de demostración: las tareas quedan sin sus vínculos con ellos. "
            "Los carga seed-demo-tickets."
        )

    if not assets:
        result.warnings.append(
            "No están los equipos de demostración: las tareas quedan sin sus vínculos con ellos. "
            "Los carga seed-demo-assets."
        )

    for item, demo_task in wanted:
        task = stored.get((item.name, demo_task.title))

        # Alguien pudo renombrar la tarea, o terminar o archivar el proyecto.
        if task is None or task.proyecto.solo_lectura:
            continue

        actor, created = users[item.lead], task.fecha_creacion

        for ticket in filter(None, map(tickets.get, demo_task.tickets)):
            if (task.id, ticket.id) not in with_ticket:
                opened = ticket.fecha_creacion + timedelta(hours=1)
                link_ticket(task, ticket, actor=actor)
                _stamp(min(max(created, opened), now))
                linked += 1

        for asset in filter(None, map(assets.get, demo_task.assets)):
            if (task.id, asset.id) not in with_asset:
                link_asset(task, asset.id, actor=actor)
                _stamp(created)
                linked += 1

    return linked


def _pairs(*columns) -> set[tuple[int, int]]:
    return {tuple(row) for row in db.session.execute(db.select(*columns))}


def _add_ticket_tasks(base: _Base, now: datetime) -> int:
    """Las tareas internas de algunos tickets que siguen en curso."""
    tickets = find_demo_tickets([item.ticket for item in DEMO_TICKET_TASKS])
    existing = _pairs(Tarea.ticket_id, Tarea.titulo)
    new_ids = []

    for item in DEMO_TICKET_TASKS:
        ticket: Ticket | None = tickets.get(item.ticket)

        if (
            ticket is None
            or (ticket.id, item.title) in existing
            or ticket.estado.codigo in (RESOLVED_STATE, CLOSED_STATE)
        ):
            continue

        worker = base.users[item.who]
        opened = ticket.fecha_creacion
        task = add_task(
            ticket,
            {"titulo": item.title, "fecha_fin": base.days.text(item.due)},
            assignee_id=worker.id,
            actor=worker,
        )
        _stamp(min(opened + timedelta(hours=3), now))

        if item.done:
            finished = min(opened + timedelta(days=1), now)
            set_done(ticket, task.public_id, True, actor=worker)
            _stamp(finished)
            _write(
                Tarea,
                Tarea.id == task.id,
                {"fecha_fin_real": local_day(finished), "fecha_modificacion": finished},
            )

        new_ids.append(task.id)

    db.session.execute(delete(Notificacion).where(Notificacion.tarea_id.in_(new_ids)))
    db.session.expire_all()

    return len(new_ids)
