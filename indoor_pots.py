"""Indoor Plant Care pots, solid: turned, fluted, coiled, faceted and dipped forms seen a little from above, so the mouth, the soil and the thickness
of the wall show. Every form is worked out from its profile and lit from the upper left; the shade is a flat step of the pot's own colour, never a gradient.

    back, front = clay(top, foot, h, BLOOM)     # the plant goes between the two
A profile is a list of (radius, height). The lowest point of a pot is y = 0.
"""
import math
from collections import namedtuple
E = .2                                          # how round the rings look: the sine of the angle the eye looks down at
FERN, LEAF, MOSS, BLOOM, WATER = "#027725", "#009C1F", "#837A02", "#F37702", "#0589CA"
def mix(a, b, t): return "#" + "".join(f"{round(int(a[i:i+2], 16) * (1 - t) + int(b[i:i+2], 16) * t):02X}" for i in (1, 3, 5))
# from the lit side to the dark one
TONES = {BLOOM: ("#FF9A3D", BLOOM, "#D96200", "#B54E00", "#8A3B00"), WATER: ("#3FAAE0", WATER, "#0473AF", "#035C90", "#03456E"),
         "#fff": ("#FFFFFF", "#FFFFFF", "#F8DFC8", "#EDC4A0", "#D79E6E")}
SOIL, CRUMB, DEEP = "#4A3B12", MOSS, "#2F260B"

Pot = namedtuple("Pot", "back front")
class Form:
    def __init__(s, x, y, base): s.x, s.y0 = x, y - base * E
    def p(s, r, h, a): t = math.radians(a); return f"{s.x + r * math.sin(t):.1f} {s.y0 - h + r * E * math.cos(t):.1f}"
    def arc(s, r, h, a, b): return f"A{r:.1f} {r * E:.1f} 0 0 {0 if b > a else 1} {s.p(r, h, b)}"
    def band(s, P, c, a=-90, b=90):
        """The part of the surface between two angles; 0 faces us, -90 is the left edge."""
        d = f"M{s.p(*P[0], a)}{s.arc(*P[0], a, b)}" + "".join("L" + s.p(*q, b) for q in P[1:]) + s.arc(*P[-1], b, a) + "".join("L" + s.p(*q, a) for q in P[-2:0:-1]) + "Z"
        return f'<path fill="{c}" d="{d}"/>'
    def disc(s, r, h, c): return f'<ellipse cx="{s.x:.1f}" cy="{s.y0 - h:.1f}" rx="{r:.1f}" ry="{r * E:.1f}" fill="{c}"/>'
    def ring(s, r, h, c, w=1.2, a=-90, b=90): return f'<path fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" d="M{s.p(r, h, a)}{s.arc(r, h, a, b)}"/>'
    def round(s, P, T, gloss=True):
        """A smooth surface: two steps of shade on the right, a thin one on the left edge, a light on the left."""
        return s.band(P, T[1]) + s.band(P, T[2], 24, 90) + s.band(P, T[3], 50, 90) + (s.band(P, T[0], -56, -36) + s.band(P, T[0], -31, -28) if gloss else "")
    def mouth(s, R, r, h, T, deep=5):
        """The rim from above, the inner wall and the soil. Returns what lies behind the plant, and the soil in front of its stems."""
        k = r * .985; n = 28; X = [k * math.sin(math.pi * (i / n - .5)) for i in range(n + 1)]; q = lambda x, a: E * math.sqrt(max(0, a * a - x * x)); Y = s.y0 - h
        near = lambda x: min(Y + q(x, r), Y + deep + q(x, k))
        def area(top): return "M" + "L".join(f"{s.x + x:.1f} {min(top(x), near(x)):.1f}" for x in X) + "L" + "L".join(f"{s.x + x:.1f} {near(x):.1f}" for x in X[::-1]) + "Z"
        far = lambda x: Y + deep - q(x, k); mid = lambda x: Y + deep + q(x, k) * .18 + 1.1 * math.sin(x * .55) + .7 * math.sin(x * 1.3 + 1)
        g = lambda i: ((i * .618034) % 1 * 2 - 1, (i * .754878) % 1)
        def crumbs(a, b, n, o=0):
            z = ""
            for i in range(n):
                u, v = g(i + o); x = u * k * .86; y = a(x) + 2 + (b(x) - a(x) - 3.4) * v; w = 1.1 + (i * 7 % 5) * .28
                if b(x) - a(x) > 4: z += f'<ellipse cx="{s.x + x:.1f}" cy="{y:.1f}" rx="{w * r / 48:.1f}" ry="{w * .6 * r / 48:.1f}" fill="{(CRUMB, DEEP)[i % 3 == 1]}"/>'
            return z
        back = s.disc(R, h, T[0]) + s.disc(r, h, T[3]) + f'<path fill="{T[4]}" d="M{s.p(r, h, 90)}A{r:.1f} {r * E:.1f} 0 0 0 {s.x:.1f} {Y - r * E:.1f}L{s.x:.1f} {Y + deep:.1f}Z"/>' + f'<path fill="{SOIL}" d="{area(far)}"/>' + crumbs(far, mid, 22)
        return back, f'<path fill="{SOIL}" d="{area(mid)}"/>' + crumbs(mid, near, 16, 40)
    def lip(s, R, r, h, T):
        """The near half of the rim's upper face, over the soil."""
        n = 24; a = [f"L{s.p(r, h, 90 - 180 * i / n)}" for i in range(n + 1)]
        return f'<path fill="{T[0]}" d="M{s.p(R, h, -90)}{s.arc(R, h, -90, 90)}{"".join(a)}Z"/>'
    def edge(s, P): return "M" + s.p(*P[0], -90) + "".join("L" + s.p(*q, -90) for q in P[1:]) + s.arc(*P[-1], -90, 90) + "".join("L" + s.p(*q, 90) for q in P[-2::-1])

def _done(s, back, front, P, cut): return Pot(back, (f'<path class="ig-cut" d="{s.edge(P)}"/>' if cut else "") + front)
def _saucer(s, S, T, h):
    """What lies under the pot, and its near wall, which stands before the pot's foot."""
    P = [(S, h), (S - h * .55, 0)]; i = S - h * .32
    return s.disc(S, h, T[0]) + s.disc(i, h, T[3]), s.lip(S, i, h, T) + s.round(P, T), P

def clay(top, foot, h, c, x=0, y=0, cut=True, saucer=True):
    """The thrown flowerpot: a rolled rim that throws a shadow, turning lines, a saucer."""
    T = TONES[c]; R = top + 7; u = top / 52; S = foot + 15 * u; sh = 9 * u if saucer else 0; s = Form(x, y, S - sh * .55 if saucer else foot); H = h - (S if saucer else foot) * E + 3 * u; L = 20 * u; f = 3 * u if saucer else 0
    k = lambda z: foot + (top - 1.5 * u - foot) * (z - f) / (H - L - f); back, soil = s.mouth(R, top - 2 * u, H, T, 5 * u); body = [(k(H - L), H - L), (foot, f)]; rim = [(R, H), (R + .8 * u, H - 4 * u), (R - .5 * u, H - L)]
    o = s.round(body, T) + s.band([(k(H - L), H - L), (k(H - L - 7 * u), H - L - 7 * u)], T[3]) + s.band([(k(H - L), H - L), (k(H - L - 7 * u), H - L - 7 * u)], T[4], 30, 90)
    for q, w in ((.3, 1.3), (.35, .8), (.72, .8)):
        z = f + (H - L - f) * q; o += s.ring(k(z), z, T[3], w * u, -84, 88) + s.ring(k(z), z - 1.5 * u, T[0], .8 * u, -80, 10)
    a = b = ""; P = rim + body
    if saucer: a, b, Q = _saucer(s, S, T, sh); P = rim + [(k(sh), sh)] + Q
    o += s.round(rim, T) + s.band([(R + .4 * u, H - L + 4 * u), (R - .5 * u, H - L)], T[3], -88, 90) + s.ring(R + .5 * u, H - L + 4 * u, T[0], .8 * u, -80, 0)
    return _done(s, back, soil + a + o + b + s.lip(R, top - 2 * u, H, T), P, cut)

def _tone(T, n):
    """n: a normal (across, up, towards us)."""
    m = math.sqrt(sum(q * q for q in n)) or 1; v = (-.62 * n[0] + .42 * n[1] + .66 * n[2]) / m
    return T[0] if v > .86 else T[1] if v > .6 else T[2] if v > .3 else T[3] if v > 0 else T[4]

def fluted(top, foot, h, c, x=0, y=0, cut=True, n=26):
    """Upright ribs, each with a lit and a shaded side, between a plain rim and a plain base."""
    T = TONES[c]; u = top / 52; R = top + 5 * u; F = foot + 3 * u; s = Form(x, y, F); H = h - F * E + 3 * u; L, B = 13 * u, 8 * u; back, soil = s.mouth(R, top - 2 * u, H, T, 5 * u)
    k = top - 1 * u; body = [(k, H - L), (foot, B)]; o = s.band(body, T[2]); w = 180 / (n / 2)
    for i in range(n // 2):
        a = -90 + i * w
        for j, (q, z, t) in enumerate(((0, .22, -58), (.22, .62, -14), (.62, .86, 30), (.86, 1, 66))):
            m = math.radians(a + w * .5 + t); o += s.band(body, _tone(T, (math.sin(m), .12, math.cos(m))), a + w * q, a + w * z)
    g = 6 * u; r2 = k + (foot - k) * g / (H - L - B); o += s.band([(k, H - L), (r2, H - L - g)], T[4])
    rim, base = [(R, H), (R, H - L)], [(foot + 1 * u, B), (F, B - 2 * u), (F, 0)]
    o += s.round(base, T) + s.ring(foot + 1 * u, B, T[0], 1.2 * u, -88, 20) + s.round(rim, T) + s.ring(R, H - L + 2.6 * u, T[3], 1 * u, -88, 88)
    return _done(s, back, soil + o + s.lip(R, top - 2 * u, H, T), rim + body + base, cut)

def coiled(top, foot, h, c, x=0, y=0, cut=True, n=6):
    """Built from rolls of clay laid one on the other."""
    T = TONES[c]; u = top / 52; s = Form(x, y, foot); H = h - foot * E + 3 * u; R = top + 5 * u; back, soil = s.mouth(R - 2 * u, top - 3 * u, H, T, 5 * u); o = ""; t = H / n; P = []
    for i in range(n):
        z0, z1 = H - i * t, H - (i + 1) * t; r = lambda z: foot + (R - foot) * (max(z, 0) / H) ** .75 - 2 * u
        C = [(r(z0 - t * q) + 4.2 * u * math.sin(math.pi * q) ** .6 - 1, z0 - t * q) for q in (j / 10 for j in range(11))]; P += C
        o += s.band(C, T[1]) + s.band(C[:4], T[0], -72, 4) + s.band(C, T[2], 30, 90) + s.band(C[7:], T[2]) + s.band(C, T[3], 58, 90) + s.band(C[8:], T[3], -86, 90) + s.band(C[7:], T[4], 40, 90)
    return _done(s, back, soil + o + s.lip(R - 2 * u, top - 3 * u, H, T), P, cut)

def faceted(top, foot, h, c, x=0, y=0, cut=True, n=12):
    """Cut in flat triangles, every one with its own light."""
    T = TONES[c]; u = top / 52; s = Form(x, y, foot); H = h - foot * E + 3 * u; R = top + 4 * u; L = 7 * u; back, soil = s.mouth(R, top - 2 * u, H, T, 5 * u); Z = [H - L, H * .62, H * .3, 0]; A = [R - 1 * u, R + 1 * u, foot + (R - foot) * .62, foot]; o = ""
    V = lambda i, j: (A[j] * math.sin(math.radians(360 / n * (i + j % 2 / 2))), Z[j], A[j] * math.cos(math.radians(360 / n * (i + j % 2 / 2))))
    q = lambda v: f"{s.x + v[0]:.1f} {s.y0 - v[1] + v[2] * E:.1f}"; tri = []
    for j in range(3):
        for i in range(n):
            k = i + j % 2; tri += [(V(i, j), V(i + 1, j), V(k, j + 1)), (V(k, j + 1), V(k - 1, j + 1), V(i, j))]
    o = s.band([(A[0], Z[0]), (A[0], Z[0] - 4 * u)], T[2]); pts = []
    for a, b, d in tri:
        e, f = [b[i] - a[i] for i in range(3)], [d[i] - a[i] for i in range(3)]; m = [e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0]]; g = [(a[i] + b[i] + d[i]) / 3 for i in range(3)]
        if m[0] * g[0] + m[2] * g[2] < 0: m = [-v for v in m]
        if m[2] + m[1] * E > 0: z = _tone(T, m); o += f'<path fill="{z}" stroke="{z}" stroke-width=".6" stroke-linejoin="round" d="M{q(a)}L{q(b)}L{q(d)}Z"/>'
    rim = [(R, H), (R, H - L)]; o += s.round(rim, T) + s.ring(R, H - L, T[4], 1 * u, -88, 90)
    return _done(s, back, soil + o + s.lip(R, top - 2 * u, H, T), rim + list(zip(A, Z))[1:], cut)

def dipped(top, foot, h, c, x=0, y=0, cut=True, clay_=BLOOM):
    """A round-bellied pot of bare clay dipped in glaze, the glaze run down in drops; it stands on a turned foot."""
    T, K = TONES[c], TONES[clay_]; u = top / 52; s = Form(x, y, foot + 1 * u); H = h - foot * E + 3 * u; R = top + 4 * u; back, soil = s.mouth(R, top - 2 * u, H, T, 5 * u); F = 7 * u; N = 16
    def r(z): q = (z - F) / (H - 9 * u - F); q = min(1, max(0, q)); return foot - 1 * u + (top - 1 * u - foot) * q ** .55 + 7 * u * math.sin(math.pi * q ** .8)
    B = [(r(z), z) for z in (H - 9 * u - (H - 9 * u - F) * i / N for i in range(N + 1))]; o = s.round(B, K)
    for q in (.16, .22): z = F + (H - F) * q; o += s.ring(r(z), z, K[3], 1 * u, -86, 88)
    low = lambda a, d=0: H * .5 - d + 3.2 * u * math.sin(a * .11 + 1) - sum(w * math.exp(-((a - m) / 5.5) ** 4) for m, w in ((-66, 7 * u), (-34, 15 * u), (-8, 6 * u), (17, 19 * u), (46, 9 * u), (72, 14 * u)))
    def glaze(a, b, t, d=0):
        A = [a + (b - a) * i / 60 for i in range(61)]; top_ = B[0]
        return f'<path fill="{t}" d="M{s.p(*top_, a)}{s.arc(*top_, a, b)}' + "".join(f"L{s.p(r(low(q, d)) + .5, low(q, d), q)}" for q in A[::-1]) + "".join(f"L{s.p(*q, a)}" for q in B[::-1] if q[1] > low(a, d)) + 'Z"/>'
    o += glaze(-90, 90, K[3], 2.4 * u) + glaze(-90, 90, T[1]) + glaze(24, 90, T[2]) + glaze(50, 90, T[3]) + glaze(-54, -36, T[0]) + s.band(B[:3], T[3])
    rim, base = [(R, H), (R + .8 * u, H - 4 * u), (R - 1 * u, H - 9 * u)], [(foot - 1 * u, F), (foot + 1 * u, 0)]
    o = s.round(base, K) + s.band([base[0], (foot - .5 * u, F * .6)], K[3]) + o + s.round(rim, T)
    return _done(s, back, soil + o + s.lip(R, top - 2 * u, H, T), rim + B + base, cut)
