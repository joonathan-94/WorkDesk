// El tema (claro u oscuro), antes de pintar la página.
//
// Es el segundo script clásico (no módulo) de WorkDesk, junto a sidebar-state.js, y por la misma
// razón: se carga en el <head> de layouts/base.html, sin `defer`, para que `data-wd-theme` y
// `data-bs-theme` queden puestos antes del primer pintado. Si se pusieran al final de la página,
// cada navegación parpadearía con el tema equivocado. Va en base.html (y no en app.html) para
// que también lo apliquen el Login, el cambio de contraseña y las páginas de error.
//
// La elección es «light», «dark» o «system» (el que pida el sistema operativo, con
// `prefers-color-scheme`; también lo que vale sin elección o con un valor desconocido).
// Sale de dos lugares:
//   - con sesión, del servidor: el layout la escribe en `data-wd-theme-choice` (la guarda la
//     cuenta, `usuarios.preferencia_tema`), y aquí se copia al navegador;
//   - sin sesión (el Login, una página de error), de esa copia (`localStorage`, clave
//     `workdesk.theme`): así se respeta la elección de la última persona que entró.
//
// Se escriben los dos atributos: `data-wd-theme` es el que leen los tokens de app.css y
// `data-bs-theme`, el que Bootstrap 5.3 usa para su propio modo oscuro (la flecha de los
// <select>, las casillas...). El selector (common/theme-switch.js) cambia la elección sin
// recargar con `window.workdeskTheme.choose(...)`.
(function () {
    var KEY = "workdesk.theme";
    var CHOICES = ["light", "dark", "system"];
    var root = document.documentElement;
    var media = window.matchMedia ? window.matchMedia("(prefers-color-scheme: dark)") : null;
    var choice = root.getAttribute("data-wd-theme-choice");

    var remember = function (value) {
        try {
            window.localStorage.setItem(KEY, value);
        } catch {
            // Sin almacenamiento (modo privado, bloqueado): vale solo para esta página.
        }
    };

    if (CHOICES.indexOf(choice) !== -1) {
        remember(choice);
    } else {
        try {
            choice = window.localStorage.getItem(KEY);
        } catch {
            choice = null;
        }
    }

    if (CHOICES.indexOf(choice) === -1) {
        choice = "system";
    }

    var apply = function () {
        var theme = choice;

        if (theme === "system") {
            theme = media && media.matches ? "dark" : "light";
        }

        root.setAttribute("data-wd-theme", theme);
        root.setAttribute("data-bs-theme", theme);
    };

    apply();

    // «Según el sistema» sigue al sistema operativo también con la página abierta (por
    // ejemplo, cuando el equipo pasa solo a oscuro al anochecer).
    if (media && media.addEventListener) {
        media.addEventListener("change", function () {
            if (choice === "system") {
                apply();
            }
        });
    }

    window.workdeskTheme = {
        choose: function (value) {
            if (CHOICES.indexOf(value) === -1) {
                return;
            }

            choice = value;
            root.setAttribute("data-wd-theme-choice", value);
            remember(value);
            apply();
        },
    };
})();
