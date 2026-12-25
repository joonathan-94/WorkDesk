// «Hay novedades — Recargar» (docs/06, RN-201): la página pregunta cada 30 segundos, solo si se está
// mirando, cuál fue el último cambio. Si no es el que ya muestra, avisa; nunca cambia nada sola.
//
// No cuenta como actividad: una pestaña olvidada no mantiene viva la sesión (auth/session.py).
// Mejora progresiva: sin JavaScript se recarga cuando se quiera.

const area = document.querySelector("[data-news-url]");

if (area) {
    const notice = area.querySelector(".news-notice");
    const draft = area.querySelector("[data-news-draft]");
    const region = document.querySelector("[data-live]");

    let timer = null;

    const shown = () => Number(document.querySelector("[data-news-latest]").dataset.newsLatest);

    // Una vista conserva lo escrito al renovarse; una página que se recarga, no.
    const writing = () =>
        !region && [...document.querySelectorAll("textarea")].some((field) => field.value !== field.defaultValue);

    const check = async () => {
        try {
            const response = await fetch(area.dataset.newsUrl, {
                headers: { Accept: "application/json" },
                credentials: "same-origin",
                cache: "no-store",
            });

            // Ocupado: se pregunta otra vez en el ciclo siguiente.
            if (response.status === 503) return;

            // La sesión terminó o el proyecto ya no se ve: se deja de preguntar.
            if (!response.ok || !response.headers.get("Content-Type")?.includes("application/json")) {
                stop();
                return;
            }

            const { latest } = await response.json();

            // Mientras se guarda algo propio, la vista está por renovarse.
            if (region?.getAttribute("aria-busy") === "true") return;

            draft.hidden = !writing();
            notice.hidden = latest <= shown();
        } catch {
            // Sin red no pasa nada: se reintenta en el ciclo siguiente.
        }
    };

    const start = () => {
        timer ??= window.setInterval(check, (Number(area.dataset.pollSeconds) || 30) * 1000);
    };

    const stop = () => {
        window.clearInterval(timer);
        timer = null;
    };

    document.addEventListener("visibilitychange", () => {
        if (document.hidden) {
            stop();
        } else {
            check();
            start();
        }
    });

    notice.querySelector("button").addEventListener("click", () => {
        // Una vista se renueva sin recargar la página ni cerrar la tarea abierta (live-view.js).
        const asked = new CustomEvent("wd:navigate", {
            cancelable: true,
            detail: { href: window.location.href, opener: region },
        });

        if (document.dispatchEvent(asked)) window.location.reload();
    });

    document.addEventListener("wd:content", (event) => {
        if (event.detail.root === region) notice.hidden = true;
    });

    if (!document.hidden) start();
}
