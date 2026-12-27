"""Compass print pieces on the Compass page: Polina's cards redrawn sharp, and new settings of the covers, ads and the Market Report.

Every word, number and photograph comes from the originals; nothing is added. The Market Report text and pictures come out of
its PDF, and its three charts are redrawn from heights measured on the plots (compass_print.json: quarters 2Q08 to 2Q17).
The year on year percentages printed inside the 2017 bars cannot be read at the size they were supplied, so they are left out.
Type: the faces the 2017 and 2018 Compass files were set in, each in its old role. Harmonia Sans for names, titles and details, Tiempos
Headline for the report and the ads. In the report the numbers and heads are Times Extra Bold and every picture is captioned like a
catalogue entry: heavy number, semibold name, plain facts. The wordmark comes from the style guide outlines.
(Compass Sans and Compass Serif survive only as partial subsets inside the style guide PDF, so they cannot set this copy.)

    python3 compass_print.py layout     writes _mockup/cprint; open it on the mockup server (needs the fonts and _incoming/compass-print/graded, see compass_photos.py)
    python3 compass_print.py outline    then this writes the sheets as vector
    import compass_print; compass_print.html("../", VER, figs)
"""
import html as _h, json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SRC, DST = os.path.join(HERE, "_incoming/compass-print"), os.path.join(HERE, "assets/compass/print")
esc = _h.escape
INK, PAPER = "#000", "#fff"  # black and white only, with a neutral gray for the chart bars and the ground
DATA = json.load(open(os.path.join(HERE, "compass_print.json")))
LOGO = json.load(open(os.path.join(HERE, "compass_outlines.json")))["pieces"]["logo"]

def logo(w, style=""):
    x0, y0, x1, y1 = LOGO["o"]
    return (f'<svg class="logo" viewBox="{x0} {y0} {x1-x0} {y1-y0}" style="width:{w}px;height:{w*(y1-y0)/(x1-x0):.2f}px;{style}">'
            f'<path d="{LOGO["d"]}" fill-rule="evenodd" fill="currentColor"/></svg>')
def seg(x, y, L, deg):
    a = math.radians(deg); c, s = math.cos(a) * L / 2, math.sin(a) * L / 2
    return f"M{x-c:.2f} {y+s:.2f}L{x+c:.2f} {y-s:.2f}"
def turn(t): return -14 + 84 * max(0, min(1, t)) ** 1.35  # the sweep of the 2018 field, level on the left, near upright on the right
def row(w, n, L, sw):
    d = "".join(seg(L / 2 + i * (w - L) / (n - 1), L / 2, L, turn(i / (n - 1))) for i in range(n))
    return f'<svg class="b" width="{w}" height="{L}" viewBox="0 0 {w} {L}"><path d="{d}" stroke="currentColor" stroke-width="{sw}"/></svg>'
pic = lambda f: f"file://{SRC}/graded/{f}.jpg"

# ---------- cards, covers, ads ----------
def sale(dark):  # Polina's 2018 card redrawn sharp: every needle as measured on it, the words on one line, the logo in the middle of the clearing
    d = "".join(seg(29.5 + 56.05 * c, 52.3 + 57.2 * r, 35, a) for c, r, a in DATA["needles"])
    return ("sale-" + ("black" if dark else "white"), 1184, 1582, dark, f"""<svg class="abs" style="left:0;top:0" width="1184" height="1582" viewBox="0 0 1184 1582"><path d="{d}" stroke="currentColor" stroke-width="4.4"/></svg>
<div class="abs" style="left:174px;top:52px;font-size:176px;line-height:1.1;white-space:nowrap" data-s>For Sale</div>
<div class="abs" style="left:408px;top:452px">{logo(480)}</div>""")
def needle(u, v):
    """The angle of the 2018 field at a point: u across, v down, both 0 to 1, read between the measured needles of its eleven full rows."""
    N = needle.t = getattr(needle, "t", None) or {(c, r): a for c, r, a in DATA["needles"]}
    x, y = u * 20, 16 + v * 10; c, r = min(19, int(x)), min(25, int(y)); p, q = x - c, y - r
    return (N[c, r] * (1 - p) + N[c + 1, r] * p) * (1 - q) + (N[c, r + 1] * (1 - p) + N[c + 1, r + 1] * p) * q
def word(text, font, size, track):
    """One word as an outline centred on 0,0, kerned from the font's own table; returns its path and its length."""
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen
    from fontTools.ttLib import TTFont
    ft = word.f.setdefault(font, TTFont(F + FONTS[font])); gs, cm, U = ft.getGlyphSet(), ft.getBestCmap(), ft["head"].unitsPerEm; g = [cm[ord(c)] for c in text]
    G = ft["GPOS"].table; look = [G.LookupList.Lookup[n] for n in sorted({n for r in G.FeatureList.FeatureRecord if r.FeatureTag == "kern" for n in r.Feature.LookupListIndex})]
    def kern(a, b):
        for L in look:
            for t in L.SubTable:
                t = getattr(t, "ExtSubTable", t)
                if t.LookupType != 2 or a not in t.Coverage.glyphs: continue
                if t.Format == 1:
                    v = [r.Value1 for r in t.PairSet[t.Coverage.glyphs.index(a)].PairValueRecord if r.SecondGlyph == b]
                    if v: return getattr(v[0], "XAdvance", 0) or 0
                else: return getattr(t.Class1Record[t.ClassDef1.classDefs.get(a, 0)].Class2Record[t.ClassDef2.classDefs.get(b, 0)].Value1, "XAdvance", 0) or 0
        return 0
    k, xs, x = size / U, [], 0
    for a, b in zip(g, g[1:] + [None]): xs.append(x); x += gs[a].width + ((kern(a, b) + track * U) if b else 0)
    p, mid = SVGPathPen(gs, lambda v: f"{v:.2f}".rstrip("0").rstrip(".")), ft["OS/2"].sxHeight * k / 2
    for a, q in zip(g, xs): gs[a].draw(TransformPen(p, (k, 0, 0, -k, (q - x / 2) * k, mid)))
    return p.getCommands(), x * k
word.f = {}
def field(key, text, font, L, track, x0, x1, y0, n, m, w, h):
    """The needle field with a word for every needle: n across, m down, each word L long, turned as the needle there is."""
    if not os.path.exists(F + FONTS[font]): return ""
    d, l = word(text, font, 100, track); k = L / l; s = (x1 - x0 - L) / (n - 1)
    u = "".join(f'<use href="#w-{key}" transform="translate({x0 + L / 2 + i * s:.2f} {y0 + j * s:.2f}) rotate({-needle(i / (n - 1), j / (m - 1)):.1f}) scale({k:.4f})"/>' for j in range(m) for i in range(n))
    return f'<svg class="abs" style="left:0;top:0" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><defs><path id="w-{key}" d="{d}" fill="currentColor"/></defs>{u}</svg>'
def needles(words, font, size, track, xs, y0, dy, a0, w, h):
    """A sentence read in steps down the sheet, each word one needle of the pattern, turning evenly from a0 until the last lies level."""
    if not os.path.exists(F + FONTS[font]): return ""
    u = "".join(f'<path transform="translate({xs[i % len(xs)]} {y0 + i * dy}) rotate({-a0 * (1 - i / (len(words) - 1)):.1f})" d="{word(t, font, size, track)[0]}" fill="currentColor"/>' for i, t in enumerate(words))
    return f'<svg class="abs" style="left:0;top:0" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{u}</svg>'
def sale_new(dark):  # the later variant, kept beside it until one is chosen
    return ("sale-new-" + ("black" if dark else "white"), 900, 1202, dark, f"""<div class="abs c" style="top:62px">{logo(168)}</div>
<div class="abs" style="left:48px;top:190px;font-size:440px;line-height:.92" data-s>For<br>Sale</div>
<div class="abs" style="left:62px;bottom:66px">{row(776, 23, 25, 2.5)}</div>""")
def at(x, base, size, text, f="s"):
    """A line of Harmonia Sans with its first baseline at a given height."""
    A, D = round((.973 if f == "s" else .965) * size), round(.257 * size)
    return f'<div class="abs" style="left:{x}px;top:{base - A}px;font-size:{size}px;line-height:{A + D}px;white-space:nowrap" data-{f}>{text}</div>'
def dots(x, y):  # the four corners of one cell of the needle field
    return '<svg class="abs" style="left:0;top:0" width="931" height="559" viewBox="0 0 931 559">' + "".join(f'<circle cx="{x + 5.5 + a}" cy="{y + 5.5 + b}" r="5.5" fill="currentColor"/>' for a in (0, 80) for b in (0, 80)) + "</svg>"
# Polina's 2018 cards redrawn sharp. The setting is theirs; every margin is now the same 45, and the spacing follows TRACK
def card_name():
    x0, y0, x1, y1 = LOGO["o"]; k = 228 / (x1 - x0); h = (y1 - y0) * k
    up = f'''<svg class="abs" style="left:0;top:0" width="931" height="559" viewBox="0 0 931 559"><g transform="translate({931 - 45 - h:.2f} {279.5 + 114}) rotate(-90) scale({k:.5f}) translate({-x0} {-y0})"><path d="{LOGO["d"]}" fill-rule="evenodd" fill="currentColor"/></g></svg>'''
    return ("card-name", 931, 559, False, dots(45, 45) + at(43.5, 368, 44, "Arline Tarte") + at(43.5, 465, 43, "arline.tarte@compass.com", "r") + at(43.5, 514, 43, "917.754.1161", "r") + up)
def card_news():
    return ("card-news", 931, 559, False, at(42.5, 104, 86, "Arline Tarte has joined") + at(42.5, 200, 86, "the Compass Family") + dots(45, 559 - 45 - 91))
def ad():
    return ("ad", 1000, 1400, False, f"""<div class="abs c" style="top:66px">{logo(190)}</div>
{needles(["America’s", "most", "innovative", "real", "estate", "company", "has", "arrived."], "L", 86, -.012, (300, 690), 346, 122, 70, 1000, 1400)}
<div class="abs c" style="bottom:64px;font-size:26px" data-r>compass.com</div>""")
def billboard():
    return ("billboard", 1000, 1000, True, f"""<div class="abs" style="left:58px;top:46px;font-size:62px;line-height:1.1">America’s most<br>innovative real estate<br>company has arrived.</div>
<div class="abs" style="right:60px;top:64px">{logo(170)}</div>
<div class="abs" style="right:60px;top:207px;font-size:22px;line-height:28px" data-r>compass.com</div>
{field("billboard", "arrived.", "L", 90, .004, 60, 940, 400, 9, 6, 1000, 1000)}""")
def brochure():
    return ("brochure", 850, 1100, False, f"""<div class="abs c" style="top:42px">{logo(134)}</div>
<img class="abs" src="{pic('brochure')}" style="left:76px;top:96px;width:698px;height:781px;object-fit:cover">
<div class="abs c" style="top:899px;font-size:55px;line-height:1.1" data-s>Compass and you</div>
<div class="abs c" style="bottom:42px;font-size:17px" data-r>compass.com</div>""")
def erez():
    return ("erez", 1100, 850, False, f"""<img class="abs" src="{pic('erez')}" style="left:48px;top:48px;width:552px;height:754px;object-fit:cover">
<div class="abs c" style="left:600px;top:48px;right:0">{logo(134)}</div>
<div class="abs c" style="left:600px;right:0;top:352px;font-size:68px;line-height:1.06" data-s>Hey,<br>it’s Erez</div>
<div class="abs c" style="left:600px;right:0;bottom:46px;font-size:18px" data-r>Your Chelsea Real Estate Expert</div>""")

# ---------- the Market Report ----------
def report_cover():
    return ("report-cover", 612, 792, False, f"""<div class="abs" style="left:33px;top:30px;font-size:130px;line-height:.92">Brooklyn<br>Market<br>Report</div>
<div class="abs tw" style="left:40px;bottom:40px;font-size:11px;line-height:1.35">Q4 2017</div>
<div class="abs" style="left:40px;bottom:62px;width:170px;font-size:10px;line-height:1.3" data-r>Presented by<br>The Barak | Blackburn Team</div>
<div class="abs" style="left:40px;top:426px">{logo(82)}</div>
<img class="abs" src="{pic('431')}" style="right:40px;bottom:40px;width:254px;height:326px;object-fit:cover">""")
def col(x, head, body, foot="", w=172): return f'<div class="col" style="left:{x}px;width:{w}px"><h4>{head}</h4><div class="tx">{body}</div><div class="ft">{foot}</div></div>'
# Two columns a page, as in a catalogue of works: a small picture set in from the column, under it a heavy number, the name, the plain facts, then the text
X, CW = (36, 216, 396), 236
LX, RX = (36, 288), (88, 340)
def cap(x, y, no, name, facts, body="", small="", w=CW, big=False):
    return (f'<div class="abs cap" style="left:{x}px;top:{y}px;width:{w}px"><b class="{"no ol" if big else "no"}">{no}</b><b>{name}</b>' + "".join(f"<p>{t}</p>" for t in facts)
            + (f'<div class="tx in">{body}</div>' if body else "") + (f'<p class="sm">{small}</p>' if small else "") + "</div>")
def shot(f, x, y, w, h): return f'<img class="abs" src="{pic(f)}" style="left:{x}px;top:{y}px;width:{w}px;height:{h:.2f}px;object-fit:cover">'
def rule(x, y): return f'<i class="abs" style="left:{x}px;top:{y}px;width:{CW + 252 + 28}px;height:.5px;background:{INK}"></i>'
def page(n, run, inner): return f'<div class="pg {"rt" if n % 2 else "lt"}">{inner}<div class="fo"><span>{n}</span><span>{run}</span></div></div>'
def spread(name, a, b): return (name, 1224, 792, False, f'<div class="sp">{a}{b}</div>')
P = lambda *t: "".join(f"<p>{x}</p>" for x in t)

LEGAL = ("Compass is a licensed real estate broker and abides by Equal Housing Opportunity laws. All material presented herein is intended for informational purposes only. "
         "Information is compiled from sources deemed reliable but is subject to errors, omissions, changes in price, condition, sale, or withdraw without notice. No statement is made as to accuracy of any description. "
         "All measurements and square footages are approximate. Exact dimensions can be obtained by retaining the services of an architect or engineer. This is not intended to solicit property already listed.")
def letter():
    lic = "Licensed Associate Real Estate Broker"
    a = ('<div class="say">' + col(LX[0], "Dear property owner,", P("We know you receive countless pieces of promotional mail from brokers in the area, but we hope this report will be an informative and refreshing change to the typical flyer. As local property owners ourselves, we know how valuable real, comprehensive sales data is to evaluating the true potential of your property.",
             "The Barak | Blackburn Team at Compass specializes in facilitating the seamless transactions from beginning to end. We assist our clients in locating 1031 exchange properties, as well as introduce them to attorneys and tax specialists who can help maximize savings, and therefore profits."), w=CW)
         + col(LX[1], "&nbsp;", P("We are handling over 60 sales a year in Williamsburg | Greenpoint alone, and have been living and selling real estate in the neighborhood for more than 10 years. Our team has been ranked the #1 sales team in Williamsburg for 10 years in a row — helping our clients stay ahead of the curve and profit in any market.",
             "Give us a call anytime to find out your property’s true potential in today’s exciting market.") + '<p class="l">Sincerely,<br>Christine Blackburn and Lior Barak</p>', w=CW) + "</div>"
         + rule(22, 262) + shot("441", 36, 290, 488, 300)
         + cap(LX[0], 602, "", "Lior Barak", [lic, "lbarak@compass.com", "917.549.3530"]) + cap(LX[1], 602, "", "Christine Blackburn", [lic, "cblackburn@compass.com", "917.392.4200"])
         + cap(LX[0], 666, "", "Compass", ["90 Fifth Avenue, 3rd Floor", "New York, NY 10011", "212 913 9058", "compass.com"]) + f'<div class="abs tx sm" style="left:{LX[1]}px;top:668px;width:{CW}px">{P(LEGAL)}</div>')
    b = (shot("435", RX[0] + 46, 36, 164, 117) + cap(RX[0], 158, "Eating", "General Debs", ["24 Irving Avenue, Brooklyn, NY 11237"], P("The Michelin-starred chef behind Bushwick Italian restaurant Faro is opening a wildly different restaurant for his next project — a casual Sichuan Chinese restaurant called General Debs.",
             "The focus will be on boiled noodles like zhajiangmian, a thick noodle accompanied by a soybean paste-based sauce and ground pork, and dan dan mian, a noodle that comes with chili oil."), "Bushwick, Sichuan, Noodles, Chili oil")
         + shot("439", RX[1] + 46, 36, 164, 117) + cap(RX[1], 158, "Drinking", "Fresh Kills", ["161 Grand Street, Brooklyn, NY"], P("There are plenty of bars to nerd out over cocktail history in New York, but none make studying quite as sexy as Fresh Kills, by mixologist and Sasha Petraske acolyte Richard Boccato, who also owns Long Island City’s Dutch Kills."), "Bars, Cocktail history, Mixologist")
         + rule(74, 398) + cap(RX[0], 412, "Do-ing", "House of Yes", ["2 Wyckoff Ave, Brooklyn, NY 11237"], P("House of Yes is a creative collective and nightlife performance space located in Bushwick, Brooklyn, that fuses dance culture, theatre, music, food, technology and community. Now in its third incarnation, the current space is open to the public during events and shows and focuses on programming that offers audience interaction and innovation in circus entertainment."), "Dance, Theatre, Music, Food, Community")
         + shot("437", RX[1], 418, CW, 300))
    return spread("report-letter", page(2, "Brooklyn Market Report", a), page(3, "What we are", b))

def market(name, vals):
    rows = "".join(f'<div class="mr"><span>{l}</span><i style="width:{v/3000*108:.1f}px"></i></div>' for l, v in zip(("Overall", "Condo", "Co-op", "Single family"), vals))
    return f'<div class="mk"><h5>{name}</h5>{rows}</div>'
SCALE = '<div class="mr ax"><span></span><b><u>$0</u><u style="left:36px">$1M</u><u style="left:72px">$2M</u><u style="left:108px">$3M</u></b></div>'
def strip(d, k, name, top, last):
    W, H = 204, 166; st = W / 37; s = ""
    for i, v in enumerate(d["n_" + k]): s += f"M{st*(i+.5):.2f} {H}V{H-v/top*H:.2f}"
    ln = "".join(f'{"L" if i else "M"}{st*(i+.5):.2f} {H-v/2100*H:.2f}' for i, v in enumerate(d["p_" + k]))
    ax = "".join(f'<text x="{W+5}" y="{H*(1-t)+(7 if t == 1 else 3 if t else 0):.1f}">{a}</text>' for t, a in ((1, f"{top:,}"), (.5, f"{top//2:,}"), (0, "0")))
    ay = "".join(f'<text x="-5" text-anchor="end" y="{H*(1-t)+(7 if t == 1 else 3 if t else 0):.1f}">{a}</text>' for t, a in ((1, "$2.1M"), (.5, "$1.05M"), (0, "$0")))
    q = f'<text x="{st*.5}" y="{H+11}" text-anchor="middle">2Q08</text><text x="{st*18.5}" y="{H+11}" text-anchor="middle">4Q12</text><text x="{st*36.5}" y="{H+11}" text-anchor="middle">2Q17</text>' if last else ""
    return (f'<div class="sr"><h5>{name}</h5><svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" overflow="visible">'
            f'<path d="M0 {H}H{W}" stroke="{INK}" stroke-width=".5"/><path d="{s}" stroke="#a6a6a6" stroke-width="2.1"/><path d="{ln}" fill="none" stroke="{INK}" stroke-width="1" stroke-linejoin="round"/>{ax}{ay}{q}</svg></div>')
def strips(x, head, d, top, bar, line):
    key = f'<p class="key"><i class="k1"></i>{bar}<i class="k2"></i>{line}</p>'
    return f'<div class="sc" style="left:{x}px"><h4>{head}</h4>{key}' + "".join(strip(d, k, n, top, k == "sf") for k, n in (("condo", "Condo"), ("coop", "Co-op"), ("sf", "Single family"))) + "</div>"
def figures():
    M = DATA["markets"]; N = ["Brooklyn", "North Brooklyn", "Northwest Brooklyn", "Central Brooklyn", "South Brooklyn", "East Brooklyn"]
    mk = lambda i: market(N[i], M[i]) + market(N[i + 3], M[i + 3]) + SCALE
    a = (col(X[0], "Q2 2017 Highlights", P("The continued surge of new development sales in the second quarter led to a 12% year-over-year increase in the number of contracts signed, and 20% year-over-year increase in the number of closings. High profile buildings such as 550 Vanderbilt, The Boerum, and 51 Jay Street pushed the overall median closing price to a new high. Brooklyn’s months of supply decreased slightly to 5.1 months compared to 2Q16. Available listings generally stayed on the market longer as the overall median days on market increased to 56 days from 41 days in the second quarter of 2016."), mk(0))
         + col(X[1], "Closings", P("Overall median closing price in Brooklyn increased 11% year-over-year to a record-high $930K, led by increases in all three property types. The 1,491 closings in the second quarter represented a 20% year-over-year increase, registered as the second-highest number on record. 4+ bedroom condo closing activity was strong this quarter, as the number of closings increased 800% year-over-year and the median closing price increased 40% year-over-year, mainly driven by new developments at The Boerum and The Pierhouse."), mk(1))
         + col(X[2], "Contracts signed", P("Overall number of contracts increased 12% year-over-year to 1,302 units, representing the highest number of contracts on record as both condos and single family homes reached all-time highs. Median last asking price of contracts signed increased slightly by 3% year-over-year to $925K. Lower asking prices spurred activity in North Brooklyn, as a 14% decrease in median price of contracts signed led to a 39% year-over-year increase in the number of contracts signed.",
               "Please note that median prices of contracts signed represent last asking prices and do not take into consideration new development properties which decline to report sales."), mk(2))
         + '<div class="abs mc">Median closing price by Major Market</div>')
    b = strips(40, "Closings", DATA["closings"], 2100, "# of closings", "Median closed price") + strips(316, "Contracts signed", DATA["contracts"], 700, "# of contracts", "Median contract price")
    return spread("report-market", page(4, "Market Report", a), page(5, "Market Report", b))

NOW = [("5", "113 N 9th Street, Unit 2", "Off Market Deal, in contract", "4BR | 3.5BA | $5,500,000"), ("7@", "52 South 6th Street", "Enchanting, historic 4 Family Home", "5BR | 4BA | $2,995,000"), ("11", "338 Berry #PH", "42 Ft. Livingroom with Walls of Windows", "4BR | 3.5BA | $4,300,000"),
       ("7", "89 Montrose PH", "Two Private Terraces", "2BR | 2BA | $1,250,000"), ("12", "114 S 2nd Street", "Penthouse and Townhouse Homes", "Starting at 3M"), ("14", "415 Leonard Unit 1E", "Duplex Garden Home", "2BR | 2BA | $999,000"),
       ("35", "89 Montrose Unit 2F", "Modern Condo in East Williamsburg", "1BR | 1BA | 625K"), ("9", "199 State Street Unit 1C", "Garden Duplex in DT BK", "2BR | 2.5BA | $1,895,000"), ("22", "338 Berry Unit 6C", "Open Air Loft in South Williamsburg", "2BR | 2BA | $1,600,000")]
NOW[1] = ("37",) + NOW[1][1:]
SOLD = [("26", "338 Berry Skyhouse North", "Highest PPSQ FT in South Williamsburg", "3BR | 3.5 | $3.25M"), ("39", "110 N 9th Street", "Single Family Townhouse in Williamsburg", "3BR | 2BA | $2,050,000"), ("16", "58 Powers Street", "Fully-Equipped Modern Townhome", "3BR | 2.5BA | $1,900,000"),
        ("31", "101 N 5th Street Unit 2F 5B", "PH with Private Outdoor Space in Williamsburg", "2BD | 2BA | $1,650,000"), ("41", "186 India St. Unit 8", "Exquisite PH Duplex in Greenpoint", "2BD | 3BA | $1,420,000"), ("18", "55 Berry Unit 5B", "Took over from another broker", "2BR | 2BA | $1,165,000"),
        ("33", "338 Berry Unit 2F", "Represented Buyer and Seller", "Studio | 1BR | $650,000"), ("43", "135 Concelyea Unit 3A", "Contract Sign within 15 days of listing", "2BR | 2BA | $1,350,000"), ("20", "70 Washington Unit 10H", "Negotiated for seller", "2BR | 2BA | $1,705,000")]
# nine to a spread: six and two small pictures on the grid, and one large plate under a rule, its number in outline
def catalogue(name, head, items, first, flip):
    no = lambda i: f"{first + i:03d}"; facts = lambda i: [items[i][2], items[i][3]]
    def small(i, x, y): return shot(items[i][0], x + 46, y, 164, 110.6) + cap(x, y + 115, no(i), items[i][1], facts(i))
    def grid(k, xs): return "".join(small(k + j, xs[j % 2], 36 + j // 2 * 234) for j in range(6))
    def plate(k, xs):
        return (small(k, xs[0], 36) + small(k + 1, xs[1], 36) + rule(xs[0] - 14, 262) + cap(xs[0], 276, no(k + 2), items[k + 2][1], facts(k + 2), w=488, big=True)
                + shot(items[k + 2][0], xs[0] + 46, 352, 442, 442 / 1.483))
    n = 8 if flip else 6
    return spread(name, page(n, head, plate(0, LX) if flip else grid(0, LX)), page(n + 1, head, grid(3, RX) if flip else plate(6, RX)))
def listings(): return catalogue("report-listings", "Current listings", NOW, 1, 0)
def sold(): return catalogue("report-sold", "Recently sold", SOLD, 10, 1)

# ---------- Compass DC, By the Numbers ----------
# The magazine page redrawn flat from its photograph (assets/compass/guide/numbers-2000.webp). A bar is a row of needles that can be counted: one
# needle is one unit, a part of a unit is a shorter needle, and a fall leans the other way. The third chart's title is outside
# the photograph, so it carries the dates its footnote gives. Footnote words that cannot be read in the photograph are left out.
SHARE = [("Compass", 12.2), ("L&F", 12), ("TTR", 11.7), ("WFP", 11), ("Keller Williams", 6.5), ("Coldwell Banker", 5.5)]
DAYS = [("Compass", 22), ("L&F", 47), ("Coldwell Banker", 50), ("WFP", 56), ("TTR", 57)]
GROWTH = [("Compass", 41.8), ("WFP", 17.8), ("Redfin", 15.3), ("TTR", 13), ("Keller Williams", -3.7), ("Coldwell Banker", -5), ("L&F", -5.1)]
def tally(x, y, w, head, rows, unit, lo, hi, ticks, suf, dy=33):
    """A chart: names at the left, needles from zero, the value where they stop, the scale of the original underneath."""
    N, H = 104, 17; k = (w - N - 62) / (hi - lo); x0 = N - lo * k; o = f'<div class="abs hd" style="left:{x}px;top:{y - 19 * head.count("<br>")}px">{head}</div>'; d = {0: "", 1: ""}; top = y + 46
    for i, (name, v) in enumerate(rows):
        b, me, sg = i * dy + H, name == "Compass", 1 if v >= 0 else -1; n = abs(v) / unit; full = int(n + 1e-6)
        for j in range(full + (n - full > 1e-6)):
            f = min(1, n - j); px = x0 + sg * (j + .5) * unit * k
            d[me] += f"M{px - sg * 4 :.2f} {b}L{px - sg * 4 + sg * 8 * f:.2f} {b - H * f:.2f}"
        val = f"{v:g}{suf}".replace("-", "–"); vx = x + (x0 + max(v, 0) * k + 9)
        c = " me" if me else ""
        o += f'<div class="abs nl{c}" style="left:{x}px;top:{top + b - 15}px">{esc(name)}</div><div class="abs nv{c}" style="left:{vx:.1f}px;top:{top + b - (25 if me else 15)}px">{val}</div>'
    h = len(rows) * dy + 4
    ax = f"M{x0 + lo * k:.2f} {h}H{x0 + hi * k:.2f}" + "".join(f"M{x0 + t * k:.2f} {h}v4" for t in ticks)
    o += "".join(f'<div class="abs nt" style="left:{x + x0 + t * k - 20:.1f}px;top:{top + h + 6}px">{t}{suf}</div>' for t in ticks)
    return o + (f'<svg class="abs" style="left:{x}px;top:{top}px" width="{w}" height="{h + 6}" viewBox="0 0 {w} {h + 6}"><path d="{d[0]}" stroke="currentColor" stroke-width=".8"/>'
                f'<path d="{d[1]}" stroke="currentColor" stroke-width="2.7"/><path d="{ax}" stroke="currentColor" stroke-width=".5"/></svg>')
def numbers():
    return ("by-the-numbers", 1224, 792, True, f"""<div class="abs" style="left:36px;top:34px;font-size:34px;line-height:1.1">Compass DC</div>
<div class="abs" style="left:34px;top:70px;font-size:76px;line-height:1.05;white-space:nowrap" data-s>By the Numbers</div>
<div class="abs" style="left:36px;top:184px;font-size:17px;line-height:22px" data-s>Compass agents expertly navigate the city’s luxury landscape,<br>selling more real estate in less time than any other local brokerage.</div>
{tally(36, 434, 540, "Washington, DC Market Share By Volume*", SHARE, .2, 0, 15, (0, 3, 6, 9, 12, 15), "%")}
{tally(648, 40, 540, "1/1/17—9/30/17 vs. 1/1/16—9/30/16**", GROWTH, 1, -10, 50, (0, 10, 20, 30, 40, 50), "%")}
{tally(648, 434, 540, "Days on Market for Homes Priced<br>$1.5 Million and Above***", DAYS, 1, 0, 60, (0, 10, 20, 30, 40, 50, 60), "")}
<div class="abs nf" style="left:36px;top:736px;width:540px">*For the duration of Q3 2017 **1/1/17—9/30/17 vs. 1/1/16—9/30/16 ***Between 1/1 and 9/30 2017</div>
<div class="abs nf" style="left:648px;top:736px;width:540px">Compass is a licensed real estate brokerage that abides by Equal Housing Opportunity laws. All material presented herein is intended for informational purposes only. All measurements and square footages are approximate. This is not intended to solicit property already listed.</div>""")

F = "/Library/Fonts/"
FONTS = {"L": "TiemposHeadline-Regular.otf", "S": "HarmoniaSansPro-SemiBd.ttf", "R": "HarmoniaSansPro-Regular.ttf", "B": "TiemposHeadline-Semibold.otf", "X": "TimesLTStd-ExtraBold.otf", "O": "TimesLTStd-ExtraBold.otf"}
def face(k): return next(d + FONTS[k] for d in (F, os.path.expanduser("~/Library/Fonts/")) if os.path.exists(d + FONTS[k]))
CSS = "".join(f'@font-face{{font-family:{k};src:url("file://{face(k)}")}}' for k in FONTS) + f"""[data-s]{{font-family:S}}[data-r]{{font-family:R}}
*{{box-sizing:border-box;margin:0;padding:0}}html,body{{background:#fff}}body{{position:relative;overflow:hidden;font-family:L;color:{INK};font-kerning:normal;font-variant-ligatures:none}}
body.pc{{background:{PAPER}}}body.dk{{background:{INK};color:{PAPER}}}
.abs{{position:absolute}}.c{{left:0;right:0;text-align:center}}.c .logo{{display:inline-block;vertical-align:top}}.b{{display:block}}.tw,h5,.say{{font-family:B;font-weight:400}}h4{{font-family:X;font-weight:400}}.logo{{display:block}}
.sp{{position:absolute;left:0;top:0;width:1224px;height:792px;background:{PAPER};display:flex}}.pg{{position:relative;width:612px;height:792px}}
.fo{{position:absolute;bottom:26px;display:flex;gap:14px;font-size:9.5px;line-height:11.4px}}.lt .fo{{left:36px}}.fo span+span{{font-family:B}}.rt .fo{{right:36px;flex-direction:row-reverse}}
.col{{position:absolute;top:32px;bottom:52px;display:flex;flex-direction:column}}h4{{font-size:17px;line-height:19px;margin-bottom:3px;white-space:nowrap}}
.tx{{font-size:9.5px;line-height:11.4px;text-align:left}}.tx p+p,.in p{{text-indent:14px}}.tx p.l{{margin-top:11.4px;text-indent:0}}.ft{{margin-top:auto;font-size:8.4px;line-height:10.9px}}h5{{font-size:9.5px;line-height:11.6px}}
.cap{{font-size:9.5px;line-height:11.4px}}.cap b{{display:block;font-family:B;font-weight:400}}.cap b.no{{font-family:X;font-size:17px;line-height:19px}}.cap b.ol{{font-family:O;font-size:24px;line-height:27px}}.cap b.no:empty{{display:none}}.cap .sm,.tx.sm{{font-size:6.6px;line-height:8.4px}}.cap .sm{{margin-top:3px}}
.mk{{margin-bottom:11px}}.mr{{display:flex;align-items:center;height:10.9px;white-space:nowrap}}.mr span{{width:62px}}.mr i{{height:3px;background:#a6a6a6}}
.ax b{{position:relative;width:108px;height:4px;border-top:.5px solid {INK};font-weight:400}}.ax{{height:25px;align-items:flex-start;margin-top:-3px}}.ax u{{position:absolute;top:3px;transform:translateX(-50%);text-decoration:none;font-size:6.8px;line-height:9px}}
.mc{{left:36px;bottom:50px;font-size:8px}}
.sc{{position:absolute;top:32px;width:256px}}.sc h4{{margin-bottom:6px}}.key{{font-size:8px;margin-bottom:12px}}.key i{{display:inline-block;margin:0 4px 0 12px}}.key .k1{{margin-left:0}}.k1{{width:2.1px;height:8px;background:#a6a6a6;vertical-align:-1px}}.k2{{width:12px;height:1px;background:{INK};vertical-align:2.5px}}
.sr{{margin-bottom:27px}}.sr h5{{margin-bottom:5px}}.sr svg{{display:block;margin-left:27px}}.hd{{font-family:S;font-size:15px;line-height:19px;white-space:nowrap}}.nl,.nv,.nt,.nf{{font-family:R;white-space:nowrap}}.nl,.nv{{font-size:11.5px;line-height:18px}}.nl.me{{font-family:S}}.nv.me{{font-family:S;font-size:30px;line-height:32px}}
.nt{{width:40px;text-align:center;font-size:8.6px;line-height:11px}}.nf{{font-size:7.2px;line-height:9.6px;white-space:normal}}
.sr text{{font-family:L;font-size:6.8px;fill:{INK}}}
"""
def sheets(): return [sale(1), sale(0), sale_new(1), sale_new(0), card_name(), card_news(), ad(), billboard(), brochure(), erez(), report_cover(), letter(), figures(), listings(), sold(), numbers()]

# ---------- layout to outlines ----------
# The sheets are laid out by a browser and saved as vector: every letter becomes an outline from the font file, as in the style
# guide section, so no font is served and the pieces stay sharp at any size. layout() writes a page for the mockup server
# (_mockup/serve.py), which posts back where each letter fell; outline() turns that into assets/compass/print/*.svg.
MOCK = os.path.join(HERE, "_mockup")
# Letter and word spacing: the smaller the type the more air between letters, the larger the
# tighter; capitals always opened; word gaps kept small; narrow columns ragged, since justifying them tears holes. The amounts are ours,
# set by eye from the printed size in points (PT is points per layout pixel on each sheet).
PT = {"card-name": .271, "card-news": .271, "billboard": 2.88, "sale-black": .52, "sale-white": .52, "sale-new-black": .68, "sale-new-white": .68, "ad": .72, "brochure": .72, "erez": .72}
TRACK = """for(const b of document.querySelectorAll('.sheet')){const w=document.createTreeWalker(b,NodeFilter.SHOW_TEXT),E=new Set();let n;while(n=w.nextNode())if(n.data.trim())E.add(n.parentElement);
for(const e of E){const c=getComputedStyle(e),f=c.fontFamily[0],p=parseFloat(c.fontSize)*b.dataset.pt,t=e.textContent;let k,w;
{k=p<14?.026*Math.min(1,Math.log2(14/p)):-.011*Math.log2(p/14);k=Math.max(k,-.028);if('LB'.includes(f)&&p<14)k+=.008;w=p<14?-.02:-.01;}
e.style.letterSpacing=k.toFixed(4)+'em';e.style.wordSpacing=w+'em';}}"""
# Justified columns, set as a compositor would: every way of breaking the paragraph is weighed at once, words divide at dictionary
# points, and what is left over on a line is shared between word gaps and, by a hair, the letters, so no line tears open.
JUST = "const HY=" + json.dumps(DATA["hyphens"]) + r""";
for(const p of document.querySelectorAll('.tx p:not(.l)')){const c=getComputedStyle(p),fs=parseFloat(c.fontSize),W=p.clientWidth,ls=parseFloat(c.letterSpacing),ws=parseFloat(c.wordSpacing),ind=parseFloat(c.textIndent)||0;
const x=document.createElement('canvas').getContext('2d');x.font=c.fontSize+' '+c.fontFamily;x.fontKerning='normal';const M=t=>x.measureText(t).width+t.length*ls+(t.split(' ').length-1)*ws;
const t=p.textContent.replace(/[ \n]+/g,' ').replace(/ \| /g,'\u00a0| ').trim(),B=[[0,0]];
for(const m of t.matchAll(/ |[a-z]-(?=[a-z])|[a-z]{5,}/g)){if(m[0]==' ')B.push([m.index,1]);else if(m[0][1]=='-')B.push([m.index+2,2]);else for(const h of HY[m[0]]||[])if(m[0].length-h>2)B.push([m.index+h,3]);}
B.push([t.length,4]);B.sort((a,b)=>a[0]-b[0]);const best=[{k:0,from:-1}];
for(let j=1;j<B.length;j++){best[j]={k:1e18};for(let i=j-1;i>=0;i--){if(best[i].k>=1e18)continue;
const s=t.slice(B[i][0]+(B[i][1]==1?1:0),B[j][0])+(B[j][1]==3?'-':''),w=M(s)-ls+(i?0:ind),sl=W-w,n=s.split(' ').length-1,g=s.length-1;if(w>W*1.06)break;
let r=sl>=0?sl/(n*fs*.11+g*fs*.010+.01):sl/(n*fs*.045+g*fs*.006+.01);const end=B[j][1]==4;if(end&&sl>=0)r=0;if(r<-1)continue;
let k=(1+100*Math.abs(r)**3)**2+(B[j][1]==3?2500:0)+(B[j][1]==3&&B[i][1]==3?6000:0)+(end&&s.length<8?1e7:end&&s.length<12?90000:0);
if(best[i].k+k<best[j].k)best[j]={k:best[i].k+k,from:i,s,sl,n,g,r,end};}}
const L=[];for(let j=B.length-1;j>0;j=best[j].from)L.unshift(best[j]);p.textContent='';p.style.textIndent=0;
L.forEach((l,i)=>{const e=document.createElement('span');e.textContent=l.s;const v=l.end&&l.sl>=0?0:Math.max(-1,Math.min(1.6,l.r))*fs*(l.r>=0?.010:.006),q=l.end&&l.sl>=0?0:(l.sl-v*l.g)/(l.n||1);
e.style.cssText=`display:block;white-space:nowrap;letter-spacing:${ls+v}px;word-spacing:${ws+q}px;text-indent:${i?0:ind}px`;p.append(e);(window.R=window.R||[]).push(+l.r.toFixed(2));});}"""
GRAB = """(async()=>{const out={};await Promise.all([...document.fonts].map(f=>f.load()));JUSTIFY();
for(const b of document.querySelectorAll('.sheet')){const o=b.getBoundingClientRect(),g=[],im=[],r=[],sv=[];
const w=document.createTreeWalker(b,NodeFilter.SHOW_TEXT);let n;const ra=document.createRange();
while(n=w.nextNode()){const e=n.parentElement;if(e.closest('svg'))continue;const c=getComputedStyle(e),t=n.data;let py=null;
const f=[c.fontFamily[0],parseFloat(c.fontSize)];let prev=null;
for(let i=0;i<t.length;i++){ra.setStart(n,i);ra.setEnd(n,i+1);const qs=ra.getClientRects(),z=qs[qs.length-1],q=!z?null:z.top>qs[0].top+3?z:qs[0];/* an automatic hyphen adds a box of its own to the letters around it */if(!q||!q.width)continue;
if(prev&&q.top>prev.q.top+3&&/[a-zé]/i.test(prev.ch)&&/[a-zé]/i.test(t[i])&&prev.i==i-1)g.push(['-',prev.q.right-o.left,prev.q.top-o.top,...f]);
if(t[i].trim())g.push([t[i],q.left-o.left,q.top-o.top,...f]);prev={q,ch:t[i],i};}}
b.querySelectorAll('svg').forEach(s=>{const q=s.getBoundingClientRect(),x=q.left-o.left,y=q.top-o.top;s.querySelectorAll('text').forEach(t=>{for(let i=0;i<t.textContent.length;i++){const p=t.getStartPositionOfChar(i);g.push([t.textContent[i],x+p.x,y+p.y,'L',parseFloat(getComputedStyle(t).fontSize),1]);}});
const k=s.cloneNode(true);k.querySelectorAll('text').forEach(t=>t.remove());sv.push([x,y,q.width,q.height,s.getAttribute('viewBox'),k.innerHTML]);});
b.querySelectorAll('img').forEach(i=>{const q=i.getBoundingClientRect();im.push([i.src.split('/').pop(),q.left-o.left,q.top-o.top,q.width,q.height]);});
b.querySelectorAll('i,.ax b').forEach(i=>{const q=i.getBoundingClientRect(),c=getComputedStyle(i);r.push(i.tagName=='B'?[q.left-o.left,q.top-o.top,q.width,.5,c.borderTopColor]:[q.left-o.left,q.top-o.top,q.width,q.height,c.backgroundColor]);});
out[b.id]={g,im,r,sv};}
document.title=await(await fetch('/x?name=cprint-layout',{method:'POST',body:JSON.stringify(out)})).text();})()"""

def layout():
    import shutil
    d = os.path.join(MOCK, "cprint"); shutil.rmtree(d, ignore_errors=True); shutil.copytree(f"{SRC}/graded", f"{d}/graded")
    css = CSS.replace("overflow:hidden;", "")
    for k in FONTS: shutil.copy(face(k), d); css = css.replace("file://" + face(k), FONTS[k])
    css = css.replace("html,body{background:#fff}", "").replace("body.", ".sheet.").replace("}body{", "}.sheet{")
    body = ""
    for name, w, h, dark, inner in sheets():
        body += f'<div class="sheet {kind(name, dark)}" id="{name}" data-pt="{PT.get(name, 1)}" style="width:{w}px;height:{h}px;margin:0 0 40px">{inner.replace(f"file://{SRC}/", "")}</div>'
    open(f"{d}/index.html", "w").write(f'<!doctype html><html lang="en"><meta charset="utf-8"><style>{css}</style><body>{body}<script>{TRACK}function JUSTIFY(){{{JUST}}}{GRAB}</script></body></html>')
def kind(name, dark): return "dk" if dark else "pc"

def outline():
    import base64, io
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.ttLib import TTFont
    from PIL import Image
    J = json.load(open(os.path.join(MOCK, "out/cprint-layout.png"))); os.makedirs(DST, exist_ok=True)
    ft = {k: TTFont(face(k)) for k in FONTS}; em = {k: v["head"].unitsPerEm for k, v in ft.items()}; gs = {k: v.getGlyphSet() for k, v in ft.items()}
    r2 = lambda v: f"{v:.2f}".rstrip("0").rstrip(".") or "0"
    for name, w, h, dark, _ in sheets():
        L = J[name]; cls = kind(name, dark); fg, bg = (PAPER, INK) if cls == "dk" else (INK, PAPER if cls else "#fff")
        defs, runs = {}, {}
        for c in L["g"]:
            ch, x, y, f, s = c[:5]; f = f if f in ft else "L"
            if len(c) < 6: y += round(ft[f]["hhea"].ascent / em[f] * s)
            gn = ft[f].getBestCmap()[ord(ch)]; gid = f"{f}{ord(ch):x}"
            if gid not in defs:
                p = SVGPathPen(gs[f], lambda v: str(round(v))); gs[f][gn].draw(p); defs[gid] = p.getCommands()
            runs.setdefault((s, round(y, 2), em[f]), []).append((x, gid))
        o = f'<rect width="{w}" height="{h}" fill="{bg}"/>'
        for src, x, y, a, b in L["im"]:
            im = Image.open(f"{SRC}/graded/{src}").convert("RGB"); W, H = im.size; t = a / b
            cw, chh = (W, W / t) if W / H < t else (H * t, H)
            im = im.crop((round((W - cw) / 2), round((H - chh) / 2), round((W + cw) / 2), round((H + chh) / 2)))
            m = min(1, a * 3.2 / im.width); im = im.resize((round(im.width * m), round(im.height * m)), Image.LANCZOS)
            bf = io.BytesIO(); im.save(bf, "WEBP", quality=84, method=6)
            o += f'<image x="{r2(x)}" y="{r2(y)}" width="{r2(a)}" height="{r2(b)}" preserveAspectRatio="none" href="data:image/webp;base64,{base64.b64encode(bf.getvalue()).decode()}"/>'
        for x, y, a, b, c in L["r"]: o += f'<rect x="{r2(x)}" y="{r2(y)}" width="{r2(a)}" height="{r2(b)}" fill="{c}"/>'
        for x, y, a, b, vb, inner in L["sv"]: o += f'<svg x="{r2(x)}" y="{r2(y)}" width="{r2(a)}" height="{r2(b)}" viewBox="{vb}" overflow="visible" fill="none" color="{fg}">{inner}</svg>'
        for (s, y, u), gl in runs.items():
            k = s / u; o += f'<g transform="translate(0 {r2(y)}) scale({k:.6f} -{k:.6f})">' + "".join(f'<use href="#{g}" x="{round(x / k)}"/>' for x, g in gl) + "</g>"
        d = "".join(f'<path id="{k}" d="{v}"' + (f' fill="none" stroke="{fg}" stroke-width="22"' if k[0] == "O" else "") + "/>" for k, v in defs.items())
        open(f"{DST}/{name}.svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="{fg}"><defs>{d}</defs>{o}</svg>')
        print(name, w, h, os.path.getsize(f"{DST}/{name}.svg") // 1024, "KB")
# ---------- the section on the page ----------
# Rows of (piece, caption, note at the right); a number is an original figure. Captions: client, dash, title, in
# plain black at the left. No years: the project is dated once at the top. The Market Report is shown as a printed thing (compass_capture.py).
ROWS = [("is-tall", ("sale-black", "The For Sale card"), ("sale-white", "The For Sale card")), ("is-tall", ("sale-new-black", "The For Sale card"), ("sale-new-white", "The For Sale card")),
        ("", ("card-name", "Business card"), ("card-news", "Announcement card")), ("", (10, "Broker cover"), (11, "Broker cover")),
        ("cp-free", ("ad", "Print ad"), ("billboard", "Billboard")), ("cp-free", ("brochure", "Brochure cover, Compass and you"), ("erez", "Agent introduction, Hey, it’s Erez")),
        ("cp-book", ("report-cover-photo", "Brooklyn Market Report", "Cover")), ("cp-spread", ("report-letter-photo", "Brooklyn Market Report", "2–3")), ("cp-spread", ("report-market-photo", "Brooklyn Market Report", "4–5")),
        ("cp-spread", ("report-listings-photo", "Brooklyn Market Report", "6–7")), ("cp-spread", ("report-sold-photo", "Brooklyn Market Report", "8–9"))]
def html(r, ver, figs, media):
    from PIL import Image
    size = {n: (w, h) for n, w, h, *_ in sheets()}
    def cell(c):
        k, t, *note = c; cap = f'<figcaption><span>Compass – {esc(t)}</span>{"".join(f"<span>{n}</span>" for n in note)}</figcaption>'
        if isinstance(k, int): return f'<figure class="stack-item"><div class="stack-frame">{media(figs[k], r, 2, "(max-width: 900px) 94vw, 48vw")}</div>{cap}</figure>'
        f = f"{k}.webp" if k.endswith("-photo") else f"{k}.svg"; w, h = size.get(k) or Image.open(f"{DST}/{f}").size
        return f'<figure class="stack-item"><div class="stack-frame"><img src="{r}assets/compass/print/{f}?v={ver}" width="{w}" height="{h}" alt="{esc(" ".join(["Compass,", t, *note]))}" loading="lazy" decoding="async"></div>{cap}</figure>'
    o = "".join(f'<div class="stack-row {"stack-pair cp-pair" if len(cells) > 1 else "stack-full"} {cls}">' + "".join(map(cell, cells)) + "</div>" for cls, *cells in ROWS)
    return (f'<section class="sec stack cp" aria-label="Print and collateral"><link rel="stylesheet" href="{r}css/compass-print.css?v={ver}">'
            f'<h2 class="sec-h">Print and collateral</h2>{o}</section>')
if __name__ == "__main__": {"layout": layout, "outline": outline}[sys.argv[1]]()
