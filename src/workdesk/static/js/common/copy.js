// «Copiar» (un correo, un dato): copia el texto de `data-copy` y lo confirma en el mismo
// botón durante un momento.
//
// Mejora progresiva: los botones están ocultos sin JavaScript (o si el navegador no permite
// copiar, como en una página sin HTTPS fuera del propio equipo); el dato se puede
// seleccionar y copiar a mano.

const buttons = document.querySelectorAll("[data-copy]");

if (navigator.clipboard && window.isSecureContext) {
    buttons.forEach((button) => {
        const label = button.getAttribute("aria-label");
        const icon = button.querySelector(".bi");

        button.hidden = false;
        button.addEventListener("click", async () => {
            try {
                await navigator.clipboard.writeText(button.dataset.copy);
            } catch {
                return;
            }

            button.setAttribute("aria-label", "Copiado");
            button.classList.add("is-copied");
            icon?.classList.replace("bi-copy", "bi-check2");

            window.setTimeout(() => {
                button.setAttribute("aria-label", label);
                button.classList.remove("is-copied");
                icon?.classList.replace("bi-check2", "bi-copy");
            }, 1600);
        });
    });
}
