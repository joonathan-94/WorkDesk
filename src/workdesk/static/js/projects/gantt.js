// El Gantt de un proyecto (docs/06, RN-206; docs/11, 41.1 quater).
//
// Todo sale de la tabla que escribió el servidor: cada fila trae sus días, su tono y lo que espera.
// Con JavaScript esa misma tabla pasa a ser la lista de la izquierda, que sigue siendo lo que lee un
// lector de pantalla y lo que se recorre con el teclado; el dibujo, a su derecha, es solo visual.
// Sin JavaScript queda la tabla.
//
// Plegar es de task-list.js, que avisa con `wd:rows`; renovar los datos, de live-view.js; abrir una
// tarea, de task-panel.js. Por dónde va cada flecha lo decide gantt-routes.js. Se carga aquí con la
// dirección que da el servidor, que lleva la huella de su contenido (`static_assets.py`).

const region = document.querySelector("[data-live]");
const tools = document.querySelector("[data-gantt-tools]");

if (region && tools) {
    const { routeLinks, arrowPath } = await import(tools.dataset.routesUrl);

    const ROW = 40;
    const BAR = 24;
    const HEAD = 52;
    const DAY = 86_400_000;
    const NAMESPACE = "http://www.w3.org/2000/svg";
    // Cuánto mide un día en cada escala, y hasta dónde se dibuja: más ancho no se puede recorrer.
    const WIDTH = { day: 30, week: 15, month: 5.2 };
    const WIDEST = 60_000;
    const SCALES = Object.keys(WIDTH);
    const ARROWS = ["all", "point", "none"];
    const MONTHS = [
        "enero", "febrero", "marzo", "abril", "mayo", "junio",
        "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre",
    ];
    const KEY = `workdesk.gantt.${region.dataset.project}`;
    const calm = window.matchMedia("(prefers-reduced-motion: reduce)");

    // --- Lo que se elige --------------------------------------------------------------------

    const remembered = () => {
        try {
            return JSON.parse(localStorage.getItem(KEY)) ?? {};
        } catch {
            return {};
        }
    };

    const saved = remembered();
    const options = {
        // Sin elegir, la que muestre el proyecto casi entero.
        scale: SCALES.includes(saved.scale) ? saved.scale : null,
        arrows: ARROWS.includes(saved.arrows) ? saved.arrows : "all",
        critical: saved.critical === true,
    };

    const remember = () => {
        try {
            localStorage.setItem(KEY, JSON.stringify(options));
        } catch {
            // Sin almacenamiento, lo elegido dura hasta salir de la página.
        }
    };

    // --- Utilidades -------------------------------------------------------------------------

    const svg = (tag, attributes = {}, ...children) => {
        const node = document.createElementNS(NAMESPACE, tag);

        for (const [name, value] of Object.entries(attributes)) node.setAttribute(name, value);
        node.append(...children);

        return node;
    };

    const html = (tag, className, ...children) => {
        const node = document.createElement(tag);

        node.className = className;
        node.append(...children);

        return node;
    };

    // Un día es un número entero: los que hay desde el 1 de enero de 1970, sin horas ni husos.
    const dayOf = (iso) => Date.parse(iso) / DAY;
    const dateOf = (day) => new Date(day * DAY);
    const shortDay = (day) => `${dateOf(day).getUTCDate()} ${MONTHS[dateOf(day).getUTCMonth()].slice(0, 3)}`;
    // El 1 de enero de 1970 fue jueves. El lunes es 0, como en el servidor.
    const weekday = (day) => (((day + 3) % 7) + 7) % 7;

    const pen = document.createElement("canvas").getContext("2d");
    const font = getComputedStyle(document.body).fontFamily;
    const widths = new Map();

    const textWidth = (text, weight = 600) => {
        const key = `${weight}${text}`;

        if (!widths.has(key)) {
            pen.font = `${weight} 12px ${font}`;
            widths.set(key, pen.measureText(text).width);
        }

        return widths.get(key);
    };

    // --- Leer la tabla ----------------------------------------------------------------------

    // Lo dibujado. Se rehace entero cada vez que cambian las filas, los datos o la escala.
    let view = null;
    // Lo que se está señalando, y dónde quedó el desplazamiento: la tabla puede renovarse.
    let pointed = null;
    let place = null;

    const readTask = (row) => {
        const { task, parent, kind, tone, start, end, percent } = row.dataset;

        return {
            id: task,
            row,
            parent,
            tone,
            percent: Number(percent ?? 0),
            group: kind === "grupo",
            milestone: kind === "hito",
            dated: start !== undefined,
            start: dayOf(start),
            end: dayOf(end),
            oneDate: "oneDate" in row.dataset,
            alert: "late" in row.dataset || "blocked" in row.dataset,
            critical: "critical" in row.dataset,
            title: row.querySelector("[data-title]").textContent.trim(),
            days: row.querySelector("td.gantt__days").textContent.trim(),
        };
    };

    const read = (root) => {
        const tasks = new Map([...root.querySelectorAll("tr[data-task]")].map((row) => [row.dataset.task, readTask(row)]));
        const links = [...root.querySelectorAll("[data-link]")].map((item) => ({
            id: item.dataset.link,
            from: item.dataset.from,
            to: item.closest("tr").dataset.task,
            type: item.dataset.type,
            critical: "critical" in item.dataset,
            text: item.querySelector("[data-link-text]").textContent,
            problem: item.querySelector("[data-link-problem]")?.textContent ?? "",
        }));

        return { tasks, links };
    };

    // Lo que cambia en la tabla para ser la lista: fechas cortas y el nombre entero al señalarlo.
    // Se queda una sola vez por tabla.
    const prepare = (root, tasks) => {
        if (root.classList.contains("is-ready")) return;

        // Ya no es la tabla que en el celular se lee como tarjetas (table-stack.js ya le puso los
        // roles que necesita para seguir siendo una tabla).
        root.querySelector("table").classList.remove("table-stack", "is-labelled");

        for (const task of tasks.values()) {
            const cell = task.row.querySelector(".gantt__dates");

            task.row.querySelector("[data-title]").title = task.title;

            if (!task.dated) continue;

            const full = html("span", "visually-hidden", ...cell.childNodes);
            const short = html("span", task.row.dataset.late === undefined ? "" : "project-late");

            short.setAttribute("aria-hidden", "true");
            short.textContent = task.start === task.end
                ? shortDay(task.start)
                : `${shortDay(task.start)} – ${shortDay(task.end)}`;
            cell.replaceChildren(full, short);
        }

        root.classList.add("is-ready");
    };

    // --- Medir ------------------------------------------------------------------------------

    // La tarea que se ve en lugar de otra: ella o la que la tiene plegada.
    const shown = (tasks, id) => {
        let task = tasks.get(id);

        while (task?.row.hidden) task = tasks.get(task.parent);

        return task;
    };

    const boxOf = (task, index) => {
        const { x, width } = view;
        const y = index * ROW + ROW / 2;

        if (task.milestone) {
            const center = x(task.start) + width / 2;

            return { row: index, y, x1: center - 10, x2: center + 10, h: 20, milestone: true };
        }

        if (task.group) return { row: index, y, x1: x(task.start) + 1, x2: x(task.end + 1) - 1, h: 10, phase: true };

        return { row: index, y, x1: x(task.start) + 1.5, x2: Math.max(x(task.end + 1) - 1.5, x(task.start) + 8), h: BAR };
    };

    // Las que se ven. Al plegar una tarea, sus flechas pasan a ella; las repetidas son una sola.
    const visibleLinks = ({ tasks, links }) => {
        const found = new Map();

        for (const link of links) {
            const from = shown(tasks, link.from);
            const to = shown(tasks, link.to);

            if (!from?.dated || !to?.dated || from === to) continue;

            const key = `${from.id}-${to.id}-${link.type}`;

            if (!found.has(key)) found.set(key, { id: key, from: from.id, to: to.id, type: link.type, all: [] });
            found.get(key).all.push(link);
        }

        // Las de la ruta crítica al final: así pasan por encima de las demás.
        const isCritical = (link) => link.all.some((item) => item.critical);

        return [...found.values()]
            .map((link) => ({ ...link, critical: isCritical(link) }))
            .sort((a, b) => a.critical - b.critical);
    };

    const span = (tasks, today) => {
        const dated = [...tasks.values()].filter((task) => task.dated);

        if (!dated.length) return { first: today, last: today, start: today, near: true };

        const first = Math.min(...dated.map((task) => task.start));
        const last = Math.max(...dated.map((task) => task.end));
        // Hoy se incluye si no queda muy lejos: un proyecto de hace años no necesita ese vacío.
        const near = today > first - 120 && today < last + 120;

        return {
            first: near ? Math.min(first, today) : first,
            last: near ? Math.max(last, today) : last,
            start: first,
            near,
        };
    };

    // --- Dibujar ----------------------------------------------------------------------------

    const months = (day, count) => {
        const date = dateOf(day);

        return Date.UTC(date.getUTCFullYear(), date.getUTCMonth() + count, 1) / DAY;
    };

    // El encabezado: arriba el mes (o el trimestre) y abajo los días, las semanas o los meses.
    const drawHeader = ({ scale, x, width, first, last, today, near, working }) => {
        const head = svg("svg", { class: "gantt__head", width: x(last + 1), height: HEAD });
        const line = (day, top) => svg("line", { class: "gantt-grid", x1: x(day), x2: x(day), y1: top, y2: HEAD });
        const text = (className, left, top, value) => {
            const node = svg("text", { class: className, x: left, y: top });

            node.textContent = value;
            head.append(node);

            return node;
        };
        const titles = [];
        const step = scale === "month" ? 3 : 1;

        for (let day = first; day <= last; day = months(day, 1)) {
            const date = dateOf(day);
            const month = date.getUTCMonth();
            const whole = date.getUTCDate() === 1;

            if (scale === "month" && whole) {
                head.append(line(day, 30));
                text("gantt-unit", x(day) + 6, 41, MONTHS[month].slice(0, 3));
            }

            const next = months(day, step - (month % step));

            // El primero puede empezar a la mitad: se nombra si su nombre cabe.
            if ((!whole || month % step) && (day !== first || (next - day) * width < 120)) continue;
            if (whole) head.append(line(day, 0));

            const name = MONTHS[month][0].toUpperCase() + MONTHS[month].slice(1);
            const title = step === 3 ? `${Math.floor(month / 3) + 1}.º trimestre` : name;
            const node = text("gantt-month", x(day) + 8, 19, `${title} ${date.getUTCFullYear()}`);

            titles.push({ node, left: x(day) + 8, right: x(next) - textWidth(node.textContent, 700) - 14 });
        }

        for (let day = first; day <= last && scale !== "month"; day += 1) {
            if (scale === "day") {
                text(working(day) ? "gantt-unit is-day" : "gantt-unit is-day is-off", x(day) + width / 2, 41, dateOf(day).getUTCDate());
            } else if (weekday(day) === 0) {
                head.append(line(day, 30));
                text("gantt-unit", x(day) + 5, 41, shortDay(day));
            }
        }

        if (near) {
            const center = x(today) + width / 2;

            head.append(svg("rect", { class: "gantt-now", x: center - 17, y: 28, width: 34, height: 18, rx: 9 }));
            text("gantt-now-text", center, 41, "Hoy");
        }

        return { head, titles };
    };

    const drawGrid = ({ scale, x, width, first, last, today, near, working, height, band }) => {
        const grid = svg("g");

        for (let day = first; day <= last; day += 1) {
            if (width > 4 && !working(day)) {
                grid.append(svg("rect", { class: "gantt-off", x: x(day), y: 0, width: width + 0.3, height }));
            }

            if (scale === "month" ? dateOf(day).getUTCDate() === 1 : weekday(day) === 0) {
                grid.append(svg("line", { class: "gantt-grid", x1: x(day), x2: x(day), y1: 0, y2: height }));
            }
        }

        grid.append(band);

        if (near) {
            const center = x(today) + width / 2;

            grid.append(svg("line", { class: "gantt-today", x1: center, x2: center, y1: 0, y2: height }));
        }

        return grid;
    };

    const drawLink = (link, route) => {
        const problem = link.all.some((item) => item.problem);
        const path = (className, d) => svg("path", { class: className, d });

        return svg(
            "g",
            { class: `gantt-link${problem ? " is-problem" : ""}${link.critical ? " is-critical" : ""}`, "data-arrow": link.id },
            path("gantt-link__hit", route.d),
            path("gantt-link__line", route.d),
            path("gantt-link__flow", route.d),
            path("gantt-link__head", arrowPath(route.arrow)),
        );
    };

    const drawMilestone = ({ x1, x2, y }) => {
        const center = (x1 + x2) / 2;

        return [svg("rect", { class: "gantt-bar__box", x: center - 7.4, y: y - 7.4, width: 14.8, height: 14.8, rx: 3, transform: `rotate(45 ${center} ${y})` })];
    };

    const drawGroup = ({ x1, x2, y }, percent) => {
        const width = Math.max(x2 - x1, 2);
        const done = (width * percent) / 100;
        const nodes = [svg("rect", { class: "gantt-bar__track", x: x1, y: y - 4, width, height: 8, rx: 4 })];

        if (percent) nodes.push(svg("rect", { class: "gantt-bar__box", x: x1, y: y - 4, width: Math.min(Math.max(done, 8), width), height: 8, rx: 4 }));
        // Las puntas dicen que abarca desde aquí hasta allá.
        if (width > 16) {
            nodes.push(svg("path", { class: "gantt-bar__box", d: `M${x1} ${y}v8l7-8z` }));
            nodes.push(svg("path", { class: "gantt-bar__box", d: `M${x2} ${y}v8l-7-8z` }));
        }

        return nodes;
    };

    const drawTask = ({ x1, x2, y, h }, task) => {
        const width = x2 - x1;
        const shape = { x: x1, y: y - h / 2, width, height: h, rx: Math.min(6, width / 2) };
        const nodes = [svg("rect", { class: "gantt-bar__box", ...shape })];

        if (task.percent) {
            const clip = `gantt-clip-${task.id}`;

            nodes.unshift(svg("clipPath", { id: clip }, svg("rect", shape)));
            nodes.push(svg("rect", { class: "gantt-bar__done", x: x1, y: y + h / 2 - 4, width: (width * task.percent) / 100, height: 4, "clip-path": `url(#${clip})` }));
        }

        return nodes;
    };

    // El nombre va dentro si cabe; si no, al lado que ninguna flecha use. Si no hay lugar, se lee en
    // la lista.
    const drawLabel = (task, box, crowded) => {
        const width = box.x2 - box.x1;
        const label = (className, x, text) => {
            const node = svg("text", { class: `gantt-bar__label ${className}`, x, y: box.y + (className === "is-in" && task.percent ? 2.5 : 4) });

            node.textContent = text;

            return node;
        };

        if (task.group) return null;
        if (!task.milestone && textWidth(task.title) + 18 <= width) return label("is-in", box.x1 + 9, task.title);

        const outside = textWidth(task.title, 500) + 6;

        if (!crowded(box, box.x2 + 3, box.x2 + 18 + outside)) return label("is-out", box.x2 + 17, task.title);
        if (!crowded(box, box.x1 - 18 - outside, box.x1 - 3)) return label("is-out is-before", box.x1 - 17, task.title);
        if (width <= 64) return null;

        let text = task.title;

        while (text && textWidth(`${text}…`) > width - 18) text = text.slice(0, -1);

        return label("is-in", box.x1 + 9, `${text.trimEnd()}…`);
    };

    // Si alguna flecha pasa por ese trozo de fila. Sus tramos, agrupados por fila.
    const crowdedBy = (routes) => {
        const byRow = new Map();

        for (const { pts } of routes.values()) {
            for (let i = 1; i < pts.length; i += 1) {
                const segment = [pts[i - 1], pts[i]];
                const ys = segment.map((point) => Math.floor(point[1] / ROW));

                for (let row = Math.min(...ys); row <= Math.max(...ys); row += 1) {
                    if (!byRow.has(row)) byRow.set(row, []);
                    byRow.get(row).push(segment);
                }
            }
        }

        return (box, left, right) =>
            left < 2 ||
            (byRow.get(box.row) ?? []).some(
                ([[ax, ay], [bx, by]]) =>
                    Math.max(ax, bx) > left &&
                    Math.min(ax, bx) < right &&
                    Math.max(ay, by) > box.y - 9 &&
                    Math.min(ay, by) < box.y + 9,
            );
    };

    const drawShape = (task, box) => {
        if (task.milestone) return drawMilestone(box);
        if (task.group) return drawGroup(box, task.percent);

        return drawTask(box, task);
    };

    const drawBar = (task, box, index, crowded) => {
        const label = drawLabel(task, box, crowded);
        const move = svg("g", { class: "gantt-bar__move" }, ...drawShape(task, box), ...(label ? [label] : []));
        const kinds = [
            "gantt-bar",
            `gantt-tone-${task.group ? "slate" : task.tone}`,
            task.group && "is-group",
            task.oneDate && "is-one-date",
            task.alert && !task.group && "is-alert",
            task.critical && "is-critical",
        ];
        const bar = svg("g", { class: kinds.filter(Boolean).join(" "), "data-bar": task.id }, move);

        bar.style.setProperty("--order", Math.min(index, 18));

        return { bar, move };
    };

    // `motion`: "enter" la primera vez, "swap" si algo cambió de lugar.
    const draw = (motion) => {
        const root = region.querySelector("[data-gantt]");
        const before = view;

        view = null;
        tools.hidden = !root;
        if (!root) return;

        const { tasks, links } = read(root);

        prepare(root, tasks);

        const scroll = root.querySelector(".gantt__scroll");
        const list = root.querySelector("table");
        const today = dayOf(root.dataset.today);
        const range = span(tasks, today);
        const room = Math.max(scroll.clientWidth - list.offsetWidth, 200);
        const length = range.last - range.first + 1;
        const fits = (scale) => length * WIDTH[scale] < WIDEST;

        const scale =
            options.scale && fits(options.scale)
                ? options.scale
                : (SCALES.find((name) => fits(name) && length * WIDTH[name] < room * 2) ?? "month");
        const width = WIDTH[scale];
        // Aire a los lados, para las flechas y los nombres que van fuera de su barra.
        const first = range.first - Math.max(3, Math.ceil(70 / width));
        const last = Math.max(range.last + Math.ceil(190 / width), first + Math.ceil(room / width));
        const weekdays = new Set(root.dataset.weekdays.split(" ").map(Number));
        const holidays = new Set(root.dataset.holidays.split(" ").filter(Boolean).map(dayOf));
        const rows = [...tasks.values()].filter((task) => !task.row.hidden);

        view = {
            scale, scroll, list, tasks, links, rows, first, last, today, width,
            near: range.near,
            start: range.start,
            height: rows.length * ROW,
            x: (day) => (day - first) * width,
            working: (day) => weekdays.has(weekday(day)) && !holidays.has(day),
            bars: new Map(),
            arrows: new Map(),
        };
        view.boxes = new Map(rows.flatMap((task, index) => (task.dated ? [[task.id, boxOf(task, index)]] : [])));

        const drawnLinks = visibleLinks(view);
        const routes = routeLinks(view.boxes, drawnLinks, ROW);
        const crowded = crowdedBy(options.arrows === "all" ? routes : new Map());
        const arrows = svg("g");
        const bars = svg("g");

        for (const link of drawnLinks) {
            const node = drawLink(link, routes.get(link.id));

            arrows.append(node);
            view.arrows.set(link.id, { ...link, node });
        }

        rows.forEach((task, index) => {
            if (!task.dated) return;

            const drawn = drawBar(task, view.boxes.get(task.id), index, crowded);

            bars.append(drawn.bar);
            view.bars.set(task.id, drawn);
        });

        const { head, titles } = drawHeader(view);
        const total = view.x(last + 1);

        view.titles = titles;
        // La fila que se señala.
        view.band = svg("rect", { class: "gantt-band", x: 0, y: -ROW, width: total, height: ROW });
        view.canvas = svg("svg", { class: `gantt__canvas is-${motion}`, width: total, height: view.height }, drawGrid(view), arrows, bars);
        view.go = html("button", "gantt__go", html("i", "bi"));
        view.go.type = "button";
        view.go.tabIndex = -1;
        view.go.hidden = true;
        view.go.title = "Ir a su barra";

        const chart = html("div", "gantt__chart", head, view.canvas, view.go);

        // Es solo un dibujo: todo está escrito en la tabla.
        chart.setAttribute("aria-hidden", "true");
        chart.dataset.arrows = options.arrows;
        showCritical(chart);
        root.querySelector(".gantt__chart")?.remove();
        list.after(chart);

        const left = before && place ? (place.day - before.first) * before.width : 0;

        restorePlace(before);
        if (motion === "swap" && before) slide(before, left);
        stickTitles();
        showOptions(fits);
        if (pointed) point(pointed);
    };

    // --- Desplazamiento ---------------------------------------------------------------------

    const roomOf = ({ scroll, list }) => scroll.clientWidth - list.offsetWidth;

    const savePlace = () => {
        place = { day: view.first + view.scroll.scrollLeft / view.width, top: view.scroll.scrollTop };
    };

    const showDay = (day, behavior = calm.matches ? "instant" : "smooth") => {
        view.scroll.scrollTo({ left: Math.max(0, view.x(day) - roomOf(view) / 3), behavior });
    };

    // Al redibujar se sigue mirando el mismo día y la misma fila; al cambiar de escala, el día del
    // medio se queda en el medio.
    const restorePlace = (before) => {
        if (place) {
            const half = before && before.width !== view.width ? roomOf(view) / 2 : 0;
            const day = place.day + (half ? half / before.width : 0);

            view.scroll.scrollLeft = view.x(day) - half;
            view.scroll.scrollTop = place.top;
        } else {
            showDay(view.near ? view.today : view.start, "instant");
        }

        savePlace();
    };

    // El mes que se mira queda siempre a la vista.
    const stickTitles = () => {
        const left = view.scroll.scrollLeft + 10;

        for (const title of view.titles) {
            title.node.setAttribute("x", Math.max(title.left, Math.min(left, title.right)));
        }
    };

    // Cada barra se desliza desde donde estaba en la pantalla. Solo las que se ven antes o después:
    // con miles de tareas, mover también las demás detendría la página varios segundos.
    const slide = (before, oldLeft) => {
        const moved = [];
        const { top } = view.canvas.getBoundingClientRect();
        const seen = ({ y }) => top + y > -ROW && top + y < window.innerHeight + ROW;

        for (const [id, { move }] of view.bars) {
            const old = before.boxes.get(id);
            const now = view.boxes.get(id);

            if (!old || !(seen(old) || seen(now))) continue;

            const dx = old.x1 - oldLeft - (now.x1 - view.scroll.scrollLeft);
            const dy = old.y - now.y;

            if (!dx && !dy) continue;

            move.style.transition = "none";
            move.style.transform = `translate(${dx}px, ${dy}px)`;
            moved.push(move);
        }

        if (!moved.length) return;

        // Que el navegador anote de dónde parten antes de soltarlas.
        view.canvas.getBoundingClientRect();

        for (const move of moved) {
            move.style.transition = "";
            move.style.transform = "";
        }
    };

    // --- Señalar una tarea ------------------------------------------------------------------

    const tip = html("div", "gantt-tip");

    tip.setAttribute("aria-hidden", "true");
    document.body.append(tip);

    const hideTip = () => tip.classList.remove("is-on");

    const showTip = (event, title, lines) => {
        const line = ([text, className]) => {
            const node = html("span", className ?? "");

            node.textContent = text;

            return node;
        };

        tip.replaceChildren(html("strong", "", title), ...lines.map(line));

        const { width, height } = tip.getBoundingClientRect();
        const left = Math.min(event.clientX + 16, window.innerWidth - width - 12);
        const below = event.clientY + 18;

        tip.style.left = `${Math.max(8, left)}px`;
        tip.style.top = `${below + height + 12 > window.innerHeight ? event.clientY - height - 12 : below}px`;
        tip.classList.add("is-on");
    };

    // Todo lo que lleva hasta ella, o todo lo que sigue, siguiendo las flechas.
    const markChain = (id, near, far, className) => {
        const seen = new Set([id]);
        const pending = [id];

        while (pending.length) {
            const current = pending.pop();

            for (const arrow of view.arrows.values()) {
                if (arrow[near] !== current) continue;

                arrow.node.classList.add(className);
                // Encima de las demás.
                arrow.node.parentNode.append(arrow.node);

                if (!seen.has(arrow[far])) {
                    seen.add(arrow[far]);
                    pending.push(arrow[far]);
                }
            }
        }

        seen.forEach((task) => view.bars.get(task)?.bar.classList.add("is-related"));

        return seen.size - 1;
    };

    // Si su barra queda fuera de lo que se ve, un botón en la orilla lleva a ella.
    const placeGo = () => {
        const box = view.boxes.get(pointed);
        const left = view.scroll.scrollLeft;
        const right = left + roomOf(view);
        const side = !box ? null : box.x2 < left + 4 ? "left" : box.x1 > right - 4 ? "right" : null;

        view.go.hidden = !side;
        if (!side) return;

        view.go.firstElementChild.className = `bi bi-arrow-${side}`;
        view.go.style.left = `${side === "left" ? left + 8 : right - 36}px`;
        view.go.style.top = `${HEAD + box.y - 14}px`;
    };

    const unpoint = () => {
        pointed = null;
        if (!view) return;

        view.canvas.classList.remove("is-pointing");
        view.canvas.querySelectorAll(".is-related, .is-before-it, .is-after-it").forEach((node) => {
            node.classList.remove("is-related", "is-before-it", "is-after-it");
        });
        view.list.querySelector(".is-pointed")?.classList.remove("is-pointed");
        view.band.setAttribute("y", -ROW);
        view.go.hidden = true;
    };

    const point = (id) => {
        unpoint();

        const index = view.rows.findIndex((task) => task.id === id);

        if (index < 0) return null;

        pointed = id;
        view.rows[index].row.classList.add("is-pointed");
        view.band.setAttribute("y", index * ROW);
        placeGo();

        const before = markChain(id, "to", "from", "is-before-it");
        const after = markChain(id, "from", "to", "is-after-it");

        view.canvas.classList.toggle("is-pointing", before + after > 0);

        return { before, after };
    };

    const tellTask = (event, task, chain) => {
        const cell = (name) => task.row.querySelector(`[data-${name}]`).textContent.trim();
        const dates = task.start === task.end ? shortDay(task.start) : `${shortDay(task.start)} – ${shortDay(task.end)}`;
        const days = task.days && `${task.days} ${task.days === "1" ? "día laboral" : "días laborales"}`;
        const about = [task.milestone ? "Hito" : "", dates, days, task.milestone ? "" : `${task.percent} %`];
        const late = "late" in task.row.dataset;
        const blocked = task.row.querySelector(".badge[title]")?.title;
        const lines = [[about.filter(Boolean).join(" · ")], [`${cell("state")} · ${cell("people")}`]];

        if (task.critical) lines.push(["Ruta crítica: si se atrasa, se atrasa el proyecto", "is-critical"]);
        else if (cell("slack")) lines.push([`Puede atrasarse ${cell("slack")} sin mover el término`]);
        if ("fixed" in task.row.dataset) lines.push(["Fecha fija: no se mueve sola"]);
        if (task.oneDate) lines.push(["Le falta el inicio o el término."]);
        if (late) lines.push(["Atrasada", "is-alert"]);
        if (blocked) lines.push([`Bloqueada: ${blocked}`, "is-alert"]);
        if (chain.before) lines.push([`Antes ${chain.before === 1 ? "va 1 tarea" : `van ${chain.before} tareas`}`, "is-before-it"]);
        if (chain.after) lines.push([`${chain.after === 1 ? "1 tarea depende" : `${chain.after} tareas dependen`} de ella`, "is-after-it"]);

        showTip(event, task.title, lines);
    };

    const tellArrow = (event, arrow) => {
        const name = (link) => view.tasks.get(link.to).title;
        const [first, ...others] = arrow.all;
        const lines = [[first.text], ...arrow.all.filter((link) => link.problem).map((link) => [link.problem, "is-problem"])];

        if (others.length) lines.push([`Y ${others.length === 1 ? "otra dependencia" : `otras ${others.length} dependencias`} entre las mismas dos`]);

        showTip(event, name(first), lines);
    };

    // --- Eventos ----------------------------------------------------------------------------

    const inGantt = (event) => view !== null && event.target.closest("[data-gantt]") !== null;
    const taskOf = (target) => target.closest("[data-task]")?.dataset.task ?? target.closest("[data-bar]")?.dataset.bar;

    let waiting = 0;
    const mouse = { x: -1, y: -1, late: false };

    // Si es la página la que se mueve bajo un puntero quieto, por ejemplo al recorrerla con el
    // teclado, el navegador avisa igual: no es que alguien señale esa fila.
    // Lo que quedó debajo se atiende cuando el puntero se mueva (`mouse.late`).
    const isStill = ({ clientX, clientY }) => mouse.x === clientX && mouse.y === clientY;
    const ignores = (event) => {
        mouse.late ||= isStill(event);

        return isStill(event);
    };

    const notice = (event) => {
        const arrow = event.target.closest("[data-arrow]");
        const id = taskOf(event.target);

        if (arrow) tellArrow(event, view.arrows.get(arrow.dataset.arrow));
        if (!id) return;

        // Un instante, para no parpadear al cruzar la lista.
        window.clearTimeout(waiting);
        waiting = window.setTimeout(() => {
            if (!view) return;

            const chain = pointed === id ? null : point(id);

            if (event.target.closest("[data-bar]") && event.pointerType !== "touch") {
                tellTask(event, view.tasks.get(id), chain ?? point(id));
            }
        }, 80);
    };

    region.addEventListener("pointerover", (event) => {
        if (inGantt(event) && !event.buttons && !ignores(event)) notice(event);
    });

    region.addEventListener("pointerout", (event) => {
        if (!inGantt(event) || ignores(event)) return;

        window.clearTimeout(waiting);
        hideTip();
        // Hacia el fondo del dibujo sigue señalada: lo decide el movimiento, según la fila.
        if (!event.relatedTarget?.closest?.(".gantt__chart")) unpoint();
    });

    region.addEventListener("pointermove", (event) => {
        if (!inGantt(event) || !pointed || isStill(event)) return;
        if (taskOf(event.target) || event.target.closest(".gantt__go")) return;

        const top = view.canvas.getBoundingClientRect().top;

        if (view.rows[Math.floor((event.clientY - top) / ROW)]?.id !== pointed) unpoint();
    });

    // Después de los demás, que comparan con dónde estaba.
    document.addEventListener("pointermove", (event) => {
        if (isStill(event)) return;

        if (mouse.late && !event.buttons) {
            hideTip();
            if (inGantt(event)) notice(event);
            else unpoint();
        }

        Object.assign(mouse, { x: event.clientX, y: event.clientY, late: false });
    });

    region.addEventListener("focusin", (event) => {
        const id = inGantt(event) && event.target.closest("[data-task]")?.dataset.task;

        if (!id) return;

        point(id);

        const box = view.boxes.get(id);

        // Con el teclado, la barra acompaña a la fila. En el cuadro siguiente: al enfocarla, el
        // navegador la trae a la vista y eso detendría este desplazamiento.
        if (!box || view.go.hidden || !event.target.matches(":focus-visible")) return;

        requestAnimationFrame(() => {
            if (pointed === id) showDay(view.tasks.get(id).start);
        });
    });

    region.addEventListener("focusout", (event) => {
        if (inGantt(event)) unpoint();
    });

    region.addEventListener("click", (event) => {
        if (!inGantt(event)) return;

        const id = event.target.closest("[data-bar]")?.dataset.bar;

        hideTip();
        if (event.target.closest(".gantt__go")) showDay(view.tasks.get(pointed).start);
        // El enlace de su fila, así la abre task-panel.js como en las otras vistas.
        else if (id) view.tasks.get(id).row.querySelector("[data-open-task]").click();
    });

    // Arrastrar el fondo recorre el cronograma. En una pantalla táctil ya lo hace el navegador.
    region.addEventListener("pointerdown", (event) => {
        if (event.pointerType !== "mouse" || event.button !== 0 || !inGantt(event)) return;
        if (!event.target.closest(".gantt__chart") || event.target.closest("[data-bar], .gantt__go")) return;

        const { scroll } = view;
        const from = { x: event.clientX + scroll.scrollLeft, y: event.clientY + scroll.scrollTop };
        const done = new AbortController();

        event.preventDefault();
        scroll.classList.add("is-panning");
        window.addEventListener(
            "pointermove",
            (now) => scroll.scrollTo({ left: from.x - now.clientX, top: from.y - now.clientY, behavior: "instant" }),
            { signal: done.signal },
        );

        const stop = () => {
            done.abort();
            scroll.classList.remove("is-panning");
        };

        window.addEventListener("pointerup", stop, { signal: done.signal });
        window.addEventListener("pointercancel", stop, { signal: done.signal });
    });

    // `scroll` no sube por la página: se escucha al bajar.
    region.addEventListener(
        "scroll",
        (event) => {
            if (!view || event.target !== view.scroll) return;

            hideTip();
            savePlace();
            stickTitles();
            if (pointed) placeGo();
        },
        { capture: true, passive: true },
    );

    tools.addEventListener("click", (event) => {
        if (!view) return;
        if (event.target.closest("[data-gantt-today]")) showDay(view.today);

        if (event.target.closest("[data-gantt-critical]")) {
            options.critical = !options.critical;
            remember();
            // Nada cambia de lugar: solo de color.
            showCritical(view.canvas.parentNode);
        }

        const button = event.target.closest("button[value]");

        if (!button) return;

        options[button.closest("[data-gantt-set]").dataset.ganttSet] = button.value;
        remember();
        draw("swap");
    });

    // La ruta crítica: las tareas sin holgura y las flechas que las unen, en naranja; lo demás, en
    // gris. Dice también qué significa.
    const showCritical = (chart) => {
        chart.classList.toggle("shows-critical", options.critical);
        tools.querySelector("[data-gantt-critical]").setAttribute("aria-pressed", String(options.critical));
        region.querySelector("[data-critical-note]").hidden = !options.critical;
    };

    const showOptions = (fits) => {
        const now = { scale: view.scale, arrows: options.arrows };

        for (const button of tools.querySelectorAll("button[value]")) {
            const { ganttSet } = button.closest("[data-gantt-set]").dataset;

            button.setAttribute("aria-pressed", String(now[ganttSet] === button.value));

            if (ganttSet === "scale") {
                button.disabled = !fits(button.value);
                button.title = button.disabled ? "Son demasiados años para esta escala" : "";
            }
        }

        const today = tools.querySelector("[data-gantt-today]");

        today.disabled = !view.near;
        today.title = view.near ? "" : "Hoy queda lejos de las fechas de estas tareas";
    };

    document.addEventListener("keydown", (event) => {
        if (event.key === "Escape") hideTip();
    });

    let resizing = 0;

    window.addEventListener("resize", () => {
        window.clearTimeout(resizing);
        resizing = window.setTimeout(() => draw("still"), 120);
    });

    // Las filas cambiaron: se plegó algo o live-view.js trajo los datos nuevos.
    document.addEventListener("wd:rows", () => draw("swap"));

    draw("enter");
}
