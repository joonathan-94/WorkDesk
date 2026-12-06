// El tema (claro u oscuro), antes de pintar la página.
//
// Es el segundo script clásico (no módulo) de WorkDesk, junto a sidebar-state.js, y por la misma
// razón: se carga en el <head> de layouts/base.html, sin `defer`, para que `data-wd-theme` y
// `data-bs-theme` queden puestos antes del primer pintado. Si se pusieran al final de la página,
// cada navegación parpadearía con el tema equivocado. Va en base.html (y no en app.html) para
// que también lo apliquen el Login, el cambio de contraseña y las páginas de error.
//
// La elección vive en el navegador (`localStorage`, clave `workdesk.theme`):
//   «dark»   → oscuro.
//   «system» → el que pida el sistema operativo (`prefers-color-scheme`).
//   «light», cualquier otro valor o sin valor → claro (el tema de referencia).
// Hoy no hay ninguna pantalla que la escriba (el selector llega en `v1.1.0`, entrega 6): sin
// elección, todo queda claro, como siempre.
//
// Se escriben los dos atributos: `data-wd-theme` es el que leen los tokens de app.css y
// `data-bs-theme`, el que Bootstrap 5.3 usa para su propio modo oscuro (la flecha de los
// <select>, las casillas...).
(function () {
    var theme = "light";

    try {
        var choice = window.localStorage.getItem("workdesk.theme");

        if (choice === "dark") {
            theme = "dark";
        } else if (choice === "system" && window.matchMedia("(prefers-color-scheme: dark)").matches) {
            theme = "dark";
        }
    } catch {
        // Sin almacenamiento (modo privado, bloqueado): el tema claro.
    }

    document.documentElement.setAttribute("data-wd-theme", theme);
    document.documentElement.setAttribute("data-bs-theme", theme);
})();
