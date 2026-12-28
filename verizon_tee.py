"""The NAV T-shirt of the Verizon guidelines as a flat: black with white seams, like the Alexander Wang garments (aw_garments.py).

In the pixels of the mockup it replaces (assets/verizon/guide/tee.webp, 1856 x 923). The mockup is cut at the chest, so the length down
to the hem is estimated. The two sides of the shirt are averaged and only the right half is drawn. The lettering is built from edges measured on the mockup, the two
lines under it are Verizon NHG DS Bold, outlined and kerned from the font.

    python3 verizon_tee.py        # writes assets/verizon/guide/tee.svg
"""
import os
from aw_garments import HERE, bez, both, mir, since, until, whole
BOX, MID, HEM = (7, 27, 1856, 1330), 935, 1325
INK, RED, YEL = "#111", "#e00", "#faf000"

def nav():
    p = lambda c, *q: f'<path fill="{c}" d="M{"L".join(f"{x:g} {y:g}" for x, y in q)}z"/>'
    t, b, w, s = 427, 597.5, 43.6, 60.6                      # top, foot, breadth of a slanted stroke and how far it leans
    lean = lambda c, x, d: p(c, (x, t), (x+w, t), (x+w+d, b), (x+d, b))
    # what lies under another stroke stops inside it, so no edge of it shows
    return (p("#fff", (702.5, t), (742.5, t), (742.5, b), (702.5, b)) + p(YEL, (799.5, t), (842, t), (842, b), (830, b-3), (799.5, 530)) + p(RED, (742.5, t), (842, b), (794, b), (742.5, 508.8))
            + p(RED, (963.4, t), (1024, b), (980.4, b), (939.8, 483.3), (960, t+3)) + lean("#fff", 919.8, -s) + p(YEL, (1001.8, t), (1045.4, t), (1086.2, 541.9), (1066, b-4), (1062.4, b)) + lean("#fff", 1122.8, -s))

def words(text, x, base, width):
    """One line as an outline, set to the width it has on the shirt."""
    from fontTools.pens.boundsPen import BoundsPen
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen
    from fontTools.ttLib import TTFont
    ft = TTFont(os.path.join(HERE, "fonts/VerizonNHGDS-Bold.woff2")); gs, cm = ft.getGlyphSet(), ft.getBestCmap(); g = [cm[ord(c)] for c in text]; G = ft["GPOS"].table
    look = [G.LookupList.Lookup[n] for n in sorted({n for r in G.FeatureList.FeatureRecord if r.FeatureTag == "kern" for n in r.Feature.LookupListIndex})]
    def kern(a, b):
        for t in (getattr(t, "ExtSubTable", t) for l in look for t in l.SubTable):
            if t.LookupType != 2 or a not in t.Coverage.glyphs: continue
            if t.Format == 1: v = next((r.Value1 for r in t.PairSet[t.Coverage.glyphs.index(a)].PairValueRecord if r.SecondGlyph == b), None)
            else: v = t.Class1Record[t.ClassDef1.classDefs.get(a, 0)].Class2Record[t.ClassDef2.classDefs.get(b, 0)].Value1
            if v or t.Format == 2: return getattr(v, "XAdvance", 0) or 0
        return 0
    def draw(pen, k=1, x=0, y=0):
        for a, b in zip(g, g[1:]+[None]): gs[a].draw(TransformPen(pen, (k, 0, 0, -k, x, y))); x += (gs[a].width+(kern(a, b) if b else 0))*k
    B = BoundsPen(gs); draw(B); k = width/(B.bounds[2]-B.bounds[0]); P = SVGPathPen(gs, lambda v: f"{v:.2f}".rstrip("0").rstrip(".")); draw(P, k, x-B.bounds[0]*k, base)
    print(f"{text}: {k*ft['head'].unitsPerEm:.2f}"); return f'<path fill="#fff" d="{P.getCommands()}"/>'

def tee():
    neck, rib = bez((160, 96), ((140, 165), (80, 209), (0, 209))), bez((240, 96), ((205, 200), (110, 254), (0, 254)))
    back, inside = bez((240, 96), ((180, 70), (90, 57), (0, 57))), bez((160, 96), ((110, 90), (55, 88), (0, 88)))
    drop, tip, inn, pit = (560, 298), (633, 778), (398, 832), (396, 645)
    top = bez((240, 96), ((330, 138), (480, 215), drop), ((608, 350), (612, 440), (613, 520)), ((613, 610), (622, 700), tip)); foot = bez(tip, ((570, 806), (480, 828), inn))
    seam = bez(drop, ((505, 350), (415, 510), pit)); fold = bez(pit, ((394, 700), (396, 780), inn))
    n = (inn[0]-tip[0], inn[1]-tip[1])
    cuff = lambda d: since(until(bez((tip[0]+20, tip[1]-d-6), ((570, 806-d), (480, 828-d), (inn[0]-20, inn[1]-d+1))), fold), top)
    end = bez((394, HEM-3), ((260, HEM), (130, HEM+2), (0, HEM+2))); up = lambda d: whole([(x+.004*d, y-d) for x, y in end])
    half = top+foot+[(397, 832)]+end; body = back[::-1]+half; body = body+mir(body)[::-1]
    d = lambda L: "M"+"L".join(f"{x:.2f} {y:.2f}" for x, y in L); pen = lambda w, *L: f'<path fill="none" stroke="#fff" stroke-width="{w}" d="{"".join(map(d, L))}"/>'
    s = (f'<g transform="translate({MID} 0)" stroke-linejoin="round"><path fill="{INK}" d="{d(body)}z"/>'
         + pen(3, whole(neck), *both(fold)) + pen(2, whole(inside), whole(rib), *both(seam, cuff(24), cuff(30)), up(24), up(30)) + "</g>")
    s += nav()+words("Native Americans of Verizon", 702, 628.4, 323)+words("Protect the Sacred", 702, 652.9, 216)
    f = os.path.join(HERE, "assets/verizon/guide/tee.svg"); open(f, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{" ".join(map(str, BOX))}">{s}</svg>'); return f
if __name__ == "__main__": print(tee())
