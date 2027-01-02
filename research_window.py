"""The Open Studios poster in the windows of Green Hall, 1156 Chapel Street, the Yale School of Art.

    python3 research_window.py <front.jpg> <terrace.jpg>     writes assets/research/window-front.webp, window-terrace.webp, poster-tall.svg
Photographs: the front from Architect Magazine (Deborah Berke Partners), the terrace from the school's history page (TenBerke).
"""
import json, os, sys
import cv2, fitz, numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "assets/research/")
G = json.load(open(os.path.join(HERE, "research_font.json")))

def telegraf(t, x, y, size):
    from fontTools.ttLib import TTFont
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen
    f = TTFont(os.path.join(HERE, "fonts/PPTelegraf-Medium.woff2")); gs, cm, k = f.getGlyphSet(), f.getBestCmap(), size / f["head"].unitsPerEm; p = SVGPathPen(gs, lambda v: f"{v:.1f}")
    for c in t: g = gs[cm[ord(c)]]; g.draw(TransformPen(p, (k, 0, 0, -k, x, y))); x += g.width * k
    return p.getCommands()

def row(line, x, base, w, gap=6, h=1e9):
    """One line of letters, as wide as w or as tall as h, whichever comes first."""
    n = sum(G[c]["w"] for c in line) + gap * (len(line) - 1); k = min(w / n, h / 960); o = ""
    for c in line: o += f'<path transform="translate({x:.1f} {base:.1f}) scale({k:.4f})" d="{G[c]["d"]}"/>'; x += (G[c]["w"] + gap) * k
    return o
def sheet(W, H, o): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><path fill="#fff" d="M0 0H{W}V{H}H0z"/>{o}</svg>'
OPEN, STUDIOS, YEAR = list("OPEN"), list("STUDI") + ["O.end", "S.end"], list("2016")

def tall():
    """The portrait poster: every line as wide as the sheet."""
    M, w = 34, 632; o = row(OPEN, M, 246, w) + row(STUDIOS, M, 520, w, -50) + row(YEAR, M, 800, w)
    return sheet(700, 1000, o + f'<path d="{telegraf("Yale School of Art", M, 964, 21)}{telegraf("April 2nd – 3rd", 306, 964, 21)}{telegraf("12 to 6 pm", 558, 964, 21)}"/>')
def panes():
    """The same words for the front windows, one to a pane."""
    t = lambda x, y, s, l: "".join(f'<path d="{telegraf(v, x, y + i * s * 1.15, s)}"/>' for i, v in enumerate(l))
    return [sheet(1060, 560, row(OPEN, 50, 440, 960, 6)), sheet(1230, 590, row(STUDIOS, 40, 450, 1150, -50)),
            sheet(1060, 510, row(YEAR, 50, 365, 960, 6, 400)), sheet(1230, 600, t(46, 190, 92, ["Yale School of Art", "April 2nd – 3rd", "12 to 6 pm"]))]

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

if __name__ == "__main__":
    open(OUT + "poster-tall.svg", "w").write(tall())
    for n, f, p in (("window-front", front, sys.argv[1]), ("window-terrace", terrace, sys.argv[2])):
        Image.fromarray(np.clip(f(p), 0, 255).astype("uint8")).save(OUT + n + ".webp", quality=86, method=6)
