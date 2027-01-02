"""The Whenever. Wherever. campaign as live ads: the line runs round each picture on its own path, the body copy runs in a waistband bar below.

Words: the campaign's own line and the small print of the packs. Type is live (AWG, loaded by css/aw-guide.css); js/aw-ads.js moves it.
Without the script, or with reduced motion, every ad stands complete and still.

    import aw_ads; aw_ads.html("../", VER)
"""
import re
import aw_art as A
R, B, W = A.RED, A.BLUE, "#fff"
OUT = "assets/alexander-wang/ads/"; LINE = "whenever. wherever. "; COPY = " ".join(A.B1 + A.B2) + " "
TOP = 1118      # where the bar begins, on an ad of 1080 x 1350
ring = lambda x, y, r: f"M{x - r} {y}a{r} {r} 0 0 1 {2 * r} 0a{r} {r} 0 0 1 {-2 * r} 0"
pill = lambda x0, y0, x1, y1, r: f"M{x0} {y1 - r}V{y0 + r}A{r} {r} 0 0 1 {x0 + r} {y0}H{x1 - r}A{r} {r} 0 0 1 {x1} {y0 + r}V{y1 - r}A{r} {r} 0 0 1 {x1 - r} {y1}H{x0 + r}A{r} {r} 0 0 1 {x0} {y1 - r}"
def steps(*p, r=54):
    """A path of right angles with its corners rounded."""
    o = f"M{p[0][0]} {p[0][1]}"
    for a, b, c in zip(p, p[1:], p[2:]):
        u = [(k > 0) - (k < 0) for k in (b[0] - a[0], b[1] - a[1])]; v = [(k > 0) - (k < 0) for k in (c[0] - b[0], c[1] - b[1])]
        o += f"L{b[0] - u[0] * r} {b[1] - u[1] * r}Q{b[0]} {b[1]} {b[0] + v[0] * r} {b[1] + v[1] * r}"
    return o + f"L{p[-1][0]} {p[-1][1]}"
# file, width of the picture, size of the line, its color, its path (loop: joined end to end), the bar: ground and ink, alt
ADS = [("cookie", 1400, 74, B, "loop", pill(246, 118, 826, 1066, 290), (W, R, B), "a woman in a towel turban and white bodywear carries a tray with a cookie shaped like the letter a; the line runs all round her"),
       ("splits", 1400, 112, R, "", "M-90 760C40 60 1040 60 1170 760", (B, W, W), "a woman in a white tee and briefs does the splits on a round rug with a red vacuum cleaner; the line arches over her"),
       ("deckchair", 1400, 64, B, "", steps((92, 1500), (92, 92), (988, 92), (988, 1500), r=80), (R, W, W), "a woman in black bodywear lies on a striped deckchair holding a broken mirror; the line runs up one side and down the other"),
       ("workout", 1400, 88, R, "", "M560 -130C640 30 720 110 800 226S980 420 1180 452", (W, R, B), "a woman in white bodywear lies on the floor with one leg raised; the line slides down her leg"),
       ("topiary", 980, 0, B, "words", "", (W, R, B), "a man in black bodywear trims a hedge shaped like the letter a; the line stands over it in large letters"),
       ("pink", 1400, 118, R, "", "M-120 980L900 -130", (B, W, W), "a woman in pink bodywear leans back on a clear block; the line climbs beside her"),
       ("cooler", 1400, 92, B, "", "M-300 128" + "q90 -62 180 0t180 0" + "t180 0t180 0" * 4, (R, W, W), "a woman in a white tee and briefs drinks at a water cooler with goldfish in it; the line rolls past like water"),
       ("gamer", 1400, 60, R, "", "M-260 470C150 470 120 112 540 112S930 470 1340 470", (W, R, B), "a person with very long hair in white bodywear plays a video game in an armchair; the line arches over the chair"),
       ("bubble", 1355, 62, B, "loop", ring(510, 612, 378), (B, W, W), "a woman in black bodywear talks on the phone inside a clear bubble; the line runs round the inside of it")]
CAPS = {"cookie": "“Whenever. Wherever.”, SM and OOH campaign", "deckchair": "Everyday activities, a cheeky twist", "cooler": "“Whenever. Wherever.”, shot by Todd Oldham", "bubble": "Art direction for SM and OOH"}

def words():
    """The line in two rows across the ad, letter by letter."""
    o, n = "", 0
    for t, y in (("whenever.", 196), ("wherever.", 348)):
        _, lo, hi = A._run(t, "Bold", 100); z = 100 * 1000 / (hi - lo); d, lo, hi = A._run(t, "Bold", z); g = []; x = 0
        for i, ch in enumerate(t):
            a = A._run(t[:i + 1], "Bold", z)[2] - A._run(ch, "Bold", z)[2]; g.append(f'<path style="--i:{n}" transform="translate({40 - lo + a:.1f} {y})" d="{A._run(ch, "Bold", z)[0]}"/>'); n += 1
        o += "".join(g)
    return f'<g class="ad-words" fill="{B}">{o}</g>'
def bar(g, a, b):
    s = (R, B) if g == W else (W, W)
    return (f'<path fill="{g}" d="M0 {TOP}H1080V1350H0z"/><path fill="{s[0]}" d="M0 {TOP + 12}H1080v9H0z"/><path fill="{s[1]}" d="M0 {TOP + 29}H1080v9H0z"/>'
            + re.sub(r"(\.\d)\d+", r"\1", A.wordmark(540, TOP + 142, 1000, a)) + f'<text class="ad-copy" x="40" y="{TOP + 208}" font-size="35" fill="{b}">{COPY}{COPY}</text>')
def html(r, ver):
    o = ""
    for n, w, z, c, kind, d, (g, a, b), alt in ADS:
        im = f"{r}{OUT}{n}"
        hide = ' mask="url(#ad-legs)"' if n == "bubble" else ""
        mask = f'<mask id="ad-legs" maskUnits="userSpaceOnUse" x="0" y="0" width="1080" height="1350"><image href="{r}{OUT}bubble-mask.webp?v={ver}" width="1080" height="1350"/></mask>' if hide else ""
        line = words() if kind == "words" else f'<path id="ad-{n}" fill="none" d="{d}{d if kind == "loop" else ""}"/><text class="ad-line" font-size="{z}" fill="{c}"{" data-loop" if kind == "loop" else ""}{hide}><textPath href="#ad-{n}">{LINE * 3}</textPath></text>'
        o += (f'<figure><div class="ad"><img src="{im}-700.webp?v={ver}" srcset="{im}-700.webp?v={ver} 700w, {im}-1400.webp?v={ver} {w}w" sizes="(max-width: 900px) 82vw, 38vw" width="1080" height="1350" alt="Bodywear ad, whenever. wherever.: {alt}" loading="lazy" decoding="async">'
              f'<svg viewBox="0 0 1080 1350" aria-hidden="true">{mask}{line}{bar(g, a, b)}</svg></div>' + (f"<figcaption>{CAPS[n]}</figcaption>" if n in CAPS else "") + "</figure>")
    return o
