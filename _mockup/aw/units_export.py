"""Display unit renders (_mockup/out/unit-<name>.png with -plate and -mask) to webp on true white: python3 _mockup/aw/units_export.py [--test] tiers tray case"""
import cv2, os, sys
import numpy as np
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(H, "../out"); G = os.path.join(H, "../../assets/alexander-wang/guide")
GAIN = {"tiers": 1.1, "tray": 1.0, "case": 1.0}; TOP = {}   # TOP: the highest row (0-1) a floor shadow may reach
sm = lambda v: (lambda t: t * t * (3 - 2 * t))(np.clip(v, 0, 1))
test = "--test" in sys.argv
for n in [x for x in sys.argv[1:] if x[0] != "-"]:
    r = lambda s="": cv2.imread(os.path.join(O, f"unit-{'t-' if test else ''}{n}{s}.png"))
    a, p, m = r(), r("-plate"), r("-mask"); med = cv2.medianBlur(a, 5)
    dead = cv2.dilate(((a.max(2) < 12) & (med.max(2) > 60)).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0; a[dead] = med[dead]
    a = cv2.fastNlMeansDenoisingColored(a, None, 5 if test else 3.4 if n == "case" else 1.6, 6 if test else 3, 3, 11).astype(np.float32)
    m = m[:, :, :1].astype(np.float32) / 255; h, w = m.shape[:2]
    # white packs and paint pick up red from the trays: near neutral tones are brought back to neutral, printed color is left alone
    hi, lo, g = a.max(2, keepdims=True), a.min(2, keepdims=True), a.mean(2, keepdims=True)
    c = 1 - sm(((hi - lo) / np.maximum(hi, 1) - .16) / .16); c = c * sm((a[:, :, 2:] - a[:, :, :1]) / 8)   # only where red leads blue: the blue print keeps its color
    x = a * (1 - .8 * c) + g * .8 * c
    x = np.clip(x * GAIN[n], 0, 255) / 255
    if n == "case": x = x * (1 - .045 * sm((x - .9) / .1))   # the lit side a shade under the page, so its edge shows
    x = np.clip(x + .12 * (x * x * (3 - 2 * x) - x), 0, 1) * 255
    # the floor: divided by the empty floor, so only the shadow is left; it dies away before the edges
    pl = cv2.GaussianBlur(p, (0, 0), w / 120).astype(np.float32).mean(2)
    s = np.clip((cv2.GaussianBlur(a.mean(2), (0, 0), w / 1200) / np.maximum(pl, 1) - .03) / .94, 0, 1) ** 1.5
    e = sm(np.minimum(np.arange(w), np.arange(w)[::-1]) / (w * .09))[None] * sm(np.arange(h)[::-1] / (h * .07))[:, None] * sm((np.arange(h) / h - TOP.get(n, 0)) / .12)[:, None]
    s = 255 * (1 - (1 - s) * e)[..., None]
    out = np.clip(x * m + s * (1 - m), 0, 255).astype(np.uint8)[:, :, ::-1]; i = Image.fromarray(np.ascontiguousarray(out))
    print(n, i.size, "edges", out[0].min(), out[-1].min(), out[:, 0].min(), out[:, -1].min())
    if test: i.save(os.path.join(O, f"unit-t-{n}-cut.png")); continue
    for W in (700, 1200, 2400): i.resize((W, round(h * W / w)), Image.LANCZOS).save(os.path.join(G, f"unit-{n}-{W}.webp"), quality=88, method=6)
