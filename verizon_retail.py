"""Verizon Retail Design System, digitised: the six-theme overview board (drop40) as a live section.

Words are the board's own. The tiles are vector, drawn in the board's proportions (540 x 231 each);
the two photographs come from larger renders of the same pictures: the product strip (drop63, straightened) and the hand with a tablet (p13). Gray micro-copy that cannot
be read on the board is left out. Uses the bands and type of css/verizon-guide.css.

    import verizon_retail; verizon_retail.html("../", VER)
"""
import html as _h
from verizon_type import kept
esc = _h.escape
CHECK = "M0 283H88L176 472 396 0H484L220 567H132Z"
APPLE = ("M12.152 6.896c-.948 0-2.415-1.078-3.96-1.04-2.04.027-3.91 1.183-4.961 3.014-2.117 3.675-.546 9.103 1.519 12.09 1.013 1.454 2.208 3.09 3.792 3.039 "
         "1.52-.065 2.09-.987 3.935-.987 1.831 0 2.35.987 3.96.948 1.637-.026 2.676-1.48 3.676-2.948 1.156-1.688 1.636-3.325 1.662-3.415-.039-.013-3.182-1.221-3.22-4.857"
         "-.026-3.04 2.48-4.494 2.597-4.559-1.429-2.09-3.623-2.324-4.39-2.376-2-.156-3.675 1.09-4.61 1.09zM15.53 3.83c.843-1.012 1.4-2.427 1.245-3.83-1.207.052-2.662.805"
         "-3.532 1.818-.78.896-1.454 2.338-1.273 3.714 1.338.104 2.715-.688 3.559-1.701")

def rect(x, y, w, h, fill="#fff", more=""): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" {more}/>'
def text(x, y, size, lines, fill="#000", lead=1.0, more=""):
    return "".join(f'<text x="{x}" y="{y + i*size*lead:.1f}" font-size="{size}" fill="{fill}" {more}>{esc(t)}</text>' for i, t in enumerate(lines.split("|")))
def tile(label, inner, box="0 0 540 231"):
    """box: the part of the board's 540 x 231 tile the drawing takes up, so it fills the column."""
    w, h = box.split()[2:]; return f'<svg class="vr-tile" viewBox="{box}" style="--a:{float(w)/float(h):.4f}" role="img" aria-label="{esc(label)}">{inner}</svg>'
def arrow(x, y, s=1): return f'<path d="M{x} {y}h{9*s}m{-3.5*s} {-3.5*s}l{3.5*s} {3.5*s}l{-3.5*s} {3.5*s}" fill="none" stroke="#777" stroke-width="{.9*s}"/>'

def defs():
    def lg(i, a, b, c="0 0 1 1"):
        x1, y1, x2, y2 = c.split()
        return f'<linearGradient id="vr-{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"><stop stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>'
    sector = lambda pts, f: f'<path d="M75 154L{pts}Z" fill="{f}"/>'
    front = ('<g id="vr-front"><rect width="150" height="308" rx="23" fill="#35452f"/><rect x="2.5" y="2.5" width="145" height="303" rx="21" fill="#050705"/><g clip-path="url(#vr-scr)">'
             '<rect width="150" height="308" fill="#1a3524"/>' + sector("8 70 8 8 96 8", "url(#vr-a)") + sector("96 8 142 8 142 160", "url(#vr-b)")
             + sector("142 160 142 262", "url(#vr-c)") + sector("142 262 142 300 8 300", "url(#vr-d)") + sector("8 300 8 70", "url(#vr-e)")
             + '</g><path d="M46 7h58v5a8 8 0 0 1-8 8H54a8 8 0 0 1-8-8z" fill="#050705"/></g>')
    lens = lambda x, y: f'<circle cx="{x}" cy="{y}" r="14" fill="#1d271c"/><circle cx="{x}" cy="{y}" r="10.5" fill="#070a0a"/><circle cx="{x-2}" cy="{y-3}" r="3.4" fill="#2c3f55"/>'
    back = ('<g id="vr-back"><rect width="150" height="308" rx="23" fill="#52644a"/><rect x="2" y="2" width="146" height="304" rx="21" fill="url(#vr-g)"/>'
            '<rect x="9" y="9" width="68" height="68" rx="19" fill="#44563e" stroke="#6a7c61" stroke-width="1"/>' + lens(28, 28) + lens(57, 57)
            + '<circle cx="57" cy="28" r="5" fill="#f1ead8"/>' + f'<path transform="translate(57 109) scale(1.5)" fill="url(#vr-s)" d="{APPLE}"/></g>')
    # the poster: the two phones leaning on each other, 690 x 462
    poster = (rect(0, 0, 690, 462) + f'<path transform="translate(262 33) scale(1)" d="{APPLE}"/>' + '<text x="289" y="56" font-size="28" style="font-weight:400">iPhone 13</text>'
              '<g clip-path="url(#vr-pc)"><use href="#vr-front" transform="matrix(.889 1.74 -1.126 1.775 267 66)"/><use href="#vr-back" transform="matrix(.889 -1.74 1.126 1.775 294 328)"/></g>')
    wood = ('<pattern id="vr-wood" width="150" height="46" patternUnits="userSpaceOnUse"><rect width="150" height="46" fill="#e8d0b2"/><g fill="none" stroke="#d9bb97" stroke-width="1" opacity=".75">'
            '<path d="M0 7q38 5 75 0t75 0M0 16q38-4 75 1t75-1M0 25q38 6 75 0t75 0M0 33q38-3 75 0t75 0M0 41q38 3 75 0t75 0"/></g></pattern>')
    return ('<svg class="vr-defs" width="0" height="0" aria-hidden="true"><defs>' + lg("a", "#d3b0e6", "#2f86c9") + lg("b", "#1d5a3c", "#2aa6a0", "0 0 0 1") + lg("c", "#2f9d62", "#c6e860", "0 0 1 1")
            + lg("d", "#17805f", "#8fd65a", "0 0 1 0") + lg("e", "#0f2417", "#1f7d5e", "0 0 0 1") + lg("g", "#5a6c52", "#2b3a28") + lg("s", "#8d9a88", "#dfe4dc", "0 0 0 1")
            + lg("p", "#2b1466", "#6a3fe0") + lg("q", "#cfc8e6", "#a49cc4", "0 0 0 1")
            + '<clipPath id="vr-scr"><rect x="8" y="8" width="134" height="292" rx="16"/></clipPath><clipPath id="vr-pc"><path d="M0 0H690V462H0Z"/></clipPath>'
            '<clipPath id="vr-ip"><path d="M10 6L44 0Q47 0 47 3V77Q47 80 44 79.500L10 72Z"/></clipPath>'
            + wood + front + back + f'<g id="vr-poster">{poster}</g>' + '</defs></svg>')

def plan(label, fix, zones):
    """The store plan: walls stay black, `fix` colours the fixtures, `zones` the campaign zones (window, spotlight)."""
    f = "".join(f"M{x} {y}h{w}v{h}h-{w}z" for x, y, w, h in
        [(43, 3, 68, 5), (43, 22, 13, 7), (43, 46, 12, 6), (43, 67, 12, 5), (43, 91, 12, 5), (99, 22, 12, 6), (99, 46, 12, 6), (99, 67, 12, 5), (99, 91, 12, 5),
         (74, 22, 8, 30), (72, 35, 12, 4), (74, 66, 8, 30), (72, 79, 12, 4), (18, 39, 4, 44)])
    walls = "M0 0h147v51h-3V3H0zM144 67h3v51H0v-3h15V17h3v98h126zM1 24h14v3H1z"
    return tile(label, f'<g transform="translate(152 26) scale(1.495)"><path d="{walls}"/><path d="{f}" fill="{fix}"/>{rect(122, 51, 3, 17, "#000" if fix == "#000" else "#f00")}'
                f'{rect(125, 51, 3, 17, zones)}{rect(140, 20, 3, 11, zones)}{rect(46, 113, 91, 2.6, "#f00")}</g>', "152 26 220 176.500")

def plans(cols, w, h, x0, s):
    """The "Plans" screen: the first `cols` columns of it, at scale s."""
    C = [("5G|Get More", "Experience our|best plan ever."), ("5G|Do More", "Connectivity is|everything."), ("5G|Play More", "Stream your|heart out."), ("5G|Start", "Just the basics.")]
    o = f'<text transform="translate({26*s:.1f} {70*s:.1f}) rotate(-90)" font-size="{22*s:.1f}" fill="#f00">Plans</text>' + text(10*s, 88*s, 5.2*s, "Explore our plans|and only pay for what|you need.", lead=1.18)
    for i, (a, b) in enumerate(C[:cols]):
        x = (x0 + i*80)*s
        o += f'<path d="M{x-8*s:.1f} {3*s}V{h-3*s:.1f}" stroke="#e9e9e9" stroke-width="{s}"/>' + text(x, 18*s, 11.6*s, a, lead=1.06) + text(x, 41*s, 5.4*s, b, lead=1.15) + arrow(x + 58*s, h - 13*s, .6*s)
    return o

@kept
def html(r, ver):
    g = f"{r}assets/verizon/retail/"
    def pic(k, w, h, alt, cls=""): return f'<div class="vr-tile vr-pic {cls}"><img src="{g}{k}.webp" width="{w}" height="{h}" alt="{esc(alt)}" loading="lazy" decoding="async"></div>'
    def say(t): return '<div class="vr-tile vr-say"><p>' + "<br>".join(esc(x) for x in t.split("|")) + '</p></div>'
    def table(cols, cls=""): return f'<dl class="vr-tile vr-table {cls}">' + "".join(
        f'<div><dt>{a}</dt>' + "".join(f'<dd>{"<br>".join(esc(x) for x in b.split("|"))}</dd>' for b in bs) + '</div>' for a, *bs in cols) + '</dl>'
    def item(t, body, cls=""): return f'<li class="{cls}"><h4>{"<br>".join(esc(x) for x in t.split("|"))}</h4>{body}</li>'
    def theme(t, *items): return f'<div class="vr-theme"><h3>{t}</h3><ul>{"".join(items)}</ul></div>'

    dot = lambda x, c: f'<circle cx="{x}" cy="108" r="63" fill="{c}"/>'
    color = theme("Color",
        item("Primary:|Black, White, Red", tile("Black, white and red", dot(97, "#000") + dot(270, "#fff") + dot(443, "#f00"))),
        item("Secondary:|Light gray", tile("Light gray", '<circle cx="270" cy="115" r="63" fill="none" stroke="#fff" stroke-width="8"/>')),
        item("Use white as|a consistent base.", tile("White wall panels with a red poster", rect(0, 0, 540, 231, "#efefef") + "".join(rect(x, 28, 88, 132) for x in (42, 134, 226, 318, 410)) + rect(42, 164, 456, 38) + "".join(f'<path d="M{x} 164V202" stroke="#e4e4e4" stroke-width="1.500"/>' for x in (156, 270, 384)) + rect(0, 206, 540, 25, "#d3d3d3")
            + '<text transform="translate(97 150) rotate(-90)" font-size="33">Home</text>' + rect(146, 60, 64, 88, "#e00") + "".join(rect(326, y, 72, 3, "#c9c9c9") for y in (68, 98, 128)) + rect(420, 62, 68, 40, "#000"))),
        item("Use red to add emphasis,|selectively.", tile("Counter sign: Build your bundle. Choose 3 or more of your favorites and get up to 30% off.",
            '<g transform="translate(-29 -32) scale(1.12)">' + rect(212, 47, 105, 134, "#000", 'rx="3"') + rect(216.5, 51.5, 96, 127) + rect(203, 178, 123, 8, "#000")
            + text(220, 72, 22.5, "Build|your|bundle.", "#e2231a") + text(220, 138, 8.6, "Choose 3 or more|of your favorites|and get up to 30% off.", "#222", .98, 'style="font-weight:400"') + '</g>', "197 19.500 139.500 158")),
        item("Use gray as|a support color.", tile("Shelf header: Level up with the best in gaming.", rect(55, 67, 429, 90) + rect(167, 78, 306, 69, "#e4e5e7") + text(66, 87, 13, "Level up|with the best|in gaming."), "66 77 408 71")))
    typ = theme("Type",
        item("Approved|sizes", table([("1000", "Navigation"), ("700", "Focal wall"), ("250", "Headers|Wayfinding"), ("100", "Secondary|wayfinding|RTBs|CTAs"),
                                      ("36", "Detail copy|Features|Prices"), ("18", "Disclaimers|6x7 cards"), ("8", "Legal")], "is-4"), "is-wide"),
        item("Approved|weights", table([("Bold", "Headlines|Wayfinding|Subheads|RTBs|CTAs"), ("Regular", "Body copy|Features")], "is-2")))
    imagery = theme("Imagery",
        item("Type 1:|Product curations", pic("curation", 1230, 260, "Smart home products on red", "is-framed")),
        item("Type 2:|Product and humanity", pic("humanity", 1155, 394, "Hand carrying a tablet in a black case", "is-framed")),
        item("Type 3:|Partner visuals (P1 only)", tile("iPhone 13 poster, two green phones leaning on each other", '<use href="#vr-poster" transform="translate(133 25) scale(.397)"/>', "133 25 274 183.500")))
    copy = theme("Copy",
        item("Keep copy|conversational.", say("The price|is the price.|Period.")),
        item("Differentiate with|Verizon’s value.", say("All your|entertainment.|All in|one place.")),
        item("Keep it simple and|benefit-driven.", say("Skip the line.")))

    # campaign: the entry display
    def stand(x): return rect(x+9, 60, 11, 122, "#b5b5b5") + rect(x+74, 60, 11, 122, "#b5b5b5") + rect(x, 24, 93, 59) + rect(x, 90, 93, 59)
    def cut(i, x): return f'<clipPath id="vr-cut{i}"><path d="M{x} 24h93v59h-93zM{x} 90h93v59h-93z"/></clipPath>'
    display = tile("Entry display with iPhone 13 posters on a wood counter",
        f'<defs>{cut(1, 81)}{cut(2, 347)}</defs>' + rect(77, 217, 367, 9, "#b9b9b9") + stand(81) + stand(347) + rect(71, 182, 380, 35)
        + '<g clip-path="url(#vr-cut1)"><use href="#vr-back" transform="matrix(.115 -.04 0 .345 127 37)"/><use href="#vr-front" transform="matrix(.12 .04 0 .345 110 32)"/></g>'
        + '<g clip-path="url(#vr-cut2)"><use href="#vr-back" transform="translate(360 36) scale(.325)"/><use href="#vr-front" transform="translate(384 36) scale(.325)"/></g>'
        + '<use href="#vr-poster" transform="translate(183 44) scale(.2265)"/>' + rect(183, 148, 156.300, 69, "url(#vr-wood)"), "71 24 380 202")
    panels = tile("Back to school wall: Students. Own the school year. Get the new iPad Air for less than $12/mo.",
        "".join(rect(x, 42, 82, 145) for x in (55, 142, 229, 315, 401)) + '<text transform="translate(129 172) rotate(-90)" font-size="31">Students</text>'
        + text(183, 100, 11.5, "Own|the|school|year.", more='text-anchor="middle"') + text(356, 98, 10.6, "Get the new|iPad Air|for less than|$12/mo.", more='text-anchor="middle"')
        + '<g transform="translate(246 74)"><path d="M3 1L13 0V80L3 79Q1 78 1 76V4Q1 1 3 1Z" fill="url(#vr-q)"/><path d="M10 6L44 0Q47 0 47 3V77Q47 80 44 79.500L10 72Z" transform="matrix(1 0 0 1.03 -1 1)" fill="#17131f"/>'
          '<g clip-path="url(#vr-ip)"><path d="M12 8L45 2V78L12 71Z" fill="url(#vr-p)"/><g fill="none" stroke-linecap="round" stroke-width="7"><path d="M14 26Q30 8 44 22" stroke="#8d6bff"/><path d="M14 48Q26 28 44 42" stroke="#1a0b45"/><path d="M18 62Q34 42 44 60" stroke="#a98bff"/></g></g></g>'
        + f'<path transform="translate(410 75) scale(.135)" fill="#e00" d="{CHECK}"/>', "100 40 380 140")
    campaign = theme("Campaign",
        item("P1 stories may have|a unique look.", display),
        item("P1 identity exists only on|S2D, spotlight, ticker.", plan("Store plan with only the window, spotlight and ticker in red", "#000", "#f00")),
        item("Follow Retail Design|System within the store.", plan("Store plan with every fixture in red", "#f00", "#000")),
        item("P2 and P3 may not have|a unique look (follow RDS).", panels))

    tablet = tile("Tablet screen: Mix and match your plans. Pick one plan for all your lines. Explore our plans for Apple.",
        rect(211, 11.5, 115, 202, "#fff", 'stroke="#000" stroke-width="1.8"') + "".join(
            f'<path d="M219 {y+38}h100" stroke="#ededed"/>' + text(226, y, 8.2, t, lead=1.12) + arrow(303, y + 26, .85) for y, t in ((55, "Mix and match|your plans."), (111, "Pick one plan for|all your lines."), (167, "Explore our plans|for Apple."))), "210 10.500 117 204")
    screen = tile("Wide screen: Plans. 5G Get More, 5G Do More, 5G Play More, 5G Start.", '<g transform="translate(67 59)">' + rect(0, 0, 400, 114, "#fff", 'stroke="#000" stroke-width="1.8"') + plans(4, 400, 114, 92, 1) + '</g>', "66 58 402 116")
    wood = lambda x, y, w, h: rect(x, y, w, h, "url(#vr-wood)")
    slot = lambda x, y, w: rect(x, y, w, 2.4, "#6d6154")
    shelf = tile("Live Try wall with a wide Plans screen and a small screen in matching black frames",
        rect(0, 32, 540, 19, "#c4c4c4") + rect(0, 114, 540, 19, "#c4c4c4") + wood(0, 0, 27, 51) + wood(49, 0, 110, 51) + wood(180, 0, 186, 51) + wood(388, 0, 54, 51) + wood(464, 0, 76, 51)
        + slot(0, 15, 17) + slot(58, 15, 92) + slot(187, 15, 172) + slot(393, 15, 46) + slot(471, 15, 69)
        + wood(0, 62, 27, 71) + wood(49, 62, 110, 71) + wood(464, 62, 76, 71) + slot(0, 96, 17) + slot(58, 96, 92) + slot(471, 96, 69)
        + "".join(rect(x, 0, 10, 51, "#000") for x in (39, 170, 378, 454)) + rect(39, 62, 10, 71, "#000") + rect(454, 62, 10, 71, "#000") + rect(0, 51, 540, 11, "#f0f0f0")
        + rect(0, 133, 540, 49, "#efefef") + rect(0, 181, 540, 19, "#6f7070") + rect(0, 200, 540, 31, "#b3b3b3") + rect(143, 200, 2, 31, "#7f7f7f") + rect(370, 200, 2, 31, "#7f7f7f")
        + rect(171, 61, 199, 73, "#fff", 'stroke="#000" stroke-width="4" rx="2"') + f'<g transform="translate(172 62)">{plans(3, 196, 71, 87, .63)}</g>' + rect(387, 62, 42, 71, "#fff", 'stroke="#000" stroke-width="4" rx="2"'))
    laptop = tile("Screen: Wireless home internet, powered by 5G Ultra Wideband.",
        '<path d="M132 187V39q0-6 6-6h260q6 0 6 6v148z" fill="#000"/>' + rect(135.5, 37, 265, 150) + rect(125, 186, 286, 17, "#000") + text(148, 58, 16, "Wireless home|internet, powered by") + text(148, 90, 16, "5G Ultra Wideband.", "#e00")
        + rect(182, 178, 21, 1.8, "#e00"), "125 33 286 170")
    digital = theme("Digital",
        item("Ensure role clarity|before adding.", tablet), item("Leverage digital to|replace print.", screen),
        item("Follow human-centered|sizing hierarchy.", table([("Small", "Focused|interaction", "15” tablet|Showcase"), ("Medium", "Light|interaction", "40”"), ("Large", "Passive|attract", "S2D|Ticker|TVs")], "is-3")),
        item("Ensure hardware form|factor consistency.", shelf), item("Ensure simplicity, not|reformatted websites.", laptop))

    return f"""<section class="sec vg vr" aria-label="Verizon Retail Design System">
<link rel="stylesheet" href="{r}css/verizon-retail.css?v={ver}">
<h2 class="sec-h">Retail Design System</h2>
{defs()}<div class="vg-site">
{color}{typ}{imagery}{copy}{campaign}{digital}
</div>
</section>"""
