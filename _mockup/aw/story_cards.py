"""The three story cards, written again by hand (js/aw-cards.js).

For each card two pictures beside the original: a plate without its title (the foam white again, the glass fogged over,
the paint whole) and a map that says when each part of the title comes back, in writing order, dark first.
Run from the site folder: python3 _mockup/aw/story_cards.py
"""
import cv2, numpy as np
A = "assets/alexander-wang/"

def order(lines, H, W, ang, cuts):
    """Writing order for slanted lines: which line a point is on (cuts across the slant), then how far along it."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); c, s = np.cos(np.radians(ang)), np.sin(np.radians(ang))
    u, v = xx * c + yy * s, -xx * s + yy * c; band = np.digitize(v, cuts); t = np.zeros((H, W), np.float32)
    for k in range(lines):
        on = band == k; a, b = np.percentile(u[on & MASK], [1, 99]) if (on & MASK).any() else (0, 1)
        t[on] = (k + np.clip((u[on] - a) / (b - a), 0, 1)) / lines
    return t

def save(n, plate, t, mask):
    H, W = plate.shape[:2]; k = 1200 / W
    cv2.imwrite(f"{A}{n}-plate.webp", cv2.resize(plate, (1200, round(H * k)), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_WEBP_QUALITY, 86])
    cv2.imwrite(f"{A}{n}-order.png", cv2.resize(np.clip(t * 255, 0, 255).astype(np.uint8), (600, round(H * k / 2)), interpolation=cv2.INTER_AREA))
    print(n, plate.shape, f"title {mask.mean():.1%}")

# Velour Couture: pink drawn in foam. Without it the foam is white: green and blue rise to the red.
b = cv2.imread(A + "drop12-1349.webp"); H, W = b.shape[:2]; f = b.astype(np.float32)
sat = cv2.cvtColor(b, cv2.COLOR_BGR2HSV)[..., 1]; yy = np.mgrid[0:H, 0:W][0]
MASK = (sat > 26) & (yy > 300)
soft = cv2.GaussianBlur(MASK.astype(np.float32), (0, 0), 2.5)[..., None]; white = np.minimum(f[..., 2:3] * [.985, .985, 1], 255)
save("drop12", np.clip(f * (1 - soft) + white * soft, 0, 255).astype(np.uint8), order(3, H, W, -26, [1138, 1450]), MASK)

# Night swim: written with a finger on a fogged window. Fogged over: the fog around the letters, with the glass's own grain.
b = cv2.imread(A + "drop13-1440.webp"); H, W = b.shape[:2]; f = b.astype(np.float32); g = cv2.cvtColor(b, cv2.COLOR_BGR2GRAY).astype(np.float32)
e = cv2.GaussianBlur(np.abs(g - cv2.GaussianBlur(g, (0, 0), 2)), (0, 0), 7)                       # how grainy: fog is, wiped glass is not
dark = cv2.GaussianBlur(g, (0, 0), 5) - cv2.GaussianBlur(g, (0, 0), 70)
yy, xx = np.mgrid[0:H, 0:W]; inside = ((xx > 110) & (xx < 1290) & (yy > 215) & (yy < 1700 - .222 * xx - 28)).astype(np.uint8)
m = (((e < 3.6) | ((dark < -16) & (e < 6.5))) & (inside > 0)).astype(np.uint8)
m = cv2.dilate(cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8)), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (55, 55)))
m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41))) & inside
soft = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 10)[..., None]; clear = (1 - cv2.dilate(m, np.ones((15, 15), np.uint8))).astype(np.float32)
fill = cv2.GaussianBlur(f * clear[..., None], (0, 0), 60) / (cv2.GaussianBlur(clear, (0, 0), 60)[..., None] + 1e-4)
I, E, ps, best = cv2.integral(clear.astype(np.float64)), cv2.integral(e.astype(np.float64)), 150, None
box = lambda S, x, y: S[y + ps, x + ps] - S[y, x + ps] - S[y + ps, x] + S[y, x]; want = np.median(e[(clear > 0) & (inside > 0)])
for y in range(230, 1450, 10):                                                                     # a patch of plain fog as grainy as the rest
    for x in range(110, 1290 - ps, 10):
        if box(I, x, y) >= ps * ps * .999 and (best is None or abs(box(E, x, y) / ps / ps - want) < best[0]): best = (abs(box(E, x, y) / ps / ps - want), x, y)
p = f[best[2]:best[2] + ps, best[1]:best[1] + ps]; p = p - cv2.GaussianBlur(p, (0, 0), 5)
tile = np.vstack([np.hstack([p, p[:, ::-1]]), np.hstack([p[::-1], p[::-1, ::-1]])]); side = max(H, W) // 300 + 2; rep = np.tile(tile, (side, side, 1))
grain = (rep[:H, :W] + np.transpose(rep, (1, 0, 2))[53:53 + H, 71:71 + W][:, ::-1]) / 1.414      # two layers, so the tiles do not show
MASK = m > 0; u = (xx * .53 + yy * .85).astype(np.float32); a, z = np.percentile(u[MASK], [1, 99])
save("drop13", np.clip(f * (1 - soft) + (fill + grain) * soft, 0, 255).astype(np.uint8), np.clip((u - a) / (z - a), 0, 1), MASK)

# Basement Prep: scratched into paint. Whole again: the scratches filled from the paint beside them. Each letter comes back whole, in its line.
b = cv2.imread(A + "drop14-1440.webp"); H, W = b.shape[:2]
d = b[..., 1].astype(int) - cv2.medianBlur(b, 31)[..., 1].astype(int); yy, xx = np.mgrid[0:H, 0:W]
m = ((np.abs(d) > 9) & (yy > 560 - .2 * xx)).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)); MASK = cv2.dilate(m, np.ones((9, 9), np.uint8)) > 0
plate = cv2.inpaint(b, MASK.astype(np.uint8) * 255, 12, cv2.INPAINT_TELEA)
n, lab, st, cen = cv2.connectedComponentsWithStats(cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17))))
c, s = np.cos(np.radians(-23.4)), np.sin(np.radians(-23.4)); U, V = cen[:, 0] * c + cen[:, 1] * s, -cen[:, 0] * s + cen[:, 1] * c
line = np.argmin(np.abs(V[:, None] - np.array([1012, 1393, 1708])[None]), 1); T = np.zeros(n, np.float32)
for k in range(3):
    ix = [i for i in range(1, n) if line[i] == k and st[i, 4] > 400]; ix.sort(key=lambda i: U[i])
    for j, i in enumerate(ix): T[i] = (k + j / max(1, len(ix))) / 3
_, near = cv2.distanceTransformWithLabels((lab == 0).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
seeds = np.zeros(near.max() + 1, np.int32); seeds[near[lab > 0]] = lab[lab > 0]; full = T[seeds[near]]
u = (xx * c + yy * s).astype(np.float32); full = full + .02 * (u - u.min()) / (u.max() - u.min())   # and along the line inside each letter
save("drop14", plate, cv2.GaussianBlur(full, (0, 0), 1.5), MASK)
