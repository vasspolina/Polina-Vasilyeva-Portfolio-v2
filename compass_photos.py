"""Photo grade for the Compass print pieces: _incoming/compass-print/pic -> _incoming/compass-print/graded.

One quiet look over pictures from many photographers: neutral whites, highlights held, shadows opened, verticals upright, loud
colour calmed. Tone and geometry only: nothing is added, removed or repainted, and people are not retouched.

    python3 compass_photos.py [names that start with this]
"""
import glob, os, sys
from concurrent.futures import ThreadPoolExecutor
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(HERE, "_incoming/compass-print")
# wb: how far near-white areas move to neutral; ev: stops; hi / sh: hold highlights, open shadows; con: contrast; sat: colour; up: straighten
ROOM = dict(wb=.85, ev=.07, hi=.12, sh=.25, con=.14, sat=.86, up=1)
SET = {"5": dict(wb=0, ev=.85, sh=.4, up=0), "12": dict(wb=0, sat=.8, sh=.35), "39": dict(wb=0, sat=.76, hi=.4), "20": dict(sh=.5, ev=.1), "37": dict(sh=.5, ev=.1, sat=.82),
       "14": dict(sat=.76), "9": dict(sat=.76), "41": dict(sat=.8), "22": dict(sat=.82), "31": dict(hi=.5), "18": dict(ev=.05), "26": dict(ev=.05),
       "431": dict(wb=0, ev=.2, sh=.3, sat=.8, up=0), "435": dict(wb=0, ev=.1, sat=0, con=.22, up=0), "437": dict(wb=0, sat=.72, sh=.2, hi=.5, up=0, cool=.18), "439": dict(wb=0, ev=.3, sh=.4, sat=.8, up=0),
       "441": dict(wb=0, hi=.45, sh=.15, con=.2, sat=.9, up=0), "brochure": dict(wb=.6, ev=-.12, hi=.6, sh=.1, con=.26, sat=.88, up=0), "erez": dict(wb=0, ev=.1, hi=.4, sh=.3, sat=.88, up=0)}
OUT = dict(wb=0, ev=.04, sh=.25, hi=.25, sat=.84, up=0)  # the listing ads: houses and people outdoors
SET |= {f"la-{k}": OUT for k in ("josh", "ives", "hollywood", "norris", "lumber", "corwith", "east1", "east2", "east5", "east6", "dc1", "barn", "glen")}
SET |= {"la-anja": {**OUT, "hi": .4}, "la-dc4": {**OUT, "sat": .68}, "la-barn": {**OUT, "sat": .76}, "la-east7": dict(up=0), "la-dc3": dict(sat=.78)}

def upright(im):
    """Turns near-vertical edges truly vertical with one keystone correction, then crops to the filled frame."""
    h, w = im.shape[:2]; g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    ls = cv2.createLineSegmentDetector().detect(g)[0]
    if ls is None: return im, 0
    a = ls.reshape(-1, 4); dx, dy = a[:, 2] - a[:, 0], a[:, 3] - a[:, 1]; L = np.hypot(dx, dy)
    k = (L > h * .09) & (np.abs(dx) < np.abs(dy) * .14); a, dx, dy, L = a[k], dx[k], dy[k], L[k]
    if len(a) < 6: return im, 0
    x = (a[:, 0] + a[:, 2]) / 2 / w - .5; m = dx / dy; W = L.copy()
    for _ in range(25):  # lean = p + q * x, fitted so that stray edges count for little
        A = np.stack([np.ones_like(x), x], 1); p, q = np.linalg.solve((A * W[:, None]).T @ A + np.eye(2) * 1e-3 * L.sum(), (A * W[:, None]).T @ m)
        W = L / (1 + ((m - p - q * x) / .012) ** 2)
    p, q = np.clip(p, -.05, .05), np.clip(q, -.16, .16)
    l, r = (p - q / 2) * h / 2, (p + q / 2) * h / 2
    s = np.float32([[-l, 0], [w - r, 0], [w + r, h], [l, h]]); M = cv2.getPerspectiveTransform(s, np.float32([[0, 0], [w, 0], [w, h], [0, h]]))
    o = cv2.warpPerspective(im, M, (w, h), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
    ok = cv2.warpPerspective(np.full((h, w), 255, np.uint8), M, (w, h), flags=cv2.INTER_NEAREST) > 0
    for c in range(0, 200):  # trim evenly, same proportions, until no edge is invented
        t = c / 1000; y0, x0 = int(h * t) + 1, int(w * t) + 1
        if ok[y0:h - y0, x0:w - x0].all(): break
    return o[y0:h - y0, x0:w - x0], c / 10

def grade(im, wb, ev, hi, sh, con, sat, up, cool=0):
    f = im.astype(np.float32) / 255; lin = np.where(f <= .04045, f / 12.92, ((f + .055) / 1.055) ** 2.4)
    if wb:  # the lightest low-colour areas are walls and ceilings
        mx, mn = f.max(2), f.min(2); k = (mx > .62) & (mx < .985) & (mx - mn < .16)
        if k.mean() > .02:
            m = np.median(lin[k], 0); lin = lin * (1 + wb * (m.mean() / m - 1))
    if cool: lin = lin * np.float32([1 + cool, 1, 1 - cool * .45])
    lin = np.clip(lin * 2 ** ev, 0, 4); f = np.where(lin <= .0031308, lin * 12.92, 1.055 * np.maximum(lin, 1e-6) ** (1 / 2.4) - .055)
    lab = cv2.cvtColor(np.clip(f, 0, 1).astype(np.float32), cv2.COLOR_BGR2LAB); l = lab[..., 0] / 100
    h, w = l.shape; z = min(1, 420 / w)  # broad light, read from a small copy and kept apart from detail
    base = cv2.bilateralFilter(cv2.resize(l, (round(w * z), round(h * z)), interpolation=cv2.INTER_AREA), 15, .15, 6)
    base = cv2.resize(cv2.GaussianBlur(base, (0, 0), 1.2), (w, h), interpolation=cv2.INTER_CUBIC)
    b = base + sh * .55 * base * (1 - base) ** 3 - hi * .15 * np.clip((base - .62) / .38, 0, 1) ** 1.6
    b = b + con * (b - .5) * 3.6 * b * (1 - b)
    l = b + (l - base)
    l += .35 * (l - cv2.GaussianBlur(l, (0, 0), max(.7, w / 1100)))
    c = np.hypot(lab[..., 1], lab[..., 2]); s = sat * (1 - .22 * np.clip((c - 35) / 50, 0, 1))  # the loudest colours come down most
    lab[..., 0] = np.clip(l, 0, .985) * 100; lab[..., 1] *= s; lab[..., 2] *= s
    return (np.clip(cv2.cvtColor(lab, cv2.COLOR_LAB2BGR), 0, 1) * 255 + .5).astype(np.uint8)

def one(p):
    n = os.path.basename(p)[:-4]; o = {**ROOM, **SET.get(n, {})}; im = cv2.imread(p); cut = 0
    if o["up"]: im, cut = upright(im)
    cv2.imwrite(f"{SRC}/graded/{n}.jpg", grade(im, **o), [cv2.IMWRITE_JPEG_QUALITY, 96]); return f"{n} {im.shape[1]}x{im.shape[0]} trim {cut}%"
if __name__ == "__main__":
    os.makedirs(f"{SRC}/graded", exist_ok=True); cv2.setNumThreads(1)
    with ThreadPoolExecutor(4) as ex: print("\n".join(ex.map(one, sorted(glob.glob(f"{SRC}/pic/{sys.argv[1] if len(sys.argv) > 1 else str()}*.jpg")))))
    im = cv2.imread(f"{SRC}/graded/5.jpg", 0); h, w = im.shape; c = round(h * 270 / 393); x = round((w - c) * .6)   # the plate inside the brochure: black and white, upright
    cv2.imwrite(f"{SRC}/graded/5-plate.jpg", (255 * (im[:, x:x + c] / 255) ** .74).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 96])
