"""Posters and wallpapers for the Dada page. python3 dada_posters.py <dada ball_last_1-9 2.pdf> <folder with the three wallpapers>
Three sheets for Everything Is Dada are set here in Polina's typeface; the nine Dada Ball sheets come from her own file."""
import sys, os, site, io
sys.path.append(site.getusersitepackages()); sys.path += [p for p in os.environ.get("DADA_LIBS", "").split(":") if p]
import fitz
try: import uharfbuzz as hb
except ImportError: hb = None  # only the Dada sheets need it; the PP Mori ones kern from the font's own pair table
from PIL import Image
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen
OUT = "assets/dada/"; TT = TTFont("fonts/Dada-Regular.woff2"); GS = TT.getGlyphSet(); ORD = TT.getGlyphOrder()
TT.flavor = None; _b = io.BytesIO(); TT.save(_b); FONT = hb and hb.Font(hb.Face(_b.getvalue()))
def shape(t):
    b = hb.Buffer(); b.add_str(t); b.guess_segment_properties(); hb.shape(FONT, b); x, out = 0, []
    for i, p in zip(b.glyph_infos, b.glyph_positions): out.append((ORD[i.codepoint], x + p.x_offset)); x += p.x_advance
    return out
def line(t, x, y, w, fill):
    """t set to the width w, its capitals standing on y. Gives the path and the height of a capital."""
    g = shape(t); bp = BoundsPen(GS)
    for n, dx in g: GS[n].draw(TransformPen(bp, (1, 0, 0, 1, dx, 0)))
    a, _, b, _ = bp.bounds; k = w / (b - a); p = SVGPathPen(GS, lambda v: f"{v:.1f}")
    for n, dx in g: GS[n].draw(TransformPen(p, (k, 0, 0, -k, x + (dx - a) * k, y)))
    return f'<path fill="{fill}" d="{p.getCommands()}"/>', 714 * k
def height(t, w): return line(t, 0, 0, w, "")[1]
X, WD = 110, 1220
FOOT = ["YALE UNIVERSITY ART GALLERY", "FEBRUARY 12–JULY 3, 2016"]
def sheet(rows, ground, ink, gap, top):
    """Rows of type, each as wide as the sheet, spread from top to foot."""
    y = 2160 - 100; art = ""
    for t in reversed(FOOT): d, h = line(t, X, y, WD, ink); art += d; y -= h + 46
    y = top
    for t, g in rows: h = height(t, WD); y += h; art += line(t, X, y, WD, ink)[0]; y += gap + g
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1440 2160" width="1440" height="2160"><rect width="1440" height="2160" fill="{ground}"/>{art}</svg>', y
def png(svg):
    d = fitz.open(stream=svg.encode(), filetype="svg"); q = d[0]; z = 1440 / q.rect.width; m = q.get_pixmap(matrix=fitz.Matrix(z, z)); return Image.frombytes("RGB", (m.width, m.height), m.samples)
def put(im, name, sizes=(1200,)):
    for s in sizes: im.resize((s, round(s * im.height / im.width)), Image.LANCZOS).save(f"{OUT}{name}-{s}.webp", quality=88, method=6)
ART = [("everything", [("EVERY", 0), ("THING IS", 0), ("DADA", 0)], "#ffffff", "#000000", 170, 130), ("conquers", [("DADA", 0), ("CON", 0), ("QUERS", 0)], "#0000ff", "#ffffff", 120, 110),
       ("dead", [("ART", 0), ("IS DEAD!", 0)], "#000000", "#ffffff", 250, 130)]
if __name__ == "__main__":
    for n, rows, g, i, gap, top in ART:
        s, y = sheet(rows, g, i, gap, top); print(n, round(y)); put(png(s), "poster-" + n)
    d = fitz.open(sys.argv[1])
    for k, q in enumerate(d):
        m = q.get_pixmap(matrix=fitz.Matrix(.5, .5)); put(Image.frombytes("RGB", (m.width, m.height), m.samples), f"ball-{k + 1}")
    W = sys.argv[2] + "/"
    for f, n in (("dada collage-Recovered.jpg", "wall-arp"), ("dl/dada1.jpg", "wall-collage")): Image.open(W + f).convert("RGB").save(f"{OUT}{n}-1500.webp", quality=90)
    can = Image.open(W + "dl/w3.tif").convert("L").crop((500, 290, 1825, 2880)); can.resize((900, round(900 * can.height / can.width)), Image.LANCZOS).save(OUT + "wall-can-900.webp", quality=88)
    Image.open(W + "dl/biba1-9.jpeg").convert("RGB").save(OUT + "lounge-1035.webp", quality=90)

def lounge(src=OUT + "lounge-1035.webp"):
    """The gallery photo at twice its size, sharpened, and the patch of it where the jellyfish neon is out:
    the page lays the patch over the photo and lets it show for an instant, so the neon flickers on the wall."""
    import numpy as np
    from PIL import ImageFilter
    im = Image.open(src).convert("RGB"); big = im.resize((im.width * 2, im.height * 2), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=2.2, percent=70, threshold=2))
    big.save(OUT + "lounge-2070.webp", quality=90, method=6)
    x0, y0, x1, y1 = 1440, 400, 1750, 740; a = np.asarray(big.crop((x0, y0, x1, y1))).astype(float)  # the neon and its halo
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]; cx, cy = a.shape[1] / 2 + 4, a.shape[0] / 2 - 10
    m = np.clip(1.25 - np.hypot((xx - cx) / (a.shape[1] * .5), (yy - cy) / (a.shape[0] * .5)) * 1.25, 0, 1) ** 1.2; m = np.clip(m * 2.2, 0, 1)[..., None]
    wall = np.percentile(a.reshape(-1, 3), 12, axis=0); low = np.minimum(a, wall)
    tube = np.clip((a.mean(2, keepdims=True) - 215) / 40, 0, 1)  # the glass itself stays a pale grey line
    out = low + (a - low) * (1 - m * (.93 - .2 * tube))
    Image.fromarray(out.round().clip(0, 255).astype("uint8")).save(OUT + "lounge-off.webp", quality=95, method=6)
    print("patch", x0 / big.width, y0 / big.height, (x1 - x0) / big.width, (y1 - y0) / big.height)

MORI = os.path.expanduser("~/Library/Fonts/PPMori-%s.otf")
BALL_TYPE = {  # the four all-type Dada Ball sheets, reset in PP Mori SemiBold; *…* is italic, as on the originals
    1: ["THERE’S", "NO TELLING", "WHAT’S", "GOING ON.", "*DADA BALL*", "AND", "THAT’S ALL."],
    2: ["SO WHY", "AREN’T YOU", "GOING?", "WELL, WHY", "AREN’T YOU", "GOING?", "*DADA* BALL"],
    3: ["TO GO TO...", "TO GO TO...", "WHERE", "WAS", "I GOING?", "*DADA BALL*"],
    7: ["TO GO", "TO... TO", "GO TO...", "WHERE", "WAS I", "GOING?", "*DADA BALL*"]}
BALL_SIDE = (["THURSDAY", "FEBRUARY", "25", "5:30PM"], ["YALE", "UNIVERSITY", "ART", "GALLERY"])  # the foot of the sheets, now beside the shortest line
def ball_type():
    """Centred lines of one size, the widest as wide as the sheet allows. Sheet 3 keeps its six lines in the six belts js/dada.js moves."""
    def kerns(t):
        """(left, right) -> units, read from the kern feature's pair lookups."""
        g = t["GPOS"].table; K = {}; cache = {}
        for fr in g.FeatureList.FeatureRecord:
            if fr.FeatureTag != "kern": continue
            for li in fr.Feature.LookupListIndex:
                for st in g.LookupList.Lookup[li].SubTable:
                    st = getattr(st, "ExtSubTable", st)
                    if getattr(st, "LookupType", 2) != 2 and not hasattr(st, "Coverage"): continue
                    cov = st.Coverage.glyphs
                    if st.Format == 1:
                        for l, ps in zip(cov, st.PairSet):
                            for r in ps.PairValueRecord:
                                if r.Value1 and (l, r.SecondGlyph) not in K: K[(l, r.SecondGlyph)] = r.Value1.XAdvance or 0
                    else: cache.setdefault(id(st), st)
        subs = list(cache.values())
        def k(l, r):
            if (l, r) in K: return K[(l, r)]
            for st in subs:
                if l in st.Coverage.glyphs:
                    v = st.Class1Record[st.ClassDef1.classDefs.get(l, 0)].Class2Record[st.ClassDef2.classDefs.get(r, 0)].Value1
                    return (v.XAdvance or 0) if v else 0
            return 0
        return k
    F = {}
    for k, n in ((0, "SemiBold"), (1, "SemiBoldItalic")):
        t = TTFont(MORI % n); F[k] = (t.getBestCmap(), t.getGlyphSet(), t["hmtx"].metrics, kerns(t))
    def runs(s):  # [(text, italic)]
        return [(x, i % 2) for i, x in enumerate(s.split("*")) if x]
    def shape(s, tr=-12):
        out, x = [], 0
        for txt, it in runs(s):
            cm, gs, adv, kern = F[it]; names = [cm[ord(c)] for c in txt]
            for i, n in enumerate(names):
                out.append((gs, n, x)); x += adv[n][0] + tr + (kern(n, names[i + 1]) if i + 1 < len(names) else 0)
        return out, x - tr
    def draw(s, x, base, size, at=.5):
        """at: 0 starts at x, .5 centres on it, 1 ends at it."""
        g, w = shape(s); k = size / 1000; x0 = x - w * k * at; d = ""
        for gs, n, dx in g:
            p = SVGPathPen(gs, lambda v: f"{v:.1f}"); gs[n].draw(TransformPen(p, (k, 0, 0, -k, x0 + dx * k, base))); d += p.getCommands()
        return d
    # After the Wes Anderson posters set in GT Alpina (grillitype.com/in-use): capitals of one size stacked tight at the foot of the sheet,
    # the widest line as wide as the sheet allows, date and place as four small lines in the gaps either side of the shortest line.
    M, LEAD = 42, 1.34; W = 1200 - 2 * M
    sizes = {n: W / max(shape(s)[1] for s in L) * 1000 for n, L in BALL_TYPE.items()}
    short = {n: min(range(len(L)), key=lambda i: (shape(L[i])[1], -i)) for n, L in BALL_TYPE.items()}
    widest = max(shape(t)[1] for side in BALL_SIDE for t in side)
    small = min(((W - shape(L[short[n]])[1] * sizes[n] / 1000) / 2 - 26) / widest * 1000 for n, L in BALL_TYPE.items())
    for n, L in BALL_TYPE.items():
        size = sizes[n]; cap = .7 * size; pitch = cap * LEAD; last = 1800 - M - 6; bases = [last - pitch * (len(L) - 1 - i) for i in range(len(L))]
        d = "".join(draw(s, 600, y, size) for s, y in zip(L, bases))
        y0 = bases[short[n]] - cap; step = (cap - .7 * small) / 3
        for side, x, at in zip(BALL_SIDE, (M, 1200 - M), (0, 1)): d += "".join(draw(t, x, y0 + .7 * small + step * i, small, at) for i, t in enumerate(side))
        svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 1800" width="1200" height="1800"><rect width="1200" height="1800" fill="#fff"/><path fill="#000" d="{d}"/></svg>'
        q = fitz.open(stream=svg.encode(), filetype="svg")[0]; m = q.get_pixmap(matrix=fitz.Matrix(1200 / q.rect.width, 1200 / q.rect.width))
        Image.frombytes("RGB", (m.width, m.height), m.samples).save(f"{OUT}ball-{n}-1200.webp", quality=88, method=6)
        print("ball", n, round(size), "small", round(small), "belts from", round((bases[0] - cap - (pitch - cap) / 2) / 1800, 4), "pitch", round(pitch / 1800, 4))
