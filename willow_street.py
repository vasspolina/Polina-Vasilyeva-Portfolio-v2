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
    def __init__(s, V): s.V, s.items, s.pics = V, [], []
    def add(s, *items): s.items += items; return items[0]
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
    def svg(s, label, margin=4):
        V = s.V; P = [V(p) for it in s.items for p in it.V]
        x0, y0 = min(p[0] for p in P)-margin, min(p[1] for p in P)-margin; w, h = max(p[0] for p in P)+margin-x0, max(p[1] for p in P)+margin-y0
        body = draw(V, s.items).replace('fill="#fff" fill-rule="evenodd" stroke="#fff"', 'class="wf" fill-rule="evenodd"').replace(INK, "currentColor")   # faces take the colour of the page (css .wf) and hide what is behind them; lines take its ink
        return {"w": round(w), "h": round(h), "svg": f'<svg viewBox="{x0:.1f} {y0:.1f} {w:.1f} {h:.1f}" role="img" aria-label="{label}" stroke-linejoin="round" stroke-linecap="round">{body}{"".join(s.pics)}</svg>'}

def rect(x0, y0, x1, y1, z=0): return [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), (x0, y0, z)]
def walk(x0, x1, z0, z1): return box(x0, -6, z0, x1, 0, z1, name="walk")       # the pavement, a kerb high

def shelter():
    """A New York bus shelter: glass back and roof on four posts, a bench, and the lit panel at its end, 4 by 6 ft."""
    s = Scene(eye(3.6, 57, -12)); L, Dp, H, f = 168, 58, 102, (0, 0, 1)
    s.add(walk(-46, L+40, -Dp-26, 44))
    back = s.add(box(6, 8, -Dp, L-3, 94, -Dp+1.2, name="back")); back.line(*[[(x, 8, -Dp+1.2), (x, 94, -Dp+1.2)] for x in (6+(L-9)/3, 6+2*(L-9)/3)], n=f)
    for i, (x, z) in enumerate(((L-3, -Dp), (L-3, -3))): s.add(box(x, 0, z, x+3, H-4, z+3, name=f"post{i}"))
    s.add(box(40, 17, -Dp+8, 150, 19.5, -Dp+22, name="seat"), *[box(x, 0, -Dp+13, x+3, 17, -Dp+17, name="leg") for x in (52, 135)])
    s.add(box(-6, H-4, -Dp-3, L+6, H, 5, name="roof"))
    ad = s.add(box(0, 0, -Dp+2, 6, H-4, -2, name="panel")); w = 48; z0 = -Dp/2-w/2; h = w*PH/PW; y1 = 16+h
    ad.line([(0, y, z) for y, z in ((y1+3, z0-3), (y1+3, z0+w+3), (13, z0+w+3), (13, z0-3), (y1+3, z0-3))], n=(-1, 0, 0))
    s.poster((0, y1, z0), (0, 0, 1), (-1, 0, 0), w)
    return s.svg("Bus shelter with the Willow and Wu poster in its panel, line drawing seen from the left")

def window():
    """A shop front: one window with the poster hung in it, the door beside it."""
    s = Scene(eye(3.1, 30, -11)); W, H, f = 214, 150, (0, 0, 1)
    s.add(walk(-30, W+30, -30, 50))
    o = s.add(box(0, 0, -30, W, H, 0, name="front")); w = 68; h = w*PH/PW
    o.line(rect(14, 20, 134, 124), rect(17, 23, 131, 121), rect(150, 0, 198, 124), rect(154, 0, 194, 96), [(150, 100, 0), (198, 100, 0)], [(158, 44, 0), (158, 58, 0)],
           [(0, 134, 0), (W, 134, 0)], [(0, 14, 0), (150, 14, 0)], [(198, 14, 0), (W, 14, 0)], n=f)
    s.poster((74-w/2, 72+h/2, 0), (1, 0, 0), f, w)
    return s.svg("Shop window with the Willow and Wu poster hung in it, line drawing seen from the left")

def wall():
    """A hoarding, 8 ft high, with the poster pasted along it in two rows."""
    s = Scene(eye(2.25, 34, -12)); n, w = 14, 24; h = w*PH/PW; L = n*w+40
    s.add(walk(-30, L+30, -26, 46))
    o = s.add(box(0, 0, -5, L, 96, 0, name="hoarding")); o.line([(0, 90, 0), (L, 90, 0)], [(0, 6, 0), (L, 6, 0)], n=(0, 0, 1))
    for r in range(2):
        for i in range(n): s.poster((20+i*w, 14+(2-r)*h, 0), (1, 0, 0), (0, 0, 1), w, small=True)
    return s.svg("Hoarding with the Willow and Wu poster pasted along it in two rows, line drawing seen from the left")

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
    T = json.load(open(os.path.join(HERE, "identity_shapes.json")))["willow"]["p"]
    tx0, ty0 = min(q["x"] for q in T), min(q["y"] for q in T); tw, th = max(q["x"]+q["w"] for q in T)-tx0, max(q["y"]+q["h"] for q in T)-ty0
    tmp = os.path.join(D, "street-title.svg")
    open(tmp, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{tx0} {ty0} {tw} {th}">' + "".join(f'<path transform="translate({q["x"]} {q["y"]})" fill-rule="evenodd" d="{q["d"]}"/>' for q in T) + "</svg>")
    t = Item([], name="title"); t.logo(tmp, (x0+M, top, z1), (wl, 0, 0), (0, -1, 0), f, "#000"); title = draw(s.V, [t], sort=False); os.remove(tmp)
    o = s.svg("Billboard on the roof of a low building with Willow and Wu across it: title and credits on the left, two stills on the right. Line drawing seen from the street")
    o["svg"] = o["svg"].replace("</svg>", title+"</svg>"); return o

def main():
    from PIL import Image
    im = Image.open(os.path.join(D, "poster-2480.webp")).convert("RGB")
    for n, c in CUT.items(): im.crop(c).save(os.path.join(D, f"street-{n}.webp"), quality=86, method=6)
    out = {"shelter": shelter(), "window": window(), "wall": wall(), "billboard": billboard()}
    json.dump(out, open(os.path.join(HERE, "willow_street.json"), "w"))
    for k, v in out.items(): print(k, v["w"], "x", v["h"], len(v["svg"])//1024, "KB")
if __name__ == "__main__": main()
