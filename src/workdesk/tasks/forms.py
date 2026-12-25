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


class NumberForm(FlaskForm):
    valor = OptionalIntegerField("Valor")


class TextForm(FlaskForm):
    texto = StringField("Texto")
