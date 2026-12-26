// Traza flechas en proyectos inventados y cuenta lo que se vería mal. Lo ejecuta
// test_browser_gantt.py en un navegador, con el mismo gantt-routes.js que usa la página.
//
// - `behind`: tramos que pasan por detrás de una barra ajena, o rozan su borde.
// - `stacked`: tramos encimados de dos flechas que no comparten origen ni destino.
// - `cross`: cruces. - `wrong`: las que salen o entran por un lado que no es el de su tipo.
async (url) => {
    const { routeLinks } = await import(url);
    const ROW = 40;

    // Un proyecto al azar, siempre el mismo con la misma semilla: fases de nueve tareas que se
    // siguen, empiezan juntas o terminan juntas.
    const invented = (count, seed) => {
        const random = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
        const workday = (day) => (day % 7 > 4 ? day + 7 - (day % 7) : day);
        const tasks = [];
        const links = [];

        while (tasks.length < count) {
            const base = workday(Math.floor((tasks.length / count) * 200));
            const phase = { group: true };
            let before = null;

            tasks.push(phase);

            for (let i = 0; i < 9; i += 1) {
                const start = workday(before && random() < 0.6 ? before.end + 1 : base + Math.floor(random() * 12));
                const task = { id: tasks.length, start, end: workday(start + 1 + Math.floor(random() * 9)) };
                const far = tasks[tasks.length - 9 - Math.floor(random() * 4)];

                if (before) links.push([before.id, task.id, start > before.end ? "FI" : random() < 0.7 ? "II" : "FF"]);
                if (far?.id && far.end < start && random() < 0.25) links.push([far.id, task.id, "FI"]);

                tasks.push(task);
                phase.start = Math.min(phase.start ?? start, start);
                phase.end = Math.max(phase.end ?? task.end, task.end);
                before = task;
            }
        }

        return { tasks, links };
    };

    // El caso difícil: tareas largas que empiezan casi los mismos días y un hito al final.
    const long = {
        tasks: [[0, 17], [0, 21], [1, 22], [2, 24], [2, 15], [3, 25], [18, 22], [23, 25], [22, 25], [25, 25]].map(
            ([start, end], index) => ({ start, end, milestone: index === 9 }),
        ),
        links: [
            [0, 1, "II"], [0, 2, "II"], [0, 3, "II"], [1, 4, "II"], [2, 5, "II"], [0, 6, "FI"], [6, 7, "FI"],
            [1, 8, "FF"], [2, 8, "FF"], [4, 6, "FI"], [3, 9, "FI"], [7, 9, "FI"], [8, 9, "FI"], [5, 9, "FI"],
        ],
    };

    const boxes = (tasks, width) =>
        new Map(
            tasks.map(({ start, end, group, milestone }, row) => {
                const y = row * ROW + ROW / 2;
                const left = (start + 5) * width;
                const right = (end + 6) * width;
                const center = left + width / 2;

                if (milestone) return [row, { row, y, x1: center - 10, x2: center + 10, h: 20, milestone }];
                if (group) return [row, { row, y, x1: left + 1, x2: right - 1, h: 10, phase: true }];

                return [row, { row, y, x1: left + 1.5, x2: Math.max(right - 1.5, left + 8), h: 24 }];
            }),
        );

    const found = { arrows: 0, behind: 0, stacked: 0, cross: 0, wrong: 0 };

    const measure = ({ tasks, links }, width) => {
        const bars = boxes(tasks, width);
        const named = links.map(([from, to, type]) => ({ id: `${from}-${to}`, from, to, type }));
        const routes = routeLinks(bars, named, ROW);
        const vertical = [];
        const horizontal = [];
        const related = (p, q) => (p.from === q.from && p.out === q.out) || (p.to === q.to && p.inn === q.inn);
        const overlap = (p, q) => Math.min(p.b, q.b) - Math.max(p.a, q.a);

        for (const { from, to, type, id } of named) {
            const { pts, net, kind } = routes.get(id);
            const [a, b] = [bars.get(from), bars.get(to)];
            const last = pts.at(-1);

            found.arrows += 1;
            if (pts[0][0] !== (type[0] === "F" ? a.x2 : a.x1)) found.wrong += 1;
            if (!b.milestone && kind !== "drop" && last[0] !== (type[1] === "F" ? b.x2 : b.x1)) found.wrong += 1;

            for (let i = 1; i < pts.length; i += 1) {
                const [[x1, y1], [x2, y2]] = [pts[i - 1], pts[i]];
                const [left, right] = [Math.min(x1, x2), Math.max(x1, x2)];
                const [top, bottom] = [Math.min(y1, y2), Math.max(y1, y2)];

                if (x1 === x2) vertical.push({ at: x1, a: top, b: bottom, net });
                else horizontal.push({ at: y1, a: left, b: right, net });

                for (const [row, bar] of bars) {
                    if (bar.phase || row === from || row === to) continue;

                    const inside = right > bar.x1 - 3 && left < bar.x2 + 3;

                    if (inside && bottom > bar.y - bar.h / 2 && top < bar.y + bar.h / 2) found.behind += 1;
                }
            }
        }

        for (const segments of [vertical, horizontal]) {
            segments.forEach((p, i) => {
                for (const q of segments.slice(i + 1)) {
                    if (Math.abs(p.at - q.at) < 3 && overlap(p, q) > 3 && !related(p.net, q.net)) found.stacked += 1;
                }
            });
        }

        for (const v of vertical) {
            for (const h of horizontal) {
                const crossed = v.at > h.a + 1 && v.at < h.b - 1 && h.at > v.a + 1 && h.at < v.b - 1;

                if (crossed && !related(v.net, h.net)) found.cross += 1;
            }
        }
    };

    for (const width of [30, 15, 5.2]) {
        measure(long, width);
        for (let seed = 1; seed <= 12; seed += 1) measure(invented(80, seed * 97), width);
    }

    return found;
}
