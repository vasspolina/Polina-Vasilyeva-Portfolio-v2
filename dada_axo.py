"""The Arp neon in the Dada Lounge, Yale University Art Gallery, 2016, drawn in axonometry. python3 dada_axo.py

The outline runs down the middle of the glass in the installation photograph, squared up: the round DADA mark on the same
wall gives the lens, the wall's edges the vanishing point. The two leads hang as they do there. The height (27 inches), the
depth off the wall, the tube, the stand-offs and the place of its two ends are estimates."""
import json, math
from axo import *

VP, F = (392, 343), 627      # the lens: kept for checking the outline against the photograph
# the middle of the glass, read off the photograph once its wall is squared up; 26 of these to an inch, the floor side down
RAW = [(205,240),(225,195),(275,155),(345,125),(420,112),(490,115),(560,130),(615,152),(650,185),(663,215),(650,245),(610,262),(565,272),(546,292),(560,318),(600,345),(650,380),(695,425),(725,475),(742,530),(745,590),(735,645),(712,685),(680,697),(640,675),(590,630),(540,590),(493,570),(466,585),(470,620),(495,665),(525,720),(545,775),(540,815),(515,825),(480,800),(445,760),(400,737),(350,742),(300,770),(255,805),(220,815),(200,795),(215,760),(260,715),(320,665),(380,615),(415,570),(415,530),(380,510),(330,520),(275,555),(225,582),(180,585),(152,555),(155,510),(185,460),(235,405),(290,355),(320,322),(305,300),(260,290),(220,275)]
U = 26; at = lambda u, v: (u / U - 17.005, 46 - v / U)
def smooth(P, n=8):
    out = []
    for i in range(len(P)):
        a, b, c, d = (P[(i + k) % len(P)] for k in (-1, 0, 1, 2))
        for j in range(n):
            t = j / n; out.append(tuple(.5 * (2*b[k] + (c[k]-a[k])*t + (2*a[k]-5*b[k]+4*c[k]-d[k])*t*t + (3*b[k]-a[k]-3*c[k]+d[k])*t**3) for k in (0, 1)))
    return out
def even(P, step=.12):    # points at equal distances along the closed line
    P = P + P[:1]; L = [0]
    for a, b in zip(P, P[1:]): L.append(L[-1] + math.dist(a, b))
    n = round(L[-1] / step); out = []; j = 0
    for i in range(n):
        t = i * L[-1] / n
        while L[j+1] < t: j += 1
        f = (t - L[j]) / ((L[j+1] - L[j]) or 1); out.append(tuple(P[j][k] + (P[j+1][k] - P[j][k]) * f for k in (0, 1)))
    return out
C = even(smooth([at(*p) for p in RAW]))
for _ in range(4): C = [tuple(sum(C[(i + j) % len(C)][k] for j in range(-6, 7)) / 13 for k in (0, 1)) for i in range(len(C))]   # glass bends evenly
C = even(C)
_x = [p[0] for p in C]; MID = (min(_x) + max(_x)) / 2; W = max(_x) - min(_x); LOW = min(p[1] for p in C); HIGH = max(p[1] for p in C) - LOW
near = lambda u, v: min(range(len(C)), key=lambda i: math.dist(C[i], at(u, v)))

def turned_view(k, yaw, pitch):
    """Parallel, but nearly face on, so that the outline keeps its shape."""
    a, b = math.radians(yaw), math.radians(pitch)
    return View((math.cos(a), -math.sin(a)*math.sin(b)), (0, -math.cos(b)), (math.sin(a), math.cos(a)*math.sin(b)), k)
def curve(P, n=14):       # an open line through 3D points
    P = [P[0]] + P + [P[-1]]; out = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        for j in range(n):
            t = j / n; out.append(tuple(.5 * (2*b[k] + (c[k]-a[k])*t + (2*a[k]-5*b[k]+4*c[k]-d[k])*t*t + (3*b[k]-a[k]-3*c[k]+d[k])*t**3) for k in range(3)))
    return out + [P[-1]]

def hull(P):
    P = sorted(set(P)); H = []
    for Q in (P, P[::-1]):
        h = []
        for q in Q:
            while len(h) > 1 and (h[-1][0]-h[-2][0])*(q[1]-h[-2][1]) - (h[-1][1]-h[-2][1])*(q[0]-h[-2][0]) <= 0: h.pop()
            h.append(q)
        H += h[:-1]
    return H
def collar(V, c, t, r, half):   # the clip of a stand-off, round the glass
    u = (-t[1], t[0], 0); ring = lambda d: [V(tuple(c[k] + t[k]*d + r*(math.cos(a)*u[k] + math.sin(a)*(k == 2)) for k in range(3))) for a in (2*PI*i/40 for i in range(40))]
    return f'<path fill="{"#fff"}" stroke="{INK}" stroke-width="{HAIR}" d="{path(hull(ring(-half) + ring(half)))}"/>'

if __name__ == "__main__":
    print("wide", round(W, 1), "high", round(HIGH, 1))
    m = lambda p: f"{(p[0]-MID)*10:.1f} {-(p[1]-LOW+14)*10:.1f}"
    json.dump({"d": "M" + "L".join(m(p) for p in C) + "Z", "w": round(W * 10), "h": round(HIGH * 10)}, open("dada_neon.json", "w"))
    S = Sheet("assets/dada/", "axo")
    V, OFF, R, B = turned_view(22, 25, 17), 3.2, .34, .6
    N = len(C); join = near(606, 263); gap = 11
    run = [C[(join + gap + i) % N] for i in range(N - 2*gap)]
    def back(p, q):       # an end of the glass: a round quarter bend from the line of the tube to the wall
        d = unit((p[0]-q[0], p[1]-q[1], 0)); o = []
        for i in range(1, 9):
            t = i / 8 * PI / 2; o.append((p[0] + d[0]*B*math.sin(t), p[1] + d[1]*B*math.sin(t), OFF - B*(1 - math.cos(t))))
        return o + [(o[-1][0], o[-1][1], 1.5)]
    A, Z = back(run[0], run[1]), back(run[-1], run[-2])
    tube = A[::-1] + [(x, y, OFF) for x, y in run] + Z
    low = LOW - 6
    wall = [extrude([(MID-W/2-3.5, low), (MID+W/2+3.5, low), (MID+W/2+3.5, LOW+HIGH+3.5), (MID-W/2-3.5, LOW+HIGH+3.5)], -.6, 0, "xy", name="wall")]
    feet, ties = [], ""
    for u, v in ((345,125), (652,188), (742,530), (680,697), (546,778), (205,800), (152,555)):
        i = near(u, v); x, y = C[i]
        feet += [rod((x, y, 0), (x, y, .22), .62), rod((x, y, .22), (x, y, OFF - R), .2)]
        ties += collar(V, (x, y, OFF), unit((C[(i+2) % N][0]-C[i-2][0], C[(i+2) % N][1]-C[i-2][1], 0)), R + .09, .2)
    # two leads: from the ends of the glass to the middle of the sign, then down the wall
    cx, cy = at(415, 300); leads = []; end = low + .2
    for (x, y, _), dx, sag in ((Z[-1], .4, 2.4), (A[-1], -.4, .6)):
        P = [(x, y, .5), (x-1.3, y-.5-sag*.2, .2), (x-3.6, y-1.5-sag, .2), (cx+.5+dx, cy-4.2-sag, .2), (cx+dx, cy-11, .2), (cx+dx*1.9, end, .2)]
        leads.append(pipe(curve(P), .1))
    boots = [rod((e[-1][0], e[-1][1], .5), (e[-1][0], e[-1][1], 1.75), .46) for e in (A, Z)]
    S.save("neon", V, wall + feet + leads + boots + [pipe(tube, R)], over=ties, sort=False)
