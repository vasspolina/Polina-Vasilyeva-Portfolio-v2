"""Indoor Plant Care illustrations: seven potted plants drawn with the logo's drop.

Every leaf, pad and flower is the drop from indoor_outlines.json, turned about its tip and scaled; every pot is the
same drop with its ends cut flat. Flat brand colours, white gaps in place of outlines. Units are the drop's own,
the floor is y = 0.

    import indoor_plants; indoor_plants.html()
"""
import json, math, os
DROP = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "indoor_outlines.json")))["drop"]
FERN, LEAF, MOSS, BLOOM, WATER = "#027725", "#009C1F", "#837A02", "#F37702", "#0589CA"
LONG = 82.48   # tip to crown

def leaf(x, y, turn, k, fill, thin=1, up=False):
    """A drop held at x, y and turned from upright. thin narrows it; up holds it by the round end, tip in the air."""
    sx = k * thin
    t = f"translate(0 {-LONG * k:.2f}) scale({sx:.3f} {-k:.3f})" if up else (f"scale({k:.3f})" if thin == 1 else f"scale({sx:.3f} {k:.3f})")
    return (f'<g transform="translate({x:.1f} {y:.1f}) rotate({turn:.1f})"><g class="ig-grow"><g class="ig-lean">'
            f'<path fill="{fill}" transform="{t}" d="{DROP}"/></g></g></g>')

def stem(d, fill, w=5):
    return f'<path class="ig-stem" d="{d}" fill="none" stroke="{fill}" stroke-width="{w}" stroke-linecap="round"/>'

def _cut(p, a, b):
    """The part of a cubic between a and b."""
    def split(q, t):
        m = lambda u, v: (u[0] + (v[0] - u[0]) * t, u[1] + (v[1] - u[1]) * t)
        ab, bc, cd = m(q[0], q[1]), m(q[1], q[2]), m(q[2], q[3]); e, f = m(ab, bc), m(bc, cd); g = m(e, f)
        return [q[0], ab, e, g], [g, f, cd, q[3]]
    return split(split(p, b)[0], a / b)[1]

def pot(k, fill, foot=.35, lip=0, tall=1):
    """The drop cut flat at the foot and, for a rounder pot, above the shoulder (lip). Returns the drawing and its height."""
    side = _cut([(0, 0), (11.77, -23.2), (29.43, -35.35), (29.43, -53.02)], foot, 1)
    head = _cut([(29.43, -53.02), (29.43, -69.29), (16.25, -82.48), (0, -82.48)], 0, lip) if lip else None
    y0 = side[0][1]; P = lambda q, s=1: f"{q[0] * k * s:.2f} {(q[1] - y0) * k * tall:.2f}"
    right = [side] + ([head] if head else [])
    d = f"M{P(side[0])}" + "".join(f"C{P(c[1])} {P(c[2])} {P(c[3])}" for c in right)
    end = right[-1][3]
    d += f"L{P(end, -1)}" + "".join(f"C{P(c[2], -1)} {P(c[1], -1)} {P(c[0], -1)}" for c in reversed(right)) + "Z"
    return f'<path fill="{fill}" d="{d}"/>', (end[1] - y0) * k * tall

def at(x, y, turn, r):
    a = math.radians(turn); return x + r * math.sin(a), y - r * math.cos(a)

def rubber():
    p, t = pot(2, BLOOM); o = [stem(f"M0 {t}V{t - 452}", FERN, 6)]
    for i, (h, a, k) in enumerate(((62, 60, 1.12), (142, 57, 1.1), (220, 54, 1.04), (295, 50, .96), (366, 45, .86))):
        o += [leaf(6, t - h, a, k, FERN), leaf(-6, t - h - 34, -a, k, LEAF)]
    return o + [leaf(0, t - 456, 0, .84, FERN), p], 240, 600

def prickly():
    p, t = pot(1.9, WATER, lip=.4); o = [leaf(0, t + 6, 0, 2.05, LEAF)]
    c = (0, t + 6 - 53 * 2.05); r = 29.43 * 2.05 + 4      # centre of the big pad's round end
    for a, k in ((-58, 1.15), (0, 1.35), (56, 1.05)):
        x, y = at(*c, a, r); o.append(leaf(x, y, a * .72, k, LEAF))
        cx, cy = at(x, y, a * .72, 53 * k)
        for b in ((-34, 34) if a == 0 else (a * .5,)):
            fx, fy = at(cx, cy, a * .72 + b, 29.43 * k + 1.5); o.append(leaf(fx, fy, a * .72 + b, .42, BLOOM))
    return o + [p], 290, 460

def snake():
    p, t = pot(2.1, MOSS, foot=.3); o = []
    for x, a, k, c in ((-49, -11, 2.7, LEAF), (-24.5, -5, 4.2, FERN), (0, 0, 5.5, LEAF), (24.5, 5, 4.6, FERN), (49, 11, 3.1, LEAF)):
        o.append(leaf(x, t + 30, a, k, c, .38 / k, True))
    return o + [p], 190, 560

def pilea():
    p, t = pot(1.75, FERN, lip=.45); o = []
    for a, r, k, c in ((-84, 78, .78, LEAF), (-56, 104, .86, LEAF), (-28, 116, .92, LEAF), (0, 124, .96, LEAF), (28, 116, .92, LEAF), (56, 104, .86, LEAF), (84, 78, .78, LEAF),
                       (-42, 60, .4, MOSS), (-14, 66, .4, MOSS), (14, 66, .4, MOSS), (42, 60, .4, MOSS)):
        x, y = at(0, t - 12, a, r); o.append(leaf(x, y, a, k, c))
        if c == LEAF: o.insert(0, stem(f"M0 {t}L{x:.1f} {y:.1f}", LEAF, 3.5))
    return o + [p], 310, 320

def palm():
    p, t = pot(2.05, WATER, foot=.4); top = t - 380; o = [stem(f"M0 {t}V{top}", MOSS, 9)]
    for i in range(11):
        a = -125 + 25 * i; x, y = at(0, top, a, 24)
        o.append(leaf(x, y, a, 1.75, FERN if i % 2 else LEAF, .43))
    return o + [p], 364, 620

def trailing():
    """Hangs from the top of the card, water drops at the ends."""
    p, t = pot(1.5, BLOOM, lip=.4); o = [stem(f"M-38 {t + 6}L0 {t - 120}L38 {t + 6}", FERN, 2.5), f'<g class="ig-cord">{stem(f"M0 {t - 120}V-900", FERN, 2.5)}</g>']
    for x, end in ((-66, 92), (66, 40), (-110, 30), (110, 108)):
        s = 1 if x > 0 else -1; o.append(stem(f"M{s * 30} {t}C{s * 34} {t - 40} {x} {t - 40} {x} {t + 6}V{end}", LEAF, 3))
        y, i = t + 14, 0
        while y < end - 6:
            q = 1 if i % 2 else -1; o.append(leaf(x + q * 2.5, y, 180 - q * 46, .3, LEAF)); y += 17; i += 1
        o.append(leaf(x, end, 180, .46, WATER))
    for a, k in ((-44, .5), (0, .66), (44, .5)): o.append(leaf(a * .22, t - 4, a, k, LEAF))
    return o + [p], 280, 200

def tulips():
    p, t = pot(1.85, MOSS, lip=.3); o = []
    for x, h, a in ((-20, 236, -15), (0, 330, 0), (20, 272, 13)):
        fx, fy = at(x, t, a, h); o += [stem(f"M{x} {t}L{fx:.1f} {fy:.1f}", FERN, 4.5)]
        for b, k in ((-33, .86), (0, .98), (33, .86)): px, py = at(fx, fy, a + b, 3); o.append(leaf(px, py, a + b, k, BLOOM, .5))
    for x, a, k in ((-34, -38, 1.9), (34, 36, 2.1)): o.append(leaf(x, t + 4, a, k, FERN, .4, True))
    return o + [p], 270, 480

PLANTS = [("Rubber plant", rubber), ("Prickly pear", prickly), ("Snake plant", snake), (("Trailing plant", trailing), ("Chinese money plant", pilea)),
          ("Tulips", tulips), ("Fan palm", palm)]

def _svg(name, f):
    parts, w, h = f(); low = 170 if f is trailing else 0
    return f'<svg style="--w:{w}" viewBox="{-w / 2:g} {-h} {w} {h + low}" role="img" aria-label="{name}, drawn with the drop from the logo">{"".join(parts)}</svg>', w

def html():
    out = []
    for p in PLANTS:
        if callable(p[1]): out.append(_svg(*p)[0]); continue
        (top, a), (foot, b) = _svg(*p[0]), _svg(*p[1])
        out.append(f'<div class="ig-pair" style="--w:{b};--top:{a / b:.3f}">{top}{foot}</div>')   # one hangs over the other
    return "".join(out)

def site():
    """Put the plants on the website prototype: six stand on the line over the services, one hangs from the line over the list."""
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "prototypes", "indoor-plant-care", "index.html")
    s = open(root).read()
    flat = [q for p in PLANTS for q in ([p] if callable(p[1]) else p)]
    row = "".join(_svg(n, f)[0].replace("<svg ", f'<svg class="p-{f.__name__}" ', 1) for n, f in flat if f is not trailing)
    hang = _svg("Trailing plant", trailing)[0]
    for key, block in (("floor", f'<div class="floor grow">{row}</div>'), ("hang", f'<div class="hang grow">{hang}</div>')):
        a, b = f"<!-- {key} -->", f"<!-- /{key} -->"
        i, j = s.index(a), s.index(b); s = s[:i] + a + block + s[j:]
    open(root, "w").write(s)

if __name__ == "__main__":
    site()
