"""Toward a Pratt Museum of Design, the exhibition brochure: the two scans at twice their size, sharper.

    python3 pratt_scan.py FOLDER       # the pictures of the 2018 portfolio; writes assets/pratt/museum-*.webp

The only copies left are 1460 pixels wide. The softness of the scan is taken back (Richardson-Lucy on the lightness), and no point may become
lighter than the paper beside it, so letters get no halo. Nothing is drawn in; a new scan of the printed brochure would still be better.
"""
import sys
import cv2, numpy as np
from PIL import Image
K = 2
def sharp(a, s=.95, it=9):
    x = cv2.resize(a, None, fx=K, fy=K, interpolation=cv2.INTER_CUBIC).clip(1, 255)/255; y = cv2.cvtColor(x, cv2.COLOR_BGR2YCrCb); L = y[..., 0].copy(); e = L.copy(); G = lambda v: cv2.GaussianBlur(v, (0, 0), s*K)
    for _ in range(it): e *= G(L/np.maximum(G(e), 1e-3))
    disc = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)); S = cv2.GaussianBlur(L, (0, 0), 1.2); hi, lo = cv2.dilate(S, disc), cv2.erode(L, disc)
    e = np.minimum(e, hi); calm = np.clip((hi-lo-.05)/.08, 0, 1); calm = cv2.GaussianBlur(calm, (0, 0), 2); y[..., 0] = (e*calm+S*(1-calm)).clip(0, 1)   # bare paper stays smooth
    return (cv2.cvtColor(y, cv2.COLOR_YCrCb2BGR).clip(0, 1)*255).round().astype(np.uint8)
def read(f):
    a = cv2.imread(f, -1).astype(np.float32); m = a[..., 3:]/255; return a[..., :3]*m+255*(1-m)
if __name__ == "__main__":
    D = sys.argv[1]+"/"; out, inn = read(D+"dgsstswa.png")[::-1, ::-1], read(D+"Untitled_Panorama2.png")
    for n, a, (w, h) in (("museum-1", out, (1460, 545)), ("museum-2", inn, (1460, 533))):
        old = cv2.cvtColor(cv2.imread(f"assets/pratt/{n}-1460.webp"), cv2.COLOR_BGR2GRAY)[60:h-60, 60:w-60]; g = cv2.cvtColor(a.astype(np.uint8), cv2.COLOR_BGR2GRAY)
        _, v, _, (x, y) = cv2.minMaxLoc(cv2.matchTemplate(g, old, cv2.TM_CCOEFF_NORMED)); print(n, "found at", x-60, y-60, round(v, 4)); assert v > .97
        p = Image.fromarray(sharp(a[y-60:y-60+h, x-60:x-60+w])[..., ::-1])
        for W in (w*K, 2400, 1600, w, 1200, 600): p.resize((W, round(p.height*W/p.width)), Image.LANCZOS).save(f"{'assets/pratt/' if '--write' in sys.argv else sys.argv[2]+'/'}{n}-{W}.webp", quality=92, method=6)
