// Sidebar colapsable (solo en pantallas grandes; en las demás es offcanvas).
// Mejora progresiva: sin JavaScript la sidebar queda expandida.
//
// La clase `sidebar-collapsed` vive en <html> y la pone sidebar-state.js antes de pintar,
// para que la barra no se anime al cargar cada página. Aquí solo se responde al botón y se
// mantienen al día sus textos y sus atributos de accesibilidad.
const STORAGE_KEY = "workdesk.sidebar.collapsed";

const root = document.documentElement;
const toggle = document.querySelector("#sidebar-toggle");
const toggleLabel = document.querySelector("#sidebar-toggle-label");
const links = document.querySelectorAll(".sidebar-link[data-label]");

function savePreference(collapsed) {
    try {
        window.localStorage.setItem(STORAGE_KEY, collapsed ? "1" : "0");
    } catch {
        // Sin almacenamiento, la preferencia solo dura mientras la página.
    }
}

function applyState(collapsed) {
    root.classList.toggle("sidebar-collapsed", collapsed);

    toggle.setAttribute("aria-expanded", String(!collapsed));
    toggle.setAttribute(
        "aria-label",
        collapsed ? "Expandir menú" : "Contraer menú",
    );

    // El chevrón no cambia de icono: layout.css lo gira con la barra.
    toggleLabel.textContent = collapsed ? "Expandir" : "Contraer";

    // Con la sidebar colapsada solo se ven los iconos: la etiqueta pasa a
    // ser el tooltip de cada opción.
    links.forEach((link) => {
        if (collapsed) {
            link.setAttribute("title", link.dataset.label);
        } else {
            link.removeAttribute("title");
        }
    });
}

if (toggle && toggleLabel) {
    // El estado ya está en <html>: solo se alinean los textos con él (no cambia nada visible).
    applyState(root.classList.contains("sidebar-collapsed"));

    toggle.addEventListener("click", () => {
        const collapsed = !root.classList.contains("sidebar-collapsed");

        applyState(collapsed);
        savePreference(collapsed);
    });
}

// La búsqueda del móvil: al abrirla, el cursor va al campo.
const mobileSearch = document.querySelector(".topbar-search");

mobileSearch?.addEventListener("toggle", () => {
    if (mobileSearch.open) {
        mobileSearch.querySelector("input[type=search]").focus();
    }
});

// Los menús de acciones (`<details class="action-menu">`) se abren sin JavaScript; con él,
// además se cierran al hacer clic fuera o con Escape (y el foco vuelve a su botón).
document.addEventListener("click", (event) => {
    document.querySelectorAll("details.action-menu[open]").forEach((menu) => {
        if (!menu.contains(event.target)) menu.open = false;
    });
});

document.addEventListener("keydown", (event) => {
    if (event.key !== "Escape") return;

    document.querySelectorAll("details.action-menu[open]").forEach((menu) => {
        menu.open = false;
        menu.querySelector("summary").focus();
    });
});
