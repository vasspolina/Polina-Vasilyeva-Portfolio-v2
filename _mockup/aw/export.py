"""Finished renders in _mockup/out to the page's webp sizes: python3 _mockup/aw/export.py [names]"""
import cv2, glob, os, sys
import numpy as np
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(H, "../../assets/alexander-wang/guide")
WHITE = ("carton", "box", "brick", "pouch", "cartons", "label", "band", "underbrief", "underboxer", "xbag", "xscale", "xscale2", "xmilk")   # packs cut from their backdrop's own light: true white around a real shadow
FINE = ("hero", "label", "carton", "cartons", "box", "brick", "xred", "xshelf", "xcrate", "xbag", "xwhite", "xscale", "xscale2", "xmilk", "care")   # rendered at 300 samples or more, print at full resolution
GAIN = {"carton": 1.05, "box": 1.05, "brick": 1.05, "pouch": 1.04}
def on_white(a, f, n):
    """Divide the backdrop by the same shot without the pack (<name>-plate), keep the pack's own tones (<name>-mask)."""
    p = cv2.GaussianBlur(cv2.imread(f.replace(".png", "-plate.png")), (0, 0), 25).astype(np.float32)
    m = cv2.imread(f.replace(".png", "-mask.png")).astype(np.float32) / 255
    s = cv2.GaussianBlur((a / p).mean(2, keepdims=True), (0, 0), 2.2)[..., None]
    s = np.clip(s / .975, 0, 1) ** 2.4 if n == "xbag" else np.clip((s - .03) / .915, 0, 1)   # bags stand in open light: their shadow is deepened, not trimmed
    h, w = s.shape[:2]; e = np.minimum(np.arange(w), np.arange(w)[::-1]) / (w * .16); e = np.clip(e, 0, 1); e = (e * e * (3 - 2 * e))[None, :, None]
    if n.startswith("under"): v = np.clip(np.minimum(np.arange(h), np.arange(h)[::-1]) / (h * .08), 0, 1); e = e * (v * v * (3 - 2 * v))[:, None, None]
    if n == "xbag": v = np.clip((np.arange(h) / h - .58) / .2, 0, 1); e = e * (v * v * (3 - 2 * v))[:, None, None]   # a floor shadow only, clean white behind the handles
    s = 1 - (1 - s) * e   # the shadow dies away before the edge of the picture, so it sits on the page
    if n in ("xscale", "xscale2", "xmilk"): v = np.clip((np.arange(h) / h - .5) / .3, 0, 1); s = 1 - (1 - s) * (v * v * (3 - 2 * v))[:, None, None]   # shadows on the surface only
    pack = a.astype(np.float32) * GAIN.get(n, 1)
    return pack * m + 255 * s * (1 - m), m
def finish(a, m=1, grain=1.5, seed=4):
    """A gentle film curve and fine grain, so a render sits like a photograph."""
    x = np.clip(a.astype(np.float32) / 255, 0, 1)
    x = x + .16 * (x * x * (3 - 2 * x) - x)
    g = np.random.default_rng(seed).normal(0, 1, x.shape[:2]).astype(np.float32)
    g = cv2.GaussianBlur(g, (0, 0), .7)[..., None] * 2
    return np.clip(x * 255 + g * grain * m, 0, 255).astype(np.uint8)
for f in sorted(glob.glob(os.path.join(H, "../out/aw-*.png"))):
    n = os.path.basename(f)[3:-4]
    if n.startswith("t-") or n.endswith(("-plate", "-mask")) or (sys.argv[1:] and n not in sys.argv[1:]): continue
    a = cv2.imread(f); med = cv2.medianBlur(a, 5)
    dead = cv2.dilate(((a.max(2) < 12) & (med.max(2) > 60)).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0   # pixels the tracer lost
    a[dead] = med[dead]
    if n in FINE: a = cv2.fastNlMeansDenoisingColored(a, None, 1.1, 2, 3, 9)   # sampled long enough to need only a touch
    else: a = cv2.fastNlMeansDenoisingColored(a, None, 2.2 if n in ("care", "band", "briefs", "underbrief", "underboxer") else 3.2, 4, 5, 13)
    if n in ("xscale", "xscale2", "xmilk"):   # white board: half the red bounce off, grain smoothed, print left sharp
        x = a.astype(np.float32); hi, lo = x.max(2, keepdims=True), x.min(2, keepdims=True); hsoft = cv2.GaussianBlur(np.clip((78 - (hi - lo)) / 26, 0, 1) * np.clip((lo - 95) / 45, 0, 1), (0, 0), 1.1)[..., None]
        y = cv2.bilateralFilter(cv2.bilateralFilter(a, 9, 20, 5), 9, 16, 5).astype(np.float32); g = y.max(2, keepdims=True) * .55 + y.mean(2, keepdims=True) * .45
        a = np.clip(x * (1 - hsoft) + (y * .42 + g * .58) * hsoft, 0, 255).astype(np.uint8)
    if n in WHITE: b, m = on_white(a, f, n); a = finish(b, m, .5 if n in FINE else 1.5)
    if n == "hero":   # the wall is cut away along the packs' outline (<name>-mask) and the table goes to white, keeping only the tray's shadow; the packs keep their own shading
        x = a.astype(np.float32); hi, lo = x.max(2, keepdims=True), x.min(2, keepdims=True); g = x.mean(2, keepdims=True)
        m = cv2.GaussianBlur(cv2.imread(f.replace(".png", "-mask.png")), (0, 0), 1.6)[:, :, :1].astype(np.float32) / 255
        k = np.clip(1 - (hi - lo - 22) / 30, 0, 1) * np.clip((lo - 90) / 60, 0, 1)
        out = x * (1 - k) + (g * .8 + x * .2) * 1.08 * k; packs = (x * (1 - .55 * k) + g * .55 * k) * .965
        h, w = m.shape[:2]; sm = lambda v: (lambda t: t * t * (3 - 2 * t))(np.clip(v, 0, 1))
        s = np.clip(cv2.GaussianBlur(out.mean(2), (0, 0), 3) / 238, 0, 1)
        e = sm(np.minimum(np.arange(w), np.arange(w)[::-1]) / (w * .05))[None] * sm((np.arange(h) / h - .625) / .05)[:, None] * sm((1 - np.arange(h) / h) / .1)[:, None]
        out = np.repeat((255 * (1 - (1 - s) * e))[..., None], 3, 2)
        m = np.clip((m - .5) * 2, 0, 1)   # half a pixel inside the outline, so no wallpaper color rims the packs
        a = finish(np.clip(out * (1 - m) + packs * m, 0, 255), m, .5)
    if n in ("rclassic", "rstripe", "rclear"):   # take the blue bounce out of the white packs
        a = (a * [.965, 1.0, 1.06]).clip(0, 255).astype("uint8")
    i = Image.fromarray(a[:, :, ::-1])
    for w in (700, 1200, i.width):
        i.resize((w, round(i.height * w / i.width)), Image.LANCZOS).save(os.path.join(O, f"{n}-{w}.webp"), quality=86, method=5)
    print(n, i.size)
