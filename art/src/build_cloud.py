"""Animated header: one cloud of points that turns into four projects.

Every scene is a 3D model made of the same points, seen by a camera that moves slowly around it.
Run: python build_cloud.py
"""
import math
import pathlib

import numpy as np

from figure import Body, V, squat, swing, unit, walk
from svgkit import text

OUT = pathlib.Path(__file__).resolve().parents[1]
C = dict(panel="#0A1A21", ink="#E9F2F4", soft="#8FA6AF", dim="#3D5963", left="#FF922B", right="#4DABF7", pink="#FF6B9A")
T, MORPH, GROUPS = 21.0, 1.15, 24
SPAN = [(0.0, 5.0), (5.0, 10.6), (10.6, 15.3), (15.3, T)]  # start of a scene, start of the next one
RISE = [math.radians(a) for a in (7, 17, 7, 6)]
LOOK = [(62, 14, 2.0), (-32, 7, 7.4), (14, 8, 12.6), (-2, 5, 17.7)]  # camera direction, degrees per second, at this second
# scale of each scene, shift to the right and up, for the wide and the tall picture
WIDE = ([1.12, .95, 1.03, .70], [40, 2, 30, 82], [14, 34, 8, 12])
TALL = ([1.22, .74, 1.02, .70], [8, -12, -4, 0], [40, 60, 20, 20])
SAY = [("PoseCoach", "Joint angles from one phone camera"),
       ("3D perception", "My thesis field: segmentation and object detection"),
       ("Cricket bat swing", "Speed of the bat tip, measured from video"),
       ("Document search", "Answers that cite the passage they come from")]


def mix(a, b, t):
    pa, pb = (tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) for h in (a, b))
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(pa, pb))


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * x * (x * (6 * x - 15) + 10)


def rings(n, radii, y=0.0, keep=lambda p: np.ones(len(p), bool), rng=None):
    """n points on circles, like the lines a spinning LiDAR draws on the ground."""
    radii = np.asarray(radii, float)
    m = n
    while True:
        share = np.maximum((radii / radii.sum() * m).astype(int), 6)
        p = np.concatenate([np.stack([r * np.cos(a), np.full(k, y), r * np.sin(a)], 1)
                            for r, k in zip(radii, share) for a in [np.arange(k) / k * 2 * np.pi + r]])
        p = p[keep(p)]
        if len(p) >= n:
            return p[np.sort(rng.permutation(len(p))[:n])]
        m = int(m * 1.12) + 1


class Scenes:
    def __init__(self, per_group, seed=3):
        rng = np.random.default_rng(seed)
        g = self.g = per_group
        self.n = g * GROUPS
        # 1: squat with a barbell. torso 4, head 1, legs 3 + 3, arms 2 + 2, bar 4, floor 5
        self.a = Body(dict(torso=4 * g, head=g, lleg=3 * g, rleg=3 * g, larm=2 * g, rarm=2 * g), rng)
        k = 4 * g
        disc = []
        for sx in (1, -1):
            m = k * 9 // 20
            r = np.sqrt(np.linspace(0.02, 1, m)) * 0.225
            r[m // 2:] = 0.225
            a = np.arange(m) * 2.39996
            a[m // 2:] = np.linspace(0, 2 * np.pi, m - m // 2, endpoint=False)
            disc.append(np.stack([np.where(np.arange(m) % 2, .70, .74) * sx, r * np.cos(a), r * np.sin(a)], 1))
        m = k - sum(map(len, disc))
        self.bar = np.concatenate(disc + [np.stack([np.linspace(-.92, .92, m), np.zeros(m), np.zeros(m)], 1)])
        self.floor_a = rings(5 * g, [.45, .75, 1.05, 1.35, 1.65], rng=rng)
        # 2: street. car 10, person 3, building 1, tree 1, ground 9
        self.car = self.make_car(10 * g, rng)
        self.ped = Body(dict(torso=g, head=g // 3, lleg=g // 2, rleg=g // 2, larm=g // 4, rarm=3 * g - 2 * g - g // 3 - g // 4), rng)
        i = np.arange(g)
        self.build = np.stack([i % 11 * .40 - 3.5, .35 + i // 11 * 3.3 / max(g // 11 - 1, 1), np.full(g, -3.5)], 1)
        z = 1 - 2 * (i + .5) / g
        a = i * 2.39996
        crown = np.stack([.85 * np.sqrt(1 - z * z) * np.cos(a), 2.35 + .80 * z, .85 * np.sqrt(1 - z * z) * np.sin(a)], 1)
        m = g // 7
        crown[:m] = np.stack([.05 * np.cos(a[:m]), np.linspace(0, 1.6, m), .05 * np.sin(a[:m])], 1)
        self.tree = crown + V(2.0, 0, -2.5)
        clear = lambda p: ~((np.abs(p[:, 0] + .55) < 2.3) & (np.abs(p[:, 2]) < 1.05)) & (p[:, 2] > -3.3)
        self.ground = rings(9 * g, np.array([1.3, 1.75, 2.25, 2.8, 3.45, 4.2, 5.05, 6.0]), keep=clear, rng=rng)
        # 3: batter. body 13, bat 2, trail 4, floor 5
        self.c = Body(dict(torso=4 * g, head=g, lleg=2 * g, rleg=2 * g, larm=2 * g, rarm=2 * g), rng)
        self.blade = np.stack([np.linspace(0, 1, 2 * g), rng.random(2 * g) * 2 - 1, rng.choice([-1., 1.], 2 * g)], 1)
        q = np.linspace(0, 1, 1200)
        tips = np.array([swing(x)["tip"] for x in q])
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(tips, axis=0), axis=1))])
        self.trail_q = np.interp((np.arange(4 * g) + .5) / (4 * g) * s[-1], s, q)
        self.trail = np.array([swing(x)["tip"] for x in self.trail_q])
        inner = np.array([swing(x)["grip"] for x in self.trail_q])
        self.trail += (inner - self.trail) * (rng.random((4 * g, 1)) ** 2.2 * .42)
        self.floor_c = rings(5 * g, [.45, .75, 1.05, 1.35, 1.65], rng=rng)
        # 4: five pages, 4 groups each, then the cited passages (2) and the question (2)
        self.pages, self.mid = self.make_pages(rng)

    @staticmethod
    def make_car(n, rng):
        """Only the surfaces that the scanner can see: near side, front, hood, windshield, roof."""
        prof = np.array([(-2.2, .50), (-2.18, .90), (-1.72, 1.00), (-1.10, 1.42), (.28, 1.45), (1.08, 1.00), (2.05, .84), (2.2, .55)])
        X, Y = prof.T
        inset = lambda y: np.interp(y, [.95, 1.45], [0, .22])
        sees = []
        for py in np.arange(.26, 1.44, .074):  # near side
            px = np.arange(-2.19, 2.2, .062)
            ok = py < np.interp(px, X, Y) - .02
            for wx in (-1.34, 1.38):
                ok &= np.hypot(px - wx, py - .33) > .40
            glass = (py > 1.03) & (py < 1.36) & (px > -1.12 + (py - 1.03) * .9) & (px < .92 - (py - 1.03) * 1.5) & (np.abs(px + .32) > .05)
            px = px[ok & ~glass]
            sees.append(np.stack([px, np.full(len(px), py), np.full(len(px), .90) - inset(py)], 1))
        for wx in (-1.34, 1.38):  # wheels
            for rad, k in ((.34, 30), (.29, 26), (.12, 10)):
                a = np.arange(k) / k * 2 * np.pi
                sees.append(np.stack([wx + rad * np.cos(a), .34 + rad * np.sin(a), np.full(k, .90)], 1))
        for py in np.arange(.30, .84, .074):  # front with two lights
            pz = np.arange(-.86, .87, .075)
            pz = pz[~((np.abs(np.abs(pz) - .62) < .16) & (abs(py - .67) < .06))]
            sees.append(np.stack([np.full(len(pz), 2.2 - .10 * (py - .3)), np.full(len(pz), py), pz], 1))
        for u in np.concatenate([np.linspace(0, 1, 7)[1:] * .33, .33 + np.linspace(0, 1, 6) * .27, .60 + np.linspace(0, 1, 7)[1:] * .40]):
            seg = np.concatenate([[0], np.cumsum(np.hypot(np.diff(X[::-1]), np.diff(Y[::-1])))])
            seg = seg[1:6] - seg[1]
            px, py = np.interp(u * seg[-1], seg, X[::-1][1:6]), np.interp(u * seg[-1], seg, Y[::-1][1:6])
            pz = np.arange(-.86 + inset(py), .87 - inset(py), .095)
            if 1.03 < py < 1.40 and px > 0:
                pz = pz[[0, -1]]  # the windshield lets the beam through
            sees.append(np.stack([np.full(len(pz), px), np.full(len(pz), py), pz], 1))
        p = np.concatenate(sees)
        i = np.sort(rng.permutation(len(p))[:n]) if len(p) >= n else np.sort(np.concatenate([np.arange(len(p)), rng.integers(0, len(p), n - len(p))]))
        return p[i] + V(-.55, 0, 0)

    def make_pages(self, rng):
        g, pts, mids = self.g, [], []
        for i in range(5):
            m = 4 * g
            e = m * 30 // 100
            u = np.linspace(0, 1, e, endpoint=False) * 4
            w, h = .47, .64
            edge = np.select([(u < 1)[:, None], (u < 2)[:, None], (u < 3)[:, None]],
                             [np.stack([-w + 2 * w * u, np.full(e, h)], 1), np.stack([np.full(e, w), h - 2 * h * (u - 1)], 1),
                              np.stack([w - 2 * w * (u - 2), np.full(e, -h)], 1)], np.stack([np.full(e, -w), -h + 2 * h * (u - 3)], 1))
            rows = 9
            ends = rng.uniform(.45, .84, rows); ends[[2, 5, 8]] *= .6
            k = m - e
            row = rng.choice(rows, k, p=ends / ends.sum())
            line = np.stack([-.37 + rng.random(k) * ends[row] * .88, .48 - row * .12], 1)
            xy = np.concatenate([edge, line])
            a = math.radians((i - 2) * 25)
            c = V(2.35 * math.sin(a), 1.12, 2.35 * (math.cos(a) - 1) + .55)
            r = V(math.cos(a), 0, -math.sin(a))
            pts.append(c + xy[:, :1] * r + xy[:, 1:] * V(0, 1, 0))
            mids.append((c, r))
        cited = []
        for (i, row), m in zip(((1, 3), (3, 6)), (g, g)):
            c, r = mids[i]
            cited.append(c + (-.37 + rng.random((m, 1)) * .74) * r + (.48 - row * .12 + rng.uniform(-.028, .028, (m, 1))) * V(0, 1, 0))
        z = 1 - 2 * (np.arange(2 * g) + .5) / (2 * g)
        a = np.arange(2 * g) * 2.39996
        ball = .16 * np.stack([np.sqrt(1 - z * z) * np.cos(a), z, np.sqrt(1 - z * z) * np.sin(a)], 1) + V(0, .52, 1.75)
        return np.concatenate(pts + cited + [ball]), [mids[1][0] + (.48 - .36) * V(0, 1, 0), mids[3][0] + (.48 - .72) * V(0, 1, 0)]

    # every scene returns points in meters of a 1.75 m person, so that one camera fits all
    def scene(self, i, t):
        t0, t1 = SPAN[i]
        if i == 0:
            tt = t if t < T - 3 else t - T
            s = .5 - .5 * math.cos(2 * math.pi * (tt - .9) / 2.35)
            j = self.ja = squat(max(s, 0) ** 1.1)
            return np.concatenate([self.a(j), self.bar + j["bar"], self.floor_a])
        if i == 1:
            p = self.ped(walk((t - t0) * .95))
            off = V(2.75, 0, 1.0 - .30 * (t - t0))
            p = p * V(-1, 1, -1) + off  # crosses in front of the car
            self.pb = p
            return np.concatenate([self.car, p, self.build, self.tree, self.ground]) * .56 + V(0, 0, 0)
        if i == 2:
            q = self.q = float(self.quick((t - t0 - 1.35) / .95))
            j = self.jc = swing(q)
            u, w, d = self.blade.T
            broad = unit(np.cross(j["bat"], V(0.1, 0, 1)))
            half = np.where(u < .32, .014, .054)
            bat = j["grip"] + (u * .86 - .02)[:, None] * j["bat"] + (w * half)[:, None] * broad + (d * .016)[:, None] * V(0, 0, 1)
            wait = self.trail_q > q
            tr = np.where(wait[:, None], j["tip"] + (self.trail - j["tip"]) * 0 + (self.blade[:1, 1:2] * 0), self.trail)
            return np.concatenate([self.c(j), bat, tr, self.floor_c])
        bob = .03 * math.sin((t - t0) * 1.5)
        return self.pages + V(0, bob, 0)

    @staticmethod
    def quick(x):
        x = min(max(x, 0.), 1.)
        return x ** 2.4 / (x ** 2.4 + (1 - x) ** 1.7) if 0 < x < 1 else x


def colors(sc):
    """Color of each of the 24 groups in each scene."""
    a = [C["ink"]] * 5 + [C["left"]] * 3 + [C["right"]] * 3 + [C["left"]] * 2 + [C["right"]] * 2 + [C["soft"]] * 4 + [C["dim"]] * 5
    b = [C["pink"]] * 10 + [C["left"]] * 3 + [C["soft"]] + [C["right"]] + [mix(C["dim"], C["right"], .22)] * 9
    c = [C["ink"]] * 13 + [C["left"]] * 2 + [C["dim"]] * 4 + [C["dim"]] * 5
    d = [C["soft"]] * 20 + [C["pink"]] * 2 + [C["left"]] * 2
    g = sc.g
    v = np.abs(np.gradient(np.linalg.norm(np.diff(np.array([swing(x)["tip"] for x in np.linspace(0, 1, 400)]), axis=0), axis=1).cumsum()))
    for k in range(4):  # speed of the bat tip when it passed this part of the trail
        q = sc.trail_q[k * g:(k + 1) * g].mean()
        c[15 + k] = [mix(C["right"], C["pink"], .10), mix(C["right"], C["pink"], .75), C["pink"], mix(C["pink"], C["left"], .55)][k]
    return [a, b, c, d]


WIDTH = [  # dot size of the groups per scene, in units of the wide picture
    [4.6] * 15 + [4.2] * 4 + [3.0] * 5, [4.1] * 10 + [4.1] * 3 + [3.4] * 2 + [2.8] * 9,
    [4.6] * 13 + [4.6] * 2 + [4.0] * 4 + [3.0] * 5, [3.7] * 20 + [5.2] * 2 + [4.4] * 2]


def frame_times():
    """Dense where things move fast, sparse where only the camera turns."""
    ts = {0.0, T}
    for i, (t0, t1) in enumerate(SPAN):
        ts.update(np.round(np.linspace(t1 - MORPH, t1, 8), 3))
        step = [.235, .33, .30, .42][i]
        ts.update(np.round(np.arange(t0, t1 - MORPH + 1e-6, step), 3))
    a = SPAN[2][0] + 1.35
    ts.update(np.round(np.linspace(a, a + .95, 13), 3))
    ts = sorted(ts)
    keep = [ts[0]]
    for t in ts[1:]:
        if t - keep[-1] > .045 or t == T:
            keep.append(t)
    return keep


def build(name, W, H, cx, ground, scale, per_group, dot, labels, frame, still=None):
    SIZE, SHIFT, LIFT = frame
    sc = Scenes(per_group)
    times = [still] if still is not None else frame_times()
    rng = np.random.default_rng(8)
    delay = rng.random(sc.n) * .30
    D = 7.0

    def project(p, i, t):
        deg, rate, mid = LOOK[i]
        if i == 0 and t > T - 3:
            t -= T
        yaw = math.radians(deg + rate * (t - mid))
        x = p[:, 0] * math.cos(yaw) + p[:, 2] * math.sin(yaw)
        z = -p[:, 0] * math.sin(yaw) + p[:, 2] * math.cos(yaw)
        y = p[:, 1] - .82
        y, z = y * math.cos(RISE[i]) - z * math.sin(RISE[i]), y * math.sin(RISE[i]) + z * math.cos(RISE[i])
        k = D / (D - z)
        return np.stack([x * k * SIZE[i] + SHIFT[i] / scale, (y + .82) * k * SIZE[i] + LIFT[i] / scale], 1)

    def screen(q):
        return np.stack([cx + scale * q[:, 0], ground - scale * q[:, 1]], 1)

    frames, extra = [], []
    for t in times:
        i = next(k for k, (a, b) in enumerate(SPAN) if a <= t < b or (t == T and k == 3))
        p = project(sc.scene(i, t), i, t)
        t1 = SPAN[i][1]
        w = 0.0
        if t > t1 - MORPH:
            n = (i + 1) % 4
            tn = t if n else t - T
            q = project(sc.scene(n, tn if n else t - T), n, t)
            lin = (t - (t1 - MORPH)) / MORPH
            f = smooth((lin - delay) / .70)[:, None]
            mid = np.sin(np.pi * f)
            sway = np.stack([np.sin(np.arange(sc.n) * 2.4), np.cos(np.arange(sc.n) * 1.7)], 1)
            p = p + (q - p) * f + mid * sway * .13
            w = lin
        frames.append(screen(p))
        # lines that belong to one scene: skeleton, boxes, links
        def ln(ps, k, tt):
            return screen(project(np.array(ps), k, tt))
        tt0 = t if t < T - 3 else t - T
        sc.scene(0, tt0)
        j = sc.ja
        bones = [("lsho", "rsho"), ("lhip", "rhip"), ("lsho", "lhip"), ("rsho", "rhip")] + [(s + a, s + b) for s in "lr" for a, b in (("sho", "elb"), ("elb", "wri"), ("hip", "kne"), ("kne", "ank"))]
        sk = ln([j[b] for bone in bones for b in bone], 0, t)
        box = lambda lo, hi: [V(*(lo[k] if b >> k & 1 else hi[k] for k in range(3))) * .56 for a in range(8) for k2 in range(3) if not a >> k2 & 1 for b in (a, a | 1 << k2)]
        sc.scene(1, min(max(t, SPAN[1][0]), SPAN[1][1]))
        pb = sc.pb
        bx = [ln(box((-2.85, 0, -.98), (1.77, 1.55, .98)), 1, t), ln(box(pb.min(0) - .10, pb.max(0) + .08), 1, t)]
        lk = ln([V(0, .62, 1.75), sc.mid[0], V(0, .62, 1.75), sc.mid[1]], 3, t)
        a, b, c = j["lhip"], j["lkne"], j["lank"]
        deg = math.degrees(math.acos(np.dot(unit(a - b), unit(c - b))))
        extra.append((sk, bx, lk, ln([b], 0, t)[0], round(deg)))

    keys = ";".join(f"{t / T:.4f}".rstrip("0").rstrip(".") if t else "0" for t in times)
    keys = keys[: keys.rfind(";")] + ";1" if len(times) > 1 else ""

    def anim(attr, vals, kt=None, mode=""):
        if still is not None:
            return ""
        return f'<animate attributeName="{attr}" dur="{T:g}s" repeatCount="indefinite"{mode} keyTimes="{kt or keys}" values="{";".join(vals)}"/>'

    def at_scene(vals):
        """Hold a value per scene, change it during the morph."""
        kt, v = ["0"], [vals[0]]
        for i, (_, t1) in enumerate(SPAN):
            kt += [f"{(t1 - MORPH * .8) / T:.4f}", f"{(t1 - MORPH * .15) / T:.4f}" if i < 3 else "1"]
            v += [vals[i], vals[(i + 1) % 4]]
        return v, ";".join(kt)

    def visible(i, lag=.25):
        """Opacity that is 1 only while scene i stands."""
        t0, t1 = SPAN[i]
        if i == 0:
            return ["1", "1", "0", "0", "1"], f"0;{(t1 - MORPH) / T:.4f};{(t1 - MORPH + .3) / T:.4f};{(T - .3) / T:.4f};1"
        return ["0", "0", "1", "1", "0", "0"], f"0;{(t0 + lag) / T:.4f};{(t0 + lag + .45) / T:.4f};{(t1 - MORPH) / T:.4f};{(t1 - MORPH + .3) / T:.4f};1"

    now = 0 if still is None else next(k for k, (a, b) in enumerate(SPAN) if a <= still < b)
    col = colors(sc)
    I = lambda v: str(int(round(v)))
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img"><title>Ashwin Vignesh M, computer vision and AI engineer</title>',
         f'<clipPath id="p"><rect width="{W}" height="{H}" rx="18"/></clipPath><rect width="{W}" height="{H}" rx="18" fill="{C["panel"]}"/>',
         '<g clip-path="url(#p)" fill="none" stroke-linecap="round" stroke-linejoin="round">']
    order = list(range(GROUPS - 1, -1, -1))
    S = 2  # coordinates are whole numbers on a two times finer grid
    o.append(f'<g transform="scale({1 / S})">')
    for g in order:
        r = slice(g * per_group, (g + 1) * per_group)
        ds = []
        for f in frames:
            q = np.round(f[r] * S).astype(int)
            # dots are strokes of almost no length with round ends
            ds.append(f"M{q[0][0]} {q[0][1]}h1" + "".join(f"m{x - 1}{' ' if y >= 0 else ''}{y}h1" for x, y in np.diff(q, axis=0)))
        cv, ck = at_scene([col[k][g] for k in range(4)])
        wv, wk = at_scene([f"{WIDTH[k][g] * dot * S:.1f}" for k in range(4)])
        o.append(f'<path d="{ds[0]}" stroke="{col[now][g]}" stroke-width="{WIDTH[now][g] * dot * S:.1f}">'
                 + anim("d", ds) + (anim("stroke", cv, ck) if len(set(cv)) > 1 else "") + (anim("stroke-width", wv, wk) if len(set(wv)) > 1 else "") + "</path>")
    o.append("</g>")

    def seg(ps):
        return "".join(f"M{I(a[0])} {I(a[1])}L{I(b[0])} {I(b[1])}" for a, b in zip(ps[::2], ps[1::2]))

    def overlay(i, paths):
        if still is not None and i != now:
            return
        v, k = visible(i)
        o.append(f'<g opacity="{1 if i == now else 0}">{anim("opacity", v, k)}')
        for ds, stroke, width, more in paths:
            o.append(f'<path d="{ds[0]}" stroke="{stroke}" stroke-width="{width}"{more}>{anim("d", ds)}</path>')
        o.append("</g>")

    sk = [e[0] for e in extra]
    lw = 5 * dot
    overlay(0, [([seg(s[0:8]) for s in sk], C["ink"], lw, ""), ([seg(s[8:16]) for s in sk], C["left"], lw, ""), ([seg(s[16:24]) for s in sk], C["right"], lw, ""),
                ([ "".join(f"M{I(x)} {I(y)}h.1" for x, y in s) for s in sk], C["panel"], lw * 2.9, ""),
                ([ "".join(f"M{I(x)} {I(y)}h.1" for x, y in s) for s in sk], C["ink"], lw * 1.7, "")])
    if still is not None and now == 0 or still is None:
        v, k = visible(0)
        size = 30 * dot
        xy = [(I(e[3][0] + 22 * dot), I(e[3][1] + 4 * dot)) for e in extra]
        o.append(f'<g stroke="none" opacity="1">{anim("opacity", v, k)}<g transform="translate({xy[0][0]} {xy[0][1]})">')
        if still is None:
            o.append(f'<animateTransform attributeName="transform" type="translate" dur="{T:g}s" repeatCount="indefinite" keyTimes="{keys}" values="{";".join(f"{x} {y}" for x, y in xy)}"/>')
        o.append(f'<rect x="0" y="{-30 * dot:g}" width="{82 * dot:g}" height="{40 * dot:g}" rx="{8 * dot:g}" fill="{C["left"]}"/>')
        shown = [e[4] if (t < SPAN[0][1] or t > T - 3) else None for t, e in zip(times, extra)]
        for d in sorted({s for s in shown if s}):
            on = ["1" if s == d else "0" for s in shown]
            flips = [0] + [m for m in range(1, len(on)) if on[m] != on[m - 1]]
            kt = ";".join("0" if m == 0 else f"{times[m] / T:.4f}" for m in flips)
            o.append(f'<path fill="{C["panel"]}" opacity="{on[0]}" d="{text(f"{d}°", 41 * dot, 0, size, wdth=100, wght=700, anchor="middle", tabular=False)[0]}">'
                     + (f'<animate attributeName="opacity" calcMode="discrete" dur="{T:g}s" repeatCount="indefinite" keyTimes="{kt}" values="{";".join(on[m] for m in flips)}"/>' if len(flips) > 1 else "") + "</path>")
        o.append("</g></g>")
    overlay(1, [([seg(e[1][0]) for e in extra], C["pink"], 2.4 * dot, ""), ([seg(e[1][1]) for e in extra], C["left"], 2.4 * dot, "")])
    overlay(3, [([seg(e[2]) for e in extra], C["left"], 3 * dot, f' stroke-dasharray="{2 * dot} {9 * dot}"')])
    o.append("</g>")
    for d, fill in labels["fixed"]:
        o.append(f'<path fill="{fill}" d="{d}"/>')
    for i, ds in enumerate(labels["scene"]):
        if still is not None and i != now:
            continue
        v, k = visible(i, .0)
        o.append(f'<g opacity="{1 if i == now else 0}">{anim("opacity", v, k)}' + "".join(f'<path fill="{f}" d="{d}"/>' for d, f in ds) + "</g>")
    o.append("</svg>")
    s = "".join(o)
    (OUT / f"{name}.svg").write_text(s, encoding="utf-8")
    return len(s) // 1024, len(times), sc.n


def wide_labels():
    fixed = [(text("Ashwin", 52, 118, 88, wdth=122, wght=780)[0], C["ink"]), (text("Vignesh M", 52, 206, 88, wdth=122, wght=780)[0], C["ink"]),
             (text("Computer vision and AI engineer", 55, 254, 27, wdth=100, wght=440)[0], C["soft"])]
    scene = [[(text(a, 55, 544, 32, wdth=108, wght=690)[0], C["ink"]), (text(b, 55, 580, 22, wdth=98, wght=440)[0], C["soft"])] for a, b in SAY]
    return dict(fixed=fixed, scene=scene)


def phone_labels():
    fixed = [(text("Ashwin", 40, 98, 78, wdth=118, wght=780)[0], C["ink"]), (text("Vignesh M", 40, 174, 78, wdth=118, wght=780)[0], C["ink"]),
             (text("Computer vision and AI engineer", 42, 222, 30, wdth=94, wght=460)[0], C["soft"])]
    scene = [[(text(a, 42, 776, 40, wdth=106, wght=700)[0], C["ink"]), (text(b, 42, 820, 27, wdth=88, wght=460)[0], C["soft"])] for a, b in SAY]
    return dict(fixed=fixed, scene=scene)


if __name__ == "__main__":
    print(build("cloud-wide", 1280, 620, 850, 512, 236, 110, 1.0, wide_labels(), WIDE))
    print(build("cloud-wide-still", 1280, 620, 850, 512, 236, 110, 1.0, wide_labels(), WIDE, still=1.9))
    print(build("cloud-phone", 700, 860, 350, 672, 212, 72, 1.12, phone_labels(), TALL))
    print(build("cloud-phone-still", 700, 860, 350, 672, 212, 72, 1.12, phone_labels(), TALL, still=1.9))
