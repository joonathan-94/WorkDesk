// Las confirmaciones en un modal (docs/11, 22.1): resolver, cerrar, reabrir, eliminar,
// desactivar... sin salir de la página.
//
// Un enlace con `data-confirm-modal` lleva a una pantalla de confirmación de siempre. Con
// JavaScript, esa misma pantalla se pide al servidor y su formulario (el que lleva
// `data-confirm`) se muestra en un `<dialog>`: no hay una segunda versión que mantener. Al
// confirmar se envía el mismo formulario:
//
// - si el servidor lo guarda, responde adónde ir (`responses.py`, `register_fetch_redirects`)
//   y se navega a esa página, que muestra su aviso;
// - si falta algo (un motivo obligatorio) o alguien cambió el ticket, la pantalla vuelve
//   con el error y se muestra en el mismo modal;
// - cualquier otra cosa (sin permiso, un error del servidor) se resuelve como sin
//   JavaScript: se abre la pantalla o se envía el formulario de la forma normal.
//
// Con `data-confirm-modal="near"` el cuadro es pequeño y se abre junto al enlace: así se cambia
// un dato de una tarea sin salir de su vista. Si lo que hay que mostrar no cabe ahí, su formulario
// lleva `data-confirm-wide` (tasks/shifts.html) y el cuadro pasa a ser el normal.
//
// Un botón de un formulario GET sirve igual que un enlace: abre la dirección a la que iría, con lo
// que hay marcado en el formulario (projects/_selection.html).
//
// Antes de navegar avisa con `wd:navigate`: una vista que sabe renovarse sola
// (projects/live-view.js) lo cancela y no hace falta recargar.
//
// Mejora progresiva: sin JavaScript, el enlace abre la pantalla de confirmación.

const FETCH = { "X-WorkDesk-Fetch": "1" };
const PREFIX = "confirm-";
// Los atributos que nombran a otro elemento por su `id`.
const REFERENCES = ["for", "aria-describedby", "aria-labelledby", "aria-controls", "data-counter-for", "list"];

let dialog = null;
let opener = null;
let sending = false;

const build = () => {
    const element = document.createElement("dialog");

    element.className = "confirm-modal";
    element.setAttribute("aria-labelledby", "confirm-modal-title");
    element.innerHTML = `
        <div class="confirm-modal__header">
            <div class="confirm-modal__heading">
                <h2 class="confirm-modal__title" id="confirm-modal-title"></h2>
                <p class="confirm-modal__subtitle"></p>
            </div>
            <button class="btn-close" type="button" aria-label="Cerrar" data-modal-dismiss></button>
        </div>
        <div class="confirm-modal__body"></div>
    `;

    // Un clic en el fondo oscuro, fuera del cuadro, también cierra; pero solo si empezó
    // ahí: seleccionar texto dentro y soltar fuera no debe cerrar y perder lo escrito.
    let pressedOutside = false;

    element.addEventListener("pointerdown", (event) => {
        pressedOutside = event.target === element;
    });

    element.addEventListener("click", (event) => {
        const outside = event.target === element && pressedOutside;

        if (outside || event.target.closest("[data-modal-dismiss]")) {
            event.preventDefault();
            close();
        }
    });

    // Mientras se envía no se cierra con Escape: el resultado llegaría sin modal.
    element.addEventListener("cancel", (event) => {
        if (sending) event.preventDefault();
    });

    element.addEventListener("close", () => {
        element.querySelector(".confirm-modal__body").replaceChildren();
        sending = false;

        // El foco vuelve a quien abrió el modal o, si estaba en un menú que ya se cerró
        // («Más acciones»), al botón del menú.
        const visible = opener?.checkVisibility?.() ?? true;

        (visible ? opener : opener?.closest("details")?.querySelector("summary"))?.focus();
        opener = null;
    });

    document.body.append(element);

    return element;
};

const close = () => {
    if (!sending) dialog?.close();
};

// `navigate` y `redirectTarget` están también en file-drop.js, a propósito: un script no
// importa a otro, porque la dirección del importado no llevaría la huella de su contenido
// (`static_assets.py`) y el navegador lo volvería a pedir en cada página.
//
// Va a la página de destino. Si solo cambia el ancla (`/tickets/12#archivos` estando ya en
// esa dirección), el navegador no recargaría: se fija la dirección y se recarga, para que
// la página muestre lo nuevo y su aviso.
const navigate = (href) => {
    const asked = new CustomEvent("wd:navigate", { cancelable: true, detail: { href, opener } });

    if (!document.dispatchEvent(asked)) {
        sending = false;
        dialog.close();
        return;
    }

    const sameDocument = href.split("#")[0] === window.location.href.split("#")[0];

    if (sameDocument && href.includes("#")) {
        history.replaceState(null, "", href);
        window.location.reload();
    } else {
        window.location.assign(href);
    }
};

// La dirección a la que manda el servidor, si respondió con ella y es de WorkDesk.
const redirectTarget = async (response) => {
    if (!response.ok || !response.headers.get("Content-Type")?.includes("application/json")) {
        return null;
    }

    try {
        const target = new URL((await response.json()).redirect, window.location.href);

        return target.origin === window.location.origin ? target.href : null;
    } catch {
        return null;
    }
};

// Los `id` del contenido llevan un prefijo, y también lo que los nombra: la página de fondo
// puede tener un campo con el mismo `id` (el texto del compositor), y una etiqueta o un
// contador apuntarían al equivocado.
const isolateIds = (root) => {
    const ids = new Set([...root.querySelectorAll("[id]")].map((element) => element.id));

    root.querySelectorAll("[id]").forEach((element) => {
        element.id = PREFIX + element.id;
    });

    REFERENCES.forEach((name) => {
        root.querySelectorAll(`[${name}]`).forEach((element) => {
            const value = element.getAttribute(name)
                .split(/\s+/)
                .map((id) => (ids.has(id) ? PREFIX + id : id))
                .join(" ");

            element.setAttribute(name, value);
        });
    });
};

// Los scripts de la pantalla que esta página todavía no cargó (el motivo de espera, por
// ejemplo). Los que ya están no se vuelven a ejecutar: el navegador los recuerda por su URL.
const loadScripts = async (page) => {
    const loaded = new Set(
        [...document.querySelectorAll("script[type=module][src]")].map((script) => script.src),
    );
    const missing = [...page.querySelectorAll("script[type=module][src]")]
        .map((script) => new URL(script.getAttribute("src"), window.location.href).href)
        .filter((src) => !loaded.has(src));

    await Promise.all(missing.map((src) => import(src).catch(() => undefined)));
};

const firstField = (root) =>
    root.querySelector(".is-invalid") ??
    root.querySelector("[autofocus]") ??
    root.querySelector("textarea, select, input:not([type=hidden]):not([type=checkbox]):not([type=radio])") ??
    root.querySelector("[data-modal-dismiss]");

// Junto al enlace que lo abrió, debajo o, si no cabe, encima. En el celular, donde siempre.
const place = () => {
    const near = opener?.dataset.confirmModal === "near" && !dialog.querySelector("[data-confirm-wide]");

    dialog.classList.toggle("confirm-modal--near", near);
    dialog.style.removeProperty("left");
    dialog.style.removeProperty("top");

    if (!near || window.matchMedia("(max-width: 575.98px)").matches) return;

    const anchor = opener.getBoundingClientRect();
    const below = anchor.bottom + 6;
    const top = below + dialog.offsetHeight > window.innerHeight - 8 ? anchor.top - dialog.offsetHeight - 6 : below;

    dialog.style.left = `${Math.max(8, Math.min(anchor.left, window.innerWidth - dialog.offsetWidth - 8))}px`;
    dialog.style.top = `${Math.max(8, top)}px`;
};

// Pone en el modal el formulario de una pantalla de confirmación. Devuelve `false` si la
// página no lo trae.
const show = async (html) => {
    const page = new DOMParser().parseFromString(html, "text/html");
    const form = page.querySelector("form[data-confirm]");

    if (!form) return false;

    const content = document.importNode(form, true);
    const body = dialog.querySelector(".confirm-modal__body");

    isolateIds(content);
    dialog.querySelector(".confirm-modal__title").textContent =
        page.querySelector(".page-title")?.textContent.trim() ?? "";

    const subtitle = page.querySelector(".page-description")?.textContent.trim() ?? "";
    const subtitleElement = dialog.querySelector(".confirm-modal__subtitle");

    subtitleElement.textContent = subtitle;
    subtitleElement.hidden = subtitle === "";
    body.replaceChildren(content);
    sending = false;

    await loadScripts(page);
    document.dispatchEvent(new CustomEvent("wd:content", { detail: { root: content } }));

    if (!dialog.open) dialog.showModal();

    place();

    firstField(content)?.focus();

    return true;
};

const address = (element) => {
    if (element.href) return element.href;

    const url = new URL(element.formAction);

    url.search = new URLSearchParams(new FormData(element.form));

    return url.href;
};

const open = async (link) => {
    const href = address(link);

    dialog ??= build();
    opener = link;
    link.setAttribute("aria-busy", "true");

    // Un menú «Más acciones» abierto se cierra: la acción elegida pasa al modal.
    link.closest("details[open]")?.removeAttribute("open");

    try {
        const response = await fetch(href, { headers: FETCH, credentials: "same-origin" });
        const target = await redirectTarget(response.clone());

        // La acción ya no corresponde (el ticket cambió): el servidor manda al detalle con
        // un aviso, y se va allí.
        if (target) {
            navigate(target);
            return;
        }

        if (!response.ok || !(await show(await response.text()))) {
            window.location.assign(href);
        }
    } catch {
        window.location.assign(href);
    } finally {
        link.removeAttribute("aria-busy");
    }
};

// `submit-feedback.js` ya marcó el botón («Procesando…») y evita el doble envío. Este oyente
// está en `window`, así que corre después: si el envío fue cancelado (era el segundo), no
// hace nada.
const submit = async (form, submitter) => {
    sending = true;

    try {
        const response = await fetch(form.action, {
            method: "POST",
            body: new FormData(form, submitter ?? null),
            headers: FETCH,
            credentials: "same-origin",
        });
        // Si la respuesta llegó de otra dirección, el servidor ya guardó y `fetch` siguió la
        // redirección por su cuenta (no debería: se pide como dato). Nunca se reenvía.
        const target = (await redirectTarget(response.clone())) ?? (response.redirected ? response.url : null);

        if (target) {
            navigate(target);
            return;
        }

        // Un error del formulario o un conflicto: la pantalla vuelve con el mensaje.
        if (response.ok && (await show(await response.text()))) return;
    } catch {
        // Sin conexión: el envío normal mostrará qué pasa.
    }

    // Lo demás, como sin JavaScript. Es seguro repetirlo: un envío rechazado no hizo nada
    // (si se guarda, el servidor siempre responde con una redirección).
    sending = false;
    HTMLFormElement.prototype.submit.call(form);
};

document.addEventListener("click", (event) => {
    const link = event.target.closest("a[data-confirm-modal], button[data-confirm-modal]");

    if (!link || event.defaultPrevented || event.button !== 0) return;
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    if (dialog?.open || link.hasAttribute("aria-busy")) {
        event.preventDefault();
        return;
    }

    event.preventDefault();
    open(link);
});

window.addEventListener("submit", (event) => {
    const form = event.target;

    if (!dialog?.open || !dialog.contains(form) || event.defaultPrevented) return;

    event.preventDefault();
    submit(form, event.submitter);
});
