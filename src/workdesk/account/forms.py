from flask_wtf import FlaskForm
from wtforms import BooleanField, PasswordField, RadioField, SelectChoice
from wtforms.validators import DataRequired, EqualTo, InputRequired

from ..models import ThemePreference


class ChangePasswordForm(FlaskForm):
    """Formulario de cambio de contraseña propio.

    Solo valida la forma (campos presentes y confirmación coincidente).
    Las reglas de la contraseña viven en la política de contraseñas
    (security/password_policy.py) para que exista una única fuente.
    """

    current_password = PasswordField(
        "Contraseña actual",
        validators=[DataRequired(message="Ingresa tu contraseña actual.")],
    )

    new_password = PasswordField(
        "Nueva contraseña",
        validators=[DataRequired(message="Ingresa la nueva contraseña.")],
    )

    confirm_password = PasswordField(
        "Confirmar nueva contraseña",
        validators=[
            DataRequired(message="Confirma la nueva contraseña."),
            EqualTo(
                "new_password",
                message="Las contraseñas no coinciden.",
            ),
        ],
    )


# Cada opción con su nombre y una línea que la explica (la usa la tarjeta de «Mi cuenta»).
THEME_OPTIONS = (
    (ThemePreference.SISTEMA.value, "Según el sistema", "Claro u oscuro, como lo tenga tu equipo."),
    (ThemePreference.CLARO.value, "Claro", "El tema de siempre."),
    (ThemePreference.OSCURO.value, "Oscuro", "Fondos oscuros, más descansado con poca luz."),
)


class ShortcutsForm(FlaskForm):
    atajos_teclado = BooleanField("Usar atajos de teclado en los proyectos")


class ThemeForm(FlaskForm):
    """La elección del tema: la tarjeta de «Mi cuenta» (botones de opción) y el menú del
    usuario (un botón por opción, con el mismo nombre)."""

    preferencia_tema = RadioField(
        "Tema",
        choices=[SelectChoice(value, label) for value, label, _hint in THEME_OPTIONS],
        validators=[InputRequired(message="Elige un tema.")],
    )
