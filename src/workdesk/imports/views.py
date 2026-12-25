"""Las pantallas de una importación: subir el archivo, revisar y confirmar.

Entre revisar y confirmar no se guarda nada en el servidor: el texto del archivo vuelve en el
formulario y **se valida otra vez entero**. Lo que se confirma no depende de que nadie lo haya
tocado ni de que la base siga igual que al revisar.
"""

from collections.abc import Callable

from flask import Response, render_template, request

from ..extensions import db
from ..security import current_actor
from .reader import ImportFileError, ImportSpec, decode, read_rows, template_csv
from .runner import Outcome, record_import, run_rows

# Lo que se dibuja en la vista previa; el resto se resume con su número.
MAX_SHOWN = 100


def import_page(
    spec: ImportSpec,
    *,
    crumbs,
    template_url: str,
    dry_context: Callable,
    real_context: Callable,
    done: Callable[[Outcome, object], Response],
):
    """Las tres pantallas en una sola ruta.

    `dry_context(rows)` y `real_context(rows)` preparan lo que `spec.build` necesita, para la
    vista previa y para la importación. `done(outcome, context)` responde tras importar.
    """
    page = {"spec": spec, "crumbs": crumbs, "template_url": template_url}

    if request.method == "GET":
        return render_template("imports/upload.html", **page)

    confirming = request.form.get("accion") == "confirmar"

    try:
        text = request.form.get("contenido", "") if confirming else _uploaded_text()
        rows = read_rows(spec, text)
    except ImportFileError as error:
        return render_template("imports/upload.html", error=str(error), **page)

    context = (real_context if confirming else dry_context)(rows)
    outcome = run_rows(spec, rows, actor=current_actor(), context=context)

    if confirming and not outcome.problems:
        record_import(spec, outcome, actor=current_actor())
        db.session.commit()

        return done(outcome, context)

    # La vista previa se deshace siempre; una confirmación con problemas (algo cambió desde que
    # se revisó), también.
    db.session.rollback()

    return render_template(
        "imports/review.html",
        content=text,
        total=len(rows),
        problems=outcome.problems[:MAX_SHOWN],
        problem_count=len(outcome.problems),
        preview=outcome.preview[:MAX_SHOWN],
        confirming=confirming,
        **page,
    )


def _uploaded_text() -> str:
    upload = request.files.get("archivo")

    if upload is None or not upload.filename:
        raise ImportFileError("Elige un archivo CSV.")

    return decode(upload.read())


def template_response(spec: ImportSpec) -> Response:
    response = Response(template_csv(spec), mimetype="text/csv; charset=utf-8")
    response.headers["Content-Disposition"] = (
        f'attachment; filename="workdesk-plantilla-{spec.key}.csv"'
    )

    return response
