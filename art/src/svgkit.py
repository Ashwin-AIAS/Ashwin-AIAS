"""Small helpers: Archivo text as SVG paths, so the page looks the same on every machine."""
import functools
import pathlib

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

FONT = pathlib.Path(__file__).parent / "fonts" / "Archivo.woff2"


@functools.lru_cache(None)
def face(wdth, wght):
    return instantiateVariableFont(TTFont(FONT), {"wdth": wdth, "wght": wght})


def fmt(v):
    s = f"{v:.1f}"
    return s[:-2] if s.endswith(".0") else s


def text(s, x, y, size, wdth=100, wght=500, anchor="start", tabular=False):
    """Return (path data, width) for a line of text."""
    f = face(wdth, wght)
    cmap, gs, hmtx, k = f.getBestCmap(), f.getGlyphSet(), f["hmtx"], size / f["head"].unitsPerEm
    adv = [hmtx[cmap[ord(c)]][0] * k for c in s]
    if tabular:
        d = max(hmtx[cmap[ord(c)]][0] for c in "0123456789") * k
        adv = [d if c.isdigit() else a for c, a in zip(s, adv)]
    w = sum(adv)
    x0 = x - (w if anchor == "end" else w / 2 if anchor == "middle" else 0)
    out = []
    for c, a in zip(s, adv):
        pen = SVGPathPen(gs, ntos=fmt)
        own = hmtx[cmap[ord(c)]][0] * k
        gs[cmap[ord(c)]].draw(TransformPen(pen, (k, 0, 0, -k, x0 + (a - own) / 2, y)))
        out.append(pen.getCommands())
        x0 += a
    return "".join(out), w
