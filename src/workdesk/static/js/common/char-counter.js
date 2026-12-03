// Mejora progresiva: mantiene al día el contador "n/máximo" de un campo de
// texto. El servidor ya dibuja el número inicial, y el límite se valida igual
// en el servidor con o sin JavaScript.
//
// También sobre el contenido que llega después (una confirmación abierta en un modal,
// `confirm-modal.js`, avisa con el evento `wd:content`). Cada contador se prepara una vez.
const setUp = (root) => {
    root.querySelectorAll("[data-counter-for]:not([data-counter-ready])").forEach((counter) => {
        const field = root.querySelector(`#${CSS.escape(counter.dataset.counterFor)}`);
        const max = counter.dataset.max;

        if (!field) {
            return;
        }

        counter.dataset.counterReady = "";

        function update() {
            counter.textContent = `${field.value.length}/${max}`;
        }

        field.addEventListener("input", update);
        update();
    });
};

setUp(document);
document.addEventListener("wd:content", (event) => setUp(event.detail.root));
