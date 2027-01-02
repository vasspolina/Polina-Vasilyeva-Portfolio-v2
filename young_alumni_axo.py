"""Pratt Young Alumni: the pattern as vector, the backdrop in perspective, the T-shirt, tote bag and pens as flats.

    python3 young_alumni_axo.py        # writes assets/pratt/ya-*.svg

young_alumni.json holds the artwork measured on the 2018 portfolio pictures: letters as [letter, colour, centre x, y, turn, scale x, y],
bars as [colour, x0, y0, x1, y1]. The letters are the ones in identity_shapes.json. The size of the backdrop is estimated from the
picture, so no ruler is drawn.
"""
import json, math, os
from axo import *
A = json.load(open("young_alumni.json")); ABC = json.load(open("identity_shapes.json"))["pratt"]["abc"]
OUT = "assets/pratt/"
COL = {"yel": "#FFCE33", "org": "#F15A30", "blu": "#29ABE2", "nav": "#312E8C", "wht": "#fff", "blk": "#111"}

def letter(c, k, x, y, r, sx, sy, dx=0, dy=0, edge=0):
    w, d, e = ABC[c][:3]; q, z = math.cos(r), math.sin(r); m = (q*sx, z*sx, -z*sy, q*sy); s = (sx+sy)/2
    at = f'transform="matrix({" ".join(f"{v:.5f}" for v in m)} {x+dx-m[0]*w/2-m[2]*350:.3f} {y+dy-m[1]*w/2-m[3]*350:.3f})" fill-rule="evenodd" d="{d}"'
    return shape(at, COL[k], e, edge/s if k == "wht" else 0)
def shape(at, col, e=0, edge=0):
    """edge: the hairline a white shape needs on a white thing."""
    if edge: return f'<path {at} fill="{INK}" stroke="{INK}" stroke-width="{e+edge:.2f}"/><path {at} fill="{col}" stroke="{col}" stroke-width="{e-edge:.2f}"/>' if e > edge else f'<path {at} fill="{col}" stroke="{INK}" stroke-width="{edge:.2f}"/>'
    return f'<path {at} fill="{col}"'+(f' stroke="{col}" stroke-width="{e}"' if e else "")+"/>"
def bar(k, x0, y0, x1, y1, w, edge=0):
    m = math.hypot(x1-x0, y1-y0); a, b = -(y1-y0)/m*w/2, (x1-x0)/m*w/2
    return shape(f'd="{path([(x0+a, y0+b), (x1+a, y1+b), (x1-a, y1-b), (x0-a, y0-b)])}"', COL[k], 0, edge if k == "wht" else 0)
def flat(name, box, s):
    open(OUT+name, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{" ".join(f"{v:g}" for v in box)}" stroke-linejoin="miter">{s}</svg>'); return OUT+name

L_ = "M268.4 331.7H283V415.3H321.7V429.7H268.4Z"     # the L of the shirt is drawn longer than the typeface's
def shirt_l(col): return shape(f'd="{L_}"', COL[col])

def pattern():
    x, y, w, h = A["pattern"]; s = f'<path fill="{COL["yel"]}" d="M{x} {y}h{w}v{h}h{-w}Z"/>'
    s += "".join(letter(*l, dx=301*i, dy=172.5*j) for i in range(4) for j in range(5) for l in A["cell"])+"".join(bar(*b, 4.6) for b in A["pattern_bars"])
    return flat("ya-pattern.svg", (x, y, w, h), s)

# ---------- T-shirt and tote bag: laid flat and seen straight on like the Alexander Wang garments (aw_garments.py), black with white seams ----------
# In the pixels of the pictures, from the middle and top of each; only the right half is drawn, the left is its mirror.
def bez(*P, n=60):
    """Joined cubic curves: a start, then (handle, handle, end) for each; a lone point is a straight."""
    o = [P[0]]
    for q in P[1:]:
        a = o[-1]
        if len(q) == 2: o.append(q); continue
        b, c, d = q; o += [tuple((1 - t) ** 3 * a[k] + 3 * (1 - t) ** 2 * t * b[k] + 3 * (1 - t) * t * t * c[k] + t ** 3 * d[k] for k in (0, 1)) for t in (i / n for i in range(1, n + 1))]
    return o
def beside(L, d):
    """The same line, d to the left of its run: a binding, a hem."""
    o = []
    for i, (x, y) in enumerate(L):
        (a, b), (c, e) = L[max(i - 1, 0)], L[min(i + 1, len(L) - 1)]; h = math.hypot(c - a, e - b) or 1; o.append((x + (e - b) / h * d, y - (c - a) / h * d))
    return o
mir = lambda L: [(-x, y) for x, y in L]
def whole(L):
    """One line right across from a half that ends or begins on the middle."""
    L = L if abs(L[0][0]) < 1e-6 else L[::-1]; return mir(L)[::-1][:-1] + L
def both(*lines): return [m for l in lines for m in (l, mir(l))]
def cross(p, q, M):
    for r, s in zip(M, M[1:]):
        d = (q[0] - p[0]) * (s[1] - r[1]) - (q[1] - p[1]) * (s[0] - r[0])
        if abs(d) < 1e-12: continue
        t = ((r[0] - p[0]) * (s[1] - r[1]) - (r[1] - p[1]) * (s[0] - r[0])) / d; u = ((r[0] - p[0]) * (q[1] - p[1]) - (r[1] - p[1]) * (q[0] - p[0])) / d
        if 0 <= t <= 1 and 0 <= u <= 1: return p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])
def until(L, M):
    """L from its start to where it first crosses M; it is run straight on if it stops short."""
    (a, b), (c, d) = L[-2:]; h = math.hypot(c - a, d - b); e = math.dist(L[0], L[-1]) * .2 / h; L = L + [(c + (c - a) * e, d + (d - b) * e)]
    for i, (p, q) in enumerate(zip(L, L[1:])):
        x = cross(p, q, M)
        if x: return L[:i + 1] + [x]
    return L[:-1]
since = lambda L, M: until(L[::-1], M)[::-1]      # and from there to its end
d_ = lambda L: "M"+"L".join(f"{x:.2f} {y:.2f}" for x, y in L)
def black(name, box, at, solids, bold, fine, art, col="blk", ink="#fff"):
    """at: where the middle and top of the object lie in the picture its artwork was measured on."""
    x, y, w, h = box; pen = lambda L, sw: f'<path fill="none" stroke="{ink}" stroke-width="{sw}" d="{"".join(d_(l) for l in L)}"/>'
    f = flat(f"ya-{name}.svg", box, '<g stroke-linejoin="round" stroke-linecap="butt">'+"".join(f'<path fill="{COL[col]}" d="{d_(l)}Z"/>' for l in solids)+pen(bold, 1.9)+pen(fine, 1.3)+f'</g><g transform="translate({-at[0]} {-at[1]})">{art}</g>')
    N = json.load(open(OUT+"ya.json")); N[name] = {"w": round(w), "h": round(h)}; json.dump(N, open(OUT+"ya.json", "w"), indent=1); return f

def middle(L):
    """The middle of the ink of turned letters."""
    from young_alumni_print import rings
    X, Y = [], []
    for c, _, x, y, r, sx, sy in L:
        w = ABC[c][0]; q, z = math.cos(r), math.sin(r)
        for g in rings(ABC[c][1]):
            for a, b in g: X.append(x+q*sx*(a-w/2)-z*sy*(b-350)); Y.append(y+z*sx*(a-w/2)+q*sy*(b-350))
    return (min(X)+max(X))/2, (min(Y)+max(Y))/2
def shirt(name="shirt", print_=None, col="blk", ink="#fff"):
    """A boxy T-shirt of heavy cotton: narrow bound collar, short wide sleeves. Its proportions are measured on a photograph of the Uniqlo U crew neck."""
    tip, inn, pit, hem = (330, 268), (211, 349), (183, 331), (190, 690)
    neck, rib = bez((85, 0), ((81, 50), (46, 91), (0, 91))), bez((104, 8), ((98, 70), (57, 114), (0, 114)))
    back, tape = bez((85, 0), ((57, 10), (28, 12), (0, 12))), bez((0, 32), ((30, 32), (58, 30), (90, 22)))
    top = bez((85, 0), (104, 8), ((128, 19), (152, 32), (175, 45)), ((206, 62), (218, 82), (232, 107)), ((262, 160), (296, 214), tip))
    edge = bez(tip, ((292, 300), (250, 325), inn)); under = bez(inn, ((202, 340), (194, 335), pit)); side = bez(pit, ((184, 450), (186, 580), hem))
    foot = lambda d: bez((0, 694-d), ((70, 694-d), (140, 693-d), (hem[0]-d*.02, hem[1]-d))); half = top+edge[1:]+under[1:]+side[1:]+foot(0)[::-1]
    seam = bez((175, 45), ((160, 120), (166, 240), pit)); lift = lambda d: beside(edge[::-1], d)
    cuff = lambda d: since(until(lift(d), top), under)
    front = neck[::-1]+half; body = lambda P: P+mir(P)[::-1]; x, y = middle(A["shirt"]) if print_ is None else (0, 292)
    return black(name, (-332, -2, 664, 698), (x, y-292), [body(back[::-1]+half), body(front)], [whole(neck)],
                 [whole(rib), whole(until(tape, neck)), whole(foot(15)), whole(foot(19))]+both(seam, cuff(14), cuff(18)), "".join(shirt_l(l[1]) if l[0] == "L" else letter(*l) for l in A["shirt"]) if print_ is None else print_, col, ink)

def ribbon(mid, w):
    """A band along a line; w(t) is its width from one end, 0, to the other, 1: narrower where the webbing turns away."""
    n = len(mid)-1; o = []
    for m in (1, -1):
        for i in (range(n+1) if m > 0 else range(n, -1, -1)):
            (a, b), (c, d) = mid[max(i-1, 0)], mid[min(i+1, n)]; h = math.hypot(c-a, d-b) or 1; k = m*w(i/n)/2; o.append((mid[i][0]+(d-b)/h*k, mid[i][1]-(c-a)/h*k))
    return o
def gapped(p, q, B):
    """The least distance between a new bar and the ones already there."""
    T = [i/6 for i in range(7)]; at = lambda a, b: [(a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t) for t in T]; N = at(p, q); return min([math.dist(u, v) for b in B for u in N for v in at(b[1:3], b[3:5])]+[999])
def strew(box, n, B, keep, size, seed, cols=("nav", "wht", "yel", "org", "blu")):
    """n more bars of the lengths in size, each where the others leave most room. keep(x, y): where bars may lie."""
    import random
    r = random.Random(seed); B = list(B); new = []; x0, y0, x1, y1 = box
    for i in range(n):
        best = None; m = size[i % len(size)]
        for _ in range(140):
            x, y, a = r.uniform(x0, x1), r.uniform(y0, y1), r.uniform(0, math.pi); u, v = math.cos(a)*m/2, math.sin(a)*m/2
            if not keep(x, y): continue
            g = gapped((x-u, y-v), (x+u, y+v), B)
            if best is None or g > best[0]: best = (g, (x-u, y-v), (x+u, y+v))
        c = min(cols, key=lambda c: sum(1/(math.dist(best[1], b[1:3])+20) for b in B if b[0] == c)); b = [c, *best[1], *best[2]]; B.append(b); new.append(b)
    return new
def clipped(i, P, art): return f'<clipPath id="{i}"><path d="{d_(P)}Z"/></clipPath><g clip-path="url(#{i})">{art}</g>'
def note(name, w, h): N = json.load(open(OUT+"ya.json")); N[name] = {"w": round(w), "h": round(h)}; json.dump(N, open(OUT+"ya.json", "w"), indent=1)

def tote(file="tote", print_=None):
    """The bars run over the whole bag and up its handles. Shape and proportions are measured on a photograph of Uniqlo's cotton tote, 45 x 42 cm with a
    gusset of 11: corners cut below, two soft straps sewn in under the hem, lying crossed. Origin: the middle of the opening."""
    w, h = 200, 384; bag = bez((-w, 0), ((-90, 1.5), (90, 1.5), (w, 1)), ((w+1.5, 110), (w+1, 230), (w, h-48)), (w-46, h-1), ((80, h+2), (-80, h+2), (-w+48, h)), (-w-.5, h-50), ((-w-2, 230), (-w-1, 110), (-w, 0)))
    turn = lambda *K: lambda t: 27-sum(b*math.exp(-((t-a)/s)**2) for a, b, s in K)
    front = ribbon(bez((-80, 8), ((-83, -60), (-84, -110), (-82, -150)), ((-79, -196), (-58, -212), (-28, -211)), ((14, -208), (40, -168), (55, -108)), ((66, -66), (80, -34), (86, 8))), turn((.42, 17, .09)))
    behind = ribbon(bez((-66, 8), ((-66, -60), (-70, -110), (-56, -152)), ((-42, -190), (-18, -206), (6, -204)), ((48, -200), (76, -158), (80, -104)), ((83, -64), (84, -30), (78, 8))), turn((.2, 8, .1), (.8, 6, .12)))
    inside = lambda x, y: -w < x < w and -5 < y < h; dx, dy = -207, -365+48      # from the picture of the 2018 portfolio
    old = [[c, x0+dx, y0+dy, x1+dx, y1+dy] for c, x0, y0, x1, y1 in A["tote_bars"]]; words = [["", l[2]+dx-8, l[3]+dy-14, l[2]+dx+8, l[3]+dy+14] for l in A["tote"]]
    more = strew((-w, -4, w, h), 34, old+words, inside, [56, 24, 38, 14, 70, 30, 12, 44], 11); B = old+more
    L = shape('d="M256.3 456.8h6.4v31.8h16v6.2h-22.4z"', COL["org"]); I = shape('d="M385.9 456.2h6.4v38h-6.4z"', COL["org"])
    bars = lambda B, *c: "".join(bar(*b, 5) for b in B if b[0] in c)
    name = f'<g transform="translate({dx} {dy})">'+"".join({"L": L, "I": I}.get(l[0]) or letter(*l) for l in A["tote"])+"</g>"
    art = bars(B, "nav", "wht")+name+bars(B, "yel", "org", "blu") if print_ is None else print_
    def strap(P, seed):
        import cv2, numpy as np
        Q = np.array(P, np.float32); on = lambda x, y: cv2.pointPolygonTest(Q, (x, y), False) >= 0
        return "".join(bar(*b, 5) for b in strew((-100, -225, 105, 5), 17, [], on, [30, 14, 40, 22, 11], seed))
    solid = lambda P: f'<path fill="{COL["blk"]}" stroke="#fff" stroke-width="3.4" paint-order="stroke" d="{d_(P)}Z"/>'
    thin = lambda Q: f'<path fill="none" stroke="#fff" stroke-width="1.2" d="{"".join(d_(q) for q in Q)}"/>'
    hem = bez((-w-.6, 21), ((-90, 22.5), (90, 22.5), (w+.4, 22)))
    s = solid(behind)+clipped("t2", behind, strap(behind, 4))+solid(front)+clipped("t1", front, strap(front, 7))+solid(bag)+clipped("t0", bag, art)+thin([hem])
    box = (-w-4, -226, 2*w+8, h+230); note(file, box[2], box[3]); return flat(f"ya-{file}.svg", box, f'<g stroke-linejoin="round">{s}</g>')

def pens():
    """Two ball pens, black and yellow, with the bars only: 14 cm long, 1.1 across; button, clip, barrel and point."""
    s = ""
    for i, (x, col, ink, cols) in enumerate(((0, "blk", "#fff", ("nav", "wht", "yel", "org", "blu")), (92, "yel", INK, ("blk", "wht", "org")))):
        P = lambda L: [(x+a, b) for a, b in L]; R = 25; k = COL[col]
        body = P(bez((-R+3, 58), ((-R+1, 58), (-R, 60), (-R, 64)), (-R, 560), ((-R, 600), (-15, 640), (-9, 672)), (9, 672), ((15, 640), (R, 600), (R, 560)), (R, 64), ((R, 60), (R-1, 58), (R-3, 58)), (-R+3, 58)))
        knob = P(bez((-10, 58), (-10, 8), ((-10, 2), (-6, 0), (0, 0)), ((6, 0), (10, 2), (10, 8)), (10, 58), (-10, 58))); tip = P([(-7, 675), (7, 675), (2.4, 697), (-2.4, 697)])
        clip_ = P(bez((-7, 72), (7, 72), (7, 236), ((7, 246), (-7, 246), (-7, 236)), (-7, 72)))
        fill = lambda Q, c: f'<path fill="{c}" d="{d_(Q)}Z"/>'; line = lambda Q: f'<path fill="none" stroke="{ink}" stroke-width="1.3" d="{d_(Q)}"/>'
        art = "".join(bar(*b, 4.4) for b in strew((x-R, 60, x+R, 668), 30, [], lambda a, b: True, [40, 18, 28, 11, 54, 22], 3+i, cols))
        s += fill(knob, COL["blk"])+fill(tip, COL["blk"])+fill(body, k)+clipped(f"n{i}", body, art)+line(P([(-R, 338), (R, 338)]))+f'<path fill="{k}" stroke="{ink}" stroke-width="1.3" d="{d_(clip_)}Z"/>'
    box = (-27, -2, 146, 701); note("pens", box[2], box[3]); return flat("ya-pens.svg", box, s)

# ---------- backdrop: a 10 x 8 ft sheet on a telescopic stand, in true perspective from the front left, as in the picture ----------
def eye(turn=27, away=330, high=58, k=640):
    """A camera at eye height, turned round the middle of the sheet; verticals stay upright."""
    c, q = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    def V(x, y, z=0): x -= 60; f = k/(away+x*q-z*c); return (x*c+z*q)*f, (high-y)*f
    return V
def hull(Q):
    Q = sorted(set(Q)); h = []
    for S in (Q, Q[::-1]):
        a = []
        for p in S:
            while len(a) > 1 and (a[-1][0]-a[-2][0])*(p[1]-a[-2][1])-(a[-1][1]-a[-2][1])*(p[0]-a[-2][0]) <= 0: a.pop()
            a.append(p)
        h += a[:-1]
    return h
def backdrop():
    V = eye(); W, H, y0, low, top = 120, 120/1.35, 9, 3.2, 3.7; T = y0+low+H+top; blk = COL["blk"]; P = []
    q = lambda pts, col, w=0: f'<path fill="{col}" d="{path([V(*p) for p in pts])}"'+(f' stroke="{INK}" stroke-width="{w}" stroke-linejoin="round"' if w else "")+"/>"
    line = lambda pts, w=HAIR, col=INK: f'<path fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" d="{path([V(*p) for p in pts], False)}"/>'
    near = lambda x: V(x, 50)[0]-V(x-1, 50)[0]
    tube = lambda x, a, b, r: q([(x-r, a), (x+r, a), (x+r, b), (x-r, b)], blk)
    def stand(x, m):
        """Post with two collars; a flat plank for a foot, running front to back, and the block that holds the post on it."""
        solid = lambda P: f'<path fill="{blk}" d="{path(hull([V(*p) for p in P]))}"/>'
        s = solid([(x+a, h, z) for a in (-2.3, 2.3) for h, l in ((0, 16), (1, 16)) for z in (-l, l)])+solid([(x+a, h, z) for a in (-1.5, 1.5) for h, l in ((1, 6.5), (6.5, 1.4)) for z in (-l, l)])
        s += tube(x, 1, 48, 1.25)+tube(x, 48, 88, 1)+tube(x, 88, T+1.5, .8)
        for a, r in ((48, 1.75), (88, 1.5)): s += tube(x, a-2, a+2.2, r)+line([(x-r, a-2), (x+r, a-2)], FINE, "#fff")+line([(x-r, a+2.2), (x+r, a+2.2)], FINE, "#fff")
        for y in (y0+low/2, T-top/2): s += q([(min(x+m*3.6, x-m*1.6), y-.7), (max(x+m*3.6, x-m*1.6), y-.7), (max(x+m*3.6, x-m*1.6), y+.7), (min(x+m*3.6, x-m*1.6), y+.7)], blk)+q([(x-m*1.5, y-1.5), (x-m*3.1, y-1.5), (x-m*3.1, y+1.5), (x-m*1.5, y+1.5)], blk)
        return s
    s = stand(W+3.6, -1)+stand(-3.6, 1)+q([(0, y0), (W, y0), (W, T), (0, T)], COL["yel"])
    for c, a, b, d, e in A["backdrop_bars"]:
        a, b, d, e = a*W, y0+low+H*(1-b), d*W, y0+low+H*(1-e); m = math.hypot(d-a, e-b); u, v = -(e-b)/m*.21, (d-a)/m*.21; s += q([(a+u, b+v), (d+u, e+v), (d-u, e-v), (a-u, b-v)], COL[c])
    s += line([(0, y0+low), (W, y0+low)])+line([(0, T-top), (W, T-top)])       # the sleeves the poles run through
    Q = [V(x, y, z) for x in (-6.7, W+6.7) for y in (0, T+1.5) for z in (15, -15, 0)]+[V(-5.7, 0, 15), V(W+5.7, 0, 15)]; X, Y = [p[0] for p in Q], [p[1] for p in Q]
    box = (min(X)-2, V(-3.6, T+1.5)[1]-3, max(X)-min(X)+4, max(Y)-V(-3.6, T+1.5)[1]+6); flat("ya-backdrop.svg", box, s); N = json.load(open(OUT+"ya.json")); N["backdrop"] = {"w": round(box[2]), "h": round(box[3])}; json.dump(N, open(OUT+"ya.json", "w"), indent=1)

def html(r, ver):
    """The Young Alumni section of the Pratt page."""
    import young_alumni_print, young_alumni_guide, young_alumni_stickers      # they draw with the letters of this file
    N = json.load(open(OUT+"ya.json")); src = lambda n: f"{r}{OUT}ya-{n}.svg?v={ver}"
    alt = {"backdrop": "Line drawing of the Young Alumni backdrop, a yellow sheet scattered with black, white and orange bars, hung on a black telescopic stand and seen from the front left",
           "tee": "A yellow T-shirt, laid flat, the round cat sticker printed across the chest",
           "bag": "The black tote bag, laid flat, covered with the six Young Alumni stickers, coloured bars on its handles",
           "scarf": "A knitted scarf with coloured fringes: the cat, the pigeon, Young Alumni in turned letters, the lobster and the sea lion",
           "pens": "Two ball pens, one black and one yellow, scattered with the coloured bars"}
    fig = lambda n, c: f'<figure class="{c}"><img src="{src(n)}" width="{N[n]["w"]}" height="{N[n]["h"]}" alt="{alt[n]}" loading="lazy" decoding="async"></figure>'
    return (young_alumni_guide.html(r, ver)+f'<section class="sec flow flow-row flow-set" aria-label="Young Alumni, pieces">{young_alumni_print.html(r, ver)}<div class="ya-wide ya-stand">{fig("backdrop", "ya-fig")}</div>{young_alumni_stickers.html(r, ver)}<div class="ya-things">{"".join(fig(n, "ya-fig") for n in ("tee", "bag", "pens"))}</div><div class="ya-scarf">{fig("scarf", "ya-fig")}</div></section>')

if __name__ == "__main__":
    print(pattern()); backdrop(); print(shirt(), tote(), pens())
