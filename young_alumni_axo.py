"""Pratt Young Alumni: the pattern as vector, the backdrop in perspective, the T-shirt and tote bag as black flats.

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
def black(name, box, at, solids, bold, fine, art):
    """at: where the middle and top of the object lie in the picture its artwork was measured on."""
    x, y, w, h = box; pen = lambda L, sw: f'<path fill="none" stroke="#fff" stroke-width="{sw}" d="{"".join(d_(l) for l in L)}"/>'
    f = flat(f"ya-{name}.svg", box, '<g stroke-linejoin="round" stroke-linecap="butt">'+"".join(f'<path fill="{COL["blk"]}" d="{d_(l)}Z"/>' for l in solids)+pen(bold, 1.9)+pen(fine, 1.3)+f'</g><g transform="translate({-at[0]} {-at[1]})">{art}</g>')
    N = json.load(open(OUT+"ya.json")); N[name] = {"w": round(w), "h": round(h)}; json.dump(N, open(OUT+"ya.json", "w"), indent=1); return f

def shirt():
    tip, inn, pit, hem = (356, 242), (239, 346), (206, 333), (209, 690)
    neck, rib = bez((86, 0), ((78, 42), (46, 63), (0, 63))), bez((112, 11), ((100, 62), (58, 90), (0, 90)))
    back, tape = bez((86, 0), ((58, 17), (28, 21), (0, 21))), bez((0, 41), ((28, 41), (54, 38), (90, 24)))
    top = bez((86, 0), (112, 11), ((150, 27), (176, 38), (197, 53)), ((238, 82), (286, 156), tip)); under = bez(inn, ((226, 343), (216, 339), pit)); side = bez(pit, ((203, 440), (205, 580), hem))
    foot = lambda d: bez((0, 693-d), ((80, 693-d), (150, 692-d), (hem[0]-d*.03, hem[1]-d))); half = top+[inn]+under+side+foot(0)[::-1]
    seam = bez((197, 53), ((178, 130), (182, 250), pit)); n = (inn[0]-tip[0], inn[1]-tip[1]); m = math.hypot(*n)
    cuff = lambda d: since(until([(tip[0]+n[0]*t+n[1]/m*-d, tip[1]+n[1]*t+n[0]/m*d) for t in (-.2, .5, 1.3)], bez(inn, ((226, 343), (216, 339), pit))), top)
    front = neck[::-1]+half; body = lambda P: P+mir(P)[::-1]
    return black("shirt", (-358, -1, 716, 696), (359, 21), [body(back[::-1]+half), body(front)], [whole(neck)],
                 [whole(rib), whole(until(tape, neck)), whole(foot(17)), whole(foot(21))]+both(seam, cuff(15), cuff(19)), "".join(shirt_l(l[1]) if l[0] == "L" else letter(*l) for l in A["shirt"]))

def ribbon(mid, w):
    """A band along a line; w(t) is its width from one end, 0, to the other, 1: narrower where the webbing turns away."""
    n = len(mid)-1; o = []
    for m in (1, -1):
        for i in (range(n+1) if m > 0 else range(n, -1, -1)):
            (a, b), (c, d) = mid[max(i-1, 0)], mid[min(i+1, n)]; h = math.hypot(c-a, d-b) or 1; k = m*w(i/n)/2; o.append((mid[i][0]+(d-b)/h*k, mid[i][1]-(c-a)/h*k))
    return o
def tote():
    """Canvas with a soft edge and two handles of webbing: the front one sewn on over the hem, the back one fallen lower behind it."""
    turn = lambda at, by: lambda t: 32-by*math.exp(-((t-at)/.13)**2)
    front = ribbon(bez((-105, 332), (-105, 279), ((-106, 178), (-102, 98), (-62, 50)), ((-38, 21), (-8, 9), (18, 12)), ((58, 17), (86, 62), (97, 132)), ((104, 180), (105, 232), (105, 279)), (105, 332)), turn(.62, 9))
    behind = ribbon(bez((-106, 290), ((-107, 215), (-108, 158), (-80, 112)), ((-58, 77), (-26, 62), (2, 66)), ((44, 72), (72, 112), (87, 168)), ((98, 206), (106, 246), (106, 290))), turn(.4, 10))
    bag = bez((-195, 279), ((-100, 281.5), (100, 281.5), (195, 279)), ((198, 420), (201, 590), (198.5, 690)), ((198, 702), (193, 706.5), (182, 706.5)), ((90, 710), (-80, 709), (-184, 706.5)), ((-194, 706), (-199, 701), (-199, 690)), ((-201, 590), (-198, 420), (-195, 279)))
    hem = lambda y: bez((-196, y), ((-100, y+2.5), (100, y+2.5), (196, y)))
    sewn = [q for m in (-1, 1) for x in (105*m,) for q in ([(x-11.5, 287), (x+11.5, 287), (x+11.5, 325), (x-11.5, 325), (x-11.5, 287)], [(x-11.5, 287), (x+11.5, 325)], [(x+11.5, 287), (x-11.5, 325)])]
    solid = lambda P, edge=3.2: f'<path fill="{COL["blk"]}" stroke="#fff" stroke-width="{edge}" paint-order="stroke" d="{d_(P)}Z"/>'
    thin = lambda Q: f'<path fill="none" stroke="#fff" stroke-width="1.2" d="{"".join(d_(q) for q in Q)}"/>'
    L = shape('d="M256.3 456.8h6.4v31.8h16v6.2h-22.4z"', COL["org"]); I = shape('d="M385.9 456.2h6.4v38h-6.4z"', COL["org"])
    B = lambda c: "".join(bar(*b, 5) for b in A["tote_bars"] if b[0] == c)
    art = B("nav")+B("wht")+"".join({"L": L, "I": I}.get(l[0]) or letter(*l) for l in A["tote"])+B("yel")+B("org")+B("blu")
    box = (-203, -4, 406, 716); N = json.load(open(OUT+"ya.json")); N["tote"] = {"w": box[2], "h": box[3]}; json.dump(N, open(OUT+"ya.json", "w"), indent=1)
    return flat("ya-tote.svg", box, f'<g stroke-linejoin="round">{solid(behind)}{solid(bag)}{thin([hem(303), hem(307)])}{solid(front)}{thin(sewn)}</g><g transform="translate(-207 -20)">{art}</g>')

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
    import young_alumni_print      # it draws with the letters of this file
    N = json.load(open(OUT+"ya.json")); src = lambda n: f"{r}{OUT}ya-{n}.svg?v={ver}"; _, _, w, h = A["pattern"]
    alt = {"backdrop": "Line drawing of the Young Alumni backdrop, a yellow sheet scattered with black, white and orange bars, hung on a black telescopic stand and seen from the front left",
           "shirt": "The black T-shirt, laid flat, Young Alumni across the chest in overlapping, turned coloured letters",
           "tote": "The black tote bag, laid flat, Young Alumni among scattered coloured bars"}
    figs = "".join(f'<figure class="piece"><img src="{src(n)}" width="{N[n]["w"]}" height="{N[n]["h"]}" alt="{t}" loading="lazy" decoding="async"></figure>' for n, t in alt.items())
    return (f'<section class="sec flow flow-row flow-set"><h2 class="sec-h">Young Alumni</h2><div class="flow-items"><figure class="piece"><img src="{src("pattern")}" width="{w}" height="{h}" '
            'alt="Young Alumni pattern: the name repeated in black, white and orange on yellow, with bars scattered across it" loading="lazy" decoding="async">'
            f'<figcaption>Pratt Young Alumni, identity and pattern for a global network of young professionals who graduated from Pratt</figcaption></figure></div>{young_alumni_print.html(r, ver)}<div class="flow-items ya-things">{figs}</div></section>')

if __name__ == "__main__":
    print(pattern()); backdrop(); print(shirt(), tote())
