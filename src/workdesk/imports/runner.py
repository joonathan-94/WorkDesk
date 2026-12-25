"""Ejecuta una importación: todas las filas o ninguna.

La vista previa y la importación son **el mismo código**: la vista previa crea todo de verdad
dentro de una transacción y la deshace. Así no hay una segunda versión de las reglas que pueda
decir otra cosa, y lo que se revisa es lo que pasará.
"""

from collections.abc import Sequence
from dataclasses import dataclass, field

from ..audit import AuditAction, record_admin_event
from ..extensions import db
from .reader import ImportSpec, Row


class RowProblem(ValueError):
    """Una fila no vale: `problems` dice qué dato y por qué (la clave «» es la fila entera)."""

    def __init__(self, problems: dict[str, str]) -> None:
        self.problems = problems

        super().__init__(" ".join(problems.values()))


@dataclass(frozen=True)
class Problem:
    row: int
    column: str
    message: str


@dataclass
class Outcome:
    created: list = field(default_factory=list)
    preview: list[tuple[int, list[str]]] = field(default_factory=list)
    problems: list[Problem] = field(default_factory=list)


def run_rows(spec: ImportSpec, rows: Sequence[Row], *, actor, context) -> Outcome:
    """Crea lo que describe cada fila y junta todos los problemas, sin detenerse en el primero.

    `spec.build(row, actor, context)` devuelve lo creado y sus celdas para la vista previa, o
    lanza `RowProblem`. No hace commit: con algún problema, quien llama debe deshacerlo todo.
    """
    outcome = Outcome()
    seen: dict[tuple[str, str], int] = {}

    for row in rows:
        try:
            _check_repeated(spec, row, seen)

            # Una fila que falla a medias no estorba a las siguientes.
            with db.session.begin_nested():
                created, cells = spec.build(row, actor, context)
                db.session.flush()
        except RowProblem as error:
            outcome.problems += [
                Problem(row.number, spec.header_of(name), message)
                for name, message in error.problems.items()
            ]
        else:
            outcome.created.append(created)
            outcome.preview.append((row.number, cells))

    return outcome


def _check_repeated(spec: ImportSpec, row: Row, seen: dict) -> None:
    problems = {}

    for name in spec.unique_fields:
        value = " ".join(row.values.get(name, "").split()).lower()

        if not value:
            continue

        first = seen.setdefault((name, value), row.number)

        if first != row.number:
            problems[name] = f"Está repetido en este archivo (fila {first})."

    if problems:
        raise RowProblem(problems)


def record_import(spec: ImportSpec, outcome: Outcome, *, actor) -> None:
    """Una entrada por la importación; cada fila ya dejó la suya, como un alta a mano."""
    total = len(outcome.created)
    record_admin_event(
        AuditAction.IMPORTACION_REALIZADA,
        actor=actor,
        entity_type="importacion",
        detail=f"{spec.label} ({total} {'fila' if total == 1 else 'filas'})",
        new_value={"importacion": spec.key, "filas": total},
    )
