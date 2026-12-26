"""Las menciones de un comentario: `@usuario` (docs/06, RN-197)."""

import re
from collections.abc import Iterable

from markupsafe import Markup, escape

from ..extensions import db
from ..models import Mencion, User
from ..security import can_view_project

# Un correo («ana@empresa.cl») no es una mención: antes de la @ no puede haber una letra, un
# número ni un punto.
_MENTION = re.compile(r"(?<![\w.@-])@([a-z0-9][a-z0-9._-]*)", re.IGNORECASE)


def _candidates(text: str) -> set[str]:
    """Los nombres escritos tras una @. Un punto o un guion al final suele ser de la frase
    («avísale a @ana.rojas.»), así que se prueba también sin él."""
    found = set()

    for match in _MENTION.finditer(text):
        name = match.group(1).lower()
        found |= {name, name.rstrip("._-")}

    return found


def mentioned_people(text: str, project) -> list[User]:
    """Las personas que nombra el texto y pueden ver el proyecto."""
    names = _candidates(text)

    if not names:
        return []

    people = db.session.scalars(
        db.select(User).where(User.username.in_(names), User.activo.is_(True)).order_by(User.id)
    )

    return [user for user in people if can_view_project(user, project)]


def save_mentions(comment, people: list[User]) -> list[User]:
    """Deja anotadas las menciones del comentario y devuelve las personas que se suman: a las
    que ya estaban no se les avisa otra vez."""
    known = set(
        db.session.scalars(
            db.select(Mencion.usuario_id).where(Mencion.comentario_id == comment.id)
        )
    )
    added = [user for user in people if user.id not in known]
    db.session.add_all(Mencion(comentario_id=comment.id, usuario_id=user.id) for user in added)
    db.session.flush()

    return added


def mentioned_names(comment_ids: Iterable[int]) -> dict[int, set[str]]:
    """Los nombres de usuario mencionados en cada comentario."""
    names: dict[int, set[str]] = {}
    comment_ids = list(comment_ids)

    if not comment_ids:
        return names

    rows = db.session.execute(
        db.select(Mencion.comentario_id, User.username)
        .join(User, User.id == Mencion.usuario_id)
        .where(Mencion.comentario_id.in_(comment_ids))
    )

    for comment_id, username in rows:
        names.setdefault(comment_id, set()).add(username)

    return names


def highlight(text: str, names: set[str]) -> Markup:
    """El texto escapado, con las menciones reales marcadas. Lo que no es una persona se queda
    como se escribió."""
    parts = []
    position = 0

    for match in _MENTION.finditer(text):
        name = match.group(1)

        if name.lower() not in names:
            name = name.rstrip("._-")

        if name.lower() not in names:
            continue

        parts.append(escape(text[position : match.start()]))
        parts.append(Markup('<span class="mention">@{}</span>').format(name))
        position = match.start() + 1 + len(name)

    parts.append(escape(text[position:]))

    return Markup("").join(parts)
