// Los avisos emergentes de confirmación («Ticket #12 creado correctamente.»): se van solos al
// cabo de unos segundos, con la misma animación con la que Bootstrap cierra un aviso. Quien
// los lee con un lector de pantalla ya los oyó (la región es `aria-live`).
//
// Mejora progresiva: sin JavaScript se quedan y se cierran con su cruz.
const VISIBLE_MS = 6000;

const close = (toast) => {
    const alert = window.bootstrap?.Alert.getOrCreateInstance(toast);

    if (alert) {
        alert.close();
    } else {
        toast.remove();
    }
};

document.querySelectorAll("[data-toast]").forEach((toast, index) => {
    // Si hay varios, se van uno tras otro y no todos de golpe.
    window.setTimeout(() => close(toast), VISIBLE_MS + index * 800);
});
