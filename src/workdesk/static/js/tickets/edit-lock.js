/*
 * Bloqueo temporal de edición de un ticket (docs/10, secciones 71 a 73).
 *
 * Mejora progresiva: sin JavaScript el formulario funciona igual y el bloqueo
 * expira solo. Con JavaScript:
 *
 * - renueva el bloqueo cada `data-lock-heartbeat` segundos mientras la pantalla
 *   está abierta;
 * - lo libera al salir de la pantalla (cancelar, cerrar la pestaña) salvo que
 *   se esté enviando el formulario, porque guardar ya lo libera;
 * - si el servidor dice que otra persona tiene ahora el bloqueo, avisa y
 *   desactiva el botón de guardar (la versión del ticket seguiría protegiendo
 *   el guardado de todos modos);
 * - si la sesión terminó (el servidor manda al inicio de sesión), avisa para
 *   que la persona copie lo que escribió antes de perderlo al guardar.
 */
const form = document.querySelector("[data-edit-lock]");
const renewUrl = form?.dataset.lockRenewUrl;
const releaseUrl = form?.dataset.lockReleaseUrl;
const token = form?.dataset.lockCsrf;
const heartbeat = Number.parseInt(form?.dataset.lockHeartbeat ?? "", 10);
const notice = document.querySelector("[data-edit-lock-notice]");

const SESSION_ENDED =
    "Tu sesión terminó. No podrás guardar tus cambios: copia lo que " +
    "escribiste y vuelve a iniciar sesión.";

let submitting = false;
let timer = null;

function warn(message) {
    window.clearInterval(timer);

    if (notice) {
        notice.textContent = message;
        notice.classList.remove("d-none");
    }

    form.querySelectorAll('button[type="submit"]').forEach((button) => {
        button.disabled = true;
    });
}

function lost(message) {
    warn(
        `${message || "Otra persona está editando este ticket."} No podrás ` +
            "guardar tus cambios: copia lo que escribiste y vuelve a abrir la pantalla.",
    );
}

async function renew() {
    let response;

    try {
        response = await fetch(renewUrl, {
            method: "POST",
            credentials: "same-origin",
            headers: { "X-CSRFToken": token, Accept: "application/json" },
        });
    } catch {
        // Sin red: se vuelve a intentar en el siguiente latido. Si la conexión
        // no vuelve, el bloqueo expira solo.
        return;
    }

    // Sin sesión, el servidor manda al inicio de sesión (y `fetch` sigue la redirección).
    // Cualquier otro error (la base ocupada, por ejemplo) es pasajero: se reintenta.
    if (response.redirected || response.status === 401) {
        warn(SESSION_ENDED);
        return;
    }

    if (response.status === 409) {
        const data = await response.json().catch(() => null);

        lost(data?.message);
    }
}

if (form && renewUrl && releaseUrl && token && heartbeat > 0) {
    timer = window.setInterval(renew, heartbeat * 1000);

    form.addEventListener("submit", () => {
        submitting = true;
    });

    window.addEventListener("pagehide", () => {
        if (submitting) {
            return;
        }

        window.clearInterval(timer);

        if (navigator.sendBeacon) {
            const data = new FormData();

            data.append("csrf_token", token);
            navigator.sendBeacon(releaseUrl, data);
        }
    });
}
