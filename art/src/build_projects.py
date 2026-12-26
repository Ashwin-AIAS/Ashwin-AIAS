"""One small drawing per project. Each one shows the idea behind the project, not decoration.
Run: python build_projects.py
"""
import math
import pathlib
import random

import numpy as np

from svgkit import fmt, text

OUT = pathlib.Path(__file__).resolve().parents[1]
W, H = 400, 190
COLORS = dict(ink="#E9F2F4", soft="#8FA6AF", faint="#33505A", left="#FF922B", right="#4DABF7", cam="#FF6B9A", page="#0A1A21")


def mix(a, b, t):
    pa, pb = (tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) for h in (a, b))
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(pa, pb))


def save(name, c, title, css, body):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-26 -24 {W + 52} {H + 48 + 18}" role="img" aria-label="{title}"><title>{title}</title>'
           f'<style>{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style><rect x="-26" y="-24" width="{W + 52}" height="{H + 48}" rx="14" fill="{c["page"]}"/>{body}</svg>')
    (OUT / f"{name}.svg").write_text(svg, encoding="utf-8")
    return len(svg)


def word(s, x, y, size, col, **kw):
    kw.setdefault("wdth", 88)
    kw.setdefault("wght", 680)
    return f'<path fill="{col}" d="{text(s, x, y, size, **kw)[0]}"/>'


def phone(x, y, c):
    return (f'<rect x="{x - 21}" y="{y - 38}" width="42" height="76" rx="8" fill="{c["page"]}" stroke="{c["ink"]}" stroke-width="4"/>'
            f'<path d="M{x - 6} {y + 30}h12" stroke="{c["ink"]}" stroke-width="3" stroke-linecap="round"/>')


def posecoach(c):
    # one frame, ten times slower than real time: 105 ms out, 58.5 ms on the server, 105 ms back
    y1, y2, a, b = 50, 142, 29, 246
    css = (f'.f{{animation:f 2.69s linear infinite}}@keyframes f{{0%{{transform:none}}39%{{transform:translateX({b - a - 32}px)}}'
           f'61%{{transform:translateX({b - a - 32}px)}}100%{{transform:none}}}}'
           '.s{animation:s 2.69s linear infinite}@keyframes s{0%,38%{fill-opacity:0}40%,60%{fill-opacity:.9}62%,100%{fill-opacity:0}}'
           f'.o{{animation:o .75s linear infinite;transform-origin:{a}px {y2 - 4}px}}@keyframes o{{to{{transform:rotate(360deg)}}}}')
    srv = "".join(f'<rect x="{b - 22}" y="{y1 - 30 + 21 * i}" width="52" height="17" rx="3" fill="{c["page"]}" stroke="{c["ink"]}" stroke-width="4"/>'
                  f'<rect class="s" x="{b - 16}" y="{y1 - 24.5 + 21 * i}" width="40" height="6" rx="1" fill="{c["ink"]}" fill-opacity="0"/>' for i in range(3))
    body = (f'<path d="M{a + 26} {y1}H{b - 28}" stroke="{c["cam"]}" stroke-width="4" stroke-dasharray="1 10" stroke-linecap="round"/>'
            + phone(a, y1, c) + srv + f'<circle class="f" cx="{a + 0}" cy="{y1}" r="8.5" fill="{c["cam"]}"/>'
            + phone(a, y2, c) + f'<circle cx="{a}" cy="{y2 - 4}" r="10" fill="none" stroke="{c["faint"]}" stroke-width="3"/>'
            f'<circle class="o" cx="{a}" cy="{y2 - 14}" r="6" fill="{c["right"]}"/>'
            + word("269 ms", 398, y1 + 11, 32, c["cam"], anchor="end") + word("75 ms", 398, y2 + 11, 32, c["right"], anchor="end"))
    return save("posecoach", c, "One frame travels from the phone to a server and back in 269 ms. On the phone alone it takes 75 ms.", css, body)


def minicnn(c):
    # Im2Col: every 3 x 3 window of the image becomes one column of the matrix
    rnd = random.Random(4)
    val = [[rnd.random() for _ in range(4)] for _ in range(4)]
    s, gx, gy, m, mx, my = 37, 20, 21, 17, 286, 18
    shade = [[mix(c["right"], c["left"], v) for v in row] for row in val]
    steps = [(0, 0), (0, 1), (1, 0), (1, 1)]
    css = "@keyframes w{" + "".join(
        f"{25 * i}%,{25 * i + 24.9}%{{transform:translate({q * s}px,{p * s}px)}}" for i, (p, q) in enumerate(steps)) + "}.w{animation:w 5.2s infinite}"
    body = "".join(f'<rect x="{gx + q * s}" y="{gy + p * s}" width="{s - 3}" height="{s - 3}" rx="3" fill="{shade[p][q]}"/>' for p in range(4) for q in range(4))
    for k, (p, q) in enumerate(steps):
        on = 25 * k
        css += (f".c{k}{{animation:c{k} 5.2s infinite}}@keyframes c{k}{{0%{{opacity:{1 if k == 0 else .13}}}"
                + (f"{on - .1}%{{opacity:.13}}" if k else "") + f"{on}%,99.9%{{opacity:1}}100%{{opacity:{1 if k == 0 else .13}}}}}")
        body += f'<g class="c{k}">' + "".join(
            f'<rect x="{mx + k * (m + 5)}" y="{my + n * m}" width="{m}" height="{m - 2}" rx="2" fill="{shade[p + n // 3][q + n % 3]}"/>' for n in range(9)) + "</g>"
    body += (f'<rect class="w" x="{gx - 3.5}" y="{gy - 3.5}" width="{3 * s + 4}" height="{3 * s + 4}" rx="5" fill="none" stroke="{c["ink"]}" stroke-width="5"/>'
             f'<path d="M196 95h58m-14-13l14 13l-14 13" fill="none" stroke="{c["ink"]}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>')
    return save("minicnn", c, "Im2Col: a 3 by 3 window slides over an image and each position becomes one column of a matrix.", css, body)


def rag(c):
    # reciprocal rank fusion, as in the repo: score = 1 / (60 + vector rank) + 1 / (60 + keyword rank)
    vec, kw = ["C", "A", "B", "D"], ["A", "D", "E", "B"]
    ln = {"A": (56, 40), "B": (48, 58), "C": (58, 34), "D": (44, 52), "E": (54, 46)}

    def score(d):
        return sum(1 / (61 + r.index(d)) for r in (vec, kw) if d in r)

    out = sorted(ln, key=score, reverse=True)
    y4, y5 = [26 + 46 * i for i in range(4)], [22 + 36.5 * i for i in range(5)]
    css = (".b{stroke-dasharray:26 200;animation:b 2.8s cubic-bezier(.5,0,.4,1) infinite}"
           "@keyframes b{0%{stroke-dashoffset:26}65%,100%{stroke-dashoffset:-170}}")
    body = ""

    def passage(x, yy, d, col, op):
        a, b = ln[d]
        return (f'<g opacity="{op}"><rect x="{x}" y="{yy - 11}" width="6" height="23" rx="2" fill="{col}"/>'
                f'<path d="M{x + 15} {yy - 5}h{a}M{x + 15} {yy + 7}h{b}" stroke="{c["ink"]}" stroke-width="4.5" stroke-linecap="round"/></g>')

    for ranks, col, x0, x1, xt in ((vec, c["right"], 88, 152, 8), (kw, c["left"], 312, 248, 318)):
        for d in sorted(ranks, key=lambda d: d == out[0]):
            ya, yb, top = y4[ranks.index(d)], y5[out.index(d)], d == out[0]
            path = f"M{x0} {ya}C{(x0 + x1) / 2} {ya} {(x0 + x1) / 2} {fmt(yb)} {x1} {fmt(yb)}"
            body += passage(xt, ya, d, col, 1 if top else .5)
            body += f'<path d="{path}" fill="none" stroke="{col if top else c["faint"]}" stroke-width="3"/>'
            if top:
                body += f'<path class="b" d="{path}" fill="none" stroke="{col}" stroke-width="7.5" stroke-linecap="round"/>'
    for i, d in enumerate(out):
        body += passage(162, y5[i], d, c["cam"] if i == 0 else c["soft"], 1 if i == 0 else .5)
    body += f'<rect x="153" y="3" width="94" height="38" rx="6" fill="none" stroke="{c["cam"]}" stroke-width="4"/>'
    return save("rag", c, "Two rankings of the same passages, one by meaning and one by keyword, merge into one list. The passage near the top of both comes first.", css, body)


def jarvis(c):
    rnd = random.Random(7)
    n, body = 31, ""
    css = ("@keyframes v{0%,46%,100%{transform:scaleY(calc(.07 + var(--a) * .22))}8%{transform:scaleY(var(--a))}18%{transform:scaleY(var(--b))}28%{transform:scaleY(var(--c))}38%{transform:scaleY(var(--d))}}"
           ".v{animation:v 5s ease-in-out -3.4s infinite;transform-origin:0 48px}")
    for i in range(n):
        env = math.exp(-((i - (n - 1) / 2) / 8.5) ** 2)
        a = [max(.08, env * (0.35 + 0.65 * rnd.random())) for _ in range(4)]
        x = 14 + i * 12.4
        body += (f'<rect class="v" x="{fmt(x - 3)}" y="8" width="6" height="80" rx="3" fill="{mix(c["left"], c["cam"], i / n)}" '
                 f'transform="translate(0 48) scale(1 {a[0]:.2f}) translate(0 -48)" style="--a:{a[0]:.2f};--b:{a[1]:.2f};--c:{a[2]:.2f};--d:{a[3]:.2f}"/>')
    cmd, w = text("list files", 44, 136, 27, wdth=88, wght=560)
    css += (f"@keyframes t{{0%,44%{{width:0}}60%,96%{{width:{w + 6:.0f}px}}100%{{width:0}}}}.t{{animation:t 5s steps(10) -3.4s infinite}}"
            "@keyframes r{0%,63%{opacity:0}66%,97%{opacity:1}100%{opacity:0}}.r{animation:r 5s -3.4s infinite}")
    body += (f'<path d="M16 117l11 10l-11 10" fill="none" stroke="{c["ink"]}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>'
             f'<clipPath id="k"><rect class="t" x="40" y="108" width="{w + 6:.0f}" height="40"/></clipPath><path clip-path="url(#k)" fill="{c["ink"]}" d="{cmd}"/>'
             f'<path class="r" d="M46 158h96M46 175h64M190 158h70M190 175h104" stroke="{c["soft"]}" stroke-width="5" stroke-linecap="round"/>')
    return save("jarvis", c, "A voice waveform turns into a typed terminal command and its output.", css, body)


def fusion(c):
    # real output of multisensor_fusion_demo.py (seed 0), saved in fusion_track.npz
    d = np.load(pathlib.Path(__file__).parent / "fusion_track.npz")
    est, lid, cam, n = d["est"], d["lidar"], d["camera"], len(d["est"])
    pts = np.vstack([est, lid[~np.isnan(lid[:, 0])], cam[~np.isnan(cam[:, 0])]])
    lo, hi = pts.min(0), pts.max(0)

    def pos(p):
        return 12 + (p[0] - lo[0]) / (hi[0] - lo[0]) * (W - 24), H - 11 - (p[1] - lo[1]) / (hi[1] - lo[1]) * (H - 22)

    T, end = 9.0, .80  # seconds per loop, share of the loop in which the track is drawn
    css, body = "", ""
    bins = 40
    for b in range(bins):
        s = b / bins * end * 100
        css += f"@keyframes a{b}{{0%,{max(s, .01):.1f}%{{opacity:.12}}{s + 1.5:.1f}%,96%{{opacity:1}}100%{{opacity:.12}}}}"
        r = range(int(b * n / bins), int((b + 1) * n / bins))
        ld = "".join("M{} {}h0".format(*map(fmt, pos(lid[k]))) for k in r if not np.isnan(lid[k][0]))
        cd = "".join("M{} {}h0".format(*map(fmt, pos(cam[k]))) for k in r if not np.isnan(cam[k][0]))
        body += f'<g style="animation:a{b} {T}s linear -{T * end:.1f}s infinite" stroke-linecap="round">'
        body += f'<path d="{ld}" stroke="{c["right"]}" stroke-width="6"/>' if ld else ""
        body += f'<path d="{cd}" stroke="{c["cam"]}" stroke-width="11"/>' if cd else ""
        body += "</g>"
    line = [pos(est[k]) for k in range(0, n, 8)]
    leng = sum(math.dist(p, q) for p, q in zip(line, line[1:]))
    # dash offsets follow the time stamps, so line and measurements stay in step
    acc, kf = 0.0, ["0%{stroke-dashoffset:" + f"{leng:.0f}" + "}"]
    for i, (p, q) in enumerate(zip(line, line[1:]), 1):
        acc += math.dist(p, q)
        if i % 6 == 0 or i == len(line) - 1:
            kf.append(f"{i / (len(line) - 1) * end * 100:.1f}%{{stroke-dashoffset:{leng - acc:.0f}}}")
    css += f"@keyframes l{{{''.join(kf)}100%{{stroke-dashoffset:0}}}}.l{{stroke-dasharray:{leng + 2:.0f};animation:l {T}s linear -{T * end:.1f}s infinite}}"
    body += f'<path class="l" d="M{"L".join(f"{fmt(x)} {fmt(y)}" for x, y in line)}" fill="none" stroke="{c["ink"]}" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"/>'
    return save("fusion", c, "Scattered camera positions and denser LiDAR positions around one smooth line, the track a Kalman filter estimates from both and from radar speed.", css, body)


def bat(c):
    # equal time steps: the bat moves furthest between two steps where it is fastest
    px, py, r0, r1, a0, a1 = 200, 104, 26, 122, math.radians(-205), math.radians(38)

    def ease(t, p1=.62, p2=.30):
        lo, hi = 0., 1.
        for _ in range(40):
            m = (lo + hi) / 2
            x = 3 * m * (1 - m) ** 2 * p1 + 3 * m * m * (1 - m) * p2 + m ** 3
            lo, hi = (m, hi) if x < t else (lo, m)
        return 3 * lo * lo * (1 - lo) + lo ** 3

    def at(t, r):
        a = a0 + (a1 - a0) * ease(t)
        return px + r * math.cos(a), py + r * math.sin(a) * .70

    n = 90
    v = [math.dist(at(i / n, r1), at((i + 1) / n, r1)) for i in range(n)]
    top = max(v)
    body = (f'<g fill="none" stroke="{c["ink"]}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round">'
            f'<circle cx="{px - 4}" cy="{py - 40}" r="11" stroke-width="5"/><path d="M{px - 3} {py - 22}L{px} {py + 30}L{px - 20} {py + 80}M{px} {py + 30}L{px + 24} {py + 80}"/></g>')
    for i in range(0, 13):
        (x0, y0), (x1, y1) = at(i / 12, r0), at(i / 12, r1)
        body += f'<path d="M{fmt(x0)} {fmt(y0)}L{fmt(x1)} {fmt(y1)}" stroke="{c["faint"]}" stroke-width="4" stroke-linecap="round"/>'
    for i in range(n):
        (x0, y0), (x1, y1) = at(i / n, r1), at((i + 1) / n, r1)
        q = v[i] / top
        body += f'<path d="M{fmt(x0)} {fmt(y0)}L{fmt(x1)} {fmt(y1)}" stroke="{mix(c["right"], c["left"], q)}" stroke-width="{3 + 7 * q:.1f}" stroke-linecap="round"/>'
    k = v.index(top)
    x, y = at((k + .5) / n, r1)
    body += f'<circle cx="{fmt(x)}" cy="{fmt(y)}" r="13" fill="none" stroke="{c["cam"]}" stroke-width="4.5"/>'
    css = (f"@keyframes s{{0%{{transform:rotate({math.degrees(a0):.1f}deg);animation-timing-function:cubic-bezier(.62,0,.3,1)}}"
           f"45%,92%{{transform:rotate({math.degrees(a1):.1f}deg)}}100%{{transform:rotate({math.degrees(a0):.1f}deg)}}}}.s{{transform:rotate(-62deg);animation:s 3.4s infinite}}")
    body += (f'<g transform="translate({px} {py}) scale(1 .7)"><line class="s" x1="{r0}" x2="{r1}" y1="0" y2="0" stroke="{c["ink"]}" stroke-width="8" '
             'stroke-linecap="round" vector-effect="non-scaling-stroke"/></g>')
    return save("batswing", c, "A bat drawn at equal time steps. The trail turns orange and thick where the tip is fastest.", css, body)


if __name__ == "__main__":
    print({f.__name__: f"{f(COLORS) // 1024} KB" for f in (posecoach, minicnn, rag, jarvis, fusion, bat)})
