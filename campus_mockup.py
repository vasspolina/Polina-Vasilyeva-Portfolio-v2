"""The seal banners hung on the Pratt campus: the library lawn, the banners on the brick piers and the lampposts.

    python3 campus_mockup.py "/Volumes/polina/files/Pratt-1-Small-A.jpg" --write     # writes assets/pratt/seal-campus-*.webp

A mockup: the photograph is enlarged twice, and the banners of campus_banners.py are laid into it in its own light, with cloth, brackets and shadow.
"""
import sys
import cv2, numpy as np
from PIL import Image
K, SS = 2, 3
BOX = (380, 78, 1720, 832)          # the part of the photograph that is shown
# number of the banner, its corners in the photograph (tl, tr, br, bl), light (b, g, r)
WALL = [(3, [(822, 311), (903, 309), (903.5, 537), (822.5, 538)], (.74, .84, .90)),
        (10, [(1167, 311), (1249, 315), (1249, 545), (1167, 542)], (.76, .85, .90))]
POLE = [(4, [(467, 489), (502, 489), (502, 587), (467, 587)], (.72, .84, .92), 507.6),
        (1, [(513, 489), (548, 489), (548, 587), (513, 587)], (.70, .82, .90), 507.6),
        (7, [(1582, 510), (1616.5, 510), (1616.5, 606.6), (1582, 606.6)], (.70, .80, .87), 1621.6),
        (8, [(1626.5, 510), (1661, 510), (1661, 606.6), (1626.5, 606.6)], (.70, .80, .87), 1621.6)]

def cloth(n, light, seed):
    """The banner as fabric: long soft folds, a hem at the head and the foot, the light of the place."""
    a = np.asarray(Image.open(f"assets/pratt/seal-banner-{n}-1080.webp").convert("RGB"))[..., ::-1].astype(np.float32); h, w = a.shape[:2]
    y, x = np.mgrid[:h, :w].astype(np.float32); u, v = x/w, y/h; r = np.random.default_rng(seed); p = r.uniform(0, 6.28, 4)
    s = 1+.045*np.sin(6.28*(1.15*u+.25*v)+p[0])+.03*np.sin(6.28*(2.3*u-.35*v)+p[1])+.018*np.sin(6.28*(.5*u+1.6*v)+p[2])-.05*v
    for t in (.012, .988): s *= 1-.22*np.exp(-((v-t)/.0022)**2)                  # the stitched hems
    return a*s[..., None]*np.float32(light)

def lay(img, art, q, blur):
    """Laid in at three times the size of the picture, then brought down, so its edges are clean."""
    q = (np.float32(q)-BOX[:2])*K; x0, y0 = np.floor(q.min(0)).astype(int)-4; x1, y1 = np.ceil(q.max(0)).astype(int)+4; w, h = x1-x0, y1-y0
    H, W = art.shape[:2]; k = w*SS/W; small = cv2.resize(art, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); H, W = small.shape[:2]
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [W, 0], [W, H], [0, H]]), (q-[x0, y0]).astype(np.float32)*SS)
    f = cv2.warpPerspective(small, M, (w*SS, h*SS), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    m = cv2.warpPerspective(np.ones((H, W), np.float32), M, (w*SS, h*SS), flags=cv2.INTER_LINEAR)
    f, m = (cv2.GaussianBlur(cv2.resize(i, (w, h), interpolation=cv2.INTER_AREA), (0, 0), blur) for i in (f, m)); m = m[..., None]
    img[y0:y1, x0:x1] = img[y0:y1, x0:x1]*(1-m)+f*m

def poly(shape, pts, soft):
    m = np.zeros(shape[:2], np.uint8); cv2.fillPoly(m, [np.round((np.float32(pts)-BOX[:2])*K*16).astype(np.int32)], 255, cv2.LINE_AA, 4)
    return cv2.GaussianBlur(m.astype(np.float32)/255, (0, 0), soft)[..., None]

def bar(img, x0, x1, y, t, c):
    m = poly(img.shape, [(x0, y-t/2), (x1, y-t/2), (x1, y+t/2), (x0, y+t/2)], .7); img[:] = img*(1-m)+np.float32(c)*m

def main(src):
    a = cv2.imread(src)[BOX[1]:BOX[3], BOX[0]:BOX[2]].astype(np.float32)
    big = cv2.resize(a, None, fx=K, fy=K, interpolation=cv2.INTER_LANCZOS4); big += .55*(big-cv2.GaussianBlur(big, (0, 0), 1.6)); big = big.clip(0, 255)
    for i, (n, q, l) in enumerate(WALL):
        big *= 1-.55*poly(big.shape, np.float32(q)+[-3.2, 3.6], 5)                 # the shadow on the brick
        (ax, ay), (bx, by), (cx, cy), (dx, dy) = q
        lay(big, cloth(n, l, i+3), q, .55)
        bar(big, ax-3, bx+3, (ay+by)/2-.6, 2, (34, 36, 40)); bar(big, dx-3, cx+3, (dy+cy)/2+.6, 2, (30, 32, 36))
    for i, (n, q, l, px) in enumerate(POLE):
        (ax, ay), (bx, by), (cx, cy), (dx, dy) = q
        out, near = (ax-1.5, px) if bx < px else (px, bx+1.5)
        lay(big, cloth(n, l, i+11), q, .6)
        bar(big, out, near, ay-.5, 1.5, (38, 42, 46)); bar(big, out, near, dy+.5, 1.5, (34, 38, 42))
    g = np.random.default_rng(1).normal(0, 1, big.shape[:2]).astype(np.float32); big = (big+(cv2.GaussianBlur(g, (0, 0), .8)*3.2)[..., None]).clip(0, 255)
    im = Image.fromarray(big.round().astype(np.uint8)[..., ::-1]); print(im.size)
    if "--write" in sys.argv:
        for w in (2680, 2000, 1200, 600): im.resize((w, round(im.height*w/im.width)), Image.LANCZOS).save(f"assets/pratt/seal-campus-{w}.webp", quality=86, method=6)
    else: im.save(sys.argv[2])

if __name__ == "__main__": main(sys.argv[1])
