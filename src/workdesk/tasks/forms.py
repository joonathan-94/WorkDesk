from flask_wtf import FlaskForm
from wtforms import BooleanField, StringField, TextAreaField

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
    fecha_fija = BooleanField("Fecha fija")
    estimacion = StringField("Estimación")
    responsables = IdListField("Responsables")
    etiquetas = IdListField("Etiquetas")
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
    fecha_fija = BooleanField("Fecha fija")
    responsables = IdListField("Responsables")
    etiquetas = IdListField("Etiquetas")
    tipo_id = StringField("Tipo")
    estimacion = StringField("Estimación")

    version = OptionalIntegerField("Versión")


class BulkForm(FieldForm):
    """El valor nuevo de varias tareas (`bulk.py`)."""

    modo = StringField("Qué hacer con lo que ya tienen")


class CustomValueField(StringField):
    """El valor de un campo personalizado. Si el formulario no lo trae, está vacío: así llega una
    casilla sin marcar."""

    def process_formdata(self, valuelist):
        self.data = valuelist[0] if valuelist else ""


def with_custom_fields(form_class: type[RuledForm], fields) -> type[RuledForm]:
    """`form_class` con un campo más por cada campo personalizado de `fields`."""
    return type(
        form_class.__name__,
        (form_class,),
        {field.clave: CustomValueField(field.nombre) for field in fields},
    )


class AssetTasksForm(RuledForm):
    """Una tarea por cada equipo elegido. Con `todos`, los que muestra la lista."""

    titulo = StringField("Qué hay que hacer")
    equipos = IdListField("Equipos")
    mostrados = IdListField("Equipos de la lista")
    todos = StringField("Todos los de la lista")
    fecha_fin = StringField("Término previsto")
    responsables = IdListField("Responsables")


class DependencyForm(FlaskForm):
    """Las reglas están en `dependency_changes.py`."""

    tipo = StringField("Cómo se relacionan")
    otra = StringField("Otra tarea")
    dias = StringField("Días de espera")


class TextForm(FlaskForm):
    texto = StringField("Texto")
