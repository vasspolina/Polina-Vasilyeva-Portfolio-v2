"""The hands for Mesmerize: the clasped hands of Adele Bloch-Bauer I by Gustav Klimt (1907),
drawn as single lines over the painting, with long almond nails added.

Coordinates: 1200 units are a quarter of the painting's width, from 46 % across and 20 % down.

  python3 mesmerize_klimt.py          full renders + hands.svg
  python3 mesmerize_klimt.py draft    half size, to $OUT
  python3 mesmerize_klimt.py flat     line preview only, to $OUT
"""
import json, os, sys
import cv2
import numpy as np
import mesmerize_neon as N
from mesmerize_nails import almond, centre, flat, render, resample, spline, svg

LINES = [
    # arm on the left: the outside, over the bent wrist to the fingers lying on it
    [(206, 806), (201, 740), (199, 670), (196, 590), (193, 510), (191, 440), (191, 385), (197, 350), (215, 325), (248, 304), (295, 287), (350, 274), (395, 268), (432, 266)],
    # the inside of that arm, under the wrist, along the first finger to its bend
    [(367, 806), (352, 755), (338, 700), (328, 640), (322, 580), (318, 520), (316, 472), (319, 444), (334, 433), (368, 431), (400, 427), (430, 423), (458, 425), (490, 433), (514, 446), (528, 472), (541, 495), (548, 507), (543, 528), (537, 550), (525, 565), (519, 582), (521, 600)],
    # underside of the first finger
    [(402, 449), (436, 453), (462, 463), (484, 484), (506, 504), (522, 521), (516, 548), (497, 577), (481, 604)],
    # second finger, over its knuckle
    [(566, 452), (574, 468), (583, 489), (583, 506), (576, 527), (573, 548), (563, 566), (549, 581), (543, 596)],
    # hand on the right: outside of the forearm, back of the hand, first finger
    [(842, 726), (800, 693), (762, 663), (735, 635), (716, 603), (705, 568), (699, 525), (696, 480), (695, 430), (698, 392), (698, 368), (690, 352), (672, 339), (656, 323), (646, 300), (631, 271), (611, 243), (602, 224), (588, 216), (565, 219), (540, 220), (500, 222), (452, 231)],
    # between first and second finger, down the back of the hand
    [(448, 243), (490, 240), (540, 240), (568, 246), (590, 251), (605, 265), (619, 294), (632, 325), (646, 352), (663, 379), (682, 413)],
    # second finger, knuckle, fold
    [(440, 265), (470, 270), (505, 272), (545, 281), (568, 287), (577, 299), (583, 322), (590, 344), (601, 357), (607, 373), (606, 389), (601, 402)],
    # knuckle of the hand below
    [(567, 338), (572, 365), (576, 390), (584, 405), (601, 413), (630, 421), (656, 429)],
    # little finger: above
    [(446, 384), (480, 382), (512, 387), (545, 389), (568, 399)],
    # little finger: below, then the inside of the right arm
    [(446, 410), (490, 416), (522, 424), (550, 434), (577, 446), (592, 460), (598, 480), (597, 502), (592, 527), (589, 560), (588, 600), (590, 635), (594, 666), (612, 693), (648, 727), (685, 760), (734, 808)],
]
# cuticle, tip, width
NAILS = [((456, 226), (372, 200), 19), ((455, 254), (368, 238), 21), ((452, 396), (364, 386), 22),
         ((502, 600), (459, 680), 22), ((534, 590), (512, 674), 21)]
GAP = 7.5


def draw():
    nails = []
    for c, t, w in NAILS:
        c, t = np.array(c, float), np.array(t, float); d = t - c; L = np.hypot(*d); d /= L
        nails.append(almond(L, w) @ np.array([d, [-d[1], d[0]]]) + c)
    lines = []
    for l in LINES:
        p = resample(spline(l), 1); w = np.exp(-.5 * (np.arange(-18, 19) / 6)**2); w /= w.sum()   # calm the hand
        q = np.vstack([2*p[0] - p[18:0:-1], p, 2*p[-1] - p[-2:-20:-1]])
        p = np.stack([np.convolve(q[:, i], w, 'valid') for i in (0, 1)], 1)
        near = np.array([max(cv2.pointPolygonTest(n.astype(np.float32), tuple(map(float, q)), True) for n in nails) > -GAP for q in p])
        cur = []
        for q, x in zip(p, near):
            if not x: cur.append(q)
            elif cur: lines.append(np.array(cur)); cur = []
        if cur: lines.append(np.array(cur))
    return [l for l in lines if len(l) > 14], nails


if __name__ == '__main__':
    raw = draw(); out = lambda f: os.path.join(N.OUT, f)
    (lines, nails), sz = centre(*raw)
    if 'flat' in sys.argv:
        k = 3
        flat(out('klimt-flat.png'), [([p * k for p in lines], False, (20,)*3), ([p * k for p in nails], True, (40, 30, 225))], sz * k, 13)
        json.dump([[np.round(p[::4], 1).tolist() for p in g] for g in raw], open(out('klimt.json'), 'w'), separators=(',', ':'))
        sys.exit()
    K = 3; lines, nails, sz = [p * K for p in lines], [p * K for p in nails], sz * K
    svg(out('hands.svg'), 'Two hands with long nails, after Gustav Klimt', [(lines, False, 'currentColor'), (nails, True, '#e11e28')], sz, 13)
    top = np.vstack(nails + lines); top = top[top[:, 0] > 0]; top = top[top[:, 1].argmin()]
    views = {'front': ((3200, 2000), (0, 0, 0, 5200, 1.0, 0, 0)), 'tall': ((1600, 2400), (0, 0, 0, 5200, .8, 0, 0))}
    render('hands', ([], lines), (nails, []), sz, 1640, views, top)
