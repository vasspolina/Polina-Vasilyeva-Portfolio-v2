"""Willow and Wu on the street: the film poster in a bus shelter, in a window, pasted along a wall, and on a billboard. Line drawings.

The page is black, so the drawings are white lines straight on it and only the printed things keep their paper. Parallel projection (axo.py),
sizes in inches. The shelter, the shop front and the hoarding are the usual New York ones and their sizes are estimates; the poster keeps
its own proportions (A series). The billboard is a 30-sheet board, 22 ft 8 in by 10 ft 5 in: the poster laid out again across it from its
own pieces, the two stills and the credits cut from the print file, the title from its vector (identity_shapes.json).

    python3 willow_street.py       writes assets/willow-and-wu/street-*.webp and willow_street.json, which identity_guides.py reads
"""
import json, math, os
from axo import *
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "assets/willow-and-wu")
PW, PH = 2480, 3508                                                     # the poster file
CUT = {"still-a": (281, 304, 2198, 968), "still-b": (281, 2166, 2198, 2859), "credits": (262, 2908, 2212, 3226)}

def eye(k, az, el):                                                     # el under zero looks down; the eye stands to the left
    a, e = math.radians(az), math.radians(el); s, c, q, e = math.sin(a), math.cos(a), math.sin(e), math.cos(e)
    v = View((c, s*q), (0, -e), (s, -c*q), k); v.v = (-s*e, -q, c*e); return v

class Scene:
    def __init__(s, V): s.V, s.items, s.pics, s.front, s.tail = V, [], [], [], ""
    def add(s, *items): s.items += items; return items[0]
    def over(s, *items): s.front += items; return items[0]            # stands in front of the printed things: drawn after them
    def pic(s, name, at, across, down, size):
        """A picture laid on a face: its top left corner, the edge along its width, the edge down its height."""
        V = s.V; a, u, w = V(at), V(add(at, across)), V(add(at, down)); iw, ih = size
        m = [(u[0]-a[0])/iw, (u[1]-a[1])/iw, (w[0]-a[0])/ih, (w[1]-a[1])/ih, a[0], a[1]]
        s.pics.append(f'<image href="{{r}}assets/willow-and-wu/{name}" width="{iw}" height="{ih}" preserveAspectRatio="none" transform="matrix({" ".join(f"{x:.5f}" for x in m)})"/>')
    def poster(s, at, across, n, w, small=False):
        """The poster, w wide, on a face; paper first, so it is white before the picture has loaded."""
        h = w*PH/PW; u = unit(across); A, Dn = tuple(t*w for t in u), (0, -h, 0)
        s.pics.append(f'<path fill="#fff" d="{path([s.V(p) for p in (at, add(at, A), add(add(at, A), Dn), add(at, Dn))])}"/>')
        s.pic("poster-600.webp" if small else "poster-1200.webp", at, A, Dn, (600, 849) if small else (1200, 1697))
    def title(s, at, w, n, color):
        """The title from its vector (identity_shapes.json), w wide, its top left corner at `at`."""
        T = json.load(open(os.path.join(HERE, "identity_shapes.json")))["willow"]["p"]
        tx0, ty0 = min(q["x"] for q in T), min(q["y"] for q in T); tw, th = max(q["x"]+q["w"] for q in T)-tx0, max(q["y"]+q["h"] for q in T)-ty0
        tmp = os.path.join(D, "street-title.svg")
        open(tmp, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{tx0} {ty0} {tw} {th}">' + "".join(f'<path transform="translate({q["x"]} {q["y"]})" fill-rule="evenodd" d="{q["d"]}"/>' for q in T) + "</svg>")
        t = Item([], name="title"); t.logo(tmp, at, (w, 0, 0), (0, -1, 0), n, color); s.tail += draw(s.V, [t], sort=False); os.remove(tmp); return w*th/tw
    def svg(s, label, margin=4):
        V = s.V; P = [V(p) for it in s.items+s.front for p in it.V]
        x0, y0 = min(p[0] for p in P)-margin, min(p[1] for p in P)-margin; w, h = max(p[0] for p in P)+margin-x0, max(p[1] for p in P)+margin-y0
        ink = lambda t: t.replace('fill="#fff" fill-rule="evenodd" stroke="#fff"', 'class="wf" fill-rule="evenodd"').replace(INK, "currentColor")   # faces take the colour of the page (css .wf) and hide what is behind them; lines take its ink
        return {"w": round(w), "h": round(h), "svg": f'<svg viewBox="{x0:.1f} {y0:.1f} {w:.1f} {h:.1f}" role="img" aria-label="{label}" stroke-linejoin="round" stroke-linecap="round">{ink(draw(V, s.items))}{"".join(s.pics)}{ink(draw(V, s.front)) if s.front else ""}{s.tail}</svg>'}

def rect(x0, y0, x1, y1, z=0): return [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), (x0, y0, z)]
def walk(x0, x1, z0, z1): return box(x0, -6, z0, x1, 0, z1, name="walk")       # the pavement, a kerb high

def shelter():
    """A New York bus shelter: steel posts, a glass back in three panes, a glass roof on its frame, a bench with dividers, the lit box
    at its end with a 4 by 6 ft panel, and the bus stop pole at the kerb."""
    s = Scene(eye(3.6, 57, -12)); L, Dp, H, f, e, up = 168, 58, 93, (0, 0, 1), (-1, 0, 0), (0, 1, 0)
    s.add(walk(-46, L+56, -Dp-26, 44))
    bx = (7, 58, 110, L-3)                                               # the back: posts, and a pane of glass between each two
    for i, x in enumerate(bx[1:3]): s.add(box(x, 0, -Dp, x+2.5, H, -Dp+2.5, name=f"mid{i}"))
    for i, (a, b) in enumerate(zip(bx, bx[1:])): s.add(box(a+(2.5 if i else 0)+.8, 9, -Dp+1, b-.8, 88, -Dp+1.6, cls="glass", name=f"pane{i}"))
    for i, z in enumerate((-Dp, -3)): s.add(box(L-3, 0, z, L, H, z+3, name=f"post{i}"))
    s.add(box(46, 17, -Dp+9, 148, 19, -Dp+23, name="seat"), *[box(x, 0, -Dp+14, x+3, 17, -Dp+18, name="leg") for x in (66, 126)],
          *[box(x, 19, -Dp+9, x+1, 23.5, -Dp+23, name="arm") for x in (80, 114)])
    s.add(box(-3, H, -Dp-1, L+3, H+3, 7, name="frame"))
    roof = s.add(box(-7, H+3, -Dp-4, L+7, H+4, 11, name="roof")); roof.line(*[[(x, H+4, -Dp-4), (x, H+4, 11)] for x in (bx[1]+1.25, bx[2]+1.25)], n=up)
    s.add(*[box(1, 0, z, 6, 5, z+6, name="foot") for z in (-Dp+6, -12)])
    ad = s.add(box(0, 5, -Dp+3, 7, H, -3, name="panel")); w = 46; h = w*PH/PW; zc = -Dp/2; z0 = zc-w/2; y1 = 48+h/2
    R = lambda ya, yb, za, zb: [(0, ya, za), (0, ya, zb), (0, yb, zb), (0, yb, za), (0, ya, za)]
    ad.line(R(12, 84, zc-24.5, zc+24.5), R(y1-h-1, y1+1, z0-1, z0+w+1), n=e)
    s.poster((0, y1, z0), (0, 0, 1), e, w)
    x, z = L+34, 26                                                      # the bus stop: a pole, its round sign and the route panel under it
    s.add(rod((x, 0, z), (x, 122, z), 1.1, name="pole"), extrude(circle(8, x, 112), z+1.1, z+1.7, "xy", name="sign"), box(x-6, 80, z+1.1, x+6, 100, z+1.7, name="routes"))
    return s.svg("New York bus shelter with the Willow and Wu poster in its lit panel, a bench under the glass roof and the bus stop pole at the kerb, line drawing seen from the left")

def window():
    """A shop front: pilasters, a cornice, the door with its transom, and one tall window. On the glass the poster is laid out again as
    cut vinyl, with no sheet behind it: the title and the credits as white letters, the two stills printed."""
    s = Scene(eye(3.1, 30, -11)); W, H, f = 230, 180, (0, 0, 1)
    s.add(walk(-30, W+30, -30, 54))
    o = s.add(box(0, 0, -30, W, H, 0, name="front")); g = (20, 14, 142, 141)
    o.line(rect(*g), rect(g[0]+2, g[1]+2, g[2]-2, g[3]-2), [(166, 3, 0), (166, 141, 0), (212, 141, 0), (212, 3, 0)], rect(169, 3, 209, 104), rect(175, 18, 203, 98),
           [(166, 107, 0), (212, 107, 0)], rect(169, 110, 209, 138), [(0, 145, 0), (W, 145, 0)], n=f)
    s.add(*[box(a, 0, 0, b, 145, 3, name=f"pilaster{a}") for a, b in ((0, 12), (150, 160), (218, W))], box(12, 0, 0, 150, 12, 1.5, name="bulkhead"), box(12, 12, 0, 150, 14, 3, name="sill"),
          box(160, 0, 0, 218, 3, 3, name="step"), box(-3, 163, 0, W+3, 171, 7, name="cornice"), box(-1, H, -31, W+1, H+3, 1, name="coping"), pipe([(179, 46, 1.2), (179, 64, 1.2)], .3, name="pull"))
    M, G = 7, 4; x0, top = g[0]+M, g[3]-M; cw = g[2]-g[0]-2*M
    y = top-s.title((x0, top, 0), cw, f, "#fff")-5
    ws = (cw-G)/2
    for i, n_ in enumerate(("still-a", "still-b")): c = CUT[n_]; hs = ws*(c[3]-c[1])/(c[2]-c[0]); s.pic(f"street-{n_}.webp", (x0+i*(ws+G), y, 0), (ws, 0, 0), (0, -hs, 0), (c[2]-c[0], c[3]-c[1]))
    c = CUT["credits"]; hc = cw*(c[3]-c[1])/(c[2]-c[0]); s.pic("street-credits-w.webp", (x0, y-hs-5, 0), (cw, 0, 0), (0, -hc, 0), (c[2]-c[0], c[3]-c[1]))
    return s.svg("Shop front with Willow and Wu as cut vinyl on its window: the title in white letters across the glass, two stills under it, the credits below. Line drawing seen from the left")

def wall():
    """A New York poster wall: a plywood hoarding, 8 ft high, under a sidewalk shed, the poster pasted edge to edge along it in two rows.
    The shed stands on posts 8 ft apart, knee braced at the kerb, with a deck and a plywood parapet above."""
    s = Scene(eye(2.25, 34, -12)); n, w, f = 9, 32, (0, 0, 1); h = w*PH/PW; L, Z, Y = n*w+32, 72, 114
    s.add(walk(-30, L+44, -26, Z+30), box(0, 0, -4, L, 96, 0, name="hoarding"))
    for r in range(2):
        for i in range(n): s.poster((16+i*w, 3+(2-r)*h, 0), (1, 0, 0), f, w, small=True)
    X = [16+96*i for i in range(4)]
    for i, x in enumerate(X):
        for j, z in enumerate((2, Z-5)): s.over(box(x-1.5, 1.5, z, x+1.5, Y, z+3, name=f"post{i}{j}"), box(x-5, 0, z-1.5, x+5, 1.5, z+4.5, name=f"sill{i}{j}"))
        s.over(box(x-1.5, Y, 0, x+1.5, Y+4, Z, name=f"beam{i}"))
    s.over(box(8, Y+4, 0, L-8, Y+6, Z, name="deck"), box(8, Y+6, 0, L-8, Y+48, 1.5, name="back"), box(8, Y+6, 1.5, 9.5, Y+48, Z-1.5, name="end0"), box(L-9.5, Y+6, 1.5, L-8, Y+48, Z-1.5, name="end1"))
    p = s.over(box(8, Y+6, Z-1.5, L-8, Y+48, Z, name="parapet")); p.line(*[[(x, Y+6, Z), (x, Y+48, Z)] for x in X[1:3]], n=f)
    for i, x in enumerate(X):                                            # knee braces under the deck, along the kerb
        for d in (-1, 1):
            if 0 <= i+d < len(X): s.over(pipe([(x+d*1.5, Y-18, Z-3.5), (x+d*19.5, Y, Z-3.5)], .35, name="brace"))
    return s.svg("New York poster wall: a plywood hoarding under a sidewalk shed, the Willow and Wu poster pasted edge to edge along it in two rows. Line drawing seen from the left")

BW, BH = 272, 125                                                       # a 30-sheet board
def billboard():
    """The board on the roof of a low building, seen from the street."""
    s = Scene(eye(2.1, 32, 15)); W, H, Dp, f, e = 340, 204, 220, (0, 0, 1), (-1, 0, 0)
    o = s.add(box(0, 0, -Dp, W, H, 0, name="building")); o.F = [q for q in o.F if newell(q[0])[1] > -.9]; o.V = [q for q in o.V if q != (W, 0, -Dp)]       # it stands on the street: no underside, and its hidden far corner takes no room
    for at, run, m, n in ((lambda a, y: (a, y, 0), W, 5, f), (lambda a, y: (0, y, -a), Dp, 3, e)):
        c = run/m; R = lambda a, b, y, t: [at(a, y), at(b, y), at(b, t), at(a, t), at(a, y)]
        o.line([at(0, H-10), at(run, H-10)], [at(0, 118), at(run, 118)], *[R(j*c+c/2-17, j*c+c/2+17, y, y+62) for j in range(m) for y in (132,)], n=n)
        if n == f: o.line(*[R(j*c+10, (j+1)*c-10, 0 if j == 2 else 18, 104) for j in range(m)], n=n)
    x0, y0, z1 = (W-BW)/2, H+46, -10
    for i, x in enumerate((x0+30, W/2-4, x0+BW-38)): s.add(box(x, H, z1-16, x+8, y0+BH, z1-8, name=f"leg{i}"))
    s.add(box(x0-6, y0-6, z1, x0+BW+6, y0-4, z1+22, name="catwalk"))
    b = s.add(box(x0-4, y0-4, z1-8, x0+BW+4, y0+BH+4, z1, name="board")); b.line(rect(x0, y0, x0+BW, y0+BH, z1), n=f)
    for i in range(4): x = x0+34+i*68; s.add(pipe([(x, y0-4, z1+22), (x, y0+4, z1+30)], .5, name="lamp"))
    # the artwork: the title and the credits on the left, the two stills on the right, one margin all round
    M, G = 12, 12; top = y0+BH-M; low = y0+M; hs = (BH-2*M-6)/2; a = CUT["still-a"]; ws = hs*(a[2]-a[0])/(a[3]-a[1]); xs = x0+BW-M-ws; wl = xs-G-x0-M
    s.pics.append(f'<path fill="#fff" d="{path([s.V(p) for p in rect(x0, y0, x0+BW, y0+BH, z1)[:4]])}"/>')
    for n_, y in (("still-a", top), ("still-b", low+hs)): c = CUT[n_]; s.pic(f"street-{n_}.webp", (xs, y, z1), (ws, 0, 0), (0, -hs, 0), (c[2]-c[0], c[3]-c[1]))
    c = CUT["credits"]; hc = wl*(c[3]-c[1])/(c[2]-c[0]); s.pic("street-credits.webp", (x0+M, low+hc, z1), (wl, 0, 0), (0, -hc, 0), (c[2]-c[0], c[3]-c[1]))
    s.title((x0+M, top, z1), wl, f, "#000")
    return s.svg("Billboard on the roof of a low building with Willow and Wu across it: title and credits on the left, two stills on the right. Line drawing seen from the street")

def main():
    from PIL import Image
    im = Image.open(os.path.join(D, "poster-2480.webp")).convert("RGB")
    for n, c in CUT.items(): im.crop(c).save(os.path.join(D, f"street-{n}.webp"), quality=86, method=6)
    a = im.crop(CUT["credits"]).convert("L").point(lambda v: 255-v)       # the credits as white letters with nothing behind them, for the glass
    Image.merge("RGBA", (*[Image.new("L", a.size, 255)]*3, a)).save(os.path.join(D, "street-credits-w.webp"), quality=90, method=6, exact=True)
    out = {"shelter": shelter(), "window": window(), "wall": wall(), "billboard": billboard()}
    json.dump(out, open(os.path.join(HERE, "willow_street.json"), "w"))
    open(os.path.join(HERE, "_mockup/willow/street.html"), "w").write('<body style="background:#000;color:#fff;margin:20px"><style>.wf{fill:#000;stroke:#000}svg path{vector-effect:non-scaling-stroke}svg{overflow:visible}</style>' + "".join(f'<div style="width:{v["w"]*1.25:.0f}px;margin:60px auto">{v["svg"].replace("{r}", "../../")}</div>' for v in out.values()))
    for k, v in out.items(): print(k, v["w"], "x", v["h"], len(v["svg"])//1024, "KB")
if __name__ == "__main__": main()
