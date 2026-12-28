"""Spiritual Labour, version 2: python3 spiritual_font.py <the 2014 .otf> [folder for a loose .otf]

The capitals, figures and points of 2014 are taken point for point. The signs that were empty in that file are drawn here from
the same parts: the heavy stem, the hairline, the leaf and the wave. Accents too. The small letters type capitals.
Side bearings and kerning are measured height by height, so the white between two letters matches the white inside them.
Writes fonts/SpiritualLabour-Regular.woff2 and fonts/download/SpiritualLabour-Regular.zip. Needs skia-pathops (TYPE_LIBS: where it is)."""
import sys, os, io, math, unicodedata, zipfile
sys.path += [p for p in os.environ.get("TYPE_LIBS", "").split(":") if p]
import numpy as np, pathops
from PIL import Image, ImageDraw
from fontTools.ttLib import TTFont
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.basePen import BasePen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.svgLib.path import parse_path
from fontTools.agl import UV2AGL
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString

HERE = os.path.dirname(os.path.abspath(__file__)); CAP = 724
old = TTFont(sys.argv[1]); gs, ocm = old.getGlyphSet(), old.getBestCmap()

# ---------- tools ----------
def rec(ch): r = RecordingPen(); gs[ocm[ord(ch)]].draw(r); return r
def svg(d): r = RecordingPen(); parse_path(d, r); return r
def box(r): b = BoundsPen(None); r.replay(b); return b.bounds
def tf(r, a=1, b=0, c=0, d=1, e=0, f=0): o = RecordingPen(); r.replay(TransformPen(o, (a, b, c, d, e, f))); return o
def move(r, x=0, y=0): return tf(r, e=x, f=y)
def centre(r): x0, y0, x1, y1 = box(r); return move(r, -(x0 + x1) / 2, -(y0 + y1) / 2)
def put(r, x, y, s=1, sy=None, rot=0):
    """r by its middle on x, y, scaled and turned (degrees, anticlockwise)."""
    sy = s if sy is None else sy; t = math.radians(rot); c, n = math.cos(t), math.sin(t)
    return tf(centre(r), c * s, n * s, -n * sy, c * sy, x, y)
def half(r, h=CAP): x0, _, x1, _ = box(r); return tf(r, -1, 0, 0, -1, x0 + x1, h)        # half a turn
def flip(r): x0, _, x1, _ = box(r); return tf(r, -1, 0, 0, 1, x0 + x1, 0)
def rect(x0, y0, x1, y1): return svg(f"M{x0} {y0}L{x1} {y0}L{x1} {y1}L{x0} {y1}Z")
def path(r):
    p = pathops.Path(); r.replay(p.getPen()); p.simplify(fix_winding=True, keep_starting_points=False); return p
def out(p): r = RecordingPen(); p.draw(r); return r
def one(*rs):
    p = path(rs[0])
    for r in rs[1:]: p = pathops.op(p, path(r), pathops.PathOp.UNION)
    return out(p)
def cut(a, *bs):
    p = path(a)
    for b in bs: p = pathops.op(p, path(b), pathops.PathOp.DIFFERENCE)
    return out(p)

G, cmap = {}, {}
def add(ch, r):
    n = UV2AGL.get(ord(ch), f"uni{ord(ch):04X}"); G[n] = r; cmap[ord(ch)] = n; return n

# ---------- hers ----------
for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!\"',-./:;?\\_–—…": add(ch, rec(ch))
LEAF, TALL, WAVE, COMMA = rec("."), rec("'"), rec("-"), rec(",")
def leaf(x, y, s=1, rot=0): return put(LEAF, x, y, s, rot=rot)
def loop(x, y, s, w=.6): return cut(leaf(x, y, s), leaf(x, y, s * w))
def wave(x, y, w, k=1): return put(WAVE, x, y, w / 543, k)

# ---------- brackets ----------
add("(", svg("M262 806C140 776 58 690 58 556L54 196C54 50 150 -66 268 -106L268 -64C222 -34 200 22 202 116L206 584C206 690 222 734 262 764Z"))
add(")", half(G["parenleft"], 700))
add("[", svg("M58 806L64 -106L268 -106L268 -64C218 -64 202 -46 202 -8L198 704C198 746 214 764 268 764L268 806Z"))
add("]", half(G["bracketleft"], 700))
add("{", svg("M296 806C176 806 128 758 128 660L128 456C128 396 92 370 26 352C92 334 128 306 128 246L132 40C132 -58 180 -106 296 -106L296 -64C246 -64 234 -44 234 -4L230 256C230 312 202 338 156 351C202 364 230 392 230 446L234 704C234 746 248 764 296 764Z"))
add("}", half(G["braceleft"], 700))
add("|", rect(60, -106, 150, 806)); add("¦", one(rect(60, 400, 150, 806), rect(60, -106, 150, 300)))
# ---------- marks ----------
add("*", one(*[tf(put(TALL, 0, 0, .92), math.cos(a), math.sin(a), -math.sin(a), math.cos(a), 260 - 168 * math.sin(a), 520 + 168 * math.cos(a)) for a in (math.radians(72 * k) for k in range(5))]))
add("•", leaf(0, 330, 1.5)); add("·", leaf(0, 330))
add("¡", half(rec("!"))); add("¿", half(rec("?")))
q = move(COMMA, 0, 624); add("’", q); add("‘", half(q, 1254)); add("‚", COMMA)
for ch, r in (("”", q), ("“", G["quoteleft"]), ("„", COMMA)): add(ch, one(r, move(r, 292)))
add("<", svg("M480 622L78 388C52 372 52 338 78 322L480 86L480 138L226 318C206 332 206 350 228 362L480 500Z"))
add(">", half(G["less"], 708))
g = put(G["less"], 0, 330, .62, .8)
add("‹", g); add("›", half(g, 660)); add("«", one(g, move(g, 232))); add("»", one(half(g, 660), move(half(g, 660), 232)))
add("^", put(G["less"], 260, 590, .62, .9, rot=-90)); add("~", wave(290, 330, 543))
# ---------- figures' company ----------
STEM = lambda x, y0, y1, w=112: rect(x - w / 2, y0, x + w / 2, y1)
BAR = lambda x0, x1, y, h=44: svg(f"M{x0} {y - h / 2}L{x1 - 14} {y - h / 2}L{x1} {y + h / 2}L{x0 + 14} {y + h / 2}Z")   # a hairline, cut on the slant
add("−", BAR(20, 520, 340)); add("+", one(BAR(20, 520, 340), STEM(270, 90, 590)))
add("=", one(BAR(20, 520, 440), BAR(20, 520, 240)))
add("×", one(put(TALL, 0, 330, 1.25, 1.42, rot=45), put(TALL, 0, 330, .72, 1.42, rot=-45)))
add("÷", one(BAR(20, 520, 340), leaf(270, 540, .9), leaf(270, 140, .9)))
add("#", one(BAR(0, 620, 490), BAR(0, 620, 234), STEM(200, 0, CAP, 150), STEM(440, 0, CAP, 44)))
add("%", one(loop(120, 590, 1.35), loop(610, 120, 1.35), svg("M176 -14L232 -14L560 738L504 738Z")))
add("‰", one(G["percent"], loop(965, 120, 1.35)))
add("°", loop(0, 610, 1.35)); add("⁄", svg("M-60 -14L-4 -14L324 738L268 738Z"))
# ---------- money ----------
S, C, L, Y = rec("S"), rec("C"), rec("L"), rec("Y")
add("$", one(S, rect(222, 640, 270, 836), rect(238, -106, 286, 60)))
add("¢", one(C, rect(262, 640, 310, 806), rect(262, -106, 310, 70)))
add("€", one(C, BAR(-50, 400, 440), BAR(-50, 400, 280)))
add("£", one(cut(L, rect(0, 590, 400, 900)), svg("M65 588C62 700 170 768 304 768C440 768 520 690 520 590L476 590C476 670 410 726 322 726C250 726 219 690 220 588Z"), BAR(-40, 400, 370)))
add("¥", one(Y, BAR(130, 570, 250), BAR(130, 570, 110)))
# ---------- et, at, copyright ----------
def line(d, w=44):
    """A hairline along a path."""
    p = pathops.Path(); svg(d).replay(p.getPen()); p.stroke(w, pathops.LineCap.BUTT_CAP, pathops.LineJoin.ROUND_JOIN, 4); p.convertConicsToQuads(); p.simplify(fix_winding=True); return out(p)
add("&", one(svg("M98 590C98 470 300 330 440 0L622 0C520 300 300 420 262 520C236 590 240 650 250 704L170 704C120 690 98 650 98 590Z"),
    line("M126 610C126 690 180 714 262 714C350 714 412 676 412 610C412 480 78 400 66 176C60 60 120 10 214 10C400 10 560 150 590 372")))
add("@", one(svg("M664 -70C580 -104 490 -114 400 -110C180 -100 46 30 46 240L42 440C42 640 200 770 440 770C690 770 868 620 868 400L868 236C868 132 806 88 724 88C650 88 606 126 600 190L644 190C650 150 676 130 720 130C786 130 824 168 824 240L824 400C824 600 670 728 440 728C286 728 188 640 188 480L192 200C192 20 270 -66 420 -68C510 -70 590 -60 664 -26Z"),
    cut(svg("M610 572L610 150L500 150C500 176 490 192 470 184C390 144 290 100 290 200L286 360C286 470 420 572 520 572Z"), svg("M500 500C500 524 486 534 466 526C400 500 330 430 330 366L332 226C332 170 500 240 500 320Z"))))
add("©", one(cut(svg("M440 770C200 770 42 640 42 440L46 240C46 30 200 -108 440 -108C690 -108 868 40 868 240L868 420C868 630 690 770 440 770Z"), svg("M440 728C300 728 188 620 188 460L192 200C192 40 290 -66 440 -66C660 -66 824 70 824 240L824 420C824 600 660 728 440 728Z")), put(C, 500, 331, .72, .62)))

# ---------- accents and the other Latin capitals ----------
A, E, O, D = rec("A"), rec("E"), rec("O"), rec("D")
add("Æ", one(A, move(E, 392))); add("Œ", one(O, move(E, 424)))
add("Ø", one(O, svg("M20 -60L72 -60L560 760L508 760Z")))
add("Đ", one(D, BAR(236, 590, 610))); add("Ð", G["Dcroat"])
add("Ł", one(L, svg("M-20 300L-20 354L330 470L330 416Z")))
add("Þ", one(rect(45, 0, 209, CAP), move(cut(rec("P"), rect(0, -50, 300, 372)), 0, -130)))
add("ẞ", one(S, move(S, 480)))
MARK = {"\u0300": leaf(0, 0, .82), "\u0301": flip(leaf(0, 0, .82)), "\u0308": one(leaf(-112, 0, .74), leaf(112, 0, .74)), "\u0307": leaf(0, 0, .82),
    "\u0302": one(flip(leaf(-84, 0, .74)), leaf(84, 0, .74)), "\u030C": one(leaf(-84, 0, .74), flip(leaf(84, 0, .74))),
    "\u0303": wave(0, 0, 380, .8), "\u0304": rect(-170, -24, 170, 24), "\u030A": loop(0, 0, 1.05, .52),
    "\u0306": svg("M-150 70C-150 -20 -80 -66 10 -66C90 -66 150 -20 150 70L108 70C108 20 70 0 30 0C-40 0 -90 20 -106 70Z"),
    "\u030B": one(flip(leaf(-112, 0, .74)), flip(leaf(112, 0, .74)))}
TAIL = {"\u0327": COMMA, "\u0326": COMMA, "\u0328": flip(COMMA)}
base = {}
for c in range(0xC0, 0x21C):
    ch = chr(c); d = unicodedata.normalize("NFD", ch)
    if ch.lower() == ch or len(d) != 2 or d[0] not in "ABCDEFGHIJKLMNOPRSTUWYZ" or d[1] not in {**MARK, **TAIL} or c > 0x17F and c < 0x218: continue
    r = rec(d[0]); x0, y0, x1, y1 = box(r); mid = (x0 + x1) / 2
    if ch in "Ľ": r2 = put(COMMA, 400, 600, .8)
    elif d[1] in TAIL:
        m = put(TAIL[d[1]], 0, 0, .72); r2 = move(m, mid, y0 - 46 - box(m)[3])
    else: m = MARK[d[1]]; r2 = move(m, mid, max(y1, 716) + 52 - box(m)[1])
    n = add(ch, one(r, r2)); base[n] = d[0]

# ---------- side bearings: every side is measured against a straight stem ----------
STEP, PAD, TOP = 4, 400, 1100
class Flat(BasePen):
    def __init__(s): super().__init__(None); s.c, s.p = [], []
    def _moveTo(s, p): s.p = [p]
    def _lineTo(s, p): s.p.append(p)
    def _curveToOne(s, a, b, c):
        o = s.p[-1]
        for i in range(1, 13): t = i / 12; s.p.append(tuple((1-t)**3*o[k] + 3*(1-t)**2*t*a[k] + 3*(1-t)*t*t*b[k] + t**3*c[k] for k in (0, 1)))
    def _closePath(s): s.c.append(s.p)
    _endPath = _closePath
def sides(r):
    """Distance from the outline's own left and right edge to its ink, for every height; nothing there is 9999."""
    x0, _, x1, _ = box(r); f = Flat(); r.replay(f); acc = None
    for c in f.c:
        im = Image.new("1", (int((x1 - x0) / STEP) + 2, (TOP + 300) // STEP)); ImageDraw.Draw(im).polygon([((x - x0) / STEP, (TOP - y) / STEP) for x, y in c], fill=1)
        a = np.array(im); acc = a if acc is None else acc | a
    return np.where(acc.any(1), acc.argmax(1) * STEP, 9999), np.where(acc.any(1), acc[:, ::-1].argmax(1) * STEP, 9999)
BAND = slice((TOP - CAP) // STEP, TOP // STEP)                 # the height the eye follows: base line to cap line
DEEP, OPEN, NEAR, REF = 130, .52, 64, 60                       # how far into an open side the eye goes; how much of that white counts; the least distance; half the white between two stems
SIDE = {n: sides(r) for n, r in G.items()}; LSB, W = {}, {}
SMALL = {cmap[ord(c)] for c in "!\"'*,-.:;?_–—…•·¡¿’‘‚”“„<>‹›«»^~−+=×÷°()[]{}|¦"}
def bearing(p):
    white = np.minimum(p[BAND], DEEP).mean(); return REF - OPEN * white
for n, r in G.items():
    b = base.get(n, n); l, rr = SIDE[b]
    if n in SMALL: a = b_ = 44
    else: a, b_ = (max(4, bearing(x)) for x in (l, rr))
    x0, _, x1, _ = box(G[b]) if n not in SMALL else box(r)
    G[n] = move(r, round(a - x0)); W[n] = round(a + x1 - x0 + b_); LSB[n] = a
W["fraction"] = 200
G["fraction"] = move(G["fraction"], -box(G["fraction"])[0] - 90)
G["space"], W["space"] = RecordingPen(), 236; cmap[0x20] = cmap[0xA0] = "space"
G[".notdef"], W[".notdef"] = cut(rect(50, 0, 450, 700), rect(95, 45, 405, 655)), 500

# ---------- kerning: every pair against a pair of stems ----------
def edge(n):
    l, r = SIDE[n]; x0, _, x1, _ = box(G[n]); return np.where(l < 9999, l + x0, 9999), np.where(r < 9999, r + W[n] - x1, 9999)
EDGE = {n: edge(n) for n in G if n in SIDE and n not in base}
def near(r, l):
    """The least distance, looking a little up and down as well as straight across."""
    return min(np.min(r[max(0, k):len(r) + min(0, k)] + l[max(0, -k):len(l) + min(0, -k)]) for k in range(-9, 10, 3))
def white(a, b):
    r, l = EDGE[a][1], EDGE[b][0]; rb, lb = r[BAND], l[BAND]
    g = np.minimum(rb, max(0, rb.min()) + DEEP) + np.minimum(lb, max(0, lb.min()) + DEEP) if rb.min() < 9999 and lb.min() < 9999 else np.full(3, 2. * REF)
    g = np.minimum(g, 2 * REF + 170); return g.mean() * OPEN + (1 - OPEN) * min(g.min(), 2 * REF), near(r, l)
EVEN = white("H", "H")[0]
LET = [cmap[ord(c)] for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"] + ["AE", "OE", "Oslash", "Dcroat", "Lslash", "Thorn"]; FIG = [cmap[ord(c)] for c in "0123456789"]
PUN = [cmap[ord(c)] for c in ".,:;!?-–’‘”“\"'()[]{}/&@$€£¥#%*…«»‹›¿¡"]
kern = []
for a in LET + FIG + PUN:
    for b in LET + FIG + PUN:
        if a in PUN and b in PUN: continue
        w, d = white(a, b); k = EVEN - w
        if a in PUN or b in PUN: k = min(0, k) * .7
        k = max(k, NEAR - d); k = int(np.clip(round(k), -110, 70))
        if abs(k) >= 6: kern.append((a, b, k))
fam = {n: [n] + [m for m, b in base.items() if b == n] for n in LET + FIG + PUN}; fam["Dcroat"].append("Eth")
fam = {n: list(dict.fromkeys(v)) for n, v in fam.items()}
ix = {n: i for i, n in enumerate(fam)}
if "Eth" not in G: fam["Dcroat"].remove("Eth")
used = {n for a, b, _ in kern for n in (a, b)}
fea = "languagesystem DFLT dflt; languagesystem latn dflt;\n" + "\n".join(f"@K{ix[n]} = [{' '.join(v)}];" for n, v in fam.items() if n in used)
fea += "\nfeature kern {\n" + "\n".join(f"pos @K{ix[a]} @K{ix[b]} {k};" for a, b, k in kern) + "\n} kern;"

# ---------- the small letters type capitals ----------
for c, n in list(cmap.items()):
    lo = chr(c).lower()
    if len(lo) == 1 and lo != chr(c): cmap.setdefault(ord(lo), n)
cmap[0xDF] = cmap[0x1E9E]; cmap[0x131] = "I"; cmap[0xAD] = cmap[0x2010] = cmap[0x2011] = "hyphen"; cmap[0x2215] = "fraction"; cmap[0x2212] = cmap[ord("−")]
order = [".notdef", "space"] + [n for n in sorted(G, key=lambda n: min([c for c, m in cmap.items() if m == n] or [0])) if n not in (".notdef", "space")]
NAMES = dict(copyright="Copyright 2014, 2026 Polina Vasilyeva", familyName="Spiritual Labour", styleName="Regular", uniqueFontIdentifier="2.000;SpiritualLabour-Regular",
    fullName="Spiritual Labour Regular", version="Version 2.000", psName="SpiritualLabour-Regular", designer="Polina Vasilyeva")
fb = FontBuilder(1000, isTTF=False); fb.setupGlyphOrder(order); fb.setupCharacterMap(cmap); cs = {}
for n in order: p = T2CharStringPen(W[n], None); G[n].replay(p); cs[n] = p.getCharString()
fb.setupCFF("SpiritualLabour-Regular", {"FullName": "Spiritual Labour Regular", "FamilyName": "Spiritual Labour", "Weight": "Regular"}, cs, {})
fb.setupHorizontalMetrics({n: (W[n], round(box(G[n])[0]) if G[n].value else 0) for n in order})
fb.setupHorizontalHeader(ascent=1000, descent=-200); fb.setupNameTable(NAMES)
fb.setupOS2(version=4, sTypoAscender=1000, sTypoDescender=-200, sTypoLineGap=0, usWinAscent=1000, usWinDescent=280, sCapHeight=CAP, sxHeight=CAP, usWeightClass=400, fsSelection=0x40 | 0x80, fsType=0, achVendID="NONE")
fb.setupPost(underlinePosition=-140, underlineThickness=44); addOpenTypeFeaturesFromString(fb.font, fea)
b = io.BytesIO(); fb.font.save(b); OT = b.getvalue(); fb.font.flavor = "woff2"; b = io.BytesIO(); fb.font.save(b); W2 = b.getvalue()
open(f"{HERE}/fonts/SpiritualLabour-Regular.woff2", "wb").write(W2)
with zipfile.ZipFile(f"{HERE}/fonts/download/SpiritualLabour-Regular.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for n, d in (("SpiritualLabour-Regular.otf", OT), ("SpiritualLabour-Regular.woff2", W2), ("README.txt", "Spiritual Labour, a display typeface by Polina Vasilyeva.\nCapitals and figures, one weight.\nFree for personal and commercial use. Credit is appreciated.\n")): z.writestr(n, d)
if len(sys.argv) > 2: open(sys.argv[2] + "/SpiritualLabour-Regular.otf", "wb").write(OT)
print(len(order), "glyphs", len(cmap), "characters", len(kern), "kerns; woff2", len(W2)); print({n: (round(LSB[n]), W[n]) for n in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"})
