// Plegar y desplegar las tareas de la Lista y del Gantt (docs/11, 41.1 ter y quater).
//
// Lo plegado se recuerda por proyecto mientras dure la pestaña del navegador. Con un filtro
// puesto se ve todo: lo que se buscaba podría estar dentro de una tarea plegada.
//
// Cada vez que cambian las filas a la vista avisa con `wd:rows`.
//
// Mejora progresiva: sin JavaScript la lista se ve entera y los botones no aparecen.

const region = document.querySelector("[data-live]");
const all = document.querySelector("[data-collapse-all]");

if (region && all) {
    const KEY = `workdesk.plegadas.${region.dataset.project}`;
    const filtered = "filtered" in region.dataset;

    const read = () => {
        try {
            return new Set(filtered ? [] : JSON.parse(sessionStorage.getItem(KEY) ?? "[]"));
        } catch {
            return new Set();
        }
    };

    const collapsed = read();

    const save = () => {
        if (filtered) return;

        try {
            sessionStorage.setItem(KEY, JSON.stringify([...collapsed]));
        } catch {
            // Sin almacenamiento, lo plegado dura hasta salir de la página.
        }
    };

    const groups = () => [...region.querySelectorAll("tr[data-task]:has([data-toggle-task])")];

    const apply = () => {
        const hidden = new Set();

        region.querySelectorAll("tr[data-task]").forEach((row) => {
            const { task, parent } = row.dataset;
            const button = row.querySelector("[data-toggle-task]");

            // Las filas vienen en el orden del árbol: la de arriba ya se resolvió.
            row.hidden = parent !== undefined && (hidden.has(parent) || collapsed.has(parent));
            if (row.hidden) hidden.add(task);

            if (button) {
                button.hidden = false;
                button.setAttribute("aria-expanded", String(!collapsed.has(task)));
            }
        });

        const rows = groups();
        const open = rows.some((row) => !collapsed.has(row.dataset.task));

        all.hidden = rows.length === 0;
        all.dataset.open = String(open);
        all.querySelector("span").textContent = open ? "Plegar todo" : "Desplegar todo";
        all.querySelector("i").className = `bi bi-arrows-${open ? "collapse" : "expand"} me-1`;
        document.dispatchEvent(new CustomEvent("wd:rows"));
    };

    region.addEventListener("click", (event) => {
        const row = event.target.closest("[data-toggle-task]")?.closest("tr");

        if (!row) return;

        const { task } = row.dataset;

        if (!collapsed.delete(task)) collapsed.add(task);

        save();
        apply();
    });

    all.addEventListener("click", () => {
        const open = all.dataset.open === "true";

        collapsed.clear();
        if (open) groups().forEach((row) => collapsed.add(row.dataset.task));

        save();
        apply();
    });

    document.addEventListener("wd:content", (event) => {
        if (event.detail.root === region) apply();
    });

    apply();
}
