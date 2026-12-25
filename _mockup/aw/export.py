"""Finished renders in _mockup/out to the page's webp sizes: python3 _mockup/aw/export.py [names]"""
import cv2, glob, os, sys
import numpy as np
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(H, "../../assets/alexander-wang/guide")
WHITE = ("carton", "box", "brick", "pouch")   # packs cut from their backdrop's own light: true white around a real shadow
GAIN = {"carton": 1, "box": 1, "brick": 1, "pouch": 1}
def on_white(a, f, n):
    """Divide the backdrop by the same shot without the pack (<name>-plate), keep the pack's own tones (<name>-mask)."""
    p = cv2.GaussianBlur(cv2.imread(f.replace(".png", "-plate.png")), (0, 0), 25).astype(np.float32)
    m = cv2.imread(f.replace(".png", "-mask.png")).astype(np.float32) / 255
    s = cv2.GaussianBlur((a / p).mean(2, keepdims=True), (0, 0), 2.2)[..., None]
    s = np.clip((s - .03) / .945, 0, 1)
    pack = a.astype(np.float32) * GAIN[n]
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
    a = cv2.imread(f)
    a = cv2.fastNlMeansDenoisingColored(a, None, 2.2 if n in ("label", "care", "band", "briefs") else 3.2, 4, 5, 13)
    if n in WHITE: a = finish(*on_white(a, f, n))
    if n == "hero": a = finish(a)
    if n in ("rclassic", "rstripe", "rclear"):   # take the blue bounce out of the white packs
        a = (a * [.965, 1.0, 1.06]).clip(0, 255).astype("uint8")
    i = Image.fromarray(a[:, :, ::-1])
    for w in (700, 1200, i.width):
        i.resize((w, round(i.height * w / i.width)), Image.LANCZOS).save(os.path.join(O, f"{n}-{w}.webp"), quality=86, method=5)
    print(n, i.size)
