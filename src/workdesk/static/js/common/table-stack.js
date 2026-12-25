// En el móvil, una tabla de datos se lee como una lista de tarjetas: cada fila, una tarjeta, y
// cada celda con el nombre de su columna delante (docs/11, 31.3). Las celdas no escriben ese
// nombre: se copia de la cabecera, así una columna nueva o condicional no se olvida.
//
// Mejora progresiva: sin JavaScript la tabla se desplaza de lado, como antes. El estilo
// (layout.css) solo se aplica a las tablas ya etiquetadas.
const headerLabel = (header) => {
    // Una cabecera solo para lectores de pantalla («Acciones», «Detalle») no necesita rótulo.
    const visible = header.cloneNode(true);
    visible.querySelectorAll(".visually-hidden").forEach((node) => node.remove());

    return visible.textContent.trim().replace(/\s+/g, " ");
};

const label = (table) => {
    const headers = [...(table.tHead?.rows[table.tHead.rows.length - 1]?.cells ?? [])].map(headerLabel);

    // Cambiar `display` en una tabla puede hacer que un lector de pantalla deje de verla como
    // tabla: los roles explícitos lo evitan.
    table.setAttribute("role", "table");

    for (const group of [table.tHead, ...table.tBodies]) {
        group?.setAttribute("role", "rowgroup");
    }

    for (const row of table.rows) {
        row.setAttribute("role", "row");

        [...row.cells].forEach((cell, index) => {
            const inHead = row.parentElement === table.tHead;
            const isHeader = cell.tagName === "TH";

            cell.setAttribute("role", inHead ? "columnheader" : isHeader ? "rowheader" : "cell");

            // Una celda que ocupa varias columnas (un aviso, un subtítulo) no lleva rótulo.
            if (!inHead && cell.colSpan === 1 && headers[index]) {
                cell.dataset.label = headers[index];
            }
        });
    }

    table.classList.add("is-labelled");
};

const setUp = (root) => root.querySelectorAll("table.table-stack").forEach(label);

setUp(document);
// Una tabla que llegó después de cargar la página (projects/live-view.js).
document.addEventListener("wd:content", (event) => setUp(event.detail.root));
