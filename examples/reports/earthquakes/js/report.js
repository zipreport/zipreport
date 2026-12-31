// All drawings use millimetres: every svg covers its page
const W = 211, H = 297.3;
const RED = "#e63a1e", INK = "#17110f", PAPER = "#fbf3ee";
// earthquakes drawn one by one in the energy chart; the others are merged in a single circle
const LARGEST = 500;

const page = (id) => d3.select(id).attr("viewBox", `0 0 ${W} ${H}`);
const energy = (d) => 10 ** (1.5 * d.mag + 4.8);
const number = d3.format(",");

function drawGlobe(quakes, land) {
    const svg = page("#globe");
    // turn the globe towards the strongest earthquake, keeping it in the upper half where possible
    const strongest = quakes[d3.maxIndex(quakes, (d) => d.mag)];
    const rotation = [-strongest.lon - 3, -Math.max(-20, strongest.lat - 30), 8];
    const projection = d3.geoOrthographic().scale(128).translate([128, 205]).rotate(rotation).clipAngle(90).precision(.2);
    const path = d3.geoPath(projection);
    svg.append("path").attr("d", path({type: "Sphere"})).attr("fill", "#cf2c12");
    svg.append("path").attr("d", path(d3.geoGraticule10())).attr("fill", "none").attr("stroke", "#fff").attr("stroke-width", .12).attr("stroke-opacity", .3);
    svg.append("path").attr("d", path(land)).attr("fill", INK);

    const center = projection.invert(projection.translate());
    const visible = quakes.filter((d) => d3.geoDistance(d.point, center) < Math.PI / 2 - .02);
    svg.append("g").selectAll("circle").data(d3.sort(visible, (d) => -d.mag)).join("circle")
        .attr("transform", (d) => `translate(${projection(d.point)})`)
        .attr("r", (d) => .32 * 10 ** (.27 * (d.mag - 4.5)))
        .attr("fill", "#fff").attr("fill-opacity", (d) => d.mag >= 7 ? .5 : .8);

    // shock waves around the strongest one, following the curve of the globe
    svg.append("g").selectAll("path").data(d3.range(1, 9)).join("path")
        .attr("d", (i) => path(d3.geoCircle().center(strongest.point).radius(i * 3.4 + i * i * .22).precision(2)()))
        .attr("fill", "none").attr("stroke", "#fff").attr("stroke-width", (i) => .9 - i * .09).attr("stroke-opacity", (i) => 1 - i * .1);
    const [x, y] = projection(strongest.point);
    svg.append("path").attr("d", `M${x} ${y}V104H${x + 30}`).attr("class", "leader");
    svg.append("text").attr("x", x + 32).attr("y", 103.4).attr("class", "big").text(strongest.mag.toFixed(1));
    svg.append("text").attr("x", x + 32).attr("y", 108.4).text(strongest.place.split(",")[0]);
}

function drawTimeline(quakes, year) {
    const svg = page("#timeline").append("g").attr("transform", "translate(105.5 172)");
    const days = d3.utcDay.count(new Date(Date.UTC(year, 0)), new Date(Date.UTC(year + 1, 0)));
    const angle = d3.scaleLinear([0, days], [0, 2 * Math.PI]);
    const radius = d3.scaleLinear([4.5, 9], [27, 92]);
    const jitter = d3.randomUniform.source(d3.randomLcg(.42))(-.05, .05);
    const at = (a, r) => [Math.sin(a) * r, -Math.cos(a) * r];

    svg.append("circle").attr("r", radius(9)).attr("fill", "#fff");
    d3.utcMonths(new Date(Date.UTC(year, 0)), new Date(Date.UTC(year + 1, 0))).forEach((month) => {
        const start = d3.utcDay.count(new Date(Date.UTC(year, 0)), month);
        const [x1, y1] = at(angle(start), 27), [x2, y2] = at(angle(start), radius(9));
        svg.append("line").attr("x1", x1).attr("y1", y1).attr("x2", x2).attr("y2", y2).attr("class", "grid");
        const [x, y] = at(angle(start + 15), radius(9) + 4.5);
        svg.append("text").attr("x", x).attr("y", y + 1.3).attr("text-anchor", "middle").attr("class", "month").text(d3.utcFormat("%B")(month));
    });
    svg.append("g").selectAll("circle").data([5, 6, 7, 8, 9]).join("circle").attr("r", radius).attr("class", "grid");

    const dots = quakes.map((d) => ({...d, xy: at(angle(d.day), radius(d.mag + jitter()))}));
    svg.append("g").selectAll("line").data(dots.filter((d) => d.mag >= 7)).join("line")
        .attr("x1", (d) => at(angle(d.day), 27)[0]).attr("y1", (d) => at(angle(d.day), 27)[1])
        .attr("x2", (d) => d.xy[0]).attr("y2", (d) => d.xy[1]).attr("stroke", RED).attr("stroke-width", .35);
    svg.append("g").selectAll("circle").data(dots).join("circle")
        .attr("cx", (d) => d.xy[0]).attr("cy", (d) => d.xy[1])
        .attr("r", (d) => d.mag >= 7 ? 1.1 + (d.mag - 7) * 1.1 : .24 + (d.mag - 4.5) * .22)
        .attr("fill", (d) => d.mag >= 7 ? RED : INK).attr("fill-opacity", (d) => d.mag >= 7 ? 1 : .62);
    // magnitude scale, on the January 1st spoke
    [5, 6, 7, 8, 9].forEach((m) => {
        svg.append("text").attr("x", 0).attr("y", -radius(m) + 1.2).attr("text-anchor", "middle").attr("class", "scale").text(m);
    });

    d3.sort(dots, (d) => -d.mag).slice(0, 3).forEach((d) => {
        const side = d.xy[0] < 0 ? -1 : 1;
        const label = `${d.mag.toFixed(1)} ${d.place.split(",")[0]}`;
        const fits = Math.abs(d.xy[0]) + 4.2 + label.length * 2.05 < W / 2 - 3;
        svg.append("text").attr("x", d.xy[0] + side * 4.2).attr("y", d.xy[1] + 1.2).attr("text-anchor", side < 0 ? "end" : "start")
            .attr("class", "name").text(fits ? label : d.mag.toFixed(1));
    });
    svg.append("text").attr("text-anchor", "middle").attr("y", 5).attr("class", "center").text(year);
}

function drawEnergy(quakes) {
    const svg = page("#energy");
    const sorted = d3.sort(quakes, (d) => -d.mag);
    const top = sorted.slice(0, LARGEST), rest = d3.sum(sorted.slice(LARGEST), energy);
    const circles = [...top.map((d) => ({d, r: Math.sqrt(energy(d))})), {rest: true, r: Math.sqrt(rest)}]
        .filter((c) => c.r > 0).sort((a, b) => b.r - a.r);
    const unit = 100 / circles[0].r;
    circles.forEach((c) => { c.r = c.r * unit + .12; });
    d3.packSiblings(circles);
    const bounds = d3.packEnclose(circles), k = 91 / bounds.r;
    const g = svg.append("g").attr("transform", `translate(105.5 167) scale(${k}) translate(${-bounds.x} ${-bounds.y})`);
    g.selectAll("circle").data(circles).join("circle")
        .attr("cx", (c) => c.x).attr("cy", (c) => c.y).attr("r", (c) => Math.max(.1, c.r - .12))
        .attr("fill", (c, i) => i === 0 ? RED : c.rest ? "#8d7a72" : PAPER);
    g.selectAll("text").data(circles.filter((c, i) => i && c.r * k > 4)).join("text")
        .attr("x", (c) => c.x).attr("y", (c) => c.y + c.r * .24).attr("text-anchor", "middle").attr("class", "inside")
        .style("font-size", (c) => `${c.r * .7}px`).text((c) => c.rest ? "rest" : c.d.mag.toFixed(1));

    const [first] = circles, x = 105.5 + (first.x - bounds.x) * k, y = 167 + (first.y - bounds.y) * k;
    svg.append("text").attr("x", x).attr("y", y + 8).attr("text-anchor", "middle").attr("class", "giant").text(first.d.mag.toFixed(1));
    svg.append("text").attr("x", x).attr("y", y + 19).attr("text-anchor", "middle").attr("class", "giant-name").text(first.d.place.split(",")[0]);

    const format = d3.utcFormat("%-d %B");
    d3.select("#largest").selectAll("li").data(sorted.slice(0, 6)).join("li")
        .html((d) => `<b>${d.mag.toFixed(1)}</b>`)
        .append("span").text((d) => `${d.place}, ${format(d.date)}`);
}

function drawDeep(quakes, land, tonga) {
    const svg = page("#deep");
    // cross-section at latitude 20 south, with depth and distance at the same scale
    const [west, east] = [175, 190], left = 16, width = 179, top = 88;
    const km = width / ((east - west) * 111.32 * Math.cos(20 * Math.PI / 180));
    const x = d3.scaleLinear([west, east], [left, left + width]), y = (depth) => top + depth * km;
    svg.append("rect").attr("x", 0).attr("y", top).attr("width", W).attr("height", 700 * km).attr("fill", "#fff");
    d3.range(0, 701, 100).forEach((depth) => {
        svg.append("line").attr("x1", 0).attr("x2", W).attr("y1", y(depth)).attr("y2", y(depth)).attr("class", depth ? "grid" : "surface");
        if (depth) svg.append("text").attr("x", 5).attr("y", y(depth) - 1).text(`${depth} km`);
    });
    [[178, "Fiji"], [184.8, "Tonga"], [187.5, "Tonga Trench"]].forEach(([lon, name]) => {
        svg.append("path").attr("d", `M${x(lon)} ${top - .4}l-1.6 -2.8h3.2z`).attr("fill", INK);
        svg.append("text").attr("x", x(lon)).attr("y", top - 5).attr("text-anchor", "middle").attr("class", "name").text(name);
    });
    svg.append("g").selectAll("circle").data(d3.sort(tonga, (d) => d.depth)).join("circle")
        .attr("cx", (d) => x((d.lon + 360) % 360)).attr("cy", (d) => y(d.depth)).attr("r", (d) => .55 + (d.mag - 4.5) * .85)
        .attr("fill", (d) => d.depth > 300 ? RED : INK).attr("fill-opacity", .62);

    const map = d3.geoEqualEarth().rotate([-160, 0]).fitExtent([[10, 186], [W - 10, 282]], {type: "Sphere"});
    const path = d3.geoPath(map);
    svg.append("path").attr("d", path({type: "Sphere"})).attr("fill", "#fff");
    svg.append("path").attr("d", path(land)).attr("fill", "#dccdc5");
    svg.append("g").selectAll("circle").data(d3.sort(quakes, (d) => d.depth)).join("circle")
        .attr("transform", (d) => `translate(${map(d.point)})`)
        .attr("r", (d) => .22 + (d.mag - 4.5) * .28).attr("fill", (d) => d.depth > 300 ? RED : INK).attr("fill-opacity", .6);
}

async function drawReport(rows, year) {
    const quakes = rows.map(([day, lon, lat, depth, mag, place]) => (
        {day, lon, lat, depth, mag, place, point: [lon, lat], date: new Date(Date.UTC(year, 0) + day * 864e5)}
    ));
    const world = await d3.json("data/land-50m.json");
    const land = topojson.feature(world, world.objects.land);
    const deep = quakes.filter((d) => d.depth > 300);
    const tonga = quakes.filter((d) => d.lat >= -25 && d.lat <= -15 && (d.lon >= 175 || d.lon <= -170));

    const days = (Date.UTC(year + 1, 0) - Date.UTC(year, 0)) / 864e5;
    const values = {
        count: number(quakes.length),
        interval: Math.round(days * 1440 / quakes.length),
        share: d3.format(".0%")(d3.max(quakes, energy) / d3.sum(quakes, energy)),
        rest: number(Math.max(0, quakes.length - LARGEST)),
        deep: number(deep.length),
        tonga: number(tonga.filter((d) => d.depth > 300).length)
    };
    d3.selectAll("[data-value]").text(function () { return values[this.dataset.value]; });

    drawGlobe(quakes, land);
    drawTimeline(quakes, year);
    drawEnergy(quakes);
    drawDeep(quakes, land, tonga);

    await document.fonts.ready;
    // signal zipreport-server that the document is ready
    console.log("zpt-view-ready");
}
