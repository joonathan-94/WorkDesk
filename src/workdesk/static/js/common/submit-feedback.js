// Respuesta inmediata al enviar un formulario (docs/11, sección 33): el botón pulsado muestra
// que está trabajando («Guardando…») y un segundo clic no vuelve a enviar.
//
// El botón no se deshabilita: un botón deshabilitado no envía su `name` y su `value`, y
// algunos formularios los usan para saber qué se pidió («Guardar» o «Guardar y publicar»).
// El texto sale de `data-busy-label` del botón o del formulario; si no hay, «Procesando…».
//
// Solo en los formularios que cambian algo (POST): un filtro o una búsqueda no espera nada.
const DEFAULT_LABEL = "Procesando…";

const markBusy = (button, label) => {
    button.dataset.idleLabel = button.innerHTML;
    button.classList.add("is-busy");
    button.setAttribute("aria-disabled", "true");
    button.replaceChildren();

    const spinner = document.createElement("span");
    spinner.className = "spinner-border spinner-border-sm";
    spinner.setAttribute("aria-hidden", "true");
    button.append(spinner, ` ${label}`);
};

const restore = (form) => {
    delete form.dataset.submitting;
    form.querySelectorAll(".is-busy").forEach((button) => {
        button.innerHTML = button.dataset.idleLabel;
        button.classList.remove("is-busy");
        button.removeAttribute("aria-disabled");
    });
};

document.addEventListener("submit", (event) => {
    const form = event.target;

    if (!(form instanceof HTMLFormElement) || form.method.toLowerCase() !== "post") {
        return;
    }

    // Otro script ya se ocupó de este envío (por ejemplo, la subida con progreso).
    if (event.defaultPrevented) {
        return;
    }

    if (form.dataset.submitting) {
        event.preventDefault();
        return;
    }

    form.dataset.submitting = "true";

    const button = event.submitter ?? form.querySelector("[type=submit]");

    if (button instanceof HTMLButtonElement) {
        markBusy(button, button.dataset.busyLabel ?? form.dataset.busyLabel ?? DEFAULT_LABEL);
    }
});

// Un envío que hizo otro script y no se guardó (projects/live-view.js): se puede intentar otra vez.
document.addEventListener("wd:live-failed", (event) => {
    if (event.detail.form) restore(event.detail.form);
});

// Al volver atrás, el navegador puede mostrar la página tal como quedó (con el botón
// «Guardando…»): se devuelve a su estado normal.
window.addEventListener("pageshow", (event) => {
    if (event.persisted) {
        document.querySelectorAll("form[data-submitting]").forEach(restore);
    }
});
