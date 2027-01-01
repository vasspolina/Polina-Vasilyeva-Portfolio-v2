"""Verizon Ultra campaign guidelines: the first section on the Verizon page. Loads css/verizon-guide.css for every section after it.

No guideline document exists for the campaign, so everything here is measured off the final artwork
(assets/verizon/i017, i006, i018, drop04) and every word comes from it or from the project text.
The word is Verizon NHG Bold as set; the four marks are vector with their own gradients.
Uses the bands, grids and type of css/verizon-guide.css, which it loads.

    import verizon_ultra; verizon_ultra.html("../", VER)
"""
import os
from verizon_type import kept
import verizon_screens
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
HERE = os.path.dirname(os.path.abspath(__file__))

# The marks, in the pixels of the 3600 x 1045 wall. Left edge, top, where the taper starts.
BASE, FOOT, DOT, WIDE, INSET = 853, 665, 731, 136, 22
MARKS = [(1730, 463, 535), (1916, 358, 466), (2103, 254, 470), (2289, 149, 412)]
# Fitted to the artwork: gradient line x1 y1 x2 y2 and five stops, for each stroke and then its dot.
GRAD = [((1725, 474, 1863, 645), "#fedb0e #fdb911 #fd980f #fd660e #fb3516"), ((1812, 726, 1783, 858), "#fb251a #fa3116 #f34b0f #ef6d0a #f39009"),
        ((1877, 405, 2081, 609), "#fda912 #fd8017 #fd6d16 #fd4918 #f71b39"), ((2006, 723, 1962, 861), "#f3223d #f7272a #f0381c #eb4b16 #e95f0f"),
        ((2033, 359, 2295, 550), "#fc5219 #f93c17 #fe3422 #e9234e #c52166"), ((2205, 723, 2136, 861), "#c71d61 #d61e55 #e2223e #e72c2a #e83521"),
        ((2356, 153, 2356, 660), "#ea0204 #ed060d #da133f #c41f6d #c41c69"), ((2391, 723, 2322, 861), "#b01776 #b51a71 #be1966 #ce1b4f #db1f3c")]
# The headline gradient, sampled along "5G Ultra Wideband," on the strip.
WORDS = "#fdd734 #fcc52d #f6941e #f06225 #ed2f24 #ed1e25 #e2193f #d6036a"

def stops(cs):
    cs = cs.split()
    return "".join(f'<stop offset="{i/(len(cs)-1):.3f}" stop-color="{c}"/>' for i, c in enumerate(cs))

def word():
    """"Ultra" from the font's own outlines, 758 px, with the one kern the artwork has (r a)."""
    f = TTFont(os.path.join(HERE, "fonts/VerizonNHGDS-Bold.woff2")); gs, cm = f.getGlyphSet(), f.getBestCmap()
    pen, x, s = SVGPathPen(gs, lambda v: f"{v:.1f}".rstrip("0").rstrip(".")), 50, .758
    for c in "Ultra":
        if c == "a": x -= 4
        g = gs[cm[ord(c)]]; g.draw(TransformPen(pen, (s, 0, 0, -s, x, BASE))); x += g.width * s
    return pen.getCommands()

def shape(i):
    x, top, sh = MARKS[i]
    return (f"M{x} {top}H{x+WIDE}V{sh}L{x+WIDE-INSET} {FOOT}H{x+INSET}L{x} {sh}Z", f"M{x+6} {DOT}H{x+WIDE-6}V{BASE}H{x+6}Z")

@kept
def html(r, ver, shots=""):
    shots = shots and verizon_screens.play(r, ver, shots)
    defs = "".join(f'<linearGradient id="vu-g{i}" gradientUnits="userSpaceOnUse" x1="{a}" y1="{b}" x2="{c}" y2="{d}">{stops(s)}</linearGradient>' for i, ((a, b, c, d), s) in enumerate(GRAD))
    marks = "".join(f'<g class="vu-m" style="--i:{i}"><path fill="url(#vu-g{2*i})" d="{shape(i)[0]}"/><path fill="url(#vu-g{2*i+1})" d="{shape(i)[1]}"/></g>' for i in range(4))
    sprite = (f'<svg class="vu-defs" width="0" height="0" aria-hidden="true"><defs>{defs}<g id="vu-marks">{marks}</g><path id="vu-word" d="{word()}"/></defs></svg>')

    def text(x, y, size, t, fill="#fff"): return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}">{t}</text>'
    def ultra(end, y, size):
        """The marks after a word of this size, their left edge at end."""
        s = size / 758
        return f'<use href="#vu-marks" transform="translate({end - 1730*s:.1f} {y - BASE*s:.1f}) scale({s:.4f})"/>'
    def art(w, h, label, inner, cls=""):
        return f'<svg class="vu-art {cls}" viewBox="0 0 {w} {h}" role="img" aria-label="{label}">{inner}</svg>'
    def grad(k, x0, x1): return f'<linearGradient id="vu-w{k}" gradientUnits="userSpaceOnUse" x1="{x0}" y1="0" x2="{x1}" y2="0">{stops(WORDS)}</linearGradient>'
    def head(t): return f'<div class="vg-head"><h3 class="vg-h"><span>{t}</span></h3><i class="vg-rule" aria-hidden="true"></i></div>'
    def band(cls, inner): return f'<div class="vg-band {cls}">{inner}</div>'

    wall = f"""<div class="vu-wall">
  <p class="vu-lead">America’s most reliable<br>network is going</p>
  <svg class="vu-lock" viewBox="83 149 2342 714" role="img" aria-label="Ultra!!!!"><use href="#vu-word" fill="#fff"/>{marks}</svg>
  <p class="vu-fine">Most reliable based on RootMetrics® US National RootScore® Report 1H 2021. Tested on 3 nat’l mobile networks across all available network types combined, excl. C-Band. Not specific to 5G networks. Results may vary. Not an endorsement. <b>5G Ultra Wideband available only in parts of select cities.</b></p>
</div>"""

    # ---- size and placement: the lockup in outline, with what it measures as a share of the capital's height
    cap = 542
    def pct(v): return f"{v/cap*100:.0f}%"
    guides = "".join(f'<path d="M60 {y}H2560"/>' for y in (311, FOOT, DOT, BASE))
    outl = "".join(f'<path d="{d}"/>' for i in range(4) for d in shape(i))
    tops = "".join(f'<path d="M{x} {t}V{t-44}M{x+WIDE} {t}V{t-44}"/><text x="{x+WIDE/2}" y="{t-22}" text-anchor="middle">{pct(BASE-t)}</text>' for x, t, _ in MARKS)
    steps = "".join(f'<path d="M{MARKS[i][0]} {BASE+22}V{BASE+70}M{MARKS[i][0]} {BASE+46}H{MARKS[i+1][0]}M{MARKS[i+1][0]} {BASE+22}V{BASE+70}"/>'
                    f'<text x="{MARKS[i][0]+93}" y="{BASE+118}" text-anchor="middle">{pct(186.3)}</text>' for i in range(3))
    side = "".join(f'<path d="M2500 {a}V{b}M2480 {a}H2520M2480 {b}H2520"/><text x="2584" y="{(a+b)/2+14}">{pct(b-a)}</text>' for a, b in ((FOOT, DOT), (DOT, BASE)))
    draw = (f'<svg class="vu-plan" viewBox="-130 60 2850 930" role="img" aria-label="The lockup measured against the height of the capital U: the marks reach {", ".join(pct(BASE-t) for _, t, _ in MARKS)}, one every {pct(186.3)}">'
            f'<g class="vu-guide">{guides}</g><g class="vu-line"><use href="#vu-word"/>{outl}</g><g class="vu-dim">{tops}{steps}{side}'
            f'<path d="M10 311V{BASE}M-10 311H30M-10 {BASE}H30"/><text x="-16" y="596" text-anchor="end">100%</text></g></svg>')
    size = band("is-gray", head("Size and placement") + draw)

    # ---- colour: each mark on its own, with the values it runs through
    def one(i):
        x, _, _ = MARKS[i]
        a, b = GRAD[2*i][1].split(), GRAD[2*i+1][1].split()
        def li(cs): return "".join(f"<li>{c[1:].upper()}</li>" for c in (cs[0], cs[2], cs[4]))
        return (f'<div class="vu-one"><svg viewBox="{x} 149 136 704" aria-hidden="true"><path fill="url(#vu-g{2*i})" d="{shape(i)[0]}"/><path fill="url(#vu-g{2*i+1})" d="{shape(i)[1]}"/></svg>'
                f'<div class="vu-hex"><ul>{li(a)}</ul><ul>{li(b)}</ul></div></div>')
    colour = band("is-black", head("A spectrum of color") + f'<div class="vu-ones">{"".join(one(i) for i in range(4))}</div>')

    # ---- type: the gradient carries the words that matter, the rest stays white
    def hl(a, b, lang=""): return f'<p{f" lang={lang}" if lang else ""}>{a}{b}</p>'
    g = lambda t: f'<span class="vu-grad">{t}</span>'
    typ = band("is-black is-next", head("NHG Bold") + '<div class="vu-lines">'
        + hl(g("5G Ultra Wideband,"), " now in more and more places.") + hl(g("5G Ultra Wideband,"), " ahora en más y más lugares.", "es")
        + hl("Our ", g("best plans ever.")) + hl(g("Ultra-fast."), " Ultra-powerful.") + '</div>')

    cols = [(76, "Our fastest 5G.", "No extra charge."), (939, "Unlimited data that", "won’t slow you down."), (1800, "Most hotspot capacity", "offered by any carrier."), (2662, "Fast home Internet,", "for 50% off.")]
    benefits = art(3600, 1050, "Unlimited is going Ultra!!!! Our fastest 5G. No extra charge. Unlimited data that won’t slow you down. Most hotspot capacity offered by any carrier. Fast home Internet, for 50% off.",
        text(62, 268, 268, "Unlimited is") + text(62, 513, 268, "going Ultra") + ultra(1378, 513, 279)
        + "".join(f'<path d="M{x} 711H{x+861-46}" stroke="#fff" stroke-width="4"/>' + text(x, 787, 66, a) + text(x, 851, 66, b) for x, a, b in cols))
    strip1 = art(3600, 285, "Unlimited is going Ultra!!!!", text(27, 98, 99.4, "Unlimited is going Ultra") + ultra(1055, 98, 98))
    strip2 = art(3600, 285, "5G Ultra Wideband, Now in more and more places.", f"<defs>{grad(1, 63, 1083)}</defs>" + text(60, 174, 117.5, "5G Ultra Wideband,", "url(#vu-w1)") + text(1110, 174, 98.6, "Now in more and more places."))
    # the 5G Ultra Wideband wall: drop05 carries the headline and the legal line for the six reasons on i009, so they stand together again
    ICONS = ['<path d="M178 141H310V360H178ZM178 177H310M178 324H310M209 248L231 271 278 226"/><path class="f" d="M229 324h29v22h-29z"/>', '<circle cx="243" cy="205" r="39"/><path d="M155 340V305Q195 273 239 273T326 305V340ZM317 165Q352 205 317 246M352 132Q412 205 352 280"/>', '<path d="M232 218V279H190A50 50 0 1 1 217 187A50 50 0 1 1 313 207H322A35.500 35.500 0 0 1 322 278H279V362M196 252L232 216 268 252M243 328L279 364 315 328"/>', '<path d="M182 368L247 230 311 368M230 280L303 347M264 280L191 347M190 167Q247 120 303 167M211 188Q247 158 283 188M230 207Q247 194 263 207"/>', '<path d="M232 188Q216 172 198 172C152 172 130 235 130 275C130 310 145 329 163 329C187 329 195 283 215 283H285C305 283 313 329 337 329C355 329 368 310 368 275C368 235 346 172 298 172Q283 172 268 188Q262 191 250 191T232 188ZM193 214V262M170 238H217"/><g class="f"><circle cx="304" cy="222" r="8"/><circle cx="288" cy="238" r="8"/><circle cx="320" cy="238" r="8"/><circle cx="304" cy="254" r="8"/></g>', '<path d="M152 362V225L248 142 345 225V362ZM180 260Q248 207 316 260M200 281Q248 242 296 281M220 303Q248 281 276 303"/><path class="f" d="M237 320Q248 311 259 320L248 329Z"/>']
    why = [("Safer than|public Wi-Fi", "Say goodbye to slow speeds and unsecured networks."), ("Video and|audio in HD", "Stream or chat without Wi-Fi, and with fewer frozen faces."), ("Up to 10x|faster", "Get a movie in minutes or a song in seconds."),
           ("Built for|crowds", "Stream or post without the slowdown when connected."), ("Console|quality gaming", "Console quality gaming on the go with ultra-low lag."), ("Not just for|phones", "Ultra-fast, ultra-simple internet for your home and office.")]
    six = "".join(f'<li><h4>{a.replace("|", "<br>")}</h4><i><svg viewBox="0 0 494 494" aria-hidden="true">{ICONS[i]}</svg></i><p>{b}</p></li>' for i, (a, b) in enumerate(why))
    wide = (f'<div class="vu-uw"><div class="vu-say"><p><span class="vu-grad">5G Ultra</span><br><span class="vu-grad">Wideband.</span></p><p>So you can<br>do more.</p></div><ul>{six}</ul>'
            '<p class="vu-fine">Public Wi-Fi speeds from March 2021, based on Opensignal independent analysis of measurements recorded during the period December 19, 2020 – March 19, 2021. © Opensignal Limited. HD availability may depend on the specific Verizon data plan in which a customer is enrolled. '
            'Comparison is to median Verizon 4G LTE speeds. Lag dependent upon 5G spectrum. © 2022 Verizon.</p></div>')
    apps = band("", head("Applications") + f'<div class="vu-apps">{benefits}{strip1}{strip2}{wide}</div>')

    note = "Designed for the retail store for the Ultra campaign. I made sure every piece is accessible and follows the brand guidelines."
    art_ = band("is-next", head("Visual design for store").replace("</div>", f'<div class="vg-intro"><p>{note}</p></div></div>') + f'<div class="vu-shots">{shots}</div>')

    return f"""<section class="sec vg vu" aria-label="Verizon Ultra campaign guidelines">
<link rel="stylesheet" href="{r}css/verizon-guide.css?v={ver}">
<link rel="stylesheet" href="{r}css/verizon-ultra.css?v={ver}">
<h2 class="sec-h">Verizon Ultra campaign guidelines</h2>
{sprite}<div class="vg-site">
{wall}
{size}{colour}{typ}{apps}{art_}
</div>
<script src="{r}js/verizon-ultra.js?v={ver}" defer></script>
</section>"""
