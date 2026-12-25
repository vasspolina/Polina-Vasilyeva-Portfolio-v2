"""The bodywear range (garments.js) from _mockup/out to the page's webp sizes: python3 _mockup/aw/wear_export.py [names]
Every picture shares one camera and one light, so a single empty shot (aw-wear-plate) clears the backdrop to true white
around the real shadow, and <name>-mask keeps the garment's own tones."""
import cv2, os, sys
import numpy as np
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); IN = os.path.join(H, "../out"); WEB = os.path.join(H, "../../assets/alexander-wang/guide")
SET = ("bralette-white", "bralette-black", "brief-white", "brief-black", "bra-grey", "bike-black", "tank-black", "bra-black", "scoop-black")
def load(n): return cv2.imread(os.path.join(IN, f"aw-wear-{n}.png"))
def make(n):
    a, m = load(n), load(n + "-mask").astype(np.float32) / 255
    med = cv2.medianBlur(a, 5); dead = cv2.dilate(((a.max(2) < 6) & (med.max(2) > 60)).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0; a[dead] = med[dead]   # pixels the tracer lost
    a = cv2.fastNlMeansDenoisingColored(a, None, 1.6, 3, 5, 11)
    s = cv2.GaussianBlur((a / PLATE).mean(2), (0, 0), 2.2)[..., None]; s = np.clip((s - .03) / .93, 0, 1)
    h, w = s.shape[:2]; y, x = np.mgrid[0:h, 0:w]; e = np.clip(np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y)) / (w * .06), 0, 1); s = 1 - (1 - s) * (e * e * (3 - 2 * e))[..., None]   # the shadow is gone before the edge
    v = a.astype(np.float32) * (.985 if n.endswith(("-white", "-grey")) else 1.03) / 255   # white cloth a shade under the page, so its edge holds
    v = np.clip(v, 0, 1); v = v + .16 * (v * v * (3 - 2 * v) - v)
    g = cv2.GaussianBlur(np.random.default_rng(4).normal(0, 1, (h, w)).astype(np.float32), (0, 0), .7)[..., None] * 2
    o = (v * 255 + g * .7) * m + 255 * s * (1 - m); i = Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)[:, :, ::-1])
    for q in (700, 1200, 2000): i.resize((q, q), Image.LANCZOS).save(os.path.join(WEB, f"wear-{n}-{q}.webp"), quality=86, method=5)
    print(n)
PLATE = np.maximum(cv2.GaussianBlur(load("plate"), (0, 0), 25).astype(np.float32), 1)
if __name__ == "__main__":
    with ThreadPoolExecutor(3) as ex: list(ex.map(make, sys.argv[1:] or SET))
