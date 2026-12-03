// Las pestañas del detalle de un ticket: Conversación, Archivos e Historial (docs/11,
// UI-005). Siguen el patrón de pestañas de ARIA: las flechas, Inicio y Fin pasan de una a
// otra, y la elegida queda en la dirección (`#archivos`), así que recargar o volver de otra
// pantalla deja la misma. Un enlace a algo de dentro (`#comentario-12`) abre su pestaña.
//
// Mejora progresiva: sin JavaScript las tres secciones se ven una debajo de otra, cada una
// con su título.

const root = document.querySelector("[data-tabs]");

if (root) {
    const tablist = root.querySelector("[role=tablist]");
    const tabs = [...tablist.querySelectorAll("[role=tab]")];
    const panels = tabs.map((tab) => document.getElementById(tab.getAttribute("aria-controls")));

    const select = (tab, { focus = false, remember = true } = {}) => {
        tabs.forEach((other, position) => {
            const selected = other === tab;

            other.setAttribute("aria-selected", String(selected));
            other.tabIndex = selected ? 0 : -1;
            panels[position].hidden = !selected;
        });

        if (focus) tab.focus();

        // Sin saltar en la página: solo se anota dónde se está.
        if (remember) history.replaceState(null, "", `#${tab.getAttribute("aria-controls")}`);
    };

    // La pestaña de un destino: la suya si es una pestaña, o la que lo contiene.
    const fromHash = () => {
        const id = decodeURIComponent(location.hash.slice(1));
        const target = id ? document.getElementById(id) : null;

        if (!target) return null;

        const position = panels.findIndex((panel) => panel === target || panel.contains(target));

        return position >= 0 ? { tab: tabs[position], target } : null;
    };

    tablist.hidden = false;
    root.classList.add("is-tabbed");

    tabs.forEach((tab, position) => {
        tab.addEventListener("click", () => select(tab));
        tab.addEventListener("keydown", (event) => {
            const moves = {
                ArrowRight: position + 1,
                ArrowLeft: position - 1,
                Home: 0,
                End: tabs.length - 1,
            };

            if (!(event.key in moves)) return;

            event.preventDefault();
            select(tabs[(moves[event.key] + tabs.length) % tabs.length], { focus: true });
        });
    });

    const open = () => {
        const found = fromHash();

        if (!found) {
            select(tabs[0], { remember: false });
            return;
        }

        select(found.tab, { remember: false });

        // Un destino dentro de la pestaña (un comentario recién publicado): se lleva a la vista.
        if (found.target !== panels[tabs.indexOf(found.tab)]) {
            found.target.scrollIntoView({ block: "center" });
        } else if (location.hash) {
            root.scrollIntoView({ block: "start" });
        }
    };

    open();
    window.addEventListener("hashchange", open);
}
