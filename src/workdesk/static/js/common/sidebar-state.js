// La sidebar contraída, antes de pintar la página.
//
// Es el único script clásico (no módulo) y se carga en el <head>, sin `defer`: así la clase
// queda puesta antes del primer pintado. Si la preferencia se aplicara después (al final de
// la página), la barra se pintaría ancha y se encogería con su transición de 300 ms en cada
// navegación. El botón «Contraer» y la accesibilidad los maneja layout.js.
(function () {
    try {
        if (window.localStorage.getItem("workdesk.sidebar.collapsed") === "1") {
            document.documentElement.classList.add("sidebar-collapsed");
        }
    } catch {
        // Sin almacenamiento (modo privado, bloqueado): la barra queda expandida.
    }
})();
