"""Animated header: a 3D skeleton squats while the camera circles around it.

The knee bends the same way in every rep, but the angle measured in the 2D image changes
with the camera position. Both angles are computed from the skeleton, nothing is typed in.
Run: python build_hero.py
"""
import math
import pathlib

import numpy as np

from svgkit import THEMES, fmt, text

OUT = pathlib.Path(__file__).resolve().parents[1]
SECONDS, REPS, N = 13.0, 5, 130
ELEV = math.radians(8)
YAW0 = math.radians(58)
SHANK, THIGH, TORSO, UPPER, FORE = 0.43, 0.44, 0.50, 0.30, 0.27


def ik(a, b, la, lb, hint):
    """Middle joint of a two-bone chain from a to b that bends towards hint."""
    ab = b - a
    d = min(np.linalg.norm(ab), (la + lb) * 0.9995)
    u = ab / np.linalg.norm(ab)
    along = (la * la - lb * lb + d * d) / (2 * d)
    side = hint - np.dot(hint, u) * u
    return a + along * u + math.sqrt(max(la * la - along * along, 0)) * side / np.linalg.norm(side)


def pose(t):
    """17 COCO style joints plus the bar at loop position t in 0..1."""
    s = (0.5 - 0.5 * math.cos(2 * math.pi * REPS * t)) ** 1.15
    j = {}
    hip = np.array([0, 0.942 - 0.385 * s, -0.01 - 0.22 * s])
    lean = math.radians(6 + 34 * s)
    fwd, up = np.array([0, -math.sin(lean), math.cos(lean)]), np.array([0, math.cos(lean), math.sin(lean)])
    neck = hip + TORSO * up
    bar = neck - 0.055 * fwd + 0.015 * up
    for side, sx in (("l", 1), ("r", -1)):
        ankle = np.array([sx * 0.18, 0.08, -0.03])
        j[side + "ank"] = ankle
        j[side + "hip"] = hip + np.array([sx * 0.10, 0, 0])
        j[side + "kne"] = ik(ankle, j[side + "hip"], SHANK, THIGH, np.array([sx * 0.45, 0, 1.0]))
        j[side + "sho"] = neck + np.array([sx * 0.19, -0.02, 0])
        j[side + "wri"] = bar + np.array([sx * 0.40, 0, 0])
        j[side + "elb"] = ik(j[side + "sho"], j[side + "wri"], UPPER, FORE, np.array([sx * 0.3, -1.0, -0.35]))
        j[side + "ear"] = neck + 0.20 * up + np.array([sx * 0.075, 0, 0])
        j[side + "eye"] = neck + 0.235 * up + 0.085 * fwd + np.array([sx * 0.033, 0, 0])
        j[side + "end"] = bar + np.array([sx * 0.88, 0, 0])
        j[side + "plate"] = bar + np.array([sx * 0.72, 0, 0])
    j["nose"] = neck + 0.20 * up + 0.115 * fwd
    j["head"] = neck + 0.205 * up + 0.01 * fwd
    return j


def angle(a, b, c):
    u, v = a - b, c - b
    return math.degrees(math.acos(np.clip(np.dot(u, v) / np.linalg.norm(u) / np.linalg.norm(v), -1, 1)))


class Camera:
    def __init__(self, cx, ground, scale):
        self.cx, self.ground, self.scale = cx, ground, scale

    def __call__(self, p, yaw):
        x = p[0] * math.cos(yaw) + p[2] * math.sin(yaw)
        z = -p[0] * math.sin(yaw) + p[2] * math.cos(yaw)
        return np.array([self.cx + self.scale * x,
                         self.ground - self.scale * (p[1] * math.cos(ELEV) - z * math.sin(ELEV))])


def pts(ps):
    return " ".join(f"{fmt(p[0])},{fmt(p[1])}" for p in ps)


def simulate(cam):
    frames = []
    for i in range(N + 1):
        t = i / N
        yaw = YAW0 + 2 * math.pi * t
        j = pose(t)
        q = {k: cam(v, yaw) for k, v in j.items()}
        plates = []
        for s in "lr":
            c = j[s + "plate"]
            plates.append([cam(c + 0.215 * np.array([0, math.cos(a), math.sin(a)]), yaw)
                           for a in np.linspace(0, 2 * math.pi, 28, endpoint=False)])
        u, v = q["lhip"] - q["lkne"], q["lank"] - q["lkne"]
        a0, a1 = math.atan2(u[1], u[0]), math.atan2(v[1], v[0])
        d = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        r = 0.15 * cam.scale
        arc = [q["lkne"] + r * np.array([math.cos(a0 + d * k / 12), math.sin(a0 + d * k / 12)]) for k in range(13)]
        look = j["nose"] - j["head"]
        frames.append(dict(q=q, face=int(-look[0] * math.sin(yaw) + look[2] * math.cos(yaw) > 0), plates=plates, arc=arc,
                           a3=angle(j["lhip"], j["lkne"], j["lank"]),
                           a2=angle(q["lhip"], q["lkne"], q["lank"])))
    return frames


def build(theme, layout, still=None):
    c = THEMES[theme]
    phone = layout == "phone"
    W, H = (640, 940) if phone else (1200, 664)
    cam = Camera(*((320, 604, 232) if phone else (893, 482, 262)))
    fr = simulate(cam)
    k0 = still if still is not None else 0
    move = still is None
    dur = f'dur="{SECONDS:g}s" repeatCount="indefinite"'
    o = []

    def shape(get, style, tag="polyline", extra=""):
        a = "" if not move else f'<animate attributeName="points" {dur} values="{";".join(pts(get(f)) for f in fr)}"/>'
        o.append(f'<{tag} points="{pts(get(fr[k0]))}" {style} {extra}>{a}</{tag}>')

    def dot(get, r, fill):
        x, y = get(fr[k0])
        a = "" if not move else "".join(
            f'<animate attributeName="{n}" {dur} values="{";".join(fmt(get(f)[i]) for f in fr)}"/>'
            for i, n in enumerate(("cx", "cy")))
        o.append(f'<circle cx="{fmt(x)}" cy="{fmt(y)}" r="{r}" fill="{fill}">{a}</circle>')

    # ground: rings of points that turn with the camera
    for i, r in enumerate((0.36, 0.62, 0.88, 1.14)):
        n = round(28 + 26 * i)
        a = "" if not move else (f'<animate attributeName="stroke-dashoffset" {dur} from="0" to="-360"/>')
        o.append(f'<ellipse cx="{cam.cx}" cy="{cam.ground}" rx="{fmt(r * cam.scale)}" ry="{fmt(r * cam.scale * math.sin(ELEV))}" '
                 f'fill="none" stroke="{c["soft"]}" stroke-opacity="{0.85 - 0.14 * i:.2f}" stroke-width="{3.4 - 0.35 * i:.1f}" '
                 f'stroke-linecap="round" pathLength="360" stroke-dasharray="0 {360 / n:.4f}">{a}</ellipse>')

    limb = f'fill="none" stroke-width="{0.040 * cam.scale:.1f}" stroke-linecap="round" stroke-linejoin="round"'
    bar = f'fill="none" stroke="{c["soft"]}" stroke-width="{0.020 * cam.scale:.1f}" stroke-linecap="round"'
    shape(lambda f: f["plates"][1], f'fill="{c["faint"]}" stroke="{c["soft"]}" stroke-width="2.5" fill-opacity=".55"', "polygon")
    shape(lambda f: f["plates"][0], f'fill="{c["faint"]}" stroke="{c["soft"]}" stroke-width="2.5" fill-opacity=".55"', "polygon")
    shape(lambda f: [f["q"]["lend"], f["q"]["rend"]], bar)
    shape(lambda f: [f["q"][k] for k in ("lsho", "rsho", "rhip", "lhip")],
          f'fill="{c["ink"]}" fill-opacity=".10" stroke="{c["ink"]}" stroke-width="{0.040 * cam.scale:.1f}" stroke-linejoin="round"', "polygon")
    for s, col in (("r", c["right"]), ("l", c["left"])):
        shape(lambda f: [f["q"][s + k] for k in ("sho", "elb", "wri")], limb + f' stroke="{col}"')
        shape(lambda f: [f["q"][s + k] for k in ("hip", "kne", "ank")], limb + f' stroke="{col}"')
    hx, hy = fr[k0]["q"]["head"]
    a = "" if not move else "".join(
        f'<animate attributeName="{n}" {dur} values="{";".join(fmt(f["q"]["head"][i]) for f in fr)}"/>' for i, n in enumerate(("cx", "cy")))
    o.append(f'<circle cx="{fmt(hx)}" cy="{fmt(hy)}" r="{fmt(0.105 * cam.scale)}" fill="{c["page"]}" stroke="{c["ink"]}" '
             f'stroke-width="{0.036 * cam.scale:.1f}">{a}</circle>')
    o.append(f'<g opacity="{fr[k0]["face"]}">')
    if move:
        o.append(f'<animate attributeName="opacity" calcMode="discrete" {dur} values="{";".join(str(f["face"]) for f in fr[:-1])}"/>')
    for k, rad in (("leye", 0.014), ("reye", 0.014), ("nose", 0.020)):
        dot(lambda f: f["q"][k], fmt(rad * cam.scale), c["ink"])
    o.append("</g>")
    for s, col in (("r", c["right"]), ("l", c["left"])):
        for k in ("sho", "elb", "wri", "hip", "kne", "ank"):
            dot(lambda f: f["q"][s + k], fmt(0.036 * cam.scale), col)
            dot(lambda f: f["q"][s + k], fmt(0.016 * cam.scale), c["page"])
    shape(lambda f: f["arc"], f'fill="none" stroke="{c["cam"]}" stroke-width="{0.024 * cam.scale:.1f}" stroke-linecap="round"')

    # name and role
    def put(s, x, y, size, col, **kw):
        d, w = text(s, x, y, size, **kw)
        o.append(f'<path fill="{col}" d="{d}"/>')
        return w

    if phone:
        put("Ashwin Vignesh M", -2, 58, 66, c["ink"], wdth=106, wght=760)
        put("Computer vision and AI engineer", 2, 112, 34, c["soft"], wdth=100, wght=450)
        rx, ry, big, lab, gap = 502, 728, 60, 30, 66
        cx0, cx1, cy0, cy1 = 2, 638, 836, 926
    else:
        put("Ashwin", -4, 80, 92, c["ink"], wdth=125, wght=760)
        put("Vignesh M", -4, 172, 92, c["ink"], wdth=125, wght=760)
        put("Computer vision and AI engineer", 0, 238, 34, c["soft"], wdth=100, wght=450)
        rx, ry, big, lab, gap = 392, 390, 74, 27, 80
        cx0, cx1, cy0, cy1 = 0, 1198, 556, 652

    # live read-outs: digit strips that jump to the value of the current frame
    defs = []

    def number(key, x, y, size, col, name):
        digits = [text(str(d), 0, 0, size, wdth=88, wght=680, tabular=True) for d in range(10)]
        dw, lh = digits[0][1], size * 1.2
        strip = "".join(f'<path d="{d}" transform="translate(0 {fmt(i * lh)})"/>' for i, (d, _) in enumerate(digits))
        defs.append(f'<g id="{name}">{strip}</g>'
                    f'<clipPath id="{name}c"><rect x="{fmt(x - 4)}" y="{fmt(y - size * 0.82)}" width="{fmt(dw * 3 + 8)}" height="{fmt(size * 0.92)}"/></clipPath>')
        vals = [round(f[key]) for f in fr]
        g = []
        for place in range(3):
            div = 10 ** (2 - place)
            pos = []
            for v in vals:
                blank = place == 0 and v < 100
                pos.append(f"{fmt(x + place * dw)} {fmt(y + size * 2 if blank else y - (v // div % 10) * lh)}")
            a = "" if not move else (f'<animateTransform attributeName="transform" type="translate" calcMode="discrete" {dur} '
                                     f'values="{";".join(pos[:-1])}"/>')
            g.append(f'<g transform="translate({pos[k0]})"><use href="#{name}"/>{a}</g>')
        o.append(f'<g clip-path="url(#{name}c)" fill="{col}">{"".join(g)}</g>')
        d, w = text("°", x + 3 * dw, y, size, wdth=88, wght=680)
        o.append(f'<path fill="{col}" d="{d}"/>')
        return x + 3 * dw + w

    number("a3", rx, ry, big, c["ink"], "p")
    put("Knee angle in 3D", 0, ry - big * 0.13, lab, c["ink"], wdth=96, wght=520)
    number("a2", rx, ry + gap, big, c["cam"], "q")
    put("Knee angle in the camera image", 0, ry + gap - big * 0.13, lab, c["cam"], wdth=96, wght=520)

    # both angles over the whole loop
    def ty(a):
        return cy1 - (a - 55) / (180 - 55) * (cy1 - cy0)

    def tx(i):
        return cx0 + (cx1 - cx0) * i / N

    for key, col, w in (("a2", c["cam"], 3.2), ("a3", c["ink"], 3.2)):
        o.append(f'<polyline fill="none" stroke="{col}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round" '
                 f'points="{pts([(tx(i), ty(f[key])) for i, f in enumerate(fr)])}"/>')
    x = fmt(tx(k0))
    slide = "" if not move else "".join(f'<animate attributeName="{n}" {dur} from="{fmt(cx0)}" to="{fmt(cx1)}"/>' for n in ("x1", "x2"))
    o.append(f'<line x1="{x}" x2="{x}" y1="{cy0 - 8}" y2="{cy1 + 8}" stroke="{c["soft"]}" stroke-width="2">{slide}</line>')
    for key, col in (("a2", c["cam"]), ("a3", c["ink"])):
        a = "" if not move else (f'<animate attributeName="cx" {dur} from="{fmt(cx0)}" to="{fmt(cx1)}"/>'
                                 f'<animate attributeName="cy" {dur} values="{";".join(fmt(ty(f[key])) for f in fr)}"/>')
        o.append(f'<circle cx="{x}" cy="{fmt(ty(fr[k0][key]))}" r="8" fill="{col}" stroke="{c["page"]}" stroke-width="3">{a}</circle>')

    title = ("Ashwin Vignesh M, computer vision and AI engineer. A skeleton does barbell squats while the camera circles it. "
             "The 3D knee angle repeats every rep, the angle in the camera image does not.")
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-6 0 {W + 12} {H}" role="img" aria-label="{title}">'
           f'<title>{title}</title><defs>{"".join(defs)}</defs>{"".join(o)}</svg>')
    name = f'hero-{layout}-{theme}{"" if move else "-still"}.svg'
    (OUT / name).write_text(svg, encoding="utf-8")
    return name, len(svg), fr


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for theme in THEMES:
        for layout in ("wide", "phone"):
            name, size, fr = build(theme, layout)
            print(name, size // 1024, "KB")
        print(build(theme, "wide", still=35)[0])
    a3, a2 = [f["a3"] for f in fr], [f["a2"] for f in fr]
    print("3D knee angle", round(min(a3)), "to", round(max(a3)))
    print("deepest point of each rep, 2D:", [round(min(a2[i * 26:(i + 1) * 26])) for i in range(REPS)])
    gap = max(range(N), key=lambda i: abs(a2[i] - a3[i]))
    print("largest gap", round(a3[gap]), "in 3D,", round(a2[gap]), "in the image, frame", gap)
