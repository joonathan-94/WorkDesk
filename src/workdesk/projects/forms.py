from flask_wtf import FlaskForm
from wtforms import BooleanField, HiddenField, StringField, TextAreaField
from wtforms.validators import Length, Optional

from ..catalogs.forms import OptionalIntegerField
from ..cleaning import MAX_REASON_LENGTH, parse_int, strip_text
from .base import ProjectDataError
from .validation import FIELDS


class RuledForm(FlaskForm):
    """Un formulario sin validadores propios: las reglas están en el servicio, que devuelve
    cada problema con el nombre de su campo."""

    def add_problems(self, error: ProjectDataError) -> None:
        for name, message in error.problems.items():
            self[name].errors = [message]


class IdListField(StringField):
    """Varias casillas con el mismo nombre: los ids marcados."""

    def _value(self):
        return ""

    def process_data(self, value):
        self.data = list(value or [])

    def process_formdata(self, valuelist):
        self.data = [number for number in map(parse_int, valuelist) if number]


class ProjectForm(RuledForm):
    nombre = StringField("Nombre")
    objetivo = TextAreaField("Objetivo")
    tipo_id = StringField("Tipo")
    metodologia = StringField("Forma de trabajo")
    prioridad_id = StringField("Prioridad")
    visibilidad = StringField("Quién lo ve")
    grupo_id = StringField("Grupo")
    fecha_inicio = StringField("Inicio previsto")
    fecha_fin = StringField("Término previsto")
    # Solo al crear: después, las personas se administran en «Configuración».
    miembros = IdListField("Personas")

    version = OptionalIntegerField("Versión")

    def raw(self) -> dict:
        return {name: self[name].data for name in FIELDS}


class StateForm(RuledForm):
    nombre = StringField("Nombre")
    categoria = StringField("Categoría")
    tono = StringField("Tono")
    limite_en_curso = OptionalIntegerField("Límite de tareas en curso")

    def raw(self) -> dict:
        return {name: self[name].data for name in ("nombre", "categoria", "tono", "limite_en_curso")}


class LabelForm(RuledForm):
    nombre = StringField("Nombre")
    tono = StringField("Tono")

    def raw(self) -> dict:
        return {"nombre": self.nombre.data, "tono": self.tono.data}


class CustomFieldForm(RuledForm):
    """Un campo personalizado. Las opciones que ya tiene llegan aparte, una por casilla de texto
    (`opcion-<id>`)."""

    nombre = StringField("Nombre")
    tipo = StringField("Tipo")
    nuevas = TextAreaField("Opciones")


class SavedViewForm(RuledForm):
    nombre = StringField("Nombre")
    compartida = BooleanField("Compartirla con el proyecto")


class MemberForm(FlaskForm):
    usuario = OptionalIntegerField("Persona")
    papel = StringField("Papel")


class ActionForm(FlaskForm):
    """Confirmación de una acción. Si el motivo es obligatorio lo decide el servicio; `destino`
    es a quién o a dónde pasan las tareas, cuando la acción lo pide."""

    motivo = StringField(
        "Motivo",
        filters=[strip_text],
        validators=[
            Optional(),
            Length(max=MAX_REASON_LENGTH, message=f"Máximo {MAX_REASON_LENGTH} caracteres."),
        ],
    )
    destino = OptionalIntegerField("Destino")


class RowForm(FlaskForm):
    """Un botón sin más datos que el token CSRF y, a veces, hacia dónde."""

    valor = HiddenField()
