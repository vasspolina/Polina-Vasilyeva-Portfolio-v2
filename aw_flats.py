"""Alexander Wang bodywear: eight packs in two flat inks, laid open and folded up.

Every panel is drawn once, in hundredths of an inch. The flats set the panels side by side as they are cut; the two groups
project the same panels onto folded packs (orthographic, so the art stays exact vector). All type is AW Chinatown Grotesque,
all words come from the packs that exist (aw_art.py), the garments from aw_garments.json.

    python3 aw_flats.py      # writes assets/alexander-wang/flats/*.svg and projects/alexander-wang-packs.html
"""
import json, math, os, random, re
import aw_art as A
R, B, W = A.RED, A.BLUE, "#fff"
HERE = A.HERE; OUT = os.path.join(HERE, "assets/alexander-wang/flats")
at = A.at
CAP = .701
G = json.load(open(os.path.join(HERE, "aw_garments.json")))

# ---------- type ----------
def ct(s, cx, cy, width=None, cap=None, c=B, rot=0, w="Bold"):
    """A line centred on cx, cy by its ink and its capitals, as large as width and cap allow."""
    d, lo, hi = A._run(s, w, 100); z = min(100 * width / (hi - lo) if width else 9e9, cap / CAP if cap else 9e9)
    d, lo, hi = A._run(s, w, z)
    if width and hi - lo > width: z *= width / (hi - lo)
    return at(round(cx, 2), round(cy, 2), A.text(s, 0, z * CAP / 2, z, w, c, "m"), rot)
def lt(s, x, y, size, c=B, w="Bold", a="s"): return A.text(s, x, y, size, w, c, a)
def para(ls, x, y, size, c=B, lead=1.34, a="s", w="Medium"): return A.lines(ls, x, y, size, lead, a, w, c)
def two(s, cx, cy, width, c=(R, B)):
    """A word with its letters in turn in the two inks."""
    d, lo, hi = A._run(s, "Bold", 100); z = 100 * width / (hi - lo); d, lo, hi = A._run(s, "Bold", z); z *= width / (hi - lo); d, lo, hi = A._run(s, "Bold", z); o = ""; n = 0
    for i, ch in enumerate(s):
        o += A.text(ch, cx - (hi - lo) / 2 + A._run(s[:i + 1], "Bold", z)[2] - lo, cy + z * CAP / 2, z, "Bold", c[n % 2], "e"); n += 1
    return o

# ---------- shapes ----------
rect = lambda x, y, w, h, f, e="": f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{f}"{e}/>'
circ = lambda x, y, r, f, e="": f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{f}"{e}/>'
ell = lambda rx, ry, f: f'<ellipse rx="{rx}" ry="{ry}" fill="{f}"/>'
def burst(rx, ry, n, deep, f):
    p = [((rx - (i % 2) * deep) * math.cos(math.pi * i / n), (ry - (i % 2) * deep) * math.sin(math.pi * i / n)) for i in range(2 * n)]
    return f'<path fill="{f}" d="M' + "L".join(f"{x:.1f} {y:.1f}" for x, y in p) + 'z"/>'
def letter_a(cx, cy, h, c):
    return at(cx, cy, A.text("a", 0, h / 2, h / .565, "Bold", c, "m"))

OUTER = {"short sleeve crewnecks": (1, 4, 5, 6, 7, 8, 9, 10, 11, 3), "long sleeve crewnecks": (1, 4, 5, 6, 7, 8, 9, 10, 11, 3), "classic racer tanks": (1, 2, 3, 4, 5, 6, 7, 8),
         "classic tanks": (1, 2, 3, 4, 5, 6, 7, 8), "thongs": (0, 3, 4, 5, 6, 7), "triangle bralettes": (0, 3, 4, 1)}
def ring(L):
    """Joins open lines end to end into one closed shape."""
    L = [list(l) for l in L]; o = L.pop(0)
    while L:
        e = o[-1]; i, r = min(((i, r) for i in range(len(L)) for r in (0, 1)), key=lambda q: math.dist(e, L[q[0]][-q[1]]))
        l = L.pop(i); o += l[::-1] if r else l
    return o
def solid(name, cx, cy, w=None, h=None, f=B, line=W, inside=R, sw=3, edge=None, rot=0, word=True):
    """A garment printed solid: seams in the paper, the inside of the neck in the second ink, a white waistband with its stripes."""
    a, s, C = G[name]; X = [p[0] for l in a for p in l]; Y = [p[1] for l in a for p in l]; mx, my = (min(X) + max(X)) / 2, (min(Y) + max(Y)) / 2
    k = min(w / (max(X) - min(X)) if w else 9e9, h / (max(Y) - min(Y)) if h else 9e9)
    d = lambda L, z="": "".join("M" + "L".join(f"{(u - mx) * k:.1f} {(v - my) * k:.1f}" for u, v in l) + z for l in L)
    st = lambda L, c, t, e="": f'<path fill="none" stroke="{c}" stroke-width="{t:.2f}"{e} d="{d(L)}"/>' if L else ""
    body = C["body"] if "body" in C else [ring([a[i] for i in OUTER[name]])]
    o = ""
    if name == "triangle bralettes": straps = a[7:11] + a[15:]; band = [ring([a[1], a[5], a[2], a[6]])]
    else: straps = []; band = C.get("band", [])
    allb = d(body, "z") + d(band, "z")
    if edge: o += f'<path fill="{edge[0]}" stroke="{edge[0]}" stroke-width="{edge[1]}" d="{allb}"/>' + st(straps, edge[0], edge[1])
    o += st(straps, f, sw * 1.5) + f'<path fill="{f}" d="{d(body, "z")}"/>'
    if "crew" in name or "tanks" in name: o += f'<path fill="{inside}" stroke="{line}" stroke-width="{sw}" d="{d([a[0] + a[1][::-1]], "z")}"/>'
    o += st(s, line, sw * .8) + st(C["stitch"][1 if "band" in C and len(C["stitch"]) > 1 else 0:], line, sw * .7, f' stroke-dasharray="{sw * 2.4:.1f} {sw * 2:.1f}"')
    if band:
        o += f'<path fill="#fff" stroke="{f if f != W else B}" stroke-width="{sw * .8:.1f}" d="{d(band, "z")}"/>'
        for c, n in ((R, "red"), (B, "blue")): o += st(C.get(n), c, 2.6 * k)
        if word and "word" in C: o += A.wordmark((C["word"][0] - mx) * k, (C["word"][1] - my) * k, C["word"][2] * k, R if f == R else B)
    return at(cx, cy, f'<g stroke-linejoin="round" stroke-linecap="butt">{o}</g>', rot)

def dancer(x, y, k=1):
    """A long sleeve crewneck and boxer briefs, jumping. Ribs follow the sleeves."""
    def tube(d, w, c, n):
        o = f'<path d="{d}" stroke="{W}" stroke-width="{w + 12}"/><path d="{d}" stroke="{c}" stroke-width="{w}"/>'
        for i in range(n):
            q = w - (i + 1) * w / (n + .5); o += f'<path d="{d}" stroke="{W}" stroke-width="{q + 2.6:.1f}"/><path d="{d}" stroke="{c}" stroke-width="{max(q - 2.6, 0):.1f}"/>'
        return o
    s = '<g fill="none" stroke-linejoin="round">'
    s += tube("M58 -92C120 -96 128 -20 186 -34C214 -42 226 -72 232 -104", 62, B, 3)
    s += '<g class="wave">' + tube("M-58 -92C-122 -98 -142 -150 -146 -250", 62, B, 3) + f'<path stroke="{W}" stroke-width="4" d="M-180-236L-112-240"/></g>'
    s += f'<path fill="{B}" d="M-52-126C-26-104 26-104 52-126C80-118 92-96 92-62L84 104Q0 126-84 104L-92-62C-92-96-80-118-52-126z"/>'
    s += f'<path stroke="{W}" stroke-width="2.6" d="' + "".join(f"M{u * .98:.0f} {-88 + abs(u) * .0 - (4 if abs(u) > 40 else -6)}L{u * .9:.0f} {113 - abs(u) * .09:.0f}" for u in range(-78, 79, 13)) + '"/>'
    s += f'<path fill="{R}" stroke="{W}" stroke-width="5" d="M-52-126C-30-138 30-138 52-126C30-100-30-100-52-126z"/><path stroke="{W}" stroke-width="5" d="M-64-122C-36-88 36-88 64-122"/>'
    s += f'<path stroke="{W}" stroke-width="4" d="M202-88L264-82"/>'
    s += (f'<path fill="{R}" stroke="{W}" stroke-width="6" d="M-86 132H86L112 196C136 222 168 236 200 242L172 322C120 316 62 296 22 252C4 290-22 334-48 364L-128 322C-106 286-90 220-86 132z"/>'
          f'<path stroke="{W}" stroke-width="3.4" d="M-24 158C-30 206-14 236 22 252M26 158C34 196 34 226 22 252M182 236L156 314M-120 308L-42 348"/>')
    s += f'<path fill="{W}" stroke="{R}" stroke-width="4" d="M-88 108Q0 130 88 108L90 150Q0 172-90 150z"/><path stroke="{R}" stroke-width="4" d="M-88 117Q0 139 88 117"/><path stroke="{B}" stroke-width="4" d="M-88 124Q0 146 88 124"/></g>'
    return at(x, y, f'<g transform="scale({k})">{s}<path fill="{B}" transform="translate(0 154)" d="{_bw(150, .0016)}"/></g>', 5)
def _bw(w, c):
    d, lo, hi = A._run("alexanderwang", "Bold", 100); z = 100 * w / (hi - lo); d, lo, hi = A._run("alexanderwang", "Bold", z); q = (lo + hi) / 2
    return _shift(A._bend(d, -c, q), -q)
def _shift(d, dx):
    return re.sub(r"(-?[\d.]+) (-?[\d.]+)", lambda m: f"{float(m[1]) + dx:.2f} {m[2]}", d)

def small(ls, x, y, width, c=B, lead=1.34, a="s", most=99):
    """Lines of small print as large as the width allows."""
    z = most
    for _ in range(3): z = min(z, z * width / max(A._run(l, "Medium", z)[2] - A._run(l, "Medium", z)[1] for l in ls))
    return A.lines(ls, x, y + z * CAP, z, lead, a, "Medium", c)
WARN = ["WARNING: to avoid danger of suffocation", "keep this bag away from babies and children.", "Do not use in cribs, beds, carriages, or", "play pens. This bag is not a toy."]
MADE = ["bodywear is made from", "HI-FIBER micro ribbed", "cotton and packed with", "DAILY VAL-U."]
FIT = ["bodywear is pre-shrunk", "with a universal fit to", "keep them looking good", "wear after wear."]
def bars(x, y, w, h, c=B): return A.barcode(x, y, w, h).replace(B, c)
def facts(x, y, w, size, step, c):
    o = lt("BODYWEAR FACTS", x, y, size, c) + lt("3 servings per package", x, y + size * 1.5, size, c, "Medium"); y += size * 1.5 + step * .55
    for i, f in enumerate(A.FACTS):
        o += rect(x, y + i * step, w, size * .11, c) + lt(f, x, y + i * step + step * .5 + size * .36, size, c, "Medium") + lt("100%", x + w, y + i * step + step * .5 + size * .36, size, c, "Medium", "e")
    return o + rect(x, y + 5 * step, w, size * .11, c)

# ---------- panels: name -> (w, h, art) ----------
P = {}
def panel(n, w, h, *s): P[n] = (w, h, "".join(s))

def oval(s1, s2, cx, cy, rx, ry, rot, w1, w2, cap=78, rim=46, deep=28, gap=.3):
    """A white oval in a whole burst, every point inside the panel; two lines are set close, gap in capitals of the second."""
    fit = lambda s, w: min(cap, CAP * 100 * w / (A._run(s, "Bold", 100)[2] - A._run(s, "Bold", 100)[1]))
    if s2: a, b = fit(s1, w1), fit(s2, w2); t = a + b + b * gap; words = ct(s1, 0, (a - t) / 2, w1, cap, R) + ct(s2, 0, (t - b) / 2, w2, cap, B)
    else: words = ct(s1, 0, 0, w1, cap, B)
    return at(cx, cy, burst(rx + rim, ry + rim, 26, deep, B) + ell(rx, ry, W) + words, rot)
# V-neck bralettes, 5.45 x 2.7 x 6.5
panel("v-front", 545, 650, rect(0, 0, 545, 650, R), oval("V-NECK", "BRALETTES", 272.5, 184, 208, 112, -14, 290, 340, 66), solid("v-neck bralettes", 272.5, 468, 236, None, B, W, R, 3.4, (W, 16)), ct("MICRO RIBBED", 272, 613, 400, None, W))
panel("v-side", 270, 650, rect(0, 0, 270, 650, R), ct("MICRO RIBBED", 74, 325, 560, 60, W, -90), ct("3 SERVINGS PER PACKAGE", 140, 325, 560, 40, W, -90), rect(180, 0, 90, 650, B), ct("HI-FIBER", 225, 325, 560, 54, W, -90))
panel("v-top", 545, 270, rect(0, 0, 545, 270, R), oval("bodywear", "", 272.5, 135, 206, 74, -8, 330, None, 56))
panel("v-bottom", 545, 270, rect(0, 0, 545, 270, R), oval("VAL-U", "PACKED", 272.5, 135, 206, 74, -8, 250, 280, 48))

# long sleeve crewnecks, 9.75 x 8.25 x 2.69, lying
star = lambda x, y, c, r=52: at(x, y, burst(r, r, 12, r * .22, c) + ct("100%", 0, 0, r * 1.36, None, W), -12)
panel("l-front", 975, 825, rect(0, 0, 975, 825, W), lt("LONG", 56, 174, 148, B), lt("SLEEVE", 56, 286, 102, R), ct("CREWNECKS", 311, 376, 510, None, B),
      "".join(lt(s.upper(), 196, 506 + i * 61, 47, (R, B)[i % 2]) for i, s in enumerate(A.FACTS)),
      star(112, 500, R), star(112, 620, B), star(112, 740, R), dancer(752, 428, .86))
panel("l-wall", 975, 269, rect(0, 0, 975, 269, W), two("VAL-U", 487.5, 134.5, 900))
panel("l-end", 825, 269, rect(0, 0, 825, 269, W), two("VAL-U", 412.5, 134.5, 760, (B, R)))

# triangle bralettes, 5.45 x 2.7 x 6.5
tri = lambda c=W: lt("Triangle", 36, 92, 74, c) + lt("Bralettes", 36, 166, 74, c)
panel("t-front", 545, 650, rect(0, 0, 545, 650, R), tri(), solid("triangle bralettes", 272, 386, 380, None, W, R, B, 4), ct("micro ribbed", 272, 592, 473, None, W))
panel("t-left", 270, 650, rect(0, 0, 270, 650, R), ct("micro ribbed", 78, 325, 560, None, W, -90), rect(140, 36, 94, 578, W), ct("100% cotton", 187, 325, 500, 44, B, -90))
panel("t-right", 270, 650, rect(0, 0, 270, 650, R), ct("micro ribbed", 78, 325, 560, None, W, -90), rect(140, 340, 94, 274, W), at(187, 477, bars(-120, -32, 240, 64), -90), at(142, 314, small(FIT, 0, 0, 278, W, 1.5), -90))
panel("t-back", 545, 650, rect(0, 0, 545, 650, R), tri(), facts(36, 238, 473, 24, 46, W), ct("micro ribbed", 272, 592, 473, None, W))
panel("t-top", 545, 270, rect(0, 0, 545, 270, R), tri())
panel("t-bottom", 545, 270, rect(0, 0, 545, 270, R), ct("micro ribbed", 272, 135, 473, None, W))

# classic tanks, polybag 8 x 9.5: the waistband as a sea
def sea(w, h):
    f = lambda y, c: f'<path fill="{c}" d="M0 {y}C{w * .22} {y + 128} {w * .62} {y + 150} {w} {y - 50}V{h}H0z"/>'
    return "".join(f(y, c) for y, c in ((604, B), (656, W), (682, R), (734, W), (760, B)))
panel("k-front", 800, 950, rect(0, 0, 800, 950, W), rect(0, 0, 800, 82, R), "".join(letter_a(50 + i * 70, 41, 36, W) for i in range(11)),
      ct("TANKS", 400, 190, 736, None, B), ct("CLASSIC", 220, 322, 376, None, R), solid("classic tanks", 462, 524, None, 372, B, W, R, 4.4, (W, 18), 24), sea(800, 950),
      at(694, 560, circ(0, 0, 84, R) + ct("100%", 0, -17, 118, None, W) + ct("cotton", 0, 21, 108, None, W)),
      at(36, 604, small(FIT, 0, 0, 226, B, 1.5), -90), A.lockup(606, 872, 250, W, W))

# classic briefs, half gallon carton 3.75 x 3.75 x 7.75
def strip(h): return rect(76, 0, 64, h, B) + rect(155.5, 0, 64, h, R) + rect(235, 0, 64, h, B)
trio = lambda y, w=104: "".join(solid("briefs", x, y, w, None, c, W, R, 1.8, (W, 12), word=False) for x, c in ((70, B), (305, B), (187.5, R)))
panel("b-front", 375, 775, rect(0, 0, 375, 775, W), strip(775), trio(118, 132), rect(20, 196, 335, 190, W, f' stroke="{R}" stroke-width="5"'), ct("CLASSIC", 187.5, 250, 288, None, B), ct("BRIEFS", 187.5, 334, 288, None, R), rect(0, 640, 375, 135, W), A.lockup(187.5, 668, 300))
panel("b-side", 375, 775, rect(0, 0, 375, 775, W), ct("3 SERVINGS", 187.5, 62, 311, None, B), ct("PER PACKAGE", 187.5, 108, 311, None, R), ct("MICRO RIBBED", 187.5, 150, 311, None, B), at(0, 196, trio(44, 92)),
      rect(32, 330, 311, 214, "none", f' stroke="{B}" stroke-width="3"'), small(MADE + FIT, 50, 346, 275, B, 1.36), ct("100% COTTON", 187.5, 600, 311, None, R), bars(32, 648, 311, 90))
panel("b-roof", 375, 293, rect(0, 0, 375, 293, W), strip(293), circ(187.5, 158, 98, W), circ(187.5, 158, 88, R), ct("DAILY", 187.5, 138, 118, None, W), ct("VAL-U", 187.5, 180, 132, None, W))
panel("b-fin", 375, 50, rect(0, 0, 375, 50, W), strip(50))

# boxer briefs, striped bag
N = 10
def bag(l1, l2, m1, m2):
    w, h = 620, 1000; s = w / (2 * N + 1)
    return (rect(0, 0, w, h, W) + "".join(rect(i * 2 * s, 0, s, h, R) for i in range(N + 1))
            + "".join(at(310, y, rect(-212, -102, 424, 204, W, f' stroke="{R}" stroke-width="8"') + ct(a, 0, -42, 340, 62, R) + ct(b, 0, 44, 340, 62, R), -9) for y, a, b in ((228, l1, l2), (806, m1, m2)))
            + solid("boxer briefs", 310, 516, 430, None, B, W, R, 4.4, (W, 24), -9))
panel("x-front", 620, 1000, bag("BOXER", "BRIEFS", "100%", "COTTON"))
panel("x-back", 620, 1000, bag("100%", "COTON", "BOXER", "BRIEFS"))
panel("x-side", 180, 1000, rect(0, 0, 180, 1000, W), "".join(rect(i * 2 * 180 / 7, 0, 180 / 7, 1000, R) for i in range(4)))
panel("x-top", 620, 180, rect(0, 0, 620, 180, R), ct("bodywear", 310, 90, 500, None, W))

# classic thongs, a large tag
CLOUD = ((-206, 20, 92), (-120, -62, 100), (6, -92, 118), (132, -50, 106), (214, 30, 88), (128, 82, 92), (4, 92, 104), (-122, 86, 88))
def cloud():
    o = "".join(circ(x, y, r, W) for x, y, r in CLOUD) + rect(-170, -60, 340, 150, W)
    arc = lambda x, y, r, a, b: f'M{x + r * math.cos(math.radians(a)):.1f} {y + r * math.sin(math.radians(a)):.1f}A{r} {r} 0 0 1 {x + r * math.cos(math.radians(b)):.1f} {y + r * math.sin(math.radians(b)):.1f}'
    return o + f'<path fill="none" stroke="{R}" stroke-width="5" stroke-linecap="round" d="{arc(-120, -62, 100, 128, 222)}{arc(132, -50, 106, 318, 412)}{arc(-122, 86, 88, 20, 96)}{arc(128, 82, 92, 84, 168)}"/>'
def tag():
    w = 760; x, y, z = 116, 918, 21.5
    return (rect(0, 0, w, 1060, R) + ct("100%", 380, 158, 500, None, W) + at(380, 428, f'<g transform="scale(.9)">{cloud()}</g>') + solid("thongs", 380, 424, 280, None, B, W, R, 3.6)
            + ct("COTTON", 380, 694, 636, None, W) + ct("CLASSIC THONGS", 380, 802, 636, None, W) + rect(92, 880, 576, 136, "none", f' stroke="{W}" stroke-width="4"') + small(WARN, 380, 901, 530, W, 1.36, "m") + circ(380, 54, 20, W))
panel("g-front", 760, 1060, tag())

# classic racer tanks, cereal box 8.25 x 2.69 x 9.75: cereal rings
def rings(w, h, seed, keep, n=150, inks=(R, W), sizes=(17, 24, 32, 44)):
    q = random.Random(seed); D = []; o = ""
    for z in sorted((q.choice(sizes) for _ in range(n)), reverse=True):
        for _ in range(60):
            x, y = q.uniform(-10, w + 10), q.uniform(-10, h / 2 + 10)
            pts = [(x, y), (w - x, h - y)]
            if y + z > h / 2 - 2 or any(a - z < x < c + z and b - z < y < d + z for a, b, c, d in keep) or any(math.hypot(x - u, y - v) < z + r + 7 for u, v, r in D): continue
            D.append((x, y, z)); c = inks[len(D) % 2]
            for u, v in pts: o += f'<circle cx="{u:.1f}" cy="{v:.1f}" r="{z * .68:.1f}" fill="none" stroke="{c}" stroke-width="{z * .64:.1f}"/>'
            break
    return o
half = lambda: A.lockup(412.5, 34, 450, W, W) + ct("Classic", 412.5, 178, 262, None, W) + rect(44, 222, 737, 138, W) + ct("Racer Tanks", 412.5, 291, 648, None, R) + ct("micro ribbed", 412.5, 405, 400, None, W)
panel("r-front", 825, 975, rect(0, 0, 825, 975, B), rings(825, 975, 11, ((172, 18, 653, 136), (264, 136, 561, 222), (44, 222, 781, 360), (200, 372, 625, 440))), half(), at(825, 975, half(), 180))
col = lambda: ct("Classic", 134.5, 50, 150, None, B) + ct("Racer Tanks", 134.5, 96, 221, None, R) + solid("classic racer tanks", 134.5, 246, None, 230, B, W, R, 2.8) + ct("3 servings per package", 134.5, 398, 221, None, R) + ct("100% cotton", 134.5, 434, 221, None, B)
panel("r-side", 269, 975, rect(0, 0, 269, 975, W), col(), at(269, 975, col(), 180))
panel("r-top", 825, 269, rect(0, 0, 825, 269, B), A.lockup(412.5, 62, 620, W, W))

# short sleeve crewnecks, the same box in red and white: sunrise ribs
def rays(w, h, cx, cy, n, c):
    r = w + h; return "".join(f'<path fill="{c}" d="M{cx} {cy}L{cx + r * math.cos(2 * math.pi * i / n):.1f} {cy + r * math.sin(2 * math.pi * i / n):.1f}L{cx + r * math.cos(2 * math.pi * (i + .5) / n):.1f} {cy + r * math.sin(2 * math.pi * (i + .5) / n):.1f}z"/>' for i in range(n))
panel("s-front", 825, 975, rect(0, 0, 825, 975, W), rays(825, 975, 412.5, 590, 30, R), circ(412.5, 590, 292, W), solid("short sleeve crewnecks", 412.5, 590, None, 430, B, W, R, 4.6), rect(0, 0, 825, 268, B), ct("SHORT SLEEVE", 412.5, 92, 730, None, W), ct("CREWNECKS", 412.5, 192, 730, None, W),
      rect(0, 905, 825, 70, B), ct("ALL DAY EVERY DAY!", 412.5, 940, 600, None, W))
panel("s-side", 269, 975, rect(0, 0, 269, 975, B), ct("CREWNECKS", 88, 487, 880, None, W, -90), ct("PACKED WITH 100% FRESH!", 202, 487, 880, None, W, -90))
panel("s-top", 825, 269, rect(0, 0, 825, 269, B), ct("TREAT YOUR", 412.5, 90, 560, None, W), ct("BODY RIGHT!", 412.5, 178, 560, None, W))

# ---------- laid open ----------
_id = [0]
def put(n, x, y, r=0):
    w, h, s = P[n]; _id[0] += 1; i = f"c{_id[0]}"
    return at(x, y, f'<clipPath id="{i}"><path d="M0 0H{w}V{h}H0z"/></clipPath><g clip-path="url(#{i})">{s}</g>', r)
def line(d, c=R, w=4.5, f="none", dash=""): return f'<path fill="{f}" stroke="{c}" stroke-width="{w}" stroke-linejoin="round"{dash} d="{d}"/>'
# the few drawings that move do it in held steps, two or three drawings a second
CSS = """.wave{transform-origin:-58px -92px;animation:w 1.5s steps(1) infinite}@keyframes w{0%,50%{transform:none}25%,75%{transform:rotate(-15deg)}}
.pop{animation:p 2.4s steps(1) infinite}@keyframes p{0%{transform:translateY(var(--h)) scale(.9)}12%{transform:translateY(calc(var(--h)*.45)) rotate(-10deg)}24%{transform:none}44%{transform:translateY(-14px) rotate(12deg)}60%{transform:translateY(calc(var(--h)*.5)) rotate(20deg)}74%{transform:translateY(var(--h)) scale(.9)}}
@media (prefers-reduced-motion:reduce){.wave,.pop{animation:none}}"""
def sheet(w, h, s, m=4): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-m} {-m} {w + 2 * m} {h + 2 * m}" width="{w + 2 * m}" height="{h + 2 * m}">' + (f"<style>{CSS}</style>" if "class=" in s else "") + s + "</svg>"

def flats():
    F = {}
    F["v-neck-bralettes"] = (815, 1420, put("v-side", 0, 350) + put("v-front", 270, 350) + put("v-bottom", 270, 1000)
        + line("M0 350V250L26 160H244L270 250M270 350V80Q270 0 350 0H735Q815 0 815 80V350M270 80H815M0 350H815M0 350V1000M815 350V1270M0 1000L26 1180H244L270 1000M270 1270V1340Q270 1420 350 1420H735Q815 1420 815 1340V1270"))
    x, y = 269, 269
    F["long-sleeve-crewnecks"] = (1513, 1363, at(x + 975, 269, put("l-wall", 0, 0), 180) + put("l-front", x, y) + put("l-wall", x, y + 825) + at(269, y, put("l-end", 0, 0), 90) + at(x + 975, y + 825, put("l-end", 0, 0), -90)
        + line(f"M{x} 0H{x + 975}V1363H{x}zM0 {y}H1513V{y + 825}H0z", B))
    F["triangle-bralettes"] = (1630, 1190, put("t-top", 270, 0) + put("t-left", 0, 270) + put("t-front", 270, 270) + put("t-right", 815, 270) + put("t-back", 1085, 270) + put("t-bottom", 270, 920)
        + line("M1085 270V920", W, 5, "none", ' stroke-dasharray="17 12"'))
    F["classic-tanks"] = (800, 950, put("k-front", 0, 0) + line("M0 0H800V950H0z", B))
    X = 46
    roof = lambda x: f"M{x} 343L{x + 187.5} 50L{x + 375} 343"
    F["classic-briefs"] = (X + 750, 1310, put("b-fin", X, 0) + put("b-roof", X, 50) + put("b-front", X, 343) + put("b-side", X + 375, 343) + line(roof(X + 375), B, 3) + ct("shake well", X + 562.5, 226, 150, None, R) + ct("before opening", X + 562.5, 262, 196, None, R)
        + line(f"M{X} 0H{X + 750}V1118L{X + 740} 1310H{X + 385}L{X + 375} 1118L{X + 365} 1310H{X + 10}L{X} 1118V1094L0 1070V367L{X} 343zM{X} 343V1118H{X + 750}M{X + 375} 0V1118M{X} 343H{X + 750}M{X} 50H{X + 750}", B, 4))
    zig = lambda w, n=21: "M0 1000V0" + "".join(f"L{(i + .5) * w / n:.1f} {26 if i % 2 == 0 else 26}L{(i + 1) * w / n:.1f} 0" for i in range(n)) + f"V1000z"
    def b(n, x, y, r): return at(x, y, f'<clipPath id="{n}z"><path d="{zig(620)}"/></clipPath><g clip-path="url(#{n}z)">{P[n][2]}</g>' + line(zig(620), R, 4.5), r)
    pops = "".join(f'<g transform="translate({x} {y})"><g class="pop" style="--h:{h}px;animation-delay:{t}s">' + solid("boxer briefs", 0, 0, 128, None, c, W, R if c == B else B, 2, None, q, False) + "</g></g>" for x, y, h, t, c, q in ((250, 104, 190, 0, B, -14), (486, 62, 200, -.8, R, 10), (890, 70, 170, -1.5, R, -8), (1110, 96, 180, -.4, B, 14)))
    F["boxer-briefs"] = (1400, 1310, pops + b("x-front", 4, 286, -8) + b("x-back", 770, 198, 7))
    c = "M130 0H630L760 130V1060H0V130z"
    F["classic-thongs"] = (760, 1060, f'<clipPath id="gz"><path d="{c}"/></clipPath><g clip-path="url(#gz)">{P["g-front"][2]}</g>')
    hatch = lambda x: f'<path stroke="{R}" stroke-width="5" d="' + "".join(f"M{x} {y}h62" for y in range(40, 940, 11)) + f'"/>' + line(f"M{x} 37h62V938h-62z", R, 4)
    F["classic-racer-tanks"] = (1218, 975, hatch(0) + put("r-side", 62, 0) + put("r-front", 331, 0) + hatch(1156))
    return F

# ---------- folded ----------
class Scene:
    def __init__(s, pitch): s.p = math.radians(pitch); s.used = []; s.items = []
    def pt(s, x, y, z, yaw=0, o=(0, 0, 0)):
        c, q = math.cos(yaw), math.sin(yaw); X, Z = x * c + z * q + o[0], -x * q + z * c + o[2]; Y = y + o[1]
        return X, -Y * math.cos(s.p) + Z * math.sin(s.p)
    def face(s, n, O, U, V, yaw, o, edge):
        w, h, _ = P[n]; f = lambda *p: s.pt(*p, yaw, o); a = f(*O); b = f(*(O[i] + U[i] for i in range(3))); c = f(*(O[i] + V[i] for i in range(3)))
        m = (b[0] - a[0], b[1] - a[1], c[0] - a[0], c[1] - a[1])
        if m[0] * m[3] - m[1] * m[2] <= 1e-6: return ""
        if n not in s.used: s.used.append(n)
        M = f"{m[0] / w:.5f} {m[1] / w:.5f} {m[2] / h:.5f} {m[3] / h:.5f} {a[0]:.2f} {a[1]:.2f}"; d = f"M{a[0]:.1f} {a[1]:.1f}L{b[0]:.1f} {b[1]:.1f}L{b[0] + m[2]:.1f} {b[1] + m[3]:.1f}L{c[0]:.1f} {c[1]:.1f}z"
        return f'<use href="#{n}" transform="matrix({M})"/>' + line(d, edge, 4)
    def add(s, art, o, lay=0): s.items.append((lay, o[2], art))
    def box(s, x, z, yaw, w, h, d, F, y=0, edge=W, lay=0):
        """F: front, right, left, top -> a panel, or (panel, 90) where the panel runs along the edge turned a quarter."""
        t = math.radians(yaw); o = (x, y, z); a = w / 2; b = d / 2; r = ""
        S = {"top": ((-a, h, -b), (w, 0, 0), (0, 0, d)), "front": ((-a, h, b), (w, 0, 0), (0, -h, 0)), "right": ((a, h, b), (0, 0, -d), (0, -h, 0)), "left": ((-a, h, -b), (0, 0, d), (0, -h, 0))}
        for k in ("left", "right", "front", "top"):
            if k not in F: continue
            O, U, V = S[k]; n = F[k]; e = edge
            if isinstance(n, tuple) and len(n) == 2: n, turn = n
            else: turn = 0
            if turn == 90: O, U, V = tuple(O[i] + V[i] for i in range(3)), tuple(-v for v in V), U       # reads upward
            if turn == -90: O, U, V = tuple(O[i] + U[i] for i in range(3)), V, tuple(-u for u in U)      # reads downward
            r += s.face(n, O, U, V, t, o, e)
        s.add(r, o, lay)
    def carton(s, x, z, yaw, y=0, lay=0):
        t = math.radians(yaw); o = (x, y, z); w, h, a = 375, 775, 187.5; up = math.sqrt(293 ** 2 - a ** 2); r = ""; f = lambda *p: s.pt(*p, t, o)
        poly = lambda *q, c=W: line("M" + "L".join(f"{u:.1f} {v:.1f}" for u, v in q) + "z", B, 4, c)
        for sx in (-1, 1):
            if (sx == 1) == (t < 0):
                    r += poly(f(sx * a, h, a), f(sx * a, h, -a), f(sx * a, h + up, 0), c=R)                       # the gable, tucked in
                    r += poly(f(sx * a, h, a), f(sx * a, h, -a), f(sx * a * .42, h + up * .74, 0), c=W)
        r += s.face("b-side", (a, h, a), (0, 0, -w), (0, -h, 0), t, o, B) + s.face("b-side", (-a, h, -a), (0, 0, w), (0, -h, 0), t, o, B) + s.face("b-front", (-a, h, a), (w, 0, 0), (0, -h, 0), t, o, B)
        r += s.face("b-roof", (-a, h + up, 0), (w, 0, 0), (0, -up, a), t, o, B) + s.face("b-fin", (-a, h + up + 50, 0), (w, 0, 0), (0, -50, 0), t, o, B)
        s.add(r, o, lay)
    def svg(s, x0, y0, x1, y1, bg=None):
        d = "".join(f'<clipPath id="k-{n}"><path d="M0 0H{P[n][0]}V{P[n][1]}H0z"/></clipPath><g id="{n}" clip-path="url(#k-{n})">{P[n][2]}</g>' for n in s.used)
        body = "".join(a for _, _, a in sorted(s.items, key=lambda i: i[1] + i[0] * 300))
        return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} {y0} {x1 - x0} {y1 - y0}" width="{x1 - x0}" height="{y1 - y0}"><defs>{d}</defs>' + (rect(x0, y0, x1 - x0, y1 - y0, bg) if bg else "") + body + "</svg>"

V = dict(front="v-front", right="v-side", left="v-side", top="v-top"); T = dict(front="t-front", right="t-right", left="t-left", top="t-top")
L = dict(front="l-wall", right="l-end", left="l-end", top="l-front"); RT = dict(front="r-front", right="r-side", left="r-side", top="r-top")
S = dict(front="s-front", right="s-side", left="s-side", top="s-top"); X = dict(front="x-front", right="x-side", left="x-side", top="x-top")

panel("g-edge", 760, 16, rect(0, 0, 760, 16, B)); panel("g-end", 1060, 16, rect(0, 0, 1060, 16, B)); panel("k-edge", 800, 40, rect(0, 0, 800, 40, B)); panel("k-end", 950, 40, rect(0, 0, 950, 40, B))
GT = dict(front="g-edge", right="g-end", left="g-end", top="g-front"); K = dict(front="k-edge", right="k-end", left="k-end", top="k-front")
RL = dict(front="r-top", right=("r-side", 0), left=("r-side", 0), top="r-front")

def pile():
    s = Scene(38)
    # back
    for i, (x, z, a) in enumerate(((-2580, -860, 24), (-1620, -1130, 24))): s.box(x, z, a, 825, 975, 269, S)
    flat = {**RL, "right": ("r-side", -90), "left": ("r-side", 90)}         # a cereal box on its back
    for i, (x, z, a) in enumerate(((-560, -1100, -20), (-550, -1110, 14), (-570, -1090, -12))): s.box(x, z, a, 825, 269, 975, flat, 269 * i, W, .1 * i)
    s.box(420, -960, 20, 620, 1000, 180, X, edge=R); s.box(1130, -1150, 20, 620, 1000, 180, X, edge=R)
    for x, z, a in ((1800, -1150, -28), (2280, -990, -28), (2760, -830, -28)): s.carton(x, z, a)
    # middle
    s.box(-1500, 260, -32, 975, 269, 825, L, edge=B); s.box(-1470, 240, -20, 975, 269, 825, L, 269, B, 0.1)
    s.box(-420, 200, 30, 545, 650, 270, T); s.box(230, 330, 30, 545, 650, 270, T)
    s.box(1230, -50, 34, 800, 40, 950, K, edge=B); s.box(1280, -70, 20, 800, 40, 950, K, 40, B, .1)
    s.box(2440, 300, -24, 545, 650, 270, V)
    # front
    s.box(-2400, 1000, 26, 760, 16, 1060, GT); s.box(-2330, 1010, 12, 760, 16, 1060, GT, 16, W, .1)
    s.carton(-1240, 1330, 32); s.carton(-760, 1480, 32)
    s.box(220, 1880, -24, 825, 269, 975, flat); s.box(230, 1870, 12, 825, 269, 975, flat, 269, W, .1)
    s.box(1340, 1700, 26, 545, 650, 270, V); s.box(2060, 1540, 26, 545, 650, 270, V)
    return s

def shelf():
    s = Scene(14)
    for x, z, a, f in ((-2480, -900, 14, RT), (-1500, -900, 14, RT), (420, -900, -14, RT), (1400, -900, -14, RT), (2380, -900, -14, RT)): s.box(x, z, a, 825, 975, 269, f)
    for x, z, a, f in ((-2060, 0, 16, S), (-1120, 60, 16, S), (1180, 60, -16, S), (2120, 0, -16, S)): s.box(x, z, a, 825, 975, 269, f)
    for x, z, a in ((-420, 300, 24), (440, 300, -24), (10, 760, 20)): s.carton(x, z, a)
    for x, z, a in ((-1560, 900, 22), (1560, 900, -22)): s.box(x, z, a, 620, 1000, 180, X, edge=R)
    s.carton(-820, 1180, 22); s.carton(850, 1180, -22)
    return s

def tumble():
    """Panels and packs for js/aw-flats.js, in inches about the middle of each pack; every panel carries its own hairline."""
    white = ("l-", "b-", "k-front", "r-side", "x-side"); used = {}; packs = {}
    def face(n, O, U, V, tri=False):
        used[n] = 1; pt = [O, [O[i] + U[i] for i in range(3)], [O[i] + U[i] + V[i] for i in range(3)], [O[i] + V[i] for i in range(3)]]
        return [n, [[round(v / 100, 3) for v in p] for p in pt]]
    def box(w, h, d, f, r, t, b=None, turn=False):
        a, c, e = w / 2, h / 2, d / 2
        return [face(f, (-a, c, e), (w, 0, 0), (0, -h, 0)), face(b or f, (a, c, -e), (-w, 0, 0), (0, -h, 0)), face(r, (a, c, e), (0, 0, -d), (0, -h, 0)), face(r, (-a, c, -e), (0, 0, d), (0, -h, 0)), face(t, (-a, c, -e), (w, 0, 0), (0, 0, d)), face(t, (-a, -c, e), (w, 0, 0), (0, 0, -d))]
    packs["racer"] = box(825, 975, 269, "r-front", "r-side", "r-top"); packs["crew"] = box(825, 975, 269, "s-front", "s-side", "s-top")
    packs["vneck"] = box(545, 650, 270, "v-front", "v-side", "v-top"); packs["tri"] = box(545, 650, 270, "t-front", "t-right", "t-top", "t-back")
    packs["boxer"] = box(620, 1000, 180, "x-front", "x-side", "x-top", "x-back"); packs["tray"] = box(975, 269, 825, "l-wall", "l-end", "l-front")
    packs["tag"] = box(760, 1060, 30, "g-front", "g-end", "g-edge"); packs["tank"] = box(800, 950, 40, "k-front", "k-end", "k-edge")
    a, w, up = 187.5, 375, math.sqrt(293 ** 2 - 187.5 ** 2); y0 = -(775 + up + 50) / 2; h = y0 + 775; C = []
    for i in range(4):
        c, q = ((1, 0), (0, -1), (-1, 0), (0, 1))[i]; m = lambda x, y, z: (x * c - z * q, y, x * q + z * c)
        C.append(face("b-side" if i % 2 else "b-front", m(-a, h, a), m(w, 0, 0), (0, -775, 0)))
        if i % 2 == 0: C += [face("b-roof", m(-a, h + up, 0), m(w, 0, 0), m(0, -up, a)), face("b-fin", m(-a, h + up + 50, 1), m(w, 0, 0), (0, -50, 0))]
        else:
            tri = [m(-a, h, a), m(a, h, a), m(0, h + up, a)]; C.append(["b-gable", [[round(v / 100, 3) for v in p] for p in tri]]); used["b-gable"] = 1
    C.append(face("b-roof", (-a, y0, a), (w, 0, 0), (0, 0, -w))); packs["carton"] = C
    out = {}
    for n in used:
        w, h, s = P[n]; c = B if n.startswith(white) else W; t = "" if min(w, h) < 60 else rect(3, 3, w - 6, h - 6, "none", f' stroke="{c}" stroke-width="6"')
        out[n] = [w, h, re.sub(r"(\d\.\d)\d+", r"\1", s) if n[0] != "k" else s]; out[n][2] += t
    return json.dumps({"panels": out, "packs": packs}, separators=(",", ":"))
panel("b-gable", 375, 225, rect(0, 0, 375, 225, R))

# ---------- opening and folding: js/aw-fold.js ----------
panel("l-left", 269, 825, at(269, 0, P["l-end"][2], 90)); panel("l-right", 269, 825, at(0, 825, P["l-end"][2], -90))
FOLD = (("v-front", "v-side", "v-side", "v-top", "v-bottom"), ("l-front", "l-left", "l-right", "l-wall", "l-wall"), ("t-front", "t-left", "t-right", "t-top", "t-bottom", "t-back"),
        ("r-front", "r-side", "r-side", "r-top", "r-top"), ("s-front", "s-side", "s-side", "s-top", "s-top"))
def folds():
    """Panels of five boxes: front, left, right, top, bottom, and the back where it is printed. Every panel carries its own hairline."""
    out = {}
    for n in dict.fromkeys(n for p in FOLD for n in p):
        w, h, s = P[n]; c = B if n.startswith(("l-", "r-side")) else W
        out[n] = [w, h, re.sub(r"(\d\.\d)\d+", r"\1", s) + rect(2, 2, w - 4, h - 4, "none", f' stroke="{c}" stroke-width="4"')]
    return json.dumps({"panels": out, "packs": FOLD}, separators=(",", ":"))

# ---------- textures for the line-up in 3D (_mockup/aw/lineup.js, xscale2) ----------
def textures(d):
    def wrap(name, *ps):
        x = 0; o = ""
        for n in ps: o += put(n, x, 0); x += P[n][0]
        sv(name, x, P[ps[0]][1], o)
    sv = lambda name, w, h, o: open(os.path.join(d, f"v2-{name}.svg"), "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">{o}</svg>')
    lid = lambda name, n: sv(name, *P[n][:2], f'<g transform="translate(0 {P[n][1]}) scale(1 -1)">{P[n][2]}</g>')   # the lid's v runs toward the viewer
    wrap("carton", "b-front", "b-side", "b-front", "b-side"); wrap("roof", "b-roof"); wrap("fin", "b-fin"); wrap("pouch", "k-front")
    wrap("vneck", "v-front", "v-side", "v-front", "v-side"); lid("vneck-top", "v-top"); wrap("tri", "t-front", "t-right", "t-back", "t-left"); lid("tri-top", "t-top")
    for k, a in (("crew", "s"), ("racer", "r")): wrap(k, a + "-front", a + "-side", a + "-front", a + "-side"); lid(k + "-top", a + "-top")
    # shopping bags: the a in a whole burst; the striped bag with its tilted label
    w, e, h = 1100, 480, 1300
    face = rect(0, 0, w, h, R) + at(w / 2, 700, burst(480, 480, 30, 58, B) + circ(0, 0, 372, W) + A.amark(0, -232, 400), -8)
    sv("bag", 2 * (w + e), h, rect(0, 0, 2 * (w + e), h, R) + "".join(at(x, 0, face) + at(x + w, 0, A.lockup(e / 2, h * .86, e * .62, W, W)) for x in (0, w + e)))
    w, e, h = 700, 340, 820; st = lambda x, n, t, f: "".join(rect(x + i * t, 0, t + .5, h, R) for i in range(f, n, 2))
    face = st(0, 11, w / 11, 0) + at(w / 2, 470, rect(-250, -150, 500, 300, W, f' stroke="{R}" stroke-width="10"') + ct("VAL-U", 0, -58, 400, 84, R) + ct("PACKED", 0, 62, 400, 84, B), -9)
    sv("bag-s", 2 * (w + e), h, rect(0, 0, 2 * (w + e), h, W) + "".join(at(x, 0, face) + st(x + w, 5, e / 5, 1) for x in (0, w + e)))
    sv("crate", 820, 230, rect(0, 0, 820, 230, "#d3140d") + A.lockup(410, 42, 700, W, W))

def page(F):
    lab = {"v-neck-bralettes": "Bralettes", "long-sleeve-crewnecks": "Cereal Box", "triangle-bralettes": "Bralettes", "classic-tanks": "Polybag", "classic-briefs": "1/2 Gallon Milk Carton", "boxer-briefs": "Polybag", "classic-thongs": "Clothing tag", "classic-racer-tanks": "Cereal Box"}
    alt = {"v-neck-bralettes": "V-neck bralettes box laid open, white oval in a blue burst on red", "long-sleeve-crewnecks": "Long sleeve crewnecks box laid open, VAL-U on four walls, a crewneck and boxer briefs jumping", "triangle-bralettes": "Triangle bralettes box laid open, white on red",
           "classic-tanks": "Classic tanks polybag, a blue tank over red and blue waves", "classic-briefs": "Classic briefs milk carton laid open, blue and red stripes with three briefs", "boxer-briefs": "Two striped boxer briefs bags with tilted labels", "classic-thongs": "Classic thongs tag, a cotton cloud on red", "classic-racer-tanks": "Classic racer tanks cereal box laid open, red and white cereal rings on blue"}
    ver = lambda n: str(int(os.path.getmtime(os.path.join(OUT, n + ".svg"))))
    fig = lambda n: f'<figure style="--w:{F[n][0]}"><figcaption>{lab[n]}</figcaption><img src="../assets/alexander-wang/flats/{n}.svg?v={ver(n)}" width="{F[n][0]}" height="{F[n][1]}" alt="{alt[n]}"></figure>'
    k = list(F)
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex">
<title>Alexander Wang, bodywear packs</title><link rel="icon" href="../favicon.svg" type="image/svg+xml">
<style>
@font-face {{ font-family: "AWG"; src: url("../prototypes/alexander-wang/fonts/AWChinatownGrotesque-Medium.woff2") format("woff2"); font-weight: 500; }}
* {{ box-sizing: border-box; }} body {{ margin: 0; background: #fff; color: {B}; font: 500 clamp(11px, .9vw, 15px)/1.3 "AWG", "Helvetica Neue", Arial, sans-serif; overflow-x: hidden; }}
h1 {{ position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); }}
figure {{ margin: 0; }} img {{ display: block; width: 100%; height: auto; }}
.flats {{ padding: clamp(20px, 2.6vw, 48px); display: grid; gap: clamp(40px, 5vw, 96px); }}
.row {{ display: flex; align-items: flex-start; gap: clamp(14px, 1.7vw, 34px); }} .row figure {{ flex: var(--w) 1 0; min-width: 0; }}
figcaption {{ padding-bottom: 1em; white-space: nowrap; }}
.pile {{ padding: clamp(20px, 3vw, 60px) clamp(12px, 2vw, 40px) clamp(40px, 6vw, 110px); }}
@media (max-width: 760px) {{ .row {{ flex-wrap: wrap; gap: 36px 16px; }} .row figure {{ flex: 1 1 calc(var(--w) * .2px); }} }}
.awp-fold {{ aspect-ratio: 3.1; margin: 0 clamp(12px, 2vw, 40px) clamp(40px, 6vw, 110px); }} .awp-fold canvas {{ display: block; width: 100%; height: 100%; }}
</style></head><body><h1>Alexander Wang bodywear packs</h1>
<main><section class="flats" aria-label="Packs laid open"><div class="row">{"".join(map(fig, k[:4]))}</div><div class="row">{"".join(map(fig, k[4:]))}</div></section>
<section class="pile" aria-label="Packs folded"><img src="../assets/alexander-wang/flats/pile.svg?v={ver("pile")}" alt="All the packs folded and piled together in red, blue and white"></section>
<section class="awp-fold" data-src="../assets/alexander-wang/flats/" data-v="{int(os.path.getmtime(os.path.join(OUT, "folds.json")))}" role="img" aria-label="Five boxes stand in a row; one after another opens out flat and folds shut again"><canvas></canvas></section></main><script src="../js/aw-fold.js?v={int(os.path.getmtime(os.path.join(HERE, "js/aw-fold.js")))}" defer></script></body></html>
"""

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); F = flats(); wr = lambda n, s: open(os.path.join(OUT, n + ".svg"), "w").write(s)
    for n, (w, h, s) in F.items(): wr(n, sheet(w, h, s))
    wr("pile", pile().svg(-3120, -1760, 3080, 1680)); wr("shelf", shelf().svg(-2900, -1560, 2900, 900, R))
    open(os.path.join(OUT, "packs.json"), "w").write(tumble()); open(os.path.join(OUT, "folds.json"), "w").write(folds()); textures(os.path.join(HERE, "_mockup/aw/tex"))
    open(os.path.join(HERE, "projects/alexander-wang-packs.html"), "w").write(page(F))
    print({f: os.path.getsize(os.path.join(OUT, f)) // 1024 for f in sorted(os.listdir(OUT))})
