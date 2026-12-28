"""Dada's drawn letters, redrawn: python3 dada_redraw.py [the .zip dada_font.py wrote]

dada_outlines.json holds each drawn contour twice: the points it had ("was") and the clean curve now ("now"): points at the
extremes with level or upright handles, straight lines where the side is straight, one small curve on a rounded corner, even
curvature through every smooth point. Each contour is found in the font by its old points, wherever it stands (also in accented
letters, and turned round in ¿ ¡), and replaced. Metrics, kerning and the neutral letters stay. The grid is 2000 to the em.
Run it after dada_font.py. Running it again changes nothing. Writes fonts/Dada-Regular.woff2 and fonts/download/Dada-Regular.zip."""
import io, json, os, sys, zipfile
import numpy as np
from fontTools.ttLib import TTFont
from fontTools.ttLib.scaleUpem import scale_upem
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
HERE = os.path.dirname(os.path.abspath(__file__)); ZIP = os.path.join(HERE, "fonts/download/Dada-Regular.zip"); UPM = 2000
with zipfile.ZipFile(sys.argv[1] if len(sys.argv) > 1 else ZIP) as z: files = {n: z.read(n) for n in z.namelist()}
otf, ttf = (TTFont(io.BytesIO(files["Dada-Regular." + e])) for e in ("otf", "ttf"))
if otf["head"].unitsPerEm == UPM: sys.exit("already redrawn")
SHAPES = [c for v in json.load(open(os.path.join(HERE, "dada_outlines.json"))).values() for c in v]
for s in SHAPES: s["w"] = np.array(s["was"], float)

def split(rec):
    out = []
    for op, a in rec.value:
        if op == "moveTo": out.append([])
        out[-1].append((op, a))
    return out
def points(con):
    p = [a[-1] for op, a in con if a]; q = [p[0]] + [b for a, b in zip(p, p[1:]) if b != a]
    return np.array(q[:-1] if q[0] == q[-1] and len(q) > 1 else q, float)
def find(P):
    for s in SHAPES:
        if len(s["w"]) != len(P): continue
        for sg in (1, -1):
            d = P - sg * s["w"]; m = np.median(d, 0)
            if np.abs(d - m).max() < 1.6: return s["now"], sg, m
gs, new, count = otf.getGlyphSet(), {}, 0
for n in otf.getGlyphOrder():
    if n.endswith(".ss01"): continue
    r = RecordingPen(); gs[n].draw(r); out, hit = RecordingPen(), 0
    for con in split(r):
        f = find(points(con)) if con else None
        if not f: out.value += [(op, tuple((x*2, y*2) for x, y in a)) for op, a in con]; continue
        now, sg, m = f; hit += 1; q = lambda p: tuple(int(round(v)) for v in (sg * np.array(p) + m) * 2)
        out.moveTo(q(now[0][0]))
        for i, (a, b, c, d) in enumerate(now):
            if b is not None: out.curveTo(q(b), q(c), q(d))
            elif i < len(now) - 1: out.lineTo(q(d))
        out.closePath()
    if hit: new[n] = out; count += hit
for f in (otf, ttf): scale_upem(f, UPM)
top = otf["CFF "].cff.topDictIndex[0]; cs = top.CharStrings
for n, r in new.items():
    w = otf["hmtx"][n][0]; p = T2CharStringPen(w - cs[n].private.nominalWidthX, None); r.replay(p); c = p.getCharString(private=cs[n].private, globalSubrs=cs[n].globalSubrs); cs[n] = c
    g = TTGlyphPen(None); r.replay(Cu2QuPen(g, .5, reverse_direction=True)); ttf["glyf"][n] = g.glyph()
    x = [v[0] for op, a in r.value for v in a[-1:]]; ttf["glyf"][n].recalcBounds(ttf["glyf"])
    ttf["hmtx"][n] = (w, ttf["glyf"][n].xMin); otf["hmtx"][n] = (w, min(x))
for f in (otf, ttf): f["head"].fontRevision = 1.1; [f["name"].setName(s, i, r.platformID, r.platEncID, r.langID) for i, s in ((5, "Version 1.100"), (3, "1.100;Dada-Regular")) for r in list(f["name"].names) if r.nameID == i]
def dump(f, flavor=None): f.flavor = flavor; b = io.BytesIO(); f.save(b); return b.getvalue()
files["Dada-Regular.otf"], files["Dada-Regular.ttf"] = dump(otf), dump(ttf)
files["Dada-Regular.woff2"] = dump(TTFont(io.BytesIO(files["Dada-Regular.otf"])), "woff2")   # the cubic curves themselves, not a conversion
open(os.path.join(HERE, "fonts/Dada-Regular.woff2"), "wb").write(files["Dada-Regular.woff2"])
with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
    for n, d in files.items(): z.writestr(n, d)
print(len(new), "glyphs,", count, "contours; woff2", len(files["Dada-Regular.woff2"]))
