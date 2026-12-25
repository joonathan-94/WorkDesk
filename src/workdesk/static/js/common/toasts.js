// Los avisos emergentes de confirmación («Ticket #12 creado correctamente.»): se van solos al
// cabo de unos segundos, con la misma animación con la que Bootstrap cierra un aviso. Quien
// los lee con un lector de pantalla ya los oyó (la región es `aria-live`).
//
// Uno que ofrece «Deshacer» dura más, y ninguno se va mientras tiene el ratón o el foco encima.
//
// Mejora progresiva: sin JavaScript se quedan y se cierran con su cruz.
const VISIBLE_MS = 6000;
const UNDO_MS = 12000;

const close = (toast) => {
    const alert = window.bootstrap?.Alert.getOrCreateInstance(toast);

    if (alert) {
        alert.close();
    } else {
        toast.remove();
    }
};

const setUp = (root) => {
    root.querySelectorAll("[data-toast]").forEach((toast, index) => {
        const duration = toast.querySelector("form") ? UNDO_MS : VISIBLE_MS;

        const leave = () => {
            if (toast.matches(":hover, :focus-within")) {
                window.setTimeout(leave, 1000);
            } else {
                close(toast);
            }
        };

        // Si hay varios, se van uno tras otro y no todos de golpe.
        window.setTimeout(leave, duration + index * 800);
    });
};

setUp(document);
document.addEventListener("wd:content", (event) => setUp(event.detail.root));
