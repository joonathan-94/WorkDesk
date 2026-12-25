from flask_login import current_user

from ..models import ThemePreference, User
from ..users.service import update_profile


def update_own_contact(
    user: User,
    *,
    telefono: str | None,
    cargo: str | None,
    departamento_area: str | None,
) -> bool:
    """Actualiza los datos que el propio usuario puede editar.

    Son el teléfono, el cargo y el departamento o área. El nombre, el
    apellido, el correo, el username y el rol los gestiona el Administrador,
    por eso se pasan sin cambios.

    Delega en `users.service.update_profile`, así que hereda su validación y
    su auditoría (`USUARIO_MODIFICADO`, con el propio usuario como actor y
    solo los campos modificados). Devuelve False si no hubo cambios.

    No hace commit.
    """
    return update_profile(
        user,
        actor=user,
        nombre=user.nombre,
        apellido=user.apellido,
        email=user.email,
        telefono=telefono,
        cargo=cargo,
        departamento_area=departamento_area,
    )


# El valor que lee el navegador (`data-wd-theme-choice` y `localStorage`).
THEME_CHOICES = {
    ThemePreference.SISTEMA.value: "system",
    ThemePreference.CLARO.value: "light",
    ThemePreference.OSCURO.value: "dark",
}


def set_theme_preference(user: User, preference: str) -> bool:
    """Guarda el tema que eligió la persona. Devuelve False si ya era ese.

    Es una preferencia propia, como el idioma de un programa: no pasa por la auditoría ni
    cambia la fecha de modificación del usuario, que registran lo que administra el
    Administrador. Un valor fuera de las tres opciones es un `ValueError`.

    No hace commit.
    """
    preference = ThemePreference(preference)

    if user.preferencia_tema == preference:
        return False

    user.preferencia_tema = preference.value

    return True


def set_shortcuts(user: User, enabled: bool) -> bool:
    """Activa o desactiva los atajos de teclado de la persona (RN-201), como el tema. Devuelve
    False si ya estaba así. No hace commit."""
    if user.atajos_teclado == enabled:
        return False

    user.atajos_teclado = enabled

    return True


def theme_context() -> dict:
    """La elección de quien tiene sesión, para el `<html>` del layout base (`theme_choice`).

    Sin sesión no hay nada: el navegador usa la que guardó (`static/js/common/theme-state.js`).
    Las páginas de error se dibujan sin procesadores de contexto y hacen lo mismo.
    """
    if not current_user.is_authenticated:
        return {}

    return {"theme_choice": THEME_CHOICES[current_user.preferencia_tema]}
