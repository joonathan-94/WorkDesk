// Marcar varias tareas para cambiarlas juntas (docs/06, RN-200).
//
// La barra y sus botones funcionan solos (projects/_selection.html). Aquí se cuenta cuántas hay, se
// marcan todas de una vez y se conserva lo marcado cuando live-view.js renueva la vista: así se
// puede cambiar el estado y después las etiquetas de las mismas tareas.

const region = document.querySelector("[data-live]");

if (region) {
    // Los números de las tareas marcadas.
    let selected = new Set();

    const boxes = () => [...region.querySelectorAll('input[name="tarea"]')];
    const numberOf = (box) => box.closest("[data-task]").dataset.task;

    const show = () => {
        const all = region.querySelector("[data-select-all]");
        const visible = boxes().filter((box) => box.checkVisibility());
        const marked = visible.filter((box) => box.checked).length;

        if (all) {
            all.hidden = false;
            all.checked = marked > 0 && marked === visible.length;
            all.indeterminate = marked > 0 && marked < visible.length;
        }

        const count = region.querySelector("[data-selection-count]");

        if (count && selected.size) {
            count.textContent =
                selected.size === 1 ? "1 tarea seleccionada" : `${selected.size} tareas seleccionadas`;
        }
    };

    const read = () => {
        selected = new Set(boxes().filter((box) => box.checked).map(numberOf));
        show();
    };

    region.addEventListener("change", (event) => {
        if (event.target.matches("[data-select-all]")) {
            boxes().forEach((box) => {
                if (box.checkVisibility()) box.checked = event.target.checked;
            });
        } else if (event.target.name !== "tarea") {
            return;
        }

        read();
    });

    // «Quitar selección»: el navegador desmarca las casillas justo después de este evento.
    region.addEventListener("reset", () => setTimeout(read));

    document.addEventListener("wd:content", (event) => {
        if (event.detail.root !== region) return;

        boxes().forEach((box) => {
            box.checked = selected.has(numberOf(box));
        });
        read();
    });

    read();
}
