"""The Arp neon in the Dada Lounge, Yale University Art Gallery, 2016, drawn in axonometry. python3 dada_axo.py

The outline is read off the installation photograph and squared up: the round DADA mark on the same wall gives the lens,
the wall's edges the vanishing point. The height (28 inches), the depth off the wall and the tube are estimates."""
import json, math
from axo import *

VP, F, HIGH = (392, 343), 627, 28
# the middle of the tube, in the photograph (magnified 14.44 across, 7.22 down, from 750, 235)
RAW = [(385,235),(403,190),(465,142),(545,112),(640,100),(735,104),(805,128),(826,165),(800,197),(745,203),(700,212),(693,232),(728,258),(800,282),(858,322),(893,380),(900,440),(880,498),(838,526),(790,512),(738,476),(682,444),(640,430),(622,448),(640,480),(680,528),(712,580),(698,614),(660,612),(622,570),(585,548),(540,550),(486,574),(425,614),(388,614),(382,592),(420,560),(480,515),(545,465),(580,428),(580,402),(550,390),(500,402),(440,440),(395,466),(350,456),(338,430),(372,390),(438,342),(484,294),(500,268),(478,256),(420,258),(393,252)]
def square(p):
    x, y = 750 + p[0] / 14.44, 235 + p[1] / 7.22; d = x - VP[0]
    return -F / d, (VP[1] - y) / d
Q = [square(p) for p in RAW]
x0, x1 = min(p[0] for p in Q), max(p[0] for p in Q); y0, y1 = min(p[1] for p in Q), max(p[1] for p in Q)
s = HIGH / (y1 - y0); Q = [((x - (x0 + x1) / 2) * s, (y - y0) * s + 14) for x, y in Q]
def smooth(P, n=8):
    out = []
    for i in range(len(P)):
        a, b, c, d = (P[(i + k) % len(P)] for k in (-1, 0, 1, 2))
        for j in range(n):
            t = j / n; out.append(tuple(.5 * (2*b[k] + (c[k]-a[k])*t + (2*a[k]-5*b[k]+4*c[k]-d[k])*t*t + (3*b[k]-a[k]-3*c[k]+d[k])*t**3) for k in (0, 1)))
    return out
C = smooth(Q)
for _ in range(3): C = [tuple(sum(C[(i + j) % len(C)][k] for j in range(-5, 6)) / 11 for k in (0, 1)) for i in range(len(C))]   # glass bends evenly
W = (x1 - x0) * s
if __name__ == "__main__":
    print("wide", round(W, 1), "high", HIGH)
    m = lambda p: f"{p[0]*10:.1f} {-p[1]*10:.1f}"
    json.dump({"d": "M" + "L".join(m(p) for p in C) + "Z", "w": round(W * 10), "h": HIGH * 10}, open("dada_neon.json", "w"))
    S = Sheet("assets/dada/", "axo")
    V, OFF, R = iso(12), 3, .32
    # the join is at the top left of the cap: both ends of the tube turn back to the wall there
    k = 3 * 8; tube = [C[(k + 3 + i) % len(C)] for i in range(len(C) - 5)]
    path = [(tube[0][0], tube[0][1], .9)] + [(x, y, OFF) for x, y in tube] + [(tube[-1][0], tube[-1][1], .9)]
    wall = box(-W/2 - 5, 0, -1, W/2 + 5, 14 + HIGH + 5, 0, name="wall")
    things = [wall]
    for i, (t) in enumerate((8.2, 15.5, 27, 34.5, 46)):
        x, y = C[int(t * 8) % len(C)]; things.append(rod((x, y, 0), (x, y, OFF - R - .02), .3))
    for e in (path[0], path[-1]): things.append(rod((e[0], e[1], 0), (e[0], e[1], .9), .5))
    things.append(pipe(path, R))
    S.save("neon", V, things)
