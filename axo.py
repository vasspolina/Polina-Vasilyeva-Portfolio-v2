"""Axonometric line drawings as clean vector files, built from real sizes. Standard library only.

    from axo import *
    V = iso(12)                                             # 12 page units to one inch, seen from the front left
    top = box(-18, 17.6, -6, 18, 18, 6, name="top")         # x0 y0 z0 x1 y1 z1
    S = Sheet("assets/lenka-ilic/", "axo")                  # writes axo-<name>.svg and axo.json
    S.save("bench", V, [top, ...], marks=[(1, (0, 18, 6))])
    S.figure("bench", alt="...", src="../assets/lenka-ilic/", ruler=10)   # HTML: drawing, ruler, live numbers

Space: x to the right along the front, y up, z towards the viewer. Things stand on y = 0.
Every solid is one Item. Items are sorted by finding a plane between each pair, so build an object from pieces that do
not pass through each other; a note is printed when two do.
"""
import json, math, os, re
INK, W, PI = "#111", "#fff", math.pi
HAIR, FINE = .9, .55          # outlines, and detail on a face; in page units at the size the drawing is shown

# ---------- vectors ----------
def sub(a, b): return tuple(p-q for p, q in zip(a, b))
def add(a, b, t=1): return tuple(p+q*t for p, q in zip(a, b))
def dot(a, b): return sum(p*q for p, q in zip(a, b))
def cross(a, b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def unit(a): m = math.sqrt(dot(a, a)) or 1; return tuple(t/m for t in a)
def newell(P):
    n = (0, 0, 0)
    for i in range(len(P)): n = add(n, cross(P[i-1], P[i]))
    return unit(n)

# ---------- views ----------
class View:
    """Parallel projection. a, b, c: where one inch along x, y, z lands on the page (page y runs down); k: page units to an inch."""
    def __init__(s, a, b, c, k):
        s.B, s.k = (a, b, c), k
        v = cross((a[0], b[0], c[0]), (a[1], b[1], c[1]))
        s.v = unit(v if v[1] > 1e-9 or (abs(v[1]) < 1e-9 and v[2] > 0) else tuple(-t for t in v))     # towards the eye
    def __call__(s, p):
        a, b, c = s.B; return (s.k*(p[0]*a[0]+p[1]*b[0]+p[2]*c[0]), s.k*(p[0]*a[1]+p[1]*b[1]+p[2]*c[1]))
C30, S30 = math.cos(PI/6), .5
def iso(k, side="left"):
    """Isometric: one scale along all three axes. side: which front corner the eye stands at."""
    return View((C30, -S30), (0, -1), (C30, S30), k) if side == "left" else View((C30, S30), (0, -1), (-C30, S30), k)
def plan_up(k, h=1): return View((1, 0), (0, -h), (0, 1), k)      # true plan with heights straight up: for things laid out on a grid; turn them a little
def plan(k): return View((1, 0), (0, 0), (0, 1), k)               # straight down
def front(k): return View((1, 0), (0, -1), (0, 0), k)
def side(k): v = View((0, 0), (0, -1), (-1, 0), k); v.v = (1, 0, 0); return v      # from the right

# ---------- styles ----------
STYLE = {"white": (W, INK), "black": (INK, W), "cut": (INK, INK), "glass": ("none", INK)}
def style(name, fill, line=W): STYLE[name] = (fill, line); return name      # a brand colour: solid fill, white edges

# ---------- solids ----------
class Item:
    """F: [points, soft edges (bool per edge i to i+1), cap?, style or None, holes]. V: extent for sorting. D: drawing on the faces."""
    def __init__(s, F, cls="white", axes=(), name=""):
        s.F, s.cls, s.axes, s.name, s.D, s.pipe, s.cuts = F, cls, list(axes), name, [], None, []
        s.V = [p for f in F for p in f[0]]
    # --- detail; n is the direction the face looks, so detail on a hidden face is left out
    def line(s, *segs, n, w=FINE, dash=None): s.D.append(("line", list(segs), n, w, dash)); return s
    def patch(s, P, n, fill=W, line=None): s.D.append(("patch", [P], n, fill, line)); return s
    def logo(s, svg, at, across, down, n, color=None):
        """An exact vector on a face. at: its top left corner; across, down: directions along the face; the length of
        across is the width of the logo in inches, its height follows from the file."""
        s.D.append(("logo", [[at, add(at, across), add(at, unit(down))]], n, svg, color)); return s
    def moved(s, dx=0, dy=0, dz=0, turn=0):
        """turn: degrees around the upright axis through 0, before the move. Plus turns the front to the right."""
        c, q = math.cos(turn*PI/180), math.sin(turn*PI/180)
        r = lambda p: (p[0]*c+p[2]*q, p[1], -p[0]*q+p[2]*c); m = lambda p: add(r(p), (dx, dy, dz))
        o = Item([[[m(p) for p in f[0]], f[1], f[2], f[3], [[m(p) for p in h] for h in f[4]]] for f in s.F], s.cls, [r(a) for a in s.axes], s.name)
        o.D = [(k, [[m(p) for p in g] for g in G], r(n), *R) for k, G, n, *R in s.D]; o.pipe = s.pipe and (s.pipe[0], [m(p) for p in s.pipe[1]])
        if o.pipe: o.V = o.pipe[1]
        o.cuts = [(r(n), m(p)) for n, p in s.cuts]
        return o
def group(items, **k): return [i.moved(**k) for i in items]

def loft(A, B, cls="white", name="", holes=((), ()), soft=28):
    """A skin between two rings with the same number of points, closed at both ends. Corners flatter than `soft` degrees
    are curves and get no line, only their silhouette."""
    ax = sub([sum(p[i] for p in B)/len(B) for i in range(3)], [sum(p[i] for p in A)/len(A) for i in range(3)])
    if dot(newell(A), ax) < 0: A, B = A[::-1], B[::-1]
    F = _skin(A, B, soft)
    for a, b in zip(*holes):
        if dot(newell(a), ax) > 0: a, b = a[::-1], b[::-1]
        F += _skin(a, b, soft)
    F += [[list(A)[::-1], [False]*len(A), True, None, [list(h) for h in holes[0]]], [list(B), [False]*len(B), True, None, [list(h) for h in holes[1]]]]
    e = unit(sub(A[1], A[0])); n = newell(A)
    return Item(F, cls, [n, e, cross(n, e)], name)
def _skin(A, B, soft):
    n = len(A); N = [newell([A[i], A[(i+1) % n], B[(i+1) % n], B[i]]) for i in range(n)]
    s = [dot(N[i-1], N[i]) > math.cos(soft*PI/180) for i in range(n)]      # is the edge at point i a curve?
    return [[[A[i], A[(i+1) % n], B[(i+1) % n], B[i]], [False, s[(i+1) % n], False, s[i]], False, None, []] for i in range(n)]
def _at(plane, d): return {"xy": lambda p: (p[0], p[1], d), "xz": lambda p: (p[0], d, p[1]), "zy": lambda p: (d, p[1], p[0])}[plane]
def extrude(P, d0, d1, plane="xy", cls="white", name="", holes=()):
    """A flat outline given thickness. plane: "xy" drawn on the front, "xz" on the floor, "zy" on the side; d0 to d1 along the third
    axis. The outline may be hollowed or curved, and holes go right through."""
    f, g = _at(plane, d0), _at(plane, d1)
    return loft([f(p) for p in P], [g(p) for p in P], cls, name, ([[f(p) for p in h] for h in holes], [[g(p) for p in h] for h in holes]))
def box(x0, y0, z0, x1, y1, z1, cls="white", name=""): return extrude([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], y0, y1, "xz", cls, name)
def tray(P, inner, y0, y1, t, cls="white", name=""):
    """An open box folded from one piece, no joints at the corners: floor outline P, the outline inside the walls, floor thickness t.
    For an empty one; to stand things in it, build it from five boards."""
    R = lambda Q, y: [(x, y, z) for x, z in (Q if newell([(x, 0, z) for x, z in Q])[1] > 0 else Q[::-1])]
    A, B, a, b = R(P, y0), R(P, y1), R(inner, y0+t)[::-1], R(inner, y1)[::-1]
    F = _skin(A, B, 28)+_skin(a, b, 28)+[[a[::-1], [False]*len(a), False, None, []], [A[::-1], [False]*len(A), True, None, []], [B, [False]*len(B), True, None, [b]]]
    return Item(F, cls, [(0, 1, 0)]+[unit(sub(A[1], A[0]))], name)
def rod(a, b, r, r2=None, cls="white", name="", n=48):
    """A round bar between two points; r2 makes a cone."""
    d = unit(sub(b, a)); e = unit(cross(d, (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0))); f = cross(d, e)
    ring = lambda c, q: [add(add(c, e, q*math.cos(2*PI*i/n)), f, q*math.sin(2*PI*i/n)) for i in range(n)]
    return loft(ring(a, r), ring(b, r if r2 is None else max(r2, 1e-3)), cls, name)
def turned(profile, cls="white", name="", x=0, z=0, wall=0, n=48):
    """Something round, as on a lathe: [(radius, height), ...] from the bottom up. A ring is drawn at each change. wall: thickness,
    for a thing open through the middle (shade, cup, tube); give a cup its floor as a thin solid of its own. Returns a list."""
    R = lambda r, y: [(px, y, pz) for px, pz in circle(max(r, 1e-3), x, z, n)]
    return [loft(R(*a), R(*b), cls, name, ([R(a[0]-wall, a[1])], [R(b[0]-wall, b[1])]) if wall else ((), ())) for a, b in zip(profile, profile[1:]) if b[1]-a[1] > 1e-6]
def pipe(P, r, cls="white", name=""):
    """A bent bar, cord or handle along 3D points; r: its radius."""
    o = Item([], cls, (), name); o.pipe, o.V = (r, [tuple(p) for p in P]), [tuple(p) for p in P]; return o
def rrect(w, d, r, n=8, x=0, y=0):
    """Outline of a rounded rectangle around (x, y). r: one radius, or four: ++, -+, --, +- (a hang tab: (r, r, 0, 0))."""
    o = []; q = r if isinstance(r, (tuple, list)) else (r,)*4
    for r, sx, sy, t0 in zip(q, (1, -1, -1, 1), (1, 1, -1, -1), (0, PI/2, PI, 1.5*PI)):
        o += [(x+sx*w/2, y+sy*d/2)] if r <= 0 else [(x+sx*(w/2-r)+r*math.cos(t0+i/n*PI/2), y+sy*(d/2-r)+r*math.sin(t0+i/n*PI/2)) for i in range(n+1)]
    return o
def circle(r, x=0, y=0, n=48): return [(x+r*math.cos(2*PI*i/n), y+r*math.sin(2*PI*i/n)) for i in range(n)]

# ---------- section ----------
def cut(V, items, axis, at):
    """Slice everything at axis ("x", "y", "z") = at, take away the side nearer the eye, fill what was cut in solid black."""
    i = "xyz".index(axis); keep = -1 if V.v[i] > 0 else 1; ins = lambda p: (p[i]-at)*keep >= -1e-7
    n = tuple(-keep if j == i else 0 for j in range(3)); out = []
    for it in items:
        k = [ins(p) for p in it.V]
        if all(k): out.append(it); continue
        if not any(k): continue
        if it.pipe:
            R = [[]]
            for a, b in zip(it.pipe[1], it.pipe[1][1:]+[None]):
                if ins(a): R[-1].append(a)
                if b and ins(a) != ins(b): R[-1].append(add(a, sub(b, a), (at-a[i])/(b[i]-a[i])))
                if b and ins(a) and not ins(b): R.append([])
            out += [pipe(r, it.pipe[0], it.cls, it.name) for r in R if len(r) > 1]; continue
        F, seg = [], []
        for P, soft, cap, st, holes in it.F:
            Q, sf, X = _clip(P, soft, ins, i, at); H = [_clip(h, [False]*len(h), ins, i, at) for h in holes]
            X = sorted(X+[x for h in H for x in h[2]], key=lambda p: [round(t, 5) for t in p]); seg += list(zip(X[::2], X[1::2]))
            if len(Q) > 2: F.append([Q, sf, cap, st, [h[0] for h in H if len(h[0]) > 2]])
        L = _loops(seg)
        if L:
            L.sort(key=lambda P: -_span(P)); holes = [P for P in L[1:] if _inside(P[0], L[0], i)]
            F += [[P if dot(newell(P), n) > 0 else P[::-1], [False]*len(P), True, "cut", holes if P is L[0] else []] for P in L if P not in holes]
        o = Item(F, it.cls, it.axes+[n], it.name); o.D = [d for d in it.D if all(ins(p) for g in d[1] for p in g)]
        o.cuts = it.cuts+[(n, tuple(at if j == i else 0 for j in range(3)))]; out.append(o)
    return out
def _clip(P, soft, ins, i, at):
    Q, sf, X = [], [], []
    for j in range(len(P)):
        a, b = P[j], P[(j+1) % len(P)]; x = None
        if ins(a) != ins(b): x = add(a, sub(b, a), (at-a[i])/(b[i]-a[i])); X.append(x)
        if ins(a): Q.append(a); sf.append(soft[j])
        if x: Q.append(x); sf.append(soft[j] if not ins(a) else False)
    return Q, sf, X
def _key(p): return tuple(round(t, 4)+0. for t in p)
def _loops(seg):
    seg = [s for s in seg if _key(s[0]) != _key(s[1])]; L = []
    while seg:
        a, b = seg.pop(); P = [a, b]
        while True:
            j = next((j for j, s in enumerate(seg) if _key(P[-1]) in (_key(s[0]), _key(s[1]))), None)
            if j is None: break
            s = seg.pop(j); P.append(s[1] if _key(s[0]) == _key(P[-1]) else s[0])
        if _key(P[0]) == _key(P[-1]): P.pop()
        if len(P) > 2: L.append(P)
    return L
def _span(P): return sum(max(p[j] for p in P)-min(p[j] for p in P) for j in range(3))
def _inside(p, P, i):
    u, v = [j for j in range(3) if j != i]; c = False
    for a, b in zip(P, P[1:]+P[:1]):
        if (a[v] > p[v]) != (b[v] > p[v]) and p[u] < (b[u]-a[u])*(p[v]-a[v])/(b[v]-a[v])+a[u]: c = not c
    return c

# ---------- drawing ----------
def _n(v): s = f"{v:.2f}".rstrip("0").rstrip("."); return "0" if s in ("-0", "") else s
def path(P, close=True): return "M"+"L".join(f"{_n(x)} {_n(y)}" for x, y in P)+("Z" if close else "")
def order(V, items):
    """Back to front: for each pair that meets on the page, the plane between them says which is nearer the eye."""
    n = len(items); bb = []; after = [[] for _ in range(n)]; deg = [0]*n
    for it in items:
        P = [V(p) for p in it.V]; bb.append((min(p[0] for p in P), min(p[1] for p in P), max(p[0] for p in P), max(p[1] for p in P)))
    for i in range(n):
        for j in range(i):
            a, b = bb[i], bb[j]
            if a[2] <= b[0]+.05 or b[2] <= a[0]+.05 or a[3] <= b[1]+.05 or b[3] <= a[1]+.05: continue
            best = None
            for ax in [(1, 0, 0), (0, 1, 0), (0, 0, 1)]+items[i].axes+items[j].axes:
                d = dot(ax, V.v)
                if abs(d) < 1e-6: continue
                p, q = [dot(ax, u) for u in items[i].V], [dot(ax, u) for u in items[j].V]
                for gap, near in ((min(p)-max(q), i), (min(q)-max(p), j)):
                    if best is None or gap > best[0]+1e-6: best = (gap, near if d > 0 else i+j-near)
            if best is None: continue
            if best[0] < -.02: print(f"  note: {items[i].name or i} and {items[j].name or j} share {-best[0]:.2f} of space; check who is in front, split one if it is wrong")
            near = best[1]; after[i+j-near].append(near); deg[near] += 1
    depth = [sum(dot(u, V.v) for u in it.V)/len(it.V) for it in items]; out, left = [], set(range(n))
    while left:
        i = min(left, key=lambda t: (max(deg[t], 0), depth[t])); left.remove(i); out.append(items[i])
        for j in after[i]: deg[j] -= 1
    return out

def _art(f, color):
    s = open(f).read()
    if re.search(r"<(image|text|linearGradient|radialGradient|filter)\b", s): print(f"  note: {f} holds pictures, live text or effects; use an outlined, flat vector")
    b = re.search(r'viewBox="([^"]+)"', s); b = [float(t) for t in re.split(r"[ ,]+", b[1].strip())] if b else None
    if not b: raise ValueError(f"{f} has no viewBox")
    s = re.sub(r"<\?xml.*?\?>|<!--.*?-->|<!DOCTYPE[^>]*>|<title>.*?</title>|</svg>", "", s, flags=re.S); s = re.sub(r"<svg[^>]*>", "", s)
    if color: s = re.sub(r'fill="(?!none)[^"]*"', f'fill="{color}"', s); s = re.sub(r"fill:\s*(?!none)[^;\"}]+", f"fill:{color}", s)
    return b, f'<g fill="{color or INK}">{s.strip()}</g>'.replace("currentColor", color or INK)

def _sides(V, F):
    """The visible faces of one solid as runs, back to front. A run is a curved surface, or one flat face."""
    f = [t for t in F if not t[2]]; run = list(range(len(f))); at = {}
    def root(i):
        while run[i] != i: i = run[i]
        return i
    for i, t in enumerate(f):
        for a in range(len(t[0])):
            if t[1][a]:
                e = frozenset((_key(t[0][a]), _key(t[0][(a+1) % len(t[0])])))
                if e in at: run[root(i)] = root(at[e])
                at[e] = i
    G = {}
    for i in range(len(f)): G.setdefault(root(i), []).append(f[i])
    G = list(G.values()); N = [[(newell(t[0]), t[0][0]) for t in g] for g in G]; P = [[p for t in g for p in t[0]] for g in G]
    below = lambda a, b: all(dot(n, sub(p, o)) < 1e-5 for n, o in N[b] for p in P[a])       # all of a lies behind every face of b
    depth = [sum(dot(p, V.v) for p in q)/len(q) for q in P]; deg = [0]*len(G); after = [[] for _ in G]
    for a in range(len(G)):
        for b in range(a):
            x, y = below(a, b), below(b, a)
            if x != y: i, j = (a, b) if x else (b, a); after[i].append(j); deg[j] += 1
    out, left = [], set(range(len(G)))
    while left:
        i = min(left, key=lambda t: (max(deg[t], 0), depth[t])); left.remove(i); out.append(G[i])
        for j in after[i]: deg[j] -= 1
    return out+[[t] for t in sorted((t for t in F if t[2]), key=lambda t: t[3] == "cut")]

def draw(V, items, sort=True):
    """SVG for the items. sort=False keeps the order given."""
    o = []; P2 = lambda P: [V(p) for p in P]
    stroke = lambda d, c, w, x="": f'<path fill="none" stroke="{c}" stroke-width="{w}"{x} d="{d}"/>'
    for it in (order(V, items) if sort else items):
        fill, ln = STYLE[it.cls]
        if it.pipe:
            d, w = path(P2(it.pipe[1]), False), 2*it.pipe[0]*V.k; ends = ' stroke-linecap="round"'
            if fill == "none" or w < 2.2: o.append(stroke(d, INK if fill in (W, "none") else fill, _n(max(w, HAIR)), ends)); continue
            o.append(stroke(d, ln if fill == W else fill, _n(w), ends));
            if fill == W: o.append(stroke(d, fill, _n(w-2*HAIR), ends))
            continue
        vis = [f for f in it.F if dot(newell(f[0]), V.v) > 1e-6]
        E, runs = {}, _sides(V, vis)
        for j, f in ((j, f) for j, g in enumerate(runs) for f in g):
            for R, soft in [(f[0], f[1])]+[(h, [False]*len(h)) for h in f[4]]:
                for a in range(len(R)): e = frozenset((_key(R[a]), _key(R[(a+1) % len(R)]))); q = E.get(e); E[e] = (j, soft[a], (q[2] if q else 0)+1)
        for j, f in ((j, f) for j, g in enumerate(runs) for f in g):
            if f is runs[j][0]: L = []          # the lines of a run go on after all of its faces
            fl, lc = STYLE[f[3]] if f[3] else (fill, ln)
            d = path(P2(f[0]))+"".join(path(P2(h)) for h in f[4])
            # a face between two curves keeps its own colour on the seam; a line falls only on corners and silhouettes
            if fl != "none": o.append(f'<path fill="{fl}" fill-rule="evenodd" stroke="{fl}" stroke-width=".3" d="{d}"/>')
            for R, soft in [(f[0], f[1])]+[(h, [False]*len(h)) for h in f[4]]:
                run = []
                for a in range(len(R)):
                    p, q = R[a], R[(a+1) % len(R)]; own, _, times = E[frozenset((_key(p), _key(q)))]
                    # on the section plane only the black faces draw lines, so an opening stays open
                    open_ = f[3] != "cut" and any(abs(dot(n, sub(p, c))) < 1e-5 and abs(dot(n, sub(q, c))) < 1e-5 for n, c in it.cuts)
                    if own == j and not open_ and not (soft[a] and times > 1): run = run+[q] if run else [p, q]
                    elif run: L.append(run); run = []
                if run: L.append(run)
            if L and f is runs[j][-1]: o.append(stroke("".join(path(P2(r[:-1] if _key(r[0]) == _key(r[-1]) else r), _key(r[0]) == _key(r[-1])) for r in L), lc, HAIR))
        for k, G, n, *R in it.D:
            if dot(n, V.v) <= 1e-6: continue
            if k == "line": o.append(stroke("".join(path(P2(g), False) for g in G), ln, R[0], f' stroke-dasharray="{R[1]}"' if R[1] else ""))
            elif k == "patch": o.append(f'<path fill="{R[0]}" stroke="{R[1] or R[0]}" stroke-width="{FINE}" d="{path(P2(G[0]))}"/>')
            else:
                b, s = _art(*R); a, u, w = P2(G[0]); t = math.sqrt(dot(sub(G[0][1], G[0][0]), sub(G[0][1], G[0][0])))/b[2]      # inches to one unit of the file
                m = [(u[0]-a[0])/b[2], (u[1]-a[1])/b[2], (w[0]-a[0])*t, (w[1]-a[1])*t]
                o.append(f'<g transform="matrix({" ".join(f"{x:.6f}" for x in m)} {_n(a[0]-m[0]*b[0]-m[2]*b[1])} {_n(a[1]-m[1]*b[0]-m[3]*b[1])})">{s}</g>')
    return "".join(o)
def dashes(V, *segs):
    """Dotted lines along the axes, for an exploded view; drawn as real short strokes, so every program shows them."""
    d = ""
    for s in segs:
        for (x, y), (u, v) in zip([V(p) for p in s], [V(p) for p in s][1:]):
            m = math.hypot(u-x, v-y) or 1; a, b = (u-x)/m, (v-y)/m
            d += "".join(path([(x+a*i*5, y+b*i*5), (x+a*min(m, i*5+1.5), y+b*min(m, i*5+1.5))], False) for i in range(int(m/5)+1))
    return f'<path fill="none" stroke="{INK}" stroke-width="{FINE}" d="{d}"/>'
def grid(V, x0, x1, z0, z1, step):
    """A measured floor, for things laid out with plan_up()."""
    R = lambda a, b: [a+step*i for i in range(int(round((b-a)/step))+1)]
    return f'<path fill="none" stroke="{INK}" stroke-width="{FINE}" d="'+"".join([path([V((x, 0, z0)), V((x, 0, z1))], False) for x in R(x0, x1)]+[path([V((x0, 0, z)), V((x1, 0, z))], False) for z in R(z0, z1)])+'"/>'

# ---------- sheets ----------
class Sheet:
    """A set of drawings in one folder. Sizes and the places of the numbers are kept in <prefix>.json for figure()."""
    def __init__(s, folder, prefix="axo"):
        s.dir, s.pre, s.js = folder, prefix, os.path.join(folder, prefix+".json"); os.makedirs(folder, exist_ok=True)
        s.N = json.load(open(s.js)) if os.path.exists(s.js) else {}
    def save(s, name, V, items, marks=(), under="", over="", sort=True, margin=5):
        """marks: [(number, point in space, optional (dx, dy) on the page)]. under, over: extra SVG such as grid() or dashes()."""
        P = [(x+a*r, y+b*r) for it in items for r in [it.pipe[0]*V.k if it.pipe else 0] for x, y in map(V, it.V) for a, b in ((-1, -1), (1, 1))]
        for t in re.findall(r' d="([^"]*)"', under+over): v = [float(q) for q in re.findall(r"-?\d+\.?\d*", t)]; P += list(zip(v[::2], v[1::2]))
        for m in marks: (x, y), (a, b) = V(m[1]), m[2] if len(m) > 2 else (-14, 0); P += [(x+a-4, y+b-4), (x+a+4, y+b+4)]
        x0, y0 = min(p[0] for p in P)-margin, min(p[1] for p in P)-margin; w, h = max(p[0] for p in P)+margin-x0, max(p[1] for p in P)+margin-y0
        f = os.path.join(s.dir, f"{s.pre}-{name}.svg")
        open(f, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{_n(x0)} {_n(y0)} {_n(w)} {_n(h)}" stroke-linejoin="round" stroke-linecap="round">{under}{draw(V, items, sort)}{over}</svg>')
        M = [(m[0], V(m[1]), m[2] if len(m) > 2 else (-14, 0)) for m in marks]
        s.N[name] = {"w": round(w), "h": round(h), "k": round(V.k/w*100, 4), "marks": [[n, round((p[0]+d[0]-x0)/w*100, 2), round((p[1]+d[1]-y0)/h*100, 2)] for n, p, d in M]}
        json.dump(s.N, open(s.js, "w"), indent=1); print(f, round(w), "x", round(h), os.path.getsize(f)//1024, "KB"); return f
    def figure(s, name, alt, src, ruler=0, unit="in", caption="", ver=""):
        """HTML for the page (with axo.css). ruler: its length in inches, 0 for none; true to the drawing at any width. src: folder as seen from the page."""
        d = s.N[name]; b = "".join(f'<b style="left:{x}%;top:{y}%">{n}</b>' for n, x, y in d["marks"])
        bar = f'<div class="axo-bar" style="width:{d["k"]*ruler:.3f}%" aria-hidden="true">{"<i></i>"*6}<b>0</b><b>{ruler:g}&#160;{unit}</b></div>' if ruler else ""
        return (f'<figure class="axo" style="--w:{d["w"]}">{bar}<div class="axo-draw"><img src="{src}{s.pre}-{name}.svg{"?v="+str(ver) if ver else ""}" width="{d["w"]}" height="{d["h"]}" alt="{alt}" loading="lazy" decoding="async">'
                f'<span aria-hidden="true">{b}</span></div>{f"<figcaption>{caption}</figcaption>" if caption else ""}</figure>')
def key(names): return '<ol class="axo-key">'+"".join(f"<li><b>{n}</b><span>{t}</span></li>" for n, t in names.items())+"</ol>"
