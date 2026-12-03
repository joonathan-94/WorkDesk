// Subir archivos (macro `file_drop`, docs/11, 21.2).
//
// - Se pueden soltar archivos en la zona o elegirlos; en un celular, también tomar una foto.
// - Antes de enviar se comprueba lo mismo que comprobará el servidor (tipo, tamaño y
//   cantidad por envío) para avisar al momento, sin esperar la subida. El servidor vuelve a
//   comprobarlo todo: esto solo ahorra una espera.
// - La lista de los elegidos permite quitar uno sin empezar de nuevo.
// - Al enviar, una barra muestra el progreso real de la subida (XMLHttpRequest, que lo
//   informa; fetch no). Cuando termina, se navega a la página a la que manda el servidor,
//   igual que en un envío normal; si el servidor lo rechaza, se repite de la forma normal,
//   que muestra el error.
//
// Mejora progresiva: sin JavaScript queda el campo de archivos nativo y el envío normal.

const KIND_ICONS = {
    image: "file-earmark-image",
    archive: "file-earmark-zip",
    pdf: "file-earmark-pdf",
    document: "file-earmark-text",
};
const IMAGE = new Set(["png", "jpg", "jpeg", "gif", "webp"]);
const ARCHIVE = new Set(["zip", "7z", "rar", "tar", "gz", "tgz", "bz2", "xz", "zst"]);

const extensionOf = (name) => (name.includes(".") ? name.split(".").pop().toLowerCase() : "");

const iconFor = (name) => {
    const extension = extensionOf(name);

    if (IMAGE.has(extension)) return KIND_ICONS.image;
    if (ARCHIVE.has(extension)) return KIND_ICONS.archive;
    if (extension === "pdf") return KIND_ICONS.pdf;

    return KIND_ICONS.document;
};

// El mismo formato que `format_size` del servidor: KB hacia arriba, MB con un decimal.
const formatSize = (bytes) => {
    if (bytes < 1024 * 1024) return `${Math.max(1, Math.ceil(bytes / 1024))} KB`;

    return `${(Math.floor((bytes / (1024 * 1024)) * 10) / 10).toLocaleString("es")} MB`;
};

// La dirección a la que el servidor mandaría después de guardar, si respondió con ella y es
// de WorkDesk; si no, `null`.
const redirectTarget = (request) => {
    if (request.status !== 200 || !request.getResponseHeader("Content-Type")?.includes("application/json")) {
        return null;
    }

    try {
        const target = new URL(JSON.parse(request.responseText).redirect, window.location.href);

        return target.origin === window.location.origin ? target : null;
    } catch {
        return null;
    }
};

// `navigate` y `redirectTarget` están también en confirm-modal.js, a propósito: un script no
// importa a otro, porque la dirección del importado no llevaría la huella de su contenido
// (`static_assets.py`) y el navegador lo volvería a pedir en cada página.
//
// Va a la página de destino. Si solo cambia el ancla (`/tickets/12#archivos` estando ya en
// esa dirección), el navegador no recargaría: se fija la dirección y se recarga, para que
// la página muestre lo nuevo y su aviso.
const navigate = (href) => {
    const sameDocument = href.split("#")[0] === window.location.href.split("#")[0];

    if (sameDocument && href.includes("#")) {
        history.replaceState(null, "", href);
        window.location.reload();
    } else {
        window.location.assign(href);
    }
};

const sameFile = (a, b) => a.name === b.name && a.size === b.size && a.lastModified === b.lastModified;

const setUp = (root) => {
    const input = root.querySelector(".file-drop__input");
    const camera = root.querySelector("[data-file-camera]");
    const list = root.querySelector("[data-file-list]");
    const error = root.querySelector("[data-file-error]");
    const progress = root.querySelector("[data-file-progress]");
    const bar = root.querySelector("[data-file-progress-bar]");
    const progressText = root.querySelector("[data-file-progress-text]");
    const zone = root.querySelector(".file-drop__zone");
    const form = input.form;
    const maxFiles = Number(root.dataset.maxFiles);
    const maxBytes = Number(root.dataset.maxBytes);
    const allowed = new Set(root.dataset.extensions.split(","));
    let files = [];

    root.classList.add("is-enhanced");

    const showErrors = (messages) => {
        error.hidden = messages.length === 0;
        error.replaceChildren(...messages.map((text) => Object.assign(document.createElement("div"), { textContent: text })));
    };

    // El campo real (el que se envía) siempre lleva exactamente la lista de la pantalla.
    const sync = () => {
        const transfer = new DataTransfer();

        files.forEach((file) => transfer.items.add(file));
        input.files = transfer.files;
        render();
    };

    const render = () => {
        list.replaceChildren(
            ...files.map((file, index) => {
                const item = document.createElement("li");
                const icon = document.createElement("i");
                const name = document.createElement("span");
                const size = document.createElement("span");
                const remove = document.createElement("button");

                item.className = "file-drop__item";
                icon.className = `bi bi-${iconFor(file.name)} file-drop__item-icon`;
                icon.setAttribute("aria-hidden", "true");
                name.className = "file-drop__item-name";
                name.textContent = file.name;
                size.className = "file-drop__item-size";
                size.textContent = formatSize(file.size);
                remove.type = "button";
                remove.className = "btn btn-sm btn-link file-drop__remove";
                remove.textContent = "Quitar";
                remove.setAttribute("aria-label", `Quitar ${file.name}`);
                remove.addEventListener("click", () => {
                    files.splice(index, 1);
                    showErrors([]);
                    sync();
                    input.focus();
                });

                item.append(icon, name, size, remove);

                return item;
            }),
        );
        root.classList.toggle("has-files", files.length > 0);
    };

    const add = (incoming) => {
        const messages = [];

        for (const file of incoming) {
            if (files.some((chosen) => sameFile(chosen, file))) continue;

            if (!allowed.has(extensionOf(file.name))) {
                messages.push(`«${file.name}»: ese tipo de archivo no está permitido.`);
            } else if (file.size > maxBytes) {
                messages.push(`«${file.name}» supera el tamaño máximo de ${formatSize(maxBytes)}.`);
            } else if (file.size === 0) {
                messages.push(`«${file.name}» está vacío.`);
            } else if (files.length >= maxFiles) {
                messages.push(`Se pueden subir hasta ${maxFiles} archivos a la vez: «${file.name}» quedó fuera.`);
            } else {
                files.push(file);
            }
        }

        showErrors(messages);
        sync();
    };

    input.addEventListener("change", () => {
        // El campo nativo reemplaza su selección: se suma a la lista que ya había.
        const chosen = [...input.files];

        files = files.filter((file) => !chosen.some((other) => sameFile(other, file)));
        add(chosen);
    });

    camera?.addEventListener("change", () => {
        add([...camera.files]);
        camera.value = "";
    });

    root.querySelector("[data-file-pick]").addEventListener("click", () => input.click());

    // Arrastrar y soltar en toda la zona.
    let depth = 0;

    zone.addEventListener("dragenter", (event) => {
        if (!event.dataTransfer?.types.includes("Files")) return;

        event.preventDefault();
        depth += 1;
        root.classList.add("is-dragover");
    });

    zone.addEventListener("dragover", (event) => {
        if (event.dataTransfer?.types.includes("Files")) event.preventDefault();
    });

    zone.addEventListener("dragleave", () => {
        depth = Math.max(0, depth - 1);
        if (depth === 0) root.classList.remove("is-dragover");
    });

    zone.addEventListener("drop", (event) => {
        event.preventDefault();
        depth = 0;
        root.classList.remove("is-dragover");
        add([...event.dataTransfer.files]);
    });

    // El envío con progreso: solo si hay archivos (sin ellos, el envío normal es igual de rápido).
    form?.addEventListener("submit", (event) => {
        if (files.length === 0 || form.dataset.submitting) return;

        event.preventDefault();
        form.dataset.submitting = "true";

        const button = event.submitter ?? form.querySelector("[type=submit]");

        if (button instanceof HTMLButtonElement) {
            button.classList.add("is-busy");
            button.setAttribute("aria-disabled", "true");
            button.replaceChildren(
                Object.assign(document.createElement("span"), { className: "spinner-border spinner-border-sm" }),
                " Subiendo…",
            );
        }

        const request = new XMLHttpRequest();
        const meter = progress.querySelector("[role=progressbar]");

        progress.hidden = false;
        request.upload.addEventListener("progress", (step) => {
            if (!step.lengthComputable) return;

            const percent = Math.round((step.loaded / step.total) * 100);

            bar.style.setProperty("width", `${percent}%`);
            meter.setAttribute("aria-valuenow", String(percent));
            progressText.textContent = percent < 100 ? `Subiendo… ${percent} %` : "Procesando…";
        });

        // Sin conexión, cortado a medias o rechazado: se envía de la forma normal, que muestra
        // qué pasó. Es seguro repetirlo: un envío rechazado no guardó nada (si se guarda, el
        // servidor siempre responde con una redirección).
        const submitNormally = () => {
            delete form.dataset.submitting;
            HTMLFormElement.prototype.submit.call(form);
        };

        // Guardado: el servidor dice adónde ir (`responses.py`, `register_fetch_redirects`) y
        // se navega de verdad, así esa página muestra su aviso y sus scripts arrancan.
        request.addEventListener("load", () => {
            // Si la respuesta llegó de otra dirección, el servidor ya guardó y la petición
            // siguió la redirección por su cuenta (no debería: se pide como dato). Nunca se
            // reenvía: se va a esa página.
            const followed = request.responseURL.split("#")[0] !== new URL(form.action, window.location.href).href;
            const target = redirectTarget(request) ?? (followed ? new URL(request.responseURL) : null);

            if (!target) {
                submitNormally();
                return;
            }

            if (!target.hash && form.dataset.returnHash) target.hash = form.dataset.returnHash;

            navigate(target.href);
        });

        request.addEventListener("error", submitNormally);

        request.open("POST", form.action);
        request.setRequestHeader("X-WorkDesk-Fetch", "1");
        request.send(new FormData(form, button instanceof HTMLButtonElement ? button : null));
    });
};

document.querySelectorAll("[data-file-drop]").forEach(setUp);
