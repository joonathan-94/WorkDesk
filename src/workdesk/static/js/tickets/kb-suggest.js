// EVO-01: mientras alguien escribe el título de un ticket, las guías de la base de
// conocimiento que podrían resolverlo, para que no tenga que esperar si ya hay respuesta.
//
// Pregunta al servidor (`/knowledge/suggest`) con una pausa de medio segundo después de la
// última tecla y desde cuatro letras; la pregunta anterior se cancela si llega otra. El
// servidor devuelve el fragmento ya armado (escapado por Jinja) y solo con artículos que esa
// persona puede leer. Nada de lo escrito se guarda.
//
// Mejora progresiva: sin JavaScript el panel no aparece y el formulario funciona igual.

const panel = document.querySelector("[data-kb-suggest]");
const source = panel ? document.querySelector(panel.dataset.source) : null;

if (panel && source) {
    const DELAY_MS = 450;
    const MIN_LENGTH = 4;
    let timer = null;
    let pending = null;
    let last = "";

    const show = (html) => {
        panel.innerHTML = html;
        panel.hidden = html.trim() === "";
    };

    const ask = async (text) => {
        pending?.abort();
        pending = new AbortController();

        try {
            const response = await fetch(`${panel.dataset.url}?q=${encodeURIComponent(text)}`, {
                headers: { Accept: "text/html" },
                credentials: "same-origin",
                signal: pending.signal,
            });

            // Sin sesión (o cualquier otra respuesta), simplemente no se sugiere nada.
            if (!response.ok || response.redirected) return;

            show(await response.text());
        } catch (error) {
            if (error.name !== "AbortError") show("");
        }
    };

    const update = () => {
        const text = source.value.trim();

        if (text === last) return;

        last = text;
        window.clearTimeout(timer);

        if (text.length < MIN_LENGTH) {
            pending?.abort();
            show("");
            return;
        }

        timer = window.setTimeout(() => ask(text), DELAY_MS);
    };

    source.addEventListener("input", update);

    // Al volver a la pantalla con el título ya escrito (un error del formulario), sugiere.
    update();
}
