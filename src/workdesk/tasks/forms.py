from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField

from ..catalogs.forms import OptionalIntegerField
from ..cleaning import normalize_newlines
from ..projects.forms import IdListField, RuledForm
from .validation import FIELDS


class TaskForm(RuledForm):
    titulo = StringField("Título")
    descripcion = TextAreaField("Descripción")
    tipo_id = StringField("Tipo")
    prioridad_id = StringField("Prioridad")
    fecha_inicio = StringField("Inicio previsto")
    fecha_fin = StringField("Término previsto")
    estimacion = StringField("Estimación")
    responsables = IdListField("Responsables")
    # Solo al crear: después, el estado se cambia en la página de la tarea.
    estado = OptionalIntegerField("Estado")

    version = OptionalIntegerField("Versión")

    def raw(self) -> dict:
        return {name: self[name].data for name in FIELDS}


class TaskCommentForm(FlaskForm):
    # Los saltos de línea del navegador (CRLF) contarían doble en el contador del campo.
    contenido = TextAreaField("Comentario", filters=[normalize_newlines])


class FieldForm(RuledForm):
    """Un solo dato de la tarea (`changes.py`): se usa el campo que corresponde."""

    valor = OptionalIntegerField("Valor")
    titulo = StringField("Título")
    prioridad_id = StringField("Prioridad")
    fecha_inicio = StringField("Inicio previsto")
    fecha_fin = StringField("Término previsto")
    responsables = IdListField("Responsables")

    version = OptionalIntegerField("Versión")


class AssetTasksForm(RuledForm):
    """Una tarea por cada equipo elegido. Con `todos`, los que muestra la lista."""

    titulo = StringField("Qué hay que hacer")
    equipos = IdListField("Equipos")
    mostrados = IdListField("Equipos de la lista")
    todos = StringField("Todos los de la lista")
    fecha_fin = StringField("Término previsto")
    responsables = IdListField("Responsables")


class TextForm(FlaskForm):
    texto = StringField("Texto")
