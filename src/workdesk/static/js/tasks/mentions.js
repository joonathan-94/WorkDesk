// Un botón por persona que escribe su `@usuario` donde está el cursor (docs/06, RN-197).
//
// Mejora progresiva: sin JavaScript los botones no aparecen y la mención se escribe a mano.

const options = document.querySelector("[data-mentions]");
const field = options && document.getElementById(options.dataset.mentions);

if (field) {
    options.hidden = false;

    options.addEventListener("click", (event) => {
        const button = event.target.closest("[data-username]");

        if (!button) return;

        const before = field.value.slice(0, field.selectionStart);
        // Pegada a otra palabra no sería una mención.
        const space = before && !/\s$/.test(before) ? " " : "";

        field.focus();
        field.setRangeText(
            `${space}@${button.dataset.username} `,
            field.selectionStart,
            field.selectionEnd,
            "end",
        );
        // El contador de caracteres escucha este evento.
        field.dispatchEvent(new Event("input", { bubbles: true }));
    });
}
