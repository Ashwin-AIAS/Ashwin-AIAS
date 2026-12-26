"""A mannequin as points on its surface, driven by a skeleton."""
import math

import numpy as np

V = lambda *a: np.array(a, float)
SHANK, THIGH, TORSO, UPPER, FORE = 0.43, 0.44, 0.50, 0.30, 0.27


def unit(v):
    return v / max(np.linalg.norm(v), 1e-9)


def ik(a, b, la, lb, hint):
    """Middle joint of a two-bone chain from a to b that bends towards hint."""
    ab = b - a
    d = min(np.linalg.norm(ab), (la + lb) * 0.9995)
    u = unit(ab)
    along = (la * la - lb * lb + d * d) / (2 * d)
    side = hint - np.dot(hint, u) * u
    return a + along * u + math.sqrt(max(la * la - along * along, 0)) * unit(side)


def squat(s):
    """Joints of a back squat, s = 0 standing, s = 1 deepest point."""
    j = {}
    hip = V(0, 0.942 - 0.385 * s, -0.01 - 0.22 * s)
    lean = math.radians(6 + 34 * s)
    fwd, up = V(0, -math.sin(lean), math.cos(lean)), V(0, math.cos(lean), math.sin(lean))
    neck = hip + TORSO * up
    bar = neck - 0.075 * fwd + 0.0 * up
    j.update(hip=hip, neck=neck, fwd=fwd, side=V(1, 0, 0), bar=bar)
    for k, sx in (("l", 1), ("r", -1)):
        ank = V(sx * 0.19, 0.08, -0.03)
        j[k + "ank"], j[k + "toe"] = ank, ank + V(sx * 0.06, -0.045, 0.17)
        j[k + "hip"] = hip + V(sx * 0.10, 0, 0)
        j[k + "kne"] = ik(ank, j[k + "hip"], SHANK, THIGH, V(sx * 0.45, 0, 1.0))
        j[k + "sho"] = neck + V(sx * 0.185, -0.03, 0)
        j[k + "wri"] = bar + V(sx * 0.40, 0, 0.02)
        j[k + "elb"] = ik(j[k + "sho"], j[k + "wri"], UPPER, FORE, V(sx * 0.3, -1.0, -0.35))
    j["head"] = neck + 0.215 * up + 0.015 * fwd
    return j


def walk(p):
    """Joints of a walking person, p = phase in turns."""
    j, a = {}, 2 * math.pi * p
    hip = V(0, 0.93 + 0.012 * math.cos(2 * a), 0)
    up, fwd = V(0, 1, 0.04), V(0, 0, 1)
    neck = hip + TORSO * up
    j.update(hip=hip, neck=neck, fwd=fwd, side=V(1, 0, 0), head=neck + 0.215 * up + 0.015 * fwd)
    for k, sx, ph in (("l", 1, 0), ("r", -1, math.pi)):
        sw = math.sin(a + ph)
        ank = V(sx * 0.09, 0.08 + 0.09 * max(0, math.cos(a + ph)), 0.30 * sw)
        j[k + "ank"], j[k + "toe"] = ank, ank + V(sx * 0.02, -0.04, 0.17)
        j[k + "hip"] = hip + V(sx * 0.10, 0, 0)
        j[k + "kne"] = ik(ank, j[k + "hip"], SHANK, THIGH, V(0, 0, 1))
        j[k + "sho"] = neck + V(sx * 0.185, -0.03, 0)
        j[k + "wri"] = j[k + "sho"] + V(sx * 0.05, -0.50, -0.20 * sw + 0.06)
        j[k + "elb"] = ik(j[k + "sho"], j[k + "wri"], UPPER, FORE, V(sx * 0.2, 0, -1))
    return j


BAT = 0.86


def swing(q):
    """Joints of a batter. The ball comes from +x. q = 0 back lift, q = 1 follow through."""
    j = {}
    beta = math.radians(118 + 318 * q)  # direction of the bat in the swing plane
    open_ = math.radians(8 + 62 * q)
    hip = V(0.02 + 0.05 * q, 0.90, 0)
    neck = hip + TORSO * unit(V(0.10, 1, 0.10))
    side = V(math.cos(open_), 0, -math.sin(open_))
    fwd = V(math.sin(open_), 0, math.cos(open_))
    j.update(hip=hip, neck=neck, side=side, fwd=fwd, head=neck + V(0.05, 0.215, 0.05))
    th = math.radians(200 + 150 * q)
    hands = neck + V(0.06, -0.16, 0.20) + 0.36 * V(math.cos(th), 0.95 * math.sin(th), 0.12)
    d = unit(V(math.cos(beta), math.sin(beta), 0.10))
    j["grip"], j["tip"], j["bat"] = hands, hands + BAT * d, d
    for k, sx, foot in (("l", 1, 0.34), ("r", -1, -0.27)):
        ank = V(foot, 0.08, 0.02 * sx)
        j[k + "ank"], j[k + "toe"] = ank, ank + V(0.07 if sx > 0 else 0.0, -0.045, 0.16)
        j[k + "hip"] = hip + sx * 0.10 * V(math.cos(open_ * .5), 0, -math.sin(open_ * .5))
        j[k + "kne"] = ik(ank, j[k + "hip"], SHANK, THIGH, V(0.25 * sx, 0, 1))
        j[k + "sho"] = neck + sx * 0.185 * side - V(0, 0.03, 0)
        j[k + "wri"] = hands + d * (0.0 if sx > 0 else 0.11)
        j[k + "elb"] = ik(j[k + "sho"], j[k + "wri"], UPPER, FORE, V(0.35 * sx, -0.4, 0.7))
    return j


PARTS = {  # part: (joint a, joint b, radius at a, middle, at b)
    "thigh": ("hip", "kne", 0.088, 0.080, 0.056), "shank": ("kne", "ank", 0.055, 0.056, 0.034),
    "foot": ("ank", "toe", 0.036, 0.040, 0.026), "upper": ("sho", "elb", 0.056, 0.052, 0.040),
    "fore": ("elb", "wri", 0.040, 0.039, 0.026)}


class Body:
    """n points per body region, fixed to the bones so that they move with any skeleton."""

    def __init__(self, counts, rng):
        self.items = []
        for region, n in counts.items():
            if region in ("torso", "head"):
                self.items.append((region, None, self.even(n, rng), n))
                continue
            k, limb = region[0], region[1:]
            names = ["thigh", "shank", "foot"] if limb == "leg" else ["upper", "fore"]
            share = np.array([.50, .38, .12] if limb == "leg" else [.56, .44])
            sizes = np.floor(share * n).astype(int)
            sizes[0] += n - sizes.sum()
            for name, m in zip(names, sizes):
                self.items.append((k, name, self.even(m, rng), m))

    @staticmethod
    def even(n, rng):
        i = np.arange(n) + .5
        return np.stack([i / n, (i * 0.61803399 + rng.random() ) % 1], 1)  # golden ratio spiral: no clumps

    def __call__(self, j):
        out = []
        for kind, name, uv, n in self.items:
            u, a = uv[:, :1], 2 * np.pi * uv[:, 1:]
            if kind == "torso":
                up = unit(j["neck"] - j["hip"])
                fwd = unit(np.cross(j["side"], up))
                ln = np.linalg.norm(j["neck"] - j["hip"])
                t = u * 1.13 - 0.10
                w = np.interp(t, [-.10, 0, .30, .55, .85, .98, 1.03], [.10, .155, .128, .150, .195, .13, .05])
                d = np.interp(t, [-.10, 0, .30, .55, .85, .98, 1.03], [.07, .110, .092, .108, .110, .08, .05])
                p = j["hip"] + t * ln * up + w * np.cos(a) * j["side"] + d * np.sin(a) * fwd
            elif kind == "head":
                z = 1 - 2 * u
                r = np.sqrt(1 - z * z)
                up = unit(j["head"] - j["neck"])
                fwd = unit(np.cross(j["side"], up))
                p = j["head"] + 0.125 * z * up + 0.088 * r * np.cos(a) * unit(np.cross(up, fwd)) + 0.104 * r * np.sin(a) * fwd
            else:
                ja, jb, r0, r1, r2 = PARTS[name]
                A, B = j[kind + ja], j[kind + jb]
                ax = unit(B - A)
                e1 = unit(np.cross(ax, V(0.13, 0.21, 0.97) if name != "foot" else V(0, 1, 0.1)))
                e2 = np.cross(ax, e1)
                r = np.interp(u, [0, .42, 1], [r0, r1, r2])
                p = A + u * (B - A) + r * np.cos(a) * e1 + r * np.sin(a) * e2
            out.append(p)
        return np.concatenate(out)
