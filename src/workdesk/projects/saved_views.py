"""Las vistas guardadas de un proyecto (docs/06, RN-197).

Una vista guarda los parámetros de su dirección: filtros, grupo, orden y columnas. Abrirla es
abrir esa dirección, así que pasa por las mismas comprobaciones que cualquier otra y nunca muestra
algo que la persona no pueda ver. Lo que ya no exista (un estado desactivado) se ignora.

Son una preferencia: no quedan en el historial ni en la auditoría. Nada hace commit.
"""

from dataclasses import dataclass

from flask import url_for
from sqlalchemy import func, or_
from werkzeug.datastructures import MultiDict

from ..cleaning import single_line
from ..extensions import db
from ..models import Proyecto, User, ViewKind, VistaGuardada
from ..models.vista_guardada import MAX_VIEW_NAME_LENGTH
from ..security import can_change_saved_view
from ..tasks.table import DEFAULT_GROUP, UNTIL
from .base import (
    ProjectDataError,
    ProjectRuleError,
    flush_unique,
    lock_project,
    require_editable,
)
from .fields import active_fields

# Cuántas puede tener cada persona en un proyecto y, aparte, cuántas compartidas admite.
MAX_VIEWS = 30
MAX_VALUE_LENGTH = 100
# El parámetro que dice qué vista guardada está abierta.
CURRENT = "vista"

ENDPOINTS = {
    ViewKind.LISTA: "projects.list_page",
    ViewKind.TABLERO: "projects.board_page",
    ViewKind.TABLA: "projects.table_page",
    ViewKind.GANTT: "projects.gantt_page",
}
_COMMON = {"q", "responsable", "fecha", "etiqueta"}
_PARAMETERS = {
    ViewKind.LISTA: _COMMON | {"estado"},
    ViewKind.TABLERO: _COMMON | {"carriles"},
    ViewKind.TABLA: _COMMON | {"estado", "agrupar", "orden", "col"},
    ViewKind.GANTT: _COMMON | {"estado"},
}


def view_params(project: Proyecto, kind: ViewKind, source: MultiDict) -> dict[str, list[str]]:
    """Los parámetros de `source` que esa vista entiende, sin los vacíos. Los demás no llegan ni a
    sus enlaces ni a lo que se guarda."""
    known = set(_PARAMETERS[kind])

    if kind == ViewKind.TABLA:
        for item in active_fields(project):
            known |= {item.clave, item.clave + UNTIL}

    found = {}

    for name in known & source.keys():
        values = [text for text in source.getlist(name) if 0 < len(text) <= MAX_VALUE_LENGTH]

        if values:
            # Sin repetidos y en su orden: solo las columnas pueden ser varias.
            found[name] = list(dict.fromkeys(values)) if name == "col" else values[:1]

    # El formulario de la Tabla siempre lo envía: es lo mismo que no decir nada.
    if found.get("agrupar") == [DEFAULT_GROUP]:
        del found["agrupar"]

    return found


def saved_view_url(project: Proyecto, view: VistaGuardada) -> str:
    # `view_params` otra vez: un campo pudo archivarse después de guardarla.
    params = view_params(project, ViewKind(view.vista), MultiDict(view.parametros))

    return url_for(
        ENDPOINTS[view.vista], public_id=project.public_id, **params, **{CURRENT: view.id}
    )


@dataclass(frozen=True)
class ViewMenu:
    """Lo que muestra el selector de vistas."""

    shared: list[VistaGuardada]
    own: list[VistaGuardada]
    # La que está abierta, si lo que se ve ya no es lo guardado, y si se puede cambiar.
    current: VistaGuardada | None
    changed: bool
    can_change: bool


def load_menu(
    project: Proyecto, user: User, *, kind: ViewKind, params: dict, current_id: int | None
) -> ViewMenu:
    views = db.session.scalars(
        _visible(project, user).order_by(func.lower(VistaGuardada.nombre), VistaGuardada.id)
    ).all()
    current = next((v for v in views if v.id == current_id and v.vista == kind), None)

    return ViewMenu(
        shared=[view for view in views if view.compartida],
        own=[view for view in views if not view.compartida],
        current=current,
        changed=current is not None and current.parametros != params,
        can_change=current is not None and can_change_saved_view(user, current, project),
    )


def _visible(project: Proyecto, user: User):
    return db.select(VistaGuardada).where(
        VistaGuardada.proyecto_id == project.id,
        or_(VistaGuardada.compartida, VistaGuardada.usuario_id == user.id),
    )


def get_saved_view(project: Proyecto, view_id: int, user: User) -> VistaGuardada | None:
    """Una de las que ve esa persona: la propia de otra es como si no existiera."""
    return db.session.scalar(_visible(project, user).where(VistaGuardada.id == view_id))


def save_view(
    project: Proyecto, name: str | None, *, kind: ViewKind, params: dict, shared: bool, actor: User
) -> VistaGuardada:
    name = _clean_name(name)
    _lock(project, shared)
    scope = (
        VistaGuardada.compartida
        if shared
        else (~VistaGuardada.compartida & (VistaGuardada.usuario_id == actor.id))
    )
    count = db.session.scalar(
        db.select(func.count()).where(VistaGuardada.proyecto_id == project.id, scope)
    )

    if count >= MAX_VIEWS:
        raise ProjectRuleError(
            f"El proyecto ya tiene {MAX_VIEWS} vistas compartidas: elimina una para guardar otra."
            if shared
            else f"Ya tienes {MAX_VIEWS} vistas en este proyecto: elimina una para guardar otra."
        )

    view = VistaGuardada(
        proyecto_id=project.id,
        usuario_id=actor.id,
        compartida=shared,
        nombre=name,
        vista=ViewKind(kind).value,
        parametros=params,
    )

    with db.session.begin_nested():
        db.session.add(view)
        _flush_name(view)

    return view


def rename_view(project: Proyecto, view: VistaGuardada, name: str | None) -> None:
    name = _clean_name(name)
    _lock(project, view.compartida)

    with db.session.begin_nested():
        view.nombre = name
        _flush_name(view)


def replace_params(project: Proyecto, view: VistaGuardada, params: dict) -> None:
    _lock(project, view.compartida)
    view.parametros = params


def delete_view(project: Proyecto, view: VistaGuardada) -> None:
    _lock(project, view.compartida)
    db.session.delete(view)


def _lock(project: Proyecto, shared: bool) -> None:
    """Un proyecto terminado o archivado no cambia lo compartido; lo propio de cada persona sí."""
    lock_project(project)

    if shared:
        require_editable(project)


def _clean_name(name: str | None) -> str:
    name = single_line(name)

    if name is None:
        raise ProjectDataError({"nombre": "Escribe un nombre para la vista."})

    if len(name) > MAX_VIEW_NAME_LENGTH:
        raise ProjectDataError({"nombre": f"Máximo {MAX_VIEW_NAME_LENGTH} caracteres."})

    return name


def _flush_name(view: VistaGuardada) -> None:
    owner = "compartida" if view.compartida else "propia"
    whose = "El proyecto ya tiene" if view.compartida else "Ya tienes"
    flush_unique(
        f"uq_vistas_guardadas_{owner}", {"nombre": f"{whose} una vista con ese nombre."}
    )
