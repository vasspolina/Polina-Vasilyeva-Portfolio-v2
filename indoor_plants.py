"""Indoor Plant Care illustrations: house plants as flat silhouettes with fine veins, in the brand colours. The square and the poster are in indoor_square.py.

Each leaf is an outline set by hand, bent along its own midrib and folded there into a light and a dark side. Where one leaf passes over
another a line of the ground, 3 px at every size, keeps them apart. The floor is y = 0, y runs down.

    import indoor_plants; indoor_plants.html()     # the brand book
    python3 indoor_plants.py                       # the website prototype
"""
import math, os
from indoor_pots import clay, fluted, coiled, faceted, dipped
FERN, LEAF, MOSS, BLOOM, WATER = "#027725", "#009C1F", "#837A02", "#F37702", "#0589CA"

# right-hand outlines, from the stalk to the tip, in lengths of the leaf: across, along; a third value marks a corner
FICUS = [(0, 0), (.045, .015), (.135, .11), (.21, .28), (.235, .48), (.205, .69), (.12, .86), (.045, .945), (.014, .985), (0, 1.06)]
HEART = [(0, 0), (.05, -.09), (.16, -.15), (.29, -.11), (.385, .04), (.4, .25), (.335, .49), (.205, .72), (.085, .89), (.022, .985), (0, 1.09)]
PEACOCK = [(0, 0), (.06, -.005), (.17, .06), (.265, .2), (.3, .39), (.275, .59), (.195, .78), (.085, .92), (.02, .985), (0, 1.05)]
IVY = [(0, 0), (.05, -.07), (.15, -.14), (.35, -.2, 1), (.335, -.08), (.3, .035), (.44, .06), (.66, .15, 1), (.5, .245), (.35, .315), (.255, .41), (.25, .53), (.185, .7), (.085, .88), (0, 1.05)]
MONSTERA = [(0, 0), (.05, -.13), (.17, -.22), (.33, -.2), (.46, -.06), (.52, .14), (.49, .36), (.395, .58), (.25, .78), (.1, .93), (0, 1.07)]

def curve(P, first=True):
    """A smooth line through the points, broken at the corners."""
    n = len(P); o = f"M{P[0][0]:.1f} {P[0][1]:.1f}" if first else ""
    def tan(i):
        if i in (0, n - 1) or len(P[i]) > 2: return None
        (ax, ay), (bx, by), (cx, cy) = P[i - 1][:2], P[i][:2], P[i + 1][:2]
        d1, d2 = math.hypot(bx - ax, by - ay) or 1, math.hypot(cx - bx, cy - by) or 1
        x, y = (bx - ax) / d1 * d2 + (cx - bx) / d2 * d1, (by - ay) / d1 * d2 + (cy - by) / d2 * d1; m = math.hypot(x, y) or 1
        return x / m, y / m
    for i in range(n - 1):
        a, b = P[i], P[i + 1]; L = math.hypot(b[0] - a[0], b[1] - a[1]) * .36; u, v = tan(i), tan(i + 1)
        c = (a[0] + u[0] * L, a[1] + u[1] * L) if u else None; d = (b[0] - v[0] * L, b[1] - v[1] * L) if v else None
        c, d = c or (d and ((a[0] + d[0]) / 2, (a[1] + d[1]) / 2)) or a, d or (c and ((b[0] + c[0]) / 2, (b[1] + c[1]) / 2)) or b
        o += f"C{c[0]:.1f} {c[1]:.1f} {d[0]:.1f} {d[1]:.1f} {b[0]:.1f} {b[1]:.1f}"
    return o

def bez(p, t):
    q = [tuple(v) for v in p]
    while len(q) > 1: q = [tuple(a + (b - a) * t for a, b in zip(u, v)) for u, v in zip(q, q[1:])]
    return q[0]

class Leaf:
    """A leaf hung at base and ending at tip; bend bows the midrib to its right, in lengths. right and left widen or fold away each side."""
    def __init__(s, shape, base, tip, bend=.08, right=1, left=1):
        s.base, s.shape, s.k = base, shape, {1: right, -1: left}; dx, dy = tip[0] - base[0], tip[1] - base[1]; s.L = math.hypot(dx, dy) / shape[-1][1]; s.tip_x = dx
        nx, ny = -dy, dx; end = shape[-1][1]
        s.rib = [(0, 0), (dx * .33 - nx * bend, dy * .33 - ny * bend), (dx * .72 - nx * bend * .9, dy * .72 - ny * bend * .9), (dx, dy)]; s.end = end
    def at(s, x, y):
        t = y / s.end; u = min(max(t, 0), 1); p, a, b = bez(s.rib, u), bez(s.rib, max(u - .02, 0)), bez(s.rib, min(u + .02, 1))
        dx, dy = b[0] - a[0], b[1] - a[1]; m = math.hypot(dx, dy); dx, dy = dx / m, dy / m
        e = (t - u) * s.L * s.end; return p[0] + dx * e - dy * x * s.L, p[1] + dy * e + dx * x * s.L
    def side(s, q): return [(*s.at(q * s.k[q] * p[0], p[1]), *p[2:]) for p in s.shape]
    def mid(s, a=0, b=1): return [s.at(0, s.end * (a + (b - a) * i / 8)) for i in range(9)]
    def edge(s, y):
        """Half the width at y, below the shoulders."""
        P = [p for p in s.shape if p[1] >= 0]
        for a, b in zip(P, P[1:]):
            if a[1] <= y <= b[1]: return a[0] + (b[0] - a[0]) * (y - a[1]) / ((b[1] - a[1]) or 1)
        return max(p[0] for p in P) if y < .3 else 0
    def halves(s):
        m = s.mid(); return {q: curve(s.side(q)) + curve(m[::-1], False) + "Z" for q in (1, -1)}
    def whole(s): return curve(s.side(1)) + curve(s.side(-1)[::-1], False) + "Z"
    def veins(s, n, sides=(1, -1), y0=.06, y1=.8, lift=.13, reach=.9):
        o = ""
        for q in sides:
            for i in range(n):
                y = y0 + (y1 - y0) * i / (n - 1); x = q * s.k[q] * s.edge(min(y + lift, .97)) * reach
                o += curve([s.at(0, y), s.at(x * .5, y + lift * .36), s.at(x, y + lift)])
        return o

def line(d, c, w=1.3): return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
def fill(d, c): return f'<path fill="{c}" fill-rule="evenodd" d="{d}"/>'
def cut(d): return f'<path class="ig-cut" d="{d}"/>'   # the line of the ground round a shape
def hang(leaf, body):
    return f'<g transform="translate({leaf.base[0]:.1f} {leaf.base[1]:.1f})"><g class="ig-grow"><g class="ig-lean">{body}</g></g></g>'

def ribs(l, q, n, y0=.06, y1=.8, lift=.1, reach=.88, w=.0085, fork=0):
    """Side veins that taper from the midrib to nothing; fork adds a finer one on each."""
    d = ""; e = l.k[q]
    for i in range(n):
        y = y0 + (y1 - y0) * i / (n - 1); x = q * e * l.edge(min(y + lift, .97)) * reach; k = w * (1 - .4 * i / n); z = l.at(x, y + lift)
        d += curve([l.at(0, y - k), l.at(x * .5, y + lift * .36 - k * .7), z]) + curve([z, l.at(x * .5, y + lift * .36 + k * .7), l.at(0, y + k)], False) + "Z"
        if fork:
            z = l.at(x * .8, y + lift * .66 + fork); a = l.at(x * .42, y + lift * .3); d += curve([a, l.at(x * .6, y + lift * .42 + fork * .3 - k * .4), z]) + curve([z, l.at(x * .6, y + lift * .42 + fork * .3 + k * .4), a], False) + "Z"
    return d

def plain(shape, base, tip, bend=.08, right=1, left=1, c=(LEAF, FERN), rib=None, veins=0, vein=None, **v):
    """c: the right side, the left side."""
    l = Leaf(shape, base, tip, bend, right, left); h = l.halves(); w = l.whole(); b = cut(w) + fill(w, c[1]) + fill(h[1], c[0])
    if veins:
        for q in (1, -1):
            if l.k[q] > .3: b += fill(ribs(l, q, veins, **v), vein or (FERN if c[0 if q == 1 else 1] == LEAF else LEAF))
    return hang(l, b + line(curve(l.mid(0, .93)), rib or "var(--ground)", 2))

def taper(P, w0, w1, knees=(), a=0):
    """The outline of a stem along the points from a on, going from w0 to w1; knees swell it at the joints."""
    n = 14; ts = [a + (1 - a) * i / n for i in range(n + 1)]; pts = [bez(P, t) for t in ts]; L, R = [], []
    for i, p in enumerate(pts):
        u, v = pts[max(i - 1, 0)], pts[min(i + 1, n)]; dx, dy = v[0] - u[0], v[1] - u[1]; m = math.hypot(dx, dy) or 1; w = (w0 + (w1 - w0) * ts[i]) / 2
        w += sum(k * math.exp(-((ts[i] - t) / .05) ** 2) for t, k in knees)
        L.append((p[0] - dy / m * w, p[1] + dx / m * w)); R.append((p[0] + dy / m * w, p[1] - dx / m * w))
    return curve(L) + f"L{R[-1][0]:.1f} {R[-1][1]:.1f}" + curve(R[::-1], False) + "Z"

def limb(P, w0, w1, c, knees=(), free=0):
    """A stem. free: where along it the line of the ground starts, so that a stalk grows out of its stem without a break."""
    lit = ""
    if w0 >= 4.4 and c != LEAF:   # the light falls down one side
        n = 14; A, B = [], []
        for i in range(n + 1):
            t = i / n; p, u, v = bez(P, t), bez(P, max(t - .04, 0)), bez(P, min(t + .04, 1)); dx, dy = v[0] - u[0], v[1] - u[1]; m = math.hypot(dx, dy) or 1
            w = (w0 + (w1 - w0) * t) / 2 + sum(k * math.exp(-((t - q) / .05) ** 2) for q, k in knees); z = 1 - .85 * math.sin(math.pi * min(1, .06 + .94 * t)) ** .5
            A.append((p[0] - dy / m * w, p[1] + dx / m * w)); B.append((p[0] - dy / m * w * z, p[1] + dx / m * w * z))
        lit = fill(curve(A) + f"L{B[-1][0]:.1f} {B[-1][1]:.1f}" + curve(B[::-1], False) + "Z", LEAF)
    return f'<g class="ig-stem">{cut(taper(P, w0, w1, knees, free))}{fill(taper(P, w0, w1, knees), c)}{lit}</g>'

def slotted(base, tip, bend=.08, right=1, left=1, c=(LEAF, FERN), slots=((.3, .42), (.46, .36), (.61, .4), (.75, .5)), holes=(.46, .61)):
    """The monstera leaf. slots: where along the margin each opens and how near the midrib it comes."""
    l = Leaf(MONSTERA, base, tip, bend, right, left); body = {}; ribs = ""
    P = MONSTERA; D = [0]
    for a, b in zip(P, P[1:]): D.append(D[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    def margin(q):
        d = q * D[-1]
        for i in range(len(P) - 1):
            if d <= D[i + 1] or i == len(P) - 2:
                t = (d - D[i]) / (D[i + 1] - D[i]); p0, p1, p2, p3 = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
                return tuple(.5 * (2 * p1[k] + (p2[k] - p0[k]) * t + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t * t + (3 * p1[k] - p0[k] - 3 * p2[k] + p3[k]) * t ** 3) for k in (0, 1))
    def pt(s, q, u):   # u runs from the midrib to the margin along a vein that sweeps towards the tip
        x, y = margin(q); m = max(.02, 1.02 * q ** 1.35 - .1); return l.at(s * l.k[s] * bez([(0, m), (x * .5, m + (y - m) * .2), (x, y)], u)[0], bez([(0, m), (x * .5, m + (y - m) * .2), (x, y)], u)[1])
    for s in (1, -1):
        o, q0 = [(0, 0)], .06
        for n, (q, f) in enumerate(slots):
            q += .012 * s; h = .026
            while q0 < q - h - .03: o.append(pt(s, q0, 1)); q0 += .055
            o += [pt(s, q - h, .985), pt(s, q - h * .95, .86), pt(s, q - h * .9, f + .2), pt(s, q - h * .75, f + .05), pt(s, q, f), pt(s, q + h * .75, f + .05), pt(s, q + h * .8, f + .2), pt(s, q + h * .7, .84), (*pt(s, q + h * .7, 1), 1)]
            q0 = q + h + .045
        while q0 < .97: o.append(pt(s, q0, 1)); q0 += .055
        o.append(l.at(0, l.end)); d = curve(o) + curve(l.mid()[::-1], False) + "Z"
        for q in holes:
            r = [pt(s, q + .012 * s + .03 * math.sin(a), .165 + .07 * math.cos(a)) for a in (i * math.pi / 4 for i in range(8))]; d += closed(r)
        body[s] = d
        for q in [.12, .22] + [(a[0] + b[0]) / 2 for a, b in zip(slots, slots[1:])] + [.86]: ribs += curve([pt(s, q, u) for u in (0, .3, .6, .86)])
    w = body[1] + body[-1]
    return hang(l, cut(w) + fill(l.whole(), "var(--ground)") + fill(body[-1], c[1]) + fill(body[1], c[0]) + line(ribs, FERN if c[0] == c[1] == LEAF else LEAF if c[0] == c[1] else "var(--ground)", .9) + line(curve(l.mid(0, .95)), "var(--ground)", 2.2))

def closed(P):
    """A smooth ring."""
    n = len(P); o = f"M{P[0][0]:.1f} {P[0][1]:.1f}"
    for i in range(n):
        a, b, c, d = P[i - 1], P[i], P[(i + 1) % n], P[(i + 2) % n]
        o += f"C{b[0] + (c[0] - a[0]) / 6:.1f} {b[1] + (c[1] - a[1]) / 6:.1f} {c[0] - (d[0] - b[0]) / 6:.1f} {c[1] - (d[1] - b[1]) / 6:.1f} {c[0]:.1f} {c[1]:.1f}"
    return o + "Z"

def wedge(P, w):
    """A vein: the line through the points, w wide at its foot and nothing at its end."""
    n = len(P) - 1; A, B = [], []
    for i, p in enumerate(P):
        u, v = P[max(i - 1, 0)], P[min(i + 1, n)]; dx, dy = v[0] - u[0], v[1] - u[1]; m = math.hypot(dx, dy) or 1; k = w / 2 * (1 - i / n)
        A.append((p[0] - dy / m * k, p[1] + dx / m * k)); B.append((p[0] + dy / m * k, p[1] - dx / m * k))
    return curve(A) + curve(B[::-1], False) + "Z"

def lobed(base, tip, bend=.06, right=1, left=1):
    """An ivy leaf: five lobes, a vein to each, finer ones off those. Gives its outline, its veins and its box."""
    l = Leaf(IVY, (0, 0), (tip[0] - base[0], tip[1] - base[1]), bend, right, left); at = lambda x, y: tuple(a + b for a, b in zip(l.at(x, y), base)); v = ""; w = l.L
    P = [(at(q * l.k[q] * p[0], p[1]), p[2:]) for q in (1, -1) for p in l.shape[::q]]; d = curve([(*p, *c) for p, c in P]) + "Z"
    for q in (1, -1):
        k = q * l.k[q]; V = lambda pts, t: wedge([at(k * x, y) for x, y in pts], t * w)
        v += V([(0, 0), (.2, .035), (.4, .085), (.585, .14)], .03) + V([(0, 0), (.1, -.055), (.21, -.115), (.31, -.17)], .024)
        v += V([(.26, .045), (.32, .12), (.36, .22)], .016) + V([(.34, .065), (.4, .07), (.46, .08)], .012) + V([(.13, .02), (.2, .0), (.27, -.03)], .013)
        v += "".join(V([(0, y), (x * .5, y + .055), (x, y + .15)], .018) for y, x in ((.2, .2), (.36, .2), (.53, .145), (.69, .08)))
    v += wedge([at(0, .97 * i / 8) for i in range(9)], .042 * w); X, Y = [p[0][0] for p in P], [p[0][1] for p in P]
    return d, v, (min(X), min(Y), max(X), max(Y))

def shade(leaves, key):
    """Leaves in order, l or d; a light one turns dark where it lies over another light one, as in the square."""
    o = "<defs>" + "".join(f'<clipPath id="{key}{i}"><path d="{d}"/></clipPath>' for i, (_, (d, _, _)) in enumerate(leaves)) + "</defs>"
    for i, (t, (d, v, b)) in enumerate(leaves):
        o += fill(d, LEAF if t == "l" else FERN)
        if t == "l": o += "".join(f'<path fill="{FERN}" clip-path="url(#{key}{j})" d="{d}"/>' for j, (u, (_, _, c)) in enumerate(leaves[:i]) if u == "l" and b[0] < c[2] and c[0] < b[2] and b[1] < c[3] and c[1] < b[3])
        o += f'<path fill="var(--ground)" d="{v}"/>'
    return o

def feathered(base, tip, bend=.06, right=1, left=1, back=False, n=8):
    """The peacock plant: dark feathers, long and short by turns, lie along the veins of a pale leaf with a dark hem. back: the underside."""
    l = Leaf(PEACOCK, base, tip, bend, right, left); w = l.whole(); o = cut(w) + fill(w, MOSS if back else FERN); hair = ""
    for q in (1, -1):
        e = q * l.k[q]
        if back: o += fill(ribs(l, q, 15, .04, .84, .09, .9, .006), "var(--ground)"); continue
        E = lambda y, f: l.at(e * l.edge(min(max(y, .03), .99)) * f, y)
        o += fill(curve([E(y, f) for y, f in ((.02, 0), (.05, .6), (.14, .8), (.3, .86), (.5, .87), (.7, .85), (.84, .78), (.93, .5), (.985, 0))]) + curve([l.at(0, .985 - .965 * i / 8) for i in range(9)], False) + "Z", LEAF)
        d = ""
        for i in range(n * 2):
            y = .035 + .8 * i / (n * 2 - 1); long = i % 2 == 0; r = (.7 if long else .4) * (1 if y < .7 else .92); h = (.026 if long else .017) * (1 - .35 * i / n / 2); lift = .125 * r
            def p(u, z): yy = y + lift * u ** 1.5; return l.at(e * l.edge(min(max(yy + .02, .05), .98)) * r * u, yy + z * h)
            d += closed([p(.05, 0), p(.4, .5), p(.72, 1), p(.94, .75), p(1.02, 0), p(.92, -.75), p(.7, -1), p(.4, -.5)])
            if long: hair += curve([l.at(0, y + .027), l.at(e * l.edge(y + .06) * .45, y + .06), l.at(e * l.edge(min(y + .13, .97)) * .84, y + .13)])
        o += fill(d, FERN)
    return hang(l, o + line(hair, FERN, .7) + fill(wedge(l.mid(0, .97), 4.6), "var(--ground)"))

# Platycerium bifurcatum. A fertile frond is a strap that widens from a narrow foot and forks in two, and each arm forks again into blunt lobes.
# An arm: where it ends (across, along), half its width there, its arms. Two fronds, so that no two neighbours are alike.
ANTLERS = (((0, .5), .074, [((.17, .74), .05, [((.37, .9), .013, []), ((.2, 1.03), .013, [])]), ((-.1, .77), .052, [((-.03, 1.08), .013, []), ((-.27, 1.0), .013, [])])]),
           ((0, .46), .07, [((.13, .7), .05, [((.3, .83), .04, [((.46, .93), .012, []), ((.34, 1.04), .012, [])]), ((.1, .99), .013, [])]), ((-.12, .72), .05, [((-.08, 1.04), .013, []), ((-.3, .95), .013, [])])]))
def _arm(a, w0, arm):
    """An arm as its axis, its half width along it, and its arms, each starting six tenths as wide as it ends."""
    b, w1, kids = arm; dx, dy = b[0] - a[0], b[1] - a[1]; m = math.hypot(dx, dy); d = (dx / m, dy / m); belly = 0 if kids else .16
    at = lambda t, k=0: (a[0] + dx * t + d[1] * k, a[1] + dy * t - d[0] * k); hw = lambda t: (w0 + (w1 - w0) * t) * (1 + belly * math.sin(math.pi * t))
    return at, hw, d, m, sorted((_arm(b, w1 * .6, k) for k in kids), key=lambda k: -k[2][0])
def _rim(arm, root=False):
    """Round an arm from its right side to its left: up into each of its arms in turn, through the rounded bay between two."""
    at, hw, d, m, kids = arm; o = [at(0, hw(0))] if root else []; o.append(at(.5, hw(.5)))
    if not kids: o += [at(.84, hw(.84)), at(.96, hw(.96) * .8), at(1), at(.96, -hw(.96) * .8), at(.84, -hw(.84))]
    for i, k in enumerate(kids):
        o += _rim(k)
        if i < len(kids) - 1:
            n = kids[i + 1]; bx, by = k[2][0] + n[2][0], k[2][1] + n[2][1]; q = math.hypot(bx, by); half = math.acos(max(-1, min(1, k[2][0] * n[2][0] + k[2][1] * n[2][1]))) / 2
            r = min(k[1](0) / max(math.sin(half), .2) * .9, min(k[3], n[3]) * .5); z = at(1); o.append((z[0] + bx / q * r, z[1] + by / q * r))
    o.append(at(.5, -hw(.5)))
    if root: o.append(at(0, -hw(0)))
    return o
def _nerves(arm, path=(), root=True):
    """A vein to every lobe: they run side by side up the strap and part where it forks."""
    at, hw, d, m, kids = arm
    def tips(a): return 1 if not a[4] else sum(tips(k) for k in a[4])
    if not kids: return [list(path) + [at(t) for t in (.28, .58, .86)]]
    o = []; N = tips(arm); j = 0
    for k in kids:
        n = tips(k); f = (1 - (2 * j + n) / N) * .64; j += n
        o += _nerves(k, list(path) + [at(t, f * hw(t)) for t in ((.05, .3, .6, .9) if root else (.3, .72))], False)
    return o
def frond(base, tip, bend, across, c, kind=0):
    """The staghorn's fertile frond. across: its width, negative to turn it over."""
    l = Leaf([(0, 0), (0, 1)], base, tip, bend); a = _arm((0, 0), .017, ANTLERS[kind]); d = curve([l.at(across * x, y) for x, y in _rim(a, True)]) + "Z"
    return hang(l, cut(d) + fill(d, c) + line("".join(curve([l.at(across * x, y) for x, y in v]) for v in _nerves(a)), LEAF if c == FERN else FERN, .8))

SHIELD = [(0, 0), (.16, -.045), (.34, -.01), (.47, .12), (.53, .32), (.52, .53), (.45, .71), (.39, .79), (.36, .87), (.29, .85), (.23, .9), (.18, .985), (.11, .95), (.05, .97), (0, 1.02)]
def shield(base, tip, bend, c, v):
    """The sterile frond that clasps the root ball: a round plate with a wavy, lobed upper edge, its veins fanning from the foot and forking, no midrib."""
    l = Leaf(SHIELD, base, tip, bend); w = l.whole(); d = ""; P = SHIELD
    for q in (1, -1):
        for i in range(2, len(P) - (1 if q < 0 else 0), 1):
            x, y = P[i]; n = P[min(i + 1, len(P) - 1)]; u = lambda k, X=x, Y=y: l.at(q * X * k * (1 + .22 * math.sin(math.pi * k)), .03 + (Y - .03) * k ** 1.15)
            d += wedge([u(k) for k in (0, .3, .6, .9)], .012 * l.L)
            fx, fy = (x + n[0]) / 2, (y + n[1]) / 2; d += wedge([u(.5), l.at(q * (x * .68 + fx * .06), .03 + (y - .03) * .7 + (fy - y) * .2), l.at(q * fx * .9, .03 + (fy - .03) * .9)], .009 * l.L)
    return hang(l, cut(w) + fill(w, c) + fill(d, v))

def stalk(node, over, base, w=5, c=MOSS): return limb([node, over, (base[0], base[1] - abs(base[1] - over[1]) * .5), base], w, w * .68, c, free=.14)

def ficus():
    t = -104; o = [limb([(16, t + 8), (42, -190), (62, -260), (68, -352)], 10, 6, MOSS), limb([(-4, t + 8), (-24, -250), (6, -400), (-8, -522)], 13, 7, MOSS)]; L = []
    def drop(node, over, base, tip, **k): L.append(stalk(node, over, base)); L.append(plain(FICUS, base, tip, **{'veins': 12, 'vein': 'var(--ground)', **k}))
    drop((-5, -470), (24, -508), (56, -478), (96, -318), bend=-.1, right=1, left=1.05, c=(MOSS, FERN))
    drop((-6, -462), (-34, -506), (-62, -474), (-108, -306), bend=.1, left=1.15, right=1.05, c=(FERN, LEAF))
    drop((64, -292), (84, -326), (102, -300), (130, -150), bend=-.12, left=.55, right=1.2)
    drop((-13, -330), (-44, -366), (-78, -330), (-118, -168), bend=.12, right=.6, left=1.25, c=(FERN, MOSS))
    drop((-2, -392), (18, -424), (32, -396), (42, -206), bend=-.05, left=1.05, right=1.2, c=(LEAF, FERN))
    drop((-15, -262), (-28, -292), (-42, -268), (-34, -112), bend=.07, right=.85, left=1.2, c=(FERN, LEAF))
    def tip(x, y, k, q): l = Leaf([(0, 0), (.06, .04), (.09, .2), (.06, .5), (.02, .8), (0, 1)], (x, y), (x + q * 12 * k, y - 60 * k), q * .06); return hang(l, cut(l.whole()) + fill(l.whole(), BLOOM))
    p = clay(52, 38, 104, BLOOM); return [p.back] + o + [p.front] + L + [tip(-8, -518, 1, 1)], 310, 600

def monstera():
    from indoor_square import Swiss, crown, stem, press
    m = press(-178, -604, 178, 999, 26); W = lambda b, t, **k: Swiss(b, t, m=m, **k)
    A = [(W((-66, -520), (-172, -372), bend=.14, right=1.1, left=1.1), "l", 0), (W((22, -556), (10, -372), bend=.08, right=1.05, left=1.05), "l", 1),
         (W((104, -520), (172, -352), bend=-.12, right=1.0, left=1.1), "d", 0), (W((-104, -330), (-160, -170), bend=.12, right=1.0, left=.95), "l", 0), (W((92, -330), (158, -182), bend=-.12, right=.95, left=1.0), "l", 1)]
    o = crown(A, veins=1.15, step=.6)
    for P, w, e in (([(12, -196), (16, -270), (112, -380), (104, -520)], 16, 1), ([(12, -196), (10, -300), (32, -420), (22, -556)], 16, 1), ([(12, -196), (0, -290), (-54, -380), (-66, -520)], 16, -1),
                    ([(8, -170), (20, -240), (88, -230), (92, -330)], 16, 1), ([(4, -150), (-6, -220), (-90, -220), (-104, -330)], 16, -1)): o += stem(P, w, 4.6, side=e)
    o += stem([(0, -92), (-4, -130), (14, -150), (12, -200)], 26, 17)
    p = fluted(58, 42, 100, BLOOM); return [p.back, f'<g class="ig-grow" style="transform-origin:0 -100px">{o}</g>', p.front], 370, 610

def philodendron():
    t = -96; o = [limb([(-6, t + 8), (-34, -200), (46, -320), (6, -470)], 9, 6, MOSS, [(.22, 1.6), (.42, 1.6), (.6, 1.5), (.78, 1.3)]), limb([(6, -466), (2, -496), (-6, -520), (-20, -546)], 6, 1.5, FERN)]; L = []
    def leaf(node, over, base, tip, **a): L.append(stalk(node, over, base, 4.4)); L.append(plain(HEART, base, tip, veins=6, y0=.0, y1=.6, lift=.2, fork=.05, w=.007, **a))
    leaf((8, -452), (-8, -476), (-24, -468), (-82, -390), bend=.1, right=.5, left=.95, c=(FERN, LEAF))
    leaf((15, -400), (36, -432), (54, -424), (104, -318), bend=-.12, left=.75, c=(FERN, FERN), vein=LEAF)
    leaf((14, -340), (-10, -372), (-34, -366), (-112, -290), bend=.12, right=.9, left=.85, c=(LEAF, LEAF), vein=FERN)
    leaf((8, -290), (44, -310), (66, -296), (120, -196), bend=-.12, left=1, right=.55, c=(FERN, LEAF))
    leaf((-4, -236), (-34, -262), (-58, -244), (-104, -122), bend=.1, right=1, left=1, c=(LEAF, FERN))
    leaf((-10, -190), (14, -214), (32, -204), (58, -108), bend=-.08, right=.9, left=.9, c=(LEAF, LEAF), vein=FERN)
    p = coiled(48, 35, 96, BLOOM); return [p.back] + o + [p.front] + L, 280, 560

def board(x, back, front, thick, foot):
    """A shelf of pale wood seen a little from above, with the shadow of the pot that stands on it."""
    top, face, edge, dark = "#F8DFC8", "#EDC4A0", "#D79E6E", "#E2B48A"; k = 9
    return (fill(f"M{-x + k} {back}H{x - k}L{x} {front}H{-x}Z", top) + f'<path fill="{edge}" d="M{-foot} -7H{foot * .9:.0f}L{foot + 46} 1Q{foot + 40} {front - 1} {foot + 8} {front - 1}H{-foot * .5:.0f}Z"/>'
            + fill(f"M{-x} {front}H{x}V{front + thick}H{-x}Z", face) + fill(f"M{-x} {front + thick - 3}H{x}V{front + thick}H{-x}Z", edge) + fill(f"M{-x} {front + 4.6}H{x}V{front + 5.4}H{-x}Z", dark))

def ivy():
    """Stands on a shelf, and its vines fall over the edge. The vines run unbroken, a leaf to each side by turns, smaller towards the end."""
    from indoor_square import stem
    t = -72; o = ""; L = []; F = []
    def vine(P, n, a0, big, small, first, side, w=5):
        nonlocal o; o += stem(P, w, 1.4, c=MOSS, lit=LEAF, side=side)
        for i in range(n):
            u = a0 + (1 - a0) * (i / (n - 1)) ** .92; q = bez(P, u); e = first * (-1) ** i; k = i / (n - 1); z = big + (small - big) * k; a = math.radians((58 - 26 * k + 9 * ((i * 5) % 3 - 1)) if i < n - 1 else 6) * e
            r = 0 if i == n - 1 else 9 - 3 * k; b = (q[0] + e * r, q[1] - (r * .35)); tip = (b[0] + math.sin(a) * z, b[1] + math.cos(a) * z)
            if r: o += stem([q, (q[0] + e * r * .3, q[1] - 5), (b[0] - e * 2, b[1] - 3), b], 2.2, 1.6, c=MOSS, lit=None)
            L.append(("ld"[(i * 2 + (first > 0)) % 3 == 1], lobed(b, tip, .07 * e, 1 - .16 * (e > 0) * (i % 2), 1 - .16 * (e < 0) * (i % 3 == 0))))
    vine([(-18, t + 6), (-78, -170), (-122, -50), (-100, 176)], 11, .24, 50, 24, -1, -1)
    vine([(20, t + 6), (80, -168), (128, -60), (106, 92)], 9, .24, 50, 26, 1, 1)
    vine([(26, t + 6), (56, -122), (70, -20), (54, 178)], 9, .34, 44, 22, -1, 1, 4.4)
    vine([(-24, t + 6), (-54, -118), (-62, -20), (-52, 84)], 7, .36, 44, 24, 1, -1, 4.4)
    for tone, b, z, c in (("d", (-34, -92), (-70, -134), .06), ("d", (34, -92), (72, -132), -.06), ("d", (-12, -98), (-30, -150), .05), ("d", (12, -98), (28, -152), -.05), ("l", (0, -92), (-2, -142), .05),
                          ("d", (-14, -80), (-18, -26), .05), ("l", (-36, -84), (-50, -36), .05), ("l", (10, -86), (16, -34), -.05), ("d", (36, -84), (46, -40), -.06)):
        F.append((tone, lobed(b, z, c)))
    p = clay(44, 33, 72, BLOOM, cut=False); return [board(168, -17, 7, 12, 46), p.back, f'<g class="ig-grow" style="transform-origin:0 -72px">{o}</g>', p.front, f'<g class="ig-grow" style="transform-origin:0 -72px">{shade(L + F, "iv")}</g>'], 340, 160

def peacock():
    """Calathea makoyana: every leaf on its own stalk from the soil."""
    from indoor_square import stem
    t = -84; o = []
    def leaf(x, over, base, tip, **a):
        front = a.pop("front", 0); f = feathered(base, tip, **a); d = (tip[0] - base[0], tip[1] - base[1]); m = math.hypot(*d)
        o.append(f'<g class="ig-stem">{stem([(x, t + 6), over, (base[0] - d[0] / m * 26, base[1] - d[1] / m * 26), (base[0] + d[0] / m * 5, base[1] + d[1] / m * 5)], 5.4, 3.4, c=MOSS, lit=LEAF, side=1 if x > 0 else -1)}</g>'); o.insert(len(o) - (0 if front else 1), f)
    leaf(4, (6, -170), (10, -238), (26, -396), bend=-.05)
    leaf(-8, (-16, -160), (-42, -224), (-104, -362), bend=.08, right=.9)
    leaf(12, (20, -150), (52, -214), (124, -334), bend=-.09, right=.62, back=True)
    leaf(-16, (-30, -150), (-66, -178), (-172, -238), bend=-.16, left=.8)
    leaf(18, (34, -140), (74, -172), (176, -204), bend=.17, right=.85)
    leaf(-20, (-34, -130), (-60, -138), (-160, -92), bend=.17, right=.8)
    leaf(22, (38, -120), (62, -130), (154, -74), bend=-.17, left=.8)
    leaf(-3, (-4, -170), (-2, -226), (-14, -92), bend=.05, front=1)
    p = faceted(50, 37, 84, WATER); return [p.back] + o + [p.front], 340, 410

def staghorn():
    t = -90; o = []
    for n, (x, tx, ty, b, k, c) in enumerate(((-4, -34, -372, .05, 1.05, FERN), (8, 62, -350, -.07, -1.05, LEAF), (-12, -112, -292, .12, 1, LEAF), (16, 128, -262, -.14, -1, FERN),
                                              (-20, -150, -196, .2, 1, FERN), (22, 158, -164, -.22, -1, LEAF), (-26, -148, -92, .3, .95, LEAF), (28, 142, -66, -.32, -.95, FERN))): o.append(frond((x, t + 6), (tx, ty), b, k, c, (n + n // 2) % 2))
    o += [shield((-14, t - 2), (-50, -196), .12, MOSS, "var(--ground)"), shield((16, t - 2), (44, -178), -.12, FERN, LEAF)]
    p = dipped(54, 39, 90, WATER); return [p.back] + o + [p.front], 416, 430
SWORD = [(0, 0), (.034, .02), (.06, .17), (.074, .4), (.071, .64), (.05, .84), (.02, .965), (0, 1.03)]
def blade(base, tip, bend, c, right=1, left=1):
    """Dracaena trifasciata: a stiff sword with a pale hem, folded along its middle, banded across in ragged stripes."""
    l = Leaf(SWORD, base, tip, bend, right, left); w = l.whole(); m = Leaf([(x * .74, y * .985) for x, y in SWORD], base, tip, bend, right, left); m.end = l.end; h = m.halves(); o = cut(w) + fill(w, MOSS) + fill(m.whole(), c[1]) + fill(h[1], c[0])
    for q, tone in ((1, c[0]), (-1, c[1])):
        d = ""
        for i in range(15):
            y = .07 + .84 * i / 15 + .012 * ((i * 7) % 3 - 1); e = q * m.k[q] * m.edge(min(y, .97)); z = .011 * (1 + (i * 5) % 3) / 2
            d += curve([m.at(0, y + .012), m.at(e * .3, y - z), m.at(e * .62, y + z * .8), m.at(e * .97, y - z * .5)])
            if i % 3 == 1: d += curve([m.at(e * .1, y + .03), m.at(e * .45, y + .022 + z), m.at(e * .9, y + .026)])
        o += line(d, FERN if tone == LEAF else LEAF, .9)
    return hang(l, o)

def snake():
    """Snake plant: swords straight from the soil, the tall ones behind."""
    t = -78; o = []
    for x, tx, ty, b, c, r, f in ((-6, -18, -452, .03, (FERN, LEAF), 1, 1), (10, 36, -418, -.04, (LEAF, FERN), 1, .8), (-18, -64, -372, .05, (LEAF, FERN), .85, 1), (22, 84, -330, -.07, (FERN, LEAF), 1, .7),
                                  (2, 6, -340, -.02, (LEAF, LEAF), .9, .9), (-26, -104, -268, .08, (FERN, FERN), .7, 1), (28, 112, -230, -.09, (LEAF, FERN), 1, .9), (-10, -38, -250, .04, (FERN, LEAF), 1, .8), (14, 44, -196, -.05, (LEAF, FERN), .9, 1)):
        o.append(blade((x, t + 6), (tx, ty), b, c, r, f))
    p = clay(46, 34, 78, BLOOM); return [p.back] + o + [p.front], 260, 470

PLANTS = [("Rubber plant", ficus), ("Staghorn fern", staghorn), ("Monstera", monstera), (("Ivy", ivy), ("Peacock plant", peacock)), ("Philodendron", philodendron)]

def _svg(name, f):
    parts, w, h = f(); low = 206 if f is ivy else 0
    return f'<svg style="--w:{w}" viewBox="{-w / 2:g} {-h} {w} {h + low}" role="img" aria-label="{name}">{"".join(parts)}</svg>', w

def html():
    out = []
    for p in PLANTS:
        if callable(p[1]): out.append(_svg(*p)[0]); continue
        (top, a), (foot, b) = _svg(*p[0]), _svg(*p[1])
        out.append(f'<div class="ig-pair" style="--w:{b};--top:{a / b:.3f}">{top}{foot}</div>')   # the shelf over the floor
    return "".join(out)

def site():
    """Put the plants on the website prototype, one to a screen with text between: the square with the statement beside it, then the staghorn on the line over How it works,
    the snake plant beside the list, the philodendron in the footer, to the right of the text."""
    here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, "prototypes", "indoor-plant-care", "index.html"); sq = os.path.join(here, "assets/indoor-plant-care/guide/plants-square.svg"); s = open(root).read()
    def one(n, f): _, w, h = f(); return f'<div class="floor grow p-{f.__name__}" style="--r:{w / h:.3f}">{_svg(n, f)[0]}</div>'
    for key, block in (("square", f'<div class="floor is-square"><img class="square" src="../../assets/indoor-plant-care/guide/plants-square.svg?v={int(os.path.getmtime(sq))}" width="1000" height="1000" alt="A monstera in a blue pot fills the square to its edges, a rubber plant in a white pot stands before it"><p class="statement d rv">We care for office plants with a simple, process tailored to your office, or residential space and budget</p></div>'),
                       ("staghorn", one("Staghorn fern", staghorn)), ("philodendron", one("Philodendron", philodendron)), ("shelf", f'<div class="shelf grow">{_svg("Snake plant", snake)[0]}</div>')):
        a, b = f"<!-- {key} -->", f"<!-- /{key} -->"
        i, j = s.index(a), s.index(b); s = s[:i] + a + block + s[j:]
    open(root, "w").write(s)

if __name__ == "__main__":
    site()
