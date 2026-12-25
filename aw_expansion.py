"""Alexander Wang bodywear, identity expansion: the pack artwork in one color at a time, pressed into the board instead of printed.

Every line comes from aw_art.py; nothing is written here. The objects are 3D renders (_mockup/aw/expand.js).

    python3 aw_expansion.py          # writes assets/alexander-wang/guide/x-*.svg (needs the desktop fonts)
    python3 aw_expansion.py --tex    # writes the relief textures for the renders to _mockup/aw/tex/x-*.svg
    import aw_expansion; aw_expansion.html("../", VER)
"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
D = "assets/alexander-wang/guide/"
TONES = (("red", "#E0271D", "#B4180F"), ("blue", "#0150B4", "#003C8C"), ("white", "#FFFFFF", "#E3E2DE"))   # the three bodywear colors, each with its pressed tone
SHOTS = {"xred": (2400, 1350, "Cereal box, folded box, zip bag and milk carton on a tray, all in red with the artwork pressed in red"),
         "xshelf": (2400, 1350, "Five red folded boxes in a row, alexanderwang running across all of them in white"),
         "xcrate": (2400, 1350, "White milk cartons of classic briefs, thongs and boxer briefs in a blue bodywear milk crate"),
         "xbag": (1440, 1800, "A large and a small blue shopping bag with the letter a pressed in blue"),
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

def assets(d):
    import aw_art as A
    r = lambda s: re.sub(r"\d+\.\d\d+", lambda m: f"{float(m.group()):.{1 if float(m.group()) > 20 else 2}f}", s)
    for n, c, t in TONES:
        for k, b in (("lockup", A.lockup(500, 251, 600, t, t)), ("amark", A.amark(500, 110, 312, t, t))):   # business cards, 3 1/2 x 2 in
            open(os.path.join(d, f"x-card-{k}-{n}.svg"), "w").write(r(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 571"><path fill="{c}" d="M0 0h1000v571H0z"/>{b}</svg>'))
    # the carton flat, unprinted board in red: same cuts and folds as the white one, without its measurements
    s = A.net(); head, rest = s.split(">", 1); rest = rest[:rest.index('<path stroke="#000" stroke-width="1.6"')]
    c, t = TONES[0][1:]
    rest = _one(rest, "@W", t).replace("@W", c).replace("#000", t)
    open(os.path.join(d, "x-net.svg"), "w").write(r(re.sub(r'viewBox="[^"]+"', 'viewBox="50 60 1566 1370"', head) + ">" + rest + "</svg>"))

# ---------- page ----------
def html(r, ver):
    def shot(n, sizes):
        w, h, a = SHOTS[n]; b = f"{r}{D}{n}"
        return (f'<img src="{b}-1200.webp?v={ver}" srcset="{b}-700.webp?v={ver} 700w, {b}-1200.webp?v={ver} 1200w, {b}-{w}.webp?v={ver} {w}w" sizes="{sizes}" '
                f'width="{w}" height="{h}" alt="{a}" loading="lazy" decoding="async">')
    full, half = "(max-width: 900px) 94vw, 92vw", "(max-width: 900px) 94vw, 46vw"
    say = {"lockup": "alexanderwang bodywear logo", "amark": "The letter a over bodywear"}
    cards = "".join(f'<img src="{r}{D}x-card-{k}-{n}.svg?v={ver}" alt="Card: {say[k]}, {n} on {n}" width="1000" height="571" loading="lazy" decoding="async">' for k in say for n, *_ in TONES)
    return f"""<div class="aw-ch awx"><link rel="stylesheet" href="{r}css/aw-expansion.css?v={ver}"><h3>Identity expansion</h3>
  <div class="aw-wide">{shot("xred", full)}</div>
  <div class="aw-wide">{shot("xshelf", full)}</div>
  <div class="awx-two">{shot("xbag", half)}{shot("xwhite", half)}</div>
  <div class="aw-wide">{shot("xcrate", full)}</div>
  <div class="awx-cards">{cards}</div>
  <div class="awx-net"><img src="{r}{D}x-net.svg?v={ver}" alt="Milk carton flat in red, the artwork pressed in red" width="1566" height="1370" loading="lazy" decoding="async"></div></div>"""

if __name__ == "__main__":
    if "--tex" in sys.argv: textures(os.path.join(HERE, "_mockup/aw/tex"))
    else: assets(os.path.join(HERE, D))
