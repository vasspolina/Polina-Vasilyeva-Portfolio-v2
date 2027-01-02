"""The Whenever. Wherever. pictures without their small top line, for the live ads (aw_ads.py). Only the lettering on the backdrop is filled in; the people are untouched.

    python3 aw_ads_photos.py      # writes assets/alexander-wang/ads/*.webp
"""
import os
import cv2, numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "assets/alexander-wang/")
SRC = {"cookie": 2048, "splits": 1600, "deckchair": 2048, "workout": 2048, "topiary": 980, "pink": 2400, "cooler": 2048, "gamer": 2048, "bubble": 1355}
UP = {"workout": .105}      # here the line crosses a sock, so the picture moves up past it instead and its logo, on bare floor, is filled in
def clean(n, w):
    im = np.array(Image.open(f"{D}guide/poster-{n}-{w}.webp").convert("RGB")); h = im.shape[0]
    if n in UP: im = fill(im, w, (h * .84, h * .95, w * .2, w * .8), True); q = int(h * UP[n]); return Image.fromarray(np.concatenate([im[q:], np.repeat(im[-1:], q, 0)]))      # the bar covers the added strip
    return Image.fromarray(fill(im, w, (h * .045, h * .1, w * .26, w * .74)))
def fill(im, w, box, red=False):
    y0, y1, x0, x1 = (int(v) for v in box); a = im[y0:y1, x0:x1]; f = a.astype(float)
    m = (((f[..., 2] - f[..., 0]) > 14) | (red & ((f[..., 0] - f[..., 1]) > 30))).astype("uint8"); r = max(3, w // 260); m = cv2.dilate(m, np.ones((2 * r + 1,) * 2, "uint8"))
    b = cv2.inpaint(a, m, r * 2, cv2.INPAINT_TELEA); g = np.random.default_rng(3).normal(0, 1.1, a.shape[:2])[..., None]      # the grain of the backdrop
    soft = cv2.GaussianBlur(b, (0, 0), r) + g; im[y0:y1, x0:x1] = np.where(m[..., None] > 0, soft.clip(0, 255), a).astype("uint8"); return im
def behind():
    """Where the line goes behind the legs in the bubble: black hides it. Legs and socks are far darker than the backdrop."""
    g = cv2.cvtColor(np.array(clean("bubble", 1355)), cv2.COLOR_RGB2GRAY); h, w = g.shape; m = np.zeros_like(g); y, x0, x1 = int(h * .6), int(w * .34), int(w * .57)
    a = (g[y:, x0:x1] < 196).astype("uint8"); a[int(h * .8) - y:] = 0; a = cv2.morphologyEx(a, cv2.MORPH_CLOSE, np.ones((15, 15), "uint8")); m[y:, x0:x1] = a * 255
    return Image.fromarray(255 - cv2.GaussianBlur(cv2.dilate(m, np.ones((3, 3), "uint8")), (0, 0), 1)).resize((1080, 1350), Image.LANCZOS)
if __name__ == "__main__":
    os.makedirs(D + "ads", exist_ok=True)
    behind().save(D + "ads/bubble-mask.webp", quality=80, method=6)
    for n, w in SRC.items():
        im = clean(n, w)
        for k in (700, 1400):
            k2 = min(k, w); im.resize((k2, round(k2 * 1.25)), Image.LANCZOS).save(f"{D}ads/{n}-{k}.webp", quality=86, method=6)
