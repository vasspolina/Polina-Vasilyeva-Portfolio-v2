"""Indoor Plant Care, the plants that fill a square: a monstera whose crown presses against three edges of the sheet, a rubber plant before it.

The manner is that of the 1952 Plants Indoors plates, the drawing is our own: leaves of one flat colour that turn dark where they cross, long rounded slots,
stalks that swell into the stem and carry a light side, stitched veins, pots with volume (indoor_pots.py). Only the brand colours.

    python3 indoor_square.py      # writes assets/indoor-plant-care/guide/plants-square.svg and plants-poster.svg
"""
import math, os, re, json
from indoor_plants import Leaf, MONSTERA, FICUS, curve, closed, bez, FERN, LEAF, MOSS, BLOOM, WATER
from indoor_pots import fluted, faceted, mix
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "assets/indoor-plant-care/guide/")

def press(x0, y0, x1, y1, s=70):
    """Points that come near an edge slow down before it, so a leaf flattens along the side of the sheet."""
    def one(v, a, b):
        if v < a + s: return a + s * math.exp((v - a - s) / s)
        if v > b - s: return b - s * math.exp((b - s - v) / s)
        return v
    return lambda p: (one(p[0], x0, x1), one(p[1], y0, y1), *p[2:])

class Set(Leaf):
    """A leaf in the sheet's own coordinates, not its stalk's."""
    def at(s, x, y): p = super().at(x, y); return p[0] + s.base[0], p[1] + s.base[1]

def f_(d, c, x=""): return f'<path fill="{c}" fill-rule="evenodd"{x} d="{d}"/>'
def l_(d, c, w, x=""): return f'<path fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{x} d="{d}"/>'

class Swiss:
    """A monstera leaf. slots: per side, (where on the margin, how deep, how wide); holes: per side, (where, from, to, width) along a vein."""
    R = ((.33, .4, .03), (.47, .3, .034), (.61, .36, .032), (.75, .46, .028)); L = ((.3, .46, .028), (.43, .32, .034), (.58, .3, .034), (.72, .42, .03))
    HR, HL = ((.4, .13, .37, .034), (.54, .12, .31, .032)), ((.365, .14, .4, .033), (.505, .12, .27, .03), (.65, .17, .34, .026))
    def __init__(s, base, tip, bend=.08, right=1, left=1, slots=None, holes=None, m=lambda p: p, veins=True):
        s.l = l = Set(MONSTERA, base, tip, bend, right, left); s.m = m; P = MONSTERA; D = [0]
        for a, b in zip(P, P[1:]): D.append(D[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
        def margin(q):
            d = q * D[-1]
            for i in range(len(P) - 1):
                if d <= D[i + 1] or i == len(P) - 2:
                    t = (d - D[i]) / (D[i + 1] - D[i]); p0, p1, p2, p3 = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
                    return tuple(.5 * (2 * p1[k] + (p2[k] - p0[k]) * t + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t * t + (3 * p1[k] - p0[k] - 3 * p2[k] + p3[k]) * t ** 3) for k in (0, 1))
        def pt(d, q, u, *c):
            x, y = margin(q); r = max(.02, 1.02 * q ** 1.35 - .1); b = bez([(0, r), (x * .5, r + (y - r) * .12), (x, y)], u); return (*m(l.at(d * l.k[d] * b[0], b[1])), *c)
        s.pt = pt; slots = slots or {1: s.R, -1: s.L}; holes = holes if holes is not None else {1: s.HR, -1: s.HL}; mid = [m(p) for p in l.mid(0, 1)]; s.half = {}; s.ribs = []; s.rows = []
        for d in (1, -1):
            o, q0 = [m(l.at(0, 0))], .06
            for q, f, h in slots[d]:
                while q0 < q - h - .035: o.append(pt(d, q0, 1)); q0 += .05
                # the finger ends in a point swept towards the tip, the slot runs in, turns round, and comes out along the next finger
                o += [pt(d, q - h * .25, 1.13, 1), pt(d, q - h * 1.0, .86), pt(d, q - h * 1.3, f + (.84 - f) * .5), pt(d, q - h * 1.05, f + .07), pt(d, q, f), pt(d, q + h * 1.05, f + .06), pt(d, q + h * 1.25, f + (.84 - f) * .5), pt(d, q + h * 1.35, .84), pt(d, q + h * 2.3, .97)]
                q0 = q + h * 2.3 + .04
            while q0 < .965: o.append(pt(d, q0, 1)); q0 += .05
            o.append((*m(l.at(0, l.end)), 1)); b = curve(o) + curve(mid[::-1], False) + "Z"
            for q, a, z, h in holes[d]:   # drops lying along the vein, the round end outwards
                b += closed([pt(d, q, a), pt(d, q + h * .75, a + (z - a) * .4), pt(d, q + h, a + (z - a) * .75), pt(d, q + h * .3, z), pt(d, q - h * .8, a + (z - a) * .8), pt(d, q - h * .8, a + (z - a) * .4)])
            s.half[d] = b; Q = [.1, .2] + [(a[0] + b[0]) / 2 for a, b in zip(slots[d], slots[d][1:])] + [(slots[d][-1][0] + 1) / 2]
            s.ribs += [curve([pt(d, q, u) for u in (0, .25, .5, .72, .88)]) for q in Q]
            s.rows += [(d, q) for q in Q[:-1] + [slots[d][-1][0] + .09, slots[d][-1][0] + .17]]
            # finer veins that leave the ribs inside each finger
            s.ribs2 = getattr(s, "ribs2", []) + [curve([pt(d, q - .004, .5), pt(d, q + e * .4, .66), pt(d, q + e, .84)]) for q in Q[1:] for e in (-.026, .026)]
        s.d = s.half[1] + s.half[-1]; s.rib = curve([m(p) for p in l.mid(0, .95)])

_n = [0]
def crown(leaves, light=LEAF, dark=FERN, veins=2.2, step=1):
    """The leaves in order; where two cross, both are seen and the crossing is dark. leaves: (Swiss, tone, stitched)."""
    _n[0] += 1; k = f"q{_n[0]}"; o = ""; tone = {"l": light, "d": dark}
    for i, (w, t, _) in enumerate(leaves): o += f'<clipPath id="{k}-{i}"><path clip-rule="evenodd" d="{w.d}"/></clipPath>'
    for i, (w, t, st) in enumerate(leaves):
        o += f_(w.d, tone[t])
        if t == "l": o += "".join(f_(w.d, dark, f' clip-path="url(#{k}-{j})"') for j in range(i))
    for i, (w, t, st) in enumerate(leaves):
        v = "".join(w.ribs); c = light if t == "d" else dark
        o += l_(v, c, veins * (1.25 if st else .8), f' stroke-dasharray="{1.2 * step:g} {7.5 * step:g}"' if st else "") + ("" if st else l_("".join(w.ribs2), c, veins * .5)) + l_(w.rib, c, veins * (1.5 if st else 1.35), f' stroke-dasharray="{1.2 * step:g} {8 * step:g}"' if st else "")
        # the same veins turn light where they run through a crossing
        if t == "l" and not st:
            for j in range(len(leaves)):
                if j != i: o += f'<g clip-path="url(#{k}-{j})">{l_(v + w.rib, light, veins * .8)}</g>'
    return o

def vein(P, w, end=.25):
    """A vein that thins from its foot to its tip."""
    n = len(P) - 1; A, B = [], []
    for i, (x, y) in enumerate(P):
        a, b = P[max(i - 1, 0)], P[min(i + 1, n)]; dx, dy = b[0] - a[0], b[1] - a[1]; m = math.hypot(dx, dy) or 1; k = w / 2 * (1 - (1 - end) * i / n); A.append((x - dy / m * k, y + dx / m * k)); B.append((x + dy / m * k, y - dx / m * k))
    return curve(A) + f"L{B[-1][0]:.1f} {B[-1][1]:.1f}" + curve(B[::-1], False) + "Z"

def folded(leaves, w=6.4, light=LEAF, dark=FERN):
    """The crown drawn closely: every leaf folded along its midrib into a lit and a shaded half, crossings dark, veins in three orders that thin
    towards the margin, each cut off by its own leaf. leaves as in crown; the stitched ones keep a stitched midrib."""
    _n[0] += 1; k = f"q{_n[0]}"; o = ""; T = {"l": (light, mix(light, dark, .5)), "d": (dark, mix(dark, "#000000", .24))}; X = (mix(dark, "#000000", .1), mix(dark, "#000000", .3))
    for i, (l, t, _) in enumerate(leaves): o += f'<clipPath id="{k}-{i}"><path clip-rule="evenodd" d="{l.d}"/></clipPath>'
    for i, (l, t, st) in enumerate(leaves):
        sun = 1 if l.l.tip_x < 0 else -1; o += f_(l.d, T[t][1]) + f_(l.half[sun], T[t][0])
        for j in range(i):
            if t == "l": o += f'<g clip-path="url(#{k}-{j})">{f_(l.d, X[1])}{f_(l.half[sun], X[0])}</g>'
    for i, (l, t, st) in enumerate(leaves):
        one = two = three = ""; mid = [l.m(p) for p in l.l.mid(0, .97)]
        for d, q in l.rows:
            one += vein([l.pt(d, q, u) for u in (0, .15, .3, .45, .6, .75, .9)], w * .62)
            for a in (.22, .36, .5, .64, .78):
                for e in (-1, 1):
                    f = .012 + .03 * a; b = [l.pt(d, q + e * f * g, a + z) for g, z in ((0, 0), (.45, .045), (1, .13))]; two += vein(b, w * .26, .3)
                    three += curve([b[1], l.pt(d, q + e * f * 1.05, a + .035)])
        c = light if t == "d" else mix(dark, "#000000", .12); v = f_(one, c) + f_(two, c) + l_(three, c, w * .1)
        o += f'<g clip-path="url(#{k}-{i})">{v}</g>' + f_(vein(mid, w * 1.15), c) + (l_(l.rib, light if t == "l" else dark, w * .22, f' stroke-dasharray="{w * .2:.1f} {w * 1.1:.1f}"') if st else "")
        if t == "l":   # in a crossing the veins are light
            for j in range(i): o += f'<g clip-path="url(#{k}-{i})"><g clip-path="url(#{k}-{j})">{f_(one + two + vein(mid, w * 1.15), light)}</g></g>'
    return o

def joint(x, y, w, a, c=MOSS):
    """The scar where a leaf once sat: a ring round the stem, bent with it. w its width, a its tilt."""
    return f'<g transform="translate({x} {y}) rotate({a})">' + l_(f"M{-w / 2 + 1:.1f} 0Q0 {w * .2:.1f} {w / 2 - 1:.1f} 0", mix(FERN, "#000000", .35), 2.4) + l_(f"M{-w / 2 + 2:.1f} 3.4Q0 {w * .2 + 3.4:.1f} {w / 2 - 2:.1f} 3.4", LEAF, 1.2) + "</g>"
def root(P, w=7):
    """A root in the air, brown, thinning to its tip."""
    Q = [bez(P, i / 14) for i in range(15)]; return f_(vein(Q, w, .3), MOSS) + f_(vein([(x - w * .14, y) for x, y in Q], w * .3, .3), mix(MOSS, "#FFFFFF", .35))
def shadow(x, y, r, c): return f'<ellipse cx="{x + r * .42:.1f}" cy="{y:.1f}" rx="{r * 1.32:.1f}" ry="{r * .17:.1f}" fill="{c}"/>'

def stem(P, w0, w1, c=FERN, lit=LEAF, flare=0, side=1, m=lambda p: p, n=18, end=0):
    """A stalk from P[0] on; flare widens its foot so it grows out of the stem, end widens the other end; lit is the light down one side."""
    p = [bez(P, i / n) for i in range(n + 1)]; E = {1: [], -1: []}; I = []
    for i, q in enumerate(p):
        a, b = p[max(i - 1, 0)], p[min(i + 1, n)]; dx, dy = b[0] - a[0], b[1] - a[1]; r = math.hypot(dx, dy) or 1; t = i / n
        w = (w0 + (w1 - w0) * t) / 2 + flare * (1 - t) ** 7 + end * t ** 9
        for e in (1, -1): E[e].append(m((q[0] - e * dy / r * w, q[1] + e * dx / r * w)))
        z = 1 - .62 * math.sin(math.pi * min(1, .12 + .88 * t)) ** .6; I.append(m((q[0] - side * dy / r * w * z, q[1] + side * dx / r * w * z)))
    j = lambda A, B: curve(A) + f"L{B[-1][0]:.1f} {B[-1][1]:.1f}" + curve(B[::-1], False) + "Z"
    return f_(j(E[1], E[-1]), c) + (f_(j(E[side], I), lit) if lit else "")

def rubber(base, tip, bend, c, vein, right=1, left=1, n=11, rib=6, under=None, fine=True):
    """A rubber plant leaf: two flat sides, a midrib that tapers, ribs that taper too. under: the turned edge that shows the back."""
    l = Set(FICUS, base, tip, bend, right, left); h = l.halves(); o = f_(l.whole(), c[1]) + f_(h[1], c[0]); L = l.L
    for q in (1, -1):
        d = ""; e = l.k[q]
        if e < .25: continue
        for i in range(n):
            y = .07 + .74 * i / (n - 1); x = l.edge(min(y + .1, .96)) * .86; a, b, z = l.at(0, y), l.at(q * e * x * .5, y + .038), l.at(q * e * x, y + .1); w = .0085 * (1 - .4 * i / n)
            d += curve([l.at(0, y - w), l.at(q * e * x * .5, y + .038 - w * .7), z]) + curve([z, l.at(q * e * x * .5, y + .038 + w * .7), l.at(0, y + w)], False) + "Z"
        o += f_(d, vein[0 if q == 1 else 1])
        if fine:
            z = ""
            for i in range(n * 2):
                y = .08 + .74 * i / (2 * n - 1); x = l.edge(min(y + .1, .96)) * .8; z += curve([l.at(q * e * x * .16, y + .014 + .74 / (4 * n)), l.at(q * e * x * .55, y + .043 + .74 / (4 * n)), l.at(q * e * x, y + .096 + .74 / (4 * n))])
            o += l_(z, mix(c[0 if q == 1 else 1], "#000000", .3), 1) + l_(curve([l.at(q * e * l.edge(y) * .955, y) for y in (.1, .2, .3, .4, .5, .6, .7, .8)]), mix(c[0 if q == 1 else 1], "#FFFFFF", .3), 1.6)
    w = rib / 2 / L; ys = [i / 10 * .97 for i in range(11)]
    o += f_(curve([l.at(w * (1 - y * .85), y * l.end) for y in ys]) + curve([l.at(-w * (1 - y * .85), y * l.end) for y in ys][::-1], False) + "Z", vein[2])
    return o

def scene(ground=BLOOM, S=1000):
    m = press(26, 26, S - 26, S * 3); W = lambda b, t, **k: Swiss(b, t, m=m, **k)
    A = [(W((300, 150), (5, 400), bend=.14, right=1.1, left=1.05), "l", 0),
         (W((548, 100), (345, 452), bend=.1, right=1.1, left=1.05), "l", 0),
         (W((735, 118), (660, 520), bend=-.06, right=.98, left=.98), "l", 1),
         (W((852, 140), (1000, 520), bend=-.14, right=.85, left=.98), "d", 1),
         (W((205, 500), (45, 830), bend=.16, right=.95, left=.9), "l", 0)]
    o = f'<rect width="{S}" height="{S}" fill="{ground}"/>' + folded(A); D = mix(ground, "#8A3B00", .38); p = fluted(128, 88, 190, WATER, 690, 972, False, 30); o += shadow(690, 960, 104, D) + shadow(376, 975, 62, D) + p.back
    # stalks start on the middle of their parent and leave along it, so every joint swells and none shows a seam
    o += stem([(655, 668), (640, 600), (800, 640), (852, 140)], 30, 9, side=1)
    o += stem([(655, 668), (668, 560), (752, 480), (735, 118)], 30, 9, side=1)
    o += stem([(664, 720), (640, 640), (590, 420), (548, 100)], 34, 9, side=-1)
    o += stem([(668, 740), (640, 640), (350, 600), (300, 150)], 36, 9, side=-1)
    o += stem([(690, 800), (670, 690), (270, 720), (205, 500)], 40, 9, side=-1)
    o += stem([(694, 800), (690, 750), (672, 720), (658, 660)], 56, 34, side=1)
    o += joint(688, 770, 52, -14) + joint(676, 716, 42, -18) + root([(704, 762), (760, 740), (792, 790), (800, 872)], 10) + p.front
    # the rubber plant
    x = 372; V = (ground, ground, ground); p = faceted(84, 56, 128, "#fff", 376, 985, False); o += p.back
    o += rubber((388, 742), (560, 560), -.1, (LEAF, FERN), V, left=1.1, right=1)
    o += rubber((372, 800), (205, 690), .1, (FERN, LEAF), V, left=1.0, right=1.1)
    o += stem([(376, 880), (366, 800), (392, 760), (384, 640)], 17, 8, side=1, lit=MOSS)
    o += rubber((384, 700), (300, 478), .08, (FERN, MOSS), V, left=1.25, right=1.1)
    o += rubber((380, 822), (540, 792), -.22, (FERN, LEAF), V, left=1.1, right=.7)
    o += p.front
    return o

def poster(ground=BLOOM, w=1000, h=1414):
    """The same two plants grown taller, the name across the foot of the sheet."""
    m = press(38, 38, w - 38, h * 3); W = lambda b, t, **k: Swiss(b, t, m=m, **k); V = (ground,) * 3
    A = [(W((520, 330), (300, 720), bend=.12, right=1.05, left=1.0), "l", 0),
         (W((262, 150), (30, 480), bend=.12, right=1.1, left=1.1), "l", 1),
         (W((560, 118), (690, 520), bend=-.1, right=1.05, left=1.1), "l", 0),
         (W((842, 150), (985, 590), bend=-.12, right=.9, left=1.05), "d", 1),
         (W((800, 560), (950, 900), bend=-.14, right=.9, left=.95), "l", 0),
         (W((190, 610), (52, 960), bend=.14, right=.95, left=.9), "l", 0)]
    o = f'<rect width="{w}" height="{h}" fill="{ground}"/>' + folded(A); D = mix(ground, "#8A3B00", .38); x, y = 640, 1062; o += shadow(x, 1231, 108, D) + shadow(330, 1243, 66, D); p = fluted(132, 92, 192, WATER, x, 1244, False, 30); o += p.back
    for P, a, e in (([(x - 14, y - 190), (x - 10, y - 330), (870, 520), (842, 150)], 32, 1), ([(x - 14, y - 190), (x - 40, y - 420), (600, 420), (560, 118)], 34, -1), ([(x - 8, y - 150), (x + 20, y - 290), (850, 760), (800, 560)], 32, 1),
                    ([(x - 14, y - 170), (x - 50, y - 330), (560, 640), (520, 330)], 32, -1), ([(x - 14, y - 150), (x - 80, y - 420), (330, 560), (262, 150)], 34, -1), ([(x - 6, y - 60), (x - 50, y - 220), (260, 900), (190, 610)], 38, -1)): o += stem(P, a, 9, side=e)
    o += stem([(x + 6, y + 8), (x + 10, y - 60), (x - 22, y - 90), (x - 14, y - 190)], 58, 38, side=1) + joint(x + 2, y - 36, 52, -8) + joint(x - 8, y - 92, 44, -10) + joint(x - 13, y - 140, 40, 0) + root([(x + 12, y - 70), (x + 70, y - 96), (x + 112, y - 30), (x + 118, y + 60)], 10) + root([(x - 28, y - 50), (x - 66, y - 60), (x - 92, y - 26), (x - 96, y + 24)], 9) + p.front
    c = 330; p = faceted(88, 60, 134, "#fff", c, 1254, False); o += p.back
    o += rubber((c + 14, 1010), (c + 176, 800), -.1, (LEAF, FERN), V, left=1.1) + rubber((c - 4, 1040), (c - 190, 900), .1, (FERN, LEAF), V, right=1.1)
    o += rubber((c + 22, 880), (c + 116, 690), -.08, (FERN, LEAF), V, left=.6, right=1.1)
    o += stem([(c, 1130), (c - 10, 1040), (c + 26, 960), (c + 14, 800)], 18, 8, side=1, lit=MOSS)
    o += rubber((c + 14, 880), (c - 66, 640), .08, (FERN, MOSS), V, left=1.25, right=1.1) + rubber((c + 6, 1080), (c + 186, 1050), -.22, (FERN, LEAF), V, left=1.1, right=.7) + rubber((c - 2, 1100), (c - 150, 1110), .2, (MOSS, FERN), V, left=1.05, right=.6)
    l = Set([(0, 0), (.06, .04), (.09, .2), (.06, .5), (.02, .8), (0, 1)], (c + 15, 806), (c + 34, 700), .06); o += f_(l.whole(), "#fff")
    o += p.front
    d = json.load(open(os.path.join(HERE, "indoor_outlines.json")))["word"]; b = box_(d); k = (w - 76) / (b[2] - b[0])
    return o + f'<path fill="#fff" transform="translate({38 - b[0] * k:.2f} {h - 38 - b[3] * k:.2f}) scale({k:.4f})" d="{d}"/>'

def box_(d):
    """The box round a path of absolute M, L, H, V, C and Z, by its points."""
    X, Y = [], []
    for op, a in re.findall(r"([MLHVC])([^MLHVCZ]*)", d):
        v = [float(q) for q in re.findall(r"-?\d*\.?\d+", a)]
        if op == "H": X += v
        elif op == "V": Y += v
        else: X += v[::2]; Y += v[1::2]
    return min(X), min(Y), max(X), max(Y)

def field(w=1000, h=830):
    """The print of the scarf: the crown alone, pressed against three sides, its stem running off the fourth."""
    m = press(20, 20, w - 20, h * 3, 60); W = lambda b, t, **k: Swiss(b, t, m=m, **k)
    A = [(W((262, 140), (10, 400), bend=.14, right=1.1, left=1.1), "l", 0), (W((520, 96), (400, 470), bend=.1, right=1.1, left=1.05), "l", 1),
         (W((770, 130), (985, 420), bend=-.14, right=1.05, left=1.1), "l", 0), (W((210, 480), (60, 790), bend=.14, right=.95, left=.95), "d", 1),
         (W((800, 480), (950, 800), bend=-.14, right=.95, left=1.0), "l", 0)]
    o = crown(A, veins=1.0, step=.62); x = 560
    for P, k, e in (([(x, 640), (x + 6, 520), (770, 400), (770, 130)], 32, 1), ([(x, 640), (x - 10, 480), (530, 360), (520, 96)], 34, -1), ([(x, 650), (x - 20, 520), (270, 420), (262, 140)], 34, -1),
                    ([(x + 4, 720), (x + 20, 600), (780, 640), (800, 480)], 34, 1), ([(x + 2, 740), (x - 20, 620), (230, 680), (210, 480)], 36, -1)): o += stem(P, k, 9, side=e)
    return o + stem([(x + 8, h), (x + 12, h - 60), (x - 4, 720), (x, 630)], 54, 38)

if __name__ == "__main__":
    for n, f, w, h in (("square", scene, 1000, 1000), ("poster", poster, 1000, 1414)):
        open(f"{OUT}plants-{n}.svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">{f()}</svg>\n')
