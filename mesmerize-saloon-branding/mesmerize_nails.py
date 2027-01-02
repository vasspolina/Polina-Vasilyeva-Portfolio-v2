"""Two drawings for Mesmerize, in the same glass as the sign.

hand: the last stroke of the word runs on and becomes a hand with long nails.
nail: one nail, its outline winding inward as a spiral. The small symbol.

  python3 mesmerize_nails.py          full renders + hand.svg, nail.svg
  python3 mesmerize_nails.py draft    half size, to $OUT
  python3 mesmerize_nails.py flat     line preview only, to $OUT
"""
import os, sys
import cv2
import numpy as np
import mesmerize_neon as N


def spline(pts, n=60):
    """Smooth curve through points (any number of columns)."""
    p = np.array(pts, float); p = np.vstack([2*p[0] - p[1], p, 2*p[-1] - p[-2]]); out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i-1:i+3]; t = np.linspace(0, 1, n, endpoint=False)[:, None]
        out.append(.5 * (2*b + (c - a)*t + (2*a - 5*b + 4*c - d)*t**2 + (3*b - a - 3*c + d)*t**3))
    return np.vstack(out + [p[-2:-1]])


def rot(p, deg):
    """Turn counter-clockwise on the page (y points down)."""
    a = np.radians(deg); return np.asarray(p, float) @ np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])


def resample(p, step, closed=False):
    c = np.vstack([p, p[:1]]) if closed else p
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]
    t = np.linspace(0, s[-1], max(4, int(s[-1] / step)), endpoint=not closed)
    return np.stack([np.interp(t, s, c[:, i]) for i in (0, 1)], 1)


def almond(length, width, n=240):
    """Long almond nail, cuticle at 0,0, tip along +x."""
    t = np.linspace(0, 1, n // 2)
    x = (1 - np.cos(np.pi * t)) / 2
    y = np.clip(x, 0, 1) ** .5 * np.clip(1 - x, 0, 1) ** .68
    y = y / y.max() * width / 2
    up = np.stack([x * length, -y], 1); dn = np.stack([x * length, y], 1)[::-1]
    return resample(np.vstack([up, dn[1:-1]]), 1.0, True)

# ---------------------------------------------------------------- hand, in mm

# joint chains: x along the hand, y down, half width
PALM = [(-6, 0, 21), (14, 0, 22), (40, 0, 28), (66, 0, 33), (84, 0, 33)]
FINGERS = {              # knuckle, first angle, bend at each joint, lengths, half widths
    'little': ((79, -25), 27, (-13, -10), (38, 25, 17), (9.6, 8.6, 7.8, 6.8)),
    'ring':   ((89, -10), 9,  (-15, -11), (46, 32, 18), (10.2, 9.2, 8.4, 7.2)),
    'middle': ((92, 7),  -5,  (-15, -11), (50, 35, 19), (10.4, 9.4, 8.6, 7.4)),
    'index':  ((87, 23), -21, (-13, -10), (46, 29, 18), (10.4, 9.4, 8.5, 7.3)),
    'thumb':  ((40, 20), -50, (8, 6), (34, 30, 18), (15, 11.5, 9.8, 8.2)),
}
NAIL = {'little': (36, 13), 'ring': (42, 14.5), 'middle': (45, 15), 'index': (43, 15), 'thumb': (40, 16)}


def hand_parts():
    """Chains (x, y, r) that fill the hand, and the nails."""
    chains, nails = [spline(PALM)], []
    for k, (o, a, bends, ls, rs) in FINGERS.items():
        o = np.array(o, float); back = o - rot([[24 if k != 'thumb' else 34, 0]], a * .6)[0]
        pts = [(*back, rs[0] * 1.05), (*o, rs[0])]
        for l, r, b in zip(ls, rs[1:], (*bends, 0)):
            o = o + rot([[l, 0]], a)[0]; pts.append((*o, r)); last = a; a += b
        chains.append(spline(pts))
        L, w = NAIL[k]
        nails.append(rot(almond(L, w), last) + o - rot([[9, 0]], last)[0])
    return chains, nails


S = 2.0


def fill(shape, polys=(), chains=(), off=(0, 0)):
    m = np.zeros(shape, np.uint8)
    for p in polys: cv2.fillPoly(m, [np.round((p + off) * S * 16).astype(np.int32)], 255, cv2.LINE_8, 4)
    for c in chains:
        c = c[np.r_[True, np.hypot(*np.diff(c[:, :2], axis=0).T) > 1e-6]]
        for x, y, r in c: cv2.circle(m, tuple(int(v) for v in np.round((np.array([x, y]) + off) * S * 16)), int(r * S * 16), 255, -1, cv2.LINE_8, 4)
    return m


def contours(m, off, soft):
    f = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), soft * S)
    cs, _ = cv2.findContours((f > .5).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    p = max(cs, key=len)[:, 0].astype(float) / S - off
    r = int(7 * S); w = np.exp(-.5 * (np.arange(-2*r, 2*r+1) / (r*.5))**2); w /= w.sum()
    q = np.concatenate([p[-2*r:], p, p[:2*r]])
    return np.stack([np.convolve(q[:, i], w, 'valid') for i in (0, 1)], 1)


def open_at_nails(p, nails, gap):
    """Cut the outline where a nail lies over the finger. Returns open lines."""
    p = resample(p, 2, True)
    near = np.zeros(len(p), bool)
    for n in nails:
        d = np.array([cv2.pointPolygonTest(n.astype(np.float32), tuple(map(float, q)), True) for q in p])
        near |= d > -gap
    i0 = int(np.argmax(near)); p, near = np.roll(p, -i0, 0), np.roll(near, -i0)
    out, run = [], []
    for q, c in zip(p, near):
        if not c: run.append(q)
        elif run: out.append(np.array(run)); run = []
    if run: out.append(np.array(run))
    return [r for r in out if len(r) > 12]


SCALE = 4.7              # font pixels per mm
AIM = 14                 # direction of the hand, degrees


def hand_paths():
    """White closed loops, white open lines, red nails. In font pixels."""
    word, _ = N.tube_paths()
    outer = max(word, key=lambda p: p[:, 0].max()); inner = [p for p in word if p is not outer]
    # the tail of the last e: the outline around the far right end
    tip = outer[np.argmax(outer[:, 0])]
    i = int(np.argmax(outer[:, 0])); s = np.r_[0, np.cumsum(np.hypot(*np.diff(np.roll(outer, -i, 0), axis=0).T))]
    o = np.roll(outer, -i, 0); L = s[-1]
    def pair(d):
        a = o[np.searchsorted(s, d)]; rest = o[(s > L - d - 160) & (s < L - d + 160)]
        b = rest[np.argmin(np.hypot(*(rest - a).T))]; return (a + b) / 2, np.hypot(*(a - b)) / 2
    (c1, r1), (c2, r2), (c3, r3) = pair(190), pair(150), pair(110)
    u = (c3 - c1) / np.hypot(*(c3 - c1))
    chains, nails = hand_parts()
    wrist = c2 + np.array(WRIST)
    put = lambda q: rot(q * SCALE, AIM) + wrist
    H = [np.column_stack([put(c[:, :2]), c[:, 2] * SCALE]) for c in chains]; nails = [put(n) for n in nails]
    w0 = H[0][0]; f = rot([[1, 0]], AIM)[0]
    arm = spline([(*c1, r1), (*c2, r2), (*c3, r3 * 1.06),
                  *[(*q, r) for q, r in bridge(c3, u, r3, w0[:2], f, w0[2])], tuple(w0), tuple(H[0][60])], 90)
    H.append(arm)
    a = np.vstack([outer] + [h[:, :2] for h in H] + nails); off = -a.min(0) + 120
    shape = tuple(int(v) for v in ((a.max(0) + off + 200) * S)[::-1])
    m = fill(shape, [outer], off=off)
    # take the round end of the e away, the arm goes on from there
    cut = c3 + u * 10; n = np.array([-u[1], u[0]])
    box = np.array([cut - n * 60, cut + n * 60, cut + n * 60 + u * 200, cut - n * 60 + u * 200])
    keep = fill(shape, [box], off=off); m[keep > 0] = 0
    m = np.maximum(m, fill(shape, chains=H, off=off))
    white = contours(m, off, 11)
    lines = open_at_nails(white, nails, 21)
    return inner, lines, nails


WRIST = (255, -300)


def bridge(p, u, r, q, v, R):
    """Hermite from the tail to the wrist, swelling like a pen pressed down."""
    d = np.hypot(*(q - p)); out = []
    for t in (.25, .5, .75):
        h = np.array([2*t**3 - 3*t**2 + 1, t**3 - 2*t**2 + t, -2*t**3 + 3*t**2, t**3 - t**2])
        out.append((h[0]*p + h[1]*u*d*.9 + h[2]*q + h[3]*v*d*.9, r + (R - r) * t**1.3))
    return out

# ---------------------------------------------------------------- nail symbol

def nail_paths():
    """One nail standing on a fingertip: the outline winds in as a spiral."""
    L, w, turns = 600, 300, 4.3
    base = almond(L, w, 900)
    c = np.array([L * .37, 0])
    d = base - c; ang = np.arctan2(d[:, 1], d[:, 0]) % (2*np.pi); r = np.hypot(*d.T)
    o = np.argsort(ang); A, Rr = ang[o], r[o]
    th = np.linspace(0, turns * 2 * np.pi, 6000)
    start = np.pi * 1.15                                # the line comes in by the cuticle
    rad = np.interp((th + start) % (2*np.pi), A, Rr, period=2*np.pi)
    q = .2 + (1 - .2 - .03) * th / th[-1]           # even steps to the middle
    mix = N.smooth(q, .25, .72)                         # almond first, round at the heart
    rr = (rad * (1 - mix) + np.minimum(w / 2, 1e9) * mix) * (1 - q)
    sp = c + np.stack([np.cos(th + start), np.sin(th + start)], 1) * rr[:, None]
    # fingertip: two sides that stop at the nail
    f = spline([(-330, 0, 186), (-200, 0, 192), (-60, 0, 204), (60, 0, 206), (170, 0, 190), (260, 0, 140)])
    off = np.array([600, 300]); m = fill((1200, 2000), chains=[f], off=off)
    side = contours(m, off, 6)
    parts = open_at_nails(side, [base], 30)
    parts = [p[(p[:, 0] > -330) & (p[:, 0] < 215)] for p in parts]
    out = []
    for p in parts:
        j = np.flatnonzero(np.hypot(*np.diff(p, axis=0).T) > 20)
        out += [x for x in np.split(p, j + 1) if len(x) > 20]
    turn = lambda q: rot(q, 90 - 15)
    return [turn(p) for p in out], [turn(base)], [turn(resample(sp, 2))]


def centre(*groups):
    a = np.vstack([p for g in groups for p in g]); mid = (a.min(0) + a.max(0)) / 2
    return [[p - mid for p in g] for g in groups], a.max(0) - a.min(0)


def flat(path, groups, size, width):
    w, h = (size + 160).astype(int); im = np.full((h, w, 3), 255, np.uint8)
    for ps, closed, col in groups:
        for p in ps: cv2.polylines(im, [np.round((p + size/2 + 80) * 16).astype(np.int32)], closed, col, width, cv2.LINE_AA, 4)
    cv2.imwrite(path, im)


# ---------------------------------------------------------------- neon

RED = np.array([1.0, .035, .045])


def sections_open(P):
    """Open lengths: both ends are painted black, supports along the way."""
    lit, black, posts = [], [], []
    for p in P:
        q = resample(p, 2); n = len(q); g = 4
        lit.append(q[g:n-g]); black += [q[:g+2], q[n-g-2:]]
        L = 2 * n; k = max(2, round(L / 170))
        for u in range(k):
            v = int(np.clip((u + .5) * n / k, 4, n - 5)); d = q[v+3] - q[v-3]; d /= np.hypot(*d)
            posts.append((q[v], np.array([-d[1], d[0]])))
    return lit, black, posts


def render(name, warm, red, size, width, views, cable):
    """warm, red: (closed paths, open paths)"""
    k = width / size[0]; groups = []
    for (c, o), colour in ((warm, N.WARM), (red, RED)):
        c, o = [p * k for p in c], [p * k for p in o]
        a = N.sections(c) if c else ([], [], [])
        b = sections_open(o)
        groups.append(([*a[0], *b[0]], [*a[1], *b[1]], [*a[2], *b[2]], c, o, colour))
    tex = N.scene(groups, cable * k)
    for v, cam in views.items():
        N.VIEWS[v] = cam
        for on in (1, 0):
            f = os.path.join(N.OUT, f'{name}-{v}-{"on" if on else "off"}.jpg')
            cv2.imwrite(f, N.shoot(tex, v, on), [cv2.IMWRITE_JPEG_QUALITY, 90]); print(f)


def svg(path, label, groups, size, width):
    """groups: paths, closed, colour"""
    pad = 60; out = ''
    for ps, closed, col in groups:
        d = ''
        for p in ps:
            q = resample(p, 14, closed) + size / 2 + pad; n = len(q)
            t = (np.roll(q, -1, 0) - np.roll(q, 1, 0)) / 6
            if not closed: t[0] = (q[1] - q[0]) / 3; t[-1] = (q[-1] - q[-2]) / 3
            d += 'M%.1f %.1f' % tuple(q[0])
            for i in range(n if closed else n - 1):
                j = (i + 1) % n
                d += 'C%.1f %.1f %.1f %.1f %.1f %.1f' % (*(q[i] + t[i]), *(q[j] - t[j]), *q[j])
            d += 'Z' if closed else ''
        out += f'<path d="{d}" stroke="{col}"/>'
    w, h = size + 2 * pad
    open(path, 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.0f} {h:.0f}" role="img" aria-label="{label}" '
                          f'fill="none" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round">{out}</svg>')


if __name__ == '__main__':
    (loops, lines, nails), sz = centre(*hand_paths())
    (tip, nail, spiral), nsz = centre(*nail_paths())
    out = lambda f: os.path.join(N.OUT, f)
    if 'flat' in sys.argv:
        flat(out('hand-flat.png'), [(loops, True, (20,)*3), (lines, False, (20,)*3), (nails, True, (40, 30, 225))], sz, 16)
        flat(out('nail-flat.png'), [(tip, False, (20,)*3), (nail, True, (40, 30, 225)), (spiral, False, (40, 30, 225))], nsz, 16)
        sys.exit()
    svg(out('hand.svg'), 'Mesmerize', [(loops, True, 'currentColor'), (lines, False, 'currentColor'), (nails, True, '#e11e28')], sz, 15)
    svg(out('nail.svg'), 'Mesmerize', [(tip, False, 'currentColor'), (nail, True, '#e11e28'), (spiral, False, '#e11e28')], nsz, 15)
    if 'nail' not in sys.argv:
        m = np.vstack(loops + lines); m = m[m[:, 0] < -sz[0] * .1]
        render('hand', (loops, lines), (nails, []), sz, 2760,
               {'front': ((3200, 2000), (0, 0, 0, 5200, 1.0, 0, 0)), 'side': ((2400, 1700), (26, -11, 0, 4200, .80, -40, 0))},
               m[m[:, 1].argmin()])
    if 'nail' not in sys.argv and 'wide' not in sys.argv:       # phones
        render('hand', (loops, lines), (nails, []), sz, 2440, {'tall': ((1600, 2400), (0, 0, 0, 5200, .615, 0, -40))},
               m[m[:, 1].argmin()])
    if 'hand' not in sys.argv:
        a = np.vstack(nail)
        render('nail', ([], tip), (nail, spiral), nsz, 620,
               {'front': ((3200, 2000), (0, 0, 0, 5200, 1.15, 0, 0))}, a[a[:, 1].argmin()])
