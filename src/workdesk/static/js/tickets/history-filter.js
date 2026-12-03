// Los filtros del historial de un ticket: «Todo», «Conversación» (comentarios y archivos)
// y «Cambios» (estado, asignación, prioridad...). Cada entrada dice a qué grupos pertenece
// (`data-history-kinds`); una entrada que agrupa un cambio y un comentario está en los dos.
//
// Mejora progresiva: sin JavaScript se ve todo y los botones no aparecen.

const root = document.querySelector("[data-history-filter]");

if (root) {
    const chips = [...root.querySelectorAll("[data-history-kind]")];
    const items = [...document.querySelectorAll(".timeline [data-history-kinds]")];
    const none = document.querySelector("[data-history-none]");

    chips.forEach((chip) => {
        chip.addEventListener("click", () => {
            const kind = chip.dataset.historyKind;
            let shown = 0;

            chips.forEach((other) => {
                other.classList.toggle("is-active", other === chip);
                other.setAttribute("aria-pressed", String(other === chip));
            });

            items.forEach((item) => {
                const visible = !kind || item.dataset.historyKinds.split(" ").includes(kind);

                item.hidden = !visible;
                shown += visible ? 1 : 0;
            });

            none.hidden = shown > 0;
        });
    });

    root.hidden = false;
}
