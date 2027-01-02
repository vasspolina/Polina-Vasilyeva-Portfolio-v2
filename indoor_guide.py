"""Indoor Plant Care brand guidelines: a live section on the project page.

The logo is the vector from the identity file (indoor_outlines.json), text is live PP Radio Grotesk, and the
print is drawn over blank shirts, a bag and an apron, so every piece can move or change colour.

    import indoor_guide; indoor_guide.html("../", VER)
"""
import json, os, re
import indoor_plants
OL = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "indoor_outlines.json")))
GREEN = "#027725"
SILK = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets/indoor-plant-care/guide/silk.json")))   # sizes, from indoor_silk.py
COLORS = [("Fern", GREEN), ("Leaf", "#009C1F"), ("Moss", "#837A02"), ("Bloom", "#F37702"), ("Water", "#0589CA")]
# the four drops: colour, then the tip measured from the centre of the mark
DROPS = [("#837A02", 0, -6.13), ("#F37702", 0, 88.6), ("#0589CA", -47.38, 41.22), ("#009C1F", 47.38, 41.24)]
# the logotype split into its three words: 9, 7 and 6 contours
_W = re.findall(r"M[^M]*", OL["word"])
WORDS = ["".join(_W[a:b]) for a, b in ((0, 9), (9, 16), (16, 22))]

def mark(cls, fill=None, attrs=""):
    d = "".join(f'<path fill="{fill or c}" transform="translate({x} {y})" d="{OL["drop"]}"/>' for c, x, y in DROPS)
    return f'<svg class="{cls}" viewBox="-76.9 -88.7 153.8 177.4" {attrs or "aria-hidden=true"}>{d}</svg>'

# the eight words that run across the website, each with its own animation of the mark; the ground, and one ink on a colour
MOTION = [("Stabilize", GREEN, "#fff"), ("Replenish", "", ""), ("Refresh", "#F37702", "#fff"), ("Rejuvenate", "", ""),
          ("Imbue", "", ""), ("Harmonize", "#0589CA", "#fff"), ("Brighten", "", ""), ("Soothe", "#009C1F", "#fff")]

def html(r, ver):
    a = f"{r}assets/indoor-plant-care/guide/"
    drops = "".join(f'<g class="ig-d" style="--x:{x}px;--y:{y}px;--i:{i}"><g class="ig-grow"><g class="ig-lean"><path fill="{c}" d="{OL["drop"]}"/></g></g></g>'
                    for i, (c, x, y) in enumerate(DROPS))
    steps = "".join(f'<button type="button" data-s="{k}" aria-pressed="{"true" if k == "mark" else "false"}">{t}</button>'
                    for k, t in (("drop", "Drop"), ("mark", "Mark")))
    words = "".join(f'<path style="--i:{i}" fill="{GREEN}" d="{d}"/>' for i, d in enumerate(WORDS))
    flat = "".join(f'<path fill="{c}" transform="translate({x - 427.4:.2f} {y})" d="{OL["drop"]}"/>' for c, x, y in DROPS)
    cols = "".join(f'<button type="button" class="ig-c" style="background:{h}" data-hex="{h}" aria-label="Copy {n}, {h}"><span>{n}</span>'
                   f'<span class="ig-v">{h}<br>{", ".join(str(int(h[i:i+2], 16)) for i in (1, 3, 5))}</span></button>' for n, h in COLORS)
    # the type film: a pair of letters, the name of the face, a line from the shirts
    def letters(*lines):
        n = iter(range(99))
        return "<br>".join("".join(f'<i style="--i:{next(n)}">{c}</i>' if c != " " else " " for c in l) for l in lines)
    film = (f'<span class="f-aa" aria-hidden="true"><i>A</i><i>a</i></span><span class="f-name" aria-hidden="true">{letters("PP Radio", "Grotesk")}</span>'
            '<span class="f-line" aria-hidden="true">Weekly service for office<br>and home plants.</span>')
    ink = "".join(f'<button type="button" style="--c:{h}" data-hex="{h}" aria-label="Print in {n.lower()}" aria-pressed="{"true" if h == GREEN else "false"}"></button>' for n, h in COLORS)
    motion = "".join('<button type="button" class="ig-mo%s"%s data-m="%s" data-ink="%s" aria-pressed="false" aria-label="%s, animation of the mark, pause"><span>%s</span>%s</button>'
                     % (" is-on" if g else "", f' style="background:{g}"' if g else "", n.lower(), i, n, n, mark("ig-still", i or None)) for n, g, i in MOTION)
    # print positions are the ones in the identity file: page units, the photo sits at 223, 100.6
    def ink_mark(cx, cy, k):
        return "".join(f'<path transform="translate({cx + x * k:.2f} {cy + y * k:.2f}) scale({k})" d="{OL["drop"]}"/>' for _, x, y in DROPS)
    def ink_text(x, y, k=1.0):   # the service and contact lines from the back of the shirt
        return (f'<g transform="translate({x} {y}) scale({k})"><text y="0">Weekly service for office</text><text y="41.05">and home plants.</text>'
                '<text y="123.2">info@IndoorPlantCare.de</text><rect y="130.9" width="390" height="2"/><text y="164.25">+49 (0) 176 371 46 271</text></g>')
    def blank(name, ink, label, x, w):   # rendered blanks, drawn to the same scale as the shirts
        return (f'<svg class="is-{name}" style="flex-grow:{w}" viewBox="{x} 0 {w} 875.8" role="img" aria-label="{label}"><image href="{a}{name}.webp" width="742.4" height="875.8"/>'
                f'<g class="ig-ink">{ink}</g></svg>')
    front = ink_mark(591.15, 498.1, 1.8962)
    return f"""<section class="sec ig" aria-label="Indoor Plant Care brand guidelines"><link rel="stylesheet" href="{r}css/indoor-guide.css?v={ver}">
<h2 class="sec-h">Brand guidelines</h2>
<div class="ig-book">
<div class="ig-ch ig-logo"><h3>Logo</h3>
  <button type="button" class="ig-stage" data-s="mark" aria-label="Indoor Plant Care mark, switch between one drop and four"><svg viewBox="-504.5 -270 1009 540" aria-hidden="true"><g class="ig-all">{drops}</g><g class="ig-word">{words}</g></svg></button>
  <div class="ig-steps" role="group" aria-label="Drop or mark">{steps}</div></div>
<div class="ig-ch ig-full"><svg viewBox="-504.5 -88.7 1009 177.4" role="img" aria-label="Indoor Plant Care logo">{flat}<path fill="{GREEN}" d="{OL["word"]}"/></svg></div>
<div class="ig-ch ig-motion"><h3>Logo animation</h3><div class="ig-mos">{motion}</div></div>
<div class="ig-ch ig-forms"><h3>Logo variations</h3><div class="ig-fs" role="img" aria-label="Variations of the mark: drops on the mark's own grid, joined in different ways">{mark("ig-still", GREEN)}</div></div>
<div class="ig-ch ig-field"><h3>Pattern</h3><div class="ig-fd" role="img" aria-label="Pattern of white drops on green, joining and parting">{mark("ig-still", "#fff")}</div></div>
<div class="ig-ch"><h3>Color</h3><div class="ig-cols">{cols}</div><p class="ig-say" role="status">Select a color to copy it</p></div>
<div class="ig-ch ig-type"><h3>Type</h3><p class="ig-name">PP Radio Grotesk Regular</p>
  <button type="button" class="ig-film" data-f="aa" aria-label="PP Radio Grotesk set large, pause or play">{film}</button></div>
<div class="ig-ch ig-plants"><h3>Illustration</h3><div class="ig-row">{indoor_plants.html()}</div></div>
<div class="ig-ch"><h3>Business cards</h3><div class="ig-cards">
  <div class="ig-card"><p class="ig-say1">We are an Indoor Plant Care,<br>a service that maintains and<br>styles your business office<br>and residential interior space<br>with plants.</p></div>
  <div class="ig-card">{mark("ig-m")}<p class="ig-who"><span class="n">Anna Wang</span><br>Managing Director<br><span class="e">info@IndoorPlantCare.de</span><br>+49 (0) 176 371 46 271</p></div></div></div>
<div class="ig-ch ig-inv"><h3>Invoice</h3><div class="ig-sheets">
  <div class="ig-a4">{mark("ig-im")}<p class="iv-t">Invoice</p>
    <p class="iv-from">Indoor Plant Care<br>Berlin<br>New York</p><p class="iv-no">No.<br>Date</p>
    <div class="iv-rows"><p><span>Services</span><span>Amount</span></p><p>Maintenance</p><p>Design</p><p>Installation</p><p>Total</p></div>
    <p class="iv-who"><span class="n">Anna Wang</span><br>Managing Director</p><p class="iv-at"><span class="e">info@IndoorPlantCare.de</span><br>+49 (0) 176 371 46 271</p></div>
  <div class="ig-a4 is-back"><p>Weekly service for office and home plants.</p>{mark("ig-ib", "#fff")}</div></div></div>
<div class="ig-ch ig-pos"><h3>Poster</h3><img src="{a}plants-poster.svg?v={ver}" width="1000" height="1414" alt="Orange poster: a monstera in a blue pot fills the sheet to its edges, a rubber plant in a white pot stands before it, Indoor Plant Care in white across the foot" loading="lazy" decoding="async"></div>
<div class="ig-ch ig-silk"><h3>Silk scarf</h3><div class="ig-silks">
  <img src="{a}silk-plant.svg?v={ver}" width="{SILK["plant"][0]}" height="{SILK["plant"][1]}" alt="Axonometric drawing of a square silk scarf spread flat, one corner turned back: a monstera inside a blue border, Indoor Plant Care along the hem" loading="lazy" decoding="async">
  <img src="{a}silk-drops.svg?v={ver}" width="{SILK["drops"][0]}" height="{SILK["drops"][1]}" alt="Axonometric drawing of a very large silk scarf hanging from a rail, the four drops of the mark across it" loading="lazy" decoding="async"></div></div>
<div class="ig-ch ig-shirt" style="--ink:{GREEN}"><h3>Merchandise</h3><div class="ig-shirts">
  <svg viewBox="223 100.6 742.4 875.8" role="img" aria-label="White shirt, the mark on the front"><image href="{a}shirt-front.webp" x="223" y="100.6" width="742.4" height="875.8"/><g class="ig-ink">{front}</g></svg>
  <svg viewBox="965.4 100.6 742.4 875.8" role="img" aria-label="White shirt, service and contact details on the back"><image href="{a}shirt-back.webp" x="965.4" y="100.6" width="742.4" height="875.8"/><g class="ig-ink">{ink_text(1120, 272)}</g></svg>
  {blank("bag-front", f'<g transform="rotate(-2 374 590)">{ink_mark(374, 590, 1.4)}</g>', "Cotton tote bag, the mark on the front", 131, 480)}
  {blank("bag-back", f'<g transform="rotate(2 371 520)">{ink_text(204, 480, .82)}</g>', "Cotton tote bag, service and contact details on the back", 131, 480)}
  {blank("apron", ink_mark(371, 400, .95) + ink_text(180, 672, .7), "Cotton apron, the mark on the chest and the contact details at the bottom", 0, 662)}</div>
  <div class="ig-inks" role="group" aria-label="Print color">{ink}</div></div>
</div><script src="{r}js/indoor-mark.js?v={ver}" defer></script><script src="{r}js/indoor-guide.js?v={ver}" defer></script></section>"""
