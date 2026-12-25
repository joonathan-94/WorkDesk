// Una tarea abierta sobre la vista, sin perder el lugar (docs/11, 41.1 ter, maqueta 19).
//
// Un enlace con `data-open-task` lleva a la página de la tarea. Con JavaScript se pide su versión
// para el panel (`/tasks/<n>/panel`) y se muestra al lado. La dirección recuerda cuál está
// abierta (`#tarea-12`): recargar o compartirla la abre otra vez. Lo que se cambia dentro lo envía
// live-view.js; cuando la vista se renueva, el panel también.
//
// En el celular ocupa toda la pantalla y lo de atrás queda inerte.

const region = document.querySelector("[data-live]");

if (region) {
    const HASH = /^#tarea-(\d+)$/;
    const phone = window.matchMedia("(max-width: 767.98px)");
    const panel = document.createElement("aside");

    let current = null;
    // Lo escrito en el comentario sobrevive a un cambio en otra parte del panel.
    let keepDraft = true;

    panel.className = "task-panel";
    panel.setAttribute("role", "dialog");
    panel.setAttribute("aria-labelledby", "task-panel-title");
    panel.dataset.livePanel = "";
    panel.hidden = true;
    document.body.append(panel);

    const behind = () => document.querySelectorAll(".app-sidebar, .app-topbar, .app-content");

    const covered = () => {
        behind().forEach((element) => {
            element.inert = current !== null && phone.matches;
        });
    };

    const mark = () => {
        region.querySelectorAll(".is-open").forEach((element) => element.classList.remove("is-open"));
        region.querySelector(`[data-task="${current}"]`)?.classList.add("is-open");
    };

    const remember = (hash) =>
        history.replaceState(null, "", window.location.pathname + window.location.search + hash);

    const close = () => {
        const opener = region.querySelector(`[data-open-task="${current}"]`);

        current = null;
        panel.hidden = true;
        panel.replaceChildren();
        document.body.classList.remove("has-task-panel");
        remember("");
        covered();
        mark();
        (opener ?? region).focus();
    };

    const load = async (id) => {
        const response = await fetch(region.dataset.panelUrl.replace("/tasks/0/", `/tasks/${id}/`), {
            headers: { "X-WorkDesk-Fetch": "1" },
            credentials: "same-origin",
            cache: "no-store",
        });

        // Un JSON aquí es una redirección: la sesión terminó.
        if (!response.ok || !response.headers.get("Content-Type")?.includes("text/html")) return null;

        return new DOMParser().parseFromString(await response.text(), "text/html").body;
    };

    const fill = (body) => {
        panel.replaceChildren(...document.importNode(body, true).childNodes);
        document.dispatchEvent(new CustomEvent("wd:content", { detail: { root: panel } }));
    };

    const open = async (id) => {
        const before = current;

        current = id;

        const body = await load(id).catch(() => null);

        // Mientras cargaba se abrió otra.
        if (current !== id) return;

        if (!body) {
            current = before;
            window.location.assign(region.dataset.panelUrl.split("/0/")[0] + `/${id}`);
            return;
        }

        fill(body);
        panel.hidden = false;
        document.body.classList.add("has-task-panel");
        remember(`#tarea-${id}`);
        covered();
        mark();
        panel.querySelector("#task-panel-title").focus();
    };

    const reload = async () => {
        const id = current;
        const body = await load(id).catch(() => null);

        if (current !== id) return;

        if (!body) {
            close();
            return;
        }

        const focused = panel.contains(document.activeElement);
        const key = document.activeElement?.closest("[data-focus-key]")?.dataset.focusKey;
        const draft = keepDraft ? panel.querySelector("[data-keep]")?.value : "";
        const top = panel.querySelector("[data-keep-scroll]").scrollTop;

        keepDraft = true;
        fill(body);
        panel.querySelector("[data-keep-scroll]").scrollTop = top;

        if (draft && panel.querySelector("[data-keep]")) panel.querySelector("[data-keep]").value = draft;

        if (focused) {
            const again = key && panel.querySelector(`[data-focus-key="${CSS.escape(key)}"]`);

            (again || panel.querySelector("#task-panel-title")).focus({ preventScroll: true });
        }
    };

    document.addEventListener("click", (event) => {
        if (event.target.closest("[data-close-panel]")) {
            close();
            return;
        }

        const link = event.target.closest("a[data-open-task]");

        if (!link || event.defaultPrevented || event.button !== 0) return;
        if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;

        event.preventDefault();
        open(link.dataset.openTask);
    });

    document.addEventListener("keydown", (event) => {
        // Escape cierra primero lo que esté encima: un modal o un menú.
        if (event.key !== "Escape" || current === null || event.defaultPrevented) return;
        if (document.querySelector("dialog[open], details.action-menu[open]")) return;

        close();
    });

    panel.addEventListener("submit", (event) => {
        if (event.target.querySelector("[data-keep]")) keepDraft = false;
    });

    document.addEventListener("wd:live-failed", () => {
        keepDraft = true;
    });

    document.addEventListener("wd:content", (event) => {
        if (event.detail.root !== region || current === null) return;

        mark();
        reload();
    });

    phone.addEventListener("change", covered);

    const asked = window.location.hash.match(HASH);

    if (asked) open(asked[1]);
}
