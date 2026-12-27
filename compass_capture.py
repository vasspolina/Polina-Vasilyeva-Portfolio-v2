"""The Brooklyn Market Report seen as a printed thing: straight from above on plain gray, the open
pages rising softly into the fold, one quiet light from the left, a soft shadow, nothing else in the picture.

    python3 compass_capture.py      reads _mockup/out/cbig-report-*.png (the sheets drawn large by a browser), writes assets/compass/print/*.webp
"""
import os
from concurrent.futures import ThreadPoolExecutor
import cv2, numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); IN, OUT = os.path.join(HERE, "_mockup/out"), os.path.join(HERE, "assets/compass/print")
def load(n):
    im = Image.open(f"{IN}/cbig-{n}.png").convert("RGB"); return np.asarray(im).astype(np.float32) / 255
def over(cv, al, img, a):
    """Lay img with coverage a over the canvas (premultiplied)."""
    return img * a[..., None] + cv * (1 - a[..., None]), a + al * (1 - a)
def shadow(a, blur, dx, dy, k): return cv2.warpAffine(cv2.GaussianBlur(a, (0, 0), blur), np.float32([[1, 0, dx], [0, 1, dy]]), a.shape[::-1]) * k
def save(name, rgb, al, W):
    out = np.dstack([np.where(al[..., None] > 1e-4, rgb / np.maximum(al[..., None], 1e-4), 0), al]); im = Image.fromarray((np.clip(out, 0, 1) * 255 + .5).astype(np.uint8))
    im = im.resize((W, round(im.height * W / im.width)), Image.LANCZOS); im.save(f"{OUT}/{name}.webp", quality=88, method=4); return f"{name} {im.size} {os.path.getsize(f'{OUT}/{name}.webp')//1024} KB"

def spread(n):
    s = load(n); h, w = s.shape[:2]; mx, my = 64, 76; H, WW = h + 2 * my, w + 2 * mx; half = w / 2
    X, Y = np.meshgrid(np.arange(WW, dtype=np.float32) - mx, np.arange(H, dtype=np.float32) - my)
    d = np.abs(X - half) / half; side = np.sign(X - half)                                      # distance from the fold, 0 to 1
    z = (1 - np.exp(-d / .022)) * np.exp(-d / .20); z0 = z[0].max()                              # height of the page
    dz = np.gradient(z[0]) * half; slope = np.tile(dz.astype(np.float32), (H, 1))                # rising to the right is positive
    m = 1 + .020 * z / z0                                                                        # what is nearer the lens looks larger
    sx = X + (-side) * 0; sy = h / 2 + (Y - h / 2) / m
    img = cv2.remap(s, sx, sy, cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
    a = np.clip(sy + .5, 0, 1) * np.clip(h - sy - .5, 0, 1) * np.clip(sx + .5, 0, 1) * np.clip(w - sx - .5, 0, 1)
    sh = 1 - .050 * np.clip(-slope, 0, 3) - .012 * np.clip(slope, 0, 3) - .30 * np.exp(-d / .010) - .014 * np.clip((X / w), 0, 1)
    gloss = .055 * np.exp(-((d - .10) / .09) ** 2) * (side < 0) + .03 * np.exp(-((d - .16) / .12) ** 2) * (side > 0)
    img = np.clip(img, 0, 1) * np.clip(sh, 0, 1)[..., None] + (gloss * (1 - img.mean(2)))[..., None] * .8
    cv, al = np.zeros((H, WW, 3), np.float32), np.zeros((H, WW), np.float32)
    al = np.maximum(shadow(a, 22, 10, 20, .30), shadow(a, 5, 3, 6, .34))
    for k in (4, 2):                                                                             # the pages underneath, a hair wider
        b = np.clip(sy + .5, 0, 1) * np.clip(h - sy - .5, 0, 1) * np.clip(X + k * 1.6 + .5, 0, 1) * np.clip(w + k * 1.6 - X - .5, 0, 1); cv, al = over(cv, al, np.full_like(cv, .93 - .02 * k), b)
    cv, al = over(cv, al, img, a); return save(n + "-photo", cv, al, 2560)

def cover():
    """Three copies in a loose pile, turned a little, as if just put down."""
    s = load("report-cover"); h, w = s.shape[:2]; S = 2500; cv, al = np.zeros((S, S, 3), np.float32), np.zeros((S, S), np.float32)
    for ang, ox, oy, top in ((13.5, 22, 26, 0), (16.2, 8, 12, 0), (15, 0, 0, 1)):
        M = cv2.getRotationMatrix2D((w / 2, h / 2), ang, .92); M[:, 2] += (S / 2 - w / 2 + ox, S / 2 - h / 2 + oy)
        img = s.copy(); u = np.linspace(0, 1, w, dtype=np.float32)[None, :, None]
        img *= 1 - .035 * u - .10 * np.exp(-((u - .018) / .006) ** 2)                             # light falls off to the right; the crease by the fold
        im = cv2.warpAffine(img, M, (S, S), flags=cv2.INTER_AREA if 0 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        a = cv2.warpAffine(np.pad(np.ones((h - 2, w - 2), np.float32), 1), M, (S, S), flags=cv2.INTER_LINEAR)
        g = np.maximum(shadow(a, 24, 12, 24, .30), shadow(a, 4, 3, 6, .36)) if ang == 13.5 else shadow(a, 4, 2, 4, .30)
        cv, al = over(cv, al, np.zeros_like(cv), g); 
        e = cv2.warpAffine(a, np.float32([[1, 0, 2.5], [0, 1, 4]]), (S, S)); cv, al = over(cv, al, np.full_like(cv, .84), e)  # thickness of the booklet
        cv, al = over(cv, al, np.clip(im, 0, 1), a)
    ys, xs = np.nonzero(al > .02); y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max(); return save("report-cover-photo", cv[y0:y1, x0:x1], al[y0:y1, x0:x1], 1700)
if __name__ == "__main__":
    cv2.setNumThreads(2)
    with ThreadPoolExecutor(3) as ex:
        fs = [ex.submit(cover)] + [ex.submit(spread, n) for n in ("report-letter", "report-market", "report-listings", "report-sold")]
        print("\n".join(f.result() for f in fs))
