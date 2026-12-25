from datetime import UTC, datetime

from flask import (
    abort,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from flask_login import current_user, login_required, login_user, logout_user

from .. import settings
from ..assets.queries import assets_of
from ..auth.credentials import CurrentPasswordError, change_own_password
from ..auth.events import recent_access, record_auth_event
from ..auth.security import (
    lock_user_row,
    refresh_login_lock,
    register_failed_login,
    reset_login_failures,
)
from ..configuration import value_of
from ..extensions import db
from ..models import AuthEventType, AuthFailure
from ..responses import FETCH_HEADER
from ..security import PasswordPolicyError, can_use_projects, current_actor
from ..users.forms import ContactForm
from . import bp
from .forms import THEME_OPTIONS, ChangePasswordForm, ShortcutsForm, ThemeForm
from .service import set_shortcuts, set_theme_preference, update_own_contact


@bp.route("", methods=["GET", "POST"])
@login_required
def index():
    """Mi cuenta: datos del usuario y edición de su información de contacto."""
    user = current_actor()

    # En GET rellena el formulario con los datos actuales; en POST manda
    # lo enviado.
    form = ContactForm(obj=user)

    if form.validate_on_submit():
        changed = update_own_contact(
            user,
            telefono=form.telefono.data,
            cargo=form.cargo.data,
            departamento_area=form.departamento_area.data,
        )
        db.session.commit()

        if changed:
            flash("Tus datos se actualizaron.", "success")
        else:
            flash("No había cambios que guardar.", "warning")

        return redirect(url_for("account.index"))

    return render_template(
        "account/index.html",
        form=form,
        theme_form=ThemeForm(preferencia_tema=user.preferencia_tema),
        theme_options=THEME_OPTIONS,
        # Solo los usan las pantallas de los proyectos.
        shortcuts_form=ShortcutsForm(atajos_teclado=user.atajos_teclado)
        if can_use_projects(user)
        else None,
        user=user,
        access_events=recent_access(user),
        assets=assets_of(user),
    )


@bp.route("/theme", methods=["POST"])
@login_required
def theme():
    """Guarda el tema elegido en «Mi cuenta» o en el menú del usuario.

    Sin JavaScript, vuelve a «Mi cuenta» con un aviso. El selector del navegador
    (`common/theme-switch.js`) ya cambió el tema en la página y no navega: recibe un 204.
    """
    form = ThemeForm()

    if not form.validate_on_submit():
        abort(400)

    set_theme_preference(current_actor(), form.preferencia_tema.data)
    db.session.commit()

    if request.headers.get(FETCH_HEADER) == "1":
        return "", 204

    flash("Tu tema se guardó.", "success")

    return redirect(url_for("account.index"))


@bp.route("/shortcuts", methods=["POST"])
@login_required
def shortcuts():
    form = ShortcutsForm()

    if not form.validate_on_submit():
        abort(400)

    set_shortcuts(current_actor(), form.atajos_teclado.data)
    db.session.commit()
    flash(
        "Los atajos de teclado quedaron "
        + ("activados." if form.atajos_teclado.data else "desactivados."),
        "success",
    )

    return redirect(url_for("account.index"))


@bp.route("/password", methods=["GET", "POST"])
@login_required
def change_password():
    form = ChangePasswordForm()

    if form.validate_on_submit():
        response = _handle_password_change(form)

        if response is not None:
            return response

    # Con el cambio obligatorio pendiente se muestra una pantalla aislada,
    # sin la navegación (el usuario no puede ir a ninguna otra parte).
    mandatory = current_user.debe_cambiar_password
    template = (
        "account/password_required.html"
        if mandatory
        else "account/password.html"
    )

    return render_template(template, form=form, mandatory=mandatory)


def _handle_password_change(form: ChangePasswordForm):
    """Procesa un envío válido del formulario.

    Devuelve una respuesta (redirección) si el flujo termina, o `None`
    para volver a mostrar el formulario con los errores añadidos.
    """
    # La contraseña actual se puede adivinar desde este formulario con una
    # sesión robada, así que se aplica el mismo bloqueo que en el login, con
    # la fila bloqueada para que los envíos simultáneos no se pisen el contador.
    user = lock_user_row(current_actor())
    now = datetime.now(UTC)

    if refresh_login_lock(user, now):
        record_auth_event(
            AuthEventType.VERIFICACION_FALLIDA, user=user, failure=AuthFailure.CUENTA_BLOQUEADA
        )
        db.session.commit()
        form.current_password.errors.append(
            "La cuenta está bloqueada temporalmente. "
            "Inténtalo de nuevo más tarde."
        )
        return None

    try:
        change_own_password(
            user,
            form.current_password.data,
            form.new_password.data,
        )
    except CurrentPasswordError as error:
        return _register_wrong_current_password(user, form, error, now)
    except PasswordPolicyError as error:
        form.new_password.errors.append(str(error))
        return None

    reset_login_failures(user)
    db.session.commit()

    # El cambio sube token_version e invalida todas las sesiones, también
    # la actual. Se vuelve a iniciar para no desconectar al usuario; el
    # reloj de la sesión no se reinicia, así la duración máxima no se
    # puede extender cambiando la contraseña.
    login_user(user)

    flash("Tu contraseña se actualizó correctamente.", "success")

    return redirect(url_for("main.dashboard"))


def _register_wrong_current_password(user, form, error, now):
    register_failed_login(
        user=user,
        max_attempts=value_of(settings.LOGIN_MAX_FAILED_ATTEMPTS),
        lock_minutes=value_of(settings.LOGIN_LOCK_MINUTES),
        now=now,
    )
    record_auth_event(
        AuthEventType.VERIFICACION_FALLIDA, user=user, failure=AuthFailure.CONTRASENA_INCORRECTA
    )

    if user.bloqueado_hasta is not None:
        record_auth_event(AuthEventType.BLOQUEO_TEMPORAL, user=user)

    db.session.commit()

    current_app.logger.warning(
        "Contraseña actual incorrecta al cambiar la contraseña: "
        "usuario_id=%s",
        user.id,
    )

    if user.bloqueado_hasta is not None and user.bloqueado_hasta > now:
        logout_user()
        session.clear()

        flash(
            "Se superó el número de intentos permitidos. "
            "Inténtalo de nuevo más tarde.",
            "warning",
        )

        return redirect(url_for("auth.login"))

    form.current_password.errors.append(str(error))

    return None
