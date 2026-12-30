"""Indoor Plant Care silk scarves, axonometric line drawings (axo.py): a scarf with the monstera and the name, spread on the floor with one
corner turned back, and a very large one with the four drops, hung from a rail beside a flowerpot.

The cloth is a surface; the hem, the folds and the print are laid on it point by point, so the print bends with the silk. The drops and the name are
the vectors of the identity file. Sizes in centimetres, both chosen here: 90 x 90, and 180 x 180 on a rail 200 high.

    python3 indoor_silk.py      # writes assets/indoor-plant-care/guide/silk-*.svg
"""
import json, math, os, re
from axo import iso, box, rod, turned, draw, path, HAIR, FINE, INK
from indoor_plants import FERN, LEAF, MOSS, BLOOM, WATER
from indoor_square import field
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "assets/indoor-plant-care/guide/")
OL = json.load(open(os.path.join(HERE, "indoor_outlines.json"))); DROPS = [(MOSS, 0, -6.13), (BLOOM, 0, 88.6), (WATER, -47.38, 41.22), (LEAF, 47.38, 41.24)]

def flat(d, fine=1.0):
    """The path as lists of points no further than fine apart, so that every line can bend."""
    out, P, c, st = [], [], (0, 0), (0, 0)
    def to(p):
        n = max(1, math.ceil(math.dist(P[-1], p) / fine)); a = P[-1]; P.extend((a[0] + (p[0] - a[0]) * i / n, a[1] + (p[1] - a[1]) * i / n) for i in range(1, n + 1))
    for op, a in re.findall(r"([MLHVCZ])([^MLHVCZ]*)", d):
        v = [float(x) for x in re.findall(r"-?\d*\.?\d+", a)]
        if op == "M":
            if P: out.append((P, False))
            c = st = (v[0], v[1]); P = [c]; v = v[2:]; op = "L"
        if op == "Z": to(st); out.append((P, True)); P = []; c = st
        elif op == "C":
            for j in range(0, len(v), 6):
                q = [c] + [(v[j + i], v[j + i + 1]) for i in (0, 2, 4)]; n = max(4, math.ceil((math.dist(q[0], q[1]) + math.dist(q[1], q[2]) + math.dist(q[2], q[3])) / fine))
                P.extend(tuple((1 - t) ** 3 * q[0][k] + 3 * t * (1 - t) ** 2 * q[1][k] + 3 * t * t * (1 - t) * q[2][k] + t ** 3 * q[3][k] for k in (0, 1)) for t in (i / n for i in range(1, n + 1))); c = q[3]
        else:
            for p in ([(x, None) for x in v] if op == "H" else [(None, y) for y in v] if op == "V" else list(zip(v[::2], v[1::2]))):
                p = (c[0] if p[0] is None else p[0], c[1] if p[1] is None else p[1]); to(p); c = p
    if P: out.append((P, False))
    return out

class Cloth:
    """at(u, v) is the place in space of a point of the scarf, u across and v down its face."""
    def __init__(s, V, at): s.P = lambda q: V(at(*q))
    def lay(s, d, m=lambda p: p, fine=.7): return "".join(path([s.P(m(p)) for p in P], z) for P, z in flat(d, fine))
    def pts(s, P): return path([s.P(p) for p in flat("M" + "L".join(f"{x} {y}" for x, y in P) + "Z", .8)[0][0]])
def fill(d, c): return f'<path fill="{c}" fill-rule="evenodd" d="{d}"/>'
def line(d, c=INK, w=FINE): return f'<path fill="none" stroke="{c}" stroke-width="{w}" d="{d}"/>'
def save(name, body, pts, m=4):
    X, Y = [p[0] for p in pts], [p[1] for p in pts]; x, y, w, h = min(X) - m, min(Y) - m, max(X) - min(X) + 2 * m, max(Y) - min(Y) + 2 * m
    open(f"{OUT}silk-{name}.svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x:.1f} {y:.1f} {w:.1f} {h:.1f}" stroke-linejoin="round" stroke-linecap="round">{body}</svg>\n'); return round(w), round(h)
def nums(d): v = [float(q) for q in re.findall(r"-?\d+\.?\d*", d)]; return list(zip(v[::2], v[1::2]))

def plant(ground="#fff", edge=WATER, S=90, B=5, T=15, F=13):
    """S the side, B the border, T the border with the name, F how far the turned corner is folded in along each edge."""
    V = iso(5.6)
    def at(u, v): return (u, 1.5 + 1.5 * math.sin(u * .105 + v * .035 + .6) * math.sin(v * .06 + .5) + .9 * math.sin(v * .12 - u * .05), v)
    c = Cloth(V, at); body = [(0, 0), (S, 0), (S, S - F), (S - F, S), (0, S)]; out = c.pts(body); o = fill(out, edge)
    o += f'<clipPath id="c"><path d="{out}"/></clipPath><g clip-path="url(#c)">' + fill(c.pts([(B, B), (S - B, B), (S - B, S - T), (B, S - T)]), ground)
    k = (S - 2 * B) / 1000; o += re.sub(r'(?<= d=")[^"]*', lambda t: c.lay(t[0], lambda p: (B + p[0] * k, B + p[1] * k), 14), field(1000, (S - T - B) / k))
    s = (S - B - F - 7) / 660; o += fill(c.lay(OL["word"], WORD(lambda p: (B + (p[0] + 330) * s, S - T / 2 + p[1] * s + .1)), 6), "#fff")
    o += line(c.pts([(1.1, 1.1), (S - 1.1, 1.1), (S - 1.1, S - 1.1), (1.1, S - 1.1)]), "#fff", FINE) + "</g>"
    # the corner turned back: the wrong side of the silk, a little above the right side
    a, b = (S, S - F), (S - F, S); lift = lambda u, v: (lambda p: (p[0], p[1] + 2.2 * math.sin(math.pi * min(1, max(0, (2 * S - F - u - v) / F)) ) + .4, p[2]))(at(u, v))
    f = Cloth(V, lift); edges = "M" + f"{a[0]} {a[1]}L{S - F} {S - F}L{b[0]} {b[1]}"; bow = [((a[0] + (b[0] - a[0]) * i / 20) + .9 * math.sin(math.pi * i / 20), (a[1] + (b[1] - a[1]) * i / 20) + .9 * math.sin(math.pi * i / 20)) for i in range(21)]
    P = [f.P(p) for p in flat(edges, .8)[0][0]] + [c.P(p) for p in bow[::-1]]; d = path(P); o += fill(d, "#fff") + line(d, INK, HAIR)
    h = 1.1; o += line(path([f.P(p) for p in flat(f"M{S - F + h} {S - .2 - 1.2}L{S - F + h} {S - F + h}L{S - 1.4} {S - F + h}", .8)[0][0]], False))
    return save("plant", o, nums(out) + P)

XW = [float(v) for v in re.findall(r"-?\d+\.?\d*", OL["word"])]
def WORD(m):
    """The name centred on 0, 0."""
    P = [p for Q, _ in flat(OL["word"], 50) for p in Q]; cx = (min(p[0] for p in P) + max(p[0] for p in P)) / 2; cy = (min(p[1] for p in P) + max(p[1] for p in P)) / 2; k = 660 / (max(p[0] for p in P) - min(p[0] for p in P))
    return lambda p: m(((p[0] - cx) * k, (p[1] - cy) * k))

def drops(S=180, H=206):
    V = iso(3.1); R = 1.4; x0 = 10
    def at(u, v):
        g = (v / S) ** .8; w = u + 7 * math.sin(v / S * 1.3)
        z = g * (5.2 * math.sin(w * .098 + .4) + 3.0 * math.sin(w * .171 + 1.9)) + (1 - g) * .7 * math.sin(w * .2)
        return (x0 + u * .97, H - v + 1.2 * g * math.sin(w * .09), z + R + .2)
    c = Cloth(V, at); out = c.pts([(0, 0), (S, 0), (S, S), (0, S)]); W = x0 * 2 + S * .97
    # the rail stands on two flat feet
    t = 3; back = [box(-t, 0, -34, 0, t, 34), box(W, 0, -34, W + t, t, 34)]; post = [box(-t, t, -t / 2, 0, H + t, t / 2), box(W, t, -t / 2, W + t, H + t, t / 2)]
    o = draw(V, back + post) + draw(V, [rod((0, H, 0), (W, H, 0), R)]) + fill(out, "#fff")
    k = .93; art = "".join(fill(c.lay(OL["drop"], lambda p, a=a, b=b: (S / 2 + (a + p[0]) * k, S / 2 + (b + p[1]) * k), 1.2), f) for f, a, b in DROPS)
    # folds: along the crests and the hollows of the cloth, from the hem up
    F = []
    def z(u, v): return at(u, v)[2]
    def follow(u, v0):
        P, s = [], None
        for j in range(60):
            v = S - (S - v0) * j / 59; best = min((abs(z(u + e + .05, v) - z(u + e - .05, v)), abs(e), u + e) for e in [q * .1 for q in range(-14, 15)]); u = best[2]
            if not 1 < u < S - 1: break
            P.append((u, v))
        return P
    us = [u * .5 for u in range(4, 2 * S - 4)]; ex = [u for u in us if (z(u, S) - z(u - .5, S)) * (z(u + .5, S) - z(u, S)) <= 0]; reach = (.16, .42, .3, .56, .22, .48, .12, .36, .6, .26)
    for i, u in enumerate(ex): F.append(path([c.P(p) for p in follow(u, S * reach[i % 10])], False))
    f = "".join(F); o += line(f) + art + f'<clipPath id="a"><path d="{"".join(re.findall(chr(32) + "d=" + chr(34) + "([^" + chr(34) + "]*)", art))}"/></clipPath><g clip-path="url(#a)">{line(f, "#fff", .9)}</g>'
    o += line(c.pts([(1.6, 1.6), (S - 1.6, 1.6), (S - 1.6, S - 1.6), (1.6, S - 1.6)])) + line(out, INK, HAIR)
    # a 28 cm flowerpot, for the size
    px, pz = 150, 74; pot = turned([(9.5, 0), (12.6, 21), (14.4, 21), (15, 27)], x=px, z=pz)
    pot = pot if isinstance(pot, list) else [pot]; o += draw(V, pot)
    P = nums(out) + [V(p) for it in back + post + pot for p in it.V]; return save("drops", o, P)

if __name__ == "__main__":
    json.dump({"plant": plant(), "drops": drops()}, open(OUT + "silk.json", "w")); print(open(OUT + "silk.json").read())
