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
        elif w == "Round": f = next(x for x in TTCollection(HN).fonts if str(x["name"].getDebugName(4)) == "Helvetica Neue Bold")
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
# Each drawing is one half, mirrored. Outlines are curves; bindings, bands and hems are true parallels of them, and every
# inner line is trimmed where it meets its neighbour, so nothing overshoots or floats.
import math
def _cv(*p, n=64):
    """Points along joined cubics: start, then (c1, c2, end) for each, or a single point for a straight."""
    o = [p[0]]
    for q in p[1:]:
        a = o[-1]
        if len(q) == 2: o += [(a[0] + (q[0] - a[0]) * t / 8, a[1] + (q[1] - a[1]) * t / 8) for t in range(1, 9)]
        else:
            b, c, d = q
            for i in range(1, n + 1):
                t = i / n; u = 1 - t; o.append(tuple(u**3 * a[k] + 3 * u * u * t * b[k] + 3 * u * t * t * c[k] + t**3 * d[k] for k in (0, 1)))
    return o
def _par(l, d, ext=14):
    """The parallel d to the right of the direction of travel, run on at both ends so it can be trimmed."""
    o = []
    for i, (x, y) in enumerate(l):
        a, b = l[max(0, i - 1)], l[min(len(l) - 1, i + 1)]; tx, ty = b[0] - a[0], b[1] - a[1]; m = math.hypot(tx, ty); o.append((x - ty / m * d, y + tx / m * d))
    def on(a, b): m = math.hypot(a[0] - b[0], a[1] - b[1]); return (a[0] + (a[0] - b[0]) / m * ext, a[1] + (a[1] - b[1]) / m * ext)
    return [on(o[0], o[1])] + o + [on(o[-1], o[-2])]
def _hit(l, c):
    r = []
    for i in range(len(l) - 1):
        (x1, y1), (x2, y2) = l[i], l[i + 1]
        for k in range(len(c) - 1):
            (x3, y3), (x4, y4) = c[k], c[k + 1]; q = (x2 - x1) * (y4 - y3) - (y2 - y1) * (x4 - x3)
            if abs(q) < 1e-9: continue
            t = ((x3 - x1) * (y4 - y3) - (y3 - y1) * (x4 - x3)) / q; u = ((x3 - x1) * (y2 - y1) - (y3 - y1) * (x2 - x1)) / q
            if -1e-6 <= t <= 1 + 1e-6 and -1e-6 <= u <= 1 + 1e-6: r.append((i, (x1 + t * (x2 - x1), y1 + t * (y2 - y1))))
    return r
def _cut(l, a=None, b=None):
    """Start the line where it meets a, end it where it meets b."""
    if a:
        i, q = _hit(l, a)[0]; l = [q] + l[i + 1:]
    if b:
        i, q = _hit(l, b)[-1]; l = l[:i + 1] + [q]
    return l
def _d(*ls):
    """Smooth outline through the points, thinned to what the curve needs."""
    o = ""
    for l in ls:
        l = [q for i, q in enumerate(l) if not i or math.dist(q, l[i - 1]) > 1e-3]
        if len(l) > 24:
            k = max(1, len(l) // 18); l = [l[0]] + l[k:-k:k] + [l[-1]]
        if len(l) < 4: o += "M" + "L".join(f"{x:.3f} {y:.3f}" for x, y in l); continue
        o += f"M{l[0][0]:.3f} {l[0][1]:.3f}"
        for i in range(len(l) - 1):
            a, b, c, e = l[max(0, i - 1)], l[i], l[i + 1], l[min(len(l) - 1, i + 2)]
            h = math.dist(b, c); f = h / max(math.dist(a, c), 1e-6) * .66; g = h / max(math.dist(b, e), 1e-6) * .66
            if i == 0: f = .33
            if i == len(l) - 2: g = .33
            o += f"C{b[0] + (c[0] - a[0]) * f / 2 * (1 if i else 2):.3f} {b[1] + (c[1] - a[1]) * f / 2 * (1 if i else 2):.3f} {c[0] - (e[0] - b[0]) * g / 2 * (1 if i < len(l) - 2 else 2):.3f} {c[1] - (e[1] - b[1]) * g / 2 * (1 if i < len(l) - 2 else 2):.3f} {c[0]:.3f} {c[1]:.3f}"
    return f'<path d="{o}"/>'
MID = [(0, -300), (0, 300)]
def _bottoms(side_y, leg, foot, bind, gusset):
    waist = _cv((93, -3), ((62, 6), (30, 9), (0, 9))); side = _cv((93, -3), side_y); leg = _cv(side_y, *leg); foot = _cv(leg[-1], foot)
    band = [_cut(_par(waist, -d), side, MID) for d in (17, 22)]; inner = _cut(_par(leg, bind), side, foot)
    g = _cut(_cv((40, gusset - 4), ((26, gusset - 1), (12, gusset), (0, gusset))), inner)
    return _d(waist, side, leg, foot, *band, inner, g)
def _boxer():
    waist = _cv((76, 0), ((50, 4), (25, 5), (0, 5))); side = _cv((76, 0), (78, 24), ((82, 58), (88, 96), (92, 128))); hem = _cv((92, 128), ((68, 135), (42, 138), (14, 138)))
    inseam = _cv((14, 138), ((9, 125), (4, 112), (0, 101))); band = [_cut(_par(waist, -d), side, MID) for d in (17, 22)]
    seam = _cv((22, 10), ((36, 48), (28, 82), (0, 101))); a = _cut(seam, band[1]); b = _cut(_par(seam, 4.5), band[1], MID)
    half = _d(waist, side, hem, inseam, *band, _cut(_par(hem, 8), side, inseam), a)
    fly = _d([(-x, y) for x, y in b], [(0, 27), (0, 44)], _cut(_cv((40, 34), ((22, 46), (6, 62), (-1, 84))), a))   # the fly opens on one side only
    return half, fly
def _band(top, low, w):   # under the bust: elastic with a stitched edge
    side = _cv(top, low); hem = _cv(low, ((w, low[1] + 5), (28, low[1] + 6), (0, low[1] + 6)))
    return side, hem, _cut(_par(hem, 18), side, MID), _cut(_par(hem, 13), side, MID)
def _vneck():
    side, hem, up, st = _band((90, -4), (88, 27), 58); top = _cv((34, -104), (54, -104))
    neck = _cv((34, -104), ((33, -62), (22, -26), (0, -2))); arm = _cv((54, -104), ((56, -58), (63, -24), (90, -4)))
    n2 = _cut(_par(neck, -5), top, MID); a2 = _cut(_par(arm, 5), top, side)
    return _d(top, neck, arm, side, hem, up, st, n2, a2, _cut(_cv((36, -24), ((40, -12), (42, 2), (42, 24))), None, up))
def _triangle():
    side, hem, up, st = _band((88, 6), (86, 31), 58); top = _cv((43, -108), (47.5, -108))
    neck = _cv((43, -108), (43, -54), ((36, -30), (20, -8), (0, 5))); arm = _cv((47.5, -108), (47.5, -54), ((54, -30), (66, -8), (88, 6)))
    n, a = _cv((43, -54), ((36, -30), (20, -8), (0, 5))), _cv((47.5, -54), ((54, -30), (66, -8), (88, 6)))
    n2, a2 = _par(n, -4.5), _par(a, 4.5); n2, a2 = _cut(n2, a2, MID), _cut(a2, n2, side)
    return _d(top, neck, arm, side, hem, up, st, n2, a2, _cut(_cv(n2[0], (n2[0][0], 60)), None, up))
def _tee(long):
    sh, ua = (69, -83), (66, -31); neck = _cv((37, -94), ((31, -71), (17, -60), (0, -60))); top = _cv((26, -98.4), (37, -94)); rib = _cut(_par(neck, 8), _cv((20, -100.8), (37, -94)), MID)
    back = _cv(rib[0], ((20, -93.5), (10, -92), (0, -92))); back2 = _cut(_par(back, -6), rib, MID)
    hem = _cv((66, 100), ((44, 103), (22, 104), (0, 104))); side = _cv(ua, ((64, 8), (65, 58), (66, 100)))
    if long: out, inn = _cv(sh, ((87, -74), (97, -46), (104, -6)), (122, 109)), _cv((104, 112), (86, 26), ((82, 6), (76, -12), ua))
    else: out, inn = _cv(sh, ((89, -74), (101, -48), (111, -19))), _cv((81, -5), ua)
    end = _cv(out[-1], inn[0])
    return _d(neck, rib, [rib[0], (37, -94)], back, back2, _cv((37, -94), sh), _cv(sh, ((61, -68), (60, -48), ua)), side, hem, _cut(_par(hem, 7), side, MID)) + _d(out, end, inn, _cut(_par(end, 10 if long else 7), out, inn))
def _tank(racer):
    x0, x1 = (24, 38) if racer else (28, 46); top = _cv((x0, -104), (x1, -104)); hem = _cv((68, 100), ((46, 103), (22, 104), (0, 104)))
    arm = _cv((x1, -104), ((36, -66), (40, -38), (64, -22))) if racer else _cv((x1, -104), ((46, -62), (50, -36), (66, -22)))
    side = _cv(arm[-1], ((arm[-1][0], 20), (67, 62), (68, 100)))
    neck = _cv((x0, -104), ((24, -66), (14, -48), (0, -48))) if racer else _cv((x0, -104), ((28, -58), (17, -38), (0, -38)))
    back = _cv((x0, -104), ((x0 - 5, -88), (12, -80), (0, -80))) if racer else _cv((x0, -104), ((x0 - 5, -92), (13, -86), (0, -86)))
    return _d(top, arm, side, hem, neck, back, _cut(_par(back, -5.5), neck, MID), _cut(_par(neck, -5.5), top, MID), _cut(_par(arm, 5.5), top, side), _cut(_par(hem, 7), side, MID)) + (_d(_cut(_cv((16, -96), ((14, -84), (11, -66), (7, -36))), back, neck)) if racer else "")
GARMENTS = {   # name: (drawing, half width, top, bottom)
    "briefs": (_mir(_bottoms((87.5, 40), [((56, 46), (29, 68), (17.5, 108))], ((11, 110.5), (5, 111.5), (0, 111.5)), 6, 92)), 93, -3, 111.5),
    "thongs": (_mir(_bottoms((89.5, 31), [((48, 36), (18, 58), (9, 122))], ((6, 123.2), (3, 123.6), (0, 123.6)), 4.5, 101)), 93, -3, 123.6),
    "boxer briefs": (_mir(*_boxer()), 92, 0, 138),
    "v-neck bralettes": (_mir(_vneck()), 90, -104, 33),
    "triangle bralettes": (_mir(_triangle()), 88, -108, 37),
    "short sleeve crewnecks": (_mir(_tee(False)), 111, -98, 104),
    "long sleeve crewnecks": (_mir(_tee(True)), 122, -98, 112),
    "classic racer tanks": (_mir(_tank(True)), 68, -104, 104),
    "classic tanks": (_mir(_tank(False)), 68, -104, 104),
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
        if not i: o += f'<rect x="{x}" y="{y - step + size * 1.25:.1f}" width="{w}" height="1.2" fill="{BLUE}"/>'   # the table opens on a line too
        b = y + i * step + size * .31   # the words sit close over their line
        o += text(f, x, b, size, "Medium", BLUE, "s") + text("100%", x + w, b, size, "Medium", BLUE, "e")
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

def arc(s, r, size, fill, under=False, track=.09):
    """A word set round a circle of radius r, centred at the top (or, under, at the bottom)."""
    import math
    f, gs, cm, upm = _font("Bold"); adv = [gs[cm[ord(c)]].width * size / upm + track * size for c in s]; tot = sum(adv) - track * size; x = -tot / 2; o = ""
    for c, a in zip(s, adv):
        if c != " ":
            m = x + (a - track * size) / 2; t = m / r
            o += at(r * math.sin(t), r * math.cos(t) * (1 if under else -1), text(c, 0, 0, size, "Bold", fill, "m") if not under else text(c, 0, 0, size, "Bold", fill, "m"), math.degrees(-t if under else t))
        x += a
    return o
# traced from the packaging presentation: the Fresh! lettering (about 0, circle radius 44) and the arrow with its letters (100 wide about 0)
FRESH = "M-8.00 6.79L-8.41 6.64L-8.86 6.57L-9.22 6.61L-9.67 6.76L-9.99 6.94L-10.30 7.20L-10.61 7.55L-11.02 8.13L-11.17 8.27L-11.34 8.36L-11.47 8.38L-11.61 8.35L-12.47 7.91L-12.87 7.81L-13.19 7.86L-14.31 8.23L-14.81 8.48L-15.57 9.08L-15.91 9.40L-16.16 9.76L-16.24 10.03L-16.22 10.30L-16.11 10.52L-15.72 10.99L-15.56 11.25L-15.45 11.56L-15.40 11.97L-15.39 13.41L-15.35 14.27L-15.36 18.91L-15.46 19.54L-15.83 20.53L-15.90 20.85L-15.88 21.03L-15.81 21.20L-15.68 21.34L-15.57 21.42L-15.39 21.47L-15.17 21.45L-13.59 20.84L-12.37 20.54L-10.89 19.99L-10.21 19.77L-9.97 19.62L-9.82 19.44L-9.77 19.23L-9.84 19.00L-10.04 18.76L-10.52 18.38L-10.70 18.18L-10.85 17.92L-10.93 17.60L-10.98 15.89L-10.98 13.55L-11.02 12.78L-11.01 11.65L-10.98 11.29L-10.89 10.93L-10.75 10.69L-10.56 10.57L-10.35 10.56L-10.17 10.64L-9.95 10.81L-9.32 11.50L-8.99 11.79L-8.68 11.97L-8.36 12.03L-8.00 11.95L-7.55 11.72L-7.20 11.46L-6.96 11.16L-6.70 10.62L-6.54 10.08L-6.53 9.58L-6.62 8.86L-6.86 8.14L-7.14 7.60L-7.55 7.11zM-18.28 6.42L-18.51 6.35L-18.73 6.33L-19.41 6.44L-20.76 6.79L-21.84 7.16L-22.79 7.37L-24.50 8.02L-25.63 8.28L-26.76 8.69L-27.51 9.05L-27.70 9.20L-27.81 9.36L-27.87 9.58L-27.84 9.81L-27.41 10.62L-27.21 11.20L-27.13 11.74L-27.08 12.69L-27.03 14.22L-26.98 18.91L-26.85 22.20L-26.88 22.52L-26.95 22.83L-27.07 23.15L-27.37 23.78L-27.44 24.05L-27.46 24.28L-27.38 24.57L-27.30 24.68L-27.15 24.78L-26.98 24.84L-26.76 24.85L-25.94 24.72L-24.68 24.31L-23.87 24.12L-22.83 23.81L-22.38 23.63L-21.84 23.35L-21.59 23.16L-21.41 22.92L-21.36 22.65L-21.43 22.43L-22.17 21.53L-22.31 21.26L-22.39 20.99L-22.46 20.44L-22.48 19.63L-22.56 18.55L-22.56 17.92L-22.53 17.61L-22.44 17.39L-22.27 17.20L-22.07 17.09L-21.84 17.08L-21.66 17.13L-21.49 17.24L-20.71 18.04L-20.49 18.22L-20.31 18.31L-20.08 18.36L-19.82 18.33L-19.60 18.22L-19.42 18.04L-19.29 17.83L-19.21 17.60L-19.10 16.84L-19.18 15.17L-19.20 13.32L-19.32 12.87L-19.44 12.66L-19.57 12.50L-19.73 12.38L-19.91 12.31L-20.08 12.29L-20.26 12.32L-20.57 12.50L-20.96 12.92L-21.21 13.28L-21.63 14.04L-21.86 14.34L-22.03 14.46L-22.16 14.51L-22.28 14.51L-22.43 14.44L-22.55 14.26L-22.60 14.00L-22.66 12.10L-22.74 10.75L-22.72 10.39L-22.64 10.17L-22.53 10.00L-22.38 9.86L-22.16 9.72L-21.26 9.36L-20.99 9.30L-20.76 9.30L-20.45 9.44L-20.18 9.72L-19.91 10.12L-19.53 10.93L-19.33 11.18L-19.13 11.36L-18.82 11.50L-18.46 11.54L-18.15 11.47L-17.80 11.25L-17.54 10.93L-17.45 10.71L-17.40 10.48L-17.40 7.96L-17.49 7.42L-17.65 7.01L-17.93 6.67zM1.83 3.75L1.24 3.65L0.65 3.63L0.16 3.68L-0.79 3.83L-1.42 3.99L-1.78 4.12L-2.86 4.75L-3.18 4.97L-3.43 5.21L-4.33 6.24L-4.86 7.28L-5.18 8.09L-5.29 8.45L-5.36 8.81L-5.43 10.12L-5.43 10.84L-5.37 11.92L-5.24 12.69L-4.60 14.45L-4.45 14.76L-4.28 15.03L-3.88 15.52L-3.36 16.01L-3.00 16.27L-2.59 16.45L-2.10 16.60L-1.65 16.70L-1.28 16.74L-0.83 16.74L-0.43 16.70L0.79 16.42L1.15 16.29L1.96 15.81L2.39 15.44L2.64 15.12L3.01 14.58L3.36 14.00L3.51 13.68L3.65 12.96L3.67 12.15L3.60 11.76L3.51 11.62L3.42 11.55L3.22 11.52L3.00 11.61L2.10 12.31L1.60 12.60L0.92 12.90L0.43 12.99L0.16 12.97L-0.07 12.91L-0.52 12.65L-0.96 12.19L-1.10 11.97L-1.18 11.74L-1.17 11.57L-1.12 11.44L-0.99 11.30L-0.83 11.19L-0.20 10.94L1.24 10.48L1.69 10.25L2.32 9.87L2.62 9.61L3.28 8.88L3.44 8.67L3.57 8.41L3.77 7.64L3.81 7.06L3.72 6.06L3.56 5.34L3.45 5.12L3.27 4.85L2.72 4.23L2.32 3.94zM-0.89 6.14L-0.77 6.18L-0.65 6.31L-0.57 6.47L-0.50 6.74L-0.46 7.24L-0.49 8.54L-0.57 8.95L-0.72 9.26L-0.93 9.49L-1.06 9.56L-1.18 9.58L-1.30 9.54L-1.39 9.46L-1.48 9.30L-1.53 9.13L-1.55 8.77L-1.49 7.96L-1.27 6.47L-1.19 6.31L-1.11 6.21L-1.00 6.15zM30.23 2.35L29.91 2.41L29.60 2.55L29.30 2.77L29.08 3.01L28.71 3.63L28.54 3.99L28.45 4.35L28.43 4.76L28.46 5.21L28.55 5.57L28.81 6.20L29.02 6.55L29.29 6.81L29.60 7.01L29.96 7.13L30.32 7.16L30.63 7.12L30.95 6.98L31.26 6.73L31.51 6.42L31.78 5.97L31.96 5.57L32.05 5.16L32.07 4.71L32.03 4.26L31.91 3.81L31.73 3.45L31.43 3.00L31.17 2.73L30.86 2.52L30.54 2.39zM12.74 0.83L12.37 0.69L12.01 0.59L10.89 0.50L9.62 0.60L8.68 0.78L8.23 0.90L6.88 1.49L6.47 1.76L5.65 2.55L4.97 3.63L4.78 4.08L4.69 4.49L4.67 5.43L4.69 5.93L4.79 6.38L4.97 6.83L5.15 7.15L5.50 7.64L5.72 7.89L5.97 8.09L6.47 8.40L6.92 8.63L7.51 8.87L8.59 9.10L9.04 9.28L9.40 9.48L9.76 9.74L10.09 10.08L10.26 10.35L10.35 10.66L10.34 10.89L10.26 11.11L10.16 11.29L9.97 11.50L9.76 11.69L9.49 11.85L9.26 11.94L9.04 11.97L8.83 11.89L8.66 11.73L8.57 11.56L8.31 10.89L7.92 10.27L7.59 9.97L7.06 9.65L6.60 9.50L6.15 9.51L5.70 9.65L5.12 9.98L4.93 10.15L4.80 10.31L4.69 10.53L4.61 10.80L4.59 11.47L4.71 12.24L4.85 12.60L5.09 12.91L5.61 13.38L6.11 13.70L6.60 13.87L7.42 13.94L9.08 13.88L9.58 13.76L11.65 12.99L11.97 12.83L12.74 12.34L13.32 11.83L13.78 11.29L14.29 10.35L14.48 9.90L14.59 9.44L14.63 8.99L14.60 8.45L14.50 7.96L14.35 7.51L14.16 7.19L13.84 6.79L13.32 6.33L12.87 6.02L12.60 5.87L12.15 5.72L10.89 5.41L9.44 4.90L9.09 4.74L8.83 4.57L8.63 4.34L8.49 4.08L8.40 3.76L8.38 3.54L8.41 3.31L8.61 2.91L8.79 2.71L8.95 2.58L9.13 2.50L9.31 2.48L9.47 2.54L9.65 2.70L10.02 3.45L10.28 3.80L10.66 4.13L11.07 4.36L11.52 4.48L12.01 4.48L12.42 4.35L12.96 4.04L13.40 3.67L13.69 3.27L13.80 2.86L13.81 2.28L13.73 1.87L13.50 1.47L13.14 1.09zM18.69 -7.03L18.19 -7.05L17.69 -6.98L17.15 -6.82L16.66 -6.60L15.80 -6.06L15.40 -5.74L15.02 -5.30L14.90 -5.07L14.84 -4.89L14.84 -4.67L14.89 -4.49L14.99 -4.31L15.46 -3.67L15.58 -3.36L15.62 -3.04L15.67 0.97L15.70 1.65L15.68 2.28L15.75 5.03L15.73 5.66L15.76 6.38L15.75 9.35L15.68 9.85L15.27 10.80L15.21 11.11L15.25 11.28L15.35 11.43L15.49 11.54L15.67 11.59L16.07 11.57L16.66 11.45L17.51 11.19L18.55 10.79L20.08 10.39L20.35 10.27L20.58 10.12L20.78 9.93L20.90 9.76L20.95 9.58L20.93 9.36L20.83 9.19L20.48 8.76L20.35 8.54L20.24 8.23L20.17 7.82L20.13 7.33L20.13 4.22L20.09 3.40L20.16 2.50L20.32 1.69L20.44 1.42L20.59 1.20L20.78 1.00L20.94 0.90L21.16 0.88L21.37 0.98L21.56 1.20L21.65 1.47L21.68 1.78L21.66 2.73L21.44 5.52L21.46 6.33L21.58 7.06L21.74 7.60L22.15 8.36L22.41 8.70L22.61 8.86L22.88 8.99L23.47 9.17L23.83 9.23L24.28 9.18L25.36 8.90L25.63 8.75L25.94 8.53L26.40 8.09L26.90 7.33L27.01 7.06L27.08 6.78L27.11 5.97L27.08 5.75L27.02 5.59L26.94 5.50L26.83 5.45L26.44 5.46L26.28 5.42L26.13 5.28L26.06 5.07L25.99 3.27L25.97 -0.11L25.89 -0.65L25.53 -1.96L25.39 -2.23L25.20 -2.50L24.86 -2.86L24.55 -3.14L24.28 -3.32L24.01 -3.44L23.74 -3.51L23.42 -3.53L23.06 -3.51L22.74 -3.43L22.43 -3.30L21.75 -2.87L21.39 -2.57L21.11 -2.28L20.54 -1.42L20.36 -1.33L20.22 -1.37L20.10 -1.52L20.05 -1.83L20.04 -4.89L20.01 -5.21L19.94 -5.52L19.73 -6.20L19.53 -6.54L19.35 -6.72L19.14 -6.87L18.91 -6.97zM30.32 -10.90L29.82 -10.85L29.37 -10.72L28.70 -10.37L28.31 -10.06L28.05 -9.67L27.73 -8.95L27.61 -8.50L27.56 -7.96L27.61 -7.33L27.98 -5.66L28.16 -4.22L28.54 -2.73L28.82 -1.83L29.08 0.02L29.16 0.43L29.31 0.88L29.46 1.13L29.73 1.35L30.00 1.41L30.26 1.35L30.51 1.13L30.67 0.83L30.80 0.38L31.30 -2.05L31.55 -4.31L31.91 -5.93L32.16 -7.28L32.21 -7.78L32.21 -8.63L32.17 -8.99L32.02 -9.49L31.80 -9.94L31.47 -10.39L31.13 -10.68L30.77 -10.84zM-19.41 -11.16L-19.72 -11.17L-20.04 -11.09L-20.44 -10.89L-21.12 -10.49L-21.75 -10.18L-22.96 -9.38L-23.14 -9.20L-23.24 -8.99L-23.24 -8.77L-23.13 -8.50L-22.96 -8.30L-22.45 -7.89L-22.22 -7.55L-22.13 -7.24L-22.08 -6.47L-22.07 -2.41L-22.02 -1.56L-22.03 -0.16L-22.08 0.20L-22.20 0.47L-22.36 0.70L-22.82 1.20L-22.98 1.51L-23.00 1.73L-22.93 1.94L-22.81 2.07L-22.61 2.15L-22.34 2.17L-22.07 2.11L-20.44 1.48L-19.36 1.23L-18.96 1.10L-17.88 0.65L-17.65 0.45L-17.53 0.25L-17.53 0.07L-17.59 -0.10L-17.76 -0.29L-18.18 -0.60L-18.37 -0.80L-18.52 -1.06L-18.61 -1.38L-18.68 -1.96L-18.73 -3.22L-18.73 -6.92L-18.87 -10.39L-18.93 -10.70L-19.04 -10.91L-19.20 -11.07zM-10.62 -13.50L-10.93 -13.57L-11.34 -13.59L-12.06 -13.58L-12.47 -13.52L-12.92 -13.38L-14.31 -12.74L-14.63 -12.55L-15.51 -11.78L-16.10 -11.02L-16.52 -10.17L-16.95 -8.95L-17.10 -8.23L-17.20 -6.78L-17.19 -5.30L-17.09 -3.94L-16.99 -3.45L-16.83 -3.00L-16.55 -2.37L-16.24 -1.78L-16.03 -1.48L-15.80 -1.25L-15.49 -1.03L-15.03 -0.80L-14.63 -0.64L-14.31 -0.58L-13.86 -0.54L-13.32 -0.60L-11.65 -1.15L-11.25 -1.34L-10.89 -1.57L-9.86 -2.42L-9.64 -2.68L-9.28 -3.22L-9.02 -3.72L-8.53 -5.16L-8.39 -5.70L-8.26 -6.56L-8.15 -8.18L-8.22 -9.13L-8.42 -10.35L-8.71 -11.34L-9.07 -12.19L-9.25 -12.51L-9.51 -12.81L-9.85 -13.11L-10.26 -13.36zM-12.69 -11.54L-12.53 -11.51L-12.40 -11.40L-12.29 -11.20L-12.22 -10.93L-12.02 -9.58L-11.83 -6.83L-11.85 -4.85L-12.05 -3.49L-12.13 -3.18L-12.27 -2.92L-12.44 -2.74L-12.65 -2.67L-12.78 -2.68L-12.90 -2.74L-13.12 -3.00L-13.26 -3.36L-13.39 -3.99L-13.48 -4.67L-13.58 -6.06L-13.66 -8.32L-13.62 -9.35L-13.51 -10.30L-13.45 -10.62L-13.32 -10.93L-13.09 -11.29L-12.90 -11.46zM-1.10 -16.46L-1.65 -16.57L-2.05 -16.60L-2.37 -16.57L-3.99 -16.14L-4.40 -15.96L-5.39 -15.26L-5.99 -14.67L-6.29 -14.31L-6.61 -13.82L-6.86 -13.37L-7.01 -13.01L-7.40 -11.34L-7.58 -10.03L-7.61 -8.99L-7.59 -8.41L-7.44 -7.24L-7.07 -5.61L-6.96 -5.30L-6.81 -5.03L-6.54 -4.62L-6.19 -4.24L-5.79 -3.94L-5.39 -3.73L-4.98 -3.65L-4.31 -3.63L-3.72 -3.65L-3.09 -3.73L-2.46 -3.95L-1.24 -4.59L-0.70 -5.03L-0.27 -5.45L-0.02 -5.75L0.28 -6.20L0.69 -6.97L0.92 -7.55L1.11 -8.14L1.19 -8.54L1.33 -10.66L1.33 -11.47L1.27 -12.47L1.18 -13.55L1.13 -13.86L1.00 -14.27L0.79 -14.72L0.40 -15.40L0.11 -15.79L-0.08 -15.98L-0.30 -16.13zM-3.13 -14.45L-2.88 -14.38L-2.65 -14.13L-2.50 -13.77L-2.36 -13.14L-2.28 -12.47L-2.19 -9.35L-2.19 -8.05L-2.25 -7.06L-2.32 -6.51L-2.43 -6.20L-2.63 -5.89L-2.87 -5.67L-3.09 -5.59L-3.26 -5.62L-3.45 -5.77L-3.58 -5.98L-3.65 -6.24L-3.75 -7.15L-3.94 -10.57L-3.93 -12.10L-3.74 -13.77L-3.65 -14.04L-3.53 -14.25L-3.35 -14.40zM17.69 -17.01L17.42 -17.12L17.15 -17.18L16.30 -17.20L15.40 -17.13L14.76 -16.98L14.04 -16.64L13.28 -16.14L12.92 -15.80L12.34 -15.08L12.23 -14.85L12.15 -14.58L11.94 -13.55L11.93 -12.37L11.98 -11.74L12.12 -11.02L12.29 -10.57L12.65 -10.12L13.14 -9.70L13.50 -9.55L14.00 -9.49L14.67 -9.50L15.31 -9.54L15.80 -9.65L16.52 -10.00L17.47 -10.57L17.99 -11.07L18.44 -11.65L18.73 -12.24L18.83 -12.78L18.86 -13.28L18.87 -14.45L18.81 -15.17L18.70 -15.71L18.49 -16.16L18.08 -16.70zM15.26 -15.86L15.43 -15.82L15.57 -15.72L15.68 -15.57L15.78 -15.35L15.97 -14.58L16.14 -13.64L16.20 -13.10L16.20 -11.92L16.14 -11.47L16.03 -11.25L15.87 -11.05L15.71 -10.94L15.53 -10.90L15.40 -10.92L15.23 -11.02L15.10 -11.17L14.98 -11.38L14.87 -11.83L14.77 -12.87L14.72 -14.18L14.72 -14.81L14.76 -15.17L14.83 -15.44L14.94 -15.65L15.10 -15.80zM7.60 -19.26L7.33 -19.36L7.01 -19.43L6.60 -19.45L6.24 -19.42L5.66 -19.27L4.40 -18.79L3.81 -18.48L3.31 -18.11L2.91 -17.69L2.54 -17.15L2.39 -16.88L2.30 -16.61L2.16 -15.76L2.10 -14.81L2.19 -13.73L2.30 -13.14L2.49 -12.69L2.84 -12.20L3.22 -11.89L3.85 -11.63L4.13 -11.56L4.40 -11.53L5.16 -11.63L6.29 -11.91L6.92 -12.15L7.42 -12.47L8.04 -13.01L8.28 -13.28L8.47 -13.55L8.83 -14.31L8.99 -14.85L9.12 -15.85L9.12 -16.25L9.08 -16.66L8.90 -17.56L8.74 -18.01L8.57 -18.37L8.42 -18.59L8.18 -18.85L7.87 -19.09zM5.48 -17.88L5.65 -17.85L5.81 -17.75L5.97 -17.55L6.06 -17.33L6.22 -15.94L6.28 -15.03L6.28 -14.18L6.21 -13.46L6.14 -13.29L6.03 -13.14L5.88 -13.04L5.75 -13.02L5.58 -13.06L5.41 -13.21L5.28 -13.41L5.15 -13.73L5.03 -14.22L4.81 -15.85L4.81 -16.79L4.90 -17.29L5.00 -17.51L5.15 -17.71L5.30 -17.83zM12.77 -22.62L12.56 -22.61L12.32 -22.47L12.14 -22.24L11.98 -21.84L11.49 -20.31L11.23 -19.05L10.96 -18.33L10.61 -17.24L10.38 -16.07L10.07 -15.22L9.68 -13.95L9.48 -12.83L9.14 -11.88L8.82 -10.84L8.54 -9.58L8.19 -8.50L7.87 -7.06L7.83 -6.74L7.87 -6.48L7.97 -6.29L8.15 -6.18L8.41 -6.18L8.65 -6.33L8.85 -6.56L9.02 -6.92L9.35 -7.91L9.58 -8.90L9.87 -9.99L10.26 -11.02L10.50 -12.19L10.81 -13.28L11.15 -14.18L11.36 -15.26L11.93 -17.15L12.19 -18.42L12.75 -19.99L12.89 -20.53L13.14 -21.84L13.16 -22.11L13.12 -22.29L13.03 -22.45L12.90 -22.57z"
def fresh(r=44, bg=BLUE, ink="#fff"):   # packed with 100% Fresh! good taste
    k = r / 44
    return (f'<circle r="{r}" fill="{bg}"/>' + at(0, 0, arc("packed with", r * .745, r * .148, ink, False, .13), -15) + at(0, 0, arc("good taste", r * .845, r * .148, ink, True, .13), -17)
            + f'<path fill="{ink}" fill-rule="evenodd" transform="scale({k:.4f})" d="{FRESH}"/>')
def valu(fill=BLUE):   # the arrow bends as the two lines of type do: one centre for all of it
    f, gs, cm, upm = _font("Round"); th, o = math.radians(20), ""
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen
    cx, cy, r = -.5 - 176 * math.sin(th), 7.4 + 176 * math.cos(th), 176
    for word, rr, dx in (("VAL-U", r + 12.9, 3.2), ("PACKED", r, 0)):
        z = 14.6; adv = [gs[cm[ord(c)]].width * z / upm + .35 for c in word]; x = dx - sum(adv) / 2
        for c, a in zip(word, adv):
            t = th + (x + a / 2) / rr; g = gs[cm[ord(c)]]; k = z / upm; co, si = math.cos(t) * k, math.sin(t) * k; w = g.width / 2
            pen = SVGPathPen(gs, ntos=lambda v: f"{v:.2f}"); g.draw(TransformPen(pen, (co, si, si, -co, cx + rr * math.sin(t) - w * co, cy - rr * math.cos(t) - w * si))); o += pen.getCommands(); x += a
    return (f'<path fill="{fill}" stroke="{fill}" stroke-width="4" stroke-linejoin="round" d="M-39.500-35.500C-19-35.500 1-31 19-22.500L24-35.500C36-22 46-1 48 20C31 29 13 34 -4.500 36L.5 23C-14 15 -31 12 -48 12C-46-4 -43-20 -39.500-35.500Z"/>'
            f'<path fill="#fff" stroke="#fff" stroke-width=".55" stroke-linejoin="round" d="{o}"/>')
def boxed():   # the a and bodywear in a ruled box
    return f'<g fill="none" stroke="{RED}" stroke-width="1.6"><path d="M-37-42H37V42H-37zM-37 21.500H37"/></g>' + amark_a(0, -34, 56) + bodywear(0, 34.5, 57, RED)
def amark_a(cx, top, width, a=RED):
    return amark(cx, top, width, a, "none")
def ring(s="M"):   # the round size sticker from the box flats
    return f'<circle r="42" fill="#fff" stroke="{RED}" stroke-width="2"/><circle r="37.400" fill="none" stroke="{BLUE}" stroke-width="2"/>' + text(s, 0, 7.6, 21, "Medium", BLUE)
def count():   # how many, color, size
    b = lambda x, w: f'<rect x="{x}" y="-13" width="{w}" height="26" fill="none" stroke="{RED}" stroke-width="1.5"/>'
    return (f'<circle cx="-66" r="13" fill="none" stroke="{RED}" stroke-width="1.5"/>' + text("3", -66, 4.8, 13, "Medium", RED) + b(-46, 58) + text("WHITE", -17, 4.8, 13, "Medium", RED)
            + text("size", 32, 3.4, 10, "Medium", RED) + b(51, 28) + text("M", 65, 4.8, 13, "Medium", RED))
def product():   # on the back of the single pack
    t = lambda q, x, y, e="s": text(q, x, y, 8.6, "Medium", BLUE, e)
    return ('<rect x="-92" y="-47" width="184" height="94" rx="5" fill="#dfe5e2"/>' + garment("briefs", -47, -6, 62, None, 1.1)
            + t("micro ribbed", 2, -18) + t("classic brief", 2, -7) + t("x-small", 2, 31) + t("black", 52, 31))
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
    return svg(w, h, amark(w / 2, 112, 124, "#fff", "#fff") + f'<circle cx="{w / 2}" cy="24" r="7" fill="#8f140d"/>', RED)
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

def woven(h=130, w=2400):
    """The waistband as made: white elastic, a red and a blue line near the top, alexanderwang woven in white. Returns color, relief."""
    n = lambda f: "".join(wordmark(300 + i * 800, 97, 600, f) for i in range(3))
    return (svg(w, h, f'<path fill="{RED}" d="M0 17H{w}v4H0z"/><path fill="{BLUE}" d="M0 25H{w}v4H0z"/>' + n("#fbfbfa"), "#eeedea"), svg(w, h, n("#fff"), "#000"))
def textures():
    T = {}
    T["woven"], T["woven-relief"] = woven()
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
    T["r-classic-bag"], T["r-classic-carton"], T["r-classic-box"] = svg(825, 1250, f'<g transform="translate(107 90) scale(.74)">{classic(825, 1250)}</g>'), wrap2(classic(375, 775), 375, 375, 775), wrap2(classic(825, 975), 825, 269, 975)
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
    for n, a, b in (("", RED, BLUE), ("-white", "#fff", "#fff"), ("-red", RED, RED), ("-blue", BLUE, BLUE)):
        put("lockup" + n, "0 0 1000 198", lockup(500, 0, 1000, a, b)); put("amark" + n, "0 0 1000 1166", amark(500, 0, 1000, a, b))
        put("bodywear" + n, "0 0 1000 135", bodywear(500, 104, 1000, a))
    for n, c in (("white", "#fff"), ("black", "#000"), ("red", RED), ("blue", BLUE)): put("wordmark-" + n, "0 0 1000 98", wordmark(500, 74, 1000, c))
    put("facade", "50 520 1700 500", facade())
    put("wall", "0 0 1200 800", f'<defs><g id="l">{lockup(0, -25, 260)}</g></defs><path fill="#fff" d="M0 0h1200v800H0z"/>' + "".join(f'<use href="#l" transform="translate({i * 300} {60 + j * 226 + (i % 2) * 113}) rotate(-52)"/>' for i in range(5) for j in range(-1, 4)))
    for g in SPLIT:
        k = "brick" if "bralette" in g else "box" if ("tank" in g or "crew" in g) else "carton"
        fn, w, h = {"brick": (front_brick, 545, 650), "box": (front_box, 825, 975), "carton": (front_carton, 375, 775)}[k]
        put("pack-" + g.replace(" ", "-"), "0 0 900 1100", pack(k, fn(g) + rules(0, w, RULE[k]), w, h))
    put("pack-pouch", "0 0 900 1100", pack("pouch", front_pouch(), 800, 950))
    for s, q in (("x-small", "size"), ("small", "size"), ("white", "c"), ("black", "c")): put("st-" + s, "-54 -31 108 62", sticker(s, q))
    for n, b in (("fresh", fresh()), ("fresh-gray", fresh(44, "#D2D3D3", BLUE)), ("valu", valu()), ("valu-red", valu(RED)), ("boxed", boxed()), ("m", ring()), ("count", count()), ("product", product())):
        put("sticker-" + n, {"count": "-81 -22 162 44", "product": "-92 -47 184 94", "valu": "-51 -44 102 88", "valu-red": "-51 -44 102 88"}.get(n, "-44 -44 88 88"), b)
    put("facts", "0 0 292 268", facts(0, 14, 292, True, 13, 40)); put("flash", "0 0 212 212", flash(0, 0, 212, 212))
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
