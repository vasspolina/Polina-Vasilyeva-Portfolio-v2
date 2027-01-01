"""The two bus shelter photographs: what their screens need to play (js/aw-shelter.js).

For each photograph: the four corners of the dark glass, the screen flattened to 640 x 1200,
the light the glass keeps where it is black and where the title is red (two small smooth maps),
and a patch that puts the clock's colon out. Then the three sisters' eyes as strips, dimmed to the screen.
Run from the site folder: python3 _mockup/aw/sisters_shelter.py
"""
import cv2, json, numpy as np
A = "assets/alexander-wang/"
W, H = 640, 1200
SEED = {"shelter-1": (740, 1250), "shelter-2": (740, 1300)}
COLON = {"shelter-1": (531, 509, 546, 535), "shelter-2": (561, 511, 576, 537)}   # the two dots between hour and minute

def quad(im, seed):
    """The glass: the hole in the grey frame around the seed, its sides fitted as lines."""
    f = im.astype(int); lum, spread = f.mean(2), f.max(2) - f.min(2)
    frame = cv2.morphologyEx(((spread < 28) & (lum > 36) & (lum < 120)).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    free = cv2.morphologyEx(1 - frame, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
    cv2.floodFill(free, np.zeros((free.shape[0] + 2, free.shape[1] + 2), np.uint8), seed, 2)
    cs, _ = cv2.findContours((free == 2).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c = max(cs, key=cv2.contourArea).reshape(-1, 2).astype(float)
    hull = cv2.convexHull(c.astype(np.int32)); q = cv2.approxPolyDP(hull, .02 * cv2.arcLength(hull, True), True).reshape(-1, 2).astype(float)
    s, d = q.sum(1), q[:, 0] - q[:, 1]; P = [q[s.argmin()], q[d.argmax()], q[s.argmax()], q[d.argmin()]]; L = []
    for i in range(4):
        a, b = P[i], P[(i + 1) % 4]; v = b - a; n = np.linalg.norm(v); v /= n; t = (c - a) @ v; off = np.abs((c - a) @ np.array([-v[1], v[0]]))
        L.append(cv2.fitLine(c[(t > n * .12) & (t < n * .88) & (off < 8)].astype(np.float32), cv2.DIST_HUBER, 0, .01, .01).ravel())
    def cross(p, q):
        t = np.linalg.solve(np.array([[p[0], -q[0]], [p[1], -q[1]]]), np.array([q[2] - p[2], q[3] - p[3]])); return [float(p[2] + t[0] * p[0]), float(p[3] + t[0] * p[1])]
    return [cross(L[3], L[0]), cross(L[0], L[1]), cross(L[1], L[2]), cross(L[2], L[3])]

def field(flat, pick):
    """A smooth map through the picked pixels, 32 x 60: one surface per channel, held level above and below the rows it was fitted on."""
    ys, xs = np.nonzero(pick); x, y = xs / W - .5, ys / H - .5
    B = np.stack([np.ones_like(x), x, y, x * x, x * y], 1)
    gx, gy = np.meshgrid((np.arange(32) + .5) / 32 - .5, np.clip((np.arange(60) + .5) / 60 - .5, y.min(), y.max()))
    G = np.stack([np.ones_like(gx), gx, gy, gx * gx, gx * gy], 2)
    return np.clip(np.stack([G @ np.linalg.lstsq(B, flat[ys, xs, k].astype(float), rcond=None)[0] for k in range(3)], 2), 0, 255).astype(np.uint8)

out = {}
for n, seed in SEED.items():
    im = cv2.imread(f"{A}sisters/{n}.webp"); q = quad(im, seed)
    flat = cv2.warpPerspective(im, cv2.getPerspectiveTransform(np.float32(q), np.float32([[0, 0], [W, 0], [W, H], [0, H]])), (W, H), flags=cv2.INTER_CUBIC)
    cv2.imwrite(f"{A}sisters/{n}-screen.webp", flat, [cv2.IMWRITE_WEBP_QUALITY, 92])
    b, g, r = (flat[..., k].astype(int) for k in range(3)); yy = np.arange(H)[:, None] * np.ones((1, W), int)
    cv2.imwrite(f"{A}sisters/{n}-ground.png", field(flat, (yy > 700) & (r < 40) & (g < 40)))
    cv2.imwrite(f"{A}sisters/{n}-red.png", field(flat, (yy > 790) & (yy < 1080) & (r > 150) & (g < 70)))
    x0, y0, x1, y1 = COLON[n]; pad = 8; box = im[y0 - pad:y1 + pad, x0 - pad:x1 + pad].copy()
    mask = np.zeros(box.shape[:2], np.uint8); mask[pad - 2:-pad + 2, pad - 2:-pad + 2] = 255
    cv2.imwrite(f"{A}sisters/{n}-colon.png", cv2.inpaint(box, mask, 4, cv2.INPAINT_TELEA)[pad - 4:-pad + 4, pad - 4:-pad + 4])
    h, w = im.shape[:2]
    out[n] = {"size": [w, h], "quad": [[round(x, 1), round(y, 1)] for x, y in q], "colon": [x0 - 4, y0 - 4, x1 - x0 + 8, y1 - y0 + 8]}
    print(n, out[n])

# the sisters' eyes, 640 x 210, as the screen shows a picture: blacks lifted to the glass, a little dimmer and warmer
for n, cy in (("warrior", .415), ("mentor", .27), ("princess", .23)):
    im = cv2.imread(f"{A}sis-{n}.webp"); h, w = im.shape[:2]; sh = round(w * 210 / 640); y = round(h * cy - sh / 2)
    s = cv2.resize(im[max(0, y):max(0, y) + sh], (640, 210), interpolation=cv2.INTER_AREA).astype(float) / 255
    s = np.array([18, 6, 4]) + (s ** 1.12) * np.array([205, 222, 236])
    cv2.imwrite(f"{A}sisters/shelter-eyes-{n}.webp", cv2.GaussianBlur(np.clip(s, 0, 255).astype(np.uint8), (0, 0), .7), [cv2.IMWRITE_WEBP_QUALITY, 88])
json.dump(out, open("sisters_shelter.json", "w"), indent=1)
