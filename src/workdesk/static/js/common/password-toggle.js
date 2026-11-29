// Mejora progresiva: sin JavaScript el formulario funciona igual,
// solo se pierde el botón para mostrar u ocultar cada contraseña.
document
    .querySelectorAll("[data-password-toggle]")
    .forEach((toggle) => {
        const input = document.getElementById(
            toggle.getAttribute("aria-controls"),
        );

        if (!input) {
            return;
        }

        toggle.addEventListener("click", () => {
            const isVisible = input.type === "text";

            input.type = isVisible ? "password" : "text";

            // El nombre cambia con el texto visible («Ocultar» y «Ocultar contraseña»): un solo
            // patrón. Con `aria-pressed` además, un lector de pantalla anunciaba «Ocultar
            // contraseña, presionado», que no se entiende.
            toggle.textContent = isVisible ? "Mostrar" : "Ocultar";

            toggle.setAttribute(
                "aria-label",
                isVisible ? "Mostrar contraseña" : "Ocultar contraseña",
            );

            input.focus();
        });
    });
