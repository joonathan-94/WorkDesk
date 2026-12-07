// El selector de tema: el control del menú del usuario y la tarjeta «Apariencia» de «Mi cuenta»
// (los dos son un formulario `data-theme-form` que envía `preferencia_tema` a /account/theme).
//
// Sin JavaScript, el formulario se envía como siempre y el servidor vuelve a «Mi cuenta» con
// el tema ya puesto. Con él, el tema cambia al instante, sin recargar: se aplica en la página
// (`window.workdeskTheme`, de theme-state.js) y se guarda en la cuenta en segundo plano. Si el
// servidor no responde con un 204 (la sesión terminó, la cuenta debe cambiar su contraseña...),
// se navega adonde mande o se repite el envío normal, que muestra lo que pasó.
const FETCH = { "X-WorkDesk-Fetch": "1" };
const CHOICES = { SISTEMA: "system", CLARO: "light", OSCURO: "dark" };
const forms = [...document.querySelectorAll("form[data-theme-form]")];

// Todos los selectores de la página muestran la misma elección.
const show = (value) => {
    for (const form of forms) {
        form.querySelectorAll('button[name="preferencia_tema"]').forEach((button) => {
            button.setAttribute("aria-pressed", String(button.value === value));
        });
        form.querySelectorAll('input[name="preferencia_tema"]').forEach((input) => {
            input.checked = input.value === value;
        });
    }
};

const announce = (form, value) => {
    const status = form.querySelector("[data-theme-status]");
    const label = form.querySelector(`[data-theme-label="${value}"]`);

    if (status && label) {
        status.textContent = `Tema guardado: ${label.textContent.trim()}.`;
    }
};

const sendPlainly = (form, submitter) => {
    form.dataset.themePlain = "true";
    form.requestSubmit(submitter);
};

for (const form of forms) {
    form.addEventListener("submit", async (event) => {
        if (form.dataset.themePlain) {
            delete form.dataset.themePlain;
            return;
        }

        const data = new FormData(form, event.submitter);
        const value = data.get("preferencia_tema");

        if (!(value in CHOICES) || !window.workdeskTheme) {
            return;
        }

        // Este envío lo hace el script: submit-feedback.js no marca el botón como ocupado.
        event.preventDefault();
        window.workdeskTheme.choose(CHOICES[value]);
        show(value);

        try {
            const response = await fetch(form.action, {
                method: "POST",
                body: data,
                headers: FETCH,
                credentials: "same-origin",
            });

            if (response.status === 204) {
                announce(form, value);
                return;
            }

            const answer = response.ok ? await response.json() : null;

            if (answer?.redirect) {
                window.location.assign(answer.redirect);
                return;
            }
        } catch {
            // Sin conexión con el servidor: el envío normal lo dirá.
        }

        sendPlainly(form, event.submitter);
    });
}
