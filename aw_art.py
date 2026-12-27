"""Alexander Wang bodywear: the pack artwork as vector.

One source for the live guideline (aw_guide.py) and for the textures of the 3D mockups (_mockup/aw). Everything is
drawn in hundredths of an inch, at the sizes in the packaging brief. Type is outlined AW Chinatown Grotesque; the
slogans are outlined Helvetica Neue Condensed Black, slanted, as on the printed packs.

    python3 aw_art.py            # writes assets/alexander-wang/guide/*.svg (needs the desktop fonts)
    python3 aw_art.py --tex DIR  # writes the texture SVGs for the mockups
"""
import os, re, sys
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
        elif w == "Han": f = TTCollection("/System/Library/Fonts/Hiragino Sans GB.ttc").fonts[0]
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
def _thin(d, k=.5, dash=""):
    """Finer line inside a drawing: k of its line weight."""
    return f'<g data-k="{k}"' + (f' stroke-dasharray="{dash}"' if dash else "") + f">{d}</g>"
def _ribs(a, b, step):
    """Rib knit between two edges: short lines across, evenly spaced along both."""
    def ev(l, n):
        s = [0]
        for u, v in zip(l, l[1:]): s.append(s[-1] + math.dist(u, v))
        o, k = [], 0
        for i in range(1, n):
            t = s[-1] * i / n
            while s[k + 1] < t: k += 1
            f = (t - s[k]) / (s[k + 1] - s[k]); o.append((l[k][0] + (l[k + 1][0] - l[k][0]) * f, l[k][1] + (l[k + 1][1] - l[k][1]) * f))
        return o
    n = max(3, round(sum(math.dist(u, v) for u, v in zip(a, a[1:])) / step))
    return '<path d="' + "".join(f"M{p[0]:.2f} {p[1]:.2f}L{q[0]:.2f} {q[1]:.2f}" for p, q in zip(ev(a, n), ev(b, n))) + '"/>'
def _tee(long):
    """A medium tee laid flat, 7.2 units to the inch: chest 19 in, length 27 1/2, shoulders 17, neck 7 1/2, set-in sleeves,
    ribbed collar and cuffs, twin-needle hem. The folds differ left and right, as cloth does."""
    hs, sh, ua = (28, -98), (61, -85.5), (68, -35)   # neck point, shoulder point, underarm
    neck = _cv(hs, ((27, -80), (16, -67), (0, -67))); shoulder = _cv(hs, ((40, -94), (51, -90.5), sh)); collar = _cv(hs, (20, -101.2))
    rib = _cut(_par(neck, 6.5), collar, MID); back = _cv(rib[0], ((16, -95.6), (8, -94.2), (0, -94.2))); back2 = _cut(_par(back, -5.5), rib, MID)
    arm = _cv(sh, ((57.5, -70), (55, -50), ua)); hem = _cv((69, 100), ((50, 103.4), (24, 102.8), (0, 102.8)))
    side = _cv(ua, ((66.5, -14), (64, 2), (65.2, 22)), ((66.4, 40), (66, 74), (69, 100)))
    if long:
        out = _cv(sh, ((74, -80), (84, -67), (89, -47)), ((94, -24), (101, -8), (103.5, 12)), ((106, 34), (107.5, 68), (112, 103)))
        inn = _cv((90.5, 107), ((89, 80), (87.5, 48), (83, 22)), ((80, 4), (74.5, -16), ua))
    else: out, inn = _cv(sh, ((75, -80), (84, -71), (92, -61)), ((100, -51), (108, -42), (114, -31.5))), _cv((86.5, -7), ((82, -17), (76, -25), ua))
    end = _cv(out[-1], ((out[-1][0] * .62 + inn[0][0] * .38 + .5, out[-1][1] * .62 + inn[0][1] * .38 + 1.4), (out[-1][0] * .3 + inn[0][0] * .7 + .5, out[-1][1] * .3 + inn[0][1] * .7 + 1.4), inn[0]))
    cuff = _cut(_par(end, 13 if long else 6.5), out, inn)
    half = (_d(neck, rib, [rib[0], hs], back, back2, shoulder, arm, side, hem, out, end, inn, cuff)
            + _thin(_ribs(neck, rib, 2.6)) + _thin(_ribs(back, back2, 2.6))
            + (_thin(_ribs(end, cuff, 2.3)) if long else _thin(_d(_cut(_par(end, 5), out, inn)), .6, "3 2.2"))
            + _thin(_d(_cut(_par(hem, 6.2), side, MID), _cut(_par(hem, 7.8), side, MID)), .6, "3 2.2"))
    f = lambda s, a, c: _cv((s * a[0], a[1]), tuple((s * x, y) for x, y in c))
    fold = [f(1, (67, -33), ((60, -27), (52, -14), (50, 4))), f(1, (66.4, -26), ((62, -20), (59, -12), (58.5, -5))), f(-1, (67, -33), ((58, -29), (47, -21), (40, -8))),
            f(-1, (65.2, 30), ((56, 34), (46, 42), (40, 53))), f(1, (65.8, 52), ((58, 55), (50, 61), (45, 69))), f(-1, (66.2, 66), ((60, 68), (55, 72), (52, 77))),
            f(1, (57.6, -66), ((52, -62), (45, -60), (38, -61)))]
    if long: fold += [f(1, (82.4, 19), ((87, 15), (92, 13), (97, 14))), f(1, (80.6, 11), ((85, 5), (89, 2), (94, 1))), f(1, (84.4, 29), ((88, 27), (92, 27), (95, 29))), f(-1, (81.6, 15), ((87, 9), (92, 7), (98, 8))), f(-1, (83.6, 25), ((88, 22), (92, 21), (96, 23))),
                      f(1, (72, -40), ((76, -47), (80, -51), (86, -52))), f(-1, (71, -39), ((76, -44), (79, -46), (84, -46))), f(-1, (89, 82), ((93, 79), (97, 79), (101, 81))), f(1, (110, 90), ((106, 86), (102, 85), (98, 86)))]
    else: fold += [f(1, (71, -38), ((77, -46), (83, -50), (90, -50))), f(1, (74, -30), ((79, -35), (84, -37), (89, -36))), f(-1, (71, -38), ((76, -44), (82, -47), (87, -45)))]
    return half, _thin(_d(*fold), .8)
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
    "short sleeve crewnecks": (_mir(*_tee(False)), 115, -101, 103),
    "long sleeve crewnecks": (_mir(*_tee(True)), 114, -101, 109),
    "classic racer tanks": (_mir(_tank(True)), 68, -104, 104),
    "classic tanks": (_mir(_tank(False)), 68, -104, 104),
}
def garment(name, cx, cy, width=None, height=None, sw=1.5, stroke=BLUE):
    g, hw, t, b = GARMENTS[name]
    k = min(width / (2 * hw) if width else 9e9, height / (b - t) if height else 9e9)
    import re
    g = re.sub(r'data-k="([\d.]+)"', lambda m: f'stroke-width="{sw / k * float(m[1]):.3f}"', g)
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
# from the packaging presentation: the Fresh! lettering, drawn in smooth curves (about 0, circle radius 44) and the arrow with its letters (100 wide about 0)
FRESH = "M-15.35 16.49C-15.36 17.01 -15.36 17.53 -15.36 18.05C-15.36 18.93 -15.97 20.97 -15.76 21.24C-15.64 21.40 -15.46 21.46 -15.26 21.45C-14.87 21.42 -10.00 19.76 -9.85 19.43C-9.55 18.80 -10.70 18.54 -10.90 17.73C-11.05 17.05 -11.13 11.08 -10.73 10.71C-10.07 10.09 -9.40 11.86 -8.50 12.00C-7.90 12.09 -7.18 11.54 -6.90 11.03C-5.91 9.26 -7.21 6.06 -9.34 6.65C-10.56 6.98 -10.81 8.21 -11.36 8.33C-11.76 8.43 -12.28 7.90 -12.79 7.84C-13.71 7.74 -15.92 8.96 -16.19 9.89C-16.38 10.55 -15.60 10.88 -15.45 11.63C-15.27 12.48 -15.35 15.45 -15.35 16.49zM-27.01 16.50C-26.99 17.95 -26.73 21.24 -26.87 22.44C-26.96 23.13 -27.96 24.45 -27.08 24.79C-26.56 25.00 -25.31 24.50 -24.76 24.34C-24.07 24.14 -20.95 23.58 -21.44 22.45C-21.64 22.02 -22.13 21.75 -22.33 21.18C-22.50 20.68 -22.46 19.93 -22.50 19.39C-22.53 18.93 -22.64 17.94 -22.49 17.53C-21.89 15.93 -20.78 18.78 -19.72 18.27C-18.76 17.81 -19.04 12.88 -19.66 12.44C-20.79 11.64 -21.46 14.32 -22.12 14.47C-22.82 14.63 -22.97 10.28 -22.31 9.82C-19.38 7.76 -20.09 12.55 -18.02 11.39C-17.06 10.85 -17.07 7.06 -18.23 6.46C-19.03 6.05 -27.59 8.68 -27.82 9.45C-27.94 9.83 -27.29 10.77 -27.18 11.40C-26.95 12.70 -27.02 15.10 -27.01 16.50zM-4.83 13.81C-4.55 14.61 -4.39 14.99 -3.79 15.61C-1.36 18.09 3.43 16.24 3.66 12.75C3.68 12.47 3.71 11.98 3.56 11.74C3.00 10.81 0.64 14.64 -1.01 12.11C-1.73 11.01 1.10 10.64 2.08 10.02C3.26 9.28 3.88 8.20 3.79 6.81C3.36 0.32 -8.33 4.09 -4.83 13.81zM-0.47 7.73C-0.53 10.04 -1.73 10.31 -1.49 8.03C-1.25 5.66 -0.41 5.39 -0.47 7.73zM28.85 3.38C27.41 5.84 30.16 8.72 31.67 6.17C33.06 3.81 30.39 0.76 28.85 3.38zM8.03 8.98C8.84 9.15 10.28 9.71 10.34 10.69C10.36 11.05 10.15 11.34 9.90 11.57C8.03 13.26 8.45 8.15 5.45 9.78C4.90 10.08 4.63 10.40 4.60 11.05C4.56 11.74 4.67 12.48 5.18 12.99C7.83 15.66 16.00 12.38 14.44 7.76C14.06 6.64 12.89 5.90 11.79 5.63C10.73 5.37 8.08 4.88 8.41 3.36C8.48 3.04 8.74 2.65 9.06 2.54C9.96 2.23 10.07 4.97 12.15 4.44C13.92 3.98 14.51 1.85 12.84 0.90C12.09 0.47 10.98 0.49 10.14 0.56C3.66 1.08 2.80 7.92 8.03 8.98zM15.65 -1.00C15.69 2.33 15.78 5.68 15.75 9.01C15.75 9.89 15.19 10.79 15.24 11.14C15.33 11.78 16.18 11.57 16.59 11.46C17.25 11.30 20.53 10.30 20.81 9.88C21.21 9.29 20.35 8.84 20.20 8.03C20.03 7.07 19.77 1.14 21.00 0.92C22.84 0.58 19.99 7.57 22.78 8.94C24.71 9.89 27.35 8.18 27.11 5.95C26.97 4.72 26.12 6.67 26.01 3.80C25.94 2.07 26.27 -1.24 25.14 -2.57C24.29 -3.56 23.34 -3.86 22.18 -3.15C21.48 -2.72 20.43 -1.19 20.18 -1.48C19.65 -2.07 20.82 -6.39 18.86 -6.98C17.67 -7.34 14.90 -5.97 14.85 -4.81C14.83 -4.28 15.62 -3.92 15.63 -2.20C15.63 -1.80 15.64 -1.40 15.65 -1.00zM28.37 -3.40C28.55 -2.70 29.21 0.68 29.34 0.93C29.47 1.17 29.69 1.38 29.97 1.39C31.11 1.42 31.40 -3.32 31.55 -4.25C31.68 -5.10 31.93 -6.02 32.09 -6.89C33.08 -12.27 27.98 -11.69 27.59 -8.30C27.52 -7.67 28.17 -4.17 28.37 -3.40zM-18.73 -5.04C-18.73 -5.88 -18.72 -10.44 -19.04 -10.88C-19.71 -11.83 -23.16 -9.38 -23.22 -8.94C-23.31 -8.28 -22.38 -8.10 -22.17 -7.37C-22.00 -6.76 -22.07 -4.05 -22.07 -3.23C-22.07 -2.47 -21.92 -0.42 -22.09 0.18C-22.27 0.81 -23.25 1.34 -22.92 1.91C-22.80 2.10 -22.58 2.17 -22.37 2.16C-21.97 2.14 -17.68 0.76 -17.56 0.24C-17.45 -0.28 -18.28 -0.50 -18.52 -1.09C-18.79 -1.76 -18.73 -4.20 -18.73 -5.04zM-13.47 -13.13C-14.60 -12.60 -15.31 -12.18 -16.02 -11.11C-17.63 -8.72 -18.15 -1.33 -14.42 -0.60C-13.53 -0.43 -12.80 -0.76 -11.97 -1.04C-6.42 -2.90 -6.82 -16.22 -13.47 -13.13zM-11.84 -6.14C-11.84 -5.44 -11.84 -3.26 -12.38 -2.82C-13.68 -1.73 -13.64 -7.50 -13.65 -8.03C-13.67 -8.85 -13.65 -10.61 -13.12 -11.25C-11.82 -12.80 -11.83 -6.66 -11.84 -6.14zM1.28 -9.90C1.49 -13.06 1.24 -17.53 -3.22 -16.35C-4.83 -15.92 -6.04 -14.97 -6.80 -13.48C-7.18 -12.75 -7.45 -11.11 -7.55 -10.27C-8.71 -0.57 0.76 -2.19 1.28 -9.90zM-3.94 -11.28C-3.93 -11.89 -3.90 -13.95 -3.44 -14.31C-1.98 -15.47 -2.19 -9.33 -2.19 -8.77C-2.19 -8.01 -2.14 -6.48 -2.63 -5.90C-4.08 -4.18 -3.94 -10.72 -3.94 -11.28zM18.87 -13.73C18.92 -19.27 13.52 -17.24 12.31 -15.00C12.06 -14.53 11.94 -13.56 11.93 -13.02C11.89 -7.27 17.46 -9.55 18.60 -11.97C18.87 -12.53 18.86 -13.13 18.87 -13.73zM14.74 -13.55C14.60 -17.31 16.00 -16.02 16.19 -13.16C16.38 -10.19 14.88 -9.84 14.74 -13.55zM5.05 -19.04C4.15 -18.70 3.47 -18.40 2.87 -17.62C1.71 -16.14 1.57 -12.00 4.12 -11.57C4.67 -11.48 5.58 -11.72 6.12 -11.87C10.44 -13.06 10.23 -21.01 5.05 -19.04zM6.14 -16.69C6.18 -16.31 6.70 -12.30 5.51 -13.14C5.22 -13.34 5.10 -13.88 5.04 -14.22C4.90 -14.98 4.69 -16.48 4.88 -17.21C5.17 -18.27 6.00 -18.04 6.14 -16.69zM12.46 -19.17C12.67 -19.75 13.26 -21.66 13.13 -22.20C13.08 -22.39 12.96 -22.55 12.77 -22.59C12.48 -22.65 12.25 -22.42 12.12 -22.19C11.69 -21.40 11.47 -19.95 11.22 -19.07C10.33 -15.91 9.39 -12.81 8.54 -9.62C8.44 -9.24 7.12 -5.65 8.48 -6.24C8.79 -6.37 8.96 -6.74 9.06 -7.04C10.41 -10.78 11.13 -15.51 12.46 -19.17z"
def fresh(r=44, bg=BLUE, ink="#fff"):   # packed with 100% Fresh! good taste
    k = r / 44
    return (f'<circle r="{r}" fill="{bg}"/>' + at(0, 0, arc("packed with", r * .745, r * .148, ink, False, .13), -16) + at(0, 0, arc("good taste", r * .845, r * .148, ink, True, .13), -16)
            + f'<path fill="{ink}" fill-rule="evenodd" transform="scale({k:.4f}) translate(-2.2 .3)" d="{FRESH}"/>')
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
    return f'<g fill="none" stroke="{RED}" stroke-width="1.6"><path d="M-37-42H37V42H-37zM-37 21.500H37"/></g>' + amark_a(0, -36.31, 56) + bodywear(0, 34.5, 57, RED)
def amark_a(cx, top, width, a=RED):
    return amark(cx, top, width, a, "none")
def ring(s="M"):   # the round size sticker from the box flats
    return f'<circle r="42" fill="#fff" stroke="{RED}" stroke-width="2"/><circle r="37.400" fill="none" stroke="{BLUE}" stroke-width="2"/>' + text(s, 0, 7.6, 21, "Medium", BLUE)
def count():   # how many, color, size: a red label printed in white
    W = "#fff"; b = lambda x, w: f'<rect x="{x}" y="-13" width="{w}" height="26"/>'
    return ('<rect x="-98" y="-25" width="196" height="50" rx="3" fill="' + RED + '"/><g transform="translate(-6.35 0)"><g fill="none" stroke="#fff" stroke-width="1.5"><circle cx="-66" r="13"/>' + b(-46, 70.7) + b(63.7, 28) + "</g>"
            + text("3", -66, 4.8, 13, "Medium", W) + text("WHITE", -10.65, 4.8, 13, "Medium", W) + text("size", 44.7, 3.4, 10, "Medium", W) + text("M", 77.7, 4.8, 13, "Medium", W) + "</g>")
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
def label_main(w=240, h=90):   # the neck binding covers the top 9: the logo is centered in what shows
    return svg(w, h, lockup(w / 2, 30.5, 186))
def label_size(w=70, h=56, s="M"):
    return svg(w, h, text(s, w / 2, 41, 26, "Bold"))
CARE = (("made in china", "fabriqué en chine", "中国制造"),
        ("machine wash cold with like", "colors. do not bleach. tumble", "dry low. cool iron if necessary.", "do not dry clean."),
        ("laver à la machine à l'eau froide", "avec des couleurs similaires.", "ne pas javelliser. sécher par", "culbutage à basse température.", "repasser à basse température", "si nécessaire. ne pas nettoyer", "à sec."),
        (("body", "100% cotton"), ("extérieur", "100% coton"), ("面料", "100%棉")))
def care(w=472, h=1273, k="#161616"):
    """The sewn-in care label, WL001: the label file of 19 August 2021 redrawn as outlines, at its own proportions."""
    def t(s, x, y, size, a="s"):   # Latin in the brand face, Chinese in the system face
        latin = all(ord(c) < 0x2000 for c in s); runs = re.findall(r"[\x00-\u1fff]+|[\u2000-\uffff]+", s); o = ""
        if latin: return text(s, x, y, size, "Medium", k, a)
        for r in runs:
            z = ord(r[0]) >= 0x2000; f = "Han" if z else "Medium"; o += text(r, x, y, size * (1.1 if z else 1), f, k, a); x += _run(r, f, size * (1.1 if z else 1), 0)[2] + 1
        return o
    o = lockup(w / 2, 76, 392, k, k) + t("WL001", w / 2, 203, 17.4, "m") + t("170/76 (L)", w / 2, 227, 17.4, "m")
    for i, s in enumerate(CARE[0]): o += t(s, w / 2, 249.5 + i * 23 + (7 if i == 2 else 0), 17.4, "m")
    for y0, g in ((349, CARE[1]), (467, CARE[2])):
        for i, s in enumerate(g): o += t(s, 40, y0 + i * 23.3, 17.4)
    g = lambda x, d: f'<path transform="translate({x} 664)" d="{d}"/>'
    o += (f'<g fill="none" stroke="{k}" stroke-width="1.9" stroke-linejoin="round">'
          + g(42, "M0 3L5 29H31L36 3M0 3q4.5 5 9 0t9 0t9 0t9 0M6 33.5H30M6 37.5H30") + g(91, "M17 3L3 32H31zM1 3L33 35M33 3L1 35") + g(134, "M1 5H29V33H1zM25.500 19a10.500 10.500 0 1 1-21 0a10.500 10.500 0 1 1 21 0z")
          + g(177, "M1 31H31L27 10H11M1 31q1-11 11-12H28.500") + g(220, "M30 19a13.500 13.500 0 1 1-27 0a13.500 13.500 0 1 1 27 0zM1 3L32 35M32 3L1 35") + "</g>"
          + f'<g fill="{k}"><circle cx="149" cy="683" r="1.9"/><circle cx="195.500" cy="689" r="1.9"/></g>' + text("30", 60, 687, 13, "Medium", k))
    for i, (a, b) in enumerate(CARE[3]): o += t(a, 42, 744 + i * 46.5, 17.4) + t(b, 236, 744 + i * 46.5, 17.4)
    return svg(w, h, o)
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
    T["wall"] = svg(2400, 1600, "".join(at(50 + i * 100, 50 + j * 100, amark_a(0, -29.3, 63, (RED, BLUE)[(i + j) % 2])) for i in range(24) for j in range(16)), "#fff")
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
    """The Beijing façade head on, traced from the photograph at 1800 px wide, with its light running: solid tubes, softly lit,
    white rolling down them slowly; the logo stays white, glowing on the tubes; the gradient climbs the windows. Still if motion is reduced."""
    ln = lambda d, w=1.6: f'<path fill="none" stroke="#fff" stroke-width="{w}" d="{d}"/>'
    wait = lambda s: f'style="animation-delay:{s:.2f}s"'
    n, pitch = 16, 18.8
    row = lambda k, extra="": "".join(f'<rect class="{k}" {extra or wait(i * .9 - 28)} x="84" y="{546 + i * pitch:.1f}" width="1638" height="{pitch}"/>' for i in range(n))
    # the wordmark in one piece, solid white
    s, size = "alexanderwang", 186 * 950 / 1920
    _, lo, hi = _run(s, "Bold", 186.0, 0); tr = (1920 - (hi - lo)) / 12 / 186.0
    d, lo, hi = _run(s, "Bold", size, tr)
    thick, thin = (272, 324, 378, 431, 572, 633, 842, 963, 1174, 1235, 1378, 1431, 1484, 1537), (92, 168, 218, 246, 902, 1562, 1590, 1641, 1716)
    X = sorted(thick + thin); P = 560   # P: one turn of the gradient
    panes = "".join(f'<rect class="w" {wait(abs((a + b) / 2 - 904) / 812 * 9 - 40)} x="{a}" y="853" width="{b - a}" height="{P + 134}"/>' for a, b in zip(X, X[1:]))
    hues = ("#2c60f0", "#8575f4", "#b374f6", "#c60acf", "#ef389f", "#fbb9cf", "#ef389f", "#c60acf", "#8575f4", "#2c60f0")
    grad = lambda i, cs, box="": f'<linearGradient id="{i}" x1="0" y1="0" x2="0" y2="1">' + "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in cs) + "</linearGradient>"
    stops = "".join(f'<stop offset="{i / (len(hues) - 1):.3f}" stop-color="{c}"/>' for i, c in enumerate(hues))
    css = (".t{fill:url(#t);animation:t 28s ease-in-out infinite}@keyframes t{0%,100%{opacity:1}50%{opacity:.42}}"
           f".w{{fill:url(#g);animation:w 40s linear infinite}}@keyframes w{{to{{transform:translateY(-{P}px)}}}}"
           "@media (prefers-reduced-motion:reduce){.t,.w{animation:none}.w{transform:translateY(-250px)}}")
    return (f'<style>{css}</style><defs>' + grad("t", ((0, "#0b0b0b"), (.1, "#0b0b0b"), (.26, "#4a4a4a"), (.45, "#f4f4f4"), (.6, "#8b8b8b"), (.85, "#2a2a2a"), (1, "#0b0b0b")))
            + f'<linearGradient id="g" gradientUnits="userSpaceOnUse" x1="0" y1="853" x2="0" y2="{853 + P}" spreadMethod="repeat">{stops}</linearGradient>'
            '<linearGradient id="e"><stop stop-opacity=".6"/><stop offset=".22" stop-opacity="0"/><stop offset=".78" stop-opacity="0"/><stop offset="1" stop-opacity=".6"/></linearGradient>'
            '<filter id="b" x="-5%" y="-60%" width="110%" height="220%"><feGaussianBlur stdDeviation="5"/></filter><filter id="k" x="-5%" y="-60%" width="110%" height="220%"><feGaussianBlur stdDeviation="9"/></filter>'
            f'<clipPath id="c"><path d="M92 853H1716V987H92z"/></clipPath></defs>' + row("t") + '<rect x="84" y="546" width="1638" height="301" fill="url(#e)"/>'
            + f'<g transform="translate({903 - (lo + hi) / 2:.2f} 720)"><path filter="url(#k)" opacity=".55" transform="translate(0 4)" d="{d}"/><path filter="url(#b)" fill="#fff" opacity=".85" d="{d}"/><path fill="#fff" d="{d}"/></g><g clip-path="url(#c)">{panes}</g>'
            + "".join(ln(f"M{x} 853V987", 3) for x in thick) + "".join(ln(f"M{x} 853V987") for x in thin) + ln("M92 853H1716M92 987H1716") + ln("M50 1013H1750", 2.4))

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
    # wallpaper: the letter a, red and blue taking turns square by square like a chessboard
    put("wall", "0 0 1200 800", f'<defs><g id="r">{amark_a(0, -39.1, 84)}</g><g id="b">{amark_a(0, -39.1, 84, BLUE)}</g></defs><path fill="#fff" d="M0 0h1200v800H0z"/>' + "".join(f'<use href="#{"rb"[(i + j) % 2]}" x="{66.67 + i * 133.33:.2f}" y="{66.67 + j * 133.33:.2f}"/>' for i in range(9) for j in range(6)))
    for g in SPLIT:
        k = "brick" if "bralette" in g else "box" if ("tank" in g or "crew" in g) else "carton"
        fn, w, h = {"brick": (front_brick, 545, 650), "box": (front_box, 825, 975), "carton": (front_carton, 375, 775)}[k]
        put("pack-" + g.replace(" ", "-"), "0 0 900 1100", pack(k, fn(g) + rules(0, w, RULE[k]), w, h))
    put("pack-pouch", "0 0 900 1100", pack("pouch", front_pouch(), 800, 950))
    for s, q in (("x-small", "size"), ("small", "size"), ("white", "c"), ("black", "c")): put("st-" + s, "-54 -31 108 62", sticker(s, q))
    for n, b in (("fresh", fresh()), ("fresh-gray", fresh(44, "#D2D3D3", BLUE)), ("valu", valu()), ("valu-red", valu(RED)), ("boxed", boxed()), ("m", ring()), ("count", count()), ("product", product())):
        put("sticker-" + n, {"count": "-98 -25 196 50", "product": "-92 -47 184 94", "valu": "-51 -44 102 88", "valu-red": "-51 -44 102 88"}.get(n, "-44 -44 88 88"), b)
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
