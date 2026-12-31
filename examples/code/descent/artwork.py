# Generative artwork for the descent example.
#
# Every function returns a full-page A4 SVG (1 unit = 1mm), drawn from a fixed seed with the standard library only.
import colorsys
import math
import random
import re

W, H = 210, 297
TETHER_X = 150
SIGNAL = "#ff7d4d"

# water colour at each page boundary; the bottom of a page is the top of the next one
WATER = ["#0c7c9b", "#0a6a90", "#075280", "#053560", "#031c3d", "#020e22", "#01060f"]


def path(points, close=False):
    d = "M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in points)
    return d + ("Z" if close else "")


def line(points, color, width, opacity):
    return (f'<path d="{path(points)}" fill="none" stroke="{color}" stroke-width="{width:.2f}" '
            f'stroke-opacity="{opacity:.2f}" stroke-linecap="round" stroke-linejoin="round"/>')


def glow(name, x, y, r, color, opacity):
    return (f'<radialGradient id="{name}"><stop offset="0" stop-color="{color}" stop-opacity="{opacity}"/>'
            f'<stop offset=".45" stop-color="{color}" stop-opacity="{opacity * .32:.3f}"/>'
            f'<stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient>'
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#{name})"/>')


def gradient(name, *stops):
    body = "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops)
    return f'<linearGradient id="{name}" x1="0" y1="0" x2="0" y2="1">{body}</linearGradient>'


def water(page):
    return (gradient("water", (0, WATER[page - 1], 1), (1, WATER[page], 1))
            + f'<rect width="{W}" height="{H}" fill="url(#water)"/>')


def snow(rng, count, color="#dff6ff", strength=1.0):
    out = []
    for _ in range(count):
        r = 0.08 + rng.random() ** 4 * 0.55
        out.append(f'<circle cx="{rng.uniform(0, W):.1f}" cy="{rng.uniform(0, H):.1f}" r="{r:.2f}" '
                   f'fill="{color}" fill-opacity="{rng.uniform(.08, .5) * strength:.2f}"/>')
    return "".join(out)


def tether(top=0, bottom=H):
    return f'<path d="M{TETHER_X} {top}V{bottom}" stroke="{SIGNAL}" stroke-width=".55"/>'


def ruler(start, end, step):
    out = []
    minor = step / 5
    for i in range(int((end - start) / minor) + 1):
        y = i * minor / (end - start) * H
        size, opacity = (6, .8) if i % 5 == 0 else (2.6, .4)
        out.append(f'<path d="M{W} {y:.2f}h-{size}" stroke="#fff" stroke-width=".25" stroke-opacity="{opacity}"/>')
    return "".join(out)


def svg(*parts):
    # poppler-based viewers draw a gradient with the opacity of the previous shape, so each one is preceded by a speck
    # with the right opacity. It sits in the top corner, in the colour of the first gradient stop (the top of the page)
    body = "".join(parts)
    color = re.search(r'stop-color="(#[0-9a-f]+)"', body).group(1)

    def add_speck(match):
        opacity = match.group(1) or "1"
        return (f'<rect width=".5" height=".5" fill="{color}" stroke="{color}" stroke-width=".1" '
                f'fill-opacity="{opacity}" stroke-opacity="{opacity}"/>{match.group(0)}')

    body = re.sub(r'<(?:path|rect|circle)[^>]*fill="url\([^)]*\)"(?: fill-opacity="([\d.]+)")?', add_speck, body)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}mm" height="{H}mm" '
            f'preserveAspectRatio="none">{body}</svg>').encode("utf-8")


def fish(x, y, angle, size, color, opacity):
    s = size
    return (f'<path transform="translate({x:.2f} {y:.2f}) rotate({math.degrees(angle):.0f})" '
            f'd="M{s:.2f} 0Q{s * .3:.2f} {-s * .42:.2f} {-s * .6:.2f} {-s * .06:.2f}L{-s:.2f} {-s * .32:.2f}'
            f'L{-s * .86:.2f} 0L{-s:.2f} {s * .32:.2f}L{-s * .6:.2f} {s * .06:.2f}Q{s * .3:.2f} {s * .42:.2f} {s:.2f} 0Z" '
            f'fill="{color}" fill-opacity="{opacity:.2f}"/>')


def wave(y, amplitude, length, phase):
    return [(x, y + amplitude * math.sin(x / length + phase) + amplitude * .5 * math.sin(x / length * 2.3 + phase * 2))
            for x in range(-2, W + 3, 2)]


def cover(_):
    rng = random.Random(1)
    top = 74
    out = [gradient("sky", (0, "#f7b58a", 1), (.55, "#fbdcb6", 1), (1, "#fff3dc", 1)),
           f'<rect width="{W}" height="{top + 6}" fill="url(#sky)"/>',
           glow("sun", 52, 56, 62, "#fffdf0", .95),
           '<circle cx="52" cy="56" r="11" fill="#fffdf2"/>']
    for y, x, w in ((22, 96, 74), (27, 118, 60), (40, -8, 46), (44, 8, 58), (36, 160, 60)):
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="1.5" rx=".75" fill="#fff" fill-opacity=".5"/>')

    # research vessel, holding station above the tether
    out.append(f'''<g transform="translate({TETHER_X - 27} {top - 17.5})">
        <path d="M25 -7h1.2v12H25zM20.5 -3.5h10v.7h-10z" fill="#12384a"/>
        <path d="M14 7h19v-3.4h-3V0h-9v3.6h-7z" fill="#fff"/><path d="M27 0h3v3.6h3V7h-6z" fill="#d5dfe0"/>
        <path d="M22 1.3h6v1.2h-6zM16 4.9h14v.9H16z" fill="#12384a"/>
        <path d="M8 7h3V2.4h2.2V7z" fill="{SIGNAL}"/>
        <path d="M-1 7h43.5l5-2.6L42 19H5z" fill="#12384a"/><path d="M-.2 8.6h43l-.6 1.7H.8z" fill="{SIGNAL}"/>
        <path d="M27 10.3h15.2L38 19H27z" fill="#071f2c" fill-opacity=".45"/>
        </g>''')

    out.append(gradient("sea", (0, "#5cc9c2", 1), (.18, "#23a5b2", 1), (1, WATER[0], 1)))
    out.append(f'<path d="{path(wave(top, .9, 9, 0) + [(W, H), (0, H)], True)}" fill="url(#sea)"/>')
    for i in range(7):
        out.append(line(wave(top + 1.6 + i * i * .42, .7, 7 + i * 2.2, i * 1.7), "#fff", .5 - i * .05, .55 - i * .07))

    out.append(gradient("shaft", (0, "#eafff6", .42), (1, "#eafff6", 0)))
    for _ in range(15):
        x = rng.uniform(-20, 190)
        w, reach, lean = rng.uniform(3, 15), rng.uniform(70, 200), (x - 52) * .42
        out.append(f'<path d="{path([(x, top + 2), (x + w, top + 2), (x + w * 2 + lean, top + reach), (x - w + lean, top + reach)], True)}" '
                   f'fill="url(#shaft)" fill-opacity="{rng.uniform(.25, .8):.2f}"/>')

    for _ in range(130):
        t = rng.random()
        x = 18 + t * 104 + rng.gauss(0, 4)
        y = 252 - math.sin(t * math.pi) * 17 + rng.gauss(0, 5.5)
        out.append(fish(x, y, -math.cos(t * math.pi) * .5 + rng.gauss(0, .1), rng.uniform(1.1, 2.5), "#053b56",
                        rng.uniform(.35, .85)))
    return svg(*out, snow(rng, 180), tether(top + 1.5))


def overview(_):
    rng = random.Random(2)
    y0, scale = 42, 230 / 10935
    out = [water(1), snow(rng, 200, strength=.6)]
    for i, (start, end) in enumerate(((0, 200), (200, 1000), (1000, 4000), (4000, 6000), (6000, 10935))):
        out.append(f'<rect x="92" y="{y0 + start * scale:.2f}" width="118" height="{(end - start) * scale:.2f}" '
                   f'fill="{["#4fd0cb", "#1a93b4", "#0a5484", "#062f58", "#021128"][i]}"/>')

    # leaders from each contents entry to its true depth
    for label, depth in ((0, 0), (17, 200), (34, 1000), (84.13, 4000), (126.2, 6000)):
        out.append(f'<path d="M16 {y0 + label:.2f}H78L92 {y0 + depth * scale:.2f}" fill="none" stroke="#fff" stroke-width=".25"/>')

    # Everest, upside down: a ridge line split into lit and shaded faces
    tip, half = y0 + 8849 * scale, 25
    cx = 120
    left, right, spine = [], [], []
    for i in range(41):
        t = i / 40
        spread = half * (1 - t) ** 1.25
        y = y0 + t * (tip - y0)
        jag = 0 if i in (0, 40) else 1
        left.append((cx - spread + jag * rng.uniform(-1.6, 1.2) * (1 - t), y))
        right.append((cx + spread + jag * rng.uniform(-1.2, 1.6) * (1 - t), y))
        spine.append((cx + jag * math.sin(i * 1.1) * 3.4 * (1 - t) + jag * rng.uniform(-1, 1), y))
    out.append(f'<path d="{path(left + spine[::-1], True)}" fill="#eefaf8"/>')
    out.append(f'<path d="{path(right + spine[::-1], True)}" fill="#9fc6d3"/>')
    for i in range(3, 36, 2):
        lx, (sx, sy), rx = left[i][0], spine[i], right[i][0]
        k = rng.uniform(.35, .8)
        out.append(f'<path d="{path([(sx, sy), (sx + (lx - sx) * k, sy - 5), spine[i + 2]], True)}" fill="#c3dfe5"/>')
        out.append(f'<path d="{path([(sx, sy), (sx + (rx - sx) * k, sy - 6), spine[i + 2]], True)}" fill="#7aa8bb"/>')
    for depth in range(0, 11000, 1000):
        y = y0 + depth * scale
        out.append(f'<path d="M210 {y:.2f}h-5" stroke="#fff" stroke-width=".25" stroke-opacity=".8"/>')
    return svg(*out, tether())


def sunlight(_):
    rng = random.Random(7)
    out = [water(2), ruler(0, 200, 50), gradient("shaft", (0, "#d9fff7", .3), (1, "#d9fff7", 0))]
    for _ in range(11):
        x, w, reach = rng.uniform(-10, 190), rng.uniform(4, 16), rng.uniform(90, 230)
        lean = (x - 60) * .35
        out.append(f'<path d="{path([(x, 0), (x + w, 0), (x + w * 2 + lean, reach), (x - w + lean, reach)], True)}" '
                   f'fill="url(#shaft)" fill-opacity="{rng.uniform(.2, .55):.2f}"/>')
    # bait ball: fish follow a tilted vortex around an empty eye, lit from above
    cx, cy = 74, 134
    school = []
    for _ in range(2300):
        a = rng.uniform(0, math.tau)
        r = 12 + abs(rng.gauss(0, 1)) * 21
        if r > 60:
            continue
        depth = math.sin(a) * r / 58
        x = cx + math.cos(a) * r * 1.02
        y = cy + math.sin(a) * r * .72 + rng.gauss(0, 2.6)
        heading = math.atan2(math.cos(a) * .72, -math.sin(a) * 1.02) + rng.gauss(0, .16)
        school.append((depth, x, y, heading))
    for depth, x, y, heading in sorted(school):
        light = max(0.0, min(1.0, .5 - (y - cy) / 78 + rng.gauss(0, .16)))
        rgb = [int(a + (b - a) * light) for a, b in zip((6, 52, 84), (232, 255, 250))]
        out.append(fish(x, y, heading, 1.95 + depth * .8 + rng.uniform(0, .6), "#%02x%02x%02x" % tuple(rgb), .92))
    return svg(*out, snow(rng, 220), tether())


def surface(profile, cx, cy, tilt, spin, color, meridians, parallels, lobes=0, lobe_depth=0.0, width=.22, alpha=.5):
    """
    Draw a translucent body of revolution as a wire mesh; nearer lines are brighter
    """
    cos_s, sin_s = math.cos(spin), math.sin(spin)

    def point(t, phi):
        r, y = profile(t)
        r *= 1 + lobe_depth * math.cos(lobes * phi) * t ** 4
        x, z = r * math.cos(phi), r * math.sin(phi)
        y = y + z * tilt + lobe_depth * 9 * math.cos(lobes * phi) * t ** 5
        return (cx + x * cos_s - y * sin_s, cy + x * sin_s + y * cos_s), z

    out = []
    for m in range(meridians):
        phi = math.tau * m / meridians
        front = (1 + math.sin(phi)) / 2
        out.append(line([point(t / 40, phi)[0] for t in range(41)], color, width, alpha * (.3 + .7 * front)))
    for p in range(1, parallels + 1):
        t = p / parallels
        ring = [point(t, math.tau * i / 120)[0] for i in range(121)]
        out.append(line(ring, color, width * (2.2 if p == parallels else .8), alpha * (.45 + .55 * t)))
    outline = [point(1, math.tau * i / 120)[0] for i in range(121)]
    return "".join(out), point, outline


def twilight(_):
    rng = random.Random(11)
    cx, cy, spin = 84, 90, -.3
    out = [water(3), ruler(200, 1000, 200), snow(rng, 320), glow("halo", cx, cy + 6, 84, "#7fe3ff", .5)]

    def bell(t):
        return 33 * math.sin(t * math.pi * .56) ** .82, -23 + 38 * t ** 2.1

    mesh, point, rim = surface(bell, cx, cy, .2, spin, "#d9faff", 72, 13, 16, .045, .2, .62)
    dome = [point(t / 30, 0)[0] for t in range(30, -1, -1)] + [point(t / 30, math.pi)[0] for t in range(31)]
    fill = (gradient("bell", (0, "#e8fdff", .5), (1, "#5cc7ef", .12))
            + f'<path d="{path(dome, True)}" fill="url(#bell)"/>')

    # trailing tentacles, drifting with the current
    for i in range(64):
        phi = math.tau * i / 64
        (x, y), z = point(1, phi)
        length, phase = rng.uniform(62, 106), rng.uniform(0, 1.2)
        pts = []
        for s in range(46):
            t = s / 45
            sway = math.sin(t * 7 + phase + phi) * 4.2 * t
            pts.append((x + sway + t * length * -.2 + (cx - x) * t * .4, y + t * length * .93))
        out.append(line(pts, "#a8ecff" if i % 3 else "#ffd0dc", .16 if z < 0 else .28, .3 if z < 0 else .62))
    # frilled oral arms
    for arm in range(5):
        base = (arm - 2) * 4.2
        length = 62 + (arm % 2) * 17
        for strand in range(9):
            pts = []
            for s in range(80):
                t = s / 79
                ruffle = math.sin(t * 34 + strand * .55 + arm) * (3.8 * (1 - t) + .4) * (strand - 4) / 4
                pts.append((cx + 2 + base * (1 - t * .3) - t * length * .27 + math.sin(t * 5 + arm) * 3 * t + ruffle,
                            cy + 2 + t * length))
            out.append(line(pts, "#ffc2d1", .22, .5))
    out += [fill, mesh]
    return svg(*out, tether())


def midnight(_):
    rng = random.Random(5)
    cx, cy, spin = 80, 112, .36
    out = [water(4), ruler(1000, 4000, 500), snow(rng, 300, strength=.8), glow("halo", cx, cy, 78, "#4f8dff", .42)]

    def body(t):
        a = math.pi * (.03 + .9 * t)
        return 26 * math.sin(a) ** .8, -46 * math.cos(a)

    # two branching tentacles
    for side in (-1, 1):
        stem = []
        for s in range(90):
            t = s / 89
            stem.append((cx - 8 + side * (12 + 28 * t + math.sin(t * 6.5) * 7), cy + 18 + 68 * t - 20 * math.sin(t * 3) * (side == 1)))
        out.append(line(stem, "#ffd3c2", .3, .75))
        for i in range(6, 88, 2):
            x, y = stem[i]
            size = 11 * math.sin(i / 89 * math.pi) + 2
            out.append(line([(x + side * k * size * .12, y + size * (k / 6) ** .8 + math.sin(k + i) * .3) for k in range(7)],
                            "#ffd3c2", .13, .5))

    mesh, point, _rim = surface(body, cx, cy, .13, spin, "#bcd8ff", 40, 20, width=.13, alpha=.34)
    shell = [point(t / 40, 0)[0] for t in range(41)] + [point(t / 40, math.pi)[0] for t in range(40, -1, -1)]
    out.append(gradient("body", (0, "#cfe4ff", .26), (1, "#4a7de0", .08)))
    out.append(f'<path d="{path(shell, True)}" fill="url(#body)" stroke="#d8e9ff" stroke-width=".35" stroke-opacity=".8"/>')
    out.append(mesh)
    # comb rows: beating cilia split white light into a moving spectrum
    for row in range(8):
        phi = math.tau * row / 8 + .42
        front = math.sin(phi) > 0
        for i in range(4, 76):
            t = i / 80
            (x1, y1), _z = point(t, phi - .1)
            (x2, y2), _z = point(t, phi + .1)
            hue = (t * 1.7 + row * .11) % 1
            r, g, b = colorsys.hls_to_rgb(hue, .7 if front else .55, .95)
            out.append(line([(x1, y1), (x2, y2)], "#%02x%02x%02x" % (int(r * 255), int(g * 255), int(b * 255)),
                            .62 if front else .4, .98 if front else .34))
    return svg(*out, tether())


def abyss(_):
    rng = random.Random(9)
    cx, cy = 78, 128
    out = [water(5), ruler(4000, 6000, 500), snow(rng, 260, strength=.7), glow("halo", cx, cy + 6, 82, "#ff9a7a", .34)]

    def mantle(t):
        # rounded head, slight neck, then the webbed skirt
        head = 21 * math.sin(min(1, t / .36) * math.pi / 2) ** .75
        flare = 31 * max(0.0, (t - .42) / .58) ** 1.35
        return head - 2.5 * math.exp(-((t - .5) / .09) ** 2) + flare, -34 + 74 * t ** 1.12

    # ear-like fins
    for side in (-1, 1):
        fin = []
        for k in range(15):
            f = k / 14
            tipx, tipy = cx + side * (46 - f * 11), cy - 37 + f * 24
            rootx, rooty = cx + side * 15, cy - 24 + f * 12
            pts = []
            for s in range(25):
                t = s / 24
                bulge = math.sin(t * math.pi) * (-9 + 13 * f)
                pts.append((rootx + (tipx - rootx) * t, rooty + (tipy - rooty) * t + bulge))
            fin.append(pts)
            out.append(line(pts, "#ffc9b3", .26, .72))
        out.append(f'<path d="{path(fin[0] + fin[-1][::-1], True)}" fill="#ff9c80" fill-opacity=".3"/>')

    mesh, point, rim = surface(mantle, cx, cy, .2, .1, "#ffd2bf", 96, 24, 8, .16, .19, .56)
    # interior of the skirt first, body over it
    out.append(f'<path d="{path(rim, True)}" fill="#5c1f2c" fill-opacity=".55"/>')
    sides = [point(t / 40, 0)[0] for t in range(41)] + [point(1, math.pi * i / 60)[0] for i in range(61)] \
        + [point(t / 40, math.pi)[0] for t in range(40, -1, -1)]
    out.append(gradient("skin", (0, "#ffb79c", .78), (.55, "#e8735f", .55), (1, "#a83a4c", .4)))
    out.append(f'<path d="{path(sides, True)}" fill="url(#skin)"/>')
    out.append(mesh)
    for ex in (-10.5, 9.5):
        ey = cy - 8.5 + ex * .1
        out.append(f'<circle cx="{cx + ex}" cy="{ey}" r="3.7" fill="#ffd9c8" fill-opacity=".9"/>'
                   f'<circle cx="{cx + ex}" cy="{ey}" r="2.9" fill="#12060c"/>'
                   f'<circle cx="{cx + ex - .9}" cy="{ey - 1}" r=".8" fill="#fff"/>')
    return svg(*out, tether())


def ridge(rng, points, rough):
    """
    Midpoint displacement of a polyline
    """
    for _ in range(5):
        fine = []
        for (x1, y1), (x2, y2) in zip(points, points[1:]):
            fine += [(x1, y1), ((x1 + x2) / 2 + rng.uniform(-rough, rough), (y1 + y2) / 2 + rng.uniform(-rough, rough) * .4)]
        points = fine + [points[-1]]
        rough *= .55
    return points


def snailfish(x, y, size, flip):
    return f'''<g transform="translate({x} {y}) scale({size * flip} {size})">
        <path d="M-4 0C-3.6 -3.6 1 -4 5 -2.6C10 -1 15 -1.6 21 -.3C15 1 10 1.6 5 2.6C0 3.8 -4 3 -4 0Z" fill="#ffd9d6"/>
        <path d="M-3.9 .6C0 1.6 8 .6 21 -.3C15 1 10 1.6 5 2.6C0 3.8 -3.8 3 -3.9 .6Z" fill="#d98f98" fill-opacity=".7"/>
        <path d="M1 1.4q3 3.6 6.4 2.6q-2 -2.6 -4.6 -3.4z" fill="#fff0ee" fill-opacity=".85"/>
        <circle cx="-1.9" cy="-.9" r=".5" fill="#1a0b12"/></g>'''


def hadal(_):
    rng = random.Random(21)
    out = [water(6), ruler(6000, 11500, 1000), snow(rng, 200, strength=.7)]
    floor = (10935 - 6000) / 5500 * H
    lamp = floor - 21
    out.append(glow("lamp", TETHER_X, lamp + 8, 112, "#bfe9ff", .5))
    # trench walls, far to near
    tones = ["#0d2b47", "#0a2139", "#07182b", "#040e1b"]
    for i, tone in enumerate(tones):
        inset = 1 - i * .2
        left = ridge(rng, [(66 * inset, -4), (70 * inset, 80), (88 * inset, 170), (116 * inset, 246), (138 * inset, H + 4)], 7)
        right = ridge(rng, [(W - 22 * inset, -4), (W - 20 * inset, 110), (W - 22 * inset, 200), (W - 19 * inset, 262), (W - 6 * inset, H + 4)], 4)
        for side, wall in ((0, left), (W, right)):
            out.append(f'<path d="{path(wall + [(side, H + 4), (side, -4)], True)}" fill="{tone}"/>')
            out.append(line(wall, "#8fd0f0", .25, .42 - i * .07))
            for k in range(1, 9):
                f = 1 - k * .1
                out.append(line([(side + (x - side) * f, y) for x, y in wall], "#8fd0f0", .12, .2 - k * .018))
    bed = ridge(rng, [(-4, floor - 9), (50, floor - 3), (110, floor), (TETHER_X, floor), (180, floor - 1), (W + 4, floor - 8)], 2)
    out.append(gradient("silt", (0, "#7f9fb0", 1), (.3, "#2a4c62", 1), (1, "#081522", 1)))
    out.append(f'<path d="{path(bed + [(W + 4, H + 4), (-4, H + 4)], True)}" fill="url(#silt)"/>')
    # light falling from the lander on to the silt
    out.append(gradient("beam", (0, "#eafaff", .75), (1, "#eafaff", .04)))
    for reach in (62, 40):
        out.append(f'<path d="M{TETHER_X - 5} {lamp + 8}L{TETHER_X - reach} {floor + 2}H{TETHER_X - 8}L{TETHER_X - 3} {lamp + 9}Z" '
                   f'fill="url(#beam)" fill-opacity=".6"/>')
    out.append(tether(0, lamp - 4))
    out.append(f'''<g transform="translate({TETHER_X} {lamp})">
        <path d="M-8 20.5L-5 5M8 20.5L5 5M-10 20.5h4M6 20.5h4M0 -4v3" stroke="#dbe7ec" stroke-width="1" stroke-linecap="round" fill="none"/>
        <rect x="-7" y="-1.5" width="14" height="6" rx="1.6" fill="{SIGNAL}"/>
        <path d="M0 -1.5h5.4a1.6 1.6 0 0 1 1.6 1.6v2.8a1.6 1.6 0 0 1 -1.6 1.6H0z" fill="#b8452b" fill-opacity=".6"/>
        <circle cy="9.4" r="5" fill="#dff3fa"/><path d="M0 4.4a5 5 0 0 1 0 10a7 7 0 0 0 0 -10z" fill="#7fa9bb"/>
        <circle cx="-1.6" cy="9" r="1.9" fill="#0a2435"/><circle cx="-2.2" cy="8.3" r=".5" fill="#fff"/>
        <circle cx="-5.6" cy="7" r="1.3" fill="#fff"/></g>''')
    for x, y, size, flip in ((112, floor - 9, .82, -1), (98, floor - 19, .5, 1)):
        out.append(snailfish(x, y, size, flip))
    for _ in range(26):
        x = TETHER_X - rng.uniform(12, 56)
        out.append(f'<path d="M{x:.1f} {floor + rng.uniform(-1, 3):.1f}q.9 -1.2 1.8 0" fill="none" stroke="#ffe9dc" '
                   f'stroke-width=".55" stroke-opacity=".85" stroke-linecap="round"/>')
    return svg(*out)
