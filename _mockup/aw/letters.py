"""Letter map for the live storefront photo (js/aw-flag.js), cut from drop03 itself.
Red: the lit face of the logo. Green: which letter a pixel belongs to, 0 to 12 left to right, times 20."""
import cv2, numpy as np
D = "assets/alexander-wang/"
im = cv2.imread(D + "drop03-1080.webp"); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY); H, W = g.shape
face = cv2.morphologyEx((g > 232).astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
n, lab, st, _ = cv2.connectedComponentsWithStats(face)
keep = sorted((i for i in range(1, n) if st[i][4] > 700), key=lambda i: st[i][0])
groups = []   # each a comes apart into two pieces: pieces that start at the same place are one letter
for i in keep:
    if groups and st[i][0] - st[groups[-1][0]][0] < 12: groups[-1].append(i)
    else: groups.append([i])
assert len(groups) == 13, len(groups)
ids = np.zeros((H, W), np.uint8); best = np.full((H, W), 1e9, np.float32)
for k, p in enumerate(groups):
    d = cv2.distanceTransform((~np.isin(lab, p)).astype(np.uint8), cv2.DIST_L2, 5)
    ids[d < best] = k * 20; best = np.minimum(best, d)
mask = cv2.GaussianBlur(cv2.dilate(np.isin(lab, keep).astype(np.uint8) * 255, np.ones((3, 3))), (3, 3), 0)
cv2.imwrite(D + "guide/storefront-letters.webp", np.dstack([np.zeros_like(ids), ids, mask]), [cv2.IMWRITE_WEBP_QUALITY, 101])
