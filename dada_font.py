"""Dada, the release: a capitals-only typeface. python3 dada_font.py <Polina's original .otf> <Archivo variable .ttf> <Archivo OFL.txt>

Polina's drawn letters (A C I M O P Q R X Y, 8 and the points) are taken from her file, point for point. Everything she left
neutral was Linotype's outline, which cannot be given away, so it is set from Archivo (SIL Open Font License) at the weight
and width that match. The small letters type capitals. ss01 gives the neutral form of a drawn letter.
Writes fonts/Dada-Regular.woff2 and fonts/download/Dada-Regular.zip. Then run dada_redraw.py: it puts in the redrawn outlines."""
import sys, os, site, io, unicodedata, zipfile
sys.path.append(site.getusersitepackages()); sys.path += [p for p in os.environ.get("DADA_LIBS", "").split(":") if p]  # DADA_LIBS: where skia-pathops is, if not installed
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
from fontTools.fontBuilder import FontBuilder
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.recordingPen import DecomposingRecordingPen, RecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString

HERE = os.path.dirname(os.path.abspath(__file__))
SRC, ARCHIVO, OFL = sys.argv[1:4]
CAP, SB = 714, 44
DRAWN = "ACIMOPQRXY8.,:!?"          # hers
old = TTFont(SRC); ogs, ocm = old.getGlyphSet(), old.getBestCmap()
arc = instantiateVariableFont(TTFont(ARCHIVO), {"wght": 900, "wdth": 67})
ags, acm = arc.getGlyphSet(), arc.getBestCmap()
K = CAP / arc["OS/2"].sCapHeight

def rec(gs, name, t=(1, 0, 0, 1, 0, 0)):
    d = DecomposingRecordingPen(gs); gs[name].draw(d)
    out = RecordingPen(); d.replay(TransformPen(out, t)); return out
def clean(r):
    """One contour out of overlapping ones."""
    try: import pathops
    except ImportError: return r
    p = pathops.Path(); r.replay(p.getPen()); p.simplify(fix_winding=True, keep_starting_points=False)
    out = RecordingPen(); p.draw(out); return out
def box(r):
    b = BoundsPen(None); r.replay(b); return b.bounds
def shift(r, dx, dy=0):
    out = RecordingPen(); r.replay(TransformPen(out, (1, 0, 0, 1, dx, dy))); return out
def join(*rs):
    out = RecordingPen(); out.value = [v for r in rs for v in r.value]; return out

G, W, cmap = {}, {}, {}
def neutral(ch): n = acm[ord(ch)]; return clean(rec(ags, n, (K, 0, 0, K, 0, 0))), ags[n].width * K
def add(name, r, w): G[name], W[name] = r, round(w); return name

caps = [c for c in range(0x20, 0x180) if c in acm and chr(c).isprintable() and not (chr(c).islower() and len(chr(c).upper()) == 1 and ord(chr(c).upper()) in acm)]
extra = [c for c in (0x1E9E, 0x218, 0x21A, 0x2013, 0x2014, 0x2018, 0x2019, 0x201A, 0x201C, 0x201D, 0x201E, 0x2020, 0x2021, 0x2022, 0x2026, 0x2030, 0x2039, 0x203A, 0x2044, 0x20AC, 0x2122, 0x2212) if c in acm]
SKIP = set("ĸŉſªºﬁﬂ")
name_of = {}
marks = {"\u0327": "below", "\u0328": "below", "\u0326": "below"}
for c in caps + extra:
    ch = chr(c)
    if ch in SKIP or ch in "\u00a0\u00ad": continue
    nm = name_of[ch] = acm[c]
    if ch in DRAWN:
        r = rec(ogs, ocm[c]); x0, _, x1, _ = box(r)
        add(nm, shift(r, 30 - x0), x1 - x0 + 60)
        add(nm + ".ss01", *neutral(ch))
    else:
        r, w = neutral(ch); add(nm, r, w)
# points hers, where a sign is built of them
def build(ch, parts, w): add(name_of[ch], join(*parts), w)
dot, com = rec(ogs, ocm[ord(".")]), rec(ogs, ocm[ord(",")])
bd, bc = box(dot), box(com)
col = rec(ogs, ocm[ord(":")]); bcol = box(col); up = bcol[3] - bd[3]
wd = bd[2] - bd[0]
build(";", [shift(com, 30 - bc[0] + (wd - (bc[2] - bc[0])) / 2), shift(dot, 30 - bd[0], up)], wd + 60)
build("…", [shift(dot, 30 - bd[0] + i * (wd + 26)) for i in range(3)], 3 * wd + 52 + 60)
for ch, src in (("¡", "!"), ("¿", "?")):
    s = G[name_of[src]]; x0, y0, x1, y1 = box(s); out = RecordingPen(); s.replay(TransformPen(out, (-1, 0, 0, -1, x0 + x1, CAP)))
    build(ch, [out], W[name_of[src]])
# accents on the drawn letters
for ch, nm in list(name_of.items()):
    d = unicodedata.normalize("NFD", ch)
    if len(d) < 2 or d[0] not in "ACIMOPQRXY" or ord(d[1]) not in acm: continue
    parts, b = [G[name_of[d[0]]]], box(G[name_of[d[0]]])
    neut = G[name_of[d[0]] + ".ss01"] if name_of[d[0]] + ".ss01" in G else None
    add(nm + ".ss01", *neutral(ch))
    top = b[3]
    for m in d[1:]:
        mr = clean(rec(ags, acm[ord(m)], (K, 0, 0, K, 0, 0))); mb = box(mr); cx = (b[0] + b[2]) / 2 - (mb[0] + mb[2]) / 2
        if m in marks: parts.append(shift(mr, cx, (b[1] - 6) - mb[3] + 24))
        else: parts.append(shift(mr, cx, top + 46 - mb[1])); top += 46 + mb[3] - mb[1]
    add(nm, join(*parts), W[name_of[d[0]]])
add("space", RecordingPen(), 205); name_of[" "] = "space"
nd = RecordingPen(); nd.value = [("moveTo", ((50, 0),)), ("lineTo", ((450, 0),)), ("lineTo", ((450, CAP),)), ("lineTo", ((50, CAP),)), ("closePath", ()),
    ("moveTo", ((110, 60),)), ("lineTo", ((110, CAP - 60),)), ("lineTo", ((390, CAP - 60),)), ("lineTo", ((390, 60),)), ("closePath", ())]
add(".notdef", nd, 500)
for ch, nm in name_of.items():
    cmap[ord(ch)] = nm
    lo = ch.lower()
    if lo != ch and len(lo) == 1: cmap[ord(lo)] = nm            # the small letter types the capital
if "ẞ" in name_of: cmap[ord("ß")] = name_of["ẞ"]
cmap[0xA0], cmap[0xAD] = "space", name_of["-"]
cmap[ord("ı")] = name_of["I"]
order = [".notdef", "space"] + sorted((n for n in G if n not in (".notdef", "space")), key=lambda n: (n.endswith(".ss01"), min([c for c, v in cmap.items() if v == n.replace(".ss01", "")] or [9**9])))

# ---------- spacing: every pair is measured, height by height, against a pair of stems ----------
STEP = 4
def profile(r, w):
    b = box(r)
    pad = 400; H = (1100 + 300) // STEP; im = Image.new("1", (int((w + 2 * pad) / STEP), H)); d = ImageDraw.Draw(im)
    acc = np.zeros((H, im.width), bool)
    from fontTools.pens.basePen import BasePen
    class Flat(BasePen):
        def __init__(s): super().__init__(None); s.c = []; s.p = []
        def _moveTo(s, p): s.p = [p]
        def _lineTo(s, p): s.p.append(p)
        def _curveToOne(s, a, b, c):
            o = s.p[-1]
            for i in range(1, 9): t = i / 8; s.p.append(tuple((1-t)**3*o[k] + 3*(1-t)**2*t*a[k] + 3*(1-t)*t*t*b[k] + t**3*c[k] for k in (0, 1)))
        def _closePath(s): s.c.append(s.p)
        _endPath = _closePath
    f = Flat(); r.replay(f)
    for c in f.c:
        if len(c) < 3: continue
        im.paste(0, (0, 0) + im.size); d.polygon([((x + pad) / STEP, (1100 - y) / STEP) for x, y in c], fill=1); acc |= np.array(im)
    lo, hi = (1100 - CAP) // STEP, 1100 // STEP
    a = acc[lo:hi]; L = np.where(a.any(1), a.argmax(1) * STEP - pad, 9999); R = np.where(a.any(1), w - ((im.width - 1 - a[:, ::-1].argmax(1)) * STEP - pad), 9999)
    return L, R
P = {n: profile(G[n], W[n]) for n in G if G[n].value}
DEPTH = 120                                                   # how far into an open side the eye goes
def gap(a, b):
    r = np.minimum(P[a][1], P[a][1].min() + DEPTH); l = np.minimum(P[b][0], P[b][0].min() + DEPTH); g = r + l
    return .72 * g.mean() + .28 * (P[a][1] + P[b][0]).min(), (P[a][1] + P[b][0]).min()
letters = [name_of[c] for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"]
H = name_of["H"]; REF = gap(H, H)[0]
# drawn letters first get side bearings that sit right beside a stem
for ch in "ACIMOPQRXY8":
    n = name_of[ch]; right = np.clip(REF - gap(n, H)[0], -40, 40); left = np.clip(REF - gap(H, n)[0], -40, 40)
    G[n] = shift(G[n], round(left)); W[n] += round(left + right); P[n] = profile(G[n], W[n])
    for c2, n2 in name_of.items():
        if c2 != ch and unicodedata.normalize("NFD", c2)[0] == ch and n2 in G: G[n2] = shift(G[n2], round(left)); W[n2] = W[n]
sets = letters + [name_of[c] for c in ".,:;!?-&"]
kern = []
for a in sets:
    for b in sets:
        m, near = gap(a, b); k = REF + 4 - m
        k = max(k, 26 - near); k = int(np.clip(round(k), -95, 40))
        if a in letters[26:] and b in letters[26:]: k = 0     # figures keep their columns
        if abs(k) >= 8: kern.append((a, b, k))
fam = {n: [n] for n in sets}
for ch, n in name_of.items():
    b = unicodedata.normalize("NFD", ch)
    if len(b) > 1 and b[0] in name_of and name_of[b[0]] in fam: fam[name_of[b[0]]].append(n)
fea = ["languagesystem DFLT dflt; languagesystem latn dflt;"] + [f"@K_{i} = [{' '.join(fam[n])}];" for i, n in enumerate(sets)]
ix = {n: i for i, n in enumerate(sets)}
alts = [n for n in G if n.endswith(".ss01")]
fea.append('feature ss01 { featureNames { name "Neutral"; }; ' + " ".join(f"sub {n[:-5]} by {n};" for n in alts) + " } ss01;")
fea.append("feature kern { " + " ".join(f"pos @K_{ix[a]} @K_{ix[b]} {k};" for a, b, k in kern) + " } kern;")
fea = "\n".join(fea)

LIC = ("This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org")
NAMES = dict(copyright="Copyright 2016, 2026 Polina Vasilyeva (Dada). Neutral letters: Copyright 2020 The Archivo Project Authors (https://github.com/Omnibus-Type/Archivo)",
    familyName="Dada", styleName="Regular", uniqueFontIdentifier="1.000;Dada-Regular", fullName="Dada Regular", version="Version 1.000", psName="Dada-Regular",
    designer="Polina Vasilyeva", licenseDescription=LIC, licenseInfoURL="https://openfontlicense.org")
def make(ttf):
    fb = FontBuilder(1000, isTTF=ttf); fb.setupGlyphOrder(order); fb.setupCharacterMap(cmap)
    if ttf:
        gl = {}
        for n in order:
            p = TTGlyphPen(None); G[n].replay(Cu2QuPen(p, .6, reverse_direction=True)); gl[n] = p.glyph()
        fb.setupGlyf(gl)
    else:
        cs = {}
        for n in order:
            p = T2CharStringPen(W[n], None); G[n].replay(p); cs[n] = p.getCharString()
        fb.setupCFF("Dada-Regular", {"FullName": "Dada Regular", "FamilyName": "Dada", "Weight": "Black"}, cs, {})
    fb.setupHorizontalMetrics({n: (W[n], round(box(G[n])[0]) if G[n].value else 0) for n in order})
    fb.setupHorizontalHeader(ascent=1010, descent=-250); fb.setupNameTable(NAMES)
    fb.setupOS2(version=4, sTypoAscender=1010, sTypoDescender=-250, sTypoLineGap=0, usWinAscent=1290, usWinDescent=330, sCapHeight=CAP, sxHeight=CAP,
                usWeightClass=900, usWidthClass=3, fsSelection=0x40 | 0x80, achVendID="NONE", fsType=0)
    fb.setupPost(underlinePosition=-120, underlineThickness=80)
    addOpenTypeFeaturesFromString(fb.font, fea); return fb.font
otf, ttf = make(False), make(True)
b = io.BytesIO(); otf.save(b); OT = b.getvalue(); b = io.BytesIO(); ttf.save(b); TT = b.getvalue()
ttf.flavor = "woff2"; b = io.BytesIO(); ttf.save(b); W2 = b.getvalue()
open(os.path.join(HERE, "fonts/Dada-Regular.woff2"), "wb").write(W2)
os.makedirs(os.path.join(HERE, "fonts/download"), exist_ok=True)
with zipfile.ZipFile(os.path.join(HERE, "fonts/download/Dada-Regular.zip"), "w", zipfile.ZIP_DEFLATED) as z:
    for n, d in (("Dada-Regular.otf", OT), ("Dada-Regular.ttf", TT), ("Dada-Regular.woff2", W2),
                 ("OFL.txt", NAMES["copyright"] + "\n\n" + open(OFL).read().split("\n", 2)[2])): z.writestr(n, d)
print(len(order), "glyphs", len(cmap), "characters", len(kern), "kerns; woff2", len(W2))
if len(sys.argv) > 4: open(sys.argv[4] + "/Dada.otf", "wb").write(OT); open(sys.argv[4] + "/Dada.ttf", "wb").write(TT)
