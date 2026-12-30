"""The Compass billboard on its building and the bus with the ad along its side, line drawings.

Parallel projection from below and from the left, the angle of the photograph (assets/compass/guide/billboards-2000.webp). The artwork is
the vector of the 2018 style guide. Everything is measured in the units of that artwork (1556 to a side) after the photograph was squared
up on it: the gap between the boards, the bands and windows behind and the turn of the building are read there; the depth of
the boards is an estimate. The mesh behind the boards is drawn as a plain wall, and the storeys and shops below it, which the photograph
does not show, are added in the bands of the tower. The second board is cut off
by the photograph and is drawn whole. The boards are black in the photograph, white here (the guide has both);
the ad on the bus is black. Only the ads are filled, the buildings are lines on whatever the page is.

    python3 compass_axo.py       writes assets/compass/guide/axo-billboard.svg, axo-bus.svg and axo.json
"""
import math, os
from axo import *
import compass_print
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "assets/compass/guide")
S = Sheet(D, "axo")
AZ, EL = math.radians(33), math.radians(20)
def below(k, az=AZ, el=EL):         # el under zero looks down
    s, c, q, e = math.sin(az), math.cos(az), math.sin(el), math.cos(el)
    v = View((c, s*q), (0, -e), (s, -c*q), k); v.v = (-s*e, -q, c*e); return v

A, GAP, DEEP, RIM = 1556, 464, 120, 14          # board, space between two, depth, frame around the artwork
B = A+2*RIM; TOP, X1 = B+26, 3*GAP+2*B-4*RIM    # the screen ends a little above the boards
def board(x):
    b = box(x, 0, 0, x+B, B, DEEP, name="board")
    b.line([(x+RIM, RIM, DEEP), (x+B-RIM, RIM, DEEP), (x+B-RIM, B-RIM, DEEP), (x+RIM, B-RIM, DEEP), (x+RIM, RIM, DEEP)], n=(0, 0, 1))
    return b.logo(D+"/billboard-lines.svg", (x+RIM, B-RIM, DEEP), (A, 0, 0), (0, -1, 0), (0, 0, 1))
F, BACK = 240, 700                              # a storey, the depth of the building that carries the boards
SHOP, SILL, HEAD = 380, 46, 96                  # the ground floor: its height, the plinth, the light over the doors
def carrier():
    """The building under the boards: a plain wall behind them, below it two storeys in the bands of the tower, then the shops under a canopy."""
    foot = -.5*F-2*F-SHOP; o = box(0, foot, -BACK, X1, TOP, 0, "glass", "carrier"); f, e = (0, 0, 1), (-1, 0, 0)
    o.F = [q for q in o.F if newell(q[0])[1] > -.9]          # it stands on the street, so nothing is seen of its underside
    o.V = [p for p in o.V if p != (X1, foot, -BACK)]
    for at, run, m, n in ((lambda a, y: (a, y, 0), X1, 10, f), (lambda a, y: (0, y, -a), BACK, 2, e)):
        w = run/m; R = lambda a, b, y, t: [at(a, y), at(b, y), at(b, t), at(a, t), at(a, y)]
        for i in range(2):
            t = -(i+.5)*F; b = t-.5*F
            o.line([at(0, t), at(run, t)], [at(0, b), at(run, b)], *[[at(a, b), at(a, t)] for j in range(m) for a in (j*w, j*w+w/3) if a], n=n)
        t = foot+SHOP-60
        for j in range(m):
            a, b, c = j*w+34, (j+1)*w-34, (j+.5)*w; door = n == f and j in (2, 7); y = foot if door else foot+SILL
            o.line(R(a, b, y, t), [at(a, t-HEAD), at(b, t-HEAD)], [at(c, y), at(c, t-HEAD if door else t)], n=n)
            if door: o.line(*[[at(c+q, foot+95), at(c+q, foot+165)] for q in (-16, 16)], n=n)
    return [o, box(0, foot+SHOP-34, 0, X1, foot+SHOP, 130, "glass", "canopy")]
def building():
    """White bands and dark bands of one height; in the dark ones a window, then a panel twice as wide. It starts where the wall hides it."""
    w, L, Z, lo, hi = 147, 6*441, 620, 6, 12; o = box(-L, lo*F, -Z, 0, hi*F, 0, "glass", "building"); f, e = (0, 0, 1), (1, 0, 0)
    for i in range(lo, hi):
        for y in (i*F, (i+.5)*F):
            if y > lo*F: o.line([(-L, y, 0), (0, y, 0)], n=f); o.line([(0, y, 0), (0, y, -Z)], n=e)
        for j in range(6): x = j*441-L; o.line(*[[(a, i*F, 0), (a, (i+.5)*F, 0)] for a in (x, x+w) if a > -L], n=f)
    v = below(1).v; m = (BACK-200)/v[2]                                  # pushed back along the line of sight, clear of the building in front
    return o.moved(dx=3270-m*v[0], dy=-m*v[1], dz=-220-m*v[2], turn=-63)
def hull(P):
    P = sorted(set(P)); turn = lambda a, b, c: (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]); half = []
    for Q in (P, P[::-1]):
        h = []
        for p in Q:
            while len(h) > 1 and turn(h[-2], h[-1], p) <= 0: h.pop()
            h.append(p)
        half += h[:-1]
    return half
def behind(V, item, front):
    """The lines of one transparent thing, cut away where others stand before it, so no white has to be laid under the drawing."""
    P = [V(p) for p in item.V]; x0, y0, x1, y1 = min(p[0] for p in P)-1, min(p[1] for p in P)-1, max(p[0] for p in P)+1, max(p[1] for p in P)+1; o = draw(V, [item])
    for i, f in enumerate(front):
        k = f"{item.name}-{i}"
        o = f'<clipPath id="{k}"><path clip-rule="evenodd" d="{path([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])}{path(hull([V(p) for p in f.V]))}"/></clipPath><g clip-path="url(#{k})">{o}</g>'
    return o
def billboard():
    open(D+"/billboard-lines.svg", "w").write(compass_print.original("billboards", False, ground=False))
    b = [board(GAP-RIM), board(2*GAP+B-3*RIM)]
    V = below(.36); wall, canopy = carrier()
    S.save("billboard", V, b, under=behind(V, building(), [wall, canopy]+b)+behind(V, wall, [canopy]+b)+draw(V, [canopy]))
    os.remove(D+"/billboard-lines.svg")
# The bus, in inches: a 40 foot low-floor New Flyer. Length, width, height, wheelbase and tyre are its usual figures; what is on the side is
# placed after the photograph (assets/compass/guide/bus-1080.webp), the front, which the photograph hardly shows, is simplified.
LONG, WIDE, HIGH, FLOOR, WHEEL, ARCH, AXLES = 489, 102, 121, 13, 19.5, 25.5, (86, 379)
FRONT = [(3, FLOOR), (0, 30), (1, 47), (12, 98), (17, 108), (27, 115.5), (42, HIGH-1), (60, HIGH)]
def coach():
    P = FRONT+[(LONG-5, HIGH), (LONG, HIGH-4), (LONG, FLOOR)]; o = extrude(P, -WIDE, 0, "xy", "glass", "bus"); f = (0, 0, 1)
    R = lambda x0, y0, x1, y1, r=3: [(x, y, 0) for x, y in rrect(x1-x0, y1-y0, r, 5, (x0+x1)/2, (y0+y1)/2)]
    shut = lambda Q: Q+Q[:1]; L = lambda *q: o.line(*q, n=f)
    def nose(i, *shapes):                                              # shapes on one of the flat faces of the front: (across, share of the height)
        (x0, y0), (x1, y1) = FRONT[i], FRONT[i+1]; n = unit((y0-y1, x1-x0, 0))
        o.line(*[[(x0+(x1-x0)*t, y0+(y1-y0)*t, -z) for z, t in q] for q in shapes], n=n)
    a, b = AD; m = WIDE/2; h = math.hypot(11, 51)
    L([(33, 117, 0), (LONG, 117, 0)], *[[(x, 117, 0), (x, HIGH, 0)] for x in (62, 170, 278, 386)])          # the roof and its seams
    L(shut([(9, 50, 0), (a-4, 50, 0), (a-4, 91, 0), (16.5, 91, 0)]), [(48, 50, 0), (48, 91, 0)], shut(R(53, 54, a-9, 87)))             # the driver's window
    L(shut(R(b+4, 50, LONG-34, 91)), *[[(x, 50, 0), (x, 91, 0)] for x in (b+4+(LONG-38-b)/3, b+4+(LONG-38-b)*2/3)], [(b+4, 78, 0), (LONG-34, 78, 0)])     # the last windows
    L(shut(R(LONG-68, 20, LONG-12, 44, 1)), *[[(LONG-68, y, 0), (LONG-12, y, 0)] for y in (24, 28, 32, 36, 40)])                       # the engine grille
    L([(4, 46, 0), (a, 46, 0)], [(b, 46, 0), (LONG, 46, 0)], [(50, FLOOR, 0), (50, 46, 0)], *[shut(R(x, 40.5, x+5, 43, .5)) for x in (54, 104, b+12, LONG-78)])
    nose(2, [(6, .07), (m, .07), (m, .97), (6, .97), (6, .07)], [(m, .07), (WIDE-6, .07), (WIDE-6, .97), (m, .97)])                    # the windscreen
    nose(4, [(14, .1), (WIDE-14, .1), (WIDE-14, .9), (14, .9), (14, .1)])                                                             # the destination sign
    for z in (12, 21, WIDE-21, WIDE-12): nose(1, [(z+3.6*math.cos(t*PI/16), .5+3.6/17*math.sin(t*PI/16)) for t in range(33)])          # the headlights
    return o
AD = (113.5, 311.5)
def bus():
    tmp = D+"/bus-lines.svg"; open(tmp, "w").write(compass_print.original("bus", True, ground=False)); V = below(2.7, math.radians(27), math.radians(-14))
    q = compass_print.json.load(open(os.path.join(HERE, "compass_outlines.json")))["ads"]["bus"]; a, b = AD; h = (b-a)*q["h"]/q["w"]; top = FLOOR+h
    ad = box(a, FLOOR, 0, b, top, .4, style("ink", "#000"), name="ad"); ad.logo(tmp, (a, top, .4), (b-a, 0, 0), (0, -1, 0), (0, 0, 1)); o = coach()
    ring = lambda x, r, z, t0=0, t1=2*PI, n=48: [(x+r*math.cos(t0+(t1-t0)*i/n), WHEEL+r*math.sin(t0+(t1-t0)*i/n), z) for i in range(n+1)]
    low = -math.asin((WHEEL-FLOOR)/ARCH); under = ""; wheels, holes, arcs = [], [], ""
    for x in AXLES:
        w = rod((x, WHEEL, -11), (x, WHEEL, -1), WHEEL, cls="glass", name=f"wheel{x}")
        w.line(*[ring(x, r, -1) for r in (12.5, 11, 4.5)], *[[(x+7.8*math.cos(k*PI/4)+1.3*math.cos(t*PI/8), WHEEL+7.8*math.sin(k*PI/4)+1.3*math.sin(t*PI/8), -1) for t in range(17)] for k in range(8)], n=(0, 0, 1)); wheels.append(w)
        arc = ring(x, ARCH, 0, low, PI-low); hole = Item([], name="arch"); hole.V = arc+[(arc[-1][0], FLOOR-.3, 0), (arc[0][0], FLOOR-.3, 0)]; holes.append(hole)
        arcs += f'<path fill="none" stroke="{INK}" stroke-width="{HAIR}" d="{path([V(p) for p in arc], False)}"/>'
    bumper = box(-5, FLOOR, -WIDE+2, 3, 27, -2, "glass", "bumper")
    mirrors = [box(-9, 58, z, -5, 76, z+8, "glass", f"mirror{i}") for i, z in enumerate((3, -WIDE-11))]
    arms = [pipe([(14, 100, z), (-7, 96, z+d), (-7, 76, z+d)], .5, name="arm") for z, d in ((-2, 9), (-WIDE+2, -9))]
    under = behind(V, o, holes+wheels+[bumper, *mirrors, ad])+"".join(behind(V, w, [ad]) for w in wheels)+arcs+behind(V, bumper, mirrors[:1])+draw(V, arms+mirrors)
    S.save("bus", V, [ad], under=under); os.remove(tmp)
if __name__ == "__main__": billboard(); bus(); import compass_black; compass_black.main()
