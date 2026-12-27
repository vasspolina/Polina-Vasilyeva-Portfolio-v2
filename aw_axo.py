"""Alexander Wang bodywear, technical drawings: the packs and the display units as vector axonometry.

Two hands, after the OFFICE and Everything volumes designed by Joris Kritis: hairlines with solid black for whatever is
cut through, and a measured map of flat solids. Packs are plain: white for the white clothing, blue for the black. Everything is drawn from the sizes in
_mockup/aw/units.js, lineup.js and expand.js (one unit is one inch), hidden lines removed, nothing traced.
Words and numbers are live type on the page, so they keep one size on every screen.

    python3 aw_axo.py          # writes assets/alexander-wang/guide/axo-*.svg and aw_axo.json (sizes, places of the numbers)
    import aw_axo; aw_axo.packs("../", VER); aw_axo.units("../", VER)
"""
import json, math, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
D = "assets/alexander-wang/guide/"
INK, RED, BLUE, W = "#111", "#e0271d", "#0150b4", "#fff"
PI = math.pi

# ---------- projection ----------
class View:
    """Parallel projection. a, b, c: where one inch along x, y, z lands on the page, in inches, page y down."""
    def __init__(s, a, b, c, k):
        s.B, s.k = (a, b, c), k
        r, q = (a[0], b[0], c[0]), (a[1], b[1], c[1])
        v = (r[1]*q[2]-r[2]*q[1], r[2]*q[0]-r[0]*q[2], r[0]*q[1]-r[1]*q[0])
        s.v = v if v[1] > 0 else tuple(-t for t in v)   # towards the eye
    def __call__(s, p):
        a, b, c = s.B
        return (s.k*(p[0]*a[0]+p[1]*b[0]+p[2]*c[0]), s.k*(p[0]*a[1]+p[1]*b[1]+p[2]*c[1]))
C30, S30 = math.cos(PI/6), .5
def iso(k): return View((C30, -S30), (0, -1), (C30, S30), k)           # seen from the front left; one scale along all three axes
def plan(k, h=1): return View((1, 0), (0, -h), (0, 1), k)              # true plan, heights straight up the page

def hull(P):
    P = sorted(set((round(x, 3), round(y, 3)) for x, y in P))
    if len(P) < 3: return P
    def half(Q):
        o = []
        for p in Q:
            while len(o) > 1 and (o[-1][0]-o[-2][0])*(p[1]-o[-2][1])-(o[-1][1]-o[-2][1])*(p[0]-o[-2][0]) <= 1e-6: o.pop()
            o.append(p)
        return o[:-1]
    return half(P)+half(P[::-1])
def n1(v): s = f"{v:.1f}"; return s[:-2] if s.endswith(".0") else s
def path(P, close=True): return "M"+"L".join(f"{n1(x)} {n1(y)}" for x, y in P)+("Z" if close else "")

# ---------- things ----------
class Item:
    """verts: the convex extent, for sorting. art: [(3D points, kind)], drawn in order. A style belongs to the whole item."""
    def __init__(s, verts, art, cls, foot=None): s.V, s.art, s.cls, s.foot = verts, art, cls, foot or [(1, 0), (0, 1)]
    def moved(s, dx=0, dy=0, dz=0, a=0):
        c, n = math.cos(a), math.sin(a); m = lambda p: (p[0]*c+p[2]*n+dx, p[1]+dy, -p[0]*n+p[2]*c+dz)
        art = [(tuple(m(q) for q in g[:3]) if k == "logo" else [m(q) for q in g], k, *r) for g, k, *r in s.art]
        return Item([m(p) for p in s.V], art, s.cls, [(x*c+z*n, -x*n+z*c) for x, z in s.foot])

FACES = ((0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5))
def cube(x0, y0, z0, x1, y1, z1): return [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
def boxf(V): return [([V[i] for i in f], "face") for f in FACES]
def box(x0, y0, z0, x1, y1, z1, cls="s", extra=()):
    V = cube(x0, y0, z0, x1, y1, z1); return Item(V, boxf(V)+list(extra), cls)
def slabbed(x0, y0, z0, x1, y1, z1, cut, cls="s"):
    """A box met by the section plane x = cut: gone before it, black where the plane goes through."""
    if x1 <= cut+.01: return []
    if x0 >= cut-.01: return [box(x0, y0, z0, x1, y1, z1, cls)]
    return [box(cut, y0, z0, x1, y1, z1, cls, [([(cut, y0, z0), (cut, y0, z1), (cut, y1, z1), (cut, y1, z0)], "cut")])]
def rod(a, b, r, cls="s", n=28):
    d = [q-p for p, q in zip(a, b)]; L = math.sqrt(sum(t*t for t in d)); d = [t/L for t in d]
    u = (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0); e = (d[1]*u[2]-d[2]*u[1], d[2]*u[0]-d[0]*u[2], d[0]*u[1]-d[1]*u[0]); m = math.sqrt(sum(t*t for t in e)); e = [t/m for t in e]
    f = (d[1]*e[2]-d[2]*e[1], d[2]*e[0]-d[0]*e[2], d[0]*e[1]-d[1]*e[0])
    ring = lambda c: [tuple(c[i]+r*(math.cos(t)*e[i]+math.sin(t)*f[i]) for i in range(3)) for t in (2*PI*j/n for j in range(n))]
    A, B = ring(a), ring(b); return Item(A+B, [(A+B, "hull"), (A, "cap"), (B, "cap")], cls)
def stadium(a, R, n=40): return [(a+R*math.cos(PI/2-i/n*PI), R*math.sin(PI/2-i/n*PI)) for i in range(n+1)]+[(-a+R*math.cos(-PI/2-i/n*PI), R*math.sin(-PI/2-i/n*PI)) for i in range(n+1)]
def prism(P, y0, y1, cls="s"):
    A, B = [(x, y0, z) for x, z in P], [(x, y1, z) for x, z in P]; return Item(A+B, [(A+B, "hull"), (B, "face*")], cls)
def rrect(w, d, r, n=6):
    o = []
    for sx, sz, t0 in ((1, 1, 0), (-1, 1, PI/2), (-1, -1, PI), (1, -1, 1.5*PI)):
        for i in range(n+1): t = t0+i/n*PI/2; o.append((sx*(w/2-r)+r*math.cos(t), sz*(d/2-r)+r*math.sin(t)))
    return o

# ---------- packs, at the sizes of the packaging brief; standing on y = 0, facing +z ----------
def cereal(cls="w"):
    z = 1.345; return box(-4.125, 0, -z, 4.125, 9.75, z, cls)
def brick(cls="w"):
    w, h, d = 2.725, 6.5, 1.35; return box(-w, 0, -d, w, h, d, cls, [([(-w+.1, h, z), (w-.1, h, z)], "line") for z in (-.35, .15)]+[([(s*w, h, d), (s*w, h-d, 0), (s*w, h, -d)], "side", (s, 0, 0)) for s in (-1, 1)])
def carton(cls="w"):
    a, h, r, f = 1.875, 7.75, 2.2, .55; V = cube(-a, 0, -a, a, h, a)
    art = boxf(V)
    for s in (-1, 1): art.append(([(s*a, h, a), (s*a, h, -a), (s*a, h+r, 0)], "face^", (s, .1, 0)))
    for s in (-1, 1): art.append(([(-a, h, s*a), (a, h, s*a), (a, h+r, 0), (-a, h+r, 0)], "face^", (0, a, s*r)))
    for s in (-1, 1): art += [([(s*a, h, a), (s*a, h+r*.5, 0), (s*a, h, -a)], "side", (s, .1, 0)), ([(s*a, h+r*.5, 0), (s*a, h+r, 0)], "side", (s, .1, 0))]
    fin = [(-a, h+r, 0), (a, h+r, 0), (a, h+r+f, 0), (-a, h+r+f, 0)]
    art.append((fin, "face^", (0, 0, 1))); return Item(V+fin, art, cls)
def pouch(cls="w"):
    """A zip bag leaning on its wire stand."""
    w, h, t, L = 4, 9.5, .5, .22; q = lambda x, y, z=0: (x, y*math.cos(L)+z*math.sin(L)+.02, -y*math.sin(L)+z*math.cos(L))
    side = [(-w+.12*math.sin(PI*i/10), h*i/10) for i in range(11)]; F = side+[(-x, y) for x, y in side[::-1]]
    front = [q(x, y, t*math.sin(PI*min(1, max(0, y/(h-1))))*.6) for x, y in F]; back = [q(x, y, -t*math.sin(PI*min(1, max(0, y/(h-1))))*.6) for x, y in F]
    st = [q(x, y, t+.35) for x, y in ((-1.1, 0), (-1.1, .8), (-.9, 1), (.9, 1), (1.1, .8), (1.1, 0))]
    art = [(front+back, "hull"), (front, "face*"), ([q(-w+.1, h-1), q(w-.1, h-1)], "line"), ([q(-w+.1, h-1.2), q(w-.1, h-1.2)], "line")]
    return Item(front+back, art, cls)
def tray(w=20, d=15, h=1.15, cls="r"):
    o, i = rrect(w, d, .85), rrect(w-1.5, d-1.5, .4)
    b = rrect(w-1.2, d-1.2, .45)
    return Item([(x, 0, z) for x, z in b]+[(x, .1, z) for x, z in o], [([(x, 0, z) for x, z in b]+[(x, h, z) for x, z in o], "hull"), ([(x, h, z) for x, z in o], "face*"), ([(x, .1, z) for x, z in i], "face*")], cls)
def bag(w, d, h, cls, logo):
    """Paper shopper: straight front, folded side, cord handles, the a on the front."""
    x, z = w/2, d/2; V = cube(-x, 0, -z, x, h, z)
    arc = lambda s: [(w*.2*(-1+i/6), h-1+(4.6 if w > 9 else 3.4)*math.sin(PI*i/12)**.7, s*z) for i in range(13)]
    art = [(arc(-1), "cord")]+boxf(V)+[([(-x+.35, h, -z+.35), (x-.35, h, -z+.35), (x-.35, h, z-.35), (-x+.35, h, z-.35)], "mouth"), (arc(1), "cord"),
          ((((-w*.33), h*.70, z), (w*.33, h*.70, z), (-w*.33, h*.70-w*.66, z)), "logo", logo)]
    return Item(V, art, cls)
def crate(w=16.6, d=8.5, h=4.9):
    t = .3; x, z = w/2, d/2; holes = []
    for s in (-1, 1):
        for i in range(2):
            for j in range(3): X, Y = s*(5.6+i*1.35), .75+j*1.32; holes.append(([(X-.45, Y, z), (X+.45, Y, z), (X+.45, Y+.95, z), (X-.45, Y+.95, z)], "mouth"))
    return [box(-x, 0, -z, x, .2, z, "b"), box(-x, 0, -z, x, h, -z+t, "b"), box(-x, 0, -z+t, -x+t, h, z-t, "b"), box(x-t, 0, -z+t, x, h, z-t, "b"),
            box(-x, 0, z-t, x, h, z, "b", holes+[(((-4.1, 3.35, z), (4.1, 3.35, z), (-4.1, 3.35-8.2, z)), "logo", "lockup-white")])]

# ---------- the case ----------
BW, BH, BD, BP, BB, HB = 48, 86, 30, 3.6, 19.5, 74.5     # width, height, depth, post, stock floor, underside of the header
S1, S2 = 34.2, 48.9
def posts(bx, sides=(-1, 1), y0=0, y1=BH, cut=-1e9):
    o = []
    for s in sides:
        for z in (-BP/2, -BD+BP/2):
            x = bx+s*(BW/2-BP/2)
            if x < cut: continue
            q = BP/2; g = [([(x+u, y0, z+q), (x+u, y1, z+q)], "side", (0, 0, 1)) for u in (-.95, 0, .95)]+[([(x-q, y0, z+u), (x-q, y1, z+u)], "side", (-1, 0, 0)) for u in (-.95, 0, .95)]
            o.append(box(x-q, y0, z-q, x+q, y1, z+q, "s", g))
    return o
def header(bx, dy=0, cut=None, logo="wordbody"):
    a, b = bx-BW/2+BP, bx+BW/2-BP; w = 25.5
    art = ((bx-w/2, (HB+BH)/2-.3+w*.0675, -.75), (bx+w/2, (HB+BH)/2-.3+w*.0675, -.75), (bx-w/2, (HB+BH)/2-.3+w*.0675-w, -.75))
    if cut is None: return [box(a, HB, -BD+.8, b, BH-.4, -.75, "s", [(art, "logo", logo)]).moved(dy=dy)]
    # through the section: front board, top, back, the light above the opening
    return slabbed(a, HB, -2.25, b, BH-.4, -.75, cut)+slabbed(a, BH-1.7, -BD+1.6, b, BH-.4, -2.25, cut)+slabbed(a, HB, -BD+.8, b, BH-.4, -BD+1.6, cut)+slabbed(a, HB+2.7, -BD+1.6, b, HB+3.7, -2.25, cut)
def base(bx, cut=None):
    a, b = bx-BW/2+BP, bx+BW/2-BP; v0, v1, y0, y1 = bx-11.5, bx+10.5, 2.4, 13.6; F = -.7
    vent = [([(v0, y0, F), (v1, y0, F), (v1, y1, F), (v0, y1, F)], "face")]+[([(v0, y0+(y1-y0)*i/8, F), (v1, y0+(y1-y0)*i/8, F)], "line") for i in range(1, 8)]+[([(bx-.5, y0, F), (bx-.5, y1, F)], "line"), ([(a, 14.1, F), (b, 14.1, F)], "line"), ([(v0, 0, F), (v0, 14.1, F)], "line"), ([(v1, 0, F), (v1, 14.1, F)], "line")]
    if cut is None: return [box(a, 0, -BD+.8, b, BB, F, "s", vent)]
    return slabbed(a, 0, F-1.4, b, BB, F, cut)+slabbed(a, BB-.9, -BD+1.6, b, BB, F-1.4, cut)+slabbed(a, 0, -BD+.8, b, BB, -BD+1.6, cut)+slabbed(a, 0, -BD+1.6, b, .6, F-1.4, cut)
def shelf(bx, y, cut=-1e9): return slabbed(bx-BW/2+BP-.6, y-1.1, -27.4, bx+BW/2-BP+.6, y, -2.85, cut)
def back(bx, cut=-1e9): return slabbed(bx-BW/2+BP, BB, -BD+.8, bx+BW/2-BP, HB, -BD+1.6, cut)
def glass(x): return [Item(cube(x-.1, BB, -BD+BP, x+.1, HB, -BP), [([(x, BB, -BD+BP), (x, HB, -BD+BP), (x, HB, -BP), (x, BB, -BP)], "pane")], "g")]
def rail(bx, cut=-1e9, dy=0):
    o = [rod((max(bx-BW/2+1.5, cut), 71.4+dy, -14), (bx+BW/2-1.5, 71.4+dy, -14), .5)]
    for i in range(11):
        x = bx+(i-5)*3.45
        if x < cut+.5: continue
        up, dn = [], []
        for j in range(17):
            t = j/8-1; X, a = t*8.1, abs(t); y = 67.4-3.6*a**1.25-.35*max(0, a-.8)/.2; up.append((X, y, 0)); dn.append((X, y-1.5+.55*a**3, 0))
        hook = [(0, 67.3, 0), (0, 68.7, 0)]+[(.98*math.cos(t), 70.4+.98*math.sin(t), 0) for t in (-PI/2+.6*k for k in range(0, 8))]
        h = Item(up+dn, [(up+dn[::-1], "face*"), (hook, "wire")], "s").moved(x, dy, -14, PI/2-.32); o.append(h)
    return o
def black(bx, y, i):
    """Which facings hold the black clothing: whole columns, front to back. y: 1 boxes, 2 cartons, 3 bags, 4 folded boxes."""
    return i in ({1: (1, 4), 2: (2, 3, 6, 7), 3: (1,), 4: (2,)} if bx < 0 else {1: (0, 3), 2: (0, 1, 4, 5, 8, 9), 3: (0, 2), 4: (1,)})[y]
def stock(bx, which, cut=-1e9, dy=0):
    """The packs as they stand in the case: boxes below, cartons on the first shelf, bags and folded boxes on the second."""
    o = []; put = lambda p, x, y, z, hw: o.append(p.moved(bx+x, y+dy, z)) if bx+x-hw > cut-.01 else o.extend(sl(p, x, y, z, hw))
    def sl(p, x, y, z, hw):      # a box on the plane itself is cut open
        if bx+x+hw <= cut+.3 or hw != 4.125: return []
        ys, zs = [q[1] for q in p.V], [q[2] for q in p.V]; return [box(cut, y+dy+min(ys), z+min(zs), bx+x+hw, y+dy+max(ys), z+max(zs), p.cls)]
    c = lambda y, i: "B" if black(bx, y, i) else "w"
    if 1 in which:
        for i in range(5):
            for k in range(8): put(cereal(c(1, i)), (i-2)*8.31, BB, -4.1-k*2.78, 4.125)
    if 2 in which:
        for i in range(10):
            for k in range(5): put(carton(c(2, i)), (i-4.5)*4.02, S1, -5.6-k*3.95, 1.875)
    if 3 in which:
        for i in range(3):
            for k in range(7): put(pouch(c(3, i)), -16.6+i*8.45, S2, -5.1-k*2.1, 4)
        for i in range(3):
            for k in range(7): put(brick(c(4, i)), 7.2+i*5.5, S2, -4.9-k*2.95, 2.725)
    return o

# ---------- drawing ----------
def order(V, items):
    """Back to front: for each pair that meets on the page, a plane between them says which one is nearer the eye."""
    n = len(items); bb = []
    for it in items:
        P = [V(p) for p in it.V]; bb.append((min(p[0] for p in P), min(p[1] for p in P), max(p[0] for p in P), max(p[1] for p in P)))
    after = [[] for _ in range(n)]; deg = [0]*n
    for i in range(n):
        for j in range(i):
            a, b = bb[i], bb[j]
            if a[2] <= b[0]+.05 or b[2] <= a[0]+.05 or a[3] <= b[1]+.05 or b[3] <= a[1]+.05: continue
            best = None
            for ax in [(0, 1, 0)]+[(x, 0, z) for x, z in items[i].foot+items[j].foot]:
                d = sum(p*q for p, q in zip(ax, V.v))
                if abs(d) < 1e-6: continue
                p, q = [sum(s*t for s, t in zip(ax, u)) for u in items[i].V], [sum(s*t for s, t in zip(ax, u)) for u in items[j].V]
                for gap, near in ((min(p)-max(q), i), (min(q)-max(p), j)):
                    if d < 0: near = i+j-near
                    if best is None or gap > best[0]+1e-6: best = (gap, near)
            near = best[1]; far = i+j-near; after[far].append(near); deg[near] += 1
    depth = [sum(sum(p*q for p, q in zip(u, V.v)) for u in it.V)/len(it.V) for it in items]
    out, left = [], set(range(n))
    while left:
        i = min(left, key=lambda t: (max(deg[t], 0), depth[t])); left.remove(i); out.append(items[i])
        for j in after[i]: deg[j] -= 1
    return out

def logo(n):
    if n == "wordbody": n = "bodywear-red"
    f = os.path.join(HERE, D, ("bodywear" if n == "bodywear-red" else n)+".svg"); s = open(f).read()
    return re.sub(r"<svg[^>]*>|</svg>", "", s)
STYLE = {  # fill, line, width
    "s": (W, INK, .9), "k": (INK, W, .6), "w": (W, INK, .6), "r": (RED, W, .7), "R": (RED, W, .7), "b": (BLUE, W, .7), "B": (BLUE, W, .6), "g": ("none", INK, .5), "f": (INK, INK, .9)}
def draw(V, items, sort=True):
    o = []
    for it in (order(V, items) if sort else items):
        fill, line, w = STYLE[it.cls]; F, L = [], []     # faces and lines of one item: faces keep their order
        def flush():
            if L: o.append(f'<path fill="none" stroke="{line}" stroke-width="{w*.62:.2f}" d="{"".join(L)}"/>'); L.clear()
        cen = [sum(p[i] for p in it.V)/len(it.V) for i in range(3)]
        for g, k, *r in it.art:
            P = [V(p) for p in g]
            if k in ("face", "face^", "side"):
                if k == "face":
                    a, b, c = g[0], g[1], g[2]; u, v = [b[i]-a[i] for i in range(3)], [c[i]-a[i] for i in range(3)]
                    N = (u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0]); m = [sum(p[i] for p in g)/len(g)-cen[i] for i in range(3)]
                    s = sum(p*q for p, q in zip(N, m)); N = N if s > 0 else tuple(-t for t in N)
                else: N = r[0]
                if sum(p*q for p, q in zip(N, V.v)) <= 1e-6: continue
            if k in ("line", "side"): L.append(path(P, False)); continue
            flush()
            if k == "logo":
                a, b, c = P; m = [(b[0]-a[0])/1000, (b[1]-a[1])/1000, (c[0]-a[0])/1000, (c[1]-a[1])/1000]
                o.append(f'<g transform="matrix({" ".join(f"{t:.5f}" for t in m)} {n1(a[0])} {n1(a[1])})"><use href="#{r[0]}"/></g>'); continue
            if k == "hull": P = hull(P)
            if k == "cap":
                if len(P) and abs(sum((P[i][0]*P[i-1][1]-P[i-1][0]*P[i][1]) for i in range(len(P)))) < .5: continue
                mid = [sum(q[i] for q in g)/len(g)-cen[i] for i in range(3)]
                if sum(p*q for p, q in zip(mid, V.v)) <= 0: continue
            if k == "wire": o.append(f'<path fill="none" stroke="{line}" stroke-width="{w*.7:.2f}" d="{path(P, False)}"/>'); continue
            if k == "cord": o.append(f'<path fill="none" stroke="{fill}" stroke-width="{V.k*.2:.1f}" stroke-linecap="round" stroke-linejoin="round" d="{path(P, False)}"/>'); continue
            f2, l2, w2 = {"cut": (INK, INK, w), "mouth": (W, W, w*.8), "pane": ("none", INK, w)}.get(k, (fill, line, w))
            o.append(f'<path fill="{f2}" stroke="{l2}" stroke-width="{w2:.2f}" d="{path(P)}"/>')
        flush()
    # neighbours in one style become one group
    out, last = [], None
    for s in o:
        m = re.match(r'<path (fill="[^"]*" stroke="[^"]*" stroke-width="[^"]*") d="([^"]*)"/>$', s)
        if not m:
            if last: out.append("</g>"); last = None
            out.append(s); continue
        if m[1] != last:
            if last: out.append("</g>")
            out.append(f"<g {m[1]}>"); last = m[1]
        out.append(f'<path d="{m[2]}"/>')
    if last: out.append("</g>")
    return "".join(out)
def dash(V, *segs, c=INK): return f'<path fill="none" stroke="{c}" stroke-width=".6" stroke-dasharray="1.5 3.5" d="{"".join(path([V(p) for p in s], False) for s in segs)}"/>'

NOTES = {}
def save(name, body, box_, V=None, marks=(), scale=None):
    x0, y0, x1, y1 = box_; w, h = x1-x0, y1-y0
    defs = "".join(f'<g id="{n}">{logo(n)}</g>' for n in sorted(set(re.findall(r'<use href="#([^"]+)"', body)))); defs = defs and f"<defs>{defs}</defs>"
    open(os.path.join(HERE, D, f"axo-{name}.svg"), "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{n1(x0)} {n1(y0)} {n1(w)} {n1(h)}" stroke-linejoin="round">{defs}{body}</svg>')
    NOTES[name] = {"w": round(w), "h": round(h), "k": round((V.k if V else scale)/w*100, 4), "marks": [[n, round((x-x0)/w*100, 2), round((y-y0)/h*100, 2)] for n, (x, y) in marks]}
    print(name, round(w), round(h), os.path.getsize(os.path.join(HERE, D, f"axo-{name}.svg"))//1024, "KB")
def near(V, p, dx=-13, dy=0): x, y = V(p); return x+dx, y+dy
def beside(V, it, left=True, at=.5, off=14):
    """A clear place next to a pack."""
    P = [V(q) for q in it.V]; x, y = [p[0] for p in P], [p[1] for p in P]; return (min(x)-off if left else max(x)+off, min(y)+(max(y)-min(y))*at)
def extent(V, items, m=6):
    P = [V(q) for it in items for g, *_ in it.art for q in g[:2 if _[0] == "logo" else None]]; return (min(p[0] for p in P)-m, min(p[1] for p in P)-m, max(p[0] for p in P)+m, max(p[1] for p in P)+m)

# ---------- sheets ----------
def sheet_map():
    """Everything the bodywear ships in, on ground ruled every five inches."""
    V = plan(12.5); X0, X1, Z0, Z1 = -55, 55, -30, 22.5
    g = lambda i, ax: path([V((i, 0, Z0)), V((i, 0, Z1))] if ax else [V((X0, 0, i)), V((X1, 0, i))], False)
    thin = "".join(g(i, 1) for i in range(-55, 56, 5) if i)+"".join(g(i, 0) for i in range(-30, 21, 5) if i)
    body = f'<path fill="none" stroke="{INK}" stroke-width=".7" d="{thin}"/><path fill="none" stroke="{INK}" stroke-width="1.6" d="{g(0, 1)+g(0, 0)}"/>'
    T = lambda parts, x, z, a: [p.moved(x, 0, z, a) for p in parts]
    it = T([bag(11, 4.8, 13, "b", "amark-white")], -43, -6, .3)+T([bag(7, 3.4, 8.2, "R", "amark-white")], -34, 7, -.42)
    it += T([carton("w")], -24, -12, -.5)+T([carton("B")], -19.2, -9.6, -.18)+T([carton("w")], -21.4, 11.5, .62)
    it += T([cereal("w")], -9.5, -14.5, .46)+T([cereal("B")], -11.5, 12.8, -.24)
    it += T([brick("B")], -5, 3.2, .74)+T([brick("w")], 47.5, -12, -.35)
    it += T([pouch("w")], 47, 14.5, -.3)
    tr = [tray(25, 13.5)]+[p.moved(x, .1, z, a) for p, x, z, a in ((cereal("w"), -5.6, -2.9, .12), (brick("w"), -7.6, 2.6, .2), (pouch("B"), 2.4, 2.2, -.05), (carton("w"), 8.6, -1.5, -.4))]
    it += T(tr, 14.5, 9.5, -.16)
    cr = crate()+[carton("B" if x in (1, 2) else "w").moved(-6.06+x*4.04, .22, z) for z in (-2.02, 2.02) for x in range(4)]
    it += T(cr, 27.5, -12, .3)
    save("map", body+draw(V, it), (V((X0, 0, 0))[0], V((0, 0, Z0))[1], V((X1, 0, 0))[0], V((0, 0, Z1))[1]), V,
         [(2, beside(V, it[2], True)), (1, beside(V, it[5], False)), (4, beside(V, it[7], False, .25)), (3, beside(V, it[9], False))])

def sheet_case():
    V = iso(6.3); it = []
    for bx, sd in ((-24.1, (-1, 1)), (24.1, (1,))):
        it += posts(bx)+header(bx)+base(bx)+shelf(bx, S1)+shelf(bx, S2)+back(bx)+rail(bx)+stock(bx, (1, 2, 3))
        for s in sd: it += glass(bx+s*(BW/2-1.3))
    P = [V(p) for p in ((-48.1, 0, 0), (48.1, 0, 0))]
    save("case", draw(V, it), extent(V, it, 4), V, [(n, near(V, (-48.1, y+4, -BD))) for n, y in ((1, BB), (2, S1), (3, S2))]+[(4, near(V, (48.1, S2+4, 0), 13))])

def sheet_section():
    V = iso(6.3); c = 0; it = posts(0, cut=c)+header(0, cut=c)+base(0, cut=c)+shelf(0, S1, c)+shelf(0, S2, c)+back(0, c)+rail(0, c)+stock(0, (1, 2, 3), c)+glass(BW/2-1.3)
    slab = box(c, -1.6, -BD-9, BW/2+6, 0, 9, "s", [([(c, -1.6, -BD-9), (c, -1.6, 9), (c, 0, 9), (c, 0, -BD-9)], "cut")])
    save("section", draw(V, [slab]+it), extent(V, [slab]+it, 4), V, [(n, near(V, (c, y+3, -BD))) for n, y in ((1, BB), (2, S1), (4, S2))])

def sheet_exploded():
    V = iso(6.3); g1, g2, g3, g4 = 17, 36, 55, 66; dx = 38; it = []
    it += base(0)+stock(0, (1,))
    up = lambda L, dy, x=0: [p.moved(x, dy) for p in L]
    it += up(shelf(0, S1)+stock(0, (2,)), g1)+up(shelf(0, S2)+stock(0, (3,)), g2)+up(rail(0), g3)+header(0, g4)
    side = lambda s: up(posts(0, (s,))+glass(s*(BW/2-1.3)), 0, s*dx)
    it += side(-1)+side(1)
    a, F, K = BW/2-BP, -.75, -BD+.8
    lines = [[(x, BB, z), (x, HB+g4, z)] for x in (-a, a) for z in (F, K)]+[[(s*(a+dx), y, z), (s*a, y, z)] for s in (-1, 1) for y in (.2, BB) for z in (F,)]
    save("exploded", dash(V, *lines)+draw(V, it), extent(V, it, 4), V, [(n, near(V, (-a, y+3, -27), -26)) for n, y in ((1, BB), (2, S1+g1), (3, S2+g2))]+[(4, near(V, (a, S2+g2+4, -2), 24))])

def served(front, y, x, z, b):
    L = [cereal("B" if b == 0 else "w").moved(-2.9, .1, -2.95, .06), carton("B" if b == 1 else "w").moved(5.05, .1, -1.9, -.1), (brick("B" if b == 2 else "w").moved(.6, .1, 2.75, .04) if front else pouch("B" if b == 2 else "w").moved(.2, .1, 2.35, .03))]
    return [p.moved(x, y, z) for p in [tray()]+L]
def sheet_tiers():
    V = iso(4.7); a = 43; Y, R = (19, 36, 53), (53, 35, 17.6); r = R[0]-6; o = []; foot = []
    legs = [(x, s*r) for x in (-a, -a/3, a/3, a) for s in (-1, 1)]+[(s*(a+r*math.sin(t*PI/180)), r*math.cos(t*PI/180)) for s in (-1, 1) for t in (45, 90, 135)]
    legs.sort(key=lambda p: V.v[0]*p[0]+V.v[2]*p[1]); half = len(legs)//2
    ring = [V((x, 5.7, z)) for x, z in stadium(a, r+2.05)]; pipe = lambda: f'<path fill="none" stroke="{INK}" stroke-width="{V.k*1.9:.2f}" d="{path(ring)}"/><path fill="none" stroke="{W}" stroke-width="{V.k*1.9-1.5:.2f}" d="{path(ring)}"/>'
    def leg(x, z):
        n = math.hypot(x-max(-a, min(a, x)), z); ux, uz = (x-max(-a, min(a, x)))/n, z/n
        return [rod((x, 0, z), (x, .8, z), 1.3), rod((x, .8, z), (x, 13.8, z), .95), rod((x+ux*2.9, 8.9, z+uz*2.9), (x-ux*6, 8.9, z-uz*6), .95), box(x-1.45, 7.45, z-1.45, x+1.45, 10.35, z+1.45)]
    under = "".join(draw(V, leg(x, z), False) for x, z in legs[:half])+pipe()+"".join(draw(V, leg(x, z), False) for x, z in legs[half:])
    decks = draw(V, [prism(stadium(a, R[0]), Y[0]-5.2, Y[0]), prism(stadium(a, R[1]), Y[0], Y[1]), prism(stadium(a, R[2]), Y[1], Y[2])], False)
    z = [R[0]-9.4, R[1]-8.9, R[2]-8.7]; it = []
    for k in (2, 1, 0): it += [p for i in range(4) for p in served(i % 2, Y[k], (i-1.5)*21.6, z[k], (i+k) % 3)]
    full = [prism(stadium(a, q), 0, y) for q, y in zip(R, Y)]+it
    # every tier's front row stands before the tier above, so the rows are laid over the decks as they are
    save("tiers", under+decks+draw(V, it), extent(V, full, 4), V)

def sheet_tray():
    V = iso(21); it = [tray(), cereal("w").moved(-3.1, .1, -3.2, .05), brick("w").moved(-2.6, .1, 2.7, .1), carton("B").moved(5, .1, -.2, -.06)]
    save("tray", draw(V, it), extent(V, it, 4), V, [(1, beside(V, it[1], True, .3, 24)), (4, beside(V, it[2], True, .8, 24)), (2, beside(V, it[3], False, .3, 24))])

def sheet_plan():
    """The two cases cut above the second shelf, seen straight down."""
    k = 4.4; P = lambda p: (p[0]*k, p[1]*k); o = []
    rect = lambda x0, z0, x1, z1, f=W, s=INK, w=.7: o.append(f'<path fill="{f}" stroke="{s}" stroke-width="{w}" d="{path([P(p) for p in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))])}"/>')
    tone = lambda b: (BLUE, W, .4) if b else (W, INK, .4)
    for bx in (-24.1, 24.1):
        rect(bx-BW/2+BP-.6, -27.4, bx+BW/2-BP+.6, -2.85); rect(bx-BW/2+BP, -BD+.8, bx+BW/2-BP, -BD+1.6, INK)
        for i in range(3):
            for j in range(7): rect(bx-16.6+i*8.45-4, -5.1-j*2.1-1.1, bx-16.6+i*8.45+4, -5.1-j*2.1+.5, *tone(black(bx, 3, i)))
            for j in range(7): x = bx+7.2+i*5.5; rect(x-2.725, -4.9-j*2.95-1.35, x+2.725, -4.9-j*2.95+1.35, *tone(black(bx, 4, i)))
        for s in (-1, 1):
            for z in (-BP/2, -BD+BP/2): x = bx+s*(BW/2-BP/2); rect(x-BP/2, z-BP/2, x+BP/2, z+BP/2, INK, INK)
    for x in (-46.8, 0, 46.8): rect(x-.3, -BD+BP, x+.3, -BP, w=.5)
    save("plan", "".join(o), (-48.6*k, -BD*k-3, 48.6*k, 3), scale=k)

# ---------- page ----------
FR = "<i>1/2</i>"
KEY = {1: "Cereal Box", 2: f"{FR} Gallon Milk Carton", 3: "Polybag", 4: "Bralettes"}
def _bar(n, inches=0, step=0):
    """The scale: ticks at the drawing's own size, so it stays true at any width."""
    inches = inches or {"tray": 5}.get(n, 20); step = inches//5 or 1; k = NOTES_[n]["k"]; q = inches//step
    return f'<div class="axo-bar" style="width:{k*inches:.3f}%" aria-hidden="true">{"<i></i>"*(q+1)}<b>0</b><b>{inches}&#160;in</b></div>'
def _fig(r, ver, n, alt):
    d = NOTES_[n]; b = "".join(f'<b style="left:{x}%;top:{y}%">{t}</b>' for t, x, y in d["marks"])
    return f'<div class="axo-draw"><img src="{r}{D}axo-{n}.svg?v={ver}" width="{d["w"]}" height="{d["h"]}" alt="{alt}" loading="lazy" decoding="async"><span aria-hidden="true">{b}</span></div>'
def _key(ks, t=""): return f'<div class="axo-key">{f"<h4>{t}</h4>" if t else ""}<ol>'+"".join(f'<li><b>{k}</b><span>{KEY[k]}</span></li>' for k in ks)+"</ol></div>"
try: NOTES_ = json.load(open(os.path.join(HERE, "aw_axo.json")))
except FileNotFoundError: NOTES_ = {}
def packs(r, ver):
    return f"""<div class="axo axo-map"><link rel="stylesheet" href="{r}css/aw-axo.css?v={ver}"><div class="axo-scroll" tabindex="0" role="group" aria-label="Packs on a measured ground, scroll sideways"><figure>{_fig(r, ver, "map", "Axonometric plan on a five inch grid: a blue and a red shopping bag, milk cartons, cereal boxes, folded boxes and polybags in white and blue, a red tray and a blue crate of cartons")}</figure></div>{_key((1, 2, 3, 4))}</div>"""
def units(r, ver):
    """The three cases stand at one scale, each as wide as its drawing; the ruler over the first holds for all."""
    f = lambda n, t, alt, bar=False: f'<figure class="is-{n}" style="--w:{NOTES_[n]["w"]}">{_bar(n) if bar else ""}{_fig(r, ver, n, alt)}{f"<figcaption>{t}</figcaption>" if t else ""}</figure>'
    return f"""<div class="axo axo-units"><div class="axo-cases">{f("case", "Axonometry", "Axonometric line drawing of two coolers, plain white and blue packs on every shelf, bodywear in red on the headers", True)}
{f("section", "Section", "Sectional axonometry of one cooler, cut through the middle: header, shelves, base and floor in solid black")}
{f("exploded", "Exploded view", "One cooler taken apart along its axes: glass sides, base, two stocked shelves, rail with hangers, header")}</div>
<div class="axo-foot">{_key((1, 2, 3, 4))}<figure class="axo-plan">{_bar("plan")}{_fig(r, ver, "plan", "Plan of the two coolers above the second shelf, posts and back in solid black")}<figcaption>Plan</figcaption></figure></div>
<div class="axo-stands">{f("tiers", "", "Axonometric line drawing of the tiered platform on its pipe scaffold, white and blue packs on twelve red trays", True)}{f("tray", "", "Axonometric drawing of a red tray with a cereal box, a folded box in white and a milk carton in blue", True)}</div></div>"""

if __name__ == "__main__":
    for s in (sheet_map, sheet_case, sheet_section, sheet_exploded, sheet_tiers, sheet_tray, sheet_plan): s()
    json.dump(NOTES, open(os.path.join(HERE, "aw_axo.json"), "w"), indent=1)
