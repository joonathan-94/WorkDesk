// Arrastrar una tarjeta a otra columna cambia su estado (docs/11, 41.1 ter).
//
// Al soltarla se envía el mismo formulario que «Mover a…», que es la alternativa con el teclado y
// en el celular. La tarjeta queda en su lugar nuevo mientras el servidor responde; si no se
// guardó, vuelve al que tenía.

const region = document.querySelector("[data-live]");

if (region) {
    let card = null;
    let origin = null;

    const columnOf = (element) => element?.closest?.("[data-drop-state]") ?? null;

    // Con carriles, solo dentro del suyo: arrastrar cambia el estado, no al responsable.
    const target = (event) => {
        const column = columnOf(event.target);

        return card && column?.closest(".board-lane") === card.closest(".board-lane") ? column : null;
    };

    const highlight = (column) => {
        region.querySelectorAll(".is-drop-target").forEach((other) => {
            if (other !== column) other.classList.remove("is-drop-target");
        });

        if (column && column !== columnOf(card)) column.classList.add("is-drop-target");
    };

    region.addEventListener("dragstart", (event) => {
        const found = event.target.closest?.(".board-card[data-move-url]");

        if (!found) return;

        // Mientras se guarda un cambio, la vista está por renovarse.
        if (region.getAttribute("aria-busy") === "true") {
            event.preventDefault();
            return;
        }

        card = found;
        event.dataTransfer.effectAllowed = "move";
        event.dataTransfer.setData("text/plain", card.querySelector("[data-open-task]").href);
        // Después de que el navegador tome la imagen que se arrastra.
        requestAnimationFrame(() => card?.classList.add("is-dragged"));
    });

    region.addEventListener("dragover", (event) => {
        const column = target(event);

        highlight(column);

        if (!column) return;

        event.preventDefault();
        event.dataTransfer.dropEffect = "move";
    });

    region.addEventListener("drop", (event) => {
        const column = target(event);

        if (!column) return;

        event.preventDefault();

        if (column === columnOf(card)) return;

        const form = region.querySelector("[data-move-form]");

        origin = { card, list: card.parentElement, next: card.nextElementSibling };
        column.querySelector(".board-column__cards").prepend(card);
        form.action = card.dataset.moveUrl;
        form.elements.valor.value = column.dataset.dropState;
        form.requestSubmit();
    });

    region.addEventListener("dragend", () => {
        card?.classList.remove("is-dragged");
        highlight(null);
        card = null;
    });

    document.addEventListener("wd:live-failed", () => {
        origin?.list.insertBefore(origin.card, origin.next);
        origin = null;
    });

    document.addEventListener("wd:content", (event) => {
        if (event.detail.root === region) origin = null;
    });
}
