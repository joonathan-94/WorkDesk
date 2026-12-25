from flask_wtf import FlaskForm
from wtforms import Field, StringField, TextAreaField
from wtforms.validators import DataRequired, Length, ValidationError

from ..catalogs.forms import OptionalIntegerField
from ..cleaning import MAX_REASON_LENGTH, normalize_newlines, parse_int, strip_text
from ..models import CommentType
from ..models.comment import MAX_COMMENT_LENGTH
from ..models.ticket import MAX_DESCRIPTION_LENGTH, MAX_TITLE_LENGTH
from ..projects.forms import RuledForm
from .relations import MAX_RELATION_COMMENT_LENGTH
from .state_actions import MAX_WAIT_TEXT_LENGTH


def _require_choice(field, choices, message):
    # Si el valor ni siquiera es un número, ya hay un error más preciso.
    if field.process_errors:
        return

    if field.data not in {value for value, _ in choices}:
        raise ValidationError(message)


def _require_version(field):
    """La versión viaja en un campo oculto: sin ella no se puede comprobar
    que nadie más haya modificado el ticket."""
    if field.data is None or field.data < 1:
        raise ValidationError(
            "No se pudo comprobar la versión del ticket. Recarga la página."
        )


class IntegerListField(Field):
    """Lista de enteros enviada como varios valores con el mismo nombre
    (una casilla por valor). Sin ninguna marcada, la lista queda vacía.
    """

    def process_formdata(self, valuelist):
        # Cada valor es un id: un número que no es un id posible invalida la selección
        # (no se descarta en silencio: la persona no marcó eso).
        values = [value for value in valuelist if value.strip()]
        self.data = [parse_int(value) for value in values]

        if None in self.data:
            self.data = []

            raise ValueError("La selección no es válida.")


class _TicketFieldsForm(FlaskForm):
    """Datos del ticket comunes a la creación y a la edición.

    Valida la forma de los datos y que lo elegido esté entre las opciones
    ofrecidas, que quien construye el formulario lee de la base de datos y
    pasa como atributos (como el rol en `users/forms.py`, sin `SelectField`).
    Las reglas de negocio las aplica `tickets.service` y `tickets.editing`.
    """

    titulo = StringField(
        "Título",
        filters=[strip_text],
        validators=[
            DataRequired(message="Ingresa un título."),
            Length(
                max=MAX_TITLE_LENGTH,
                message=f"Máximo {MAX_TITLE_LENGTH} caracteres.",
            ),
        ],
    )

    descripcion = TextAreaField(
        "Descripción",
        filters=[normalize_newlines],
        validators=[
            DataRequired(message="Describe tu solicitud."),
            Length(
                max=MAX_DESCRIPTION_LENGTH,
                message=f"Máximo {MAX_DESCRIPTION_LENGTH} caracteres.",
            ),
        ],
    )

    categoria = OptionalIntegerField("Categoría")
    ubicacion = OptionalIntegerField("Ubicación")

    def __init__(
        self, *args, category_choices, location_choices, location_required=False, **kwargs
    ):
        super().__init__(*args, **kwargs)

        self.category_choices = list(category_choices)
        self.location_choices = list(location_choices)
        # Si hay que elegir una ubicación (RF-019; lo decide quien construye el formulario).
        self.location_required = location_required

    def validate_categoria(self, field):
        _require_choice(
            field,
            self.category_choices,
            "Selecciona una categoría.",
        )

    def validate_ubicacion(self, field):
        if field.process_errors:
            return

        if field.data is None:
            if self.location_required:
                raise ValidationError("Selecciona una ubicación.")

            return

        _require_choice(
            field,
            self.location_choices,
            "Selecciona una ubicación válida.",
        )


class TicketForm(_TicketFieldsForm):
    """Creación de un ticket (docs/11, UI-004).

    `requester_choices` es None para el Solicitante: no elige solicitantes
    (queda como su propio solicitante) y cualquier valor enviado se ignora.
    """

    prioridad = OptionalIntegerField("Prioridad")
    solicitantes = IntegerListField("Solicitantes", default=list)

    def __init__(
        self,
        *args,
        priority_choices,
        requester_choices=None,
        **kwargs,
    ):
        super().__init__(*args, **kwargs)

        self.priority_choices = list(priority_choices)
        self.requester_choices = (
            None if requester_choices is None else list(requester_choices)
        )

    def validate_prioridad(self, field):
        _require_choice(
            field,
            self.priority_choices,
            "Selecciona una prioridad.",
        )

    def validate_solicitantes(self, field):
        if self.requester_choices is None:
            # El Solicitante no elige solicitantes: se ignora lo enviado.
            field.data = []
            return

        valid_ids = {value for value, _ in self.requester_choices}

        if any(value not in valid_ids for value in field.data):
            raise ValidationError("Elige solicitantes de la lista.")


class TicketTaskForm(RuledForm):
    """Una tarea del ticket (docs/06, RN-195)."""

    titulo = StringField("Qué hay que hacer")
    responsable = OptionalIntegerField("Responsable")
    fecha_fin = StringField("Fecha")

    version = OptionalIntegerField("Versión")

    def raw(self) -> dict:
        return {"titulo": self.titulo.data, "fecha_fin": self.fecha_fin.data}


class TicketEditForm(_TicketFieldsForm):
    """Edición de título, descripción, categoría y ubicación.

    Lleva la versión del ticket con la que se abrió el formulario, para que
    el servidor detecte si otra persona lo modificó mientras tanto.
    """

    version = OptionalIntegerField("Versión")

    def validate_version(self, field):
        _require_version(field)


class PriorityChangeForm(FlaskForm):
    """Cambio de prioridad de un ticket, con un motivo obligatorio."""

    prioridad = OptionalIntegerField("Nueva prioridad")

    motivo = TextAreaField(
        "Motivo del cambio",
        filters=[normalize_newlines],
        validators=[
            DataRequired(message="Indica el motivo del cambio."),
            Length(
                max=MAX_REASON_LENGTH,
                message=f"Máximo {MAX_REASON_LENGTH} caracteres.",
            ),
        ],
    )

    version = OptionalIntegerField("Versión")

    def __init__(self, *args, priority_choices, **kwargs):
        super().__init__(*args, **kwargs)

        self.priority_choices = list(priority_choices)

    def validate_prioridad(self, field):
        _require_choice(
            field,
            self.priority_choices,
            "Selecciona una prioridad.",
        )

    def validate_version(self, field):
        _require_version(field)


class StateChangeForm(FlaskForm):
    """Cambio de estado de un ticket.

    Lleva la versión con la que se abrió la pantalla. Según la acción se pide
    además un motivo de espera (poner en espera), un motivo de cierre (cierre
    directo) y un texto (la solución, el motivo de un rechazo o de un cierre
    excepcional...). Lo que cada acción admite lo declara `StateActionInfo`
    y lo vuelve a comprobar el servicio: aquí solo se valida la forma.
    """

    version = OptionalIntegerField("Versión")
    motivo_espera = OptionalIntegerField("Motivo de espera")
    motivo_cierre = OptionalIntegerField("Motivo de cierre")

    texto = TextAreaField(
        "Explicación",
        filters=[normalize_newlines],
    )

    def __init__(
        self,
        *args,
        wait_reason_choices=(),
        close_reason_choices=(),
        text_max=MAX_WAIT_TEXT_LENGTH,
        text_required=False,
        text_required_message="Escribe una explicación.",
        **kwargs,
    ):
        super().__init__(*args, **kwargs)

        self.wait_reason_choices = list(wait_reason_choices)
        self.close_reason_choices = list(close_reason_choices)
        self.text_max = text_max
        self.text_required = text_required
        self.text_required_message = text_required_message

    def validate_version(self, field):
        _require_version(field)

    def validate_texto(self, field):
        if self.text_required and not (field.data or "").strip():
            raise ValidationError(self.text_required_message)

        if field.data and len(field.data) > self.text_max:
            raise ValidationError(f"Máximo {self.text_max} caracteres.")

    def validate_motivo_espera(self, field):
        # Opcional: solo se comprueba si se eligió algo.
        if field.process_errors or field.data is None:
            return

        _require_choice(
            field,
            self.wait_reason_choices,
            "Selecciona un motivo de la lista.",
        )

    def validate_motivo_cierre(self, field):
        if field.process_errors or field.data is None:
            return

        _require_choice(
            field,
            self.close_reason_choices,
            "Selecciona un motivo de la lista.",
        )


class RelationForm(FlaskForm):
    """Relacionar un ticket con otro, o marcarlo como duplicado de otro.

    El otro ticket se identifica por su número (con o sin «#»). Que exista y
    que la relación sea válida lo comprueba el servicio; aquí solo la forma.
    """

    ticket = StringField(
        "Número del ticket",
        filters=[strip_text],
        validators=[
            DataRequired(message="Escribe el número del ticket."),
            Length(max=20, message="El número es demasiado largo."),
        ],
    )

    comentario = TextAreaField(
        "Comentario",
        filters=[normalize_newlines],
        validators=[
            Length(
                max=MAX_RELATION_COMMENT_LENGTH,
                message=f"Máximo {MAX_RELATION_COMMENT_LENGTH} caracteres.",
            ),
        ],
    )


class DuplicateForm(RelationForm):
    """Marcar un ticket como duplicado: además lleva la versión con la que se
    abrió la pantalla, porque cierra el ticket."""

    version = OptionalIntegerField("Versión")

    def validate_version(self, field):
        _require_version(field)


class _ChoicesForm(FlaskForm):
    """Un formulario cuyas opciones se pasan como atributo (sin `SelectField`, como
    en el resto del proyecto)."""

    def __init__(self, *args, choices, **kwargs):
        super().__init__(*args, **kwargs)

        self.choices = list(choices)


class TechnicianPickForm(_ChoicesForm):
    """Elegir al técnico que se asigna a un ticket."""

    tecnico = OptionalIntegerField("Técnico")

    def validate_tecnico(self, field):
        _require_choice(
            field,
            self.choices,
            "Elige un técnico de la lista.",
        )


class CommentEditForm(FlaskForm):
    """Contenido de un comentario o nota (edición). El tipo no se puede
    cambiar una vez publicado."""

    contenido = TextAreaField(
        "Comentario",
        filters=[normalize_newlines],
        validators=[
            DataRequired(message="Escribe el comentario."),
            Length(
                max=MAX_COMMENT_LENGTH,
                message=f"Máximo {MAX_COMMENT_LENGTH} caracteres.",
            ),
        ],
    )


class CommentForm(CommentEditForm):
    """Comentario público o nota interna nueva, desde el detalle del ticket.

    El Solicitante no ve el selector de tipo y envía siempre `PUBLICO`. Que
    quien pida una nota interna pueda escribirla no lo decide el formulario
    sino la ruta (`can_write_internal_note`): enviar `INTERNO` a mano no sirve.
    """

    tipo = StringField("Tipo", default=CommentType.PUBLICO.value)

    def validate_tipo(self, field):
        if field.data not in {kind.value for kind in CommentType}:
            raise ValidationError("Elige el tipo de comentario.")


class RequesterPickForm(_ChoicesForm):
    """Elegir a la persona que se agrega como solicitante de un ticket."""

    solicitante = OptionalIntegerField("Solicitante")

    def validate_solicitante(self, field):
        _require_choice(
            field,
            self.choices,
            "Elige a una persona de la lista.",
        )


class GroupChangeForm(_ChoicesForm):
    """Fijar el grupo de un ticket. Un valor vacío lo deja sin grupo."""

    version = OptionalIntegerField("Versión")
    grupo = OptionalIntegerField("Grupo")

    def validate_version(self, field):
        _require_version(field)

    def validate_grupo(self, field):
        # Vacío significa "sin grupo": solo se comprueba si se eligió algo.
        if field.process_errors or field.data is None:
            return

        _require_choice(field, self.choices, "Selecciona un grupo válido.")


class EscalationForm(FlaskForm):
    """Escalar un ticket a otro grupo y/o a otro técnico, con un motivo
    obligatorio. Hay que elegir al menos uno de los dos (lo comprueba el
    servicio, que conoce el valor actual)."""

    version = OptionalIntegerField("Versión")
    grupo = OptionalIntegerField("Grupo")
    tecnico = OptionalIntegerField("Técnico")

    motivo = TextAreaField(
        "Motivo del escalamiento",
        filters=[normalize_newlines],
        validators=[
            DataRequired(message="Indica el motivo del escalamiento."),
            Length(
                max=MAX_REASON_LENGTH,
                message=f"Máximo {MAX_REASON_LENGTH} caracteres.",
            ),
        ],
    )

    def __init__(self, *args, group_choices, technician_choices, **kwargs):
        super().__init__(*args, **kwargs)

        self.group_choices = list(group_choices)
        self.technician_choices = list(technician_choices)

    def validate_version(self, field):
        _require_version(field)

    def validate_grupo(self, field):
        if field.process_errors or field.data is None:
            return

        _require_choice(field, self.group_choices, "Selecciona un grupo válido.")

    def validate_tecnico(self, field):
        if field.process_errors or field.data is None:
            return

        _require_choice(
            field,
            self.technician_choices,
            "Elige un técnico de la lista.",
        )
