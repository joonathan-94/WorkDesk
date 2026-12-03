// Subir archivos (macro `file_drop`, docs/11, 21.2).
//
// - Se pueden soltar archivos en la zona o elegirlos; en un celular, también tomar una foto.
// - Antes de enviar se comprueba lo mismo que comprobará el servidor (tipo, tamaño y
//   cantidad por envío) para avisar al momento, sin esperar la subida. El servidor vuelve a
//   comprobarlo todo: esto solo ahorra una espera.
// - La lista de los elegidos permite quitar uno sin empezar de nuevo.
// - Al enviar, una barra muestra el progreso real de la subida (XMLHttpRequest, que lo
//   informa; fetch no). Cuando termina, la página que respondió el servidor reemplaza a
//   esta, igual que en un envío normal (con sus avisos y errores).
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

        // La respuesta es la página a la que el servidor habría llevado: se muestra tal cual,
        // con la dirección y la sección a la que vuelve el formulario.
        request.addEventListener("load", () => {
            history.replaceState(null, "", request.responseURL + (form.dataset.returnHash ?? ""));
            document.open();
            document.write(request.responseText);
            document.close();
        });

        // Sin conexión o cortado a medias: se envía de la forma normal, que dirá qué pasó.
        request.addEventListener("error", () => {
            delete form.dataset.submitting;
            HTMLFormElement.prototype.submit.call(form);
        });

        request.open("POST", form.action);
        request.send(new FormData(form, button instanceof HTMLButtonElement ? button : null));
    });
};

document.querySelectorAll("[data-file-drop]").forEach(setUp);
