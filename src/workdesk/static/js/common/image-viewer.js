// Visor de imágenes de un ticket (docs/11, 21.3): una ventana a pantalla completa con
// zoom (botones, rueda y pellizco, de 0,25× a 8×), desplazamiento con borde elástico,
// rotación, anterior y siguiente (flechas, deslizar o la tira de miniaturas), la
// información del archivo y la descarga del original. Sin librerías: `<dialog>` nativo.
//
// Se abre desde cualquier enlace con `data-viewer` (su `href` es la descarga y su
// `data-preview`, la imagen). Los enlaces con el mismo `data-viewer` forman la galería.
// Sin JavaScript, el enlace descarga la imagen.

const MIN_ZOOM = 0.25;
const MAX_ZOOM = 8;
const STEP = 1.25;
const SWIPE = 60;

const clamp = (value, min, max) => Math.min(max, Math.max(min, value));

const button = (label, icon, action) => {
    const element = document.createElement("button");

    element.type = "button";
    element.className = "viewer__button";
    element.dataset.action = action;
    element.setAttribute("aria-label", label);
    element.title = label;
    element.innerHTML = `<i class="bi bi-${icon}" aria-hidden="true"></i>`;

    return element;
};

const build = () => {
    const dialog = document.createElement("dialog");

    dialog.className = "viewer";
    dialog.setAttribute("aria-label", "Vista de la imagen");
    dialog.innerHTML = `
        <div class="viewer__bar">
            <div class="viewer__info">
                <p class="viewer__name"></p>
                <p class="viewer__meta"></p>
            </div>
            <div class="viewer__tools"></div>
        </div>
        <div class="viewer__stage">
            <img class="viewer__image" alt="" draggable="false">
        </div>
        <p class="viewer__count visually-hidden" aria-live="polite"></p>
        <div class="viewer__strip" role="group" aria-label="Imágenes del ticket"></div>
    `;

    const tools = dialog.querySelector(".viewer__tools");
    const download = document.createElement("a");

    download.className = "viewer__button";
    download.setAttribute("aria-label", "Descargar el original");
    download.title = "Descargar el original";
    download.innerHTML = '<i class="bi bi-download" aria-hidden="true"></i>';

    tools.append(
        button("Alejar (−)", "zoom-out", "zoom-out"),
        button("Acercar (+)", "zoom-in", "zoom-in"),
        button("Girar a la izquierda", "arrow-counterclockwise", "rotate-left"),
        button("Girar a la derecha (R)", "arrow-clockwise", "rotate-right"),
        button("Restablecer (0)", "aspect-ratio", "reset"),
        download,
        button("Cerrar (Esc)", "x-lg", "close"),
    );

    const previous = button("Imagen anterior (←)", "chevron-left", "previous");
    const next = button("Imagen siguiente (→)", "chevron-right", "next");

    previous.classList.add("viewer__nav", "viewer__nav--previous");
    next.classList.add("viewer__nav", "viewer__nav--next");
    dialog.querySelector(".viewer__stage").append(previous, next);
    document.body.append(dialog);

    return dialog;
};

let dialog;
let items = [];
let index = 0;
let opener = null;
const view = { zoom: 1, rotation: 0, x: 0, y: 0 };

const image = () => dialog.querySelector(".viewer__image");

const apply = (animate = false) => {
    const img = image();

    img.classList.toggle("is-settling", animate);
    img.style.setProperty(
        "transform",
        `translate(${view.x}px, ${view.y}px) rotate(${view.rotation}deg) scale(${view.zoom})`,
    );
    dialog.classList.toggle("is-zoomed", view.zoom > 1);
};

// Hasta dónde se puede mover la imagen ampliada: lo que sobresale de la pantalla.
const limits = () => {
    const img = image();
    const stage = dialog.querySelector(".viewer__stage");
    const turned = Math.abs(view.rotation % 180) === 90;
    const width = (turned ? img.offsetHeight : img.offsetWidth) * view.zoom;
    const height = (turned ? img.offsetWidth : img.offsetHeight) * view.zoom;

    return {
        x: Math.max(0, (width - stage.clientWidth) / 2),
        y: Math.max(0, (height - stage.clientHeight) / 2),
    };
};

// El borde elástico: al soltar, la imagen vuelve suave a donde se puede ver.
const settle = () => {
    const { x, y } = limits();

    view.x = clamp(view.x, -x, x);
    view.y = clamp(view.y, -y, y);
    apply(true);
};

const reset = () => {
    Object.assign(view, { zoom: 1, rotation: 0, x: 0, y: 0 });
    apply(true);
};

const zoomTo = (zoom) => {
    view.zoom = clamp(zoom, MIN_ZOOM, MAX_ZOOM);

    if (view.zoom <= 1) {
        view.x = 0;
        view.y = 0;
    }

    settle();
};

const show = (position) => {
    index = (position + items.length) % items.length;

    const item = items[index];
    const img = image();

    img.src = item.dataset.preview;
    img.alt = item.dataset.name ?? "";
    dialog.querySelector(".viewer__name").textContent = item.dataset.name ?? "";
    dialog.querySelector(".viewer__meta").textContent = item.dataset.meta ?? "";
    dialog.querySelector(".viewer__count").textContent = `Imagen ${index + 1} de ${items.length}: ${item.dataset.name ?? ""}`;
    dialog.querySelector("a.viewer__button").href = item.href;
    dialog.classList.toggle("has-many", items.length > 1);
    dialog.querySelectorAll(".viewer__thumb").forEach((thumb, position) => {
        thumb.setAttribute("aria-current", String(position === index));
    });
    Object.assign(view, { zoom: 1, rotation: 0, x: 0, y: 0 });
    apply();
};

const fillStrip = () => {
    const strip = dialog.querySelector(".viewer__strip");

    strip.replaceChildren(
        ...items.map((item, position) => {
            const thumb = document.createElement("button");
            const img = document.createElement("img");

            thumb.type = "button";
            thumb.className = "viewer__thumb";
            thumb.setAttribute("aria-label", `Ver ${item.dataset.name ?? `la imagen ${position + 1}`}`);
            img.src = item.dataset.preview;
            img.alt = "";
            img.loading = "lazy";
            thumb.append(img);
            thumb.addEventListener("click", () => show(position));

            return thumb;
        }),
    );
};

const open = (link) => {
    dialog ??= setUpDialog();

    const group = link.dataset.viewer;
    const seen = new Set();

    // La misma imagen puede estar en la conversación y en la pestaña Archivos: una vez.
    items = [...document.querySelectorAll(`[data-viewer="${CSS.escape(group)}"]`)].filter((item) => {
        if (seen.has(item.href)) return false;
        seen.add(item.href);

        return true;
    });
    opener = link;
    fillStrip();
    show(Math.max(0, items.findIndex((item) => item.href === link.href)));
    dialog.showModal();
};

const setUpDialog = () => {
    const element = build();
    const stage = element.querySelector(".viewer__stage");
    const pointers = new Map();
    let pinch = null;
    let drag = null;

    dialog = element;

    element.addEventListener("click", (event) => {
        const action = event.target.closest("[data-action]")?.dataset.action;

        if (action === "zoom-in") zoomTo(view.zoom * STEP);
        else if (action === "zoom-out") zoomTo(view.zoom / STEP);
        else if (action === "rotate-left") (view.rotation -= 90), settle();
        else if (action === "rotate-right") (view.rotation += 90), settle();
        else if (action === "reset") reset();
        else if (action === "previous") show(index - 1);
        else if (action === "next") show(index + 1);
        else if (action === "close") element.close();
        // Un clic en el fondo oscuro (fuera de la imagen y los controles) cierra.
        else if (event.target === stage && view.zoom <= 1) element.close();
    });

    element.addEventListener("keydown", (event) => {
        const keys = {
            ArrowLeft: () => show(index - 1),
            ArrowRight: () => show(index + 1),
            "+": () => zoomTo(view.zoom * STEP),
            "=": () => zoomTo(view.zoom * STEP),
            "-": () => zoomTo(view.zoom / STEP),
            0: reset,
            r: () => ((view.rotation += 90), settle()),
            R: () => ((view.rotation -= 90), settle()),
        };

        if (keys[event.key] && !event.ctrlKey && !event.metaKey) {
            event.preventDefault();
            keys[event.key]();
        }
    });

    element.addEventListener("close", () => {
        image().removeAttribute("src");
        // Chromium y Firefox ya devuelven el foco al cerrar un `<dialog>`, pero al enlace solo
        // si tenía el foco al abrir: Safari no lo da al pulsar un enlace. Se hace explícito.
        opener?.focus();
    });

    stage.addEventListener(
        "wheel",
        (event) => {
            event.preventDefault();
            zoomTo(view.zoom * (event.deltaY < 0 ? 1.15 : 1 / 1.15));
        },
        { passive: false },
    );

    stage.addEventListener("dblclick", () => zoomTo(view.zoom > 1 ? 1 : 2));

    stage.addEventListener("pointerdown", (event) => {
        if (event.target.closest("button")) return;

        stage.setPointerCapture(event.pointerId);
        pointers.set(event.pointerId, { x: event.clientX, y: event.clientY });

        if (pointers.size === 2) {
            const [a, b] = [...pointers.values()];

            pinch = { distance: Math.hypot(a.x - b.x, a.y - b.y), zoom: view.zoom };
            drag = null;
        } else {
            drag = { x: event.clientX, y: event.clientY, startX: view.x, startY: view.y, moved: 0 };
        }
    });

    stage.addEventListener("pointermove", (event) => {
        if (!pointers.has(event.pointerId)) return;

        pointers.set(event.pointerId, { x: event.clientX, y: event.clientY });

        if (pinch && pointers.size === 2) {
            const [a, b] = [...pointers.values()];

            view.zoom = clamp(pinch.zoom * (Math.hypot(a.x - b.x, a.y - b.y) / pinch.distance), MIN_ZOOM, MAX_ZOOM);
            apply();
        } else if (drag) {
            const dx = event.clientX - drag.x;
            const dy = event.clientY - drag.y;

            drag.moved = Math.max(drag.moved, Math.hypot(dx, dy));

            if (view.zoom > 1) {
                // Más allá del borde, la imagen se resiste (se mueve a un tercio).
                const { x, y } = limits();
                const freeX = drag.startX + dx;
                const freeY = drag.startY + dy;

                view.x = Math.abs(freeX) > x ? Math.sign(freeX) * (x + (Math.abs(freeX) - x) / 3) : freeX;
                view.y = Math.abs(freeY) > y ? Math.sign(freeY) * (y + (Math.abs(freeY) - y) / 3) : freeY;
                apply();
            }
        }
    });

    const release = (event) => {
        if (!pointers.has(event.pointerId)) return;

        pointers.delete(event.pointerId);

        if (pinch) {
            if (pointers.size < 2) {
                pinch = null;
                settle();
            }

            return;
        }

        if (drag && view.zoom <= 1 && items.length > 1) {
            const dx = event.clientX - drag.x;

            // Deslizar con la imagen sin ampliar pasa a la anterior o la siguiente.
            if (Math.abs(dx) > SWIPE) show(index + (dx < 0 ? 1 : -1));
        } else if (drag && view.zoom > 1) {
            settle();
        }

        drag = null;
    };

    stage.addEventListener("pointerup", release);
    stage.addEventListener("pointercancel", release);

    return element;
};

document.addEventListener("click", (event) => {
    const link = event.target.closest("a[data-viewer]");

    if (!link || event.ctrlKey || event.metaKey || event.shiftKey || event.button !== 0) return;

    event.preventDefault();
    open(link);
});
