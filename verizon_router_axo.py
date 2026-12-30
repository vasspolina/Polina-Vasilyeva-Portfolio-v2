"""Verizon guidelines, "On hardware": the router with the debossed checkmark, as a line drawing.

Measured off the photograph in the guidelines; 1 unit is 100 of its pixels. No real size is written down anywhere, so there is no
ruler, and the depth is an estimate: the top is taken as square, which puts the eye 8.4 degrees above it. The rows of holes lean and
the checkmark sits right of the middle by the same 1.6 degrees, so the whole thing is turned by that. The checkmark is the vector
of the design guidelines (verizon_guide.py).

    python3 verizon_router_axo.py               # writes assets/verizon/guide/axo-router.svg
"""
import math, os
from axo import *
from axo import _n, _skin
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "assets/verizon/guide")
R, H, TILT, TURN = 3.59, 7.79/math.cos(math.radians(8.4)), math.radians(8.4), 1.6       # half the width, height
N = 144
def outline(q, e=4):
    """The top: a square whose sides bow into its corners."""
    f = lambda t: math.copysign(abs(t)**(2/e), t)
    return [(R*q*f(math.cos(2*PI*i/N)), R*q*f(math.sin(2*PI*i/N))) for i in range(N)]
def ring(q, y): return [(x, y, -z) for x, z in outline(q)]
# scale of the outline, height: the rounded foot, the slanted base, the soft bend into the wall, the wall, which widens a hair to the top
def bend(a, c, b, n=8): return [tuple((1-t)**2*p+2*t*(1-t)*q+t*t*r for p, q, r in zip(a, c, b)) for t in (i/n for i in range(n+1))]
FOOT, BEND = bend((.755, 0), (.795, 0), (.819, .17), 5), bend((.941, .88), (.989, 1.16), (.991, 1.8), 10)
LEVELS = FOOT+BEND+[(1, H)]

def router():
    P = [ring(*l) for l in LEVELS]; F = []
    for a, b in zip(P, P[1:]):
        for f in _skin(a, b, 28): f[1] = [a is not P[0], True, b is not P[-1], True]; F.append(f)
    F += [[P[0][::-1], [False]*N, True, None, []], [P[-1], [False]*N, True, None, []]]
    o = Item(F, name="router")
    o.line([p for p in ring(*BEND[4])[N//2+9:N-8]], n=(0, 0, 1))                            # where the base turns in
    s, r = .323, .042                                                                                     # holes: spacing, radius
    for i in range(-10, 11):
        for j in range(-10, 11):
            x, z = i*s, j*s
            if (abs(x)/R)**4+(abs(z)/R)**4 < .955**4: o.patch([(x+a, H, z+b) for a, b in circle(r, n=16)], (0, 1, 0), INK)
    from verizon_guide import NEW
    h = .98; u = h/567; y = H-3.12/math.cos(TILT)
    v = [(0, 283), (88, 283), (176, 472), (396, 0), (484, 0), (220, 567), (132, 567)]                     # NEW, corner by corner
    assert NEW == "M0 283H88L176 472 396 0H484L220 567H132Z"
    o.patch([(a*u-242*u, y-b*u, R) for a, b in v], (0, 0, 1), W, INK)
    return o.moved(turn=TURN)

if __name__ == "__main__":
    k = 60; V = View((1, 0), (0, -math.cos(TILT)), (0, math.sin(TILT)), k); it = router()
    P = [V(p) for p in it.V]; x0, x1, y0, y1 = min(p[0] for p in P), max(p[0] for p in P), min(p[1] for p in P), max(p[1] for p in P)
    h = 806; w = h*1200/1402                     # the sheet keeps the shape of the photograph it stands in for
    open(D+"/axo-router.svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{_n((x0+x1-w)/2)} {_n((y0+y1-h)/2)} {_n(w)} {h}" stroke-linejoin="round" stroke-linecap="round">{draw(V, [it])}</svg>')
    print(x0, x1, y0, y1, w)
