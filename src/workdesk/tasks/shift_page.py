"""La vista previa de lo que se mueve con un cambio (docs/06, RN-204; docs/11, 41.1 quater).

La comparten las fechas de una tarea, su formulario completo y sus dependencias. Vuelve a enviar el
mismo formulario a la misma dirección, con lo que la persona aceptó en `CONFIRM`.
"""

from flask import render_template, request, session

from .scheduling import ShiftsToConfirm

CONFIRM = "mover"
# «Seguir editando»: vuelve al formulario con lo que ya se había escrito.
REVISE = "revisar"
SHOWN = 100

# Dónde se guarda el último cambio, para poder deshacerlo. La sesión va firmada: nadie puede
# escribir ahí otra cosa.
UNDO_KEY = "deshacer"


def confirmed() -> str | None:
    return request.form.get(CONFIRM)


def shifts_page(task, asked: ShiftsToConfirm, *, back: str, revise: bool = False):
    return render_template(
        "tasks/shifts.html",
        task=task,
        project=task.proyecto,
        plan=asked.plan,
        changed=asked.changed,
        fields=[
            (name, value)
            for name, value in request.form.items(multi=True)
            if name not in ("csrf_token", CONFIRM)
        ],
        confirm_field=CONFIRM,
        revise_field=REVISE if revise else None,
        shown=SHOWN,
        back=back,
    )


def moved_text(count: int, *, more: bool = True) -> str:
    """Lo que se agrega al aviso de un cambio que movió otras tareas."""
    if not count:
        return ""

    text = " Se movió 1 tarea" if count == 1 else f" Se movieron {count} tareas"

    return f"{text}{' más' if more else ''}."


def remember_undo(task, field: str, before: dict, events: list[int] | None = None) -> None:
    session[UNDO_KEY] = {
        "tarea": task.public_id,
        "version": task.version,
        "campo": field,
        "antes": before,
        "movidas": events,
    }
