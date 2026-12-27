"""Cuts the Malign Influence poster into the pieces js/malign.js animates.

Reads the front and back artwork in assets/isaac-howell and writes malign-atlas.webp (every title letter
and every word of text, lifted from the print itself, nothing redrawn), malign-photo.webp (the one photo the
title is printed across, with the letters taken off it, for its flight) and js/malign-data.js (where each
piece sits, the curve the title runs on, the corners of the four photos on the back).
Run it only when the artwork changes: python3 malign_motion.py
"""
import json, os
import cv2, numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(HERE, "assets", "isaac-howell")
K = .75            # atlas scale against the 2433 px artwork
PAD = 3
INK = (35, 31, 32)

# Connected shapes of the front, in reading order, named by a point inside or near each one (their centres).
TITLE = [("M", (332, 574)), ("a", (685, 426)), ("l", (882, 267)), ("i", (1028, 292), (1028, 88)), ("g", (1247, 306)), ("n", (1576, 273)),
         ("I", (1895, 396)), ("n", (2003, 575)), ("fl", (2187, 800)), ("u", (2200, 1051)), ("e", (2237, 1260)), ("n", (2239, 1481)), ("c", (2219, 1669)), ("e", (2186, 1865)),
         ("o", (2101, 2111)), ("n", (2033, 2290)),
         ("t", (1938, 2490)), ("h", (1859, 2620)), ("e", (1736, 2740)),
         ("I", (1634, 2872)), ("n", (1534, 2921)), ("f", (1448, 3025)), ("o", (1338, 3044)), ("r", (1234, 3096)), ("m", (1070, 3132)), ("a", (888, 3122)),
         ("t", (772, 3117)), ("i", (697, 3065), (631, 3139)), ("o", (604, 3004)), ("n", (499, 2897)),
         ("I", (380, 2746)), ("n", (364, 2640)), ("t", (318, 2541)), ("e", (308, 2436)), ("r", (283, 2330)), ("c", (277, 2228)), ("h", (247, 2096)),
         ("a", (267, 1962)), ("n", (262, 1833)), ("g", (295, 1705)), ("e", (281, 1574))]
XH = set("anueconrm")   # letters with no ascender or descender: they carry the curve and the size
# The photos on the back, corners read off the print, refined below.
PHOTOS = [[(138, 371), (618, 134), (947, 811), (470, 1048)], [(1612, 904), (2115, 1079), (1869, 1794), (1369, 1616)],
          [(691, 1963), (1172, 1731), (1500, 2413), (1024, 2646)], [(1616, 2220), (2109, 2378), (1867, 3108), (1369, 2940)]]

A = cv2.imread(os.path.join(ART, "drop10-2433.webp"))
B = cv2.imread(os.path.join(ART, "drop11-2433.webp"))
H, W = A.shape[:2]
ink = np.clip((255 - A.min(2).astype(float)) / (255 - min(INK)), 0, 1)
n, lab, st, cen = cv2.connectedComponentsWithStats((A.min(2) < 140).astype("uint8"), connectivity=8)
# each soft edge pixel goes to the shape it is nearest to
_, near = cv2.distanceTransformWithLabels((lab == 0).astype("uint8"), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
seed = np.zeros(near.max() + 1, int); m = lab > 0; seed[near[m]] = lab[m]
owner = seed[near]

def at(p):
    d = np.hypot(cen[1:, 0] - p[0], cen[1:, 1] - p[1]); i = int(d.argmin()) + 1
    assert d[i - 1] < 4, (p, d[i - 1]); return i
title = [(t[0], [at(p) for p in t[1:]]) for t in TITLE]
used = {i for _, ids in title for i in ids}
assert len(used) == sum(len(ids) for _, ids in title)

# lines of text: turn the block upright by its own angle, then read the rows
rest = [i for i in range(1, n) if i not in used and st[i, 4] > 60]
ANG = np.radians(15.6)
v = lambda p: -np.sin(ANG) * p[0] + np.cos(ANG) * p[1]
body = sorted((v(cen[i]), i) for i in rest)
LINES = 13
big = [(y, i) for y, i in body if st[i, 4] > 1200]
gaps = sorted(range(1, len(big)), key=lambda k: big[k][0] - big[k - 1][0])[-(LINES - 1):]
cuts = [(big[k][0] + big[k - 1][0]) / 2 for k in sorted(gaps)]
rows = [[] for _ in range(LINES)]
for y, i in body: rows[int(np.searchsorted(cuts, y))].append(i)

# and the rows into words, at the gaps wider than the row's own letter spacing
words = []
for row in rows:
    ext = []
    for i in row:
        q = np.argwhere(lab == i)[:, ::-1] @ np.array([np.cos(ANG), np.sin(ANG)]); ext.append((q.min(), q.max(), i))
    ext.sort(); tall = np.median([np.ptp(np.argwhere(lab == i)[:, ::-1] @ np.array([-np.sin(ANG), np.cos(ANG)])) for i in row])
    word, end = [ext[0][2]], ext[0][1]
    for a, b, i in ext[1:]:
        if a - end > .34 * tall: words.append(word); word = []
        word.append(i); end = max(end, b)
    words.append(word)
print(len(words), "words")

def piece(ids):
    x0 = min(st[i, 0] for i in ids) - PAD; y0 = min(st[i, 1] for i in ids) - PAD
    x1 = max(st[i, 0] + st[i, 2] for i in ids) + PAD; y1 = max(st[i, 1] + st[i, 3] for i in ids) + PAD
    x0, y0, x1, y1 = [int(q) for q in (max(x0, 0), max(y0, 0), min(x1, W), min(y1, H))]
    a = (ink * np.isin(owner, ids))[y0:y1, x0:x1]
    return a, (x0, y0, x1 - x0, y1 - y0)
pieces = [piece(ids) for _, ids in title] + [piece(w) for w in words]

# shelf packing
aw, x, y, sh, spots = 2048, 0, 0, 0, {}
for k in sorted(range(len(pieces)), key=lambda k: -pieces[k][1][3]):
    w, h = [int(np.ceil(q * K)) for q in pieces[k][1][2:]]
    if x + w + 2 > aw: x, y, sh = 0, y + sh + 2, 0
    spots[k] = (x, y, w, h); x += w + 2; sh = max(sh, h)
atlas = np.zeros((y + sh, aw, 4), "uint8"); atlas[..., :3] = INK
for k, (a, _) in enumerate(pieces):
    x, y, w, h = spots[k]
    atlas[y:y + h, x:x + w, 3] = (cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA) * 255).round()
Image.fromarray(atlas).save(os.path.join(ART, "malign-atlas.webp"), lossless=True, method=6)

# the curve: a smooth r(angle) through the small letters, walked clockwise from the M
C = np.array([1225., 1730.])
mid = np.array([[pieces[k][1][0] + pieces[k][1][2] / 2, pieces[k][1][1] + pieces[k][1][3] / 2] for k in range(len(title))])
th = np.unwrap(np.arctan2(mid[:, 1] - C[1], mid[:, 0] - C[0]))
rad = np.hypot(*(mid - C).T)
small = np.array([t[0] in XH for t in title])
def basis(t, N=4): return np.stack([np.ones_like(t)] + [f(j * t) for j in range(1, N + 1) for f in (np.cos, np.sin)], -1)
reg = np.diag([0] + [2e-3 * j ** 4 for j in range(1, 5) for _ in (0, 1)])
X = basis(th[small]); co = np.linalg.solve(X.T @ X + reg, X.T @ rad[small])
print("curve misses the small letters by at most", np.abs(X @ co - rad[small]).max().round(1), "px")
t = np.linspace(th[0] - .55, th[-1] + .1, 400)
P = C + (basis(t) @ co)[:, None] * np.stack([np.cos(t), np.sin(t)], -1)
s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
g = np.linspace(0, s[-1], 121)
P = np.stack([np.interp(g, s, P[:, j]) for j in (0, 1)], -1)
sk = np.interp(np.interp(th, t, s), g, g)
tan = np.gradient(P, axis=0); rot = np.unwrap(np.arctan2(tan[:, 1], tan[:, 0]))
# the size of the type along it, from the height of the small letters across the curve
hs = []
for k in np.flatnonzero(small):
    pts = np.argwhere(np.isin(lab, title[k][1]))[:, ::-1]; r = np.interp(sk[k], g, rot)
    q = pts @ np.array([-np.sin(r), np.cos(r)]); hs.append(q.max() - q.min())
print('letter heights', np.round(hs).astype(int).tolist())
size = np.polyval(np.polyfit(sk[small], hs, 3), np.clip(g, sk[small][0], sk[small][-1]))
print("type size runs from", size.max().round(), "to", size.min().round())

# photo corners: a straight line through the outer pixels of each side
sh = -5   # the back is printed 5 px left of a straight mirror of the front
G = cv2.warpAffine(A[:, ::-1].copy(), np.float32([[1, 0, sh], [0, 1, 0]]), (W, H), borderValue=(255,) * 3)
diff = np.abs(G.astype(int) - B).max(2) > 14
def refine(q):
    q = np.array(q, float); c = q.mean(0); ls = []
    for a, b in zip(q, np.roll(q, -1, 0)):
        d = (b - a) / np.hypot(*(b - a)); nrm = np.array([d[1], -d[0]]); nrm *= np.sign(nrm @ (a - c)); hit = []
        for u in np.linspace(.06, .94, 300):
            p = a + (b - a) * u
            for o in np.arange(14, -14, -.5):
                x, y = (p + nrm * o).round().astype(int)
                if 0 <= x < W and 0 <= y < H and diff[y, x]: hit.append(p + nrm * o); break
        hit = np.array(hit); best = None
        rng = np.random.default_rng(1)
        for _ in range(400):
            i, j = rng.choice(len(hit), 2, replace=False); e = hit[j] - hit[i]
            if np.hypot(*e) < 80: continue
            e /= np.hypot(*e); ok = np.abs((hit - hit[i]) @ np.array([e[1], -e[0]])) < 1
            if best is None or ok.sum() > best.sum(): best = ok
        h = hit[best]; o = h.mean(0); e = np.linalg.svd(h - o)[2][0]; ls.append((o, e, best.mean()))
    out = []
    for (o1, e1, _), (o2, e2, _) in zip([ls[-1]] + ls[:-1], ls):
        k = np.linalg.solve(np.stack([e1, -e2], 1), o2 - o1)[0]; out.append((o1 + e1 * k).round(1).tolist())
    print("photo", out, [round(l[2], 2) for l in ls]); return out
photos = [refine(q) for q in PHOTOS]

# the last photo without the title printed across it: the letters filled in from around them, with the grain put back
q = np.array(photos[3]); x0, y0 = np.floor(q.min(0)).astype(int); x1, y1 = np.ceil(q.max(0)).astype(int)
over = cv2.warpAffine(np.isin(owner, list(used)).astype("uint8")[:, ::-1] * (ink[:, ::-1] > .02).astype("uint8"), np.float32([[1, 0, sh], [0, 1, 0]]), (W, H))
over = cv2.dilate(over, np.ones((7, 7), "uint8"))
inside = np.zeros((H, W), "uint8"); cv2.fillPoly(inside, [np.round(q).astype(int)], 1)
hole = (over & cv2.erode(inside, np.ones((5, 5), "uint8")))[y0:y1, x0:x1]
crop = B[y0:y1, x0:x1].copy(); outside = 1 - cv2.erode(inside, np.ones((5, 5), "uint8"))[y0:y1, x0:x1]
fill = cv2.inpaint(crop, ((hole | outside) * 255).astype("uint8"), 9, cv2.INPAINT_TELEA).astype(float)
grain = np.random.default_rng(2).normal(0, 7, hole.shape); grain = cv2.GaussianBlur(grain, (0, 0), .8) * 1.6
fill += (grain * (hole | outside))[..., None]
clean = np.where((hole | outside)[..., None] > 0, fill, crop).clip(0, 255).astype("uint8")
Image.fromarray(clean[..., ::-1]).resize((round((x1 - x0) * .75), round((y1 - y0) * .75)), Image.LANCZOS).save(os.path.join(ART, "malign-photo.webp"), quality=84, method=6)
hits = [k for k, (_, ids) in enumerate(title) if (cv2.warpAffine(np.isin(lab, ids).astype("uint8")[:, ::-1].copy(), np.float32([[1, 0, sh], [0, 1, 0]]), (W, H)) & inside).any()]

r1 = lambda a: [round(float(q), 1) for q in a]
data = {"w": W, "h": H, "shift": sh,
        "letters": [[*spots[k], *pieces[k][1], round(float(sk[k]), 1)] for k in range(len(title))],
        "words": [[*spots[k], *pieces[k][1]] for k in range(len(title), len(pieces))],
        "step": round(float(g[1]), 3), "x": r1(P[:, 0]), "y": r1(P[:, 1]), "rot": [round(float(q), 4) for q in rot], "size": r1(size), "photos": photos,
        "clean": [int(x0), int(y0), int(x1 - x0), int(y1 - y0)], "over": hits}
open(os.path.join(HERE, "js", "malign-data.js"), "w").write("window.MALIGN = " + json.dumps(data, separators=(",", ":")) + ";\n")
print("atlas", atlas.shape, os.path.getsize(os.path.join(ART, "malign-atlas.webp")) // 1024, "KB;", [len(r) for r in rows])
