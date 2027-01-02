"""Neon sign for Mesmerize.

The word is PP Playground Thin with its swash M, loosened by hand: every letter
has its own size, lean and height, and the word climbs. The letters are joined, the
outline is moved outward so the hairlines are wide enough, and one glass tube
follows that contour. The light on the plaster is calculated from the tube:
every point of the wall adds up the whole tube by distance and angle.

  python3 mesmerize_neon.py          full renders + sign.svg
  python3 mesmerize_neon.py draft    half size, to $OUT
"""
import os, sys
from concurrent.futures import ThreadPoolExecutor
import cv2
import numpy as np
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen

FONT = '/Library/Fonts/PPPlayground-Thin.otf'
GLYPHS = ['M.swsh', 'e', 's', 'm', 'e', 'r', 'i', 'z.ss04', 'e']
ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get('OUT', ROOT)
DRAFT = 'draft' in sys.argv

# ---------------------------------------------------------------- lettering

# size, lean in degrees, lift, extra space after: the hand in the word
HAND = [(1.10, 1, 0, -16), (1.10, -5, 6, 4), (.96, 5, -10, 16), (1.14, -3, 8, 8), (1.07, 4, -6, 44),
        (1.14, -1, 4, 10), (1.06, 2, 2, 56), (1.14, 0, 4, -6), (1.18, 2, 4, 0)]
TALL = 1.16                         # taller than the font, like a fast pen
RISE = 15                           # degrees


def wobble(p):
    """Slow drift of the hand: a few long waves, never the same in two letters."""
    x, y = p[:, 0], p[:, 1]
    dx = 9 * np.sin(y / 71 + x / 190 + 1.1) + 3 * np.sin(x / 62 + y / 88 + .4)
    dy = 9 * np.sin(x / 83 - y / 210 + 2.0) + 3 * np.sin(x / 57 + y / 130) - 34 * np.sin(x / 3200 * np.pi)
    return p + np.stack([dx, dy], 1)


def flatten():
    font = TTFont(FONT); gs = font.getGlyphSet(); k = 900 / font['head'].unitsPerEm
    x, polys = 0, []
    for g, (size, lean, lift, gap) in zip(GLYPHS, HAND):
        adv = font['hmtx'][g][0] * k; first = len(polys)
        pen = DecomposingRecordingPen(gs); gs[g].draw(pen); cur = []
        for op, a in pen.value:
            a = [np.array(p, float) for p in a if p is not None]
            if op == 'moveTo': cur = [a[0]]
            elif op == 'lineTo': cur += [cur[-1] + (a[0] - cur[-1]) * t for t in np.linspace(0, 1, 31)[1:]]
            elif op == 'curveTo':
                p0, (p1, p2, p3) = cur[-1], a
                for t in np.linspace(0, 1, 41)[1:]:
                    cur.append((1-t)**3*p0 + 3*(1-t)**2*t*p1 + 3*(1-t)*t*t*p2 + t**3*p3)
            elif op in ('closePath', 'endPath'):
                polys.append(np.array(cur) * k * [1, -1])
        a = np.radians(lean); R = np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]])
        c = np.array([adv / 2, -120])
        for i in range(first, len(polys)):
            polys[i] = (polys[i] - c) @ R.T * size * [1, TALL] + c * [size, size * TALL] + [x, -lift]
        if g == 'i':                    # bring the dot down to the letter
            dot = min(range(first, len(polys)), key=lambda i: polys[i][:, 1].max())
            polys[dot] = polys[dot] + [-34, 52]
        x += adv * size + gap
    return [wobble(p) for p in polys]


def area(p):
    x, y = p[:, 0], p[:, 1]
    return (x * np.roll(y, -1) - np.roll(x, -1) * y).sum() / 2


def tube_paths(offset=18):
    """Closed centre lines of the tube, centred on 0,0, in font pixels."""
    polys = flatten()
    sign = np.sign(area(max(polys, key=lambda p: abs(area(p)))))
    S = 2
    m = np.zeros((1700 * S, 4600 * S), np.uint8)
    for p in polys:
        t = np.zeros_like(m)
        cv2.fillPoly(t, [np.round((p + [650, 1000]) * S * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
        m = np.maximum(m, t) if area(p) * sign > 0 else np.minimum(m, 255 - t)
    for p in polys:                     # keep the hairlines whole
        cv2.polylines(m, [np.round((p + [650, 1000]) * S * 16).astype(np.int32)], True, 255, 3, cv2.LINE_AA, 4)
    d = cv2.distanceTransform((m < 128).astype(np.uint8), cv2.DIST_L2, 5)
    f = cv2.GaussianBlur((d < offset * S).astype(np.float32), (0, 0), 7 * S)
    cs, _ = cv2.findContours((f > .5).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    out = []
    for c in cs:
        if len(c) < 90 * S: continue
        p = c[:, 0].astype(float) / S
        r, n = 10 * S, len(p)                      # smooth the pixel steps away
        w = np.exp(-.5 * (np.arange(-r*2, r*2+1) / (r*.5))**2); w /= w.sum()
        q = np.concatenate([p[-2*r:], p, p[:2*r]])
        out.append(np.stack([np.convolve(q[:, i], w, 'valid') for i in (0, 1)], 1))
    a = np.radians(-RISE); R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
    out = [p @ R.T for p in out]
    a = np.concatenate(out); mid = (a.min(0) + a.max(0)) / 2
    return [p - mid for p in out], a.max(0) - a.min(0)


def save_svg(paths, size, width, path):
    pad = 60
    d = ''
    for p in paths:
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(np.vstack([p, p[:1]]), axis=0).T))]
        n = max(12, int(s[-1] / 16)); t = np.linspace(0, s[-1], n, endpoint=False)
        c = np.vstack([p, p[:1]])
        q = np.stack([np.interp(t, s, c[:, i]) for i in (0, 1)], 1) + size / 2 + pad
        tan = (np.roll(q, -1, 0) - np.roll(q, 1, 0)) / 6
        d += 'M%.1f %.1f' % tuple(q[0])
        for i in range(n):
            j = (i + 1) % n
            d += 'C%.1f %.1f %.1f %.1f %.1f %.1f' % (*(q[i] + tan[i]), *(q[j] - tan[j]), *q[j])
        d += 'Z'
    w, h = size + 2 * pad
    open(path, 'w').write(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.0f} {h:.0f}" role="img" aria-label="Mesmerize">'
        f'<path d="{d}" fill="none" stroke="currentColor" stroke-width="{width}" stroke-linejoin="round"/></svg>')

# ---------------------------------------------------------------- scene, 12 units = 1 cm

Q = .5 if DRAFT else 1.0            # resolution of the plane textures
PW, PH = 4500, 3900                 # size of the piece of wall
SIGN_W = 2420                       # about 2 m
H_TUBE = 74.                        # distance from the wall
TUBE = 12.5
WARM = np.array([1.0, .52, .115])    # linear light
rng = np.random.default_rng(7)


def noise(sig, sx=None):
    w, h = int(PW * Q), int(PH * Q)
    n = rng.standard_normal((h, w)).astype(np.float32)
    n = cv2.GaussianBlur(n, (0, 0), sig * Q, sigmaY=(sx or sig) * Q)
    return n / n.std()


def big(sig):
    w, h = int(PW / 16), int(PH / 16)
    n = cv2.GaussianBlur(rng.standard_normal((h, w)).astype(np.float32), (0, 0), sig / 16)
    return cv2.resize(n / n.std(), (int(PW * Q), int(PH * Q)), interpolation=cv2.INTER_CUBIC)


def conv(a, kern):
    H, W = a.shape
    return np.fft.irfft2(np.fft.rfft2(a, (2*H, 2*W)) * np.fft.rfft2(kern), (2*H, 2*W))[:H, :W].astype(np.float32)


def grid(H, W):
    y = np.fft.fftfreq(2*H, 1/(2*H)) / Q; x = np.fft.fftfreq(2*W, 1/(2*W)) / Q
    return np.meshgrid(x, y)


def lines(paths, width, ss=2, closed=False):
    w, h = int(PW * Q), int(PH * Q)
    m = np.zeros((h * ss, w * ss), np.uint8)
    for p in paths:
        q = np.round((p + [PW/2, PH/2]) * Q * ss * 16).astype(np.int32)
        cv2.polylines(m, [q], closed, 255, max(1, round(width * Q * ss)), cv2.LINE_AA, 4)
    return cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255


def sections(P):
    """Glass comes in lengths: each ends in a short stretch painted black.
    Returns lit lengths, black stretches and the places of the glass supports."""
    lit, black, posts = [], [], []
    right = max(p[:, 0].max() for p in P)
    for p in P:
        c = np.vstack([p, p[:1]]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]
        L = s[-1]; n = int(L / 2); t = np.linspace(0, L, n, endpoint=False)
        q = np.stack([np.interp(t, s, c[:, i]) for i in (0, 1)], 1)
        cuts = max(1, round(L / 3600)) if L > 900 else 0
        g = 7                                               # half a stretch, in steps of 2
        a = np.unwrap(np.arctan2(*(np.roll(q, -3, 0) - np.roll(q, 3, 0)).T[::-1]))
        bend = np.array([np.ptp(np.take(a, range(i - g - 6, i + g + 7), mode='wrap') % (2*np.pi)) for i in range(n)])
        at = []
        for j in range(cuts):                               # the straightest, lowest spot in each part
            i = np.arange(j * n // cuts, (j + 1) * n // cuts)
            if j: i = i[i > at[-1] + 120]
            at.append(int(i[np.argmin(bend[i] * 900 - q[i, 1] * .35
                                      + 900 * (q[i, 0] > right - 190))]))   # never on the last stroke
        if not at: lit.append(np.vstack([q, q[:2]])); 
        for j, i in enumerate(at):
            e = at[(j + 1) % len(at)]; e += n if e <= i else 0
            lit.append(np.take(q, range(i + g, e - g + 1), axis=0, mode='wrap'))
            black.append(np.take(q, range(i - g - 2, i + g + 3), axis=0, mode='wrap'))
            m = e - i; k = max(1, round(m / 170))
            for u in range(k):
                v = i + int((u + .5) * m / k); d = q[(v + 3) % n] - q[(v - 3) % n]; d /= np.hypot(*d)
                posts.append((q[v % n], np.array([-d[1], d[0]])))
    return lit, black, posts


def smooth(a, lo, hi):
    t = np.clip((a - lo) / (hi - lo), 0, 1); return t * t * (3 - 2 * t)


def scene(groups=None, cable=None):
    """groups: lit, black, supports, closed paths, open paths, colour. Without them, the sign."""
    global XY
    h, w = int(PH * Q), int(PW * Q)
    XY = np.meshgrid((np.arange(w) + .5) / Q - PW/2, (np.arange(h) + .5) / Q - PH/2)
    X, Y = [a.astype(np.float32) for a in XY]; XY = (X, Y)
    if groups is None:
        paths, size = tube_paths(); k = SIGN_W / size[0]
        P = [p * k for p in paths]
        groups = [(*sections(P), P, [], WARM)]
        a_ = np.concatenate(P); a_ = a_[a_[:, 0] < 0]; cable = a_[a_[:, 1].argmin()]  # highest point, the swash of the M
    black, posts = [b for g in groups for b in g[1]], [p for g in groups for p in g[2]]
    lit = [l for g in groups for l in g[0]]

    # rough plaster: trowelled ridges, grain, slow unevenness
    a = noise(5.5, 4.) - noise(10., 7.5) * .8
    ridge = smooth(a / a.std(), -.7, 1.1)
    hm = ridge * 1.55 + noise(3.2) * .42 + noise(1.6) * .2 + noise(30) * 1.1 + big(160) * 3.5
    gy, gx = np.gradient(hm, 1 / Q)
    nz = 1 / np.sqrt(gx**2 + gy**2 + 1); nx, ny = -gx * nz, -gy * nz
    cav = np.clip(1 + (hm - cv2.GaussianBlur(hm, (0, 0), 9 * Q)) * .13, .55, 1.25)
    alb = .50 * (1 + .05 * big(240) + .035 * big(70) + .02 * noise(3)) * cav
    wall = alb[..., None] * np.array([1., .93, .83])

    # light of the tube on the wall
    # (smooth, so it is worked out at a quarter of the size)
    c = 4 if Q == 1 else 2
    KX, KY = [a * c for a in grid(h // c, w // c)]; r3 = (KX**2 + KY**2 + H_TUBE**2)**1.5
    E = np.zeros((h, w, 3), np.float32)
    for g in groups:
        gl = cv2.GaussianBlur(lines(g[0], TUBE), (0, 0), 1.5)
        small = cv2.resize(gl, (w // c, h // c), interpolation=cv2.INTER_AREA)
        with ThreadPoolExecutor(3) as ex:
            Ez, Ex, Ey = [cv2.resize(e, (w, h), interpolation=cv2.INTER_CUBIC) * c * c
                          for e in ex.map(lambda k_: conv(small, k_), (H_TUBE / r3, KX / r3, KY / r3))]
        # conv sums tube at p-k, so the direction to the light is -k
        E += (np.maximum(nz * Ez - nx * Ex - ny * Ey, 0) / Q**2)[..., None] * g[5].astype(np.float32)

    # evening light from the street, upper left, soft
    L = np.array([-.42, -.62, .66]); L /= np.linalg.norm(L)
    amb = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, None) * .8 + .32
    amb *= np.clip(1.04 - Y / PH * .5 - X / PW * .22, .5, 1.4)
    # feet of the supports on the wall
    feet = lines([np.array([c, c + .1]) for c, _ in posts], 13)
    foot = cv2.GaussianBlur(np.roll(np.roll(feet, int(9*Q), 0), int(6*Q), 1), (0, 0), 5 * Q)
    amb *= 1 - .45 * foot; E *= (1 - .35 * cv2.GaussianBlur(feet, (0, 0), 3 * Q))[..., None]
    loop = cable
    # flex from the top edge of the sheet out of the picture
    cab = [np.stack([np.linspace(0, 1, 60)**2 * 0 + loop[0] + 4 * np.sin(np.linspace(0, 5, 60)),
                     np.linspace(-PH/2, loop[1], 60)], 1)]
    def open_line(w_, dx=0, dy=0):
        m = np.zeros((h, w), np.uint8)
        q = np.round((cab[0] + [PW/2 + dx, PH/2 + dy]) * Q * 16).astype(np.int32)
        cv2.polylines(m, [q], False, 255, max(1, round(w_ * Q)), cv2.LINE_AA, 4)
        return cv2.GaussianBlur(m, (0, 0), .7 * Q).astype(np.float32) / 255
    amb *= 1 - .4 * cv2.GaussianBlur(open_line(8, 9, 6), (0, 0), 3 * Q)

    cool = np.array([.90, .93, 1.0])
    out = {}
    for on in (0, 1):
        light = amb[..., None] * cool * (.075 if on else .38)
        if on: light = light + E * .80
        col = wall * light
        c = open_line(6)[..., None]
        col = col * (1 - c) + c * (np.array([.5, .48, .45]) * (light.mean() * 1.1))
        out['wall%d' % on] = col.astype(np.float32)
        # the glass: round section, built from nested strokes
        T = np.zeros((h, w, 3), np.float32)
        A = np.maximum.reduce([np.maximum(lines(g[3], TUBE, closed=True), lines(g[4], TUBE)) for g in groups])
        # clear wall of the tube first, then the gas inside it
        for g in groups:
            gas = (WARM * np.array([1, 1.34, 3.6]) * 7.0 if g[5] is WARM else g[5] * np.array([1, 2.2, 2.1]) * 4.4) if on else 1.
            for f, v in ((1, .16), (.84, .34), (.70, .9), (.45, 1.)):
                m = lines(g[0], TUBE * f)[..., None]; T = T * (1 - m) + m * v * gas
        if on: pass
        else:
            hi = cv2.GaussianBlur(lines([p + [-2.2, -2.4] for p in lit], 2.2), (0, 0), .7 * Q)[..., None]
            T = (T * .35 + .55) * np.array([.40, .415, .41]) * .62 * A[..., None] + hi * .36 * A[..., None]
            s = cv2.GaussianBlur(np.roll(np.roll(A, int(36*Q), 0), int(24*Q), 1), (0, 0), 8 * Q)
            out['wall0'] *= (1 - .40 * s)[..., None]
        # glass supports: a clear fork around the tube
        for g in groups:
            fork = lines([np.array([c - n_ * 10, c + n_ * 10]) for c, n_ in g[2]], 4.5)[..., None]
            lamp = WARM * np.array([1, 1.15, 2]) * 1.5 if g[5] is WARM else g[5] * .8
            fc = lamp if on else np.array([.34, .35, .35])
            T = T * (1 - fork * .8) + fork * .8 * fc; A = np.maximum(A, fork[..., 0] * .75)
        # painted joints
        b = lines(black, TUBE + 2.5)[..., None]
        bh = cv2.GaussianBlur(lines([p + [-2.5, -2.8] for p in black], 2), (0, 0), 1 * Q)[..., None]
        T = T * (1 - b) + b * (np.array([.011, .010, .009]) + bh * (WARM * .05 if on else .07))
        A = np.maximum(A, b[..., 0])
        out['tube%d' % on] = np.dstack([T, A]).astype(np.float32)
    return out

# ---------------------------------------------------------------- camera

def project(tex, z, cam, size):
    """Plane at distance z from the wall, seen by a pinhole camera."""
    W, H = size; yaw, pitch, roll, dist, zoom, cx, cy = cam
    cyw, syw, cp, sp, cr, sr = [f(np.radians(v)) for v in (yaw, pitch, roll) for f in (np.cos, np.sin)]
    R = np.array([[cr, -sr, 0], [sr, cr, 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]]) \
        @ np.array([[cyw, 0, syw], [0, 1, 0], [-syw, 0, cyw]])
    f = dist * zoom
    K = np.array([[f, 0, W/2 + cx], [0, f, H/2 + cy], [0, 0, 1]])
    M = np.column_stack([R[:, 0], R[:, 1], R[:, 2] * -z + [0, 0, dist]])
    T = np.array([[1/Q, 0, -PW/2], [0, 1/Q, -PH/2], [0, 0, 1]])
    return cv2.warpPerspective(tex, K @ M @ T, (W, H), flags=cv2.INTER_AREA if zoom < .5 else cv2.INTER_LINEAR,
                               borderMode=cv2.BORDER_REFLECT_101)


def glare(img, on):
    s = img.shape[1] / 3200 if img.shape[1] > img.shape[0] else img.shape[0] / 2400
    if not on: return img
    out = img * .80
    for sig, g in ((3, .10), (11, .055), (38, .030), (130, .018)):
        sig *= s; d = max(1, int(sig / 6))
        b = cv2.resize(img, None, fx=1/d, fy=1/d, interpolation=cv2.INTER_AREA)
        b = cv2.GaussianBlur(b, (0, 0), sig / d)
        out += g * cv2.resize(b, (img.shape[1], img.shape[0]), interpolation=cv2.INTER_LINEAR)
    return out


def develop(img):
    x = np.maximum(img, 0) * 1.25
    lum = x @ np.array([.2126, .7152, .0722], np.float32)
    x = x + np.maximum(lum - 1.6, 0)[..., None] * .22        # bright light runs to white
    x = x * (2.51 * x + .03) / (x * (2.43 * x + .59) + .14)
    x = np.clip(x, 0, 1) ** (1 / 2.2)
    g = np.random.default_rng(3).standard_normal(x.shape[:2]).astype(np.float32)
    x += cv2.GaussianBlur(g, (0, 0), .8)[..., None] * .012
    return (np.clip(x, 0, 1)[..., ::-1] * 255 + .5).astype(np.uint8)


VIEWS = {                     # yaw, pitch, roll, distance, zoom, shift
    'front': ((3200, 2000), (0, 0, 0, 5200, 1.0, 0, 0)),
    'tall':  ((1600, 2400), (0, 0, 0, 5200, .60, 0, -40)),
    'side':  ((2400, 2400), (30, -13, 0, 3900, .88, -50, 0)),
}


def shoot(tex, view, on):
    (W, H), cam = VIEWS[view]
    s = .5 if DRAFT else 1
    cam = (*cam[:4], cam[4] * s, cam[5] * s, cam[6] * s); size = (int(W * s), int(H * s))
    img = project(tex['wall%d' % on], 0, cam, size)
    t = project(tex['tube%d' % on], H_TUBE, cam, size); img = img * (1 - t[..., 3:]) + t[..., :3]
    return develop(glare(img, on))


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    paths, size = tube_paths()
    save_svg(paths, size, 13, os.path.join(OUT, 'sign.svg'))
    tex = scene()
    def job(a):
        v, on = a; f = os.path.join(OUT, f'{v}-{"on" if on else "off"}.jpg')
        cv2.imwrite(f, shoot(tex, v, on), [cv2.IMWRITE_JPEG_QUALITY, 90]); return f
    with ThreadPoolExecutor(3) as ex:
        for f in ex.map(job, [(v, on) for v in VIEWS for on in (1, 0)]): print(f)
