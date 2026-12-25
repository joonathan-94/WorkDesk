// Los atajos de teclado de la Lista, el Tablero y la Tabla (docs/06, RN-201). La ayuda que abre «?»
// está en projects/_shortcuts.html.
//
// Se comparan con el carácter escrito y no con la tecla, así que valen en cualquier teclado. No
// hacen nada mientras se escribe, con un cuadro abierto ni junto a Ctrl, Alt o Cmd: esas
// combinaciones son del navegador. Quien los desactiva en «Mi cuenta» no recibe este script.

const region = document.querySelector("[data-live]");
const help = document.querySelector("[data-shortcuts]");

if (region && help) {
    const TYPING = "textarea, select, input:not([type=checkbox], [type=radio])";
    const button = document.querySelector("[data-shortcuts-open]");

    // El número de la última tarea en la que se estuvo: la vista pudo renovarse.
    let last = null;

    const links = () => [...region.querySelectorAll("a[data-open-task]")].filter((link) => link.checkVisibility());
    const here = () => document.activeElement?.closest("[data-task]")?.dataset.task ?? last;

    const move = (step) => {
        const all = links();
        const now = all.findIndex((link) => link.dataset.openTask === here());
        const next = all[now === -1 ? 0 : Math.min(Math.max(now + step, 0), all.length - 1)];

        next?.focus();
        next?.scrollIntoView({ block: "nearest", inline: "nearest" });
    };

    const create = () => {
        const field = region.querySelector(".quick-add__input");

        // Con carriles no hay dónde escribir: se abre el formulario completo.
        if (field) field.focus();
        else document.querySelector("[data-new-task]")?.click();
    };

    const search = () => document.querySelector("#q").select();
    const select = () => region.querySelector(`[data-task="${here()}"] input[name="tarea"]`)?.click();
    const open = () => help.showModal();

    const ACTIONS = { c: create, "/": search, j: () => move(1), k: () => move(-1), x: select, "?": open };

    region.addEventListener("focusin", (event) => {
        last = event.target.closest("[data-task]")?.dataset.task ?? last;
    });

    document.addEventListener("keydown", (event) => {
        // Con Bloq Mayús también. El autocompletado del navegador envía un evento sin tecla.
        const action = ACTIONS[event.key?.toLowerCase()];

        if (!action || event.defaultPrevented || event.ctrlKey || event.altKey || event.metaKey) return;
        if (event.target.closest?.(TYPING) || event.target.isContentEditable) return;
        if (document.querySelector("dialog[open]")) return;

        // El carácter no debe terminar escrito en el campo al que se va.
        event.preventDefault();
        action();
    });

    help.addEventListener("click", (event) => {
        if (event.target === help || event.target.closest("[data-shortcuts-close]")) help.close();
    });

    button.addEventListener("click", open);
    button.hidden = false;
}
