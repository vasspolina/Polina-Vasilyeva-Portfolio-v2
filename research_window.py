"""Open Studios 2016 in cut vinyl across the windows of Green Hall, 1156 Chapel Street, the Yale School of Art.

Every letter is cut out of the painted sheet with its own drips and stands straight on the glass, two to a bay; the film runs
over the slim frames, the columns and the railing stay in front. The drips of the fourth bay run on through the window under it.

    python3 research_window.py            assets/research/green-hall.webp (the building, windows empty) -> window-vinyl.webp
    python3 research_window.py clean <f>  green-hall.webp again, from the picture that had paper posters in two of its bays
Photograph: Architect Magazine (Deborah Berke Partners, now TenBerke).
"""
import json, os, sys
import cv2, fitz, numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "assets/research/")
A = json.loads(open(os.path.join(HERE, "js/research-lettering.js")).read()[len("window.LETTERING="):-2])

# glass of a bay: left, right, then the heights of its top and its foot at the left and at the right
UP = [(28, 194, 328, 296, 541, 522), (225, 410, 284, 251, 512, 491), (443, 651, 238, 194, 482, 457), (686, 924, 189, 138, 447, 418), (964, 1237, 136, 79, 405, 375), (1278, 1593, 66, 6, 359, 323)]
LOW = [(684, 917, 625, 600, 882, 874), (965, 1230, 596, 567, 871, 861), (1279, 1586, 561, 533, 860, 850)]
RAIL = lambda x: np.interp(x, [585, 1540], [875, 832])

def quad(b, foot=None): x0, x1, a, c, d, e = b; return np.float32([(x0, a), (x1, c), (x1, e), (x0, d)])
def bounds(d):
    from research_guide import bounds as f
    return f(d)

def letter(key, x, base, w, foot):
    """One letter of the sheet with its drips: left edge x, standing on base, as wide as w. The long drips run down to about foot."""
    ids = [i for i, s in enumerate(A["s"]) if s["l"] == key]; b = [bounds(A["s"][i]["o"]) for i in ids]; x0, x1, y1 = min(v[0] for v in b), max(v[2] for v in b), max(v[3] for v in b); k = w / (x1 - x0)
    o = "".join(f'<path transform="translate({x - x0 * k:.1f} {base - y1 * k:.1f}) scale({k:.4f})" d="{A["s"][i]["o"]}"/>' for i in ids); ends = []
    for r in A["r"]:
        if r["p"] not in ids: continue
        bx, by, bw, bh = r["b"]; top = base + (by - y1) * k; s = 1
        if r["h"] > 60: s = max(1, (foot - top) * (.6 + .5 * ((bx * 7919) % 100) / 100) / (bh * k)); ends.append((x + (bx - x0 + bw / 2) * k, top + bh * k * s, bw * k))
        o += f'<path transform="translate({x - x0 * k:.1f} {top - by * k * s:.1f}) scale({k:.4f})" d="{r["d"]}"/>' if r["h"] <= 60 else f'<path transform="translate({x - x0 * k:.1f} {top - by * k * s:.1f}) scale({k:.4f} {k * s:.4f})" stroke="#000" stroke-width="{3.2 / k:.2f}" vector-effect="non-scaling-stroke" d="{r["d"]}"/>'
    return o, ends
def span(key):
    b = [bounds(s["o"]) for s in A["s"] if s["l"] == key]; return max(v[2] for v in b) - min(v[0] for v in b), max(v[3] for v in b) - min(v[1] for v in b)

W, H = 1150, 1000                                                                                   # a bay, flat
def bay(keys, base, tall, foot, H=H, wide=.93):
    """One or two letters side by side, as large as the glass lets them be."""
    S = [span(k) for k in keys]; gap = 26 * (len(keys) - 1); k = min((W * wide - gap) / sum(s[0] for s in S), tall / max(s[1] for s in S)); x = (W - gap - k * sum(s[0] for s in S)) / 2; o, e = "", []
    for key, s in zip(keys, S): p, q = letter(key, x, base, s[0] * k, foot); o += p; e += q; x += s[0] * k + gap
    return o, e

def raster(o, h=H, k=2):
    p = fitz.open(stream=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}"><path fill="#fff" d="M0 0H{W}V{h}H0z"/>{o}</svg>'.encode(), filetype="svg")[0].get_pixmap(matrix=fitz.Matrix(k, k))
    return 1 - np.frombuffer(p.samples, "uint8").reshape(p.height, p.width, -1)[:, :, 0].astype("float32") / 255

def glass(shape):
    """1 inside the bays, behind the railing, drawn at four times the size."""
    z = 4; m = np.zeros((shape[0] * z, shape[1] * z), "uint8"); P = lambda p: np.int32(np.float32(p) * z)
    for b in UP + LOW: cv2.fillPoly(m, [P(quad(b))], 255)
    yy, xx = np.mgrid[0:m.shape[0], 0:m.shape[1]] / z; m[(xx > 585) & (yy > RAIL(xx) - 4)] = 0
    return cv2.resize(m, shape[::-1], interpolation=cv2.INTER_AREA).astype("float32") / 255

def vinyl():
    im = np.asarray(Image.open(OUT + "green-hall.webp").convert("RGB")).astype("float32"); h, w = im.shape[:2]; a = np.zeros((h, w), "float32")
    def hang(art, b):
        M = cv2.getPerspectiveTransform(np.float32([(0, 0), (art.shape[1], 0), (art.shape[1], art.shape[0]), (0, art.shape[0])]), quad(b) * 3)
        np.maximum(a, cv2.resize(cv2.warpPerspective(art, M, (w * 3, h * 3), flags=cv2.INTER_AREA), (w, h), interpolation=cv2.INTER_AREA), out=a)
    drop = ((232, 700, 420), (322, 790, 250), (690, 790, 600), (905, 738, 330))                     # in the fourth bay the paint runs on: x, from, and how far down the window below
    run = lambda x, y0, y1, t=7: f'<path d="M{x - t * .8:.1f} {y0}L{x + t * .8:.1f} {y0}L{x + t * .42:.1f} {y1 - 14}A{t * .62:.1f} {t * .9:.1f} 0 1 1 {x - t * .42:.1f} {y1 - 14}Z"/>'
    for i, (b, keys) in enumerate(zip(UP, (["O", "P"], ["E", "N"], ["S", "T"], ["U", "D"], ["I", "O.end"], ["S.end"]))):
        o = bay(keys, 800, 745, 1120, wide=.97)[0]; hang(raster(o + ("".join(run(x, y, 1030) for x, y, _ in drop) if i == 3 else "")), b)
    hang(raster("".join(run(x, -30, y) for x, _, y in drop)), LOW[0])
    for b, keys in zip(LOW[1:], (["2", "0"], ["1", "6"])): hang(raster(bay(keys, 690, 640, 1000, wide=.93)[0]), b)
    a = (a * glass((h, w)))[..., None]
    # cut film on the outside of the glass: dense, a little gloss from the evening sky, a light edge where it was cut
    yy = np.mgrid[0:h, 0:w][0]; sky = np.float32([62, 62, 92]) * (.30 + .30 * np.clip(1 - yy / 900, 0, 1))[..., None]; ink = np.float32([9, 8, 13]) + sky * .55 + cv2.GaussianBlur(im, (0, 0), 14) * .05
    rim = np.clip(a - np.roll(np.roll(a, 1, 0), 1, 1), 0, 1) * 20
    return np.clip(im * (1 - a * .975) + (ink + rim) * a * .975, 0, 255)

def clean(path):
    """The two bays that held paper: the room shows again, taken from the bay beside them, which has the same light and the same wall."""
    im = np.asarray(Image.open(path).convert("RGB")).astype("float32"); h, w = im.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]; R = float
    src = np.float32([(690, 627), (908, 603), (908, RAIL(908) - 5), (690, RAIL(690) - 5)])
    for (x0, x1, a, c, _, _), flip in zip(LOW[1:], (False, True)):
        q = np.float32([(x0 - 2, a - 2), (x1 + 3, c - 2), (x1 + 3, RAIL(x1) - 2), (x0 - 2, RAIL(x0) - 2)]); s = src[[1, 0, 3, 2]] if flip else src
        p = cv2.warpPerspective(im, cv2.getPerspectiveTransform(s, q), (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); m = np.zeros((h, w), "float32"); cv2.fillPoly(m, [np.int32(q)], 1)
        m = cv2.GaussianBlur(m, (0, 0), .7)[..., None]; im = im * (1 - m) + p * m
    # the railing in front of them, where the paper had eaten into it
    def poly(pts, col, soft=.7):
        nonlocal im
        m = np.zeros((h * 4, w * 4), "uint8"); cv2.fillPoly(m, [np.int32(np.float32(pts) * 4)], 255); m = cv2.GaussianBlur(cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype("float32") / 255, (0, 0), soft)[..., None]; im = im * (1 - m) + col * m
    under = cv2.GaussianBlur(im[np.clip(RAIL(np.arange(w)) - 9, 0, h - 1).astype(int), np.arange(w)][None], (0, 0), 6) * .9; top, foot = (lambda x: np.interp(x, [965, 1542], [858, 833])), (lambda x: np.interp(x, [960, 1535], [873, 854])); blue = np.float32([58, 62, 122])
    for x0, x1 in ((965, 1231), (1279, 1541)): poly([(x0, top(x0) - 4), (x1, top(x1) - 4), (x1, foot(x1)), (x0, foot(x0))], under)
    poly([(1558, 836), (1592, 849), (1592, 872), (1558, 862)], blue * .9); line = lambda a, b, t=1.7: poly([(a[0], a[1] - t), (b[0], b[1] - t), (b[0], b[1] + t), (a[0], a[1] + t)], blue, .5)
    line((960, top(960)), (1545, top(1545))); line((1556, 834), (1594, 848), 2.2)
    for x in (983, 1157, 1345, 1462): poly([(x - 1.6, top(x)), (x + 1.6, top(x)), (x + 1.6, foot(x) + 1), (x - 1.6, foot(x) + 1)], blue, .5)
    return im

if __name__ == "__main__":
    save = lambda im, n: Image.fromarray(np.clip(im, 0, 255).astype("uint8")).save(OUT + n + ".webp", quality=92, method=6)
    if sys.argv[1:2] == ["clean"]: save(clean(sys.argv[2]), "green-hall")
    save(vinyl(), "window-vinyl")
