"""The Sarah Crowner monograph, cut out page by page and laid flat.

Every page is found by its own four edges, its curved top and bottom are pulled straight,
the paper is brought to one white, and only a faint fold is left at the spine.

    python3 crowner_spreads.py ESSAY_SCAN PLATES_SCAN COMMAS_PNG COVER_PNG OUT_DIR
"""
import os, sys
import cv2, numpy as np

H, W = 3150, 2470           # one page of the book, the same for every spread
FOLD, REACH = .10, .035     # depth of the fold left at the spine, and how far it reaches into the page
WHITE = 250

def inward(ok, run):
    """Coming in from outside the page, the first row that starts an unbroken run of paper."""
    c = np.cumsum(np.vstack([np.zeros((1, ok.shape[1]), np.int32), ok.astype(np.int32)]), 0)
    return np.argmax(c[run:] - c[:-run] == run, 0)

def smooth(y, x0, x1, k):
    """The edge as a clean curve: median first, so cover threads and specks do not pull it."""
    y = y[x0:x1].astype(np.float32); p = k // 2
    m = np.median(np.lib.stride_tricks.sliding_window_view(np.pad(y, p, "edge"), k), 1)
    X = np.linspace(-1, 1, len(m)); w = np.ones(len(m))
    for _ in range(6):
        c = np.polynomial.chebyshev.chebfit(X, m, 14, w=w); r = np.abs(np.polynomial.chebyshev.chebval(X, c) - m)
        w = 1 / (1 + (r / max(1.0, np.median(r) * 2)) ** 2)
    return np.polynomial.chebyshev.chebval(X, c)

def line(img, x0, x1, pick, rows):
    """A near-vertical edge as x = a*y + b."""
    ys, xs = [], []
    for y in rows:
        s = cv2.GaussianBlur(img[y - 6:y + 7, x0:x1].mean(0, keepdims=True).astype(np.float32), (1, 1), 0)[0]
        x = pick(s)
        if x is not None: ys.append(y); xs.append(x0 + x)
    ys, xs = np.array(ys), np.array(xs, float); keep = np.ones(len(xs), bool)
    for _ in range(5):
        a, b = np.polyfit(ys[keep], xs[keep], 1); r = np.abs(a * ys + b - xs); keep = r <= max(2, np.median(r) * 2.5)
    return a, b, float(np.median(r))

def page(img, side):
    h, w = img.shape[:2]; s = w / 5142; m = w // 2
    f = img.astype(np.float32); low = f.min(2); yel = (f[..., 1] + f[..., 2]) / 2 - f[..., 0]
    rows = range(int(.12 * h), int(.88 * h), max(8, int(20 * s)))
    # the spine: the darkest column near the middle
    g = line(low, int(m - 200 * s), int(m + 200 * s), lambda v: int(np.argmin(v)), rows)
    # the outer edge: the first yellow or dark of the page block, walking out from clear paper
    def outer(v):
        q = np.where(v > 9)[0]
        return None if not len(q) else int(q[-1] if side == "l" else q[0])
    e = line(np.maximum(yel, 235 - low), *((0, int(330 * s)) if side == "l" else (int(w - 330 * s), w)), outer, rows)
    xo = lambda y: e[0] * y + e[1]; xg = lambda y: g[0] * y + g[1]
    ok = low > 165; ok = cv2.morphologyEx(ok.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)) > 0
    a, b = sorted((xo(h / 2), xg(h / 2))); a, b = int(a + 4 * s), int(b - 4 * s)
    k, run = int(61 * s) | 1, int(24 * s)
    top = smooth(inward(ok[:h // 4], run), a, b, k)
    bot = smooth(h - 1 - inward(ok[::-1][:h // 4], run), a, b, k)
    print(f"  {side}: outer {xo(0):.0f}..{xo(h):.0f} (off {e[2]:.1f})  spine {xg(0):.0f}..{xg(h):.0f} (off {g[2]:.1f})  top {top.min():.0f}..{top.max():.0f}  bottom {bot.min():.0f}..{bot.max():.0f}")
    # flat page -> scan
    trim, inner = 7 * s, 9 * s
    u = np.linspace(0, 1, W)[None]; v = np.linspace(0, 1, H)[:, None]
    X = np.zeros((H, W), np.float32); Y = np.zeros((H, W), np.float32); cols = np.arange(a, b)
    X[:] = a + (b - a) * u
    for _ in range(3):
        t = np.interp(X, cols, top) + trim; d = np.interp(X, cols, bot) - trim
        Y = t + (d - t) * v
        l, r = (xo(Y) + trim, xg(Y) - inner) if side == "l" else (xg(Y) + inner, xo(Y) - trim)
        X = l + (r - l) * u
    p = cv2.remap(img, X.astype(np.float32), Y.astype(np.float32), cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    # one white: the paper read off the empty top and bottom margins, column by column
    def paper(q):
        q = cv2.GaussianBlur(np.percentile(q, 70, 0).astype(np.float32)[None], (0, 0), 14)[0]; return q
    A, B = paper(p[int(.006 * H):int(.021 * H)]), paper(p[int(.977 * H):int(.993 * H)])
    p *= WHITE / (A[None] * (1 - v[..., None]) + B[None] * v[..., None])
    return p, (b - a) / (np.median(bot) - np.median(top))

def dust(p):
    """Specks on empty paper: small marks standing alone, far from any type or picture."""
    g = p.min(2); mark = (g < WHITE - 9).astype(np.uint8)
    near = cv2.morphologyEx(mark, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(near); big = np.zeros_like(mark)
    keep = np.where(st[1:, 4] > 420)[0] + 1; big[np.isin(lab, keep)] = 1
    big = cv2.dilate(big, np.ones((91, 91), np.uint8))
    hit = cv2.dilate(((mark > 0) & (big == 0)).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    hit &= cv2.erode((cv2.medianBlur(np.clip(g, 0, 255).astype(np.uint8), 41) > WHITE - 6).astype(np.uint8), np.ones((31, 31), np.uint8)) > 0
    p[hit] = WHITE; return int(hit.sum())

# the two plates, in 3600 px of the finished spread: a pale grey wall that must not be cleaned as paper
PLATES = [(194, 64, 1729, 2128), (1955, 60, 3371, 2127)]

def even(p, keep=()):
    """Bare paper goes to one flat white, and the threads of the binding are wiped along the fold."""
    was = p.copy(); t = np.clip((cv2.GaussianBlur(p.min(2), (0, 0), 1.2) - (WHITE - 9)) / 5, 0, 1)[..., None]
    p = p * (1 - t) + WHITE * t; n = 70
    for box in keep:
        a, b, c, d = (round(v * 2 * W / 3600) for v in box); p[b:d, a:c] = was[b:d, a:c]
    fade = np.clip((n - np.abs(np.arange(-n, n) + .5)) / 25, 0, 1)[None, :, None]
    p[:, W - n:W + n] = p[:, W - n:W + n] * (1 - fade) + WHITE * fade
    return p

def spread(img, black, keep=()):
    (l, al), (r, ar) = page(img, "l"), page(img, "r"); print(f"  page ratio {al:.3f} {ar:.3f}")
    p = np.hstack([l, r]); print("  dust px", dust(p)); p = even(p, keep)
    p = np.clip((p - black) * (WHITE / (WHITE - black)), 0, 255)
    if black:
        p = WHITE * np.clip(p / WHITE, 0, 1.02) ** .87   # the raw scans are a little dull next to the third spread
        y = p @ np.float32([.114, .587, .299]); p = np.clip(y[..., None] + 1.2 * (p - y[..., None]), 0, 255)
    d = np.abs(np.arange(2 * W) + .5 - W) / W           # the fold, soft and even
    p *= (1 - FOLD * np.exp(-(d / REACH) * 2.2))[None, :, None]
    return p.astype(np.float32)

def save(p, out, name, widths):
    h, w = p.shape[:2]
    for x in widths:
        q = cv2.resize(p, (x, round(h * x / w)), interpolation=cv2.INTER_AREA if x < w else cv2.INTER_CUBIC) if x != w else p
        q = np.clip(q + .55 * (q - cv2.GaussianBlur(q, (0, 0), .8)), 0, 255)
        cv2.imwrite(f"{out}/{name}-{x}.webp", q.round().astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 88])
    print(" ", name, widths, round(h * widths[-1] / w))

if __name__ == "__main__":
    essay, plates, commas, cover, out = sys.argv[1:6]; os.makedirs(out, exist_ok=True)
    for src, name, turn, black, widths in (
            (essay, "essay", cv2.ROTATE_90_CLOCKWISE, 22, (600, 1200, 1600, 2400, 3600)),
            (commas, "commas", None, 0, (600, 1200, 1600, 2100)),
            (plates, "plates", cv2.ROTATE_90_COUNTERCLOCKWISE, 22, (600, 1200, 1600, 2400, 3600))):
        i = cv2.imread(src, cv2.IMREAD_UNCHANGED); print(name, i.shape)
        if i.shape[2] == 4: i = (i[..., :3] * (i[..., 3:] / 255.)).astype(np.uint8)
        save(spread(i if turn is None else cv2.rotate(i, turn), black, PLATES if name == "plates" else ()), out, name, widths)
    # the cover: the scan is already square, only the soft outer pixels go
    i = cv2.imread(cover, cv2.IMREAD_UNCHANGED); print("cover", i.shape)
    a = np.where((i[..., 3] > 250).mean(0) > .97)[0]; b = np.where((i[..., 3] > 250).mean(1) > .97)[0]
    c = i[b[0] + 2:b[-1] - 1, a[0] + 2:a[-1] - 1, :3].astype(np.float32)
    save(c, out, "cover", (600, c.shape[1]))
