"""The Open Studios poster in the windows of Green Hall, 1156 Chapel Street, the Yale School of Art.

The lettering is the painted one of the 2016 sheet, drips and all, and the small words run down with the paint (research_poster.py).

    python3 research_window.py <front.jpg> <terrace.jpg>     writes assets/research/window-front.webp, window-terrace.webp, poster-tall.svg
    python3 research_window.py again                         new sheets in the same panes of the two pictures, without the photographs
Photographs: the front from Architect Magazine (Deborah Berke Partners), the terrace from the school's history page (TenBerke).
"""
import json, os, sys
import cv2, fitz, numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "assets/research/")

A = json.loads(open(os.path.join(HERE, "js/research-lettering.js")).read()[len("window.LETTERING="):-2])
OPEN, STUDIOS, YEAR = list("OPEN"), list("STUDI") + ["O.end", "S.end"], list("2016"); BOX = {}

def word(keys, x, y, w, foot):
    """A word of the sheet as it was painted, as wide as w, its top at y; the paint runs on to the foot of the paper."""
    from research_guide import bounds
    ids = [i for i, s in enumerate(A["s"]) if s["l"] in keys]; b = [bounds(A["s"][i]["o"]) for i in ids]; x0, y0, x1 = min(v[0] for v in b), min(v[1] for v in b), max(v[2] for v in b); k = w / (x1 - x0); o = "".join(A["s"][i]["o"] for i in ids)
    o = f'<path transform="translate({x - x0 * k:.1f} {y - y0 * k:.1f}) scale({k:.4f})" d="{o}"/>'; runs = []
    for r in A["r"]:
        if r["p"] not in ids: continue
        bx, by, bw, bh = r["b"]; top = y + (by - y0) * k; px = x + (bx - x0) * k; s = 1; long = r["h"] > 90
        if long: s = max(1, (foot - top) * (.62 + .38 * ((bx * 7919) % 100) / 100) / (bh * k)); runs.append((px + bw * k / 2, top, top + bh * k * s))
        o += f'<path transform="translate({x - x0 * k:.1f} {top - by * k * s:.1f}) scale({k:.4f} {k * s:.4f})" d="{r["d"]}"/>'
    return o, runs
def falls(words, size):
    """Small words running down, letter under letter: [(x, y of the first, the word)]."""
    o = ""
    for x, y, w in words:
        for i, c in enumerate(w):
            g = next((t for t in A["t"] if t["c"] == c), None); d = g["d"] if g else ""; k = size / 27 * g["m"][0] / 1.4792 if g else 0
            from research_guide import bounds
            b = bounds(d); o += f'<path transform="translate({x - k * (b[0] + b[2]) / 2:.2f} {y + i * size * 1.04:.1f}) scale({k:.4f} {-abs(k) if g["m"][1] < 0 else abs(k):.4f})" d="{d}"/>'
    return o
WORDS = ["Yale", "School", "of", "art", "April", "2nd", "and", "3rd"]
def sheet(W, H, o): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><path fill="#fff" d="M0 0H{W}V{H}H0z"/>{o}</svg>'

def tall():
    """The portrait poster: the three words one under the other, all of it running down."""
    a, ra = word(OPEN, 34, 34, 632, 560); b, rb = word(STUDIOS, 34, 300, 632, 800); c, rc = word(YEAR, 34, 560, 632, 985)
    xs = sorted(r[0] for r in rc + rb if r[2] > 800); return sheet(700, 1000, a + b + c + falls([(84, 800, "Yale"), (146, 838, "School"), (214, 880, "of"), (284, 822, "art"), (420, 800, "April"), (506, 838, "2nd"), (598, 812, "and"), (652, 850, "3rd")], 26))
def panes():
    """The same words for the front windows, one to a pane."""
    return [sheet(1060, 560, word(OPEN, 50, 60, 960, 560)[0]), sheet(1230, 590, word(STUDIOS, 50, 50, 1130, 590)[0]), sheet(1060, 510, word(YEAR, 120, 40, 820, 510)[0]),
            sheet(1230, 600, falls(list(zip((110, 250, 390, 500, 660, 800, 940, 1090), (110, 70, 190, 130, 90, 170, 110, 200), WORDS)), 68))]

def raster(svg, k): p = fitz.open(stream=svg.encode(), filetype="svg")[0].get_pixmap(matrix=fitz.Matrix(k, k)); return np.frombuffer(p.samples, "uint8").reshape(p.height, p.width, -1)[:, :, :1].astype("float32") / 255

def hang(photo, art, quad, paper, ink, glass, mask=None, soft=.8, shade=None):
    """art: 0 ink, 1 paper. quad: its corners in the photo. glass: how much of the street still shows on the pane in front of it."""
    H, W = photo.shape[:2]; h, w = art.shape[:2]; q = np.float32(quad)
    M = cv2.getPerspectiveTransform(np.float32([(0, 0), (w, 0), (w, h), (0, h)]), q * 2)
    d = lambda im: cv2.resize(cv2.warpPerspective(im, M, (W * 2, H * 2), flags=cv2.INTER_AREA), (W, H), interpolation=cv2.INTER_AREA)
    a = cv2.GaussianBlur(d(art), (0, 0), soft)[..., None]; c = cv2.GaussianBlur(d(np.ones_like(art)), (0, 0), .7)[..., None]
    a = np.where(c > .02, a / np.maximum(c, .02), 0); col = np.float32(ink) + (np.float32(paper) - np.float32(ink)) * a
    if shade is not None: col = col * shade
    sh = cv2.GaussianBlur(c[..., 0], (0, 0), 9)[..., None] * .35                       # it stands a little off the wall behind it
    base = photo * (1 - sh * (1 - c)); col = 255 - (255 - col) * (255 - glass * photo) / 255
    m = c if mask is None else c * mask[..., None]
    return np.where(m > 0, base * (1 - m) + col * m, photo * (1 - m) + (base * m if mask is None else 0)) if mask is not None else base * (1 - c) + col * c

def front(path):
    X, Y = 1900, 1600; im = np.asarray(Image.open(path).convert("RGB")).astype("float32"); q = im[Y:Y + 850, X:X + 1450].copy()
    line = lambda p: np.interp(np.arange(1450), *zip(*p)); yy = np.mgrid[0:850, 0:1450][0]; m = np.zeros((850, 1450), "float32")
    m[:, 485:750] = 1; m[:, 799:1106] = 1                                             # two bays; the mullion stays in front
    for a, b in (((485, 319), (750, 309)), ((799, 293), (1106, 272))):                 # and the transoms
        t = line([a, b]); m[(np.abs(yy - t) < 5.5)] *= np.where((np.arange(1450)[None].repeat(850, 0)[np.abs(yy - t) < 5.5] >= a[0] - 1) & (np.arange(1450)[None].repeat(850, 0)[np.abs(yy - t) < 5.5] <= b[0] + 1), 0, 1)
    rail = line([(105, 455), (1060, 412)]); m[np.abs(yy - rail) < 3] = 0; panel = line([(204, 461), (1040, 431)]); m[yy > panel - 1] = 0
    for x in (503, 677, 865): m[:, x - 2:x + 3] *= (yy[:, x - 2:x + 3] < rail[x])
    top = line([(485, 171), (750, 147), (799, 139), (1106, 110)]); m[yy < top + 4] = 0
    m[408:, 1054:] = 0                                                                # the corner post of the railing
    m = cv2.GaussianBlur(m, (0, 0), .8)
    gone = np.zeros((850, 1450), "uint8"); gone[278:437, 425:440] = gone[444:458, 425:440] = 1                     # the edge of the 2001 banner in the next bay
    q = cv2.inpaint(q.astype("uint8"), gone, 5, cv2.INPAINT_TELEA).astype("float32")
    yg, xg = np.mgrid[0:850, 0:1450].astype("float32"); glow = .93 + .1 * np.exp(-((xg - 620) / 190) ** 2 - ((yg - 170) / 150) ** 2) + .1 * np.exp(-((xg - 960) / 190) ** 2 - ((yg - 140) / 150) ** 2)
    up, mid, low = (lambda x: np.interp(x, [485, 1106], [171, 110])), (lambda x: np.interp(x, [485, 750, 799, 1106], [319, 309, 293, 272])), (lambda x: np.interp(x, [485, 1106], [452, 428]))
    for art, (x0, x1), (t, b) in zip(panes(), ((485, 750), (799, 1106)) * 2, ((up, mid), (up, mid), (mid, low), (mid, low))):
        m1 = m.copy(); m1[:, :x0 - 3] = 0; m1[:, x1 + 3:] = 0; c = mid(np.arange(1450))[None]; m1 *= (yg < c) if t is up else (yg >= c)
        q = hang(q, raster(art, 1), [(x0, t(x0)), (x1, t(x1)), (x1, b(x1)), (x0, b(x0))], (250, 238, 214), (30, 24, 26), .08, m1, .6, glow[..., None])
    im[Y:Y + 850, X:X + 1450] = q; return im[1180:2480, 1420:3600]

def terrace(path):
    im = np.asarray(Image.open(path).convert("RGB")).astype("float32"); t = raster(tall(), 2)
    def pane(c, u0, u1, v0, v1):
        M = cv2.getPerspectiveTransform(np.float32([(0, 0), (1, 0), (1, 1), (0, 1)]), np.float32([(x + 900, y + 300) for x, y in c])); return cv2.perspectiveTransform(np.float32([[(u0, v0), (u1, v0), (u1, v1), (u0, v1)]]), M)[0]
    a = pane([(512, 1062), (900, 930), (900, 1945), (512, 1800)], .2, .93, .07, .9); b = pane([(215, 1160), (432, 1095), (432, 1755), (215, 1660)], .2, .9, .07, .9)
    im = hang(im, t, b, (250, 232, 196), (34, 27, 24), .1, soft=.8); im = hang(im, t, a, (236, 224, 214), (30, 26, 30), .2, soft=1)
    return im[360:2332]

def relay(im, art, quad, ink, keep=None):
    """A new sheet over an old one: the old ink is lifted, the light on the paper and the glass stay."""
    H, W = im.shape[:2]; h, w = art.shape[:2]; M = cv2.getPerspectiveTransform(np.float32([(0, 0), (w, 0), (w, h), (0, h)]), np.float32(quad) * 2); d = lambda a: cv2.resize(cv2.warpPerspective(a, M, (W * 2, H * 2), flags=cv2.INTER_AREA), (W, H), interpolation=cv2.INTER_AREA)
    c = d(np.ones_like(art)); a = np.where(c > .02, cv2.GaussianBlur(d(art), (0, 0), .7) / np.maximum(c, .02), 1); q = np.zeros((H, W), "uint8"); cv2.fillPoly(q, [np.int32(quad)], 1); core = cv2.erode(q, np.ones((5, 5), "uint8"))
    if keep is not None: core &= (keep > .97).astype("uint8")
    y = im.mean(2); g = lambda v: cv2.GaussianBlur(v, (0, 0), 14); lit = np.percentile(y[core > 0], 70); ok = core * (y > lit * .80); ok = cv2.erode(ok.astype("uint8"), np.ones((3, 3), "uint8")).astype("float32"); paper = np.stack([g(im[..., i] * ok) / np.maximum(g(ok), 1e-3) for i in range(3)], 2)
    old = cv2.dilate((core * (y < lit * .92)).astype("uint8"), np.ones((5, 5), "uint8")) & core; old = cv2.GaussianBlur(old.astype("float32"), (0, 0), .8)[..., None] * core[..., None]; n = im * (1 - old) + paper * old
    return n * (1 - (1 - a) * core)[..., None] + np.float32(ink) * ((1 - a) * core)[..., None]

def again():
    rd = lambda n: np.asarray(Image.open(OUT + n + ".webp").convert("RGB")).astype("float32")
    f = rd("window-front"); ox, oy = 1900 - 1420, 1600 - 1180
    up, mid, low = (lambda x: np.interp(x, [485, 1106], [171, 110])), (lambda x: np.interp(x, [485, 750, 799, 1106], [319, 309, 293, 272])), (lambda x: np.interp(x, [485, 1106], [452, 428])); rail = lambda x: np.interp(x, [105, 1060], [455, 412])
    yy, xx = np.mgrid[0:f.shape[0], 0:f.shape[1]]; X, Y = xx - ox, yy - oy; keep = ((Y < rail(X) - 5) & ~((Y > 406) & (X > 1052))).astype("float32")
    for art, (x0, x1), (t, b) in zip(panes(), ((485, 750), (799, 1106)) * 2, ((up, mid), (up, mid), (mid, low), (mid, low))):
        e = 5 if t is up else 7; b1 = (lambda x: b(x) - 6) if b is mid else (lambda x: rail(x) - 2); f = relay(f, raster(art, 1), [(x0 + ox, t(x0) + oy + e), (x1 + ox, t(x1) + oy + e), (x1 + ox, (b(x1) - 6 if b is mid else b(x1)) + oy), (x0 + ox, (b(x0) - 6 if b is mid else b(x0)) + oy)], (30, 24, 26), keep)
    r = rd("window-terrace"); t = raster(tall(), 2)
    def pane(c, u0, u1, v0, v1): M = cv2.getPerspectiveTransform(np.float32([(0, 0), (1, 0), (1, 1), (0, 1)]), np.float32([(x + 900, y + 300 - 360) for x, y in c])); return cv2.perspectiveTransform(np.float32([[(u0, v0), (u1, v0), (u1, v1), (u0, v1)]]), M)[0]
    r = relay(r, t, pane([(215, 1160), (432, 1095), (432, 1755), (215, 1660)], .2, .9, .07, .9), (40, 33, 30)); r = relay(r, t, pane([(512, 1062), (900, 930), (900, 1945), (512, 1800)], .2, .93, .07, .9), (38, 33, 36)); return (("window-front", f), ("window-terrace", r))

if __name__ == "__main__":
    if sys.argv[1] == "again":
        open(OUT + "poster-tall.svg", "w").write(tall())
        for n, im in again(): Image.fromarray(np.clip(im, 0, 255).astype("uint8")).save((sys.argv[2] + "/" if len(sys.argv) > 2 else OUT) + n + ".webp", quality=92, method=6)
        sys.exit()
    open(OUT + "poster-tall.svg", "w").write(tall())
    for n, f, p in (("window-front", front, sys.argv[1]), ("window-terrace", terrace, sys.argv[2])):
        Image.fromarray(np.clip(f(p), 0, 255).astype("uint8")).save(OUT + n + ".webp", quality=86, method=6)
