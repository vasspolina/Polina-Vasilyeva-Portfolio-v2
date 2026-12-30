"""The NAV T-shirt and the 5G Lab badge of the Verizon guidelines, drawn flat.

The shirt: the mockup shows it on a body and cut at the chest (assets/verizon/guide/tee.webp), so the shirt itself is drawn as a garment
flat, laid out straight, 40 units to the inch. Chest and neckline are the mockup's; shoulder, sleeve and length are those of a regular
men's medium and so an estimate. The lettering is built from edges measured on the mockup, the two lines under it are Verizon NHG DS
Bold, outlined and kerned from the font.
The badge: in the pixels of cust4.webp. Every letter stands on its measured left edge; the A without a bar is built from its measured
strokes. The ring above the hook is cut off in the picture and completed here.

    python3 verizon_tee.py        # writes assets/verizon/guide/tee.svg and badge.svg
"""
import os
from aw_garments import HERE, bez, beside, both, mir, whole
BOX, MID, HEM = (235, 28, 1400, 1234), 935, 1230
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

D = lambda L: "M"+"L".join(f"{x:.2f} {y:.2f}" for x, y in L)
def back_from(L, d):
    """The point d along L from its end."""
    import math
    for a, b in zip(L[::-1], L[-2::-1]):
        h = math.dist(a, b)
        if h >= d: return a[0]+(b[0]-a[0])*d/h, a[1]+(b[1]-a[1])*d/h
        d -= h

def tee():
    hps, rib0, tip, cuff, inn, pit = (168, 82), (212, 100), (374, 163), (640, 392), (474, 596), (398, 462)
    neck, rib = bez(hps, ((154, 168), (88, 209), (0, 209))), bez(rib0, ((198, 200), (112, 254), (0, 254)))
    back, inside = bez(rib0, hps, ((124, 95), (60, 99), (0, 99))), bez((160.5, 116), ((118, 134), (60, 140), (0, 140)))
    top = bez(rib0, tip, ((424, 184), (530, 270), cuff)); foot = bez(cuff, ((588, 463), (532, 532), inn)); under = bez(pit, ((418, 506), (446, 554), inn))
    seam = bez(tip, ((346, 236), (332, 376), pit)); side = bez(pit, ((392, 640), (392, 960), (396, HEM-3))); end = bez((396, HEM-3), ((264, HEM+1), (130, HEM+2), (0, HEM+2)))
    body = back[::-1]+top[1:]+foot[1:]+under[::-1][1:]+side[1:]+end[1:]; body = body+mir(body)[::-1]
    def hem(d):                                              # a line round the sleeve, d in from its edge
        a, b = back_from(top, d), back_from(under, d); return bez(a, ((a[0]-52, a[1]+71), (b[0]+58, b[1]-64), b))
    up = lambda d: whole([(x-.003*d if x else 0, y-d) for x, y in end])
    pen = lambda w, *L, dash="": f'<path fill="none" stroke="#fff" stroke-width="{w}"{dash} d="{"".join(map(D, L))}"/>'
    st = ' stroke-dasharray="6 3.5"'                         # two rows of stitching, as a twin needle leaves them
    s = (f'<g transform="translate({MID} 0)" stroke-linejoin="round" stroke-linecap="butt"><path fill="{INK}" d="{D(body)}z"/>'
         + pen(2.4, whole(neck), whole(inside), whole(rib), *both(seam))
         + pen(1.5, whole([(x, y) for x, y in beside(rib, -7)][2:]), whole([(x, y) for x, y in beside(rib, 7)][2:]), *both(hem(34), hem(41)), up(34), up(41), dash=st) + "</g>")
    s += nav()+words("Native Americans of Verizon", 702, 628.4, 323)+words("Protect the Sacred", 702, 652.9, 216)
    f = os.path.join(HERE, "assets/verizon/guide/tee.svg"); open(f, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{" ".join(map(str, BOX))}">{s}</svg>'); return f

def badge():
    from fontTools.pens.boundsPen import BoundsPen
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen
    from fontTools.ttLib import TTFont
    from verizon_guide import LCK
    F = {w: TTFont(os.path.join(HERE, f"fonts/VerizonNHGDS-{w}.woff2")) for w in ("Bold", "Regular")}
    def letters(P, base, size, color, w="Bold"):
        """(letter, its left edge) each."""
        gs, cm = F[w].getGlyphSet(), F[w].getBestCmap(); k = size/1000; pen = SVGPathPen(gs, lambda v: f"{v:.2f}".rstrip("0").rstrip(".")); o = ""
        for c, x in P:
            if c == "^":                                     # the A without a bar, 60 wide
                h = .715*size; y = lambda t: f"{base-t:.2f}"; m = x+30
                o += f'M{x} {base}L{m-11} {y(h)}H{m+11}L{x+60} {base}H{m+13.3}L{m} {y(h*.69)}L{m-13.3} {base}Z'; continue
            g = gs[cm[ord(c)]]; b = BoundsPen(gs); g.draw(b); g.draw(TransformPen(pen, (k, 0, 0, -k, x-b.bounds[0]*k, base)))
        return f'<path fill="{color}" d="{pen.getCommands()}{o}"/>'
    X0, X1, Y0, Y1, R, M = 745, 1276, 100, 935, 17, 517
    card = lambda d=0: f"M{X0+R+d} {Y0+d}H{X1-R+d}a{R} {R} 0 0 1 {R} {R}V{Y1-R+d}a{R} {R} 0 0 1 -{R} {R}H{X0+R+d}a{R} {R} 0 0 1 -{R} -{R}V{Y0+R+d}a{R} {R} 0 0 1 {R} -{R}Z"
    slot = lambda d=0: f"M{957+d} {150+d}H1065a15 15 0 0 1 0 30H957a15 15 0 0 1 0 -30Z"
    ln = f'fill="none" stroke="{INK}" stroke-width="1.8"'
    s = (f'<g stroke-linejoin="round" stroke-linecap="round"><path fill="#fff" stroke="{INK}" stroke-width="1.8" d="{card(4)}"/><path fill="#fff" fill-rule="evenodd" d="{card()}{slot()}"/>'
         f'<path fill="{INK}" d="M{X0} {M}H{X1}V{Y1-R}a{R} {R} 0 0 1 -{R} {R}H{X0+R}a{R} {R} 0 0 1 -{R} -{R}Z"/><path {ln} d="{card()}"/><path fill="#fff" stroke="{INK}" stroke-width="1.8" d="{slot()}"/>'
         f'<path {ln} d="M948.6 177.4A15 15 0 0 1 961 154H1075.2"/>'
         f'<path d="M1000.500 25.500A68 43.750 0 0 1 1000.500 -62H1035.500A68 43.750 0 0 1 1035.500 25.500Z" fill="none" stroke="{INK}" stroke-width="13"/>'
         f'<path fill="{INK}" d="M1001 29H1034Q1038 31 1038 36V45Q1038 49 1036 51L1045 85.500C1053 86.500 1064 88 1070 90C1079 94 1078.500 107 1066 108C1062 108.500 1056 109 1050.500 107C1053 114 1056.500 122 1056.500 131C1056.500 149 1042 167.500 1018 167.500C1004 167.500 993 160 987 150H1003C1007 154 1012 157 1018 157C1032 157 1042 148 1042 130C1042 113 1034 96 1018 96C1013 96 1009 97 1005 100H988L1000 51Q998 49 998 45V36Q998 31 1001 29Z"/>'
         f'<path fill="none" stroke="#fff" stroke-width="1.8" d="M999 51H1037M1045 85.500Q1041 96 1050.500 107"/></g>')
    s += ((words("Hans", 779, 246, 101)+words("Vestberg", 884, 246, 181)).replace('"#fff"', f'"{INK}"') + letters([("C", 778.5), ("E", 811), ("O", 836)], 291.5, 45, INK, "Regular")
          + letters([("5", 765), ("G", 824)], 745.8, 99, "#fff") + letters([("P", 766), ("^", 823), ("L", 891), ("O", 940), ("^", 1021), ("L", 1089), ("T", 1128.5), ("O", 1187)], 832.6, 97, RED)
          + letters([("L", 766), ("^", 817), ("B", 881)], 915.6, 95.5, "#fff") + f'<path fill="{RED}" transform="translate(881.5 650) scale(.0829)" d="{LCK}"/>')
    h = 1078; w = h*BOX[2]/BOX[3]
    f = os.path.join(HERE, "assets/verizon/guide/badge.svg"); open(f, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{1012-w/2:.1f} -104 {w:.1f} {h}">{s}</svg>'); return f
if __name__ == "__main__": print(tee(), badge())
