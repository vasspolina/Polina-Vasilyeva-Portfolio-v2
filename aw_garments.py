"""Alexander Wang bodywear: the nine garments in axonometry, hollow, as if worn. Same drawing language as aw_axo.py.

Each garment keeps the cut of its flat (seen straight on it is the same drawing) and is laid over a body: a front and a back
surface, z over (x, y), plus tubes for legs and sleeves. Edges, seams and contours are drawn where nothing stands in front.
x right, y down, z to the viewer, in the units of aw_art's flats.

    python3 aw_garments.py       # writes aw_garments.json (needs numpy); aw_art.garment() reads it
"""
import json, math, os
import numpy as np
from aw_art import _cv, SPLIT
HERE = os.path.dirname(os.path.abspath(__file__))
TURN, TILT = math.radians(32), math.radians(24)      # seen from the front left, from a little above
R = np.array([[math.cos(TURN), 0, math.sin(TURN)], [-math.sin(TURN) * math.sin(TILT), math.cos(TILT), math.cos(TURN) * math.sin(TILT)],
              [-math.sin(TURN) * math.cos(TILT), -math.sin(TILT), math.cos(TURN) * math.cos(TILT)]])      # page x, page y, nearness
cv = lambda *p, n=80: np.array(_cv(*p, n=n), float)
mir = lambda l: np.array(l) * [-1, 1]
root = lambda v: np.sqrt(np.clip(v, 0, 1))
smooth = lambda t: (lambda u: u * u * (3 - 2 * u))(np.clip(t, 0, 1))
at = lambda c: (lambda y: np.interp(y, *(np.array(sorted(map(tuple, c[:, ::-1]))).T)))       # a curve read as x over y

def inside(P, x, y):
    """Which points lie in polygon P."""
    c = np.zeros(x.shape, bool); a, b = P, np.roll(P, -1, 0)
    for (x1, y1), (x2, y2) in zip(a, b):
        if y1 == y2: continue
        c ^= ((y1 > y) != (y2 > y)) & (x < (x2 - x1) * (y - y1) / (y2 - y1) + x1)
    return c

class Sheet:
    """A surface as a grid of points, the part of it that is cloth, and which way is out."""
    def __init__(s, P, mask, out, skip=0): s.P, s.mask, s.out, s.skip = P, mask, out, skip
def panel(z, side, y0, y1, dom, sign, n=900, bottom=None):
    """Front (sign 1) or back (-1): z(x, y) over the outline dom, the half width at each height being side(y)."""
    t = np.linspace(-1, 1, n) * math.pi / 2; y = np.linspace(y0, y1, n)
    if bottom: y = np.sort(np.concatenate([y[::2], bottom[0] + (bottom[1] - bottom[0]) * np.sin(np.linspace(0, math.pi / 2, n - len(y[::2])))]))
    T, Y = np.meshgrid(t, y); X = side(Y) * np.sin(T); return Sheet(np.stack([X, Y, sign * z(X, Y)], -1), inside(dom, X, Y), sign)
def tube(rings, skip=0): P = np.array(rings); return Sheet(P, np.ones(P.shape[:2], bool), 0, skip)

def normal(S):
    a, b = np.gradient(S.P, axis=0), np.gradient(S.P, axis=1); N = np.cross(b, a)
    if S.out: N *= np.sign(N[..., 2:3]) * S.out
    else:
        c = S.P.mean(1, keepdims=True); N *= np.sign((N * (S.P - c)).sum(-1).mean())
    return N / np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-9)
def contour(S, N):
    """Where the surface turns away from the eye: the zero line of its facing, as segments chained into lines."""
    f = N @ R[2]; f = np.where(f == 0, 1e-12, f); k = 3; f, P, M = f[::k, ::k], S.P[::k, ::k], S.mask[::k, ::k].copy(); seg = []
    M[:S.skip] = False      # not in the seam itself
    for i, j in np.argwhere(M[:-1, :-1] & M[1:, :-1] & M[:-1, 1:] & M[1:, 1:]):
        q = []
        for a, b in (((i, j), (i, j + 1)), ((i, j + 1), (i + 1, j + 1)), ((i + 1, j + 1), (i + 1, j)), ((i + 1, j), (i, j))):
            u, v = f[a], f[b]
            if u * v < 0: q.append((tuple(sorted((a, b))), P[a] + (P[b] - P[a]) * u / (u - v)))
        if len(q) == 2: seg.append(q)
    ends = {}
    for n, s in enumerate(seg):
        for e, _ in s: ends.setdefault(e, []).append(n)
    used, out = set(), []
    for n in range(len(seg)):
        if n in used: continue
        used.add(n); line = [seg[n][0], seg[n][1]]
        for back in (0, 1):
            while True:
                m = [q for q in ends[line[-1][0]] if q not in used]
                if not m: break
                used.add(m[0]); s = seg[m[0]]; line.append(s[1] if s[0][0] == line[-1][0] else s[0])
            line.reverse()
        if len(line) > 9: out.append(soft(np.array([p for _, p in line])))
    return out

def soft(l, n=9):
    """Take the grid's grain out of a contour, its ends staying put."""
    q = np.pad(l, ((n, n), (0, 0)), "edge"); q[:n], q[-n:] = 2 * l[0] - l[1:n + 1][::-1] if len(l) > n else l[0], 2 * l[-1] - l[-n - 1:-1][::-1] if len(l) > n else l[-1]
    w = np.hanning(2 * n + 3)[1:-1]; o = np.stack([np.convolve(q[:, k], w / w.sum(), "valid") for k in range(3)], 1); o[0], o[-1] = l[0], l[-1]; return o
def joined(L, reach=8, more=()):
    """Lines that stop just short of another are run on to meet it."""
    o = [list(map(tuple, l)) for l in L]
    for i, l in enumerate(o):
        P = np.concatenate([np.array(m) if len(m) > 2 else np.linspace(m[0], m[-1], 30) for j, m in enumerate(o) if j != i] + list(more))
        for e in (0, -1):
            w = P - l[e]; d = np.hypot(*w.T); t = np.array(l[e]) - np.array(l[min(6, len(l) - 1)] if e == 0 else l[-min(7, len(l))]); t = t / max(np.hypot(*t), 1e-9)
            if d.min() < .05: continue
            c = np.where((w @ t) / np.maximum(d, 1e-9) > .7, d, np.where(d < 1.2, d, 1e9)); k = int(c.argmin())     # onward, not sideways
            if c[k] < reach: l.insert(0, tuple(P[k])) if e == 0 else l.append(tuple(P[k]))
    return [np.array(l) for l in o]
def draw(sheets, edges, seams):
    """Visible parts of all lines, on the page. edges are cut cloth, seen from both sides; seams only from outside: (line, way out)."""
    px = 3.0; pts = []; con = []
    for S in sheets:
        N = normal(S); con += contour(S, N); pts.append(S.P[S.mask])
    Q = np.concatenate(pts) @ R.T; lo = Q[:, :2].min(0) - 6; w, h = np.ceil((Q[:, :2].max(0) - lo + 6) * px).astype(int)
    Z = np.full(w * h, -1e9); i = ((Q[:, :2] - lo) * px).astype(int); np.maximum.at(Z, i[:, 1] * w + i[:, 0], Q[:, 2]); Z = Z.reshape(h, w)
    def wide(A, f):                                    # each point takes the nearest (or farthest) of its neighbours
        for ax in (0, 1): A = f(f(A, np.roll(A, 1, ax)), np.roll(A, -1, ax))
        return A
    near = wide(wide(wide(Z, np.maximum), np.minimum), np.minimum)      # pinholes closed; then an edge is not hidden by its own cloth
    def seen(l, eps, facing=None, least=3):
        l = np.asarray(l); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(l, axis=0), axis=1))]; m = max(8, int(d[-1] / .5)); t = np.linspace(0, d[-1], m)
        g = np.stack([np.interp(t, d, l[:, k]) for k in range(3)], 1); q = g @ R.T; i = ((q[:, :2] - lo) * px).astype(int)
        ok = q[:, 2] > near[np.clip(i[:, 1], 0, h - 1), np.clip(i[:, 0], 0, w - 1)] - eps
        if facing is not None: ok &= facing(g) @ R[2] > .02
        for want in (True, False):                     # close pinholes, drop crumbs
            a = 0
            while a < m:
                b = a
                while b < m and ok[b] == ok[a]: b += 1
                if ok[a] != want and b - a < 8 and (want is False or 0 < a and b < m): ok[a:b] = want
                a = b
        o = []; a = 0
        while a < m:
            b = a
            while b < m and ok[b] == ok[a]: b += 1
            if ok[a] and b - a > least: o.append(q[a:b, :2])
            a = b
        return o
    cut, con = [p for l in edges for p in seen(l, 2.2)], [p for l in con for p in seen(l, 3.2, None, 14)]
    size = lambda l: np.hypot(*np.diff(l, axis=0).T).sum()
    held = lambda l, L: any(np.hypot(*(m - l[e]).T).min() < 5 for m in L if m is not l and size(m) > size(l) for e in (0, -1))
    cut = [l for l in cut if size(l) > 8]; big = cut + [l for l in con if size(l) > 45 or held(l, cut + con)]      # a short contour that touches nothing is only a dimple
    fine = [p for l, f in seams for p in seen(l, 2.2, f, 12)]; fine = [l for l in fine if size(l) > 45 or held(l, big)]; big = joined(big, more=fine)
    return [thin(l) for l in big], [thin(l) for l in fine]
def thin(l, e=.02):
    """Douglas-Peucker: fewer points, the same line."""
    keep = [0, len(l) - 1]; st = [(0, len(l) - 1)]
    while st:
        a, b = st.pop(); v = l[b] - l[a]; m = np.hypot(*v)
        if b - a < 2: continue
        c = l[a + 1:b] - l[a]; d = np.abs(c[:, 0] * v[1] - c[:, 1] * v[0]) / m if m > 1e-9 else np.hypot(c[:, 0], c[:, 1]); i = int(d.argmax())
        if d[i] > e: keep.append(a + 1 + i); st += [(a, a + 1 + i), (a + 1 + i, b)]
    return l[sorted(keep)]

def on(z, l, sign=1): l = np.asarray(l, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(l, axis=0).T))]; t = np.linspace(0, d[-1], max(len(l), 400)); l = np.c_[np.interp(t, d, l[:, 0]), np.interp(t, d, l[:, 1])]; return np.c_[l, sign * z(l[:, 0], l[:, 1])]
def out(z, sign):
    def f(g, e=.4): x, y = g[:, 0], g[:, 1]; N = np.c_[-(z(x + e, y) - z(x - e, y)) / (2 * e), -(z(x, y + e) - z(x, y - e)) / (2 * e), np.ones(len(x))]; N[:, 2] *= sign; return N / np.linalg.norm(N, axis=1, keepdims=True)
    return f
both = lambda l: np.concatenate([l, mir(l)[::-1][1:]])      # from the side to the middle and on to the other side

# ---------- the garments ----------
def bottoms(name):
    brief = name == "briefs"; sy = (87.5, 40) if brief else (89.5, 31)
    waist, side = cv((93, -3), ((62, 6), (30, 9), (0, 9))), cv((93, -3), sy)
    leg = cv(sy, ((56, 46), (29, 68), (17.5, 108))) if brief else cv(sy, ((48, 36), (18, 58), (9, 122)))
    yb = 113 if brief else 126; w = leg[-1][0]; B = 47
    rear = cv(sy, ((74, 62), (w + 5, 80), (w, 108))) if brief else cv(sy, ((40, 35), (10, 44), (5, 86)), ((5, 100), (w - 2, 112), (w, 122)))
    sx = at(np.r_[side, [[sy[0], yb]]]); y0 = 24
    b = lambda y: B * np.where(y > y0, root(1 - ((y - y0) / (yb - y0)) ** 2), 1); z = lambda x, y: b(y) * root(1 - (x / sx(y)) ** 2)
    top = both(waist); dom = lambda l: np.r_[top[::-1], side, l, [[w, yb], [-w, yb]], mir(l)[::-1], mir(side)[::-1]]
    S = [panel(z, sx, -3, yb, dom(l), s, bottom=(y0, yb)) for l, s in ((leg, 1), (rear, -1))]
    drop = np.array([[w, y] for y in np.linspace(leg[-1][1], yb, 40)])
    E = [on(z, top, s) for s in (1, -1)] + [on(z, m(np.r_[l, drop]), s) for l, s in ((leg, 1), (rear, -1)) for m in (np.array, mir)]
    band = top + [0, 19]; band[:, 0] *= sx(band[0, 1]) / band[0, 0]; q = [(on(z, band, s), out(z, s)) for s in (1, -1)]
    return S, E, q
def boxers():
    waist, side = cv((76, 0), ((50, 4), (25, 5), (0, 5))), cv((76, 0), (78, 24), ((82, 58), (88, 96), (92, 128)))
    c = 101; ins = cv((0, c), ((4, 112), (9, 125), (14, 138))); hem = lambda u: 138 - 10 * u ** 1.6; sx = at(np.r_[side, [[93.2, 139]]]); ix = at(ins); B = 45
    def z(x, y):
        s = sx(y); w = np.clip((y - 30) / (c - 30), 0, 1) ** 2; x = np.abs(x); return B * ((1 - w) * root(1 - (x / s) ** 2) + w * .97 * root(1 - ((x - s / 2) / (s / 2)) ** 2))
    top = both(waist); dom = np.r_[top[::-1], [[200, 0], [200, c + 1], [-200, c + 1], [-200, 0]]]; S = [panel(z, sx, 0, c + .4, dom, s) for s in (1, -1)]; E = [on(z, top, s) for s in (1, -1)]; q = []
    ph = np.linspace(0, 2 * math.pi, 700)
    def ring(t, m):      # t from the crotch to the hem
        u = (np.cos(ph) + 1) / 2; y = c + (hem(u) - c) * t; lo, hi = ix(y), sx(y); return np.c_[m * ((lo + hi) / 2 + (hi - lo) / 2 * np.cos(ph)), y, .97 * B * (1 - .06 * t) * np.sin(ph)]
    for m in (1, -1): S.append(tube([ring(t, m) for t in np.linspace(0, 1, 500)], 1)); E.append(ring(1, m)); L = ring(.74, m); q.append((L, lambda g, m=m, L=L: (lambda v: v / np.linalg.norm(v, axis=1, keepdims=True))((g - L.mean(0)) * [1, 0, 1])))
    band = top + [0, 19]; band[:, 0] *= sx(band[0, 1]) / band[0, 0]; q += [(on(z, band, s), out(z, s)) for s in (1, -1)]
    fly = cv((22, 23), ((35, 52), (27, 84), (0, c - 1))); q += [(on(z, m(fly)), out(z, 1)) for m in (np.array, mir)]
    return S, E, q
def tops(name):
    """Tanks, crewnecks and bralettes: a trunk closed over the shoulders, with openings for the neck and the arms."""
    bra, tee = "bralettes" in name, "crewnecks" in name; E, q, S = [], [], []
    if bra:
        v = name[0] == "v"; t, lo = ((90, -4), (88, 27)) if v else ((88, 6), (86, 31)); topy = -104 if v else -108
        neck = cv((34, topy), ((33, -62), (22, -26), (0, -2))) if v else cv((42, topy), (42, -54), ((36, -30), (20, -8), (0, 5))); arm = cv((54, topy), ((56, -58), (63, -24), t)) if v else cv((49, topy), (49, -54), ((54, -30), (66, -8), t))
        back = cv((34, topy), ((33, -50), (26, -10), (0, -4))) if v else cv((42, topy), (42, -40), ((38, -12), (20, 5), (0, 5))); armb = cv((54, topy), ((55, -46), (62, -10), t)) if v else cv((49, topy), (49, -40), ((52, -14), (64, 2), t))
        side = cv(t, lo); hem = cv(lo, ((58, lo[1] + 5), (28, lo[1] + 6), (0, lo[1] + 6))); B, r = 46, 84; line = lambda x: topy
    elif tee:
        hs, sh, ua = (28, -98), (61, -85.5), (68, -35); neck = cv(hs, ((27, -80), (16, -67), (0, -67))); back = cv(hs, ((20, -92), (8, -89), (0, -89))); arm = armb = np.r_[[hs], cv(sh, ((57.5, -70), (55, -50), ua))]; topy = -98
        side = cv(ua, ((66.5, -14), (64, 2), (65.2, 22)), ((66.4, 40), (66, 74), (69, 100))); hem = cv((69, 100), ((50, 103.4), (24, 102.8), (0, 102.8))); B, r = 34, 52; line = lambda x: np.interp(np.abs(x), (0, 28, 61, 70), (-98, -98, -85.5, -82))
    else:
        rc = "racer" in name; x0, x1 = (24, 38) if rc else (28, 46); topy = -104; arm = cv((x1, topy), ((36, -66), (40, -38), (64, -22))) if rc else cv((x1, topy), ((46, -62), (50, -36), (66, -22)))
        armb = cv((x1, topy), ((20, -74), (18, -40), (64, -22))) if rc else arm; side = cv(arm[-1], ((arm[-1][0], 20), (67, 62), (68, 100))); hem = cv((68, 100), ((46, 103), (22, 104), (0, 104)))
        neck = cv((x0, topy), ((24, -66), (14, -48), (0, -48))) if rc else cv((x0, topy), ((28, -58), (17, -38), (0, -38))); back = cv((x0, topy), ((x0 - 6, -84), (12, -78), (0, -78))) if rc else cv((x0, topy), ((26, -78), (16, -70), (0, -70))); B, r = 36, 60; line = lambda x: topy
    y1 = hem[:, 1].max(); yt = side[0][1]; sx = at(np.r_[side, [[side[-1][0], y1 + 1]]]); wide = lambda y: np.where(y < yt, sx(yt), sx(y))
    z = lambda x, y: B * root(1 - (x / wide(y)) ** 2) ** .9 * root(1 - (1 - np.clip((y - line(x)) / r, 0, 1)) ** 2)
    bottom = both(hem); D = lambda n, a: np.r_[both(n)[::-1][::-1], mir(a), mir(side), bottom[::-1], side[::-1], a[::-1]]
    for n, a, s in ((neck, arm, 1), (back, armb, -1)):
        S.append(panel(z, wide, topy, y1, D(n, a), s)); E += [on(z, both(n), s), on(z, bottom, s)]
        if not tee: E += [on(z, m(a), s) for m in (np.array, mir)]
    if bra:
        band = bottom - [0, 16]; band[:, 0] *= sx(band[0, 1]) / band[0, 0]; q += [(on(z, band, s), out(z, s)) for s in (1, -1)]
    if tee:
        long = name[0] == "l"
        o, i = (cv(sh, ((74, -80), (84, -67), (89, -47)), ((94, -24), (101, -8), (103.5, 12)), ((106, 34), (107.5, 68), (112, 103))), cv(ua, ((74.5, -16), (80, 4), (83, 22)), ((87.5, 48), (89, 80), (90.5, 107)))) if long else (cv(sh, ((75, -80), (84, -71), (92, -61)), ((100, -51), (108, -42), (114, -31.5))), cv(ua, ((76, -25), (82, -17), (86.5, -7))))
        def even(l, m=500): d = np.r_[0, np.cumsum(np.hypot(*np.diff(l, axis=0).T))]; t = np.linspace(0, d[-1], m); return np.c_[np.interp(t, d, l[:, 0]), np.interp(t, d, l[:, 1])]
        o, i = even(o), even(i); seam = even(arm[1:], 400); ph = np.linspace(0, 2 * math.pi, 700); c = np.cos(ph)
        k = (1 - c) / 2; a0 = np.c_[np.interp(k, np.linspace(0, 1, 400), seam[:, 0]), np.interp(k, np.linspace(0, 1, 400), seam[:, 1])]; a0 = np.c_[a0, np.sign(np.sin(ph)) * z(a0[:, 0], a0[:, 1])]
        def ring(n, m):
            t = n / 499; p = o[n] * (1 - k)[:, None] + i[n] * k[:, None]; h = np.hypot(*(o[n] - i[n])) / 2; e = np.c_[p, h * (.86 if long else .8) * np.sin(ph)]; u = smooth(t / (.3 if long else .7)); return (a0 * (1 - u) + e * u + np.c_[(p - a0[:, :2]) * 0, ph * 0]) * [m, 1, 1]
        for m in (1, -1):
            S.append(tube([ring(n, m) for n in range(500)], 9)); E.append(ring(499, m)); L = ring(455 if long else 430, m); q.append((L, lambda g, L=L: (lambda w: w / np.linalg.norm(w, axis=1, keepdims=True))(g - L.mean(0))))
        E.append(on(z, np.array([hs, sh])))      # the far shoulder, a ridge
        q += [(on(z, m(seam), s), out(z, s)) for s in (1, -1) for m in (np.array, mir)]; band = bottom - [0, 7]; q += [(on(z, band * [sx(band[0, 1]) / band[0, 0], 1], s), out(z, s)) for s in (1, -1)]
    return S, E, q
def garment(name): return bottoms(name) if name in ("briefs", "thongs") else boxers() if name == "boxer briefs" else tops(name)

if __name__ == "__main__":
    from multiprocessing.dummy import Pool
    done = Pool(3).map(lambda n: draw(*garment(n)), SPLIT)
    J = {n: [[[[round(float(v), 2) for v in p] for p in l] for l in part] for part in d] for n, d in zip(SPLIT, done)}
    json.dump(J, open(os.path.join(HERE, "aw_garments.json"), "w"), separators=(",", ":")); print({n: [len(a), len(b)] for n, (a, b) in J.items()})
