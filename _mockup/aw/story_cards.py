"""Basement Prep, the story card scratched into paint, written again by hand (js/aw-cards.js). The two drawn with a finger,
Velour Couture and Night Swim, are in finger.py.

Two pictures beside the original: a plate without its title (the paint whole) and a map that says when each part of the
title comes back, in writing order (16 bits, in red and green). Run from the site folder: python3 _mockup/aw/story_cards.py
"""
import cv2, numpy as np
A = "assets/alexander-wang/"

def save(n, plate, t, mask):
    H, W = plate.shape[:2]; k = 1200 / W
    cv2.imwrite(f"{A}{n}-plate.webp", cv2.resize(plate, (1200, round(H * k)), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_WEBP_QUALITY, 86])
    v = np.clip(64 + cv2.resize(t, (900, round(H * k * .75)), interpolation=cv2.INTER_NEAREST) * 65471, 64, 65535).astype(np.uint16)
    cv2.imwrite(f"{A}{n}-order.png", np.dstack([np.zeros_like(v), v & 255, v >> 8]).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 9])
    print(n, plate.shape, f"title {mask.mean():.1%}")

# Basement Prep: scratched into paint. Whole again: the scratches filled from the paint beside them. Each letter comes back whole, in its line.
b = cv2.imread(A + "drop14-1440.webp"); H, W = b.shape[:2]
d = b[..., 1].astype(int) - cv2.medianBlur(b, 31)[..., 1].astype(int); yy, xx = np.mgrid[0:H, 0:W]
m = ((np.abs(d) > 9) & (yy > 560 - .2 * xx)).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)); MASK = cv2.dilate(m, np.ones((9, 9), np.uint8)) > 0
plate = cv2.inpaint(b, MASK.astype(np.uint8) * 255, 12, cv2.INPAINT_TELEA)
n, lab, st, cen = cv2.connectedComponentsWithStats(cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17))))
c, s = np.cos(np.radians(-23.4)), np.sin(np.radians(-23.4)); U, V = cen[:, 0] * c + cen[:, 1] * s, -cen[:, 0] * s + cen[:, 1] * c
line = np.argmin(np.abs(V[:, None] - np.array([1012, 1393, 1708])[None]), 1); T = np.zeros(n, np.float32)
for k in range(3):
    ix = [i for i in range(1, n) if line[i] == k and st[i, 4] > 400]; ix.sort(key=lambda i: U[i])
    for j, i in enumerate(ix): T[i] = (k + j / max(1, len(ix))) / 3
_, near = cv2.distanceTransformWithLabels((lab == 0).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
seeds = np.zeros(near.max() + 1, np.int32); seeds[near[lab > 0]] = lab[lab > 0]; full = T[seeds[near]]
u = (xx * c + yy * s).astype(np.float32); full = full + .02 * (u - u.min()) / (u.max() - u.min())   # and along the line inside each letter
save("drop14", plate, cv2.GaussianBlur(full, (0, 0), 1.5), MASK)
