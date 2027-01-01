"""Where each poster has its three faces and its title, in pixels, for js/aw-posts.js: "bands" in sisters_outlines.json."""
import cv2, glob, json, numpy as np, re
from PIL import Image
A = json.load(open("sisters_outlines.json")); B = {}
for f in sorted(glob.glob("assets/alexander-wang/sisters/poster-*.webp")):
    n = re.search(r"poster-(\d+)", f).group(1); a = np.asarray(Image.open(f).convert("RGB")).astype(int); h, w = a.shape[:2]
    red = ((a[..., 0] > 205) & (a[..., 1] < 80)).astype(np.uint8); _, _, st, _ = cv2.connectedComponentsWithStats(red)
    L = [s for s in st[1:] if 200 < s[3] < 700 and s[2] < 700 and s[4] > 5000]
    x0, y0, x1, y1 = min(s[0] for s in L), min(s[1] for s in L), max(s[0] + s[2] for s in L), max(s[1] + s[3] for s in L)
    ph = (a[..., 1] > 95) & (a.min(2) > 40); rows = ph.mean(1) > .2; runs, s = [], None
    for y, v in enumerate(list(rows) + [False]):
        if v and s is None: s = y
        if not v and s is not None:
            if y - s > 60: runs.append([s, y])
            s = None
    cols = np.where(ph[runs[0][0]:runs[-1][1]].mean(0) > .1)[0]
    B[n] = {"s": [w, h], "x": [int(cols[0]), int(cols[-1]) + 1], "f": runs, "t": [int(v) for v in (x0, y0, x1 - x0, y1 - y0)]}; print(n, len(L), B[n])
# the teaser on a phone and the launch email carry the same poster. n: the picture's file; g, r: its own black and red;
# e: where the eyes sit in each face (the teaser's first face starts under the story's header, which stays put)
B["teaser"] = {"n": "sisters-teaser-1170", "s": [1170, 2532], "x": [0, 1170], "f": [[290, 609], [619, 973], [983, 1337]], "t": [81, 1493, 1008, 545], "g": "#010101", "r": "#db3f3b", "e": [.04, .46, .46]}
B["email"] = {"n": "email", "s": [1100, 2837], "x": [0, 1100], "f": [[0, 368], [379, 740], [751, 1112]], "t": [50, 1245, 1000, 542], "g": "#000", "r": "#ee2a31"}
A["bands"] = B; json.dump(A, open("sisters_outlines.json", "w"))
