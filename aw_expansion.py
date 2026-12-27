"""Alexander Wang bodywear, identity expansion: the pack artwork in one color at a time, pressed into the board instead of printed.

Every line comes from aw_art.py; nothing is written here. The objects are 3D renders (_mockup/aw/expand.js).

    python3 aw_expansion.py          # writes assets/alexander-wang/guide/x-*.svg (needs the desktop fonts)
    python3 aw_expansion.py --tex    # writes the relief textures for the renders to _mockup/aw/tex/x-*.svg
    import aw_expansion; aw_expansion.html("../", VER)
"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
D = "assets/alexander-wang/guide/"
CARDS = (("red", "#E0271D"), ("blue", "#0150B4"), ("black", "#000000"))   # card grounds, the logo always in white
SHOTS = {"xred": (2400, 1350, "Cereal box, folded box, zip bag and milk carton on a tray, all in red with the artwork pressed in red"),
         "xshelf": (2400, 1350, "Five red folded boxes in a row, alexanderwang running across all of them in white"),
         "xcrate": (2400, 1350, "White milk cartons of classic briefs, thongs and boxer briefs in a blue bodywear milk crate"),
         "xbag": (1440, 1800, "A large blue and a small red shopping bag, the letter a over bodywear printed in white"),
         "xscale": (4144, 1120, "To scale on one surface: large blue bag, small red bag, milk carton, tray with a cereal box, folded box, zip bag and carton, and a blue crate of eight cartons"),
         "xwhite": (1440, 1800, "White folded boxes stacked in a tower, alexanderwang and bodywear pressed in white over a red and a blue line")}

# ---------- artwork ----------
def _one(s, ground, ink):
    """Two color artwork to one ink on one ground."""
    import aw_art as A
    s = s.replace("#fff", "@").replace(A.RED, ink).replace(A.BLUE, ink)
    return s.replace("@", ground)

def textures(d):
    import aw_art as A
    T = A.textures(); o = {}
    for n in ("carton-briefs", "box-short-sleeve crewnecks", "brick-v-neck bralettes", "pouch-front", "roof-flash", "wall"):
        k = n if n in T else n.replace("box-short-sleeve", "box-short sleeve")
        o["x-" + n.replace(" ", "-")] = _one(T[k], "#000", "#fff")
    # the shelf: one wordmark over five faces, each 5.45 in wide. The wrap is front, right side, back, left side
    w, dp, h, n = 545, 270, 650, 5
    for i in range(n):
        band = A.wordmark(w * n / 2 - i * w, 385, w * n * .95, "#fff")
        o[f"x-shelf-{i}"] = A.svg(2 * (w + dp), h, A.crop(w, h, band, i) + A.at(w + dp, 0, A.lockup(w / 2, 280, 360, "#fff", "#fff")), "#000")
    # the tower: boxes lying down, a word on each long edge, the double line round the foot
    w2, d2, h2 = 650, 545, 270; W2 = 2 * (w2 + d2)
    for k, f in (("a", lambda c, v: A.wordmark(c, 138, v, "#fff")), ("b", lambda c, v: A.bodywear(c, 140, v * .74, "#fff"))):
        o[f"x-tower-{k}"] = A.svg(W2, h2, "".join(f(x, v) for x, v in ((w2 / 2, 520), (w2 + d2 / 2, 436), (w2 * 1.5 + d2, 520), (2 * w2 + d2 * 1.5, 436))), "#000")
    o["x-tower-lines"] = A.svg(W2, h2, A.rules(0, W2, 218, 3, 4))
    # shopping bag: the a on the front, the logo on the side
    for n, bw, bd, bh in (("bag", 1100, 480, 1300), ("bag-s", 700, 340, 820)):
        o["x-" + n] = A.svg(2 * (bw + bd), bh, "".join(A.at(x, 0, A.amark(bw / 2, bh * .30, bw * .66, "#fff", "#fff")) for x in (0, bw + bd))
                            + "".join(A.at(x, 0, A.lockup(bd / 2, bh * .86, bd * .62, "#fff", "#fff")) for x in (bw, 2 * bw + bd)), "#000")
    o["x-crate"] = A.svg(820, 230, A.lockup(410, 42, 700, "#fff", "#fff"), "#0a4fb0")
    for k, v in o.items(): open(os.path.join(d, k + ".svg"), "w").write(v)
    print("textures", len(o))

def ruler():
    """Under the line-up: the surface it stands on, ruled in inches at the render's own scale (55.25 px to the inch), and the carton's side."""
    import aw_art as A
    k, x0, n, y = 55.253, 45, 73, 1150
    X = lambda i: x0 + i * k
    ticks = "".join(f"M{X(i):.1f} {y}v{34 if i % 10 == 0 else 24 if i % 5 == 0 else 13}" for i in range(n + 1))
    nums = "".join(A.text(str(i) + (" in" if i == 0 else ""), X(i) + (26 if i == 0 else 0), y + 84, 36, "Medium", "#000") for i in range(0, n + 1, 10))
    a, b, x = CARTON
    dim = f'<path stroke="#000" stroke-width="2.4" d="M{x} {a}V{b}M{x - 10} {a}h20M{x - 10} {b}h20"/>' + A.at(x + 20, (a + b) / 2, A.text("7 3/4 in", 0, 0, 32, "Medium", "#000"), 90)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 4144 1250" fill="none"><path stroke="#000" stroke-width="2.4" d="M{X(0):.1f} {y}H{X(n):.1f}{ticks}"/>{nums}{dim}</svg>'
CARTON = (567, 990, 1474)   # crease, foot and where the line stands, in the render's pixels

def assets(d):
    import aw_art as A
    open(os.path.join(d, "xscale-lines.svg"), "w").write(ruler())
    r = lambda s: re.sub(r"\d+\.\d\d+", lambda m: f"{float(m.group()):.{1 if float(m.group()) > 20 else 2}f}", s)
    for n, c in CARDS:
        for k, b in (("lockup", A.lockup(500, 251, 600, "#fff", "#fff")), ("amark", A.amark(500, 110, 312, "#fff", "#fff"))):   # business cards, 3 1/2 x 2 in
            open(os.path.join(d, f"x-card-{k}-{n}.svg"), "w").write(r(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 571"><path fill="{c}" d="M0 0h1000v571H0z"/>{b}</svg>'))

# ---------- page ----------
def html(r, ver):
    def shot(n, sizes):
        w, h, a = SHOTS[n]; b = f"{r}{D}{n}"
        return (f'<img src="{b}-1200.webp?v={ver}" srcset="{b}-700.webp?v={ver} 700w, {b}-1200.webp?v={ver} 1200w, {b}-{w}.webp?v={ver} {w}w" sizes="{sizes}" '
                f'width="{w}" height="{h}" alt="{a}" loading="lazy" decoding="async">')
    say = {"lockup": "alexanderwang bodywear logo", "amark": "The letter a over bodywear"}
    cards = "".join(f'<img src="{r}{D}x-card-{k}-{n}.svg?v={ver}" alt="Card: {say[k]}, white on {n}" width="1000" height="571" loading="lazy" decoding="async">' for k in say for n, _ in CARDS)
    return f"""<div class="aw-ch awx"><link rel="stylesheet" href="{r}css/aw-expansion.css?v={ver}"><h3>Milk run</h3>
  <div class="awx-two">{shot("xbag", "(max-width: 900px) 94vw, 29vw")}{shot("xcrate", "(max-width: 900px) 94vw, 63vw")}</div>
  <div class="awx-scale" tabindex="0" role="group" aria-label="Sizes side by side, scroll sideways"><div>{shot("xscale", "(max-width: 900px) 1000px, 94vw")}<img src="{r}{D}xscale-lines.svg?v={ver}" alt="" width="4144" height="1250" loading="lazy" decoding="async"></div></div>
  <div class="awx-cards">{cards}</div></div>"""

if __name__ == "__main__":
    if "--tex" in sys.argv: textures(os.path.join(HERE, "_mockup/aw/tex"))
    else: assets(os.path.join(HERE, D))
