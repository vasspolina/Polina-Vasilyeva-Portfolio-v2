"""The can for the Dada wallpaper, cut out: assets/dada/wall-can-900.webp (from dada_posters.py) -> can-cut.webp.
Its silhouette is one drawn curve, so the edge holds still when it moves; rim and foot are turned metal. python3 dada_can.py"""
import os
import numpy as np
from PIL import Image, ImageDraw
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets/dada/")
im = Image.open(D + "wall-can-900.webp").convert("L"); W, H = im.size; S = 4; CX = 449.5
g = np.asarray(im).astype(float); yy, xx = np.mgrid[0:H, 0:W].astype(float); hx = np.abs(xx - CX)
def bez(*p): t = np.linspace(0, 1, 60)[:, None]; p = np.array(p, float); return (1-t)**3*p[0] + 3*(1-t)**2*t*p[1] + 3*(1-t)*t*t*p[2] + t**3*p[3]
# right half, from the middle of the lid to the middle of the foot (distance from the axis, height)
half = np.vstack([bez((0, 12), (190, 12), (343, 44), (343, 80)), bez((343, 80), (343, 92), (340, 100), (344, 116)), bez((344, 116), (354, 158), (425, 205), (425, 272)),
                  bez((425, 272), (425, 700), (425, 1100), (425, 1562)), bez((425, 1562), (425, 1602), (370, 1622), (324, 1640)), bez((324, 1640), (326, 1690), (230, 1739), (0, 1739))])
line = np.vstack([half + [CX, 0], (half * [-1, 1] + [CX, 0])[::-1]])
m = Image.new("L", (W*S, H*S), 0); ImageDraw.Draw(m).polygon([tuple(p) for p in (line + .5) * S], fill=255)
A = np.asarray(m.resize((W, H), Image.LANCZOS)).astype(float) / 255
arc = lambda y0, rx, ry: y0 + ry * (1 - np.sqrt(np.clip(1 - (hx / rx) ** 2, 0, 1)))      # an edge seen a little from above, or below
sm = lambda a, b, v: (lambda t: t*t*(3-2*t))(np.clip((v - a) / (b - a), 0, 1))
n = (xx - CX) / 343; gloss = 95 + 135*np.exp(-((n+.02)/.23)**2) + 80*np.exp(-((n+.68)/.12)**2) + 70*np.exp(-((n-.7)/.14)**2) - 50*n**2
# rim: a bright rolled lip between two dark lines
t = yy - arc(12, 343.5, 68); lip = np.clip(gloss * (.55 + .75*np.sin(np.clip(t / 22, 0, 1) * np.pi)), 14, 255)
k = sm(27, 23, t); g = g*(1-k) + lip*k; g *= 1 - .8*np.exp(-((t - 26) / 3) ** 2)
# foot: a dark step under the body, then a turned ring
u = yy - (1640 + 44*np.sqrt(np.clip(1 - (hx / 330) ** 2, 0, 1))*.8)
r = yy - (1739 - 99*(1 - np.sqrt(np.clip(1 - (hx / 325) ** 2, 0, 1)))); ring = np.clip(gloss * (.45 + .8*np.sin(np.clip((r + 40) / 40, 0, 1) * np.pi)), 14, 255)
k = sm(-1, 2, u); g = g*(1-k) + 30*k; k = sm(-42, -37, r) * sm(-1, 2, u); g = g*(1-k) + ring*k
g = np.where((yy > 1580) & (yy < 1640) & (hx > 322), np.minimum(g, 26), g)  # the cast shadow that touched the shoulder
g = np.where(A > .02, g, 30); x0, x1, y0, y1 = 24, 875, 12, 1740
Image.fromarray(np.dstack([g.clip(0, 255)]*3 + [A*255]).round().astype(np.uint8)[y0:y1, x0:x1]).save(D + "can-cut.webp", quality=90, exact=True)
print(x1 - x0, y1 - y0)
