// Por dónde va cada flecha del Gantt (docs/11, 41.1 quater). No toca la página: recibe barras y
// dependencias y devuelve puntos, así que se prueba sola.
//
// Reglas, en orden de importancia:
//  1. El lado dice el tipo: sale del borde (inicio o fin) que manda y entra por el que depende.
//  2. No pasa por detrás de una barra si hay otro camino razonable: usa los pasillos entre filas.
//  3. Las que comparten origen o destino comparten tramo (un peine, no un manojo).
//  4. Las que no comparten nada no se enciman: se separan unos píxeles.
//  5. Donde dos se cruzan, la horizontal se interrumpe: se ve cuál sigue.
//
// Una barra es `{ row, y, x1, x2, h, milestone, phase }`: su fila, el centro y sus bordes. Una
// dependencia es `{ id, from, to, type }`, con `type` igual que en la base: FI, II, FF o IF (la
// primera letra es el borde de la que va antes; la segunda, el de la que espera).

const STUB = 14; // Lo que avanza recta antes de doblar.
const PAD = 5; // Lo que se aparta de una barra ajena.
const GAP = 7; // Entre dos que no tienen relación.
const RADIUS = 6;
const DROP = 11; // Dónde cae sobre la barra siguiente, desde su inicio.
const HOP = 4; // Medio corte de un cruce.
const ARROW = 7;
const LOOK = 14; // Cuántas filas se miran para buscar una columna libre.

// Lo que cuesta cada cosa: gana el camino más barato.
const COST = { length: 0.05, bend: 7, cross: 10, hit: 90, thin: 0.12, share: 24, far: 9 };

// Comparten origen o destino.
const related = (p, q) =>
    (p.from === q.from && p.out === q.out) || (p.to === q.to && p.inn === q.inn);

// Los tramos ya puestos, ordenados por fila para no recorrerlos todos.
const segmentIndex = (rowHeight) => {
    const vertical = [];
    const horizontal = [];
    const rowOf = (y) => Math.max(0, Math.floor(y / rowHeight));

    const some = (index, y1, y2, test) => {
        for (let row = rowOf(y1); row <= rowOf(y2); row += 1) {
            for (const segment of index[row] ?? []) {
                if (!segment.gone && test(segment)) return true;
            }
        }

        return false;
    };

    return {
        addVertical(x, y1, y2, net) {
            const segment = { x, y1, y2, net };

            net.parts.push(segment);
            for (let row = rowOf(y1); row <= rowOf(y2); row += 1) (vertical[row] ??= []).push(segment);
        },
        addHorizontal(y, x1, x2, net) {
            const segment = { y, x1, x2, net };

            net.parts.push(segment);
            (horizontal[rowOf(y)] ??= []).push(segment);
        },
        someVertical: (y1, y2, test) => some(vertical, y1, y2, test),
        someHorizontal: (y1, y2, test) => some(horizontal, y1, y2, test),
    };
};

// `Map` de cada dependencia a `{ pts, d, arrow, net, kind, over }`: sus puntos, el trazo listo para
// un `<path>` y dónde va la punta.
export const routeLinks = (bars, links, rowHeight) => {
    const placed = segmentIndex(rowHeight);
    const result = new Map();
    const byRow = [];
    // Por dónde ya bajan las que comparten origen o destino.
    const trunks = new Map();
    // Un lado al que también llegan flechas: las que salen se corren un poco, hacia donde van.
    const enters = new Set(links.map((link) => `${link.to}|${link.type[1] === "I" ? -1 : 1}`));

    bars.forEach((bar) => {
        byRow[bar.row] = bar;
    });

    // Las cortas primero: son las que menos caminos tienen.
    const order = links
        .map((link) => {
            const a = bars.get(link.from);
            const b = bars.get(link.to);

            return { link, a, b, span: Math.abs(b.row - a.row) };
        })
        .sort((p, q) => p.span - q.span || p.a.row - q.a.row || p.b.row - q.b.row);

    // Lo que hay de esa fila en la columna `x`. La barra fina de una fase estorba poco.
    const inTheWay = (x, row) => {
        const bar = byRow[row];

        if (!bar || x <= bar.x1 - PAD || x >= bar.x2 + PAD) return 0;

        return bar.phase ? COST.thin : 1;
    };

    // Las barras entre dos filas que tocaría una vertical en `x`.
    const hits = (x, row1, row2) => {
        let found = 0;

        for (let row = Math.min(row1, row2) + 1; row < Math.max(row1, row2); row += 1) found += inTheWay(x, row);

        return found;
    };

    const crossings = (net, pts) => {
        let found = 0;

        for (let i = 1; i < pts.length; i += 1) {
            const [x1, y1] = pts[i - 1];
            const [x2, y2] = pts[i];
            const [left, right] = [Math.min(x1, x2), Math.max(x1, x2)];
            const [top, bottom] = [Math.min(y1, y2), Math.max(y1, y2)];

            // Las pruebas siempre responden que no: recorren todos los tramos y los cuentan.
            if (x1 === x2) {
                placed.someHorizontal(top, bottom, (h) => {
                    if (h.y > top && h.y < bottom && h.x1 < x1 && h.x2 > x1 && !related(net, h.net)) found += 1;
                });
            } else {
                placed.someVertical(y1, y1, (v) => {
                    if (v.x > left && v.x < right && v.y1 < y1 && v.y2 > y1 && !related(net, v.net)) found += 1;
                });
            }
        }

        return found;
    };

    const trace = ({ link, a, b }) => {
        const out = link.type[0] === "F" ? 1 : -1;
        const dir = b.row > a.row ? 1 : -1;
        let inn = link.type[1] === "I" ? -1 : 1;
        let xb = inn < 0 ? b.x1 : b.x2;
        // Un hito no tiene inicio ni fin: recibe por el lado que quede más cerca.
        const net = { from: link.from, to: link.to, out, inn: b.milestone ? 0 : inn, parts: [] };
        const xa = out > 0 ? a.x2 : a.x1;
        const ya = enters.has(`${link.from}|${out}`) ? a.y + dir * Math.min(6, a.h / 2 - 2) : a.y;
        const yb = b.y;
        const leaves = (x) => out * (x - xa) >= STUB - 0.01;
        const arrives = (x) => inn * (x - xb) >= STUB - 0.01;
        const nearA = xa + out * STUB;
        const nearB = xb + inn * STUB;
        const keys = [`${link.from}>${out}`, `${link.to}<${net.inn}`];
        const shared = new Set(keys.flatMap((key) => trunks.get(key) ?? []));

        // Las columnas por donde podría bajar: las que ya usan sus parientes y los bordes de las
        // barras que hay en medio.
        const columns = new Set([...shared, nearA, nearB]);
        const first = Math.min(a.row, b.row) + 1;
        const last = Math.min(Math.max(a.row, b.row), first + LOOK);

        for (let row = first; row < last; row += 1) {
            if (byRow[row]) columns.add(byRow[row].x1 - STUB).add(byRow[row].x2 + STUB);
        }

        // Los pasillos: la línea entre dos filas.
        const firstGutter = dir > 0 ? a.row + 1 : a.row;
        const lastGutter = dir > 0 ? b.row : b.row + 1;

        // Lo que toca una vertical entre una fila y un pasillo, desde `a` y hacia `b`.
        const down = (x, gutter) => {
            let found = 0;

            for (let row = a.row + dir; dir > 0 ? row < gutter : row >= gutter; row += dir) found += inTheWay(x, row);

            return found;
        };
        const up = (x, gutter) => {
            let found = 0;

            for (let row = b.row - dir; dir > 0 ? row >= gutter : row < gutter; row -= dir) found += inTheWay(x, row);

            return found;
        };

        let options = [];

        const add = (kind, pts, over, extra = 0) => {
            let length = 0;

            for (let i = 1; i < pts.length; i += 1) {
                length += Math.abs(pts[i][0] - pts[i - 1][0]) + Math.abs(pts[i][1] - pts[i - 1][1]);
            }

            const joins = pts.some((point, i) => i && point[0] === pts[i - 1][0] && shared.has(point[0]));

            options.push({
                kind,
                pts,
                over,
                cost:
                    length * COST.length +
                    (pts.length - 2) * COST.bend +
                    over * COST.hit +
                    extra -
                    (joins ? COST.share : 0),
            });
        };

        if (link.type === "FI") {
            // Caer sobre el inicio de la siguiente: lo más corto y claro entre tareas seguidas.
            const x = b.milestone ? (b.x1 + b.x2) / 2 : b.x1 + Math.min(DROP, (b.x2 - b.x1) / 2);
            const top = b.y - (dir * b.h) / 2;

            if (x - xa >= 5) {
                add("drop", [[xa, ya], [x, ya], [x, top]], hits(x, a.row, b.row), b.x1 - xa > 60 ? COST.far : 0);
            }
        }

        // Una sola bajada.
        for (const x of columns) {
            if (leaves(x) && arrives(x)) add("z", [[xa, ya], [x, ya], [x, yb], [xb, yb]], hits(x, a.row, b.row));
        }

        // Dos bajadas, con un tramo por un pasillo.
        const [topGutter, lowGutter] = [Math.min(firstGutter, lastGutter), Math.max(firstGutter, lastGutter)];

        for (let gutter = topGutter; gutter <= lowGutter; gutter += 1) {
            if (gutter > topGutter + LOOK && gutter !== lowGutter) continue;

            const y = gutter * rowHeight;

            for (const x of columns) {
                if (leaves(x) && Math.abs(x - nearB) > 1) {
                    add(
                        "s",
                        [[xa, ya], [x, ya], [x, y], [nearB, y], [nearB, yb], [xb, yb]],
                        down(x, gutter) + up(nearB, gutter),
                    );
                }

                if (arrives(x) && Math.abs(x - nearA) > 1) {
                    add(
                        "s",
                        [[xa, ya], [nearA, ya], [nearA, y], [x, y], [x, yb], [xb, yb]],
                        down(nearA, gutter) + up(x, gutter),
                    );
                }
            }
        }

        if (b.milestone) {
            // También por su otro lado.
            const side = -inn;
            const edge = side < 0 ? b.x1 : b.x2;
            const reach = edge + side * STUB;
            const both = side > 0 ? Math.max(nearA, reach) : Math.min(nearA, reach);

            columns.add(out === side ? both : reach);

            for (const x of columns) {
                if (leaves(x) && side * (x - edge) >= STUB - 0.01) {
                    add("z", [[xa, ya], [x, ya], [x, yb], [edge, yb]], hits(x, a.row, b.row));
                    options.at(-1).side = side;
                }
            }
        }

        // Si todo choca: salir al pasillo, buscar una columna libre y volver.
        if (options.every((option) => option.over) && firstGutter !== lastGutter) {
            const y1 = firstGutter * rowHeight;
            const y2 = lastGutter * rowHeight;

            for (const x of columns) {
                if (Math.abs(x - nearA) > 1 && Math.abs(x - nearB) > 1) {
                    add(
                        "w",
                        [[xa, ya], [nearA, ya], [nearA, y1], [x, y1], [x, y2], [nearB, y2], [nearB, yb], [xb, yb]],
                        hits(x, a.row, b.row),
                    );
                }
            }
        }

        // Contar cruces es lo caro: solo entre los diez mejores.
        options.sort((p, q) => p.cost - q.cost);
        options = options
            .slice(0, 10)
            .map((option) => ({ ...option, cost: option.cost + crossings(net, option.pts) * COST.cross }))
            .sort((p, q) => p.cost - q.cost);

        const { kind, over, side: entry } = options[0];
        const pts = options[0].pts.map((point) => [...point]);

        if (entry) {
            inn = entry;
            xb = pts.at(-1)[0];
        }

        // Separar las verticales de las que no comparten ni origen ni destino.
        for (let i = 1; i < pts.length; i += 1) {
            const p = pts[i - 1];
            const q = pts[i];

            if (p[0] !== q[0]) continue;

            const base = p[0];
            const y1 = Math.min(p[1], q[1]);
            const y2 = Math.max(p[1], q[1]);
            const free = (x) =>
                !placed.someVertical(
                    y1,
                    y2,
                    (v) =>
                        Math.abs(v.x - x) < GAP - 0.5 &&
                        Math.min(v.y2, y2) - Math.max(v.y1, y1) > 0.5 &&
                        !(related(net, v.net) && Math.abs(v.x - x) < 0.6),
                );
            const allowed = (x) => {
                if (kind === "drop") {
                    return b.milestone ? Math.abs(x - base) <= 4 : x >= b.x1 + 5 && x <= b.x2 - 5 && x - xa >= 5;
                }

                if (i === 2 && out * (x - xa) < 6) return false;
                if ((i === pts.length - 2 || kind === "z") && inn * (x - xb) < 11) return false;

                // Un extremo está en el centro de una fila, que no cuenta, o en un pasillo.
                const row1 = Math.floor(y1 / rowHeight - 0.5);
                const row2 = Math.ceil(y2 / rowHeight - 0.5);

                return hits(x, row1, row2) <= hits(base, row1, row2);
            };

            // De los lugares libres, el que menos cruza y menos se aleja.
            const side = i === 2 || kind === "z" ? out : inn;
            const steps = [0];
            let best = null;

            for (const x of shared) if (Math.abs(x - base) < 24 && x !== base) steps.push(x - base);
            for (let k = 1; k < 9; k += 1) steps.push(side * k * GAP, -side * k * GAP);

            for (const [n, step] of steps.entries()) {
                if ((step !== 0 && !allowed(base + step)) || !free(base + step)) continue;

                p[0] = q[0] = base + step;

                const cost = crossings(net, pts) * COST.cross + n;

                if (!best || cost < best.cost) best = { cost, step };
                if (cost <= n || kind === "drop") break;
            }

            p[0] = q[0] = base + (best?.step ?? 0);
            placed.addVertical(p[0], y1, y2, net);
        }

        // Y las horizontales, dentro de su pasillo.
        for (let i = 1; i < pts.length; i += 1) {
            const p = pts[i - 1];
            const q = pts[i];

            if (p[1] !== q[1]) continue;

            const x1 = Math.min(p[0], q[0]);
            const x2 = Math.max(p[0], q[0]);

            if (i > 1 && i < pts.length - 1) {
                const y = p[1];
                const taken = (value) =>
                    placed.someHorizontal(
                        value - 5,
                        value + 5,
                        (h) =>
                            Math.abs(h.y - value) < 3.5 &&
                            Math.min(h.x2, x2) - Math.max(h.x1, x1) > 0.5 &&
                            !related(net, h.net),
                    );

                p[1] = q[1] = y + ([0, -4, 4, -8, 8].find((step) => !taken(y + step)) ?? 0);
            }

            placed.addHorizontal(p[1], x1, x2, net);
        }

        const remember = (key, x) => trunks.set(key, [...(trunks.get(key) ?? []), x]);

        remember(keys[0], pts[1][0]);
        if (kind !== "drop") remember(keys[1], pts.at(-2)[0]);

        result.set(link.id, { pts, kind, net, over });
    };

    order.forEach(trace);

    // Segunda vuelta: la que se cruza busca otro camino ahora que conoce a todas las demás.
    for (const item of order) {
        const route = result.get(item.link.id);
        const before = crossings(route.net, route.pts);

        if (!before) continue;

        const old = route.net.parts;
        const toggle = (parts, gone) => parts.forEach((segment) => Object.assign(segment, { gone }));

        toggle(old, true);
        trace(item);

        const fresh = result.get(item.link.id);
        const after = crossings(fresh.net, fresh.pts);

        if (after > before || (after === before && fresh.pts.length >= route.pts.length)) {
            toggle(fresh.net.parts, true);
            toggle(old, false);
            result.set(item.link.id, route);
        }
    }

    for (const route of result.values()) Object.assign(route, drawn(route, placed));

    return result;
};

// El trazo, con las esquinas redondeadas y las horizontales cortadas en los cruces.
const drawn = ({ pts, net }, placed) => {
    const end = pts.at(-1);
    const previous = pts.at(-2);
    const arrow = {
        x: end[0],
        y: end[1],
        ux: Math.sign(end[0] - previous[0]),
        uy: Math.sign(end[1] - previous[1]),
    };
    const list = pts.map((point) => [...point]);
    const round = (n) => Math.round(n * 10) / 10;

    // La línea termina dentro de la punta.
    list[list.length - 1] = [end[0] - arrow.ux * (ARROW - 1), end[1] - arrow.uy * (ARROW - 1)];

    const parts = [`M${round(list[0][0])} ${round(list[0][1])}`];
    let from = list[0];

    const lineTo = (to) => {
        if (from[1] === to[1] && from[0] !== to[0]) {
            const y = from[1];
            const [left, right] = [Math.min(from[0], to[0]), Math.max(from[0], to[0])];
            const sign = Math.sign(to[0] - from[0]);
            const cuts = [];
            let last = null;

            placed.someVertical(y, y, (v) => {
                if (
                    v.x > left + HOP + 1 &&
                    v.x < right - HOP - 1 &&
                    Math.abs(v.x - end[0]) > ARROW + 10 &&
                    v.y1 < y - 2 &&
                    v.y2 > y + 2 &&
                    !related(net, v.net)
                ) {
                    cuts.push(v.x);
                }
            });
            cuts.sort((p, q) => (p - q) * sign);

            for (const x of cuts) {
                const resume = `M${round(x + sign * HOP)} ${round(y)}`;

                // Dos cortes pegados son uno solo.
                if (last !== null && Math.abs(x - last) < HOP * 2) parts.pop();
                else parts.push(`H${round(x - sign * HOP)}`);

                parts.push(resume);
                last = x;
            }
        }

        parts.push(`L${round(to[0])} ${round(to[1])}`);
        from = to;
    };

    for (let i = 1; i < list.length - 1; i += 1) {
        const [before, corner, after] = [list[i - 1], list[i], list[i + 1]];
        const reach = (point) => (Math.abs(point[0] - corner[0]) + Math.abs(point[1] - corner[1])) / 2;
        const radius = Math.min(RADIUS, reach(before), reach(after));
        const towards = (point) => [0, 1].map((k) => corner[k] + Math.sign(point[k] - corner[k]) * radius);
        const next = towards(after);

        lineTo(towards(before));
        parts.push(`Q${round(corner[0])} ${round(corner[1])} ${round(next[0])} ${round(next[1])}`);
        from = next;
    }

    lineTo(list.at(-1));

    return { d: parts.join(""), arrow };
};

export const arrowPath = ({ x, y, ux, uy }) => {
    const half = 4.2;

    return ux
        ? `M${x} ${y}l${-ux * ARROW} ${-half}v${half * 2}z`
        : `M${x} ${y}l${-half} ${-uy * ARROW}h${half * 2}z`;
};
