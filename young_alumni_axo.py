"""Pratt Young Alumni: the pattern as vector, and the backdrop, T-shirt and tote bag as axonometric line drawings.

    python3 young_alumni_axo.py        # writes assets/pratt/ya-*.svg

young_alumni.json holds the artwork measured on the 2018 portfolio pictures: letters as [letter, colour, centre x, y, turn, scale x, y],
bars as [colour, x0, y0, x1, y1]. The letters are the ones in identity_shapes.json. Sizes of the objects are estimated from the
pictures, so no ruler is drawn; the shirt and bag are black in life and drawn white.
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

def pattern():
    x, y, w, h = A["pattern"]; s = f'<path fill="{COL["yel"]}" d="M{x} {y}h{w}v{h}h{-w}Z"/>'
    s += "".join(letter(*l, dx=301*i, dy=172.5*j) for i in range(4) for j in range(5) for l in A["cell"])+"".join(bar(*b, 4.6) for b in A["pattern_bars"])
    return flat("ya-pattern.svg", (x, y, w, h), s)

def cubic(p, a, b, q, n=14): return [tuple((1-t)**3*p[i]+3*t*(1-t)**2*a[i]+3*t*t*(1-t)*b[i]+t**3*q[i] for i in (0, 1)) for t in [j/n for j in range(n+1)]]
def mirror(P): return P+[(-x, y) for x, y in P[::-1] if abs(x) > 1e-9]

# ---------- T-shirt: outline measured on the picture in pixels from its centre line and top; the body is taken as 18 in across ----------
def shirt(k=18.2, i=.043):
    P = lambda Q: [(x*i, (693-y)*i) for x, y in Q]; F = lambda Q, z=.2: [(*p, z) for p in P(Q)]; n = (0, 0, 1)
    side = [(-206, 693), (-208, 334), (-240, 347), (-355, 243)]+cubic((-355, 243), (-270, 150), (-240, 82), (-196, 52))[1:]+cubic((-196, 52), (-160, 36), (-120, 18), (-90, 0), 8)[1:]
    back = extrude(P(mirror(side+cubic((-90, 0), (-55, 17), (-25, 19), (0, 19), 10)[1:])), 0, .1, name="back")
    front = extrude(P(mirror(side+cubic((-90, 0), (-80, 40), (-40, 58), (0, 58), 12)[1:])), .1, .2, name="front")
    front.line(F(mirror(cubic((-113, 12), (-100, 62), (-50, 82), (0, 82)))), F([(-206, 681), (206, 681)]),
               *[F([(m*x, y) for x, y in cubic((-208, 334), (-196, 250), (-180, 140), (-196, 52))]) for m in (1, -1)], *[F([(m*343, 232), (m*229, 335)]) for m in (1, -1)], n=n)
    back.line(F(mirror(cubic((-84, 14), (-55, 34), (-25, 38), (0, 38))), .1), n=n)
    # the L of the shirt is drawn longer than the typeface's
    L = shape('d="M268.4 331.7h14.6v83.6h38.7v14.4h-53.3z"', COL["org"])
    art = flat("ya-shirt-art.svg", (180, 180, 330, 310), "".join(L if l[0] == "L" else letter(*l, edge=.9/(k*i)) for l in A["shirt"]))
    front.logo(art, (*P([(180-359, 180-21)])[0], .2), (330*i, 0, 0), (0, -1, 0), n)
    return iso(k), [back, front]

# ---------- tote bag: 15 in across ----------
def tote(k=21.6, i=.038):
    P = lambda Q: [(x*i, (705-y)*i) for x, y in Q]; F = lambda Q, z: [(*p, z) for p in P(Q)]; n = (0, 0, 1)
    strap = P(mirror([(-122, 278)]+cubic((-122, 278), (-112, 60), (-70, 0), (0, 0))[1:])+mirror([(-88, 278)]+cubic((-88, 278), (-80, 92), (-52, 32), (0, 32))[1:])[::-1])
    back = extrude(strap, .02, .06, name="back handle"); front = extrude(strap, .24, .28, name="front handle")
    bag = extrude(P([(-197, 705), (197, 705), (197, 278), (-197, 278)]), 0, .3, name="bag")
    bag.line(F([(-197, 306), (197, 306)], .3), *[F([(x, 278), (x, 306)], .3) for x in (-122, -88, 88, 122)], n=n)
    L = shape('d="M256.3 456.8h6.4v31.8h16v6.2h-22.4z"', COL["org"]); I = shape('d="M385.9 456.2h6.4v38h-6.4z"', COL["org"]); h = .9/(k*i)
    B = lambda c: "".join(bar(*b, 5, h) for b in A["tote_bars"] if b[0] == c)
    s = B("nav")+B("wht")+"".join({"L": L, "I": I}.get(l[0]) or letter(*l, edge=h) for l in A["tote"])+B("yel")+B("org")+B("blu")
    art = flat("ya-tote-art.svg", (10, 360, 395, 300), s); bag.logo(art, (*P([(10-206, 360-3)])[0], .3), (395*i, 0, 0), (0, -1, 0), n)
    return iso(k), [back, front, bag]

# ---------- backdrop: a 10 x 8 ft sheet on a telescopic stand ----------
def backdrop(k=3.86):
    yel = style("yel", COL["yel"]); W, H, y0 = 120, 120/1.35, 7; top, low = 3.7, 3.2; items = []
    sheet = extrude([(0, y0), (W, y0), (W, y0+low+H+top), (0, y0+low+H+top)], -.4, .4, cls=yel, name="sheet")
    sheet.line([(0, y0+low, .4), (W, y0+low, .4)], [(0, y0+low+H, .4), (W, y0+low+H, .4)], n=(0, 0, 1), w=HAIR)
    s = "".join(bar(k_, a*1350, b*1000, c*1350, d*1000, 4.7) for k_, a, b, c, d in A["backdrop_bars"])
    sheet.logo(flat("ya-backdrop-art.svg", (0, 0, 1350, 1000), s), (0, y0+low+H, .4), (W, 0, 0), (0, -1, 0), (0, 0, 1)); items.append(sheet)
    T = y0+low+H+top; up = lambda x, a, b, r, name: rod((x, a, 0), (x, b, 0), r, name=name)
    for x, m in ((-3.6, -1), (W+3.6, 1)):
        a, b = 47, 88
        items += [extrude([(-13, 0), (13, 0), (13, 1), (3.4, 4.6), (-3.4, 4.6), (-13, 1)], x-2, x+2, "zy", name="foot"), up(x, 4.6, a, 1.3, "lower tube"), up(x, a, a+4, 1.75, "collar"), up(x, a+4, b, 1.1, "tube"), up(x, b, b+4, 1.55, "collar"), up(x, b+4, T+1.5, .9, "top tube")]
        for y, r in ((y0+low/2, 1.3), (T-top/2, .9)):
            c = x-m*r; e = 0 if m < 0 else W
            items += [rod((min(c, e), y, 0), (max(c, e), y, 0), .75, name="crossbar"), rod((min(x+m*r, x+m*(r+1.6)), y, 0), (max(x+m*r, x+m*(r+1.6)), y, 0), 1.3, name="knob")]
    return iso(k), items

def html(r, ver):
    """The Young Alumni section of the Pratt page."""
    N = json.load(open(OUT+"ya.json")); src = lambda n: f"{r}{OUT}ya-{n}.svg?v={ver}"; _, _, w, h = A["pattern"]
    alt = {"backdrop": "Line drawing of the Young Alumni backdrop, a yellow sheet scattered with black, white and orange bars, hung on a telescopic stand and seen from the front left",
           "shirt": "Line drawing of the T-shirt, Young Alumni across the chest in overlapping, turned coloured letters",
           "tote": "Line drawing of the tote bag, Young Alumni among scattered coloured bars"}
    figs = "".join(f'<figure class="piece"><img src="{src(n)}" width="{N[n]["w"]}" height="{N[n]["h"]}" alt="{t}" loading="lazy" decoding="async"></figure>' for n, t in alt.items())
    return (f'<section class="sec flow flow-row flow-set"><h2 class="sec-h">Young Alumni</h2><div class="flow-items"><figure class="piece"><img src="{src("pattern")}" width="{w}" height="{h}" '
            'alt="Young Alumni pattern: the name repeated in black, white and orange on yellow, with bars scattered across it" loading="lazy" decoding="async">'
            f'<figcaption>Pratt Young Alumni, identity and pattern for a global network of young professionals who graduated from Pratt</figcaption></figure>{figs}</div></section>')

if __name__ == "__main__":
    print(pattern()); S = Sheet(OUT, "ya")
    for name, f in (("backdrop", backdrop), ("shirt", shirt), ("tote", tote)): V, I = f(); S.save(name, V, I)
    for f in ("shirt", "tote", "backdrop"): os.remove(f"{OUT}ya-{f}-art.svg")
