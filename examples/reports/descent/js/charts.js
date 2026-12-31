// Small SVG charts, drawn before pagination. 1 unit = 1mm
const W = 116, H = 40;

const text = (x, y, value, anchor = "start", cls = "") =>
    `<text x="${x}" y="${y}" text-anchor="${anchor}" class="${cls}">${value}</text>`;
const draw = (el, body) => {
    el.innerHTML = `<svg viewBox="0 0 ${W} ${H}" width="${W}mm" height="${H}mm">${body}</svg>`;
};
// monotone horizontal easing between points
const curve = (points) => points.map(([x, y], i) => {
    if (!i) return `M${x} ${y}`;
    const [px, py] = points[i - 1], mid = (px + x) / 2;
    return `C${mid} ${py} ${mid} ${y} ${x} ${y}`;
}).join("");
const polyline = (points) => "M" + points.map((p) => p.join(" ")).join("L");
const dot = (x, y) => `<circle cx="${x}" cy="${y}" r="1.1" class="dot"/>`;

const charts = {
    light(el, data) {
        const x = (d) => d / 200 * W, y = (v) => 34 - v / 100 * 30;
        const points = data.map(([d, v]) => [x(d), y(v)]);
        let body = `<path d="${polyline(points)}L${W} 34L0 34Z" class="area"/><path d="${polyline(points)}" class="line"/>`;
        body += `<path d="M0 34H${W}" class="axis"/>`;
        [0, 50, 100, 150, 200].forEach((d) => {
            body += text(x(d), 39, d + " m", d === 0 ? "start" : d === 200 ? "end" : "middle");
        });
        [[50, "32%"], [100, "10%"]].forEach(([d, label]) => {
            const value = data.find((row) => row[0] === d)[1];
            body += dot(x(d), y(value)) + text(x(d) + 2, y(value) - 2, label, "start", "value");
        });
        draw(el, body + dot(W - 1.1, y(1)) + text(W, y(1) - 3, "1%", "end", "value"));
    },
    migration(el, data) {
        const x = (h) => h / 24 * W, y = (d) => 3 + d / 700 * 31;
        const top = data.map(([h, d]) => [x(h), y(d * .8)]), low = data.map(([h, d]) => [x(h), y(d * 1.12)]);
        const back = curve([...low].reverse()).replace("M", "L");
        let body = `<path d="${curve(top)}${back}Z" class="area strong"/><path d="${curve(top)}" class="line"/>`;
        body += `<path d="M0 3H${W}" class="axis"/>`;
        [[0, "midnight"], [6, "dawn"], [12, "noon"], [18, "dusk"], [24, "midnight"]].forEach(([h, label]) => {
            body += text(x(h), 39, label, h === 0 ? "start" : h === 24 ? "end" : "middle");
        });
        body += text(x(12), 17, "500 m by day", "middle", "value") + text(1, 15, "100 m at night", "start", "value");
        draw(el, body);
    },
    temperature(el, data) {
        const x = (d) => d / 4000 * W, y = (t) => 34 - t / 30 * 30;
        const points = data.map(([d, t]) => [x(d), y(t)]);
        let body = `<path d="${polyline(points)}L${W} 34L0 34Z" class="area"/><path d="${polyline(points)}" class="line"/>`;
        body += `<path d="M0 34H${W}" class="axis"/>`;
        [0, 1000, 2000, 3000, 4000].forEach((d) => {
            body += text(x(d), 39, d.toLocaleString("en-US") + " m", d === 0 ? "start" : d === 4000 ? "end" : "middle");
        });
        body += dot(1.1, y(29.2)) + text(4, y(29.2) + 1, "29°", "start", "value");
        body += dot(x(1000), y(4.5)) + text(x(1000), y(4.5) - 3, "4.5°", "middle", "value");
        draw(el, body + dot(W - 1.1, y(1.5)) + text(W, y(1.5) - 3, "1.5°", "end", "value"));
    },
    pressure(el, data) {
        const max = Math.max(...data.map((row) => row[1]));
        draw(el, data.map(([label, value], i) => {
            const y = 3 + i * 9.6, w = value / max * 66;
            return text(0, y + 3.6, label) + `<rect x="36" y="${y}" width="${w}" height="5" class="bar${i === 3 ? " last" : ""}"/>`
                + text(38 + w, y + 3.9, value.toLocaleString("en-US"), "start", "value");
        }).join(""));
    }
};
