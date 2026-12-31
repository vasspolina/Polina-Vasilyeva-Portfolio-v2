"""See you later (До скорой встречи!), Sasha Sedelnikov's photobook, 2015: the pages of the real copy, cut out of
Polina's own flatbed scans (400 dpi, July 2017) and laid flat for js/sedelnikov-book.js.

No PDF of the book was found, so this is what was scanned: the cover and the spreads in ORDER. Every page is pulled
square from its four corners. Only blank paper is mended: slivers of neighbouring pages, dust, and the foot of two
pages that ran off the scanner. The photographs are left as printed, the shading in the gutter is the scan's own.
The running order follows how much of the page block lies on either side in each scan.
The scans stay outside the repo; run again only to recut:  python3 sedelnikov_scans.py"""
import json, os
import cv2, numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
D = os.path.expanduser("~/Documents/")
S, U = D + "sedelnikov/", D + "Desktop items/untitled folder 3/"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "sasha-sedelnikov", "book")
W, H, M = 1100, 1800, 54   # a page of 120 x 197 mm, and the band searched for its edges

# Held back: four scanned spreads with nude photographs (scans 12, 17, 18 and 28).
# scan: file, turn, crop in px of the turned scan, corners in thousandths of the crop's long side
# left page: fore edge top, gutter top, fore edge foot, gutter foot; right page: gutter top, fore edge top, gutter foot, fore edge foot
SCANS = {
    "26": (S + "0050__Scan 26 2.tiff", -90, (1629, 1366, 5952, 4738), ((26, 46), (476, 40), (39, 760), (488, 737)), ((478, 40), (917, 25), (489, 737), (934, 740))),
    "24": (S + "0089__Scan 24.tiff", -90, (1422, 1214, 5864, 4754), ((89, 10), (521, 57), (14, 700), (449, 735)), ((522, 56), (949, 95), (451, 736), (882, 788))),
    "09": (S + "0024__Scan 9 2.tiff", -90, (2103, 1496, 6472, 4579), ((94, 6), (504, 38), (34, 671), (448, 704)), ((513, 38), (950, 77), (460, 750), (894, 788))),
    "08": (S + "0027__Scan 8 2.tiff", -90, (1844, 1270, 6294, 4579), ((99, 17), (530, 60), (28, 707), (462, 745)), ((533, 59), (965, 104), (464, 746), (898, 791))),
    "25": (S + "0047__Scan 25 2.tiff", -90, (1877, 1358, 6152, 4738), ((42, 33), (493, 44), (29, 756), (483, 751)), ((494, 44), (943, 48), (485, 751), (932, 770))),
    "16": (S + "0014__Scan 16 2.tiff", 90, (263, 687, 4554, 4066), ((37, 48), (483, 44), (48, 766), (498, 745)), ((484, 41), (926, 22), (499, 747), (948, 742))),
    "21": (S + "0149__Scan 21.tiff", -90, (890, 475, 3060, 2241), ((18, 84), (466, 61), (67, 795), (515, 754)), ((467, 61), (907, 15), (516, 754), (957, 727))),
    "27": (U + "Scan 27.tiff", -90, (791, 679, 2916, 2369), ((58, 27), (512, 43), (35, 750), (491, 757)), ((513, 43), (965, 50), (492, 757), (947, 777))),
    "23": (S + "0013__Scan 23.tiff", -90, (2053, 1118, 6336, 4562), ((69, 20), (520, 55), (17, 739), (475, 762)), ((521, 55), (973, 76), (476, 762), (926, 795))),
    "birch": (os.path.expanduser("~/portfolio-site/incoming/Sedelnikov /Screenshot 2023-05-17 at 2.19.57 PM.png"), 0, None,
              ((55, 32), (509, 34), (55, 756), (508, 747)), ((511, 34), (964, 32), (510, 747), (964, 755))),
    "22": (S + "0032__Scan 22 2.tiff", -90, (1685, 966, 5936, 4370), ((75, 22), (526, 48), (37, 745), (495, 758)), ((527, 49), (981, 58), (496, 758), (951, 785))),
    "15": (S + "0035__Scan 15 2.tiff", -90, (2061, 1038, 6280, 4498), ((46, 39), (512, 38), (47, 771), (512, 762)), ((513, 38), (974, 35), (513, 762), (973, 767))),
    "20": (S + "0017__Scan 20 2.tiff", -90, (1813, 1054, 6088, 4402), ((80, 25), (528, 42), (53, 746), (504, 747)), ((530, 43), (977, 47), (508, 745), (956, 769))),
    "06": (S + "0044__Scan 6 2.tiff", -90, (1917, 986, 6221, 4481), ((47, 71), (494, 46), (82, 788), (530, 749)), ((496, 46), (944, 18), (531, 748), (981, 736))),
}
ORDER = list(SCANS)
COVER = (S + "0086__Scan 3 2.tiff", 0, (591, 194, 2812, 3476), ((10, 28), (584, 13), (31, 961), (613, 956)))
# printed to the edge, so there is no paper margin to mend
BLEED = {"24L", "09L", "08L", "16R", "23R", "birchL", "20R"}
FOOT = {"09R": 232, "08R": 176}          # px of blank paper lost off the scanner bed
# the fore edge of the closed page block, as it lies beside the spread
EDGES = {"edge-right": ("26", ((918, 26), (970, 32), (935, 740), (970, 738))), "edge-left": ("20", ((40, 36), (80, 26), (28, 744), (53, 745)))}

def scan(f, turn, box):
    im = Image.open(f).convert("RGBA")
    ground = Image.new("RGBA", im.size, (0, 0, 0, 255)); ground.alpha_composite(im)
    im = ground.convert("RGB")
    if turn: im = im.rotate(turn, expand=True)
    if box: im = im.crop(box)
    return cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)

def edge(gray, foot):
    """How far the page's head or foot bows from the straight line between its corners."""
    band = gray[-2 * M:] if foot else gray[:2 * M]
    g = np.abs(cv2.Sobel(cv2.GaussianBlur(band, (5, 5), 0), cv2.CV_32F, 0, 1, ksize=3))[:, M:-M]
    g = np.minimum(g / (np.percentile(g, 99) + 1), 1)
    y = np.arange(2 * M) - M
    g = g * np.exp(-(y[:, None] / 14.0) ** 2); g[np.abs(y) > 26] = 0
    x = np.linspace(-1, 1, g.shape[1]); at = y[g.argmax(0)].astype(float); w = g.max(0) + 1e-3
    c = np.polyfit(x, at, 4, w=w)
    for _ in range(8):                      # let go of slivers of other pages
        r = np.abs(np.polyval(c, x) - at); c = np.polyfit(x, at, 4, w=w / (1 + (r / 2.5) ** 2))
    return np.clip(np.polyval(c, x), -16, 26)

def flat(im, corners, name):
    k = max(im.shape) / 1000
    T = cv2.getPerspectiveTransform(np.float32(corners) * k, np.float32([[M, M], [M + W, M], [M, M + H], [M + W, M + H]]))
    big = cv2.warpPerspective(im, T, (W + 2 * M, H + 2 * M), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    gray = cv2.cvtColor(big, cv2.COLOR_BGR2GRAY)
    head = edge(gray, False)
    foot = np.zeros(W) if name in FOOT or name == "09L" else edge(gray, True)
    xs = np.linspace(4, W - 5, W)
    head, foot = np.interp(xs, np.arange(W), head) + 5, np.interp(xs, np.arange(W), foot) - 5
    v = np.linspace(0, 1, H)[:, None]
    return cv2.remap(big, np.tile((xs + M).astype(np.float32), (H, 1)), (M + head + (H + foot - head) * v).astype(np.float32),
                     cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)

def mend(p, name):
    """Blank paper only: the outer rim, dust in the margins, and the lost foot of two pages."""
    p = p.astype(np.float32); left = name.endswith("L"); rim = 34
    soft = lambda row: cv2.blur(row, (61, 1), borderType=cv2.BORDER_REPLICATE)
    if name in FOOT:                        # the page's own head margin, turned over, matched in tone
        n = FOOT[name] + 24; take = p[rim:rim + n][::-1].copy() if n + rim < 250 else np.resize(p[rim:rim + 200][::-1], (n, W, 3))
        want = soft(p[H - n - 14:H - n - 2].mean(0, keepdims=True)); take *= want / soft(take.mean(0, keepdims=True))
        a = np.clip(np.arange(n) / 14, 0, 1)[:, None, None]; p[H - n:] = p[H - n:] * (1 - a) + take * a
    a = np.clip((np.arange(rim) - (rim - 8)) / 8, 0, 1)[:, None, None]
    p[:rim] = p[:rim] * a + p[rim:2 * rim][::-1] * (1 - a)
    p[-rim:] = p[-rim:] * a[::-1] + p[-2 * rim:-rim][::-1] * (1 - a[::-1])
    b = a.transpose(1, 0, 2)
    if left: p[:, :rim] = p[:, :rim] * b + p[:, rim:2 * rim][:, ::-1] * (1 - b)
    else: p[:, -rim:] = p[:, -rim:] * b[:, ::-1] + p[:, -2 * rim:-rim][:, ::-1] * (1 - b[:, ::-1])
    p = np.clip(p, 0, 255).astype(np.uint8)
    g = cv2.cvtColor(p, cv2.COLOR_BGR2GRAY); dust = ((cv2.medianBlur(g, 41).astype(int) - g) > 16).astype(np.uint8)
    margin = np.zeros_like(dust); margin[:235] = 1; margin[-235:] = 1
    if left: margin[:, :255] = 1
    else: margin[:, -255:] = 1
    n, lab, st, _ = cv2.connectedComponentsWithStats(dust * margin)
    keep = np.isin(lab, [i for i in range(1, n) if st[i, 4] < 260 and max(st[i, 2], st[i, 3]) < 30]).astype(np.uint8)
    return cv2.inpaint(p, cv2.dilate(keep, np.ones((5, 5), np.uint8)), 4, cv2.INPAINT_TELEA)

def save(p, stem, widths=(550, 1100)):
    im = Image.fromarray(cv2.cvtColor(p, cv2.COLOR_BGR2RGB))
    for w in widths: im.resize((w, round(im.height * w / im.width)), Image.LANCZOS).save(f"{OUT}/{stem}-{w}.webp", quality=84, method=6)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    save(flat(scan(*COVER[:3]), COVER[3], "cover"), "cover")
    for i, n in enumerate(ORDER, 1):
        f, turn, box, l, r = SCANS[n]; im = scan(f, turn, box)
        for side, c in (("L", l), ("R", r)):
            p = flat(im, c, n + side)
            save(p if n + side in BLEED else mend(p, n + side), f"{i:02d}-{'left' if side == 'L' else 'right'}")
        for e, (of, c) in EDGES.items():
            if of == n:
                k = max(im.shape) / 1000
                T = cv2.getPerspectiveTransform(np.float32(c) * k, np.float32([[0, 0], [60, 0], [0, 1200], [60, 1200]]))
                save(cv2.warpPerspective(im, T, (60, 1200), flags=cv2.INTER_AREA)[14:-14], e, (60,))
        print(i, n)
