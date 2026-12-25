"""Bodywear packshots: python3 _mockup/aw/wear.py [names] [--draft]
Patterns are measured off the Alexander Wang garments as sold (ribbed bra and scoop bra top with logo elastic, bike short,
fitted tank). Each is built as layers of cloth seen from above: an outline, a filled volume, folds, a knit, seams and the
logotype as raised yarn or print; then lit by one soft window with real cast shadows. Always whole inside the square."""
import os, re, sys
import cv2, numpy as np
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../.."))
import aw_art
OUT = os.path.join(H, "../out"); WEB = os.path.join(H, "../../assets/alexander-wang/guide")
DRAFT = "--draft" in sys.argv; R = 1200 if DRAFT else 2400
f32 = np.float32
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def blur(a, s): return cv2.GaussianBlur(a, (0, 0), s) if s > .2 else a
def noise(cell, seed, shape):
    g = np.random.default_rng(seed).normal(0, 1, (int(shape[0] / cell[1]) + 4, int(shape[1] / cell[0]) + 4)).astype(f32)
    return cv2.resize(g, (shape[1], shape[0]), interpolation=cv2.INTER_CUBIC)
def spline(P, n=24):
    P = np.array(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]; t = np.linspace(0, 1, n, endpoint=False)[:, None]
        o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack(o + [P[-1:]])
mir = lambda P: np.array(P, float)[::-1] * [-1, 1]

class Shot:
    def __init__(s, w, top, bottom, fill=.80, seed=1):
        s.k = R * fill / max(w, bottom - top); s.cy = (top + bottom) / 2; s.seed = seed
        yy, xx = np.mgrid[0:R, 0:R].astype(f32)
        s.x = (xx - R / 2) / s.k; s.y = (yy - R / 2) / s.k + s.cy          # pattern units, about 1/34 inch
        s.h = np.zeros((R, R), f32); s.alb = np.ones((R, R, 3), f32); s.nx = np.zeros((R, R), f32); s.ny = np.zeros((R, R), f32)
        s.cov = np.zeros((R, R), f32); s.fuzz = np.zeros((R, R), f32)
    def px(s, P):
        P = np.array(P, float); r = np.random.default_rng(s.seed); a = r.uniform(0, 6.28, 4)   # cut by hand: never perfectly mirrored
        q = P + np.c_[.9 * np.sin(P[:, 1] / 47 + a[0]) + .5 * np.sin(P[:, 1] / 19 + a[1]), .8 * np.sin(P[:, 0] / 53 + a[2]) + .35 * np.sin(P[:, 0] / 17 + a[3])]
        return (q - [0, s.cy]) * s.k + R / 2
    def mask(s, P):
        m = np.zeros((R, R), np.uint8); cv2.fillPoly(m, [np.round(s.px(P) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); return m.astype(f32) / 255
    def sd(s, m): return cv2.distanceTransform((m > .5).astype(np.uint8), cv2.DIST_L2, 5) / s.k
    def along(s, P):
        """Distance to an open curve and the length run along it, for every pixel."""
        q = s.px(P); L = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; n = int(L[-1] * 1.5); t = np.linspace(0, L[-1], n)
        X, Y = np.interp(t, L, q[:, 0]), np.interp(t, L, q[:, 1]); a = np.ones((R, R), np.uint8); I = np.full((R, R), -1.0, f32)
        ix, iy = np.clip(np.round(X).astype(int), 0, R - 1), np.clip(np.round(Y).astype(int), 0, R - 1); a[iy, ix] = 0; I[iy, ix] = t / s.k
        d, lab = cv2.distanceTransformWithLabels(a, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
        T = np.zeros(lab.max() + 1, f32); z = a == 0; T[lab[z]] = I[z]; return d / s.k, blur(T[lab], .8)
    def lay(s, m, h, alb, base=0, edge=4, fuzz=.02, soft=0):
        """Put a piece of cloth down: rolled edges, its own relief, over whatever is below."""
        d = s.sd(m); r = np.sqrt(np.clip(1 - (1 - np.clip(d / edge, 0, 1)) ** 2, 0, 1)); hh = base + h * 1.0 + (r - 1) * min(edge, base + 4) * .8
        gx, gy = np.gradient(blur(hh, .5 * R / 2400 + .3))[::-1]; gx *= s.k; gy *= s.k; M = m[..., None]
        s.nx = s.nx * (1 - m) + gx * m; s.ny = s.ny * (1 - m) + gy * m; s.h = np.where(m > .5, np.maximum(hh, .3), s.h)
        s.alb = s.alb * (1 - M) + (alb if np.ndim(alb) == 3 else np.array(alb, f32)) * M; s.cov = np.maximum(s.cov, m); s.fuzz = s.fuzz * (1 - m) + fuzz * m
def volume(s, P, height, ext=None):
    """The shape softly filled, as if still worn: membrane height over the outline, open ends (ext) left open."""
    n = 300; m = s.mask(P)
    if ext is not None: m = np.maximum(m, s.mask(ext))
    q = cv2.resize(m, (n, n), interpolation=cv2.INTER_AREA) > .5; u = np.zeros((n, n), f32)
    for sc in (75, 150, 300):
        qq = cv2.resize(q.astype(np.uint8), (sc, sc), interpolation=cv2.INTER_NEAREST) > 0; u = cv2.resize(u, (sc, sc)) * (4 if sc > 75 else 1)
        for _ in range(900 if sc < 300 else 500): u = np.where(qq, (cv2.blur(u, (3, 3)) * 9 - u) / 8 + 1, 0).astype(f32)
    u = np.sqrt(np.maximum(u, 0)); u = cv2.resize(u / u.max(), (R, R), interpolation=cv2.INTER_CUBIC); return blur(u, R / 170) * height
def folds(s, L):
    """Soft folds: (from, to, width, height, bow). One side of each falls away faster, as cloth does."""
    o = np.zeros((R, R), f32)
    for (x0, y0), (x1, y1), w, a, bow in L:
        dx, dy = x1 - x0, y1 - y0; l = np.hypot(dx, dy); u = ((s.x - x0) * dx + (s.y - y0) * dy) / l; v = (-(s.x - x0) * dy + (s.y - y0) * dx) / l
        t = u / l; v = v - bow * np.sin(np.clip(t, 0, 1) * np.pi) - 1.6 * np.sin(u / 23 + x0); W = w * (.75 + .5 * np.clip(t, 0, 1)); W = np.where(v > 0, W * .62, W * 1.25)
        o += a * np.exp(-(v / W) ** 2) * sm(-.12, .25, t) * (1 - sm(.6, 1.12, t))
    return o
def slub(s, amp, seed): return amp * (noise((75 * s.k, 95 * s.k), seed, (R, R)) + .45 * noise((30 * s.k, 42 * s.k), seed + 1, (R, R)))
def rib(s, h, pitch, ang, seed=3):
    """Raised wales running at ang, bending as the cloth under them bends."""
    c, n = np.cos(ang), np.sin(ang); w = noise((60 * s.k, 60 * s.k), seed, (R, R)) * .8 + h * .22; p = (s.x * c + s.y * n + w) / pitch; q = (s.y * c - s.x * n) / pitch
    a = np.abs((p % 1) - .5) * 2; k = 1 - a ** 2.6; return k, k * (.86 + .14 * np.sin((q * 1.7 + a * .4) * 6.283))
def jersey(s, pitch=1.7, seed=5):
    w = noise((90 * s.k, 90 * s.k), seed, (R, R)) * .5; a = np.sin((s.x + w) / pitch * 6.283); b = np.sin(((s.y + w) / (pitch * .8) + .25 * np.abs(a)) * 6.283); return (a * .6 + b * .4).astype(f32)
def yarn(seed, k=1): return noise((1.3 * k, 1.3 * k), seed, (R, R)) * .5 + noise((3.5 * k, 3.5 * k), seed + 1, (R, R)) * .5
def stitch(d, t, at, p=3.1, w=.55): # a row of machine stitches at distance `at`
    u = (t / p) % 1; e = np.clip(1 - ((u - .5) / .40) ** 4, 0, 1); return np.exp(-((d - at) / w) ** 2) * e
def outline(svg):
    """Contours of outlined type from aw_art, flattened."""
    o = []
    for tx, ty, d in re.findall(r'translate\(([-\d.]+) ([-\d.]+)\)" d="([^"]+)"', svg):
        t = re.findall(r"[MLHVQCZ]|-?\d*\.?\d+", d); i = 0; p = [0, 0]; cur = []
        def num(n):
            nonlocal i; v = [float(q) for q in t[i:i + n]]; i += n; return v
        while i < len(t):
            if t[i].isalpha(): c = t[i]; i += 1
            if c == "Z":
                if cur: o.append(np.array(cur) + [float(tx), float(ty)]); cur = []
                continue
            if c == "M": p = num(2); cur = [p]; c = "L"; continue
            if c == "L": p = num(2); cur.append(p)
            elif c == "H": p = [num(1)[0], p[1]]; cur.append(p)
            elif c == "V": p = [p[0], num(1)[0]]; cur.append(p)
            elif c == "Q":
                a, b, e, g = num(4); q = np.array(p)
                for u in np.linspace(.125, 1, 8): cur.append(list((1 - u) ** 2 * q + 2 * u * (1 - u) * np.array([a, b]) + u * u * np.array([e, g])))
                p = [e, g]
            elif c == "C":
                v = num(6); q = np.array(p)
                for u in np.linspace(.1, 1, 10): cur.append(list((1 - u) ** 3 * q + 3 * u * (1 - u) ** 2 * np.array(v[:2]) + 3 * u * u * (1 - u) * np.array(v[2:4]) + u ** 3 * np.array(v[4:])))
                p = v[4:]
        if cur: o.append(np.array(cur) + [float(tx), float(ty)])
    return o
def word(s, svg, turn=None, bend=lambda x: x * 0, half=None):
    """Type to a mask in pattern units; turn: rotate half a turn about a point; half: the body half width it wraps around."""
    m = np.zeros((R, R), np.uint8); C = []
    for c in outline(svg):
        n = np.vstack([np.linspace(c[i], c[(i + 1) % len(c)], max(2, int(np.hypot(*(c[(i + 1) % len(c)] - c[i])) / 3) + 1), endpoint=False) for i in range(len(c))])
        if turn: n = 2 * np.array(turn) - n
        if half: n = np.c_[half * np.sin(n[:, 0] / half * 1.0) / np.sin(1.0) * .92, n[:, 1]] if 0 else n
        n = np.c_[n[:, 0], n[:, 1] + bend(n[:, 0])]; C.append(np.round(((n - [0, s.cy]) * s.k + R / 2) * 16).astype(np.int32))
    cv2.fillPoly(m, C, 255, cv2.LINE_AA, 4); return m.astype(f32) / 255
def knitin(s, m, row=1.25):
    """Letters built of whole stitches: edges step with the rows of the elastic."""
    j = (np.floor(s.y / row) % 2 - .5) * .55; g = noise((2.2 * s.k, row * s.k), 71, (R, R)) * .16
    xx = ((s.x + j + g) * s.k + R / 2).astype(f32); yy = ((np.floor(s.y / row) + .5) * row * .55 + s.y * .45 - s.cy).astype(f32) * f32(s.k) + R / 2
    return blur(cv2.remap(m, xx, yy.astype(f32), cv2.INTER_LINEAR), .16 * s.k)
def elastic(s, seed=9):
    r = np.abs(np.sin(s.y / 2.1 * np.pi)); c = np.sin((s.x / 1.55 + np.floor(s.y / 2.1) * .5) * 6.283); return .62 * r + .16 * c * r + .1 * yarn(seed, s.k * .5)

def light(s, name):
    """One window high on the left, a white room, true cast shadows from the height of the cloth."""
    n = 600; q = n / R; k = s.k * q; h = cv2.resize(blur(s.h, 1.2 / q * .5), (n, n), interpolation=cv2.INTER_AREA); yy, xx = np.mgrid[0:n, 0:n].astype(f32)
    nz = 1 / np.sqrt(1 + s.nx ** 2 + s.ny ** 2); E = np.zeros((R, R), f32); E0 = 0; g = np.zeros((n, n), f32); rng = np.random.default_rng(2)
    L = []
    for i in range(30): L.append((np.radians(rng.uniform(196, 252)), np.radians(rng.uniform(27, 56)), 2.05 / 30))        # window
    for i in range(44): L.append((rng.uniform(0, 6.283), np.arcsin(np.sqrt(rng.uniform(.02, 1))), .95 / 44))               # room
    for az, el, w in L:
        lx, ly, lz = np.cos(az) * np.cos(el), np.sin(az) * np.cos(el), np.sin(el); v = np.ones((n, n), f32); t = 1.2
        while t < 150:
            z = h + t / k * lz / np.cos(el); b = cv2.remap(h, (xx + lx / np.cos(el) * t).astype(f32), (yy + ly / np.cos(el) * t).astype(f32), cv2.INTER_LINEAR, borderValue=0)
            v = np.minimum(v, 1 - np.clip((b - z) / 1.6 + .1, 0, 1)); t *= 1.16
        V = cv2.resize(blur(v, .8), (R, R), interpolation=cv2.INTER_CUBIC); E += w * V * np.maximum(0, (-s.nx * lx - s.ny * ly + lz) * nz); E0 += w * lz
    E /= E0; sh = np.clip(blur(E, .6), 0, 1.0); bg = np.clip((sh - .1) / .885, 0, 1)
    e = np.clip(np.minimum(np.minimum(s.x - s.x.min(), s.x.max() - s.x), np.minimum(s.y - s.y.min(), s.y.max() - s.y)) / (14), 0, 1); d = (1 - bg) * e; bg = 1 - d * sm(.004, .13, d) * .85   # the shadow is gone before the edge
    c = s.alb * E[..., None] + (s.fuzz * ((1 - nz) * 1.6 + .12) * np.clip(E, 0, 1.4))[..., None]
    M = s.cov[..., None]; c = c * M + bg[..., None] * np.array([1, 1, 1], f32) * (1 - M)
    c = np.where(c > .8, .8 + .2 * (1 - np.exp(-(c - .8) / .2)) * 1.0 * (1 - M) + (.8 + .19 * (1 - np.exp(-(c - .8) / .19)) - .8) * M, c)
    c = np.where(M < .004, np.clip(bg[..., None] * 1.0, 0, 1), c)
    c = np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - .055) * 255
    c += (blur(np.random.default_rng(8).normal(0, 1, (R, R)).astype(f32), .7) * 2.0)[..., None] * M
    Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)).save(os.path.join(OUT, f"wear-{name}.png")); 
    if not DRAFT:
        i = Image.open(os.path.join(OUT, f"wear-{name}.png"))
        for w in (700, 1200, 2000): i.resize((w, w), Image.LANCZOS).save(os.path.join(WEB, f"wear-{name}-{w}.webp"), quality=86, method=5)
    print(name)

# ---------- cloth colours, linear ----------
def lin(h): v = np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255; return np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4).astype(f32)
BLACK, WHITE, PAPER = lin("#1c1c1e"), lin("#eeeeec"), lin("#e9ebed")
def colour(s, c, tex, var=.06, seed=20): return (c[None, None] * (1 + var * yarn(seed, s.k * .6) + .10 * (tex - .5))[..., None]).astype(f32)
def heather(s, ang):
    """Marl: light and dark fibres spun together, drawn as short flecks lying along the ribs."""
    o = np.zeros((R, R), f32)
    for a, w in ((ang, .5), (ang + .5, .3), (ang - .5, .3)):
        g = np.random.default_rng(int(a * 100) + 900).normal(0, 1, (R, R)).astype(f32); l = max(5, int(5 * s.k) | 1); K = np.zeros((l, l), f32); c = l / 2 - .5
        cv2.line(K, (int(c - c * np.sin(a)), int(c + c * np.cos(a))), (int(c + c * np.sin(a)), int(c - c * np.cos(a))), 1, 1, cv2.LINE_AA); g = cv2.filter2D(blur(g, .35 * s.k), -1, K / K.sum()); o += w * g / g.std()
    v = .55 + .2 * o + .05 * noise((16 * s.k, 22 * s.k), 33, (R, R)); v = np.clip(v, 0, 1)[..., None]; return (lin("#a3a9b2")[None, None] * (1 - v) + lin("#dfe2e7")[None, None] * v).astype(f32)
def bound(s, m, curves, width, h, tex, pitch=3.0, ribbed=1):
    """Neck and arm edges: a folded strip, ribbed across, held by two rows of stitches."""
    st = np.zeros((R, R), f32); D = np.full((R, R), 1e3, f32)
    for c in curves:
        d, t = s.along(c); b = sm(width + .6, width - .6, d); roll = np.sqrt(np.clip(1 - ((d - width * .5) / (width * .54)) ** 2, 0, 1)); r = .5 + .5 * np.cos(t / pitch * 6.283)
        h = h + b * (1.3 * roll + .25 * r * roll * ribbed) - .9 * np.exp(-((d - width - .3) / .8) ** 2); tex = tex * (1 - b) + b * (.35 + .5 * r if ribbed else tex)
        st = np.maximum(st, np.maximum(stitch(d, t, width * .74), stitch(d, t, width + 2.2)) * (d < width + 6)); D = np.minimum(D, d)
    return h + .55 * st, tex, st, D
def put_word(s, m, h, col, ink, up=.9, sat=1): # raised yarn or a skin of ink
    return h + up * m, col * (1 - m[..., None]) + ink * m[..., None]

RED, BLUE, SNOW = lin("#dc2a20"), lin("#1a4fae"), lin("#f0f1f3")
def lined(s, y, a, b, flip=1):
    """The bodywear elastic: a red and a blue thread, basket weave at the edges, a dotted ground, white logotype raised in white. y runs 0 to 72."""
    o, r = [], np.floor(y / 1.9); g = .5 + .5 * np.sin((s.x / 2.5 + (r % 2) * .5) * 6.283) * np.abs(np.sin(y / 1.9 * np.pi)); wv = .5 + .5 * np.sin(s.x / 3.2 * 6.283) * np.sin(y / 3.2 * 6.283)
    mid = sm(a[1] + 2, a[1] + 3.4, y) * sm(b + .7, b - .7, y); e = g * mid + wv * (1 - mid); col = colour(s, SNOW, e, .02)
    for c, at in ((RED, a[0]), (BLUE, a[1])):
        t = np.exp(-(np.abs(y - at) / 1.15) ** 4); tw = .8 + .28 * (.5 + .5 * np.sin((s.x / 2.6 + y * .5) * 6.283)); col = col * (1 - t[..., None]) + c * tw[..., None] * t[..., None]; e = e + .8 * t
    return e, col
def tonal(s, m, h, col): # letters lie proud of the ground as smooth satin
    m = blur(m, .3 * s.k); return h + 1.7 * m, col * (1 - m[..., None]) + SNOW * 1.0 * (.97 + .03 * np.sin(s.y / 1.3 * 6.283))[..., None] * m[..., None]

def brief(name, body, seed=4):
    s = Shot(610, 352, 722, .80, seed); dip = lambda x: 9 * (1 - (x / 298) ** 2)
    side = spline([(292, 358), (296, 400), (300, 450), (303, 500)]); leg = spline([(303, 500), (285, 519), (243, 543), (185, 580), (138, 617), (103, 655), (76, 686), (62, 703), (46, 713), (24, 717), (0, 718)]); x = np.linspace(-292, 292, 90)
    bk = np.vstack([np.c_[x, 355 - .35 * dip(x)], [(290, 420), (-290, 420)]]); m = s.mask(bk); e, col = lined(s, s.y - 330, (-50, -40), 200); s.lay(m, .5 * e, col * .9, 3, 2)
    half = np.vstack([side, leg[1:]]); P = np.vstack([np.c_[x, 358 + dip(x)], half[1:], mir(half)[1:]]); m = s.mask(P)
    vol = volume(s, P, 38, [(-300, 480), (-292, 200), (292, 200), (300, 480)])
    F = folds(s, [((285, 505), (120, 470), 15, 3.8, 5), ((-285, 505), (-116, 474), 15, 3.8, -5), ((230, 545), (90, 560), 13, 3.4, -5), ((-230, 545), (-96, 556), 13, 3.4, 5), ((52, 700), (92, 560), 12, 3.6, 4), ((-50, 700), (-98, 556), 12, 3.6, -4), ((6, 705), (-6, 560), 16, 2.4, 4), ((160, 440), (140, 520), 17, 2.2, 3), ((-170, 440), (-150, 530), 17, 2.4, -3), ((20, 440), (34, 510), 20, 1.6, 2)]) + slub(s, 1.2, seed)
    y = s.y - 358 - dip(s.x); F *= sm(4, 40, s.sd(m) + 12) * sm(66, 130, y); rb, tx = rib(s, F, 6.4, 0); h = vol + F + .62 * rb
    legs = [leg[:-74], mir(leg)[74:]]; h, tx, st, _ = bound(s, m, legs, 15, h, tx, ribbed=0); col = colour(s, body, tx)
    band = sm(71, 72.4, -(-y) * 1.0); el, bc = lined(s, y, (9, 15.5), 60); b = 1 - band
    h = h * band + (vol + F * .2 + .55 * el + 3.0 * np.sqrt(np.clip(1 - np.clip((y - 69) / 3.4, 0, 1) ** 2, 0, 1)) + .6 * stitch(y, s.x + 900, 64, 3.2)) * b; col = col * band[..., None] + bc * b[..., None]
    w = word(s, aw_art.wordmark(0, 392 + 14, 292), bend=dip); w = w * b; h, col = tonal(s, w, h, col); s.lay(m, h, col, 7, 4.5, .02); light(s, name)

def bralette(name, body, seed=9):
    s = Shot(608, 50, 582, .80, seed); arc = lambda x: -8 * (1 - (x / 296) ** 2)
    neck = spline([(208, 50), (203, 100), (192, 150), (170, 212), (138, 268), (100, 318), (58, 361), (20, 394), (0, 408)]); arm = spline([(260, 50), (259, 120), (260, 190), (264, 250), (273, 310), (288, 368), (303, 410)])
    side = spline([(303, 410), (302, 440), (298, 480), (293, 580)]); x = np.linspace(293, -293, 90)
    ed = spline([(208, 50), (198, 110), (182, 170), (160, 226), (140, 266), (120, 292)])
    for q in (1, -1):
        c = ed if q > 0 else mir(ed); B = np.vstack([ed, [(240, 300), (256, 200), (258, 51)]]); m = s.mask(B if q > 0 else mir(B)); rb, tx = rib(s, 0 * s.x, 6.0, 0); h, tx, st, _ = bound(s, m, [c], 11, .5 * rb, tx, ribbed=0); s.lay(m, h, colour(s, body, tx) * .86, 2, 3)
    half = np.vstack([neck[::-1], arm[1:], side[1:]]); P = np.vstack([half, np.c_[x, 580 + arc(x)], mir(half)[:-1]]); m = s.mask(P)
    vol = volume(s, P, 38, [(-296, 540), (296, 540), (292, 830), (-292, 830)])
    vol += 9 * np.exp(-((np.abs(s.x) - 178) / 95) ** 2 - ((s.y - 415) / 95) ** 2)      # the cups are cut to hold a curve
    F = folds(s, [((-235, 300), (-190, 490), 12, 3.4, 6), ((236, 300), (186, 492), 12, 3.6, -6), ((-280, 400), (-236, 500), 10, 3.4, 3), ((282, 400), (240, 500), 10, 3.6, -3), ((-30, 420), (-60, 495), 11, 2.8, 3), ((32, 420), (66, 495), 11, 3.0, -3), ((-232, 70), (-226, 260), 9, 1.8, 3), ((232, 70), (226, 260), 9, 1.8, -3)]) + slub(s, 1.0, seed)
    y = s.y - arc(s.x) - 508; F *= sm(4, 40, s.sd(m) + 12); rb, tx = rib(s, F, 6.0, 0); h = vol + F + .58 * rb; cup = spline([(270, 296), (238, 308), (205, 332), (172, 372), (146, 425), (130, 505)])
    for c in (cup, mir(cup), np.array([(0, 408), (0, 505)])):
        d, t = s.along(c); q = sm(6.2, 5, d); h = h + 1.1 * q * np.sqrt(np.clip(1 - (d / 7) ** 2, 0, 1)) + .7 * np.maximum(stitch(d, t, 3.2, 3), 0) - .9 * np.exp(-((d - 6.6) / .8) ** 2); tx = tx * (1 - q) + .8 * q
    h, tx, st, _ = bound(s, m, [np.vstack([neck, mir(neck)[1:]]), arm, mir(arm)], 13, h, tx, ribbed=0); col = colour(s, body, tx)
    b = sm(-.7, .7, y); el, bc = lined(s, 72 - y, (8, 14.5), 60)
    h = h * (1 - b) + (vol + F * .2 + .55 * el + 3.0 * np.sqrt(np.clip(1 - np.clip((3 - y) / 3.4, 0, 1) ** 2, 0, 1)) + .6 * stitch(y, s.x + 900, 7, 3.2)) * b; col = col * (1 - b[..., None]) + bc * b[..., None]
    w = word(s, aw_art.wordmark(0, 508 + 45, 330), bend=arc); h, col = tonal(s, w * b, h, col); s.lay(m, h, col, 7, 4.5, .02); light(s, name)

def bra(name, body, band, ink, line, gray=False, seed=3):
    s = Shot(506, 387, 981, .80, seed)
    neck = spline([(148, 389), (142, 480), (139, 545), (133, 583), (124, 607), (109, 630), (95, 648), (81, 665), (64, 684), (44, 702), (24, 714), (0, 719)])
    arm = spline([(178, 387), (177, 440), (177, 500), (178, 560), (183, 594), (191, 621), (203, 648), (221, 675), (240, 694), (250, 702)])
    side = spline([(250, 702), (246, 712), (239, 730), (234, 750), (228, 775), (224, 800), (222, 824)])
    half = np.vstack([neck[::-1], arm, side]); body_ = np.vstack([half, mir(half)[:-1]])
    n2 = np.vstack([neck, mir(neck)[1:]]); arms = [arm, mir(arm)]
    fab = lambda ang, tx: heather(s, ang) * (1 + .3 * (tx - .6))[..., None] if gray else colour(s, body, tx)
    # back straps, seen through the front
    bs = np.vstack([spline([(148, 389), (141, 455), (133, 531), (126, 580), (114, 622), (100, 645)]), [(175, 640), (176, 500), (177, 388)]])
    for P in (bs, mir(bs)):
        m = s.mask(P); ed = spline([(148, 389), (141, 455), (133, 531), (126, 580), (114, 622), (100, 645)]); ed = ed if P is bs else mir(ed)
        h, tx, st, _ = bound(s, m, [ed], 15, np.zeros((R, R), f32), np.full((R, R), .6, f32)); s.lay(m, h, fab(0, tx) * .82, 2, 3)
    m = s.mask(body_); top = (0, 818)
    vol = volume(s, body_, 34, [(-222, 800), (222, 800), (222, 1100), (-222, 1100)])
    F = folds(s, [((-150, 640), (-95, 830), 9, 5, 6), ((-175, 690), (-150, 830), 8, 3.6, -4), ((-105, 655), (-40, 815), 11, 3.4, 8), ((150, 640), (62, 830), 10, 5.6, -7), ((178, 690), (120, 835), 9, 4.6, 4), ((108, 660), (28, 815), 10, 3.6, -6), ((205, 715), (180, 835), 7, 3, 2), ((-215, 712), (-195, 830), 7, 2.6, 0), ((-162, 420), (-158, 640), 6, 1.6, 3), ((163, 430), (155, 640), 6, 1.6, -3)])
    F += slub(s, .7, seed); F *= sm(4, 40, s.sd(m) + 12)
    l, tl = rib(s, F, 3.3, np.radians(38)); r, tr = rib(s, F, 3.3, np.radians(-38) + np.pi); sd_ = sm(-.3, .3, s.x); up = sm(560, 640, s.y); v, tv = rib(s, F, 3.3, 0)
    rb = (tl * (1 - sd_) + tr * sd_) * up + tv * (1 - up); c = sm(1.1, .2, np.abs(s.x)) * sm(716, 724, s.y)
    h = vol + F + .34 * rb - .9 * c; tx = rb; h, tx, st, _ = bound(s, m, [n2] + arms, 14, h, tx)
    d, t = s.along(np.array([(0, 700), (0, 830)])); s2 = stitch(d, t, 2.6, 3.4) * m; h += .4 * s2
    col = fab(0, tx); s.lay(m, h, col * (1 + .05 * st)[..., None], 6, 5, .03 if not gray else .05)
    # wide elastic
    bow = lambda x: 5.0 * (1 - (x / 222) ** 2); xs = np.linspace(-222.5, 222.5, 80)
    bp = np.vstack([np.c_[xs, 818 + bow(xs) * .5], np.c_[xs[::-1] * .997, 981 + bow(xs)[::-1]]]); m = s.mask(bp)
    y = s.y - bow(s.x) * (.5 + .5 * sm(818, 981, s.y)); s_y = s.y; s.y = y.astype(f32); e = elastic(s); s.y = s_y
    F2 = folds(s, [((-70, 975), (-95, 815), 26, 1.8, 5), ((80, 985), (60, 815), 30, 2.2, -6), ((165, 980), (172, 830), 16, 1.6, 3), ((-168, 985), (-160, 830), 16, 1.4, 3)]) + F * .25 * sm(870, 818, s.y)
    top_ = sm(818.5, 820, y) * sm(833, 831, y); ln = sm(line[0] - .5, line[0] + .3, y) * sm(line[1] + .5, line[1] - .3, y)
    h = vol + F2 + .5 * e + .9 * top_ - .8 * np.exp(-((y - 832.5) / .7) ** 2) + .5 * ln + 1.0 * sm(975, 977, y)
    col = colour(s, band, e, .03); col = col * (1 - ln[..., None]) + lin(line[2]) * ln[..., None] * (.9 + .15 * e)[..., None]
    w = knitin(s, word(s, aw_art.wordmark(0, 911, 292), bend=lambda x: bow(x) * .8)); h, col = put_word(s, w, h, col, lin(ink) * (.86 + .2 * e)[..., None], .75)
    d, t = s.along(np.c_[xs, 818 + bow(xs) * .5]); h += .5 * stitch(d, t, 9.5, 3.4) * m
    s.lay(m, h, col, 8.5, 2.4, .02); light(s, name)

def scoop(name, body, ink, seed=5):
    s = Shot(504, 441, 884, .80, seed)
    neck = spline([(126, 441), (123, 490), (120, 540), (113, 583), (103, 615), (88, 640), (68, 660), (40, 674), (0, 680)])
    arm = spline([(190, 441), (187, 500), (182, 570), (180, 612), (184, 632), (192, 650), (205, 668), (223, 684), (240, 696), (252, 703)])
    side = spline([(252, 703), (249, 716), (244, 755), (238, 792), (231, 835), (225, 884)]); arc = lambda x: -9 * (1 - (x / 228) ** 2)
    back = np.vstack([spline([(126, 441), (120, 500), (115, 545), (106, 590), (95, 617), (78, 640), (55, 656), (30, 664), (0, 667)])])
    bp = np.vstack([back, mir(back)[1:], [(-186, 443), (-178, 560), (-170, 700), (170, 700), (178, 560), (186, 443)]]); m = s.mask(bp); J = jersey(s); tx = .5 + .5 * J
    h, t2, st, _ = bound(s, m, [np.vstack([back, mir(back)[1:]])], 22, np.zeros((R, R), f32), tx, ribbed=0); s.lay(m, h + .1 * J, colour(s, body, t2) * .8, 2, 3)
    half = np.vstack([neck[::-1], arm, side]); xs = np.linspace(225, -225, 60); P = np.vstack([half, np.c_[xs, 884 + arc(xs)], mir(half)[:-1]]); m = s.mask(P)
    vol = volume(s, P, 34, [(-232, 840), (232, 840), (222, 1080), (-222, 1080)])
    F = folds(s, [((-160, 560), (-120, 810), 12, 4.2, 8), ((160, 560), (112, 810), 12, 4.6, -8), ((-205, 690), (-165, 810), 9, 3.4, 3), ((208, 690), (170, 812), 9, 3.8, -3), ((-70, 700), (-30, 805), 16, 2.4, 4), ((86, 700), (40, 808), 15, 2.6, -4), ((-158, 450), (-152, 600), 10, 1.8, 3), ((158, 450), (150, 600), 10, 1.8, -3)]) + slub(s, .8, seed)
    y = s.y - arc(s.x); h = vol + F * sm(4, 40, s.sd(m) + 12) * (1 - .75 * sm(795, 825, y)) + .22 * J; band = sm(812, 813.2, y)
    n2 = np.vstack([neck, mir(neck)[1:]]); h, tx, st, _ = bound(s, m, [n2, arm, mir(arm)], 23, h, tx, ribbed=0)
    for q in (1, -1):   # strap seam, down into the arm band
        d, t = s.along(spline([(q * 158, 441), (q * 155, 520), (q * 151, 580), (q * 146, 640)])); h += (-.7 * np.exp(-(d / .8) ** 2) + .5 * stitch(d, t, 2.3)) * m
    s_y = s.y; s.y = y.astype(f32); e = elastic(s); s.y = s_y
    col = colour(s, body, tx); h = h * (1 - band) + (vol + F * .22 + .5 * e + 2.0) * band - 1.0 * np.exp(-((y - 811.5) / 1.0) ** 2) + .9 * sm(812, 814, y) * sm(820, 818, y); col = col * (1 - band[..., None]) + colour(s, body, e) * band[..., None]
    w = knitin(s, word(s, aw_art.wordmark(0, 866, 414), bend=lambda x: arc(x))); h, col = put_word(s, w, h, col, lin(ink) * (.84 + .22 * e)[..., None], 1.1)
    s.lay(m, h, col, 6, 4.5, .03); light(s, name)

def bike(name, body, ink, seed=8):
    s = Shot(454, 463, 870, .72, seed); dip = lambda x: 5 * (1 - (x / 190) ** 2)
    side = spline([(184, 463), (187, 495), (191, 520), (197, 545), (206, 580), (213, 618), (219, 665), (223, 710), (225, 760), (226, 810), (226, 854)])
    ins = spline([(17, 869), (14, 840), (9, 805), (6, 780), (3, 762), (0, 756)]); x = np.linspace(184, -184, 60)
    half = np.vstack([side, ins]); P = np.vstack([np.c_[x[::-1], 463 + dip(x[::-1])], half, mir(half)[1:]]); 
    b = np.vstack([np.c_[x, 461 - .3 * dip(x)], [(-184, 500), (184, 500)]]); m = s.mask(b); s.lay(m, .5 * elastic(s), colour(s, body, elastic(s)) * .7, 3, 2)
    m = s.mask(P); J = jersey(s, 1.6); tx = .5 + .5 * J
    legs = [(226, 830), (226, 1050), (17, 1060), (14, 840), (0, 756), (-14, 840), (-17, 1060), (-226, 1050), (-226, 830), (-186, 480), (-184, 330), (184, 330), (186, 480)]
    vol = volume(s, P, 36, legs)
    F = folds(s, [((6, 750), (110, 700), 9, 4.4, 6), ((-6, 750), (-108, 696), 9, 4.2, -6), ((8, 762), (120, 770), 10, 3.4, 6), ((-8, 762), (-118, 772), 10, 3.4, -6), ((0, 745), (52, 610), 9, 3, 4), ((0, 745), (-56, 604), 9, 3, -4), ((205, 600), (110, 660), 13, 2.4, 4), ((-207, 610), (-116, 660), 13, 2.4, -4), ((190, 850), (150, 740), 15, 2.6, 5), ((-186, 850), (-150, 736), 15, 2.6, -5)]) + slub(s, .9, seed)
    y = s.y - dip(s.x); band = sm(519, 518, y); h = vol + F * sm(500, 570, y) * sm(4, 40, s.sd(m) + 12) + .22 * J
    for c, two in ((np.array([(0, 523), (0, 757)]), 1), (spline([(139, 523), (150, 600), (160, 690), (168, 780), (173, 862)]), 1), (mir(spline([(139, 523), (150, 600), (160, 690), (168, 780), (173, 862)])), 1)):
        d, t = s.along(c); h += -.9 * np.exp(-(d / .8) ** 2) + .5 * (stitch(d, t, 2.4) + stitch(d, t, 5.2) * .8)
    hem = np.vstack([ins[:1], side[-1:]]);
    for c in (hem, mir(hem)): d, t = s.along(c); h += (.45 * sm(17, 16, d) + .5 * stitch(d, t, 15) - .5 * np.exp(-((d - 17.5) / .7) ** 2)) * (np.abs(s.x) > 10)
    s_y = s.y; s.y = y.astype(f32); e = elastic(s); s.y = s_y; fold = sm(518, 519, y) * sm(529, 528, y)
    h = h * (1 - band) + (vol + .5 * e + 1.4) * band + 1.5 * fold - 1.0 * np.exp(-((y - 518.5) / .8) ** 2) - .8 * np.exp(-((y - 529.5) / .8) ** 2)
    d, t = s.along(np.c_[x, 463 + dip(x)]); h += .5 * stitch(d, t, 62.5)
    col = colour(s, body, tx) * (1 - band[..., None]) + colour(s, body, e) * band[..., None]
    w = knitin(s, word(s, aw_art.wordmark(0, 506, 338), bend=dip)); h, col = put_word(s, w, h, col, lin(ink) * (.84 + .22 * e)[..., None], 1.1)
    s.lay(m, h, col, 6, 4.5, .03); light(s, name)

def tank(name, body, ink, seed=11, logo=False):
    s = Shot(424, 364, 992, .82, seed)
    neck = spline([(80, 364), (88, 385), (90, 412), (84, 438), (70, 460), (48, 475), (24, 483), (0, 485)]); seam = spline([(104, 372), (111, 398), (109, 425), (100, 452), (83, 476), (57, 494), (28, 503), (0, 506)])
    sh = np.array([(80, 364), (104, 371), (150, 388), (188, 405)]); arm = spline([(188, 405), (185, 430), (181, 462), (178, 500), (176, 535), (179, 562), (187, 588), (198, 604), (212, 619)])
    side = spline([(212, 619), (210, 650), (205, 700), (200, 750), (195, 810), (189, 870), (184, 920), (179, 992)])
    back = spline([(80, 364), (66, 383), (40, 396), (0, 401)]); J = jersey(s, 1.7); tx = .5 + .5 * J
    bk = np.vstack([back, mir(back)[1:], [(-188, 404), (-170, 520), (170, 520), (188, 404)]]); m = s.mask(bk); bn = np.vstack([back, mir(back)[1:]])
    h, t2, st, _ = bound(s, m, [bn], 13, np.zeros((R, R), f32), tx, ribbed=0); s.lay(m, h + .1 * J, colour(s, body, t2, .03) * .84, 2, 3)
    lab = np.array([(-47, 404), (47, 404), (47, 417.5), (-47, 417.5)]); m = s.mask(lab); s.lay(m, .1 * np.abs(np.sin(s.y * 2.6)), PAPER, 3.4, .8); 
    for wl, c in ([(word(s, aw_art.wordmark(0, 410.6, 78)), RED), (word(s, aw_art.bodywear(0, 415.8, 38)), BLUE)] if logo else [(word(s, aw_art.wordmark(0, 413.2, 86)), lin("#141416"))]): s.alb = s.alb * (1 - wl[..., None]) + c * wl[..., None]
    half = np.vstack([neck[::-1], sh[1:-1], arm, side]); P = np.vstack([half, mir(half)[:-1]]); m = s.mask(P)
    vol = volume(s, P, 34, [(-186, 900), (186, 900), (182, 1190), (-182, 1190)])
    F = folds(s, [((-185, 610), (-60, 700), 14, 4.4, 9), ((187, 612), (66, 716), 14, 4.8, -9), ((-190, 640), (-110, 830), 13, 3.6, 8), ((190, 640), (120, 850), 13, 3.8, -8), ((-150, 410), (-128, 590), 13, 3.0, -6), ((150, 412), (126, 596), 13, 3.2, 6), ((-60, 985), (-92, 780), 20, 2.6, 6), ((88, 985), (60, 770), 22, 2.8, -6), ((10, 988), (4, 820), 24, 1.6, 5), ((-100, 470), (-40, 560), 15, 1.8, 4), ((102, 474), (44, 566), 15, 1.8, -4)]) + slub(s, 1.0, seed)
    if logo: rb, tx = rib(s, F, 4.4, 0); J = 2.2 * rb
    h = vol + F * sm(4, 40, s.sd(m) + 12) + .2 * J; n2 = np.vstack([neck, mir(neck)[1:]]); sm2 = np.vstack([seam, mir(seam)[1:]])
    d1, _ = s.along(n2); d2, t = s.along(sm2); inside = (d1 < 23) & (s.mask(np.vstack([sm2, [(-104, 340), (104, 340)]])) > .5); ins = blur(inside.astype(f32), .5 * s.k)
    r = .5 + .5 * np.cos(t / 2.2 * 6.283); h += ins * (1.6 * np.sqrt(np.clip(1 - ((d2 - 10) / 13) ** 2, 0, 1)) + .16 * r) - .9 * np.exp(-(d2 / .8) ** 2) + .5 * stitch(d2, t, 2.6) * (1 - ins); tx = tx * (1 - ins) + (.4 + .3 * r) * ins
    for c in (arm, mir(arm)): d, t = s.along(c); h += .5 * sm(8.5, 7.5, d) + .45 * stitch(d, t, 7)
    d = 992 - s.y; h += .5 * sm(19, 18, d) - .5 * np.exp(-((d - 19) / .7) ** 2) + .4 * (stitch(d, s.x + 900, 17) + stitch(d, s.x + 900, 14.5))
    col = colour(s, body, tx, .03); w = word(s, aw_art.wordmark(0, 640, 104), bend=lambda x: 1.2 * (1 - (x / 52) ** 2))
    if logo:   # the red and blue bodywear logo, printed on the rib
        for wd, c in ((word(s, aw_art.wordmark(0, 640, 190), bend=lambda x: 3 * (1 - (x / 95) ** 2)), RED), (word(s, aw_art.bodywear(0, 661, 101), bend=lambda x: 3 * (1 - (x / 95) ** 2)), BLUE)): h, col = put_word(s, wd, h, col, c * (.9 + .12 * tx)[..., None], .25)
    else:
        w = np.maximum(w, word(s, aw_art.text("new york", 0, 646.5, 1, "Bold", "#000", "m", .04, width=36), turn=(0, 648.3))); h, col = put_word(s, w, h - .1 * w * J, col, lin(ink), .35)
    s.lay(m, h, col, 6, 4.5, .02); light(s, name)

SET = ("bralette-white", "brief-white", "tank-logo", "brief-black", "bra-grey", "bike-black", "tank-black", "bra-black", "scoop-black")
def make(n):
    {"bralette-white": lambda: bralette(n, WHITE), "brief-white": lambda: brief(n, WHITE), "brief-black": lambda: brief(n, BLACK, 7), "tank-logo": lambda: tank(n, WHITE, "#000000", 11, True),
     "bra-grey": lambda: bra(n, None, lin("#e6e9ec"), "#1b1b1e", (824.5, 827.6, "#17171a"), True), "bra-black": lambda: bra(n, BLACK, BLACK, "#f0f0ef", (821, 826.4, "#f1f1f0"), seed=6),
     "bike-black": lambda: bike(n, BLACK, "#e9eaeb"), "scoop-black": lambda: scoop(n, BLACK, "#e9eaeb"), "tank-black": lambda: tank(n, BLACK, "#eeeeec", 12)}[n]()
if __name__ == "__main__":
    pick = [a for a in sys.argv[1:] if not a.startswith("-")] or list(SET)
    if len(pick) == 1: cv2.setNumThreads(2); make(pick[0]); sys.exit()
    import subprocess   # four garments at a time
    from concurrent.futures import ThreadPoolExecutor
    run = lambda n: subprocess.run([sys.executable, __file__, n] + ["--draft"] * DRAFT, check=True)
    with ThreadPoolExecutor(4) as ex: list(ex.map(run, pick))
