"""Verizon design guidelines (28 May 2021, draft), digitised: a live section on the Verizon page.

The slides' text is set in Verizon NHG, and the checkmark, logo, clear space, diagrid, network graphic
and colour are drawn as vector or canvas; only the photographs come from the slides.
The packaging is redrawn straight on in verizon_packs.py. NHG Thin is
not among the font files, so its specimen lines are outlines traced from the slides (verizon_outlines.json).
Motion (js/verizon-guide.js) follows sui.io/security: a dot-matrix symbol, headlines that rise line by
line out of a mask, dotted rules that draw across, cards that arrive once.

    import verizon_guide; verizon_guide.html("../", VER)
"""
import html as _h, json, os
from verizon_type import kept
import verizon_axo, verizon_color, verizon_packs
esc = _h.escape
HERE = os.path.dirname(os.path.abspath(__file__))
OL = json.load(open(os.path.join(HERE, "verizon_outlines.json")))
SZ = json.load(open(os.path.join(HERE, "assets/verizon/guide/sizes.json")))

# The mark, measured off the "Same checkmark, but better" slide. 484 x 567, 65 degree strokes.
NEW = "M0 283H88L176 472 396 0H484L220 567H132Z"
# The checkmark inside the logo is a little taller; this one is the vector on the logo page of the PDF.
LCK = "M0 289.7H88L176 482.9 396 0H484L220 579.4H132Z"
OLD = "M0 284H87L167 457 380 0H466L202 567H132Z"
def ck(cls=""): return f'<svg class="vg-ck {cls}" viewBox="0 0 484 567" aria-hidden="true"><path d="{NEW}"/></svg>'

def outline(k, label="", cls=""):
    o = OL[k]
    a = f'role="img" aria-label="{esc(label)}"' if label else 'aria-hidden="true"'
    return f'<svg class="vg-ol {cls}" viewBox="0 0 {o["w"]} {o["h"]}" {a}><path fill-rule="evenodd" d="{o["d"]}"/></svg>'
def line(inner, cls=""): return f'<span class="vg-line {cls}"><span>{inner}</span></span>'

def logo():
    """The masterbrand logo: traced word, with the mark placed as on the clear space slide."""
    o = OL["logo"]
    return f'<path fill-rule="evenodd" d="{o["d"]}"/>'

def head(black, red="", text="", n=""):
    t = (f'<span class="vg-red">{esc(red)}</span> ' if red else "") + esc(black)
    if red and black: t = f'<span class="vg-red" data-split>{esc(red)}</span><span data-split>{esc(black)}</span>'
    else: t = f'<span data-split{" class=vg-red" if red else ""}>{esc(red or black)}</span>'
    ps = "".join(f'<p data-split>{esc(p)}</p>' for p in ([text] if isinstance(text, str) else text) if p)
    return (f'<header class="vg-head"><h3 class="vg-h">{t}</h3><i class="vg-rule"></i>'
            + (f'<div class="vg-intro">{ps}</div>' if ps else "") + '</header>')

def band(cls, inner): return f'<div class="vg-band {cls}">{inner}</div>'

@kept
def router_front():
    """The gray router from the front, whole: the photograph stopped at its right edge. Its left half is measured, and mirrored about the checkmark."""
    ink = 'fill="#fff" stroke="#111" stroke-width="2.200" stroke-linejoin="round" stroke-linecap="round"'
    w, h = SZ["recap2"]; H = 1840 * h / w
    return (f'<svg class="vg-line-art" viewBox="8 {455 - H/2:.0f} 1840 {H:.0f}" role="img" aria-label="Line drawing of the router from the front, wide and low, the checkmark in the middle and its cable below"><g {ink}>'
            '<path d="M186 632C214 700 330 727 560 727H1296C1526 727 1642 700 1670 632Z"/><path d="M892 727V716C892 700 906 692 928 692S964 700 964 716V727Z"/><path d="M914 700L932 905H964L946 700Z" stroke="none"/><path d="M914 700L932 905M946 700L964 905" fill="none"/>'
            '<path d="M258 250C290 190 420 162 600 162H1256C1436 162 1566 190 1598 250L1716 602C1722 622 1700 634 1670 641C1570 668 1420 686 1256 686H600C436 686 286 668 186 641C156 634 134 622 140 602Z"/>'
            f'<path transform="translate(879 367) scale(.2028)" vector-effect="non-scaling-stroke" stroke-width="1.100" d="{NEW}"/></g></svg>')

def terms_laptop():
    """The terms page on the whole laptop. The photograph was cut through its lines; the last word or two of each is filled in."""
    w, h = SZ["thin2"]; H = 2124 * h / w
    L = ["Thank you for using our products and services.", "When you use our technologies, you agree", "to certain terms, which can be found in this", "section. We also provide you with information", "about state-specific tariffs, an archive of", "network disclosures and a guide on our", "network management principles."]
    return (f'<svg viewBox="0 {598 - H/2:.0f} 2124 {H:.0f}" role="img" aria-label="Terms and Conditions on verizon.com, on a laptop"><defs><linearGradient id="tl-b" x2="0" y2="1"><stop stop-color="#f4f5f5"/><stop offset=".45" stop-color="#e3e4e4"/><stop offset=".5" stop-color="#cfd0d0"/><stop offset="1" stop-color="#b9baba"/></linearGradient></defs>'
            '<path d="M221 1119V54Q221 8 267 8H1855Q1901 8 1901 54V1119Z" fill="#d4d6d6"/><path d="M224 1119V56Q224 11 269 11H1853Q1898 11 1898 56V1119Z"/><path fill="#fff" d="M289 214H1835V1060H289Z"/>'
            '<path d="M3 1118H2121V1138Q2090 1172 2010 1172H114Q34 1172 3 1138Z" fill="url(#tl-b)"/><path d="M845 1118H1284Q1282 1130 1268 1130H861Q847 1130 845 1118Z" fill="#c3c5c5"/>'
            f'<path transform="translate(346 104) scale(.128)" fill="#e00" d="{NEW}"/><g font-family="VZ NHG,Helvetica Neue,Arial,sans-serif"><text x="346" y="308" font-size="26">Business About &gt; Terms &amp; Conditions &gt; <tspan font-weight="700">Overview</tspan></text>'
            '<text x="372" y="490" font-size="63" font-weight="700" letter-spacing="-1">Terms &amp; Conditions</text>' + "".join(f'<text x="372" y="{560 + i*69}" font-size="63" letter-spacing="-1">{t}</text>' for i, t in enumerate(L)) + '</g></svg>')

def html(r, ver):
    g = f"{r}assets/verizon/guide/"
    def img(k, alt):
        w, h = SZ[k]
        return f'<img src="{g}{k}.webp" width="{w}" height="{h}" alt="{esc(alt)}" loading="lazy" decoding="async">'
    def fig(k, alt, cap="", sub="", cls=""):
        c = (f'<figcaption>{f"<b>{esc(cap)}</b>" if sub else esc(cap)}{f"<span>{esc(sub)}</span>" if sub else ""}</figcaption>') if cap else ""
        return f'<figure class="vg-card {cls}"><div class="vg-ph">{img(k, alt)}</div>{c}</figure>'
    def art(svg): return f'<figure class="vg-card"><div class="vg-ph">{svg}</div></figure>'
    packs_family, _, packs_phone = verizon_packs.make(g, SZ)
    def figs(n, *f): return f'<div class="vg-grid is-{n}">' + "".join(f) + '</div>'
    def ul(items): return '<ul class="vg-ul">' + "".join(f"<li>{esc(x)}</li>" for x in items) + "</ul>"

    hero = f"""<div class="vg-hero">
  <canvas class="vg-dots" aria-hidden="true"></canvas>
  <h3 class="vg-title" aria-label="Designed by Verizon">{line("Designed")}{line("by Verizon")}</h3>
  <p class="vg-cover">{line("Design guidelines")}{line("28 May 2021, Draft")}</p>
</div>"""

    # ---- the checkmark
    def mark(d, lines, name):
        return (f'<figure class="vg-draw"><svg viewBox="-30 -6 544 579" role="img" aria-label="{name}"><path class="vg-fill" d="{d}"/>'
                f'<g class="vg-ink">{"".join(f"<path pathLength=1 d={chr(34)}{x}{chr(34)} />" for x in lines)}</g></svg><figcaption>{name}</figcaption></figure>')
    better = band("", head("Same checkmark, but better", text=[
        "The former checkmark was drawn with typographic principles. It had subtle optical adjustments that made it render more like an elegant piece of typography.",
        "The new checkmark was drawn using precise geometry, resulting in a slightly wider base and wing span. This increases legibility at small sizes and allows the check to be used more effectively in geometry-based designs."])
        + '<div class="vg-versus">'
        + mark(OLD, ["M44 284L175 567", "M423 0L159 567", "M167 457L218 567", "M167 457L116 567"], "Former checkmark")
        + '<svg class="vg-arrow" viewBox="0 0 80 80" aria-hidden="true"><path pathLength="1" d="M1 40H77M39 2L77 40 39 78"/></svg>'
        + mark(NEW, ["M44 283L176 567", "M440 0L176 567", "M176 472L220 567", "M176 472L132 567"], "New checkmark") + '</div>')

    gh = f'<path d="{NEW}"/>'
    # The space on every side is one checkmark width; the top and bottom marks lie on their side.
    clear_ck = (f'<svg class="vg-clear" viewBox="-4 -4 1460 1543" role="img" aria-label="Clear space around the checkmark: one checkmark width on every side">'
                f'<g class="vg-ghosts"><g style="--fx:484px"><g transform="translate(0 484)">{gh}</g></g><g style="--fx:-484px"><g transform="translate(968 484)">{gh}</g></g>'
                f'<g style="--fy:484px"><g transform="translate(442.5 484) rotate(-90)">{gh}</g></g><g style="--fy:-484px"><g transform="translate(442.5 1535) rotate(-90)">{gh}</g></g></g>'
                f'<rect class="vg-box" pathLength="1" width="1452" height="1535"/><rect class="vg-box" pathLength="1" x="484" y="484" width="484" height="567"/>'
                f'<g class="vg-r" transform="translate(484 484)">{gh}</g></svg>')
    lw, lh = OL["logo"]["w"], OL["logo"]["h"]
    # In the PDF the logo's checkmark is 292 x 349.6 units at the word's scale, its top 49.8 above the word.
    s = 292 / 484; cx, W, H, u = lw - 1.7, lw - 1.7 + 292, lh + 49.8, 292
    def g2(x, y, rot=""): return f'<g transform="translate({x} {y}) {rot} scale({s:.4f})"><path d="{LCK}"/></g>'
    clear_logo = (f'<svg class="vg-clear" viewBox="-6 -6 {W+2*u+12} {H+2*u+12}" role="img" aria-label="Clear space around the masterbrand logo: one checkmark width on every side">'
                  f'<g class="vg-ghosts"><g style="--fx:{u}px">{g2(0, u)}</g><g style="--fx:-{u}px">{g2(u+W, u)}</g>'
                  f'<g style="--fy:{u}px">{g2(u+W/2-174.8, u, "rotate(-90)")}</g><g style="--fy:-{u}px">{g2(u+W/2-174.8, 2*u+H, "rotate(-90)")}</g></g>'
                  f'<rect class="vg-box" pathLength="1" width="{W+2*u}" height="{H+2*u}"/><rect class="vg-box" pathLength="1" x="{u}" y="{u}" width="{W}" height="{H}"/>'
                  f'<g transform="translate({u} {u})"><g transform="translate(0 49.8)">{logo()}</g><g class="vg-r">{g2(cx, 0)}</g></g></svg>')
    logo_svg = (f'<svg class="vg-logo" viewBox="0 0 {W} {H}" role="img" aria-label="Verizon"><g transform="translate(0 49.8)">{logo()}</g>'
                f'<g class="vg-r">{g2(cx, 0)}</g></svg>')
    clear = band("is-gray", head("Clear space and minimum size use", text="Ensure there is adequate space around the checkmark and logo. When using the marks at small sizes do not go smaller than the measurements specified.")
        + f'<div class="vg-spaces"><div class="vg-draw">{clear_ck}<p class="vg-min"><span style="width:30px">{ck("vg-r")}</span><b>30px min</b></p></div>'
          f'<div class="vg-draw">{clear_logo}<p class="vg-min"><span style="width:100px">{logo_svg}</span><b>100px min</b></p></div></div>')

    def tile(style, marks, cap, sub="", no=False, pic=""):
        x = '<i class="vg-x" aria-label="Don&#39;t"></i>' if no else ""
        return (f'<figure class="vg-card vg-tile"><div class="vg-ground" style="{style}">{pic}{marks}</div>'
                f'<figcaption>{x}<span>{esc(cap)}{"<br>" + esc(sub) if sub else ""}</span></figcaption></figure>')
    def c(col): return f'<svg class="vg-ck" viewBox="0 0 484 567" aria-hidden="true" style="fill:{col}"><path d="{NEW}"/></svg>'
    grounds = band("", head("On colored backgrounds", text="Only use the checkmark on approved color fields and images with adequate contrast.")
        + figs("4 vg-tiles",
            tile("background:#000", c("#e00"), "On black background"),
            tile("background:#fff;box-shadow:inset 0 0 0 1px #d8dada", c("#e00"), "On white background"),
            tile("background:#e00", c("#fff") + c("#000"), "On red background", "For limited use and requires approval"),
            tile("", "", "Tonal coloration", "Embossing or etching into materials", pic=img("on-tonal", "Checkmark embossed tone on tone")),
            tile("", "", "On photography", "Ensure contrast and legibility", pic=img("on-photo", "Red checkmark on a dark blue photograph")),
            tile("background:#00aeef", c("#fff"), "Don't use on a colored background not in the Verizon color palette", no=True),
            tile("background:#fff;box-shadow:inset 0 0 0 1px #d8dada", c("#ec008c"), "Don't colorize the check in a different color", no=True),
            tile("", "", "Don't use the checkmark on a visually busy image", no=True, pic=img("on-busy", "Red checkmark lost on a busy orange photograph"))))

    ways = band("is-gray", head("Two ways to use the standalone checkmark")
        + f"""<div class="vg-grid is-2 vg-ways">
  <div class="vg-card"><div class="vg-stage is-small">{ck("vg-r")}</div><h4><b>Small</b><b>“Quiet confidence”</b>Use for identification</h4>
    {ul(["Hardware", "Packaging", "Verizon.com", "Social media", "Retail signage", "Commercial spots", "Start-up screens", "Corporate comms", "Swag"])}</div>
  <div class="vg-card"><div class="vg-stage is-large">{ck("vg-r")}</div><h4><b>Large</b><b>“Iconic impact”</b>Use for expression</h4>
    {ul(["Fleet", "Shopping bags", "Events", "Tradeshow", "Curated digital walls", "Expressive animations"])}</div>
</div>""")

    spots = [("tl", "Top left"), ("tr", "Top right"), ("c", "Centered"), ("bl", "Bottom left"), ("br", "Bottom right")]
    place = band("", head("Size and placement", "Quiet confidence", [
        "Scale the checkmark between 10–20% of the height of the artboard. The check should look modest and tastefully sized.",
        "It can be vertically and horizontally centered, with the inner angle aligned along the vertical midpoint, or placed in any of the four corners. Maintain the recommended side margins."])
        + f"""<div class="vg-place" data-pos="c" style="--s:15">
  <div class="vg-board">
    <i class="vg-mid"></i>
    {"".join(f'<button type="button" class="vg-spot is-{k}" data-to="{k}" aria-label="{n}" aria-pressed="{"true" if k == "c" else "false"}">{ck()}</button>' for k, n in spots)}
    <div class="vg-mover">{ck("vg-r")}<span class="vg-br"><b class="vg-pct">15%</b></span><span class="vg-mg">X/4</span></div>
  </div>
</div>""")

    apps = band("", head("Applications", "Quiet confidence")
        + figs(2, f'<figure class="vg-card"><div class="vg-ph"><img src="{g}axo-router.svg?v={ver}" width="1200" height="1402" alt="Line drawing of a router seen from slightly above: a rounded body with a perforated top, a base that turns in, and the checkmark on its front" loading="lazy" decoding="async"></div><figcaption>On hardware</figcaption></figure>', fig("card", "Black Verizon Visa cards with a small red checkmark", "Verizon Visa Card")))

    impact = band("is-gray", head("Using the checkmark at large sizes", "Iconic impact")
        + f"""<div class="vg-split"><div class="vg-defs">
  <div><h4 data-split>When to use</h4><p data-split>When promoting the larger Verizon brand in a proud, expressive way.</p></div>
  <div><h4 data-split>Where to use</h4><p data-split>On highly-visible applications that are not in Verizon environments like: fleet, shopping bags, events, tradeshow, curated digital walls, expressive animations.</p></div>
  <div><h4 data-split>How to use</h4><p data-split>Keep the design simple and let the check do most of the work. Support the check with the masterbrand logo to ensure connection to the brand, but treat it small like a footnote or sign-off.</p></div>
</div><div class="vg-draw vg-sign">{ck("vg-r vg-fill")}</div></div>""")

    master = band("is-gray is-next", head("Incorporating masterbrand logo", "Iconic impact", [
        "The large checkmark often appears in non-Verizon environments and requires Verizon attribution. The addition of the logo connects the standalone checkmark back to the Verizon brand.",
        "The masterbrand logo must appear somewhere on the designed element. Avoid using the checkmark and logo on the same surface or side of a designed piece. If it must appear alongside the logo, use these sizing guides."])
        + f"""<div class="vg-grid is-2">{fig("truck", "Service truck with a large checkmark on its side and a small logo on the door", "Fleet includes a large check on the truck with small masterbrand logo on the door of the cab.")}
  <figure class="vg-card"><div class="vg-ph vg-ratio"><div class="vg-rel">{ck("vg-r")}<span class="vg-br"><b>100%</b></span></div>
    <div class="vg-lgs">{logo_svg.replace('role="img" aria-label="Verizon"', 'aria-hidden="true"') * 2}<div class="vg-rel">{logo_svg}<span class="vg-br"><b>15%<br>and under</b></span></div></div></div>
    <figcaption>The logo should appear much smaller than the checkmark. When possible, align the two graphics.</figcaption></figure></div>""")

    def rec(k, alt, t, p, ex):
        return (f'<figure class="vg-card"><div class="vg-ph">{k if k[0] == "<" else img(k, alt)}</div><figcaption><b>{esc(t)}</b><span>{esc(p)}</span>{ul(ex)}</figcaption></figure>')
    recap = band("", head("Recap", "Checkmark and logo use") + figs(3,
        rec(router_front(), "", "Using just the standalone check", "Use in Verizon environments or where the connection back to the brand is clear.",
            ["Checkmark on Verizon hardware", "Accessories packaging sold in Verizon stores", "Social media or .com"]),
        rec("recap2", "Two shopping bags, one with a large checkmark", "Standalone check as the lead + masterbrand logo", "Use in non-Verizon environments where connection to the brand is needed, but there’s opportunity to build checkmark recognition.",
            ["Shopping bag", "Commercials with unclear connection to Verizon", "Fleet"]),
        rec("recap3", "Moto G Play box with the masterbrand logo", "Masterbrand logo as the lead", "Use in instances where the recognition of the brand is essential.",
            ["Packaging that appears in other stores (Prepaid)", "OOH", "External report covers"])))

    # ---- typography
    thin = f"""<div class="vg-band is-black vg-thin"><p class="vg-h"><span class="vg-red" data-split>NHG Thin</span><span data-split>Introducing a new typographic voice</span></p>
  <div class="vg-spec" data-lines>{line(outline("name", "Verizon NHG Thin"), "is-name")}
    {line(outline("uc", "Capitals A to Z"))}{line(outline("lc", "Lowercase a to z"))}{line(outline("num", "Figures"))}</div></div>"""
    lorem = "Lorem ipsum dolor sit amet, consectetur adipiscing elit, sed do eiusmod tempor incididunt ut labore et dolore magna aliqua. Ut enim ad minim veniam, quis nostrud exercitation ullamco laboris nisi ut aliquip ex ea commodo consequat."
    def ow(k, label=""): return f'<span class="vg-line" style="width:{OL[k]["w"]/3407*100:.2f}%"><span>{outline(k, label)}</span></span>'
    styles = band("", head("Basic type styles", "NHG Thin") + f"""<div class="vg-grid is-2 vg-dodont">
  <div data-lines><b class="vg-tag">Do</b><div class="vg-o2">{ow("use1", "Use NHG Thin for display only")}{ow("use2")}</div><div class="vg-o1">{ow("sub", "NHG Thin as a subhead")}</div>
    <h4>Continue to use NHG Bold and Regular for all body copy</h4><p data-split>{lorem}</p></div>
  <div data-lines><b class="vg-tag"><i class="vg-x" aria-hidden="true"></i>Don’t</b><div class="vg-o2">{ow("avoid1", "Avoid mixing weights of NHG")}{ow("avoid2")}</div><div class="vg-o1">{ow("ital", "Avoid NHG Thin Italic")}</div>
    <h4>Do not use NHG Thin in body copy</h4></div></div>""")
    typeapps = band("is-next", head("Applications", "NHG Thin") + figs(3, fig("thin1", "Notice to customers on a store window", "Customer facing messaging"),
        fig("thin2", "Social post with thin red line lettering", "Expressive graphics"), art(terms_laptop()).replace("</div></figure>", "</div><figcaption>Online use</figcaption></figure>")))
    vert = band("is-gray", head("", "Vertical NHG Bold in retail", [
        "Vertical NHG Bold will become a distinctive typographic treatment for the retail experience. Vertical type will be incorporated into static signage, on-screen graphics, and packaging.",
        "Vertical typography allows us to use text at a larger sizes and acts as a clearer wayfinding tool within the store.".replace("at a larger", "at larger")])
        + figs(2, fig("vert1", "Store front with vertical signage"), fig("vert2", "In-store screen with vertical menu names"), art(packs_phone().replace('<svg x="314" y="38" width="184" height="41.3" viewBox="0 0 2081 467">@LOGO@</svg>', f'<svg x="314" y="36" width="184" height="{184*H/W:.1f}" viewBox="0 0 {W} {H}"><g transform="translate(0 49.8)">{logo()}</g><g fill="#e00">{g2(cx, 0)}</g></svg>')), art(packs_family())) + verizon_axo.html(r, ver))
    custom = band("", head("NHG Customized", text="We’ll continue to create customized display versions of NHG for special campaigns, programs, and shorter-lived applications: season campaigns, keynote presentations, special events, internal campaigns.")
        + figs(2, fig("cust1", "Holiday, in outlined letters with stars and trees"), fig("cust2", "NHG Super Italic"), art(f'<img src="{g}tee.svg?v={ver}" width="1400" height="1234" alt="Black crew neck T-shirt laid flat, NAV across the chest in white, red and yellow, over Native Americans of Verizon, Protect the Sacred" loading="lazy" decoding="async">'), art(f'<img src="{g}badge.svg?v={ver}" width="1223" height="1078" alt="Flat drawing of a badge on a black hook: Hans Vestberg, CEO, above, and 5G Palo Alto Lab in white and red on black below" loading="lazy" decoding="async">')))

    # ---- diagrid
    import math
    dx, dy = 264, 283.5
    def grid(x0, x1, y0, y1):
        """Lines through the mark's own centre lines: horizontals every 283.5, 65 degree diagonals every 264."""
        o, sl = [], 132 / 283.5
        for k in range(-6, 9):
            y = 567 + k * dy
            if y0 <= y <= y1: o.append(f"M{x0} {y:g}H{x1}")
        for k in range(-9, 10):
            b = 176 + k * dx
            for sg in (1, -1):  # x = b + sg * (567 - y) * slope
                o.append(f"M{b + sg * (567 - y1) * sl:.1f} {y1}L{b + sg * (567 - y0) * sl:.1f} {y0}")
        return "".join(f'<path pathLength="1" style="--i:{i}" d="{d}"/>' for i, d in enumerate(o))
    vb = "-330 -400 1090 1270"
    diag = band("", head("", "Diagrid construction", "The diagrid is built with the same 65 degree geometry as the checkmark. It’s a framework that has infinite uses to create a design that is uniquely Verizon.")
        + f"""<div class="vg-grid is-2"><div class="vg-draw vg-pane"><svg viewBox="{vb}" role="img" aria-label="The checkmark on three horizontals, both strokes at 65 degrees">
    <path class="vg-fill" d="{NEW}"/><g class="vg-ink"><path pathLength="1" d="M-330 0H760"/><path pathLength="1" d="M-330 283.5H760"/><path pathLength="1" d="M-330 567H760"/><path pathLength="1" d="M-88 0L176 567"/><path pathLength="1" d="M440 0L176 567"/></g>
    <text x="-20" y="548">65°</text><text x="300" y="548">65°</text></svg></div>
  <div class="vg-draw vg-pane"><svg viewBox="{vb}" role="img" aria-label="The checkmark on the full diagrid"><path class="vg-fill" d="{NEW}"/><g class="vg-ink is-grid">{grid(-330, 760, -400, 870)}</g></svg></div></div>""")
    two = band("is-gray", head("", "Two ways to use the diagrid") + f"""<div class="vg-grid is-2 vg-ways">
  <div class="vg-card"><div class="vg-ph vg-even">{img("tray", "Red tray folded on the diagrid, holding a phone")}</div><h4><b>Invisible tool</b>The diagrid can be used as an invisible structural system to give physical objects and graphics a distinctive Verizon dimension. The diagrid can be reinterpreted with every project.</h4></div>
  <div class="vg-card"><div class="vg-ph vg-even"><canvas class="vg-net" aria-label="Network graphic, lines travelling along the diagrid" role="img"></canvas></div><h4><b>Network graphic</b>The diagrid can act as a graphic representation of the Verizon Network. Whether static or in motion, it’s our signal of the network in action.</h4></div></div>""")
    def slice_photo():
        """The slide's 800 x 684 field: the photo sits on the diagrid, so the slice falls on one of its lines."""
        sl, st, w, o = 91.5/2/98.25, 98.25, 91.5, []
        x0, x1, y0, y1 = -260, 1060, -460, 1140
        for k in range(-6, 11): o.append(f"M{x0} {142+k*st:g}H{x1}")
        for k in range(-14, 12):
            for sg in (1, -1):
                b = 677 + k*w; o.append(f"M{b+sg*(535-y1)*sl:.1f} {y1}L{b+sg*(535-y0)*sl:.1f} {y0}")
        grid_ = "".join(f'<path pathLength="1" style="--i:{i*.5:g}" d="{d}"/>' for i, d in enumerate(o))
        return (f'<div class="vg-sl-box vg-draw"><svg class="vg-sl-grid vg-ink is-grid" viewBox="0 0 800 684" aria-hidden="true">{grid_}</svg>'
                f'<button type="button" class="vg-slice" aria-label="Roll over to slice the corner">{img("helmet", "Woman in a red motorcycle helmet")}</button>'
                f'<svg class="vg-sl-line" viewBox="0 0 800 684" aria-hidden="true"><path pathLength="1" d="M{677-149*sl:.1f} 684L{677+420*sl:.1f} 115"/></svg></div>')

    def laptop():
        """verizon.com on a laptop: the machine is vector, the page is live type over the three portraits (1554 x 994)."""
        A = verizon_packs.adv
        u = lambda n: f"calc({n:g}*var(--u))"
        def t(x, base, size, s_, cls=""): return f'<span class="vg-pt {cls}" style="left:{u(x)};top:{u(base-size)};font-size:{u(size)}">{s_}</span>'
        fs = lambda w, s_: w / A(s_)
        nav, big = fs(71, "Support"), fs(204, "Unlimited")
        page = ('<div class="vg-bar-k"></div>' + f'<svg class="vg-pi" viewBox="0 0 1554 110" aria-hidden="true"><path transform="translate(49 35) scale(.0847)" d="{NEW}" fill="#e00"/>'
                '<g fill="none" stroke="#fff" stroke-width="1.7"><path d="M1386 54l7 8 7-8"/><circle cx="1438.5" cy="55.5" r="7.8"/><path d="M1444 61.5l7 7M1486 52h15.5v16.5h-15.5zM1490 52v-1.5a3.7 3.7 0 0 1 7.5 0V52"/></g></svg>'
                + t(652, 65, nav, "Shop", "is-w") + t(717, 65, nav, "Why Verizon", "is-w") + t(842, 65, nav, "Support", "is-w") + t(1314, 65, nav, "Sign in", "is-w")
                + t(93, 216, fs(492, "Unlimited plans for everyone."), "Unlimited plans for everyone.") + t(93, 963, fs(112, "See all plans"), "See all plans&nbsp; ›"))
        def card(i, x, name, alt, more=""):
            return (f'<button type="button" class="vg-plan{" is-on is-last" if more else ""}" style="left:{u(x)}" aria-label="{name}">{img(f"plan{i}", alt)}'
                    f'<span class="vg-pn" style="font-size:{u(big)}">{name.replace(" More ", " More<br>")}</span>{more}</button>')
        price = f'<span class="vg-pp" style="font-size:{u(fs(56, "45"))}"><sup>$</sup>45<small>/mo</small></span>'
        cards = (card(1, 93, "Do More Unlimited", "Man with glasses looking up, black and white") + card(2, 552, "Get More Unlimited", "Young man smiling at the sky, black and white")
                 + card(3, 1011, "Play More Unlimited", "Woman smiling with headphones on", price))
        hand = ('<svg class="vg-hand" viewBox="0 0 24 26" aria-hidden="true"><path d="M9 1.5c-.8 0-1.5.7-1.5 1.5v9.7l-1.4-1.8c-.6-.7-1.6-.9-2.3-.3-.7.5-.8 1.5-.3 2.2l4.3 6.4c.4.6.7 1.2.7 1.9V24h9.5v-2.7c0-.5.1-1 .4-1.5.7-1.4 1.1-2.9 1.1-4.4V10.9c0-.8-.6-1.4-1.4-1.4-.5 0-.9.2-1.2.6-.1-.7-.7-1.2-1.4-1.2-.6 0-1 .3-1.3.7-.2-.6-.7-1-1.4-1-.5 0-.9.2-1.2.5V3c0-.8-.7-1.5-1.5-1.5Z" fill="#fff" stroke="#000" stroke-width="1.3" stroke-linejoin="round"/></svg>')
        body = ('<svg class="vg-lap-body" viewBox="0 0 2124 1196" aria-hidden="true"><defs><linearGradient id="vl-b" x2="0" y2="1"><stop stop-color="#f4f5f5"/><stop offset=".45" stop-color="#e3e4e4"/><stop offset=".5" stop-color="#cfd0d0"/><stop offset="1" stop-color="#b9baba"/></linearGradient>'
                '<linearGradient id="vl-e"><stop stop-color="#8b8c8c"/><stop offset=".012" stop-color="#fff" stop-opacity="0"/><stop offset=".988" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#8b8c8c"/></linearGradient></defs>'
                '<path d="M221 1119V54Q221 8 267 8H1855Q1901 8 1901 54V1119Z" fill="#d4d6d6"/><path d="M224 1119V56Q224 11 269 11H1853Q1898 11 1898 56V1119Z"/>'
                '<path id="vl-f" d="M3 1118H2121V1138Q2090 1172 2010 1172H114Q34 1172 3 1138Z" fill="url(#vl-b)"/><path d="M3 1118H2121V1138Q2090 1172 2010 1172H114Q34 1172 3 1138Z" fill="url(#vl-e)"/>'
                '<path d="M845 1118H1284Q1282 1130 1268 1130H861Q847 1130 845 1118Z" fill="#c3c5c5"/></svg>')
        return f'<div class="vg-lap" role="group" aria-label="Unlimited plans on verizon.com, one card with a sliced corner">{body}<div class="vg-scr">{page}{cards}{hand}</div></div>'

    slic = band("", head("Sliced corners for digital", "Invisible tool", [
        "The diagrid can be used as an interactive element on image rollover. The bottom right corner can transform from a right angle to a sliced corner to indicate that an element has been activated. This gives typical rectangular shapes and boxes a subtle Verizon touch.",
        "This effect is not to be used on all rollover states. It is to be used expressively in select moments."])
        + f"""<div class="vg-slicer"><figure class="vg-card"><div class="vg-ph vg-sl-pane">{slice_photo()}</div><figcaption>Roll over the image. The slice is 1/4 of its height.</figcaption></figure>
    <figure class="vg-card vg-white"><div class="vg-ph vg-lap-pane">{laptop()}</div><figcaption>Example of proper usage on a high-level promotional element on a web page. Don’t use the sliced corners on boxes that are universally used throughout the site.</figcaption></figure></div>""")
    def pat(cls): return f'<svg class="vg-pat {cls}" viewBox="0 0 1980 990" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><g>{grid(0, 1980, 0, 990)}</g></svg>'
    netw = band("is-gray", head("A dynamic graphic, not a pattern", "Network graphic", "When we use the diagrid as a graphic we avoid using it in its base-form. Instead, we manipulate it to add meaning and to further reinforce that it represents the Verizon network.")
        + f"""<div class="vg-grid is-3"><figure class="vg-card vg-draw"><div class="vg-ph vg-even">{pat("is-inv")}</div><figcaption class="vg-flex"><i class="vg-x" aria-hidden="true"></i><span>Do not use the diagrid as a default black and white pattern.</span></figcaption></figure>
  <figure class="vg-card"><div class="vg-ph vg-even"><canvas class="vg-net" aria-hidden="true"></canvas></div><figcaption>Use the diagrid in more dynamic ways. This variation feels more active and resembles the Verizon network.</figcaption></figure>
  <figure class="vg-card vg-draw"><div class="vg-ph vg-even">{pat("is-tonal")}</div><figcaption>Applications like packaging can utilize the base diagrid, but the print must be subtle/tonal. The pattern can also be embossed/debossed to create an element of dimension.</figcaption></figure></div>""")
    def webpage():
        """The .com page (1543 x 935): live type and vector lines; a click on the button sends the diagrid through again."""
        P = lambda *v: "".join(f"--{n}:{x:g};" for n, x in zip("xywh", v)); I = lambda k, w, h, alt: f'<img src="{g}{k}.webp?v={ver}" width="{w}" height="{h}" alt="{alt}" loading="lazy" decoding="async">'
        sl = 132/283.5; ln = ["M0 830H1543"]+[f"M{b-830*s*sl:.1f} 0L{b+105*s*sl:.1f} 935" for b in (564, 1230) for s in (1, -1)]
        grid_ = "".join(f'<path pathLength="1" style="--i:{i*6}" d="{d}"/>' for i, d in enumerate(ln))
        return (f'<figure class="vg-card"><div class="vg-web vg-draw"><div><svg class="vg-web-grid vg-ink is-grid" viewBox="0 0 1543 935" preserveAspectRatio="none" aria-hidden="true">{grid_}</svg>'
                f'<i class="is-a" style="{P(650, 147, 463, 603)}">{I("dotcom-1", 1028, 1340, "Woman in green with headphones, laughing against the sky")}</i><i class="is-b" style="{P(1113, 393, 341, 446)}">{I("dotcom-2", 646, 845, "Man in glasses smiling on the phone")}</i>'
                f'<i class="is-ck" style="{P(21, 25, 39.3, 46)}">{ck("vg-r")}</i><svg class="is-menu" viewBox="0 0 36 28" aria-hidden="true"><path d="M0 1.500H36M0 14H36M0 26.500H36" fill="none" stroke="#000" stroke-width="2"/></svg>'
                '<div class="is-txt"><p class="is-t">Connecting<br>you with what<br>matters.</p><p>Now with the coverage of 5G Nationwide<br>and the unprecedented performance of<br>5G. ultrawide band</p><button type="button">Get started</button></div></div></div></figure>')
    com = band("is-gray is-next", head(".com", "Network graphic", "The diagrid can be used as an interactive element online. For example, upon clicking a button, a subtle diagrid can animate in the background to indicate an action has been made. In every case, the treatment should be active and animated, never static.")
        + webpage())

    # ---- colour
    def sw(cls, name, pms, cmyk, rgb, hx):
        rows = "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in (("PMS", pms), ("CMYK", cmyk), ("RGB", rgb), ("HEX", hx)) if b)
        return f'<div class="vg-sw {cls}"><p>{name}</p><dl>{rows}</dl></div>'
    pal = band("is-gray", head("Primary color palette", "Vivid red", [
        "Our primary color palette continues to be black, white, and (a new and improved) red.",
        "The former Verizon red was chosen to reproduce well in print. As a result, the digital conversion looked muddy and dull. We’ve taken a digital-first approach and enhanced the vibrancy of the red for on-screen applications and adjusted the print color values to match."])
        + '<div class="vg-sws">' + sw("is-k", "Black", "Black", "0 / 0 / 0 / 100", "0 / 0 / 0", "000000") + sw("is-w", "White", "", "0 / 0 / 0 / 0", "255 / 255 / 255", "FFFFFF")
        + sw("is-r", "Vivid red", "2035", "0 / 100 / 100 / 0", "238 / 0 / 0", "EE0000") + '</div>')
    def ratio(k, w, rr, t, p, use, a, b):
        return (f'<div class="vg-rat"><div class="vg-bar" role="img" aria-label="{k}% black, {w}% white, {rr}% red"><i style="--g:{k};background:#000"></i><i style="--g:{w};background:#fff"></i><i style="--g:{rr};background:#e00"></i></div>'
                f'<h4><b>{t}</b></h4><p data-split>{esc(p)}</p><p class="vg-use"><b>Where to use:</b> {esc(use)}</p>{a}{b}</div>')
    rat = band("", head("", "New color ratios with more red") + '<div class="vg-grid is-3">'
        + ratio(60, 20, 20, "Black dominant (Bold/Confident)", "Continuing the legacy of bold, powerful graphics but infusing more red for emphasis. This color ratio can feel sophisticated and tech-forward but can look dark and ominous in other instances. Always consider context.",
                "Some digital, advertising, swag", art(verizon_color.dark(g, ver)), art(f'<img src="{g}bottle.svg?v={ver}" width="1306" height="877" alt="Black Lead Forward bottle" loading="lazy" decoding="async">'))
        + ratio(20, 60, 20, "White dominant (Light/Open)", "Using white as the dominant color makes a design feel warm and inviting. Ample use of negative space is encouraged. To avoid a generic-looking design, use red to dramatize a layout or to call out information.",
                "Digital, in-store, packaging, comms", art(verizon_color.light(g, ver)), art(f'<img src="{g}beyond.svg?v={ver}" width="1306" height="877" alt="Framed Beyond award poster" loading="lazy" decoding="async">'))
        + ratio(20, 20, 60, "Red dominant (Vibrant/Celebratory)", "Red is no longer reserved for just the checkmark! For temporary and celebratory applications, a red dominant scheme is appropriate.",
                "Seasonal promotions, keynote presentations, animations", art(verizon_color.phones()), art(f'<img src="{g}love.svg?v={ver}" width="1306" height="877" alt="Store wall in red for Valentine’s Day" loading="lazy" decoding="async">')) + '</div>')
    spec = [("#e00", "2035", "0 / 100 / 100 / 0", "238 / 0 / 0"), ("#0f0", "375", "0 / 40 / 98 / 0", "0 / 255 / 0"), ("#00f", "Blue 072", "100 / 90 / 0 / 7", "0 / 0 / 255"),
            ("#ff0", "Yellow 012", "0 / 0 / 100 / 0", "255 / 255 / 0"), ("#0ff", "306", "76 / 0 / 0 / 0", "0 / 255 / 255"), ("#f0f", "807", "12 / 76 / 0 / 0", "255 / 0 / 255")]
    spc = band("is-black", head("", "Unlocking a spectrum of color", [
        "By using a Vivid red we are able to unlock a spectrum of colors previously unavailable to Verizon. The vivid red is part of a subset of primary colors that render the brightest on screen. These vibrant colors have a very technical, screen-based quality that implies motion and energy.",
        "The spectrum can appear as gradients of color or as standalone saturated colors, but must appear alongside the Vivid red."])
        + '<div class="vg-sws is-6">' + "".join(f'<div class="vg-sw" style="background:{h};color:{"#fff" if h == "#00f" else "#000"}"><dl><div><dt>PMS</dt><dd>{a}</dd></div><div><dt>CMYK</dt><dd>{b}</dd></div><div><dt>RGB</dt><dd>{d}</dd></div></dl></div>' for h, a, b, d in spec) + '</div>'
        + figs(2, fig("spec1", "5G with red, green and blue layers offset"), fig("spec2", "Presenter in front of gradient headlines"))
        + figs(3, *[fig(f"app{i}", a) for i, a in enumerate(["Ultra Wideband speed", "Ultra-low latency", "5G edge keynote", "Augmented Reality", "Immersive, on a phone", "Doubletake"], 1)]))

    return f"""<section class="sec vg" aria-label="Verizon design guidelines">
<h2 class="sec-h">Design guidelines</h2>
<div class="vg-site">
{hero}
{better}{clear}{grounds}{ways}{place}{apps}{impact}{master}{recap}
{thin}{styles}{typeapps}{vert}{custom}
{diag}{two}{slic}{netw}{com}
{pal}{rat}{spc}
</div>
<script src="{r}js/verizon-guide.js?v={ver}" defer></script>
</section>"""
