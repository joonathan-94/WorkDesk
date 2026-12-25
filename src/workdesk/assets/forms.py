from flask_wtf import FlaskForm
from wtforms import HiddenField, StringField, TextAreaField

from ..catalogs.forms import OptionalIntegerField
from .validation import FIELDS, AssetDataError


class AssetForm(FlaskForm):
    """La ficha de un activo.

    Todos los campos son textos y no llevan validadores: las reglas están en
    `assets/validation.py`, que comparte con el importador, y el servicio devuelve cada
    problema con el nombre de su campo (`add_problems`).
    """

    codigo = StringField("Código de inventario")
    tipo = StringField("Tipo")
    estado = StringField("Condición")
    marca = StringField("Marca")
    modelo = StringField("Modelo")
    numero_serie = StringField("Número de serie")
    sistema_operativo = StringField("Sistema operativo")
    procesador = StringField("Procesador")
    memoria = StringField("Memoria")
    direccion_ip = StringField("Dirección IP")
    ubicacion_id = StringField("Ubicación")
    fecha_entrega = StringField("Fecha de entrega")
    vida_util_meses = StringField("Vida útil estimada (meses)")
    fecha_fin_garantia = StringField("Fin de la garantía")
    observaciones = TextAreaField("Observaciones")

    version = OptionalIntegerField("Versión")

    def raw(self) -> dict:
        return {name: self[name].data for name in FIELDS}

    def add_problems(self, error: AssetDataError) -> None:
        for name, message in error.problems.items():
            self[name].errors = [message]


class AssignForm(FlaskForm):
    usuario = OptionalIntegerField("Persona")
    # La asignación que mostraba la pantalla: detecta que otra persona la cambió.
    asignacion = HiddenField()
