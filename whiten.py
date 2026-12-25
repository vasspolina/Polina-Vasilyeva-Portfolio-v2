"""Takes the flat gray studio ground out of picture files (run once; keeps shadows). python3 whiten.py"""
import glob, re, numpy as np, cv2
from PIL import Image
def files(b): return [b] if b.endswith(".webp") else [f for f in glob.glob(b + "-*.webp") if re.fullmatch(re.escape(b) + r"-\d+\.webp", f)]
def load(f): return np.asarray(Image.open(f).convert("RGB")).astype(np.float32)
def save(f, a): Image.fromarray(np.clip(a + .5, 0, 255).astype("uint8")).save(f, "WEBP", quality=88, method=5)
def ground(a):
    b = np.concatenate([a[2:5].reshape(-1, 3), a[-5:-2].reshape(-1, 3), a[:, 2:5].reshape(-1, 3), a[:, -5:-2].reshape(-1, 3)]); return np.median(b, 0)
A = "assets/"
WHITE = ["alexander-wang/drop05", "alexander-wang/nightswim-rack"] + ["verizon/" + x for x in ("drop08", "drop47", "drop48", "p25")] + ["verizon/guide/%s.webp" % x for x in ("app5", "bag", "cust1", "cust4", "hardware", "ratio4", "ratio5", "recap1", "recap2", "recap3", "thin2", "thin3", "tray", "truck")]
for b in WHITE:
    for f in files(A + b): a = load(f); save(f, a * (255 / (ground(a) - 2)))
def flat(a, tol=5):
    g = ground(a); m = (np.abs(a - g).max(2) < tol).astype("uint8"); n, l = cv2.connectedComponents(m)
    e = set(np.unique(np.concatenate([l[0], l[-1], l[:, 0], l[:, -1]]))) - {0}; return np.isin(l, list(e)), g
for b in ("verizon/drop07",):   # white screens: the ground goes to Verizon black
    for f in files(A + b):
        a = load(f); m, g = flat(a); ring = cv2.dilate(m.astype("uint8"), np.ones((5, 5))).astype(bool) & ~m
        al = np.clip((a - g).mean(2) / (255 - g.mean()), 0, 1)[..., None]; dark = (a.min(2) < g.min() - 3)[..., None]
        o = a.copy(); o[m] = 0; r = np.where(dark, a, al * 255); o[ring] = r[ring]; save(f, o)
for b in ("verizon/guide/dotcom.webp", "verizon/guide/ratio1.webp", "verizon/guide/ratio2.webp"):   # screenshots: cropped to the page
    for f in files(A + b):
        a = load(f); m, g = flat(a); ys = np.where(m.mean(1) < .5)[0]; xs = np.where(m.mean(0) < .5)[0]
        print(f, a.shape, ys[0], ys[-1], xs[0], xs[-1]); save(f, a[ys[0]+2:ys[-1]-1, xs[0]+2:xs[-1]-1])
f = A + "verizon/guide/ratio3.webp"; a = load(f); h, w = a.shape[:2]; m, g = flat(a, 16)   # four phones, cut with rounded masks
fg = cv2.morphologyEx((~m).astype("uint8"), cv2.MORPH_OPEN, np.ones((9, 9))); n, l, st, _ = cv2.connectedComponentsWithStats(fg)
S, M = 4, np.zeros((h * 4, w * 4), "uint8")
for x, y, bw, bh, ar in st[1:]:
    if ar < 4000: continue
    r = int(bw * .1); x0, y0, x1, y1 = [int(v * S) for v in (x + 1.2, y + 1.2, x + bw - 1.2, y + bh - 1.2)]; r *= S; print(x, y, bw, bh)
    cv2.rectangle(M, (x0 + r, y0), (x1 - r, y1), 255, -1); cv2.rectangle(M, (x0, y0 + r), (x1, y1 - r), 255, -1)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)): cv2.circle(M, (cx, cy), r, 255, -1)
save(f, a * (cv2.resize(M, (w, h), interpolation=cv2.INTER_AREA)[..., None] / 255.))
