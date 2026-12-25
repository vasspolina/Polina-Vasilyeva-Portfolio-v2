"""Alexander Wang bodywear: the pack artwork as vector.

One source for the live guideline (aw_guide.py) and for the textures of the 3D mockups (_mockup/aw). Everything is
drawn in hundredths of an inch, at the sizes in the packaging brief. Type is outlined AW Chinatown Grotesque; the
slogans are outlined Helvetica Neue Condensed Black, slanted, as on the printed packs.

    python3 aw_art.py            # writes assets/alexander-wang/guide/*.svg (needs the desktop fonts)
    python3 aw_art.py --tex DIR  # writes the texture SVGs for the mockups
"""
import os, sys
RED, BLUE, SHELF = "#E0271D", "#0150B4", "#9DBFE6"
HERE = os.path.dirname(os.path.abspath(__file__))
AW = "/Library/Fonts/AWChinatownGrotesque-%s.ttf"
HN = "/System/Library/Fonts/HelveticaNeue.ttc"
_f = {}

def _font(w):
    if w not in _f:
        from fontTools.ttLib import TTFont, TTCollection
        if w == "Slogan":
            f = next(x for x in TTCollection(HN).fonts if "Condensed Black" in str(x["name"].getDebugName(4)))
        else: f = TTFont(AW % w)
        _f[w] = (f, f.getGlyphSet(), f.getBestCmap(), f["head"].unitsPerEm)
    return _f[w]

def _run(s, w, size, track, sx=1.0, slant=0.0):
    """Outline a line of type from x = 0 on the baseline. Returns (path, ink left, ink right)."""
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen
    from fontTools.pens.boundsPen import BoundsPen
    f, gs, cm, upm = _font(w); k = size / upm; x = 0; d = []; lo = hi = None
    for ch in s:
        g = gs[cm[ord(ch)]]; t = (k * sx, 0, k * slant, -k, x, 0)
        p = SVGPathPen(gs, ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip(".")); g.draw(TransformPen(p, t)); d.append(p.getCommands())
        b = BoundsPen(gs); g.draw(TransformPen(b, t))
        if b.bounds: lo = b.bounds[0] if lo is None else min(lo, b.bounds[0]); hi = b.bounds[2] if hi is None else max(hi, b.bounds[2])
        x += g.width * k * sx + track * size
    return "".join(d), lo or 0, hi or 0

def text(s, x, y, size, w="Medium", fill=BLUE, anchor="m", track=0.0, sx=1.0, slant=0.0, width=None):
    """A line of outlined type, aligned on its ink. width: scale the size so the ink is that wide."""
    d, lo, hi = _run(s, w, size, track, sx, slant)
    if width:
        size *= width / (hi - lo); d, lo, hi = _run(s, w, size, track, sx, slant)
    dx = x - {"s": lo, "m": (lo + hi) / 2, "e": hi}[anchor]
    return f'<path fill="{fill}" transform="translate({dx:.2f} {y:.2f})" d="{d}"/>'

# ---------- logo: measured off the lockup (1920 x 380 there), returned at width 1000 ----------
def lockup(cx, top, width, a=RED, b=BLUE):
    """alexanderwang over bodywear. top is the top of the l; the block is .198 of its width high."""
    k = width / 1920
    d, lo, hi = _run("alexanderwang", "Bold", 186.0, 0)
    tr = (1920 - (hi - lo)) / 12 / 186.0
    out = text("alexanderwang", cx, top + 138 * k, 186 * k, "Bold", a, "m", tr)
    d, lo, hi = _run("bodywear", "Bold", 138.0, 0, .87)
    tr = (1020 - (hi - lo)) / 7 / 138.0
    return out + text("bodywear", cx, top + 351 * k, 138 * k, "Bold", b, "m", tr, .87)

def bodywear(cx, base, width, fill=BLUE):
    d, lo, hi = _run("bodywear", "Bold", 138.0, 0, .87)
    tr = (1020 - (hi - lo)) / 7 / 138.0
    return text("bodywear", cx, base, 138 * width / 1020, "Bold", fill, "m", tr, .87)

def wordmark(cx, base, width, fill=RED):
    d, lo, hi = _run("alexanderwang", "Bold", 186.0, 0)
    return text("alexanderwang", cx, base, 186 * width / 1920, "Bold", fill, "m", (1920 - (hi - lo)) / 12 / 186.0)

def amark(cx, top, width, a=RED, b=BLUE):
    """The a over bodywear, both one width; the a is 1404 x 1307, bodywear sits 146 under it."""
    k = width / 1404
    _, lo, hi = _run("a", "Bold", 1000, 0)
    sx = (1404 / 1307) / ((hi - lo) / 565)
    out = text("a", cx, top + 1307 * k * (553 / 565), 1000 * 1307 / 565 * k, "Bold", a, "m", 0, sx)
    return out + bodywear(cx, top + (1791 + 741 * .1895 - 338) * k, width, b)

# ---------- garments: front flats, centred on 0, one line weight ----------
def _mir(half, whole=""):
    return f'<g>{half}</g><g transform="scale(-1 1)">{half}</g>{whole}'
P = lambda d: f'<path d="{d}"/>'
GARMENTS = {   # name: (drawing, half width, top, bottom)
    "briefs": (_mir(P("M0 9Q52 8 93-3L89 22Q48 32 0 33") + P("M0 25Q47 24 90 14") +
                    P("M89 22L87 40C58 46 30 66 19 104Q10 108 0 108") + P("M86 34C52 40 24 62 13 105") + P("M17 88Q8 91 0 91")), 93, -3, 108),
    "thongs": (_mir(P("M0 9Q52 8 93-3L89 20Q48 30 0 31") + P("M0 23Q47 22 90 12") +
                    P("M89 20L88 30C50 34 16 52 9 120Q4 123 0 123") + P("M88 25C44 29 11 50 4 122") + P("M9 100Q4 102 0 102")), 93, -3, 123),
    "boxer briefs": (_mir(P("M0 4Q40 4 76 0L78 22Q40 27 0 27") + P("M0 21Q40 21 77 16") + P("M78 22L92 128Q50 140 14 138L0 100") + P("M91 120Q50 131 13 129"),
                          P("M-20 26C-30 58-22 84 0 100C22 84 30 58 20 26") + P("M-14 26C-24 58-16 80 2 94") + P("M20 42Q6 56-1 82") + P("M0 27L0 40")), 92, 0, 138),
    "v-neck bralettes": (_mir(P("M34-104L54-104C56-58 64-26 90-6L88 26Q44 32 0 32") + P("M34-104C32-60 20-22 0 8") + P("M39-104C37-58 24-16 2 14") +
                              P("M50-104C52-54 60-22 87 0") + P("M0 14Q44 14 89 8") + P("M0 26Q44 26 88 20") + P("M34-22C38-8 40 2 40 13")), 90, -104, 32),
    "triangle bralettes": (_mir(P("M43-108L43-52") + P("M47-108L47-52") + P("M43-52C34-28 18-6 0 10") + P("M47-52C54-28 66-6 88 8L86 30Q44 36 0 36") +
                                P("M45-44C36-20 20 2 3 16") + P("M45-44C54-18 66 4 86 14") + P("M0 16Q44 20 87 14") + P("M0 30Q44 30 86 24") + P("M45-44L45 17")), 88, -108, 36),
    "short sleeve crewnecks": (_mir(P("M30-92C22-74 10-70 0-70") + P("M36-94C27-66 12-61 0-61") + P("M30-92Q15-88 0-88") + P("M36-94L68-82C88-70 98-44 108-18L78-4L66-28") +
                                    P("M105-24L76-10") + P("M66-52C64-10 66 60 66 100Q30 104 0 104") + P("M66 93Q30 97 0 97") + P("M68-82C62-70 64-56 66-28")), 108, -94, 104),
    "long sleeve crewnecks": (_mir(P("M30-92C22-74 10-70 0-70") + P("M36-94C27-66 12-61 0-61") + P("M30-92Q15-88 0-88") + P("M36-94L66-82C86-68 92-30 104 20L112 80L94 84L80 26L66-22") +
                                   P("M110 71L92 75") + P("M66-52C64-10 66 60 66 100Q30 104 0 104") + P("M66 93Q30 97 0 97") + P("M66-82C60-68 64-52 66-22")), 112, -94, 104),
    "classic racer tanks": (_mir(P("M26-104L40-104C40-62 44-34 64-22C64 20 66 62 68 100Q32 104 0 104") + P("M26-104C26-62 14-48 0-48") + P("M31-104C31-56 16-42 0-42") +
                                 P("M35-104C35-58 40-28 63-15") + P("M67 93Q32 97 0 97"), P("M-26-104C-18-84-10-74 0-74C10-74 18-84 26-104") + P("M-14-80L-9-45") + P("M14-80L9-45")), 68, -104, 104),
    "classic tanks": (_mir(P("M28-104L46-104C46-62 50-34 66-22C66 20 67 62 68 100Q32 104 0 104") + P("M28-104C28-58 16-38 0-38") + P("M33-104C33-52 18-32 0-32") +
                           P("M41-104C41-58 46-28 65-15") + P("M67 93Q32 97 0 97"), P("M-28-104C-20-88-10-84 0-84C10-84 20-88 28-104")), 68, -104, 104),
}
def garment(name, cx, cy, width=None, height=None, sw=1.5, stroke=BLUE):
    g, hw, t, b = GARMENTS[name]
    k = min(width / (2 * hw) if width else 9e9, height / (b - t) if height else 9e9)
    return (f'<g transform="translate({cx:.2f} {cy - (t + b) / 2 * k:.2f}) scale({k:.4f})" fill="none" stroke="{stroke}" '
            f'stroke-width="{sw / k:.3f}" stroke-linecap="round" stroke-linejoin="round">{g}</g>')

# ---------- shared pieces ----------
def rules(x0, x1, y, h=2.2, gap=3.2):
    return f'<rect x="{x0}" y="{y}" width="{x1 - x0}" height="{h}" fill="{RED}"/><rect x="{x0}" y="{y + h + gap}" width="{x1 - x0}" height="{h}" fill="{BLUE}"/>'

def flash(x, y, w, h, l1="New Classics", l2="to Live In", off=.335, k=.115):
    """The corner flash: a red triangle in the top left, two lines of slogan along its long side."""
    import math
    a = -math.degrees(math.atan2(h, w)); s = w * k
    cx, cy = x + w * off, y + h * off
    return (f'<path fill="{RED}" d="M{x} {y}h{w}L{x} {y + h}z"/><g transform="translate({cx:.1f} {cy:.1f}) rotate({a:.2f})">'
            + text(l1, 0, -s * .12, s, "Slogan", "#fff", "m", 0, 1, .2) + text(l2, 0, s * .88, s, "Slogan", "#fff", "m", 0, 1, .2) + "</g>")

STICK = {"x-small": "#FF2BF1", "small": "#0AF53C", "medium": "#FFE600", "large": "#FF7A00", "x-large": "#19D3FF"}
def sticker(label, kind="size", fill=None, w=108):
    """A price-gun sticker: 108 x 62, notched top and bottom. Centred on 0."""
    k = w / 108; n = 5
    d = f"M-54-31H{-n}A{n} {n} 0 0 0 {n}-31H54V31H{n}A{n} {n} 0 0 0 {-n} 31H-54z"
    inner = (text("SIZE", -47, 3.4, 7.6, "Bold", BLUE, "s") + text(label.upper(), 48, 5, 14, "Bold", BLUE, "e", .02, 1, 0, 62 if len(label) > 5 else 52)) if kind == "size" else (
        f'<path d="M-50-20.5H50M-50 20.5H50" stroke="{RED}" stroke-width="2.4"/>' + text(label.upper(), 0, 5.4, 15, "Bold", BLUE, "m", .05))
    return f'<g transform="scale({k:.4f})"><path fill="{fill or STICK.get(label, "#E9E9E7")}" d="{d}"/>{inner}</g>'

FACTS = ["pre-shrunk", "comfort", "fit", "quality", "durability"]
def facts(x, y, w, head=True, size=15, step=44, count=3):
    o = ""
    if head:
        o += text("BODYWEAR FACTS", x, y, size, "Bold", BLUE, "s") + text("serving size: 1", x, y + size * 1.5, size, "Medium", BLUE, "s")
        o += text(f"{count} serving{'s' if count > 1 else ''} per package", x, y + size * 3, size, "Medium", BLUE, "s"); y += size * 3 + step * .92
    for i, f in enumerate(FACTS):
        o += text(f, x, y + i * step, size, "Medium", BLUE, "s") + text("100%", x + w, y + i * step, size, "Medium", BLUE, "e")
        o += f'<rect x="{x}" y="{y + i * step + size * 1.25:.1f}" width="{w}" height="1.2" fill="{BLUE}"/>'
    return o

SPLIT = {"short sleeve crewnecks": ("SHORT SLEEVE", "CREWNECKS"), "long sleeve crewnecks": ("LONG SLEEVE", "CREWNECKS"), "classic racer tanks": ("CLASSIC RACER", "TANKS"),
         "classic tanks": ("CLASSIC", "TANKS"), "v-neck bralettes": ("V-NECK", "BRALETTES"), "triangle bralettes": ("TRIANGLE", "BRALETTES"),
         "briefs": ("CLASSIC", "BRIEFS"), "thongs": ("CLASSIC", "THONGS"), "boxer briefs": ("CLASSIC", "BOXER BRIEFS")}
B1 = ("bodywear is made from HI-FIBER micro ribbed", "cotton and packed with DAILY VAL-U.")
B2 = ("bodywear is pre-shrunk with a universal fit to", "keep them looking good wear after wear.")
WARN = ["WARNING: to avoid danger of", "suffocation keep this bag away from", "babies and children. Do not use in", "cribs, beds, carriages, or play pens.", "This bag is not a toy.", "",
        "AVERTISSEMENT : garder ce sac hors", "de portée des bébés et des enfants", "pour éviter tout risque d’étouffement.", "Ne pas utiliser dans des berceaux,", "lits de bébés, poussettes et parcs.", "Ce sac n’est pas un jouet."]
def lines(ls, x, y, size, lead=1.32, anchor="m", w="Medium", fill=BLUE):
    return "".join(text(t, x, y + i * size * lead, size, w, fill, anchor) for i, t in enumerate(ls) if t)

def title(g, cx, y, width):
    """MICRO RIBBED over the name on two lines; the longer line fills the width. Returns art and the last baseline."""
    l1, l2 = SPLIT[g]
    ref = max((l1, l2), key=lambda s: _run(s, "Bold", 100, .01)[2])
    _, lo, hi = _run(ref, "Bold", 100, .01); s = min(100 * width / (hi - lo), width * .172)
    y1 = y + s * .43 + s * 1.02
    return (text("MICRO RIBBED", cx, y, s * .43, "Bold", BLUE, "m", .01) + text(l1, cx, y1, s, "Bold", BLUE, "m", .01) + text(l2, cx, y1 + s * 1.16, s, "Bold", BLUE, "m", .01)), y1 + s * 1.16

def barcode(x, y, w, h, seed=7):
    o, n = [], 0; k = w / 95
    while n < 95:
        seed = (seed * 1103515245 + 12345) & 0x7fffffff; b = 1 + (seed >> 9) % 3; g = 1 + (seed >> 14) % 3
        o.append(f'<rect x="{x + n * k:.2f}" y="{y}" width="{min(b, 95 - n) * k:.2f}" height="{h}" fill="{BLUE}"/>'); n += b + g
    return "".join(o)

# ---------- fronts (x, y from the panel's top left) ----------
def front_carton(g, w=375, h=775):
    t, y = title(g, w / 2, 88, w * .66)
    return (t + garment(g, w / 2, 348, w * .56, 200) + text("3 SERVINGS PER PACKAGE", w / 2, 502, 11.5, "Bold", RED) + lines(B1, w / 2, 526, 9.6) + lines(B2, w / 2, 560, 9.6)
            + lockup(w / 2, 690, 190))
def front_brick(g, w=545, h=650):
    t, y = title(g, w / 2 + 12, 74, w * .62)
    return (flash(0, 0, 160, 160) + t + garment(g, w / 2, 326, 240, 176, 1.6) + text("3 SERVINGS PER PACKAGE", w / 2, 460, 13, "Bold", RED) + lines(B2, w / 2, 484, 11)
            + lockup(w / 2, 577, 200))
def front_box(g, w=825, h=975):
    t, y = title(g, w / 2 + 8, 104, w * .52)
    return (flash(0, 0, 190, 190) + t + garment(g, w / 2, 496, 350, 330, 2) + text("3 SERVINGS PER PACKAGE", w / 2, 716, 14, "Bold", RED) + lines(B2, w / 2, 741, 12.4) + lockup(w / 2, 872, 258))
def front_pouch(w=800, h=950):
    return (rules(0, w, 62, 3, 9) + flash(0, 128, 262, 246, off=.4, k=.088) + lockup(w / 2, 470, 420) + text("1 SERVING PER PACKAGE", w / 2, 776, 12.5, "Bold", RED) + lines(B2, w / 2, 800, 11.5))
def back_pouch(w=800, h=950):
    return (rules(0, w, 62, 3, 9) + lines(WARN, 60, 190, 12.6, 1.4, "s") + facts(452, 190, 278, True, 14, 42, 1)
            + f'<rect x="70" y="600" width="330" height="240" rx="10" fill="#cfd3d4"/>' + barcode(520, 730, 210, 90) + lockup(625, 640, 210))

svg = lambda w, h, body, bg="#fff": f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"><rect width="{w}" height="{h}" fill="{bg}"/>{body}</svg>'
at = lambda x, y, s, r=0: f'<g transform="translate({x} {y}) rotate({r})">{s}</g>'
def crop(w, h, s, i):
    return f'<svg x="0" y="0" width="{w}" height="{h}" viewBox="0 0 {w} {h}" overflow="hidden">{s}</svg>'

def side_facts(w, h, ry):
    return facts(w * .1, h * .13, w * .8, True, w * .043, w * .125) + text("100% COTTON", w / 2, h * .64, w * .06, "Bold")
def side_warn(w, h):
    return lines(WARN, w / 2, h * .13, w * .036, 1.34) + barcode(w * .22, h * .56, w * .56, h * .09)

def wrap(front, w, d, h, ry, left="", right=""):
    """Four panels as one strip: front, right side, back, left side; the double line runs round without a break."""
    W = 2 * (w + d)
    return svg(W, h, front + at(w, 0, right or side_facts(d, h, ry)) + at(w + d, 0, front) + at(2 * w + d, 0, left or side_warn(d, h)) + rules(0, W, ry))

# ---------- routes explored before the final ----------
def classic(w, h):   # the first round: name, drawing, claim
    k = w / 375; c = w / 2
    s = 300 * k * .92
    return (lockup(c, h * .10, 175 * k) + text("CLASSIC", c, h * .285, 60, "Medium", BLUE, "m", .03, 1, 0, s) + text("BRIEFS", c, h * .385, 60, "Medium", BLUE, "m", .03, 1, 0, s * .78)
            + garment("briefs", c * .5, h * .565, 122 * k, None, 1.2 * k) + text("100% ORGANIC COTTON", c * 1.42, h * .515, 10.5 * k) + text("AMERICA’S FAVORITE UNDERWEAR", c * 1.42, h * .54, 10.5 * k, "Medium", BLUE, "m", 0, 1, 0, 172 * k)
            + lines(["these quality briefs made of", "preshrunk 100% cotton fabric;", "designed for better fit,", "comfort and durability"], c * 1.42, h * .578, 9.2 * k)
            + "".join(f'<rect x="{x * k}" y="{h * .745 + j * 4.6 * k}" width="{100 * k}" height="{1.8 * k}" fill="{q}"/>' for x in (24, 251) for j, q in enumerate((RED, BLUE)))
            + text("100% COTTON", c, h * .745 + 6.6 * k, 10.5 * k, "Bold", BLUE, "m", .06) + lines(["snug elastic leg opening for all day comfort, wear after wear.", "comfortable 50% recycled, 50% organic cotton"], c, h * .84, 7.6 * k))

def fresh(r=44):
    return f'<circle r="{r}" fill="{BLUE}"/>' + text("100%", 0, -r * .06, r * .46, "Slogan", "#fff", "m", 0, 1, .2) + text("Fresh!", 0, r * .42, r * .52, "Slogan", "#fff", "m", 0, 1, .2)
def bands(W, h, tilt, y1, y2, t):   # two red bands at a tilt, running round the pack
    f = lambda y: f'<path fill="{RED}" d="M0 {y}L{W} {y - W * tilt}v{t}L0 {y + t}z"/>'
    return f(y1) + f(y2)
def stripe(w, h, tilt=.27):
    import math
    a = -math.degrees(math.atan(tilt)); k = w / 375; m = h * .52
    return (bands(w, h, tilt, h * .37, h * .68, h * .15) + at(w / 2, m, lockup(0, -23 * k, 230 * k, BLUE, RED), a) + at(w * .62, h * .26, fresh(38 * k), -8)
            + at(w * .6, h * .785, text("100% COTTON", 0, 0, 13 * k, "Bold", RED) + text("pack of 3 classic fit briefs", 0, 16 * k, 11.5 * k, "Medium", RED) + text("WHITE - MEDIUM", 0, 32 * k, 12.5 * k, "Bold", RED), a))
def foil(w, h):
    k = w / 375
    pill = lambda x, s, ww: f'<rect x="{x - ww / 2}" y="-9" width="{ww}" height="18" rx="2" fill="none" stroke="{RED}" stroke-width="1.6"/>' + text(s, x, 4.2, 10.5, "Bold", RED)
    return (lockup(w / 2, h * .42, 238 * k, BLUE, RED) + text("100% cotton", w / 2, h * .7, 12.5 * k, "Medium", RED) + text("VAL-U PACK BASIC BRIEFS SET", w / 2, h * .725, 11.5 * k, "Medium", RED)
            + f'<g transform="translate({w / 2} {h * .77}) scale({k})"><circle cx="-62" r="10" fill="none" stroke="{RED}" stroke-width="1.6"/>' + text("3", -62, 4, 11, "Bold", RED) + pill(-12, "WHITE", 54) + pill(48, "M", 24) + "</g>")

# ---------- tags and labels ----------
def tag_front(w=200, h=360):
    return svg(w, h, flash(0, 0, 96, 88) + lockup(w / 2, 168, 150) + rules(0, w, 292, 2, 3) + text("MICRO RIBBED", w / 2, 324, 10.5, "Bold") + f'<circle cx="{w / 2}" cy="24" r="7" fill="#bbb"/>')
def tag_back(w=200, h=360):
    return svg(w, h, f'<circle cx="{w / 2}" cy="24" r="7" fill="#bbb"/>' + facts(20, 72, 160, True, 9.4, 27, 1) + rules(0, w, 292, 2, 3) + barcode(50, 306, 100, 34))
def tag_a(w=200, h=360):
    return svg(w, h, text("a", w / 2, 222, 100, "Bold", "#fff", "m", 0, .88, 0, 124) + bodywear(w / 2, 262, 124, "#fff") + f'<circle cx="{w / 2}" cy="24" r="7" fill="#8f140d"/>', RED)
def label_main(w=240, h=90):
    return svg(w, h, lockup(w / 2, 26, 186))
def label_size(w=70, h=56, s="M"):
    return svg(w, h, text(s, w / 2, 36, 26, "Bold"))
def band(w=2400, h=150, a=RED, b=BLUE, bg="#fff", word="lockup"):
    """The waistband: 1.5 in elastic, the double line along its top edge, the logo woven in and repeating."""
    o = rules(0, w, 12, 5, 5)
    for i in range(int(w / 480)):
        cx = 240 + i * 480
        o += (lockup(cx, 52, 300, a, b) if word == "lockup" else bodywear(cx, 108, 250, a))
    return svg(w, h, o, bg)

def textures():
    T = {}
    for g in ("briefs", "thongs", "boxer briefs"):
        T[f"carton-{g}"] = wrap(front_carton(g), 375, 375, 775, 636)
    for g in ("v-neck bralettes", "triangle bralettes"):
        T[f"brick-{g}"] = wrap(front_brick(g), 545, 270, 650, 540, at(0, 85, side_facts(270, 540, 0)), at(0, 85, side_warn(270, 540)))
    for g in ("short sleeve crewnecks", "long sleeve crewnecks", "classic racer tanks", "classic tanks"):
        T[f"box-{g}"] = wrap(front_box(g), 825, 269, 975, 818)
    T["roof-flash"] = svg(375, 293, flash(0, 0, 178, 170))
    T["roof-slogan"] = svg(375, 293, text("Treat Your", 187, 118, 34, "Slogan", RED, "m", 0, 1, .2) + text("Body Right!", 187, 152, 34, "Slogan", RED, "m", 0, 1, .2) + text("shake well before opening", 187, 222, 13))
    T["pouch-front"], T["pouch-back"] = svg(800, 950, front_pouch()), svg(800, 950, back_pouch())
    # routes: bag 8.25 x 12.5, carton, box
    T["r-classic-bag"], T["r-classic-carton"], T["r-classic-box"] = svg(825, 1250, f'<g transform="translate(107 90) scale(.74 .86)">{classic(825, 1250)}</g>'), wrap2(classic(375, 775), 375, 375, 775), wrap2(classic(825, 975), 825, 269, 975)
    T["r-stripe-bag"] = svg(825, 1250, stripe(825, 1250))
    T["r-stripe-carton"], T["r-stripe-box"] = stripewrap(375, 375, 775), stripewrap(825, 269, 975)
    T["r-stripe-pouch"] = svg(800, 950, stripe(800, 950) + f'<rect width="800" height="122" fill="#fff"/>' + rules(0, 800, 62, 3, 9))
    T["r-foil-bag"] = svg(825, 1250, foil(825, 1250))
    T["r-foil-carton"], T["r-foil-box"] = wrap2(foil(375, 775), 375, 375, 775), wrap2(foil(825, 975), 825, 269, 975)
    T["r-clear-pouch"] = svg(800, 950, rules(0, 800, 62, 3, 9) + lockup(400, 190, 420) + text("100% cotton val-u pack basic briefs set", 400, 690, 14, "Medium", RED) + text("SET OF 3 - WHITE - MEDIUM", 400, 712, 13, "Bold", RED) + rules(0, 800, 740, 3, 4))
    T["tag-front"], T["tag-back"], T["tag-a"], T["label-main"] = tag_front(), tag_back(), tag_a(), label_main()
    for s in ("XS", "S", "M", "L", "XL"): T["label-" + s] = label_size(s=s)
    T["band-white"] = band()
    for s in ("x-small", "small", "medium"): T["st-" + s] = svg(108, 62, at(54, 31, sticker(s)), "none")
    for s in ("white", "black"): T["st-" + s] = svg(108, 62, at(54, 31, sticker(s, "color")), "none")
    T["wall"] = svg(2400, 1600, "".join(at(300 + i * 600 + (j % 2) * 300, 133 + j * 266, lockup(0, -25, 260), -52) for i in range(-1, 5) for j in range(-1, 7)), "#fff")
    T["band-black"] = band(a="#fff", b="#fff", bg="#0d0d0d")
    return T
def wrap2(front, w, d, h): return svg(2 * (w + d), h, front + at(w + d, 0, front))
def stripewrap(w, d, h):
    W = 2 * (w + d); f = lambda y, t=h * .15: "".join(f'<path fill="{RED}" d="M{x} {a}L{x + ww} {b}v{t}L{x} {a + t}z"/>' for x, ww, a, b in ((0, w, y, y - w * .12), (w, d, y - w * .12, y - w * .12 + d * .12), (w + d, w, y, y - w * .12), (2 * w + d, d, y - w * .12, y - w * .12 + d * .12)))
    k = w / 375
    return svg(W, h, f(h * .30) + f(h * .63) + at(w / 2, h * .54 - w * .06, lockup(0, -23 * k, 230 * k, BLUE, RED), -6.8) + at(w * .72, h * .2, fresh(36 * k), -8) + rules(0, W, 14, 2.4, 4)
               + at(w * .42, h * .88, text("100% COTTON", 0, 0, 13 * k, "Bold", RED) + text("pack of 3 classic fit briefs", 0, 16 * k, 11.5 * k, "Medium", RED) + text("WHITE - MEDIUM", 0, 32 * k, 12.5 * k, "Bold", RED), -6.8))

def pack(kind, art, w, h):
    """A pack seen square on, on one 900 x 1100 stage so every pack keeps its size next to the others."""
    x, y, o = 450 - w / 2, 1080 - h, ""
    if kind == "carton":
        r = y - 220
        o = (f'<path fill="#f1f1ef" d="M{x + 4} {r - 52}h{w - 8}v52h{8 - w}z"/><path fill="#fafaf9" d="M{x + 4} {r}h{w - 8}L{x + w} {y}H{x}z"/>'
             f'<g transform="translate({x + 4} {r}) scale(.9787 .751)">{flash(0, 0, 178, 170)}</g><path stroke="#dcdcda" d="M{x + 4} {r}h{w - 8}M{x} {y}h{w}"/>')
    return o + f'<g transform="translate({x} {y})"><rect width="{w}" height="{h}" fill="#fff"/>{art}</g>'
RULE = {"carton": 636, "brick": 540, "box": 818}

def net():
    """The carton flat: four 3 3/4 in sides, glue flap, roof with its gable folds, sealed edge and base flaps. Cuts solid, folds dashed."""
    x0, y0, w, h, rf, sl, b = 60, 420, 375, 775, 293, 50, 190
    X = [x0 + i * w for i in range(5)]; t = y0 - rf - sl
    cut = f'M{x0} {t}H{X[4]}V{y0 + h}' + "".join(f'l{-10 if i % 2 else -4} {b - (0 if i % 2 else 40)}H{X[3 - i] + (10 if i % 2 else 4)}L{X[3 - i]} {y0 + h}' for i in range(4)) + f'V{t}zM{X[4]} {y0 - rf + 20}l46 24V{y0 + h - 24}l-46 24'
    fold = f'M{x0} {y0}H{X[4]}M{x0} {y0 - rf}H{X[4]}M{x0} {y0 + h}H{X[4]}' + "".join(f'M{x} {t}V{y0 + h}' for x in X[1:4]) + "".join(f'M{X[i]} {y0}L{X[i] + w / 2} {y0 - rf}L{X[i + 1]} {y0}' for i in (1, 3)) + f'M{X[4]} {y0}V{y0 + h}'
    front = front_carton("briefs")
    art = at(X[0], y0, front) + at(X[1], y0, side_facts(375, 775, 636)) + at(X[2], y0, front) + at(X[3], y0, side_warn(375, 775)) + at(X[0], y0 - rf, flash(0, 0, 178, 170)) + at(X[2], y0 - rf, flash(0, 0, 178, 170)) + at(0, y0, rules(x0, X[4], 636))
    def dim(xa, ya, xb, yb, s):
        v = xa == xb; m = f'M{xa - 8} {ya}h16M{xb - 8} {yb}h16' if v else f'M{xa} {ya - 8}v16M{xb} {yb - 8}v16'
        lab = at(xa + 34, (ya + yb) / 2, text(s, 0, 0, 25, "Medium", "#000"), 90) if v else text(s, (xa + xb) / 2, ya + 38, 25, "Medium", "#000")
        return f'<path stroke="#000" stroke-width="1.6" d="M{xa} {ya}L{xb} {yb}{m}"/>' + lab
    R = X[4] + 78
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1700 1490" fill="none"><path fill="#fff" d="{cut}"/>{art}<path stroke="#000" stroke-width="1.8" d="{cut}"/><path stroke="#000" stroke-width="1.4" stroke-dasharray="9 8" d="{fold}"/>'
            + dim(X[0], 1425, X[1], 1425, "3 3/4 in") + dim(R, y0, R, y0 + h, "7 3/4 in") + dim(R, t, R, y0 - rf, "1/2 in") + "</svg>")

def facade():
    """The Beijing façade head on, traced from the photograph at 1800 px wide. Windows are left open for the gradient."""
    ln = lambda d, w=1.6: f'<path fill="none" stroke="#fff" stroke-width="{w}" d="{d}"/>'
    box = lambda x, w: f'<path fill="#000" d="M{x} 848h{w}v146h{-w}z"/>'
    tubes = "".join(f'<rect x="84" y="{546 + i * 13.1:.1f}" width="1638" height="9.6" rx="4.8" fill="#000" stroke="#fff" stroke-width="1.3"/>' for i in range(23))
    glass = "".join(ln(f"M{x} 853V987", 3) for x in (272, 324, 378, 431, 572, 633, 842, 963, 1174, 1235, 1378, 1431, 1484, 1537))
    ends = "".join(ln(f"M{x} 853V987") for x in (92, 168, 218, 246, 902, 1562, 1590, 1641, 1716))
    return (box(50, 222) + box(842, 121) + box(1537, 215) + tubes + f'<g stroke="#000" stroke-width="9" stroke-linejoin="round" paint-order="stroke">{wordmark(903, 720, 950, "#fff")}</g>'
            + glass + ends + ln("M92 853H1716M92 987H1716") + ln("M50 1013H1750", 2.4))

def assets(d):
    os.makedirs(d, exist_ok=True)
    import re
    def put(n, vb, body):
        body = re.sub(r"\d+\.\d\d+", lambda m: f"{float(m.group()):.{1 if float(m.group()) > 20 else 2}f}", body)
        open(os.path.join(d, n + ".svg"), "w").write(body if body.startswith("<svg") else f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}">{body}</svg>')
    for n, a, b in (("", RED, BLUE), ("-white", "#fff", "#fff")):
        put("lockup" + n, "0 0 1000 198", lockup(500, 0, 1000, a, b)); put("amark" + n, "0 0 1000 1166", amark(500, 0, 1000, a, b))
        put("bodywear" + n, "0 0 1000 135", bodywear(500, 104, 1000, a))
    for n, c in (("white", "#fff"), ("black", "#000")): put("wordmark-" + n, "0 0 1000 98", wordmark(500, 74, 1000, c))
    put("facade", "50 520 1700 500", facade())
    put("wall", "0 0 1200 800", f'<defs><g id="l">{lockup(0, -25, 260)}</g></defs><path fill="#fff" d="M0 0h1200v800H0z"/>' + "".join(f'<use href="#l" transform="translate({i * 300} {60 + j * 226 + (i % 2) * 113}) rotate(-52)"/>' for i in range(5) for j in range(-1, 4)))
    for g in SPLIT:
        k = "brick" if "bralette" in g else "box" if ("tank" in g or "crew" in g) else "carton"
        fn, w, h = {"brick": (front_brick, 545, 650), "box": (front_box, 825, 975), "carton": (front_carton, 375, 775)}[k]
        put("pack-" + g.replace(" ", "-"), "0 0 900 1100", pack(k, fn(g) + rules(0, w, RULE[k]), w, h))
    put("pack-pouch", "0 0 900 1100", pack("pouch", front_pouch(), 800, 950))
    for s, q in (("x-small", "size"), ("small", "size"), ("white", "c"), ("black", "c")): put("st-" + s, "-54 -31 108 62", sticker(s, q))
    put("facts", "0 0 292 262", facts(0, 14, 292, True, 13, 40)); put("flash", "0 0 212 212", flash(0, 0, 212, 212))
    for n, f in (("tag-front", tag_front), ("tag-a", tag_a), ("tag-back", tag_back)):
        put(n, "0 0 200 360", re.sub(r'(<circle cx="[\d.]+" cy="24" r="7") fill="[^"]+"/>', r'\1 fill="#fff" stroke="#000" stroke-opacity=".16" stroke-width=".7"/>', re.sub(r"^<svg[^>]*>|</svg>$", "", f())))
    put("net", "", net())
    for i, t in enumerate(("New Classics to Live In", "All Day Every Day!", "Treat Your Body Right!")):
        _, lo, hi = _run(t, "Slogan", 100, 0, 1, .2); put(f"slogan-{i + 1}", f"0 0 {hi - lo:.0f} 104", text(t, 0, 78, 100, "Slogan", RED, "s", 0, 1, .2))

if __name__ == "__main__":
    if "--tex" in sys.argv:
        d = sys.argv[sys.argv.index("--tex") + 1]; os.makedirs(d, exist_ok=True)
        for k, v in textures().items(): open(os.path.join(d, k.replace(" ", "-") + ".svg"), "w").write(v)
        print("textures", len(os.listdir(d)))
    else: assets(os.path.join(HERE, "assets/alexander-wang/guide"))
