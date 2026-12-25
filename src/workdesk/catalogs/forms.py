from flask_wtf import FlaskForm
from wtforms import BooleanField, IntegerField, StringField, TextAreaField
from wtforms.validators import (
    DataRequired,
    Length,
    Optional,
    ValidationError,
)

from ..cleaning import INTEGER_MAX, is_integer_text, parse_int, strip_text
from ..models.tipo_tarea import DEFAULT_TASK_ICON, TASK_ICONS
from ..models.tone import STATE_TONES, Tone
from ..models.ubicacion import LocationType

MAX_NAME_LENGTH = 100
MAX_DESCRIPTION_LENGTH = 500
MAX_ORDER = 9999

# Los estados tienen nombres cortos: se ven en insignias y filtros.
MAX_STATE_NAME_LENGTH = 50
MAX_STATE_DESCRIPTION_LENGTH = 300

# Sin tope de valor, un número sigue teniendo un largo razonable: desde Python 3.11, `int()`
# se niega con más de 4300 dígitos.
_MAX_DIGITS = 100


class OptionalIntegerField(IntegerField):
    """Número entero opcional, con el mensaje de error en español.

    El `IntegerField` de WTForms informa del error en inglés y trata el
    campo vacío como un error; aquí un campo vacío es simplemente `None`.

    El número debe caber en un `integer` de PostgreSQL: con estos campos se comparan
    versiones, órdenes y parámetros (`integer`) e ids (`bigint`, que además se validan
    contra las opciones ofrecidas). Uno mayor haría fallar la consulta con un error 500.
    Un formulario que valida su propio rango antes de usar el número (la configuración,
    que explica «entre 1 y 8760») puede quitar el tope con `maximum=None`.
    """

    def __init__(self, *args, maximum: int | None = INTEGER_MAX, **kwargs):
        super().__init__(*args, **kwargs)
        self.maximum = maximum

    def process_formdata(self, valuelist):
        # Sin el campo en la petición se conserva el valor actual (como en
        # un StringField); con el campo vacío, el valor pasa a ser None.
        if not valuelist:
            return

        text = valuelist[0].strip()

        if not text:
            self.data = None
            return

        if self.maximum is None:
            self.data = int(text) if is_integer_text(text) and len(text) <= _MAX_DIGITS else None
        else:
            self.data = parse_int(text, minimum=-self.maximum - 1, maximum=self.maximum)

        if self.data is None:
            raise ValueError(
                "El número es demasiado grande." if is_integer_text(text) else "Ingresa un número entero."
            )


class _NamedItemForm(FlaskForm):
    """Nombre y descripción: lo que comparten todos los catálogos.

    Valida la forma de los datos. Las reglas de negocio (nombre repetido,
    protecciones) las aplica `catalogs.service`.
    """

    nombre = StringField(
        "Nombre",
        filters=[strip_text],
        validators=[
            DataRequired(message="Ingresa el nombre."),
            Length(
                max=MAX_NAME_LENGTH,
                message=f"Máximo {MAX_NAME_LENGTH} caracteres.",
            ),
        ],
    )

    descripcion = TextAreaField(
        "Descripción",
        filters=[strip_text],
        validators=[
            Optional(),
            Length(
                max=MAX_DESCRIPTION_LENGTH,
                message=f"Máximo {MAX_DESCRIPTION_LENGTH} caracteres.",
            ),
        ],
    )


class _OrderedItemForm(_NamedItemForm):
    """Añade el orden manual: lo comparten las categorías y los motivos de
    espera."""

    orden = OptionalIntegerField(
        "Orden",
        validators=[Optional()],
    )

    # Se valida aquí y no con NumberRange: ese validador también se queja
    # cuando el campo está vacío o no es un número, y repetiría el error que
    # ya informa OptionalIntegerField.
    def validate_orden(self, field):
        if field.data is not None and not 0 <= field.data <= MAX_ORDER:
            raise ValidationError(f"Usa un número entre 0 y {MAX_ORDER}.")


class CategoryForm(_OrderedItemForm):
    pass


class ProjectTypeForm(_OrderedItemForm):
    pass


class TaskTypeForm(_OrderedItemForm):
    icono = StringField("Icono", filters=[strip_text], default=DEFAULT_TASK_ICON)
    tono = StringField("Tono", filters=[strip_text], default=Tone.BLUE.value)

    def validate_icono(self, field):
        if field.data not in TASK_ICONS:
            raise ValidationError("Elige un icono de la lista.")

    def validate_tono(self, field):
        if field.data not in STATE_TONES:
            raise ValidationError("Elige uno de los tonos de la lista.")


class WaitReasonForm(_OrderedItemForm):
    # Casilla: sin ella en la petición el valor es False, que es lo correcto
    # para un checkbox HTML sin marcar.
    permite_texto_otro = BooleanField("Permite añadir un texto libre")


class StateForm(FlaskForm):
    """Nombre visible, descripción y tono de un estado del flujo.

    El código y el orden de los estados no se editan (docs/06, RN-164). Las
    reglas de negocio (nombre o tono de otro estado) las aplica
    `catalogs.flow`; aquí solo se valida la forma de los datos.
    """

    nombre_visible = StringField(
        "Nombre visible",
        filters=[strip_text],
        validators=[
            DataRequired(message="Ingresa el nombre."),
            Length(
                max=MAX_STATE_NAME_LENGTH,
                message=f"Máximo {MAX_STATE_NAME_LENGTH} caracteres.",
            ),
        ],
    )

    descripcion = TextAreaField(
        "Descripción",
        filters=[strip_text],
        validators=[
            Optional(),
            Length(
                max=MAX_STATE_DESCRIPTION_LENGTH,
                message=f"Máximo {MAX_STATE_DESCRIPTION_LENGTH} caracteres.",
            ),
        ],
    )

    # Uno de la paleta (`models/tone.py`). Se valida sin los campos de selección de
    # WTForms, como el tipo de una ubicación: la plantilla dibuja las opciones. La
    # pantalla siempre lo envía; si no llega, el estado conserva el suyo.
    tono = StringField("Tono", filters=[strip_text])

    def validate_tono(self, field):
        if field.data and field.data not in STATE_TONES:
            raise ValidationError("Elige uno de los tonos de la lista.")


class PriorityForm(_NamedItemForm):
    """Solo nombre y descripción: el nivel y el tono de las prioridades
    son fijos (docs/11, UI-019)."""


class LocationForm(_NamedItemForm):
    # Vacío significa "sin especificar". Se valida sin los campos de
    # selección de WTForms, igual que el rol en la administración de
    # usuarios: la plantilla dibuja el selector.
    tipo = StringField(
        "Tipo",
        filters=[strip_text],
    )

    def validate_tipo(self, field):
        if field.data and field.data not in {t.value for t in LocationType}:
            raise ValidationError("Selecciona un tipo válido.")
