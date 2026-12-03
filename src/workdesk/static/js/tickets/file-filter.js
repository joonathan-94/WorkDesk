// Buscar y filtrar los archivos de la pestaña Archivos por nombre y por tipo (Imágenes,
// Documentos y Comprimidos), sin volver a pedir la página.
//
// Mejora progresiva: sin JavaScript se ven todos (los controles no aparecen).

const root = document.querySelector("[data-file-filter]");

if (root) {
    const search = root.querySelector("[data-file-search]");
    const chips = [...root.querySelectorAll("[data-file-kind]")];
    const items = [...document.querySelectorAll("[data-file-grid] [data-file-item]")];
    const none = document.querySelector("[data-file-none]");
    let kind = "";

    const apply = () => {
        const text = search.value.trim().toLowerCase();
        let shown = 0;

        items.forEach((item) => {
            const visible = (!kind || item.dataset.kind === kind) && (!text || item.dataset.name.includes(text));

            item.hidden = !visible;
            shown += visible ? 1 : 0;
        });

        none.hidden = shown > 0;
    };

    chips.forEach((chip) => {
        chip.addEventListener("click", () => {
            kind = chip.dataset.fileKind;
            chips.forEach((other) => {
                other.classList.toggle("is-active", other === chip);
                other.setAttribute("aria-pressed", String(other === chip));
            });
            apply();
        });
    });

    search.addEventListener("input", apply);
    root.hidden = false;
}
