"""Alexander Wang bodywear: the Logo chapter. Nine versions of the logo, each in a tile with a part of a sticker enlarged past its edge.

Colored and white tiles take turns. On phones four of them stand in one column (PHONE).

    python3 aw_logos.py        # writes assets/alexander-wang/logos/*.svg (needs the desktop fonts)
    import aw_logos; aw_logos.html("../", VER)
"""
import math, os, re
import aw_stickers as s, aw_diecut as d, aw_flats as F
A, R, B, W, K = s.A, s.R, s.B, s.W, "#0d0d0d"
at, sc, P, circ, rect, mir = s.at, s.sc, s.P, s.circ, s.rect, s.mir
OUT = "assets/alexander-wang/logos/"
TW, TH = 600, 400
lock = lambda x, y, w, a, b: A.lockup(x, y, w, a, b)          # x is the middle, y the top
mark = lambda x, y, w, a, b: A.amark(x, y, w, a, b)

def rays():
    n, t0 = 20, math.pi / 40
    return "".join(f'<path fill="{W}" d="M0 0L{520 * math.cos(t - t0):.1f} {520 * math.sin(t - t0):.1f}L{520 * math.cos(t + t0):.1f} {520 * math.sin(t + t0):.1f}z"/>' for t in (2 * math.pi * i / n + t0 for i in range(n)))
def line():
    Y = lambda x: 62 + 46 * (1 - ((x - 300) / 300) ** 2)
    o = P("M-20 56Q300 160 620 56", "none", W, 3.5)
    return o + "".join(at(x, Y(x), F.solid("briefs", 0, 56, 150, None, W, B, R, 2.2, word=False) + "".join(rect(q - 5, -18, 10, 32, R, ' rx="2"') for q in (-62, 62)), math.degrees(math.atan(-92 * (x - 300) / 9e4))) for x in (4, 201, 399, 596))
def swan():
    return s.both("".join(P(f, B) for f in d.FEATHER)) + P(d.BEAK, B) + P(d.NECK, B, W, 7) + circ(-82, -296, 8, W)
def cap():
    n, ro = 32, 286
    p = "M" + "".join(f"{ro * math.cos(t):.1f} {ro * math.sin(t):.1f}A30.5 30.5 0 0 1 " for t in (2 * math.pi * i / n for i in range(n))) + f"{ro} 0z"
    return P(p, R) + circ(0, 0, 212, W) + circ(0, 0, 226, "none", W, 4)

S = {  # name: ground, drawing, alt
 "rays": (R, at(300, 200, rays()) + circ(300, 200, 150, R) + mark(300, 112, 150, W, W), "The letter a over bodywear, white on red, in white rays"),
 "crab": (W, at(300, 420, sc(1.95, s.crab())) + lock(300, 62, 300, R, B), "alexanderwang bodywear logo, red over blue, between the raised claws of a red crab"),
 "line": (B, line() + lock(300, 282, 330, W, W), "alexanderwang bodywear logo, white on blue, under white briefs on a washing line"),
 "cow": (W, at(220, 209, sc(1.36, s.cow(B))) + mark(502, 126, 128, R, B), "The letter a over bodywear, red over blue, beside a large cow with a flower in its mouth"),
 "tomato": (K, "".join(at(x, 400, sc(2.1, s.half())) for x in (0, 200, 400, 600)) + lock(300, 130, 330, W, W), "alexanderwang bodywear logo, white on black, over a row of cut tomatoes"),
 "swan": (W, at(300, 372, sc(.98, swan())) + lock(300, 325, 250, B, B), "alexanderwang bodywear logo, all blue, under a blue swan"),
 "cap": (B, at(300, 200, cap()) + mark(300, 84, 198, B, B), "The letter a over bodywear, all blue, inside a red bottle cap"),
 "fish": (W, "".join(at(x, y, sc(1.16, s.fish(f"g{i}", *c)), r) for i, (x, y, r, c) in enumerate(((262, 84, 90, (B, R)), (338, 316, -90, (R, B))))) + A.bodywear(300, 212, 300, R), "The word bodywear on its own, red, between two fish"),
 "rooster": (R, at(148, 212, sc(1.06, s.rooster(W, B))) + A.bodywear(442, 205, 250, W), "The word bodywear on its own, white on red, crowed by a blue rooster"),
}
PHONE = ("crab", "line", "cow", "rooster")
def write():
    o = os.path.join(A.HERE, OUT); os.makedirs(o, exist_ok=True)
    for n, (g, b, _) in S.items():
        b = re.sub(r"\d+\.\d\d+", lambda m: f"{float(m.group()):.{1 if float(m.group()) > 20 else 3}f}", b)
        open(f"{o}{n}.svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {TW} {TH}" width="{TW}" height="{TH}">' + (f"<style>{s.CSS}</style>" if 'class=' in b else "") + rect(0, 0, TW, TH, g) + b + "</svg>")
def html(r, ver):
    return '<div class="aw-marks">' + "".join(f'<img{"" if n in PHONE else " class=is-wide"} src="{r}{OUT}{n}.svg?v={ver}" width="{TW}" height="{TH}" alt="{a}" decoding="async">' for n, (_, _, a) in S.items()) + "</div>"
if __name__ == "__main__": write()
