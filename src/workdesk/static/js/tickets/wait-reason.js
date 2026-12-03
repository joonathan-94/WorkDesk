// Mejora progresiva: muestra la explicación libre solo cuando el motivo de
// espera elegido la admite. Sin JavaScript el campo se ve siempre y el
// servidor valida igual (un texto sin un motivo que lo admita se rechaza).
//
// También dentro de una confirmación abierta en un modal (`confirm-modal.js` avisa con el
// evento `wd:content`). Cada selector se prepara una vez.
const setUp = (root) => {
    const select = root.querySelector("[data-wait-reason-select]:not([data-wait-reason-ready])");
    const textBlock = root.querySelector("[data-wait-reason-text]");

    if (!select || !textBlock) {
        return;
    }

    select.dataset.waitReasonReady = "";

    function update() {
        const option = select.options[select.selectedIndex];
        const allowsText = Boolean(option) && option.dataset.allowsText === "true";

        textBlock.hidden = !allowsText;
    }

    select.addEventListener("change", update);
    update();
};

setUp(document);
document.addEventListener("wd:content", (event) => setUp(event.detail.root));
