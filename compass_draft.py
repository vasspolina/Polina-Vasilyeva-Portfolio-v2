"""The drafting kit of the Compass drawings (compass_scenes.py, compass_lines.py): flat drawings in the manner of OFFICE Kersten Geers David
Van Severen, which Polina gave as the reference. Sections, elevations and plans; what is cut is solid, what stands behind is faint, trees are
crinkled outlines with their branches showing. Shapes are kept as points, so a drawing can be bent with a page of a newspaper.
y runs up. The ground of every closed shape is the black of the page, so nothing shows through."""
import math, random
BG, INK = "#1f1e1d", "#fff"
OUT, FINE, HAIR = 1.3, .85, .62      # line weights in page units
pi = math.pi

def smooth(P, closed=False, n=7):
    """A curve through the points."""
    m = len(P); o = []
    g = (lambda i: P[i % m]) if closed else (lambda i: P[max(0, min(m-1, i))])
    for i in range(m if closed else m-1):
        a, b, c, d = g(i-1), g(i), g(i+1), g(i+2)
        for j in range(n):
            t = j/n; o.append(tuple(.5*(2*b[k]+(c[k]-a[k])*t+(2*a[k]-5*b[k]+4*c[k]-d[k])*t*t+(3*b[k]-a[k]-3*c[k]+d[k])*t**3) for k in (0, 1)))
    return o if closed else o+[P[-1]]
def arc(x, y, r, a=0, b=360, n=0, ry=None):
    n = n or max(8, int(abs(b-a)/9)); return [(x+r*math.cos(math.radians(a+(b-a)*i/n)), y+(ry or r)*math.sin(math.radians(a+(b-a)*i/n))) for i in range(n+1)]
def rr(x0, y0, x1, y1, r):
    return arc(x1-r, y1-r, r, 0, 90, 5)+arc(x0+r, y1-r, r, 90, 180, 5)+arc(x0+r, y0+r, r, 180, 270, 5)+arc(x1-r, y0+r, r, 270, 360, 5)

class Sheet:
    def __init__(s): s.ops = []
    def line(s, *runs, w=FINE, o=1): s.ops += [(r, False, "none", w, o) for r in runs]; return s
    def shape(s, P, w=FINE, o=1, fill=BG): s.ops.append((P, True, fill, w, o)); return s
    def solid(s, P): return s.shape(P, .3, 1, INK)
    def box(s, x0, y0, x1, y1, w=FINE, o=1, fill=BG): return s.shape([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], w, o, fill)
    def cut(s, x0, y0, x1, y1): return s.box(x0, y0, x1, y1, .3, 1, INK)
    def ring(s, x, y, r, w=FINE, o=1, fill="none"): return s.shape(arc(x, y, r)[:-1], w, o, fill)
    def raw(s, svg): s.ops.append(svg); return s
    def add(s, t, f=lambda p: p, dim=1):
        """another sheet, moved by f"""
        s.ops += [o if isinstance(o, str) else ([f(p) for p in o[0]], o[1], o[2], o[3], o[4]*dim) for o in t.ops]; return s
    def svg(s, to):
        """to: a point of the drawing on the page. Lines of one kind that follow each other become one path."""
        f = lambda v: f"{v:.1f}".rstrip("0").rstrip(".").replace("-0", "0") if abs(v) < .05 else f"{v:.1f}".removesuffix(".0")
        out, last = [], None
        for o in s.ops:
            if isinstance(o, str): out.append(o); last = None; continue
            P, closed, fill, w, op = o; q = []
            for p in P:
                x, y = to(p); t = f"{f(x)} {f(y)}"
                if not q or q[-1] != t: q.append(t)
            d = "M"+"L".join(q)+("Z" if closed else ""); k = (fill, w, round(op, 2))
            if fill == "none" and last == k: out[-1] = out[-1][:-3]+d+'"/>'; continue
            out.append(f'<path fill="{fill}"'+(f' stroke="{INK}" stroke-width="{w}"' if fill != INK else "")+(f' stroke-opacity="{k[2]:g}"' if op < 1 else "")+f' d="{d}"/>'); last = k if fill == "none" else None
        return "".join(out)

# ---------- trees ----------
def crinkle(P, leaf, R, closed=True):
    """The outline of leaves: a line that runs in and out along the curve P, now and then deep."""
    Q, left = [], 0
    for a, b in zip(P, P[1:]+(P[:1] if closed else [])):
        d = math.dist(a, b)
        while left < d: t = left/d; Q.append((a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t)); left += leaf*R.uniform(.55, 1.05)
        left -= d
    o = []; n = len(Q); notch = 0
    for i, p in enumerate(Q):                       # every step is a small round tuft, wider at its head than at its foot
        a, b = (Q[i-1], Q[(i+1) % n]) if closed else (Q[max(0, i-1)], Q[min(n-1, i+1)]); m = math.dist(a, b) or 1; tx, ty = (b[0]-a[0])/m, (b[1]-a[1])/m
        s = leaf*R.choice((.35, .5, .6, .8, 1)); h = s*R.uniform(.6, 1.1); k = -leaf*R.uniform(.1, .5)
        if R.random() < .1: k -= leaf*R.uniform(.8, 1.7)
        v = R.uniform(-.25, .25)*leaf
        for t, q in ((-.16*s, k), (-.42*s, k+h*.55), (-.3*s+v, k+h), (.28*s+v, k+h*R.uniform(.85, 1.1)), (.44*s, k+h*.5), (.2*s, k+.1*h)): o.append((p[0]+tx*t+ty*q, p[1]+ty*t-tx*q))
    return smooth(o, closed, 2)
def lobes(x, y, rx, ry, R, n):
    L = [(x, y, rx*.56, ry*.56)]; t0 = R.uniform(0, 2*pi)
    for i in range(n):
        t = t0+2*pi*i/n+R.uniform(-.25, .25); q = R.uniform(.52, .7); s = R.uniform(.26, .42); L.append((x+rx*q*math.cos(t), y+ry*q*math.sin(t), rx*s, ry*s))
    return L
def around(x, y, L, n=300):
    """The outline of all lobes together, seen from the middle."""
    o = []
    for i in range(n):
        c, s = math.cos(2*pi*i/n), math.sin(2*pi*i/n); best = 0
        for a, b, p, q in L:
            A = (c/p)**2+(s/q)**2; B = (c*(x-a)/p**2+s*(y-b)/q**2); C = ((x-a)/p)**2+((y-b)/q)**2-1; D = B*B-A*C
            if D > 0: best = max(best, (-B+math.sqrt(D))/A)
        o.append((x+c*best, y+s*best))
    return o
def tree(S, x, h, wide, seed, leaf=.2, foot=0, o=1, bare=.3, fill=BG, w=FINE):
    """A tree from the side: h high, its crown `wide` across, clear of leaves for `bare` of its height."""
    R = random.Random(seed); ry = h*(1-bare)/2; y = foot+h-ry; rx = wide/2; L = lobes(x, y, rx, ry, R, 8)
    S.shape(crinkle(around(x, y, L), leaf, R), w, o, fill)
    for a, b, p, q in L[1:]:
        t = math.degrees(math.atan2(b-y, a-x))+R.uniform(-50, 50); g = R.uniform(45, 95)
        S.line(crinkle(arc(a, b, p*.72, t-g, t+g, 30, q*.72), leaf*.85, R, False), w=HAIR, o=o*.55)
    limbs = []
    def limb(x0, y0, x1, y1, r0, r1, bend):
        m = ((x0+x1)/2+bend, (y0+y1)/2); C = smooth([(x0, y0), m, (x1, y1)], n=6); A, B = [], []; n = len(C)
        for i, p in enumerate(C):
            a, b = C[max(0, i-1)], C[min(n-1, i+1)]; d = math.dist(a, b) or 1; r = r0+(r1-r0)*i/(n-1); nx, ny = -(b[1]-a[1])/d*r, (b[0]-a[0])/d*r; A.append((p[0]+nx, p[1]+ny)); B.append((p[0]-nx, p[1]-ny))
        limbs.append(A+B[::-1])
    r = h*.019; lean = R.uniform(-.03, .03)*h; fy = foot+h*(bare+.08); fx = x+lean
    limb(x, foot, fx, fy, r*1.35, r*.85, lean*.2)
    up = sorted(L[1:], key=lambda q: -q[1])[:5]
    for a, b, p, q in up:
        ex, ey = fx+(a-fx)*.95, fy+(b-fy)*.95; limb(fx, fy-r*.4, ex, ey, r*.55, r*.06, (ex-fx)*-.12+R.uniform(-.02, .02)*h)
        for _ in range(5):
            t = R.uniform(.3, .92); sx, sy = fx+(ex-fx)*t, fy+(ey-fy)*t; S_ = R.choice((-1, 1)); S.line(smooth([(sx, sy), (sx+S_*h*.03, sy+h*.05), (sx+S_*h*R.uniform(.05, .09), sy+h*R.uniform(.07, .12))], n=4), w=HAIR, o=o*.8)
    for q in limbs: S.shape(q, w*1.6, o, fill)
    for q in limbs: S.ops.append((q, True, fill, 0, 1))
def tree_plan(S, x, y, r, seed, leaf=.2, o=1, fill="none", w=FINE):
    R = random.Random(seed); L = lobes(x, y, r, r, R, 9); S.shape(crinkle(around(x, y, L), leaf, R), w, o, fill)
    for a, b, p, q in L[1:]:
        t = math.degrees(math.atan2(b-y, a-x))+R.uniform(-30, 30); g = R.uniform(30, 70); S.line(crinkle(arc(a, b, p*.75, t-g, t+g, 30), leaf*.85, R, False), w=HAIR, o=o*.5)
    for i in range(7):
        t = 2*pi*i/7+R.uniform(-.3, .3); e = r*R.uniform(.35, .62); S.line([(x+.06*r*math.cos(t), y+.06*r*math.sin(t)), (x+e*.55*math.cos(t+.12), y+e*.55*math.sin(t+.12)), (x+e*math.cos(t), y+e*math.sin(t))], w=HAIR, o=o*.6)
    S.solid(arc(x, y, r*.055)[:-1])
def shrub(S, x0, x1, h, seed, leaf=.14, foot=0, o=1, fill=BG):
    R = random.Random(seed); m = max(2, int((x1-x0)/h)); P = []
    for i in range(m): a = x0+(x1-x0)*(i+.5)/m; P += arc(a, foot, (x1-x0)/m*.62, 155, 25, 12, h*R.uniform(.75, 1.05))
    S.shape([(x0, foot)]+crinkle(P, leaf, R, False)+[(x1, foot)], FINE, o, fill)

# ---------- cars and street things, in metres ----------
def wheel(S, x, y, r, o=1, spokes=5):
    S.ring(x, y, r, FINE, o, BG).ring(x, y, r*.68, HAIR, o).ring(x, y, r*.16, HAIR, o)
    S.line(*[[(x+r*.16*math.cos(t+e), y+r*.16*math.sin(t+e)), (x+r*.66*math.cos(t+e*.45), y+r*.66*math.sin(t+e*.45))] for i in range(spokes) for t in [2*pi*i/spokes+.3] for e in (-.3, .3)], w=HAIR, o=o)
def car(S, x, y=0, face=1, o=1):
    """An estate car from the side, 4.5 m long; face -1 looks left."""
    T = Sheet(); q = lambda *P: [(a, b) for a, b in P]
    body = smooth(q((.02, .34), (.0, .62), (.1, .86), (.7, .95), (1.35, 1.04), (1.95, 1.42), (2.6, 1.5), (3.5, 1.46), (4.05, 1.3), (4.36, .98), (4.46, .8), (4.47, .42), (4.4, .3)), n=6)
    T.shape(body+[(3.99, .26)]+arc(3.6, .33, .39, 0, 180)+arc(.9, .33, .39, 0, 180)+[(.5, .26), (.08, .28)], OUT*.8)
    T.shape(smooth(q((1.5, 1.03), (2.03, 1.37), (2.6, 1.43), (3.45, 1.39), (3.98, 1.2), (4.1, 1.0)), n=6)+[(1.5, 1.0)], HAIR)
    T.line([(2.62, 1.43), (2.58, .3)], [(3.5, 1.39), (3.52, 1.0), (3.3, .68)], [(1.52, 1.0), (1.42, .8), (1.46, .3)], [(.1, .78), (1.4, .84), (4.42, .9)], [(1.32, .36), (3.18, .36)], w=HAIR)
    T.shape(rr(2.2, .87, 2.4, .91, .018), HAIR); T.shape(rr(3.2, .89, 3.4, .93, .018), HAIR); T.shape(smooth(q((.09, .8), (.3, .84), (.42, .76), (.12, .68)), True, 4), HAIR); T.shape(q((4.24, .98), (4.42, .84), (4.3, .78)), HAIR)
    T.shape(smooth(q((1.62, 1.02), (1.66, 1.13), (1.78, 1.14), (1.8, 1.02)), False, 4), HAIR)
    for a in (.9, 3.6): wheel(T, a, .33, .33)
    return S.add(T, lambda p: (x+(p[0] if face < 0 else 4.47-p[0]), y+p[1]), o)
def car_front(S, x, y=0, o=1):
    T = Sheet(); h = lambda P: P+[(-a, b) for a, b in P[::-1]]
    for s in (-1, 1): T.shape(rr(s*.72-.11, 0, s*.72+.11, .5, .04), HAIR)
    T.shape(h(smooth([(.0, 1.47), (-.45, 1.45), (-.62, 1.36), (-.78, .98), (-.88, .86), (-.9, .5), (-.86, .24), (-.6, .2)], n=5)[::1][::-1])[::1], OUT*.8)
    T.shape([(-.55, 1.35), (.55, 1.35), (.7, .98), (-.7, .98)], HAIR); T.line([(-.84, .84), (.84, .84)], [(-.45, .42), (.45, .42)], w=HAIR)
    for s in (-1, 1): T.shape([(s*.8, .78), (s*.5, .72), (s*.48, .6), (s*.82, .62)], HAIR); T.shape(rr(s*.98-.1, .94, s*.98+.1, 1.06, .04), HAIR)
    T.shape(rr(-.4, .58, .4, .74, .05), HAIR); T.line([(-.4, .66), (.4, .66)], w=HAIR); T.box(-.26, .33, .26, .44, HAIR)
    return S.add(T, lambda p: (x+p[0], y+p[1]), o)
def car_plan(S, x, y, turn=0, o=1):
    """From above, its nose to the left; x, y its middle."""
    T = Sheet(); m = lambda P: P+[(a, -b) for a, b in P[::-1]]
    T.shape(m(smooth([(-2.24, 0), (-2.2, .5), (-2.0, .8), (-1.5, .88), (1.6, .88), (2.1, .82), (2.22, .5), (2.23, 0)], n=5)), OUT*.8)
    T.shape(m([(-1.0, .0), (-.98, .4), (-.82, .72), (-.25, .62), (-.32, 0)]), HAIR); T.shape(m([(1.35, 0), (1.3, .6), (1.72, .68), (1.86, 0)]), HAIR); T.shape(rr(-.25, -.62, 1.3, .62, .08), HAIR)
    for s in (-1, 1):
        T.line([(-.75, s*.77), (-.15, s*.68), (1.28, s*.68), (1.62, s*.76)], [(.45, s*.68), (.45, s*.86)], [(-2.1, s*.4), (-1.05, s*.5)], w=HAIR); T.shape([(-.72, s*.88), (-.66, s*1.02), (-.54, s*1.02), (-.56, s*.88)], HAIR)
    c, n = math.cos(math.radians(turn)), math.sin(math.radians(turn)); return S.add(T, lambda p: (x+p[0]*c-p[1]*n, y+p[0]*n+p[1]*c), o)
def bike(S, x, y=0, face=1, o=1):
    T = Sheet()
    for a in (.34, 1.38): T.ring(a, .34, .34, HAIR).ring(a, .34, .31, .45).ring(a, .34, .03, HAIR); T.line(*[[(a, .34), (a+.31*math.cos(pi*i/7), .34+.31*math.sin(pi*i/7))] for i in range(14)], w=.25)
    T.line([(.34, .34), (.76, .3), (1.22, .78), (.62, .82), (.34, .34)], [(.76, .3), (.56, .96)], [(1.38, .34), (1.18, .92), (1.1, .98), (1.28, 1.02)], [(.46, .97), (.68, .98)], w=FINE); T.ring(.76, .3, .09, HAIR)
    return S.add(T, lambda p: (x+(p[0] if face > 0 else 1.72-p[0]), y+p[1]), o)
def chair(S, x, y=0, face=1, o=1):
    f = lambda *P: [(x+face*a, y+b) for a, b in P]
    S.line(f((0, .82), (.04, .45), (.42, .45)), f((.04, .45), (0, 0)), f((.4, .45), (.44, 0)), f((.03, .5), (.42, .48)), w=HAIR, o=o)
def table(S, x0, x1, y=0, h=.74, o=1):
    S.box(x0, y+h-.04, x1, y+h, HAIR, o); S.line([(x0+.08, y+h-.04), (x0+.08, y)], [(x1-.08, y+h-.04), (x1-.08, y)], w=HAIR, o=o)
def save(path_, S, to, x0, y0, x1, y1):
    """x0, y0, x1, y1: the edges of the sheet in the units of the drawing."""
    a, b = to((x0, y1)), to((x1, y0)); w, h = b[0]-a[0], b[1]-a[1]
    open(path_, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{a[0]:.1f} {a[1]:.1f} {w:.1f} {h:.1f}" stroke-linejoin="round" stroke-linecap="round">{S.svg(to)}</svg>'); return round(w), round(h)
