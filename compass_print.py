"""Compass print pieces on the Compass page: Polina's cards redrawn sharp, and new settings of the covers, ads and the Market Report.

Every word, number and photograph comes from the originals; nothing is added. The Market Report text and pictures come out of
its PDF, and its three charts are redrawn from heights measured on the plots (compass_print.json: quarters 2Q08 to 2Q17).
The year on year percentages printed inside the 2017 bars cannot be read at the size they were supplied, so they are left out.
Type: Compass Serif for headlines, Compass Sans for names, titles and details, as the brand guide asks. No other face. In the report every
picture is captioned like a catalogue entry: bold number, bold name, plain facts. The wordmark comes from the style guide outlines.

    python3 compass_print.py layout     writes _mockup/cprint; open it on the mockup server (needs the fonts and _incoming/compass-print/graded, see compass_photos.py)
    python3 compass_print.py originals  writes the 2018 print ad and billboard
    python3 compass_print.py outline    then this writes the sheets as vector (names after it: only those)
    import compass_print; compass_print.html("../", VER, figs)
"""
import html as _h, json, math, os, sys
import compass_type, compass_versions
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
<div class="abs" style="left:174px;top:52px;font-size:176px;line-height:1.1;white-space:nowrap" data-m>For Sale</div>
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
    ft = word.f.setdefault(font, TTFont(face(font))); gs, cm, U = ft.getGlyphSet(), ft.getBestCmap(), ft["head"].unitsPerEm; g = [cm[ord(c)] for c in text]
    kern = word.k.setdefault(font, compass_type.kerner(ft))
    k, xs, x = size / U, [], 0
    for a, b in zip(g, g[1:] + [None]): xs.append(x); x += gs[a].width + ((kern(a, b) + track * U) if b else 0)
    p, mid = SVGPathPen(gs, lambda v: f"{v:.2f}".rstrip("0").rstrip(".")), ft["OS/2"].sxHeight * k / 2
    for a, q in zip(g, xs): gs[a].draw(TransformPen(p, (k, 0, 0, -k, (q - x / 2) * k, mid)))
    return p.getCommands(), x * k
word.f, word.k = {}, {}
def field(key, text, font, L, track, x0, x1, y0, n, m, w, h):
    """The needle field with a word for every needle: n across, m down, each word L long, turned as the needle there is."""
    if not os.path.exists(F + FONTS[font]): return ""
    d, l = word(text, font, 100, track); k = L / l; s = (x1 - x0 - L) / (n - 1)
    u = "".join(f'<use href="#w-{key}" transform="translate({x0 + L / 2 + i * s:.2f} {y0 + j * s:.2f}) rotate({-needle(i / (n - 1), j / (m - 1)):.1f}) scale({k:.4f})"/>' for j in range(m) for i in range(n))
    return f'<svg class="abs" style="left:0;top:0" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><defs><path id="w-{key}" d="{d}" fill="currentColor"/></defs>{u}</svg>'
def needles(words, font, size, track, xs, y0, dy, a0, w, h):
    """A sentence read across and down on a grid: every word turns about its start on the baseline, its outermost ink set on the column, evenly from a0 until the last lies level."""
    if not os.path.exists(F + FONTS[font]): return ""
    from fontTools.misc.transform import Identity
    from fontTools.pens.boundsPen import BoundsPen
    from fontTools.pens.transformPen import TransformPen
    from fontTools.svgLib.path import parse_path
    n, o = len(xs), ""
    for i, t in enumerate(words):
        d, l = word(t, font, size, track); f = word.f[font]; a = -a0 * (1 - i / (len(words) - 1)); up = -f["OS/2"].sxHeight * size / f["head"].unitsPerEm / 2
        b = BoundsPen(None); parse_path(d, TransformPen(b, Identity.rotate(math.radians(a)).translate(l / 2, up)))
        o += f'<path transform="translate({xs[i % n] - b.bounds[0]:.2f} {y0 + i // n * dy}) rotate({a:.1f}) translate({l / 2:.2f} {up:.2f})" d="{d}" fill="currentColor"/>'
    return f'<svg class="abs" style="left:0;top:0" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{o}</svg>'
def ink(f, ch, size):
    """The space a letter keeps at its left, so that its ink and not its box can be set on a line."""
    if not os.path.exists(F + FONTS[f]): return 0
    from fontTools.ttLib import TTFont
    ft = word.f.setdefault(f, TTFont(F + FONTS[f])); return ft["hmtx"][ft.getBestCmap()[ord(ch)]][1] * size / ft["head"].unitsPerEm
def sale_new(dark):  # the one Polina chose for the page; sale() stays here, off the page
    return ("sale-new-" + ("black" if dark else "white"), 900, 1202, dark, f"""<div class="abs" style="left:62px;top:62px">{logo(168)}</div>
<div class="abs" style="left:{62 - ink("M", "F", 428):.2f}px;top:196px;font-size:428px;line-height:.92" data-m>For</div><div class="abs" style="left:{62 - ink("M", "S", 428):.2f}px;top:{196 + 394}px;font-size:428px;line-height:.92" data-m>Sale</div>
<div class="abs" style="left:62px;bottom:66px">{row(776, 23, 25, 2.5)}</div>""")
def at(x, base, size, text, f="s"):
    """A line of Compass Sans with its first baseline at a given height."""
    A, D = round((.973 if f == "s" else .965) * size), round(.257 * size)
    return f'<div class="abs" style="left:{x}px;top:{base - A}px;font-size:{size}px;line-height:{A + D}px;white-space:nowrap" data-{f}>{text}</div>'
def dots(x, y):  # the four corners of one cell of the needle field
    return '<svg class="abs" style="left:0;top:0" width="931" height="559" viewBox="0 0 931 559">' + "".join(f'<circle cx="{x + 5.5 + a}" cy="{y + 5.5 + b}" r="5.5" fill="currentColor"/>' for a in (0, 80) for b in (0, 80)) + "</svg>"
# Two cards that open the same way: the name stands in one place at one size. On the business card the details follow at the foot,
# on the announcement the name runs on into the sentence
def lines(x, y, size, *t): return "".join(big(x, y + i * size, size, v, 1) for i, v in enumerate(t))
def card_name():
    return ("card-name", 931, 559, False, f"""{lines(45, 26, 122, "Arline Tarte")}<div class="abs" style="left:45px;bottom:45px">{logo(176)}</div>
{at(478, 480, 25, "arline.tarte@compass.com", "r")}{at(478, 514, 25, "917.754.1161", "r")}""")
def card_news(): return ("card-news", 931, 559, True, lines(45, 26, 122, "Arline Tarte", "has joined", "the Compass", "Family"))
# Two covers from the same two things, the logo and the title: each is monumental on one and small on the other
def broker_logo():
    return ("broker-logo", 1000, 750, True, f"""{big(36, 30, 46, "Real Estate<br>Broker", 1.08)}<div class="abs" style="left:36px;bottom:36px">{logo(928)}</div>""")
def broker_title():
    return ("broker-title", 1000, 750, False, f"""<div class="abs" style="left:36px;top:36px">{logo(134)}</div>{lines(36, 326, 204, "Real Estate", "Broker")}""")
def ad():
    return ("ad", 1000, 1400, False, f"""<div class="abs" style="left:64px;top:66px">{logo(190)}</div>
{needles(["America’s", "most", "innovative", "real", "estate", "company", "has", "arrived."], "L", 92, -.012, (64, 532), 512, 272, 42, 1000, 1400)}
<div class="abs" style="left:532px;top:62px;font-size:26px" data-r>compass.com</div>""")
def billboard():
    return ("billboard", 1000, 1000, True, f"""<div class="abs" style="left:58px;top:46px;font-size:62px;line-height:1.1">America’s most<br>innovative real estate<br>company has arrived.</div>
<div class="abs" style="right:60px;top:64px">{logo(170)}</div>
<div class="abs" style="right:60px;top:207px;font-size:22px;line-height:28px" data-r>compass.com</div>
{field("billboard", "arrived.", "L", 90, .004, 60, 940, 400, 9, 6, 1000, 1000)}""")
# The brochure and the agent introduction, set like the pages of an architecture book: small columns with narrow gutters, columns that
# start at different heights, the fold drawn as a hairline, one quiet title. Each sheet takes a different idea, so that no two are laid out alike.
def line(x, y, t, w=233, c=""): return f'<div class="abs rv {c}" style="left:{x}px;top:{y}px;width:{w}px">{t}</div>'
def hair(x, y, w, c=INK): return f'<i class="abs" style="left:{x}px;top:{y}px;width:{w}px;height:.75px;background:{c}"></i>'
def vhair(x, y, h, c=INK): return f'<i class="abs" style="left:{x}px;top:{y}px;width:.75px;height:{h}px;background:{c}"></i>'
def bk(x, y, w, *t): return f'<div class="abs tx bk" style="left:{x}px;top:{y}px;width:{w}px">{P(*t)}</div>'  # a justified book column
def big(x, y, size, t, lh=.96): return f'<div class="abs" style="left:{x - ink("L", t[0], size):.2f}px;top:{y}px;font-size:{size}px;line-height:{lh};white-space:nowrap">{t}</div>'
def brochure():  # the skeleton of the back: the title stands on the same line, and the picture is a square plate in the place of the cities
    return ("brochure", 850, 1100, True, f"""{line(36, 32, "<span data-s>Leonard Steinberg</span><br>Licensed Real Estate<br>Salesperson", 170)}{line(224 - ink("R", "c", 17), 32, "compass.com", 170)}{big(224, 196, 104, "Compass<br>and you", .98)}{hair(224, 446, 626, PAPER)}
<img class="abs" src="{pic('brochure')}" style="left:224px;top:474px;width:590px;height:590px;object-fit:cover;object-position:50% 60%"><div class="abs" style="left:36px;top:1048px">{logo(134)}</div>""")
def erez():  # a chapter opening: the line in the middle of a white page, the portrait on the facing one
    return ("erez", 1100, 850, False, f"""<img class="abs" src="{pic('erez')}" style="left:550px;top:0;width:550px;height:850px;object-fit:cover">
<div class="abs rv mid" style="left:0;top:32px;width:550px">Your Chelsea Real Estate Expert</div><div class="abs mid" style="left:0;top:380px;width:550px;font-size:74px;line-height:80px;white-space:nowrap">Hey, it’s Erez</div>
<div class="abs" style="left:208px;top:798px">{logo(134)}</div>""")
# The brochure's back is the last page of the 2018 bifold it belongs to; its sample telephone, address and handle are left out. The agent
# introduction had none on file: its words and sales are from the agent's own Compass page, June 2018, the Chelsea sales only.
# The twelve cities as a plan of squares. Each needle lies on the true bearing of its city from New York, which is the dot
CITIES = ("New York City", "Washington, DC", "Miami", "Boston &amp; Cambridge", "The Hamptons", "Los Angeles &amp; Orange County", "Santa Barbara &amp; Montecito", "Aspen", "San Francisco Bay Area", "Chicago", "Dallas", "San Diego")
def brochure_back():  # the opening runs the width of the page as in OFFICE: its name at the margin, a deep space, then the text back to the margin
    return ("brochure-back", 850, 1100, True, f"""<div class="abs" style="left:36px;top:30px;width:778px;font-family:R;font-size:20px;line-height:26px"><span style="display:inline-block;width:240px;font-family:L">Our Vision, Realized</span>Launched in 2012, Compass is building the first modern real estate platform, pairing the industry’s top talent with technology to make the search and sell experience intelligent and seamless. Having expanded into major markets across the nation, our agents, business strategists, marketers, and software developers are motivated by a single mission:</div>
{big(224, 300, 44, "To help everyone find<br>their place in the world.", 1.08)}{hair(224, 446, 626, PAPER)}
{big(224, 464, 44, "<br>".join(CITIES), 1.13)}""")
INSIDE = [("The Country’s Leading<br>Agent Community", ["Compass has not only attracted the top 10% of agents in the country, but retained us, with an industry-leading 98% of signed agents still with the company."],
           ["The average non-Compass agent spends just 11% of their time with clients, but thanks to our stellar technology and full-time, in-house support staff, I’m 4x more efficient and can focus that attention back on you."]),
          ("The Most Sophisticated<br>Technology", ["Developed in partnership with Compass agents, our proprietary tools help me complete every facet of my job better: search for homes, price and market properties, communicate with clients, and track the local real estate market."],
           ["With 99% of millennials searching for their next home online – and millionaires and billionaires being created faster within this demographic than ever before – we speak the language of the next generation."]),
          ("An Unparalleled<br>Support Network", ["Compass is backed by some of the most successful investors and entrepreneurs in the world, including SoftBank Vision Fund and Salesforce founder Marc Benioff."],
           ["No other brokerage has leveraged top talent outside the real estate industry – from finance, technology, media, and more – and applied that thinking to modernize and elevate our business model."]),
          ("A Top-Tier<br>Marketing Team", ["As a Compass agent, I have access to a best-in-class, in-house marketing and creative agency, comprised of designers, strategists, and producers from Google, L’Oreal, J. Walter Thompson, Condé Nast, WeWork, and more."],
           ["We partner with luxury media outlets like Condé Nast Traveler, Wired, WSJ Magazine, The New York Times Magazine, Architectural Digest, and Elle Decor to create memorable, impactful brand expressions."])]
ASKED = [("Why should I choose<br>Compass over another<br>brokerage?", ["Compass agents sell properties an average of 19 days faster and for a higher price than competitors.",
           "Rather than a franchise, we are a wholly-owned, coast-to-coast company, which means that I have direct access to a national network of buyers, sellers, and other agents across the top markets in the US."],
          ["Our syndication partners span 52 countries and 800+ websites, including WSJ.com, NYTimes.com, and China’s #1 real estate site, Fang.com.",
           "Traffic to Compass.com averages 1.7M+ monthly page views generated by 223K+ users, with international audiences accounting for 142K+ views."]),
         ("How will you market my<br>property to reach the<br>ideal buyer?", ["We’ve brought together top marketing minds to showcase homes more beautifully and innovatively.",
           "Populated with gorgeous homes, influencer collaborations, press mentions, and videos, our expertly curated social media channels reach 115k followers."],
          ["From multi-page brochures to custom mailers, Compass’ print collateral and bespoke lifestyle magazine, Compass Quarterly, help me create a cohesive story around each property.",
           "Using the beautiful designs created by our in-house marketing team, I’m able to send impactful email campaigns to targeted audiences."]),
         ("How does your<br>technology benefit me<br>as a client?", ["Our tools may be used by agents, but each one is envisioned with our clients’ interests in mind.",
           "Using our Network tool, I am able to identify the top agents most likely to represent your ideal buyer and connect with them in an instant. This isn’t offered by any other brokerage and can take other agents years to accumulate."],
          ["Our most collaborative tool, Collections, is a digital space where we can compare comparable listings and track status changes in real time.",
           "Created by our product and design teams, our Marketing Center tool helps me efficiently create dynamic, modern, and elegant marketing pieces to best showcase any property.",
           "Our personalized analytics dashboard, Insights, empowers me to make data-driven decisions based on how your listing is performing online."])]
def brochure_inside():
    """After a spread of OFFICE Vol. 2 (Joris Kritis), its type measured and brought to this page: capitals of 9 on lines of 15, one weight, a margin of 33,
    columns every 200.5, first baseline at 42, the large line at 26. Everything stands on one grid of lines: the texts at the head of the columns start
    together whatever their titles take, and the picture hangs from the capitals of a line of text. Words stay whole."""
    M, C, S, R, LH = 33, 184, 200.5, 850, 15; X = [M + i * S for i in range(4)]; W3 = 2 * S + C; RM = 35; base = lambda n: 42 + LH * n
    def block(x, n, t): return f'<div class="abs tx bk rg of" style="left:{x:.2f}px;top:{base(n) - 12}px;width:{C}px">{t}</div>'
    def label(x, t): return block(x, 0, f'<p class="l" style="white-space:nowrap">{t}</p>')
    def topic(x, n, t, lines=3):  # the title, then the text, a fixed number of lines below
        return block(x, n, f'<p class="l">{t[0]}</p>') + block(x, n + lines + 1, P(*t[1], *t[2]).replace(" – ", "&nbsp;– "))
    px = f"{R + RM - ink('R', 'C', 26):.2f}"
    return ("brochure-inside", 1700, 1100, False, f"""{label(X[0], "The Compass Advantage, Defined")}{label(X[2], "Your Questions, Answered")}
{topic(X[0], 2, INSIDE[0])}{topic(X[0], 22, INSIDE[1], 2)}{topic(X[1], 2, INSIDE[2])}{topic(X[1], 22, INSIDE[3], 2)}{topic(X[2], 2, ASKED[0])}{topic(X[2], 30, ASKED[1])}{topic(X[3], 2, ASKED[2])}{vhair(R, 0, 1100, "#c8c8c8")}
<div class="abs tx rg of" style="left:{px}px;top:30px;width:{W3:.2f}px;font-family:R;font-size:26px;line-height:31px"><p>Compass takes a high-tech, high-touch approach, combining the best agents, transformational tools, and unparalleled marketing and support services.</p></div>
<img class="abs" src="{pic("la-queens")}" style="left:{R + RM}px;top:{base(27) - 9}px;width:{W3:.2f}px;height:{base(64) - base(27) + 9}px;object-fit:cover;object-position:50% 45%">{block(R + RM, 66, '<p class="l">1401 Queens Way</p>')}""")
SALES = [("West 22nd Street", "", "$2,660,000"), ("520 W 23rd St, Unit 3B", "2 BD 2 BA", "$1,195,000"), ("West 22nd Street", "1 BD 1 BA", "$1,100,000"), ("West 20th Street", "1 BD 1 BA", "$1,095,000"),
         ("444 W 19th St, Unit 302", "1 BD 1 BA", "$1,080,000"), ("520 W 23rd St, Unit 6F", "1 BD 1 BA", "$800,000"), ("West 22nd Street", "1 BD 1 BA", "$775,000")]
def erez_back():  # the sales as a table of contents, the life in two columns, the second one starting higher
    bio = ["A native New Yorker with a passion for real estate, Erez Rose has been helping clients exceed their real estate dreams throughout the city, whether they’re first-time buyers and sellers or savvy, veteran investors. With a winning approach that includes both endless patience and tenacious negotiation skills, Erez is known for putting his clients at ease, educating them on the complex New York City market and helping people with the most significant purchase of their lives.",
           "Erez studied theatre prior to entering real estate, and he credits the craft with honing his world-class listening skills. “In acting, as in real estate, it’s about understanding the other person’s needs and responding to those needs,” he says. “Each deal and every client is different, and you have to be prepared for anything.”",
           "Erez earned a BFA from Emerson College and today resides in Chelsea. When he’s not dashing from showing to showing, he can be found volunteering for amfAR Generation Cure, the LGBT Center, and the Bowery Mission. You may find him jogging on the West Side Highway, spending time with his beloved dog Leo or heading to the Theatre to catch the latest opening."]
    rows = "".join(at(36, 92 + 31 * i, 14, c, "r") + at(122, 92 + 31 * i, 26, a, "r") + (at(446, 92 + 31 * i, 14, b, "r") if b else "") for i, (a, b, c) in enumerate(SALES))
    return ("erez-back", 1100, 850, False, f"""{line(122, 28, "<span data-s>Recent Sales</span>, Chelsea", 300, "sm")}{rows}
{line(122, 680, '<span data-s>Erez Rose</span><br>Licensed Real Estate<br>Salesperson<br>90 Fifth Avenue, 3rd Floor<br>New York NY 10011<br>212.913.9058', 230, "sm")}<div class="abs" style="left:380px;top:798px">{logo(134)}</div>
{vhair(550, 0, 850)}{big(586, 450, 46, "About Erez")}{bk(586, 514, 231, bio[0]).replace('tx bk', 'tx bk rg')}{bk(833, 33, 231, bio[1], bio[2]).replace('tx bk', 'tx bk rg')}""")
# ---------- the Market Report ----------
def report_cover():
    return ("report-cover", 612, 792, False, f"""<div class="abs" style="left:{40 - ink("L", "B", 130):.2f}px;top:30px;font-size:130px;line-height:.92">Brooklyn<br>Market<br>Report</div>
<div class="abs" style="left:40px;bottom:37px;font-size:9.5px;line-height:12px" data-s>Q4 2017</div>
<div class="abs" style="left:40px;bottom:55px;width:170px;font-size:9.5px;line-height:12px" data-r>Presented by<br>The Barak | Blackburn Team</div>
<div class="abs" style="left:40px;top:426px">{logo(82)}</div>
<img class="abs" src="{pic('431')}" style="right:40px;bottom:40px;width:254px;height:326px;object-fit:cover">""")
def col(x, head, body, foot="", w=172): return f'<div class="col" style="left:{x}px;width:{w}px"><h4>{head}</h4><div class="tx" style="width:{min(w, 236) - (6 if w == 172 else 0)}px">{body}</div><div class="ft">{foot}</div></div>'
# Two columns a page, as in a catalogue of works: a small picture set in from the column, under it a heavy number, the name, the plain facts, then the text
X, CW = (36, 216, 396), 236
LX, RX = (36, 288), (88, 340)
def cap(x, y, no, name, facts, body="", small="", w=CW, big=False):
    return (f'<div class="abs cap" style="left:{x}px;top:{y}px;width:{w}px"><b class="{"no ol" if big else "no"}">{no}</b><b>{name}</b>' + "".join(f"<p>{t}</p>" for t in facts)
            + (f'<div class="tx in">{body}</div>' if body else "") + (f'<p class="sm">{small}</p>' if small else "") + "</div>")
def shot(f, x, y, w, h): return f'<img class="abs" src="{pic(f)}" style="left:{x}px;top:{y}px;width:{w}px;height:{h:.2f}px;object-fit:cover">'
def rule(x, y): return f'<i class="abs" style="left:{x}px;top:{y}px;width:{CW + 252}px;height:.5px;background:{INK}"></i>'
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
         + col(LX[1], "&nbsp;", P("We are handling over 60 sales a year in Williamsburg | Greenpoint alone, and have been living and selling real estate in the neighborhood for more than 10 years. Our team has been ranked the #1 sales team in Williamsburg for 10 years in a row&nbsp;– helping our clients stay ahead of the curve and profit in any market.",
             "Give us a call anytime to find out your property’s true potential in today’s exciting market.") + '<p class="l">Sincerely,<br>Christine Blackburn and Lior Barak</p>', w=CW) + "</div>"
         + rule(36, 262) + shot("441", 36, 290, 488, 300)
         + cap(LX[0], 602, "", "Lior Barak", [lic, "lbarak@compass.com", "917.549.3530"]) + cap(LX[1], 602, "", "Christine Blackburn", [lic, "cblackburn@compass.com", "917.392.4200"])
         + cap(LX[0], 666, "", "Compass", ["90 Fifth Avenue, 3rd Floor", "New York, NY 10011", "212 913 9058", "compass.com"]) + f'<div class="abs tx sm" style="left:{LX[1]}px;top:668px;width:{CW}px">{P(LEGAL)}</div>')
    b = (shot("435", RX[0] + 46, 36, 164, 117) + cap(RX[0], 158, "Eating", "General Debs", ["24 Irving Avenue, Brooklyn, NY 11237"], P("The Michelin-starred chef behind Bushwick Italian restaurant Faro is opening a wildly different restaurant for his next project&nbsp;– a casual Sichuan Chinese restaurant called General Debs.",
             "The focus will be on boiled noodles like zhajiangmian, a thick noodle accompanied by a soybean paste-based sauce and ground pork, and dan&nbsp;dan&nbsp;mian, a noodle that comes with chili oil."), "Bushwick, Sichuan, Noodles, Chili oil")
         + shot("439", RX[1] + 46, 36, 164, 117) + cap(RX[1], 158, "Drinking", "Fresh Kills", ["161 Grand Street, Brooklyn, NY"], P("There are plenty of bars to nerd out over cocktail history in New York, but none make studying quite as sexy as Fresh Kills, by mixologist and Sasha Petraske acolyte Richard Boccato, who also owns Long Island City’s Dutch Kills."), "Bars, Cocktail history, Mixologist")
         + rule(88, 398) + cap(RX[0], 412, "Do-ing", "House of Yes", ["2 Wyckoff Ave, Brooklyn, NY 11237"], P("House of Yes is a creative collective and nightlife performance space located in Bushwick, Brooklyn, that fuses dance culture, theatre, music, food, technology and community. Now in its third incarnation, the current space is open to the public during events and shows and focuses on programming that offers audience interaction and innovation in circus entertainment."), "Dance, Theatre, Music, Food, Community")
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
ARTICLES = [("Q2 2017 Highlights", ["The continued surge of new development sales in the second quarter led to a 12% year-over-year increase in the number of contracts signed, and 20% year-over-year increase in the number of closings. High profile buildings such as 550 Vanderbilt, The Boerum, and 51 Jay Street pushed the overall median closing price to a new high. Brooklyn’s months of supply decreased slightly to 5.1 months compared to 2Q16. Available listings generally stayed on the market longer as the overall median days on market increased to 56 days from 41 days in the second quarter of 2016."]),
            ("Closings", ["Overall median closing price in Brooklyn increased 11% year-over-year to a record-high $930K, led by increases in all three property types. The 1,491 closings in the second quarter represented a 20% year-over-year increase, registered as the second-highest number on record. 4+&nbsp;bedroom condo closing activity was strong this quarter, as the number of closings increased 800% year-over-year and the median closing price increased 40% year-over-year, mainly driven by new developments at The Boerum and The Pierhouse."]),
            ("Contracts signed", ["Overall number of contracts increased 12% year-over-year to 1,302 units, representing the highest number of contracts on record as both condos and single family homes reached all-time highs. Median last asking price of contracts signed increased slightly by 3% year-over-year to $925K. Lower asking prices spurred activity in North Brooklyn, as a 14% decrease in median price of contracts signed led to a 39% year-over-year increase in the number of contracts signed.", "Please note that median prices of contracts signed represent last asking prices and do not take into consideration new development properties which decline to report sales."])]
def figures():
    M = DATA["markets"]; N = ["Brooklyn", "North Brooklyn", "Northwest Brooklyn", "Central Brooklyn", "South Brooklyn", "East Brooklyn"]
    mk = lambda i: market(N[i], M[i]) + market(N[i + 3], M[i + 3]) + SCALE
    a = (col(X[0], ARTICLES[0][0], P(*ARTICLES[0][1]), mk(0))
         + col(X[1], ARTICLES[1][0], P(*ARTICLES[1][1]), mk(1))
         + col(X[2], ARTICLES[2][0], P(*ARTICLES[2][1]), mk(2))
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
# Nine homes to a spread, told by their house numbers: the number is the large type, the street follows it small, the facts stand in the sans.
# Pictures come in many sizes, one on each page running off the sheet; every number stands upright.
# The two spreads are each other's mirror. A place is: which home, picture x y w h, text x y, size of the number.
def house(it, px, py, pw, ph, tx, ty, size):
    no, street = it[1].split(" ", 1)
    return (shot(it[0], px, py, pw, ph) + f'<div class="abs hn" style="left:{tx - ink("L", no[0], size):.2f}px;top:{ty}px;font-size:{size}px;line-height:{size * .8:.1f}px">{no}</div>'
            + f'<div class="abs hs" style="left:{tx}px;top:{ty + size * .8 + (8 if size > 100 else 3):.1f}px"><b>{street}</b><p>{it[2]}</p><p>{it[3]}</p></div>')
def homes(name, head, items, n, spots, folios):
    fo = "".join(f'<div class="abs hf" style="{at}"><span>{n + i}</span><span>{head}</span></div>' for i, at in enumerate(folios))
    return (name, 1224, 792, False, "".join(house(items[k], *p) for k, *p in spots) + fo)
def listings():
    return homes("report-listings", "Current listings", NOW, 6, [
        (1, 0, 0, 420, 286, 436, 170, 150), (0, 36, 336, 216, 146, 266, 336, 64), (3, 436, 404, 140, 95, 436, 508, 64), (2, 112, 506, 179, 121, 112, 633, 64),
        (4, 648, 36, 140, 190, 802, 36, 64), (5, 972, 36, 216, 146, 972, 191, 64), (6, 648, 272, 180, 122, 648, 403, 64), (7, 648, 530, 138, 94, 648, 633, 64),
        (8, 800, 506, 424, 286, 918, 316, 150)], ("left:36px", "left:648px"))
def sold():
    return homes("report-sold", "Recently sold", SOLD, 8, [
        (0, 36, 36, 216, 146, 36, 191, 64), (1, 452, 36, 124, 190, 270, 36, 64), (4, 438, 296, 138, 94, 438, 399, 64), (5, 438, 530, 138, 94, 438, 633, 64),
        (3, 0, 506, 424, 286, 36, 316, 150), (2, 804, 0, 420, 286, 648, 170, 150), (6, 972, 336, 216, 146, 818, 336, 64), (7, 648, 404, 140, 95, 648, 508, 64),
        (8, 872, 506, 179, 121, 872, 633, 64)], ("left:438px", "right:36px"))

# ---------- the mailer ----------
# Three letter panels side by side, every panel on the same three columns. Outer panel black, its pictures running off the edges as in a
# plate section; the back keeps its upper half clear for the address, so the letter rises from the foot; the cover hangs from the top.
MC, MW = (36, 220.67, 405.33), 170.66
def turned(x, y, size, text, font="R"):
    """A line reading upwards, x its middle and y its foot, for the side of the panel that is posted sideways."""
    d, l = word(text, font, size, .02); return f'<path transform="translate({x} {y - l / 2:.2f}) rotate(-90)" d="{d}" fill="currentColor"/>'
def housing(x, foot, w):
    """The Equal Housing Opportunity mark: symmetrical geometry measured on the original, x its left edge, its lettering standing on foot."""
    t = ""
    for i, l in enumerate(("EQUAL HOUSING", "OPPORTUNITY")):
        a = word(l, "S", 60, .02)[1]; b = word(l, "S", 60, .02 + (500 - a) / 60 / (len(l) - 1)); t += f'<path transform="translate(446 {625 + i * 62})" d="{b[0]}"/>'
    return (f'<g transform="translate({x} {foot}) scale({w / 576:.5f}) translate(-158 -709)" fill="currentColor"><path fill-rule="evenodd" d="M446 155L734 300V368H695V565H197V368H158V300ZM446 226L252 325V506H640V325Z"/>'
            f'<path d="M353 325H539V395H353ZM353 415H539V480H353Z"/>{t}</g>')
def mailer():
    def place(i, k, name, where, body): return (f'<div class="abs mp" style="left:{MC[i]}px;top:34px;width:{MW}px"><div class="mh" style="margin-left:{-ink("L", k[0], 40):.2f}px">{k}</div><b>{name}</b><p>{where}</p><div class="tx">{P(*body)}</div></div>')
    left = ('<i class="abs" style="left:0;top:0;width:612px;height:792px;background:#000"></i><div class="abs" style="left:0;top:0;width:612px;height:792px;color:#fff">'
            + place(0, "Eating", "General Debs", "24 Irving Avenue,<br>Brooklyn, NY 11237", ["The Michelin-starred chef behind Bushwick Italian restaurant Faro is opening a wildly different restaurant for his next project&nbsp;– a casual Sichuan Chinese restaurant called General Debs.",
                    "The focus will be on boiled noodles like zhajiangmian, a thick noodle accompanied by a soybean paste-based sauce and ground pork, and dan&nbsp;dan&nbsp;mian, a noodle that comes with chili oil."])
            + place(1, "Drinking", "Fresh Kills", "161 Grand Street,<br>Brooklyn, NY", ["There are plenty of bars to nerd out over cocktail history in New York, but none make studying quite as sexy as Fresh Kills, by mixologist and Sasha Petraske acolyte Richard Boccato, who also owns Long Island City’s Dutch Kills."])
            + place(2, "Do-ing", "House of Yes", "2 Wyckoff Ave,<br>Brooklyn, NY 11237", ["House of Yes is a creative collective and nightlife performance space located in Bushwick, Brooklyn, that fuses dance culture, theatre, music, food, technology and community. Now in its third incarnation, the current space is open to the public during events and shows and focuses on programming that offers audience interaction and innovation in circus entertainment."])
            + shot("439", MC[1], 298, MW, 201) + shot("437", MC[2], 286, 612 - MC[2], 213) + shot("435", 0, 513, MC[1] + MW, 279) + "</div>")
    x0, y0, x1, y1 = LOGO["o"]; k = 108 / (x1 - x0); X = 612
    back = f'<svg class="abs" style="left:0;top:0" width="1836" height="792" viewBox="0 0 1836 792"><g transform="translate({X + 36} 250) rotate(-90) scale({k:.5f}) translate({-x0} {-y0})"><path d="{LOGO["d"]}" fill-rule="evenodd" fill="currentColor"/></g>'
    back += "".join(turned(X + 70 + dx, 250, 9.6, t) for dx, t in ((0, "90 Fifth Avenue, 3rd Floor"), (12, "New York, NY 10011"), (30, "212 913 9058"), (42, "compass.com"))) + housing(X + 36, 756, 28) + "</svg>"
    # one needle between paragraphs, in the proportion of the For Sale card
    mark = '<svg class="ast" width="170" height="14" viewBox="2.5 0 170 14"><path d="M84.32 10.18L90.68 3.82" stroke="currentColor" stroke-width="1.13"/></svg>'
    L = "Licensed Associate Real Estate Broker"
    who = lambda y, n, m, t: f'<div class="abs mp" style="left:{X + 36}px;top:{y}px;width:{MW}px"><div class="mn">{n}</div><p>{L}</p><p>{m}</p><p>{t}</p></div>'
    ps = ["We know you receive countless pieces of promotional mail from brokers in the area, but we hope this report will be an informative and refreshing change to the typical flyer. As local property owners ourselves, we know how valuable real, comprehensive sales data is to evaluating the true potential of your property.",
          "The Barak | Blackburn Team at Compass specializes in facilitating the seamless transactions from beginning to end. We assist our clients in locating 1031 exchange properties, as well as introduce them to attorneys and tax specialists who can help maximize savings, and therefore profits.",
          "We are handling over 60 sales a year in Williamsburg | Greenpoint alone, and have been living and selling real estate in the neighborhood for more than 10 years. Our team has been ranked the #1 sales team in Williamsburg for 10 years in a row&nbsp;– helping our clients stay ahead of the curve and profit in any market.",
          "Give us a call anytime to find out your property’s true potential in today’s exciting market."]
    back += (shot("441", X + 36, 396, MW, 170) + who(577, "Lior Barak", "lbarak@compass.com", "917.549.3530") + who(652, "Christine Blackburn", "cblackburn@compass.com", "917.392.4200")
             + f'<div class="abs tx ml" style="left:{X + MC[1]}px;top:392px;width:{MW}px"><p class="l">Dear Property Owner,</p>{mark}{P(ps[0])}{mark}{P(ps[1])}</div>'
             + f'<div class="abs tx ml" style="left:{X + MC[2]}px;top:392px;width:{MW}px">{P(ps[2])}{mark}{P(ps[3])}{mark}<p class="l">Sincerely,<br>Christine Blackburn<br>and Lior Barak</p></div>'
             + f'<div class="abs tx mf" style="left:{X + MC[1]}px;top:702px;width:{MW * 2 + 14}px">{P(LEGAL)}</div>')
    X = 1224
    cover = (f'<div class="abs" style="left:{X + 36}px;top:36px">{logo(108)}</div>'
             + f'<div class="abs mp" style="left:{X + MC[1]}px;top:34px;width:{MW}px"><b>Presented by</b><b>The Barak | Blackburn Team</b></div><div class="abs mp" style="right:36px;top:34px"><b>Q4 2017</b></div>'
             + f'<div class="abs mt" style="left:{X + 36 - ink("L", "B", 86):.2f}px;top:92px">Brooklyn<br>Market Report</div>' + shot("431", X, 300, 612, 492).replace("object-fit:cover", "object-fit:cover;object-position:50% 100%"))
    return ("mailer", 1836, 792, False, left + back + cover)

# The reverse: the same grid, black now in the middle. Each side is a page of plates over a programme: the pictures carry only a number, loosely
# placed on half columns with one of them large and running off the sheet, and all the facts stand in one list at the foot, one size, a rule
# above, prices flush right. The large plate is high on the left and low on the right. Between them each article stands over its own chart.
SOFT, HU, HH = "#8a8a8a", 92.333, (110, 242)  # a half column with its gutter; the two heights of a plate
def programme(x, title, items, first, spots):
    """items numbered from first; spots gives each its place: half column, y, half columns wide, height, and whether it runs off at the left (-1) or right (1)"""
    o = f'<div class="abs mh" style="left:{x + 36}px;top:28px;margin:0 0 0 {-ink("L", title[0], 40):.2f}px">{title}</div>'
    for i, (it, (c, y, n, h, bl)) in enumerate(zip(items, spots), first):
        l, w = x + 36 + c * HU, n * HU - 14
        o += shot(it[0], round(l - 36 * (bl < 0), 2), y, round(w + 36 * bool(bl), 2), h) + f'<div class="abs mp" style="left:{l:.2f}px;top:{y + h + 3}px">{i}</div>'
    o += f'<i class="abs" style="left:{x + 36}px;top:634px;width:540px;height:.6px;background:{INK}"></i>'
    for i, it in enumerate(items):
        *facts, price = it[3].split(" | "); y = 641 + i * 13
        for lx, w, t, c in ((36, 20, i + first, ""), (56, 160, it[1], "nm"), (MC[1], 206, it[2], ""), (438, 80, " | ".join(facts), ""), (MC[2], MW, price, "pr")):
            if t: o += f'<div class="abs mp pg1 {c}" style="left:{x + lx}px;top:{y}px;width:{w}px">{t}</div>'
    return o
def reverse():
    head = lambda x, t: f'<div class="abs mh" style="left:{x}px;top:28px;margin:0 0 0 {-ink("L", t[0], 40):.2f}px">{t}</div>'
    S, B = HH
    a = programme(0, "Current Listings", NOW, 1, [(4, 101, 2, S, 0), (0, 101, 4, B, -1), (4, 101 + B - S, 2, S, 0),
        (0, 365, 2, S, 0), (3, 365, 1, S, 0), (4, 365, 2, S, 0), (1, 497, 2, S, 0), (3, 497, 2, S, 0), (5, 497, 1, S, 0)])
    c = programme(1224, "Recently Sold", SOLD, 10, [(0, 101, 2, S, 0), (3, 101, 1, S, 0), (4, 101, 2, S, 0), (2, 365, 4, B, 1),
        (1, 233, 2, S, 0), (3, 233, 2, S, 0), (5, 233, 1, S, 0), (0, 365, 2, S, 0), (0, 497, 2, S, 0)])
    X = 612; b = f'<i class="abs" style="left:{X}px;top:0;width:612px;height:792px;background:#000"></i><div class="abs" style="left:0;top:0;width:1836px;height:792px;color:#fff">' + head(X + 36, "Market Report")
    for x, (h, ps) in zip(MC, ARTICLES): b += f'<div class="abs mp ma" style="left:{X + x}px;top:101px;width:{MW}px"><b>{h}</b><div class="tx">{P(*ps)}</div></div>'
    lab = lambda x, y, t, c="", w=MW: f'<div class="abs mc2 {c}" style="left:{x:.2f}px;top:{y:.2f}px;width:{w}px">{t}</div>'
    bar = lambda x, y, w, h, c: f'<i class="abs" style="left:{x:.2f}px;top:{y:.2f}px;width:{w:.2f}px;height:{h:.2f}px;background:{c}"></i>'
    T, x0, N = 408, X + 36, 58; k = (MW - N) / 3000
    b += "".join(bar(X + m, T - 9, MW, .6, "#fff") for m in MC)  # a rule opens each chart, as it opens the lists
    b += lab(x0, T, "Median closing price by Major Market", "me")
    for i, (name, v) in enumerate(zip(("Brooklyn", "North Brooklyn", "Northwest Brooklyn", "Central Brooklyn", "South Brooklyn", "East Brooklyn"), DATA["markets"])):
        y = T + 17 + i * 53; b += lab(x0, y, name)
        for j, (n, q) in enumerate(zip(("Overall", "Condo", "Co-op", "Single family"), v)):
            b += lab(x0, y + 9.6 + j * 9.2, n, "sm") + bar(x0 + N, y + 13.7 + j * 9.2, q * k, 1.2, "#fff" if j == 0 else SOFT)
    for t in range(4): b += lab(x0 + N + t * 1000 * k - 20, 747, f"${t}M" if t else "$0", "sm mid" if t < 3 else "sm rt3", 40 if t < 3 else 20)
    for x, d, top, n, p in ((MC[1], DATA["closings"], 2100, "# of closings", "Median closed price"), (MC[2], DATA["contracts"], 700, "# of contracts", "Median contract price")):
        x += X; H, st = 84, MW / 37
        b += lab(x, T, p, "me") + lab(x, T, n, "rt")
        for i, (key, name) in enumerate((("condo", "Condo"), ("coop", "Co-op"), ("sf", "Single family"))):
            y = T + 28 + i * 107; b += lab(x, y - 11, "$2.1M", "sm") + lab(x, y - 11, name, "mid") + lab(x, y - 11, f"{top:,}", "sm rt")
            b += "".join(bar(x + st * (q + .5) - .5, y + H - v / top * H, 1, v / top * H, SOFT) for q, v in enumerate(d["n_" + key]))
            ln = "".join(f'{"L" if q else "M"}{st * (q + .5):.2f} {H - v / 2100 * H:.2f}' for q, v in enumerate(d["p_" + key]))
            b += f'<svg class="abs" style="left:{x}px;top:{y}px" width="{MW}" height="{H}" viewBox="0 0 {MW} {H}"><path d="{ln}" fill="none" stroke="#fff" stroke-width="1.3" stroke-linejoin="round"/></svg>'
        b += lab(x, 747, "2Q08", "sm") + lab(x, 747, "4Q12", "sm mid") + lab(x, 747, "2Q17", "sm rt")
    return ("mailer-reverse", 1836, 792, False, a + b + "</div>" + c)

# ---------- 245 10th Avenue, the neighborhood map ----------
# Drawn from the city's own survey (compass_map.py): every building, curb, pier, park and tree where it stands. The listed places are the solid
# buildings, each number inside its building or in the street at its door. The gallery district, gray on the 2018 sheet, is the one white field. That sheet
# also carries seven dots, 23 to 29, that its list does not name, and a small portrait too coarse to print; both are left out.
PLACES = [("Restaurants/Cafes", [("Empire Diner", "210 10th Avenue"), ("The Cookshop", "156 10th Avenue"), ("The Red Cat", "227 10th Avenue"), ("El Quinto Pino", "401 W 24th Street"), ("Morimoto", "88 10th Avenue")]),
          ("Art/Culture", [("The Whitney Museum", "99 Gansevoort Street"), ("The Highline Nine Galleria", "520 West 28th Street"), ("The Shed", "545 W 30th Street"), ("Chelsea Art Gallery District", "18th Street – 28th Street"), ("Atlantic Theater Company", "76 9th Avenue")]),
          ("Shopping", [("Whole Foods", "5 Manhattan West"), ("Gristedes", "307 West 26th Street"), ("Chelsea Market", "75 9th Avenue")]), ("Parks", [("Chelsea Park", "450 West 27th Street"), ("Chelsea Waterside Park", "557 West 23rd Street"), ("The Highline", "14th Street – 30th Street")]),
          ("Gym", [("Equinox Highline", "100 10th Avenue"), ("Chelsea Piers", "62 Chelsea Piers")]), ("Hotel", [("Hotel Americano", "518 West 27th Street"), ("The High Line Hotel", "180 10th Avenue")]), ("Residential", [("Hudson Yards", "")]), ("School", [("Avenues: The World School", "259 10th Avenue")])]
def chelsea(w):
    J = json.load(open(os.path.join(HERE, "compass_map.json"))); k, C = w / 1354, J["cross"]; U, V = (.4854, -.8743), (.8743, .4854)  # up the avenues, along the streets
    at = lambda p, u=0, v=0: (p[0] + U[0] * u + V[0] * v, p[1] + U[1] * u + V[1] * v); X = lambda a, n, u=0, v=0: at(C[f"{a} {n}"], u, v)
    between = lambda a, m, b, n, t=.5: tuple(p + t * (q - p) for p, q in zip(C[f"{a} {m}"], C[f"{b} {n}"]))
    def door(t, ave, n=23, v=0):  # the point of an avenue straight in front of a building
        p, q = J["places"][t], C[f"{ave} {n}"]; u = (p[0] - q[0]) * U[0] + (p[1] - q[1]) * U[1]; return at(q, u, v)
    zone = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in [X(10, 28, -10, -17), X(10, 18, 10, -17)] + [X(11, n, 10 if n == 18 else 0, 20) for n in range(18, 28)] + [X(11, 28, -10, 17)]) + "Z"
    P = J["places"]
    spot = {t: P[t][:2] for t in ("8", "11", "21", "17", "6")}
    spot |= {"7": (737, 709), "19": (655, 801), "22": door("22", 10, 23, 4), "H": door("H", 10), "3": door("3", 10), "1": door("1", 10, 23, -3), "20": door("20", 10, 23, -5), "2": door("2", 10), "4": door("4", 9, 24), "5": at(P["5"], 0, -105), "13": at(P["5"], 0, 105),
             "10": at(P["10"], 0, -105), "12": (1230, 1111), "14": (872, 806), "15": (304, 877), "16": (469, 1228), "18": (96, 1308), "9": (112, 842)}
    solid = {"8", "11", "21", "17", "6", "5", "13", "10"}; white = {"19", "16"}
    def mark(t, p, font, size, ground, ink_, track=0, turn=0, halo=7):
        f, l = word(t, font, size, track); g = f'<g transform="translate({p[0]:.1f} {p[1]:.1f}) rotate({turn})">'; e = f'<path transform="translate(0 {size * .09 if font == "X" else 0:.1f})" d="{f}"'
        return g + (f'{e} stroke="{ground}" stroke-width="{halo * 2}" stroke-linejoin="round"/>' if halo else "") + f'{e} fill="{ink_}"/></g>'
    a, b = -60.95, 29.04
    names = [("12th Ave", between(12, 29, 12, 28, .5), -76), ("11th Ave", between(11, 30, 11, 33, .55), a), ("10th Ave", between(10, 34, 10, 35), a), ("9th Ave", between(9, 28, 9, 29), a), ("8th Ave", between(8, 18, 8, 19), a), ("7th Ave", between(7, 16, 7, 17), a),
             ("West St", (178, 1852), -80), ("Hudson St", (503, 2030), -87), ("W 36th St", between(10, 36, 9, 36), b), ("W 34th St", between(9, 34, 8, 34, .55), b), ("W 30th St", between(9, 30, 8, 30), b), ("W 23rd St", between(9, 23, 8, 23), b),
             ("W 16th St", between(8, 16, 7, 16), b), ("Horatio St", (370, 2108), 1)]
    net = (f'<g id="net" fill="none" stroke="currentColor" stroke-linejoin="round"><path d="{J["curbs"]}" stroke-width=".7"/><path d="{J["buildings"]}" stroke-width=".95"/><path d="{J["parks"]}" stroke-width="1.3"/>'
           f'<path d="{"".join(f"M{x} {y}h0" for x, y in J["trees"])}" stroke-width="2.8" stroke-linecap="round"/></g>')
    homes = "".join(J["homes"].values()); hl = f'<path d="{J["highline"]}" fill="GROUND" stroke="INKED" stroke-width="2.6" stroke-linejoin="round"/>'
    paint = lambda g, i: hl.replace("GROUND", g).replace("INKED", i) + f'<path d="{homes}" fill="{i}"/>'
    o = f'<path d="{J["shore"]}" stroke="{PAPER}" stroke-width="3.6" stroke-linejoin="round"/><path d="{J["piers"]}" fill="{INK}" stroke="{PAPER}" stroke-width="1.6" stroke-linejoin="round"/><g color="{PAPER}">{net}</g>{paint(INK, PAPER)}'
    o += f'<clipPath id="galleries"><path d="{zone}"/></clipPath><path d="{zone}" fill="{PAPER}"/><g clip-path="url(#galleries)"><use href="#net" color="{INK}"/>{paint(PAPER, INK)}</g>'
    o += "".join(mark(t, p, "S", 21, INK, PAPER, .02, r, 6) for t, p, r in names) + mark("Chelsea", (1108, 985), "L", 74, INK, PAPER, -.005, 0, 12)
    # the places the 2018 sheet names on the map itself, in the serif; Fashion Institute of Technology, cut by its edge there, lies outside this one
    sites = [((748, 46), "Jacob K. Javits", "Convention Center"), ((580, 264), "West Side Yard"), ((300, 916), "Chelsea", "Waterside", "Park"), ((1256, 612), "James Farley", "Post Office"), ((183, 2134), "Whitney Museum", "of American Art")]
    o += "".join(mark(t, (x, y + 30 * i), "L", 28, INK, PAPER, .005, 0, 7) for (x, y), *ls in sites for i, t in enumerate(ls))
    o += f'<path d="M138 842H446" stroke="{INK}" stroke-width="9"/><path d="M138 842H446" stroke="{PAPER}" stroke-width="1.8"/>'
    o += "".join(mark(t, p, "X", 33, *((PAPER, INK) if t in solid | white else (INK, PAPER)), halo=0 if t in solid or t == "7" else 4) for t, p in spot.items())
    return f'<svg class="abs" style="left:0;top:{1100 - 2196 * k:.2f}px" width="{w}" height="{2196 * k:.2f}" viewBox="0 0 1354 2196"><clipPath id="sheet"><path d="M0 0H1354V2196H0z"/></clipPath><g clip-path="url(#sheet)">{o}</g></svg>'
def neighborhood():
    A, X, W, n, rows = 52, 590, 560, 0, ""
    for head, items in PLACES:
        rows += f'<div class="ph">{head}</div>'
        for a, b in items: n += 1; rows += f'<div class="pl"><b>{n}</b><span>{a}</span>{f"<i>{b}</i>" if b else ""}</div>'
    top = 1100 - 2196 * W / 1354
    return ("neighborhood", 850, 1100, False, f"""{big(A, 38, 107, "245 10th Avenue")}
<div class="abs" style="left:{A}px;top:150px;font-size:17px;line-height:22px" data-r>Neighborhood Points of Interest</div>
<i class="abs" style="left:0;top:{top:.2f}px;width:{W}px;height:{1100 - top:.2f}px;background:{INK}"></i>{chelsea(W)}
<div class="abs pp" style="left:{X}px;top:{top - 3:.0f}px;width:230px">{rows}</div>
<div class="abs pp" style="left:{X}px;top:1012px;width:230px"><div class="pl"><span data-s>Andrew Chung</span><i>Licensed Real Estate Salesperson</i><i>andrew.chung@compass.com</i><i>917.548.4255</i></div></div>""")

# ---------- Listing Advertising, the 2017 catalog of ad styles ----------
# Its opening and eight of its twenty-eight styles, 10 by 12 inches, one idea each. Words, names, prices and photographs are the catalog's;
# where a page there held stand-in captions only the place names are kept. Pictures: compass_photos.py la-
AGENTS = "Real estate agents affiliated with Compass are independent contractor sales associates and are not employees of Compass. Equal Housing Opportunity. Compass is a licensed real estate broker located at 90 Fifth Avenue, 3rd Fl. NY, NY 10011. All information furnished regarding property for sale or rent or regarding financing is from sources deemed reliable, but Compass makes no warranty or representation as to the accuracy thereof. All property information is presented subject to errors, omissions, price changes, changed property conditions, and withdrawal of the property from the market, without notice. To reach the Compass main office call 212.913.9058"
def legal(x, bottom, w, t=AGENTS): return f'<div class="abs lg" style="left:{x}px;bottom:{bottom}px;width:{w}px">{t}</div>'
def note(x, y, w, *t): return f'<div class="abs rv sm" style="left:{x}px;top:{y}px;width:{w}px"><span data-s>{t[0]}</span>{"".join("<br>" + v for v in t[1:])}</div>'
def mark(x, y, w=134): return f'<div class="abs" style="left:{x}px;top:{y}px">{logo(w)}</div>'
def catalog():
    say = ["Present both agents and their properties in their best light", "The systems strive to present options that allow any kind of agent and/or property to be highlighted.",
           "In general, we strive to allow quality photography to be highlighted by giving it room to breathe", "Dynamic design approach allows all of us to stand out in the market place; our ads look quite different than other brokerages.",
           "Ads are provided in a 10x12 inches format and will need to be resized to unique publication specs for your region."]
    d = lambda x, y, *t: f'<div class="abs rv sm in2" style="left:{x}px;top:{y}px;width:172px">{P(*t)}</div>'
    return ("ads-catalog", 1224, 792, True, f"""<div class="abs mid" style="left:0;top:330px;width:612px;font-size:62px;line-height:66px">Listing<br>Advertising</div>{vhair(612, 0, 792, PAPER)}
{vhair(816, 36, 720, SOFT)}{vhair(1008, 36, 720, SOFT)}{big(636, 30, 24, "The Compass<br>Approach", 1.12)}{d(828, 32, *say[:3])}{d(1020, 32, *say[3:])}
{line(1020, 740, "New national ad styles", 180, "sm")}<div class="abs" style="left:636px;top:738px">{logo(134)}</div>""")
# The ads after the catalog, set like plates and pages of an architecture book. All stand on three columns; each has its own structure
AC, AW = (36, 350.67, 665.33), 298.67
def nt(x, y, w, *t): return f'<div class="abs rv n15" style="left:{x}px;top:{y}px;width:{w}px"><span data-s>{t[0]}</span>{"".join("<br>" + v for v in t[1:])}</div>'
def mid(y, size, t, lh=1.06, x=0, w=1000): return f'<div class="abs mid" style="left:{x}px;top:{y}px;width:{w}px;font-size:{size}px;line-height:{lh};white-space:nowrap">{t}</div>'
def la_josh():  # a chapter opening: one centred line in an open page, the picture a band from edge to edge, the homes hung from it like captions
    home = lambda x, f, n, *t: shot(f, x, 922, AW if x < 600 else 1000 - x, 168) + nt(x, 1097, AW, n, " | ".join(t))
    return ("ads-josh", 1000, 1200, False, f"""{mid(116, 62, "Josh Goldstein<br>knows Hollywood")}{shot("la-josh", 0, 308, 1000, 598)}
{nt(36, 917, AW, "Josh Goldstein", "josh.goldstein@compass.com", "424.226.8069")}{mark(36, 1144)}
{home(AC[1], "la-ives", "8871 St Ives Drive", "$7,295,000", "3 Bed", "5 Bath", "4,830 sf")}{home(AC[2], "la-hollywood", "8381 Hollywood Boulevard", "$1,235,000", "3 Bed", "2 Bath", "1,552 sf")}""")
def la_anja():  # the homes as a strip of plates down the left edge, touching the portrait
    home = lambda i, f, n: shot(f, 0, i * 322, 400, 232) + nt(36, i * 322 + 237, 350, n, "$7,295,000", "3 Bed | 5 Bath | 4,830 sf")
    return ("ads-anja", 1000, 1200, False, f"""{home(0, "la-norris", "94 Norris Lane")}{home(1, "la-lumber", "311 Lumber Lane")}{home(2, "la-corwith", "63 Corwith Avenue")}{shot("la-anja", 400, 0, 600, 944)}
{big(428, 958, 46, "Anja Breden<br>knows Sag Harbor", 1.04)}{nt(36, 1078, 340, "Anja Breden", "631.237.8040", "anja@castyliving.com", "castyliving.com")}{legal(428, 38, 400)}{mark(850, 1144, 114)}""")
def la_commonwealth():  # a quiet title in the middle of the white, the room standing in the lower right corner, its facts in the slim column beside it
    return ("ads-commonwealth", 1000, 1200, False, f"""{mid(150, 62, "Scale and luxury<br>in city living.")}{shot("la-commonwealth", AC[1], 400, 1000 - AC[1], 800)}{vhair(AC[1], 0, 86)}{vhair(AC[1], 330, 70)}
{nt(36, 394, AW, "25 Commonwealth Avenue", "$18,950,000", "5 Bedrooms", "4 Bathrooms", "2 Half Bath", "7,554 square feet")}{nt(36, 540, AW, "Jeannemarie Conley", "617.312.3991", "jmc@compass.com")}{legal(36, 82, 286)}{mark(36, 1144)}""")
def la_barn():  # four columns ruled from the top of the sheet to its foot; the house stands across three of them
    law = "Compass is a licensed real estate brokerage that abides by Equal Housing Opportunity laws. Information is compiled from sources deemed reliable but is not guaranteed. All measurements and square footages are approximate. This is not intended to solicit property already listed. Compass is licensed as Compass Real Estate in DC and as Compass in Virginia and Maryland. 5471 Wisconsin Avenue, Suite 300, Chevy Chase, MD 20815 - 301.298.1001 | 1232 31st Street NW, Washington, DC 20007 - 202.448.9002 | 1313 14th Street NW, Washington, DC 20005 - 202.386.6330"
    return ("ads-barn", 1000, 1200, False, f"""{vhair(250, 0, 400)}{vhair(500, 0, 400)}{vhair(750, 0, 1200)}{shot("la-barn", 0, 400, 750, 800)}
{big(36, 28, 44, "10700<br>Red Barn<br>Lane", 1.04)}{nt(266, 32, 226, "Potomac, MD 20854", "6 Bed | 6 Full &amp; 6 Half Bath", "$5,000,000")}{nt(516, 32, 226, "Jill Schwartz", "@jschwartzgroup", "301.758.7224", "jill@compass.com")}
{mark(766, 38)}{legal(766, 38, 200, law)}""")
def la_east():  # the pictures touch, edge to edge, and the white strips under them carry the names
    H, S = 300, 40; home = lambda i, f, n: shot(f, i % 2 * 500, i // 2 * (H + S), 500, H) + line(i % 2 * 500 + 28, i // 2 * (H + S) + H + 7, n, 300, "sm")
    return ("ads-east-end", 1000, 1200, False, f"""{home(0, "la-east2", "Bridgehampton")}{home(1, "la-east5", "Water Mill")}{home(2, "la-east6", "Sagaponack")}{home(3, "la-east7", "Bridgehampton")}
{shot("la-east1", 0, 680, 500, 480)}{line(28, 1167, "Water Mill", 300, "sm")}{big(528, 706, 54, "Immerse yourself<br>in the natural<br>beauty of the<br>East End.", 1)}
{note(528, 940, 230, "New York City", "Washington, DC", "Miami", "Boston &amp; Cambridge", "The Hamptons").replace("<span data-s>", "<span data-r>")}{note(764, 940, 230, "Los Angeles", "Santa Barbara &amp; Montecito", "Aspen", "San Francisco Bay Area").replace("<span data-s>", "<span data-r>")}
{mark(528, 1054)}{legal(528, 40, 444)}""")
def la_dc():  # a chequerboard: picture and text change sides from row to row, the text squares as open as the rooms
    it = [("la-dc1", "Massachusetts Avenue Heights", "3120 Woodland<br>Drive NW", ("$6,999,000", "6 Bedroom", "6.5 Bath"), ("Daniel Hynes", "202.841.1694", "daniel@compass.com")),
          ("la-dc2", "Columbia Heights", "1239 Kenyon<br>Street NW", ("$1,579,000", "6 Bedroom", "5 Bath"), ("The Mandy &amp; David Team", "202.425.6417", "mandyanddavid@compass.com")),
          ("la-dc3", "Georgetown", "3329 Prospect<br>Street NW #4", ("$3,290,000", "2 Bedroom", "2 Bath"), ("Patrick Chauvin", "202.256.9595", "chauvinhouse@compass.com")),
          ("la-dc4", "Georgetown", "4054 52nd<br>Terrace NW", ("$3,290,000", "2 Bedroom", "2 Bath"), ("Morrell-Roth Team", "202.728.9500", "mrteam@compass.com"))]
    o, H = "", 246
    for i, (f, hood, a, b, c) in enumerate(it):
        y, l = 118 + H * i, i % 2 * 500; x = 500 - l + (28 if l == 0 else 36)
        o += shot(f, l, y, 500, H) + line(x, y + 12, hood, 400, "n15") + big(x, y + 32, 38, a, 1.06) + nt(x, y + H - 74, 130, *b) + nt(x + 144, y + H - 74, 290, *c)
    return ("ads-dc", 1000, 1200, False, f"""{big(36, 28, 50, "A Collection of DC’s Finest Homes", 1.06)}{o}{line(36, 1110, "Logan Circle | Capitol Hill<br>Chevy Chase | Georgetown", 300, "n15")}{mark(36, 1161, 114)}{legal(528, 28, 436)}""")
def la_reservoir():  # a page of running text with its figures: columns of different depth, one picture in the column, one across two
    return ("ads-reservoir", 1000, 1200, False, f"""{shot("la-res2", 0, 0, AC[2] - 16, 780)}{big(AC[2], 28, 40, "57 Reservoir<br>Street<br>West<br>Cambridge", 1.06)}
<div class="abs tx bk b17" style="left:{AC[2]}px;top:480px;width:{AW}px">{P("This upper level duplex with its private entry is flooded with light from abundant windows and skylights, and the semi-open floor plan makes this home perfect for entertaining.")}</div>
{shot("la-res1", AC[2], 662, 1000 - AC[2], 538)}{nt(AC[1], 796, 280, "$1,595,000", "3 Bedrooms", "2 Bathrooms", "1,661 square feet")}{nt(36, 796, 280, "Bonny Lamb", "617.312.3991", "bonny.lamb@compass.com")}{legal(AC[1], 38, 286)}{mark(36, 1144)}""")
def la_glen():  # columns of text standing on the picture, each a storey lower than the one before
    text = "Located on a quiet cul-de-sac street and only a mile to a world class ocean beach this south-of-the-highway modernist gem is a terrific value. All modern systems and world class architecture complete this timeless modern dream house that is in pristine move-in condition and ready for summer! Survey &amp; floor plans available upon request."
    up = lambda x, inner: f'<div class="abs" style="left:{x}px;bottom:660px;width:{AW}px">{inner}</div>'
    rel = lambda *t: f'<div class="rv n15"><span data-s>{t[0]}</span>{"".join("<br>" + v for v in t[1:])}</div>'
    return ("ads-glen-oak", 1000, 1200, True, f"""{shot("la-glen", 0, 552, 1000, 648)}{big(36, 28, 62, "7 Glen Oak<br>Court", 1.04)}{mark(830, 38)}
{up(36, f'<div class="tx bk b17">{P(text)}</div>')}{up(AC[1], rel("Wainscott", "$2,995,000", "5 Bedrooms", "6.5 Bathrooms", "3,800 square feet"))}{up(AC[2], rel("Bryan Midlam", "917.312.3991", "bmidlam@compass.com") + '<div style="height:20px"></div>' + rel("Vanessa Mothes", "631.365.9970", "vmothes@compass.com"))}
{legal(AC[1], 0, 0).replace("bottom:0px;width:0px", f"top:92px;width:{1000 - 36 - AC[1]:.0f}px")}""")
# ---------- Compass DC, By the Numbers ----------
# The magazine page redrawn flat from its photograph (assets/compass/guide/numbers-2000.webp). A bar is a row of needles that can be counted: one
# needle is one unit, a part of a unit is a shorter needle, and a fall leans the other way. The third chart's title is outside
# the photograph, so it carries the dates its footnote gives. Footnote words that cannot be read in the photograph are left out.
SHARE = [("Compass", 12.2), ("L&F", 12), ("TTR", 11.7), ("WFP", 11), ("Keller Williams", 6.5), ("Coldwell Banker", 5.5)]
DAYS = [("Compass", 22), ("L&F", 47), ("Coldwell Banker", 50), ("WFP", 56), ("TTR", 57)]
GROWTH = [("Compass", 41.8), ("WFP", 17.8), ("Redfin", 15.3), ("TTR", 13), ("Keller Williams", -3.7), ("Coldwell Banker", -5), ("L&F", -5.1)]
def tally(x, y, w, head, rows, unit, lo, hi, ticks, suf, dy=33):
    """A chart: names at the left, needles from zero, the value where they stop, the scale of the original underneath."""
    N, H = 104, 17; k = (w - N - 62) / (hi - lo); x0 = N - lo * k; o = f'<div class="abs hd" style="left:{x}px;top:{y - 22 * head.count("<br>")}px">{head}</div>'; d = {0: "", 1: ""}; top = y + 46
    for i, (name, v) in enumerate(rows):
        b, me, sg = i * dy + H, name == "Compass", 1 if v >= 0 else -1; n = abs(v) / unit; full = int(n + 1e-6)
        for j in range(full + (n - full > 1e-6)):
            f = min(1, n - j); px = x0 + sg * (j + .5) * unit * k
            d[me] += f"M{px - sg * 4 :.2f} {b}L{px - sg * 4 + sg * 8 * f:.2f} {b - H * f:.2f}"
        val = f"{v:g}{suf}".replace("-", "−"); vx = x + (x0 + max(v, 0) * k + 9)
        c = " me" if me else ""
        o += f'<div class="abs nl{c}" style="left:{x}px;top:{top + b - 15}px">{esc(name)}</div><div class="abs nv{c}" style="left:{vx:.1f}px;top:{top + b - (28 if me else 15)}px">{val}</div>'
    h = len(rows) * dy + 4
    ax = f"M{x0 + lo * k:.2f} {h}H{x0 + hi * k:.2f}" + "".join(f"M{x0 + t * k:.2f} {h}v4" for t in ticks)
    o += "".join(f'<div class="abs nt" style="left:{x + x0 + t * k - 20:.1f}px;top:{top + h + 6}px">{t}{suf}</div>' for t in ticks)
    return o + (f'<svg class="abs" style="left:{x}px;top:{top}px" width="{w}" height="{h + 6}" viewBox="0 0 {w} {h + 6}"><path d="{d[0]}" stroke="currentColor" stroke-width=".8"/>'
                f'<path d="{d[1]}" stroke="currentColor" stroke-width="2.7"/><path d="{ax}" stroke="currentColor" stroke-width=".5"/></svg>')
def numbers():
    return ("by-the-numbers", 1224, 792, True, f"""<div class="abs" style="left:{36 - ink("L", "C", 34):.2f}px;top:34px;font-size:34px;line-height:1.1">Compass DC</div>
<div class="abs" style="left:{36 - ink("M", "B", 76):.2f}px;top:70px;font-size:76px;line-height:1.05;white-space:nowrap" data-m>By the Numbers</div>
<div class="abs" style="left:36px;top:184px;font-size:17px;line-height:22px" data-s>Compass agents expertly navigate the city’s luxury landscape,<br>selling more real estate in less time than any other local brokerage.</div>
{tally(36, 434, 540, "Washington, DC Market Share By Volume*", SHARE, .2, 0, 15, (0, 3, 6, 9, 12, 15), "%")}
{tally(648, 40, 540, "1/1/17–9/30/17 vs. 1/1/16–9/30/16**", GROWTH, 1, -10, 50, (0, 10, 20, 30, 40, 50), "%")}
{tally(648, 434, 540, "Days on Market for Homes Priced<br>$1.5 Million and Above***", DAYS, 1, 0, 60, (0, 10, 20, 30, 40, 50, 60), "")}
<div class="abs nf" style="left:36px;top:736px;width:540px">*For the duration of Q3 2017 **1/1/17–9/30/17 vs. 1/1/16–9/30/16 ***Between 1/1 and 9/30 2017</div>
<div class="abs nf" style="left:648px;top:736px;width:540px">Compass is a licensed real estate brokerage that abides by Equal Housing Opportunity laws. All material presented herein is intended for informational purposes only. All measurements and square footages are approximate. This is not intended to solicit property already listed.</div>""")

# Two more settings of the numbers. In the first the same figures are drawn as a building: the market as a plan, a room's area being the share it holds,
# measured to the middle of its walls (what the source leaves unnamed stays an open court, a dot to every hundredth); the days as an
# elevation of one floor a day; the growth as a section through the ground, one floor a per cent. Compass is solid black.
def plan(x, y, S):
    v = dict(SHARE); a = (v["Compass"] + v["L&F"] + v["TTR"]) / 100; w = (v["WFP"] + v["Keller Williams"] + v["Coldwell Banker"]) / (100 - a * 100); R = []; X = 0
    for n in ("Compass", "L&F", "TTR"): R.append((n, X, 0, v[n] / 100 / a, a)); X += v[n] / 100 / a
    h = v["WFP"] / 100 / w; R.append(("WFP", 1 - w, a, w, h)); q = 1 - a - h; k = v["Keller Williams"] / 100 / q
    R += [("Keller Williams", 1 - w, a + h, k, q), ("Coldwell Banker", 1 - w + k, a + h, w - k, q)]; T = 5; o = t = ""
    rect = lambda a, b, c, d, e: f"M{a * S + e:.2f} {b * S + e:.2f}h{c * S - 2 * e:.2f}v{d * S - 2 * e:.2f}h{-c * S + 2 * e:.2f}Z"
    o += f'<path d="{rect(0, 0, 1, 1, -T / 2)}" stroke="currentColor" stroke-width=".9"/>' + f'<path d="{"".join(rect(*r[1:], T / 2) for r in R[1:])}{rect(0, a, 1 - w, 1 - a, T / 2)}" stroke="currentColor" stroke-width=".9"/>'
    o += "".join(f'<circle cx="{(i + .5) * S / 10:.1f}" cy="{(j + .5) * S / 10:.1f}" r="1.1" fill="currentColor"/>' for i in range(10) for j in range(10) if (i + .5) / 10 < 1 - w - .02 and (j + .5) / 10 > a + .02)
    for n, l, u, *_ in R:
        me = n == "Compass"; t += f'<div class="abs pr{" inv" if me else ""}" style="left:{x + l * S + 11:.1f}px;top:{y + u * S + 7:.1f}px">{esc(n).replace(" ", "<br>")}<br><span>{v[n]:g}%</span></div>'
    room = f'<i class="abs" style="left:{x + T / 2:.2f}px;top:{y + T / 2:.2f}px;width:{R[0][3] * S - T:.2f}px;height:{a * S - T:.2f}px;background:#000"></i>'
    return room + f'<svg class="abs" style="left:{x}px;top:{y}px" width="{S}" height="{S}" viewBox="0 0 {S} {S}" overflow="visible">{o}</svg>' + t
def towers(x, ground, w, rows, u, suf, gap):
    """Every storey is one unit, a part of a unit a lower storey; below nought the storeys go into the ground."""
    n = len(rows); B = (w - gap * (n - 1)) / n; o = f'<path d="M0 0H{w}" stroke="currentColor" stroke-width=".9"/>'; t = ""
    for i, (name, v) in enumerate(rows):
        l, h, me = i * (B + gap), v * u, name == "Compass"
        o += f'<path d="M{l:.2f} 0V{-h:.2f}h{B:.2f}V0"' + (' fill="currentColor"/>' if me else ' stroke="currentColor" stroke-width=".9"/>')
        if not me: o += '<path d="' + "".join(f"M{l:.2f} {-(j if v > 0 else -j) * u:.2f}h{B:.2f}" for j in range(1, math.ceil(abs(v)))) + '" stroke="currentColor" stroke-width=".45"/>'
        t += f'<div class="abs pr" style="left:{x + l:.1f}px;top:{ground - max(h, 0) - 17:.1f}px">{f"{v:g}".replace("-", "−")}{suf}</div><div class="abs pr" style="left:{x + l:.1f}px;top:{ground - min(h, 0) + 4:.1f}px">{esc(name).replace(" ", "<br>")}</div>'
    return f'<svg class="abs" style="left:{x}px;top:{ground}px" width="{w}" height="2" viewBox="0 0 {w} 2" overflow="visible">{o}</svg>' + t
def numbers_plan():
    hd = lambda x, y, t: f'<div class="abs pr sb" style="left:{x}px;top:{y}px">{t}</div>'
    return ("numbers-plan", 1224, 792, False, f"""{big(36, 28, 38, "Compass DC<br>By the Numbers", 1.04)}{vhair(612, 0, 792)}
<div class="abs tx bk b12" style="left:314px;top:32px;width:262px">{P("Compass agents expertly navigate the city’s luxury landscape, selling more real estate in less time than any other local brokerage.")}</div>
{hd(36, 158, "Washington, DC Market Share By Volume*")}{plan(38.5, 184, 535)}
{hd(648, 32, "Days on Market for Homes Priced<br>$1.5 Million and Above***")}{towers(648, 330, 540, DAYS, 4, "", 18)}
{hd(648, 404, "1/1/17–9/30/17 vs. 1/1/16–9/30/16**")}{towers(648, 640, 540, GROWTH, 4, "%", 12)}
<div class="abs nf" style="left:36px;top:744px;width:540px">*For the duration of Q3 2017 **1/1/17–9/30/17 vs. 1/1/16–9/30/16 ***Between 1/1 and 9/30 2017</div>
<div class="abs nf" style="left:648px;top:733px;width:540px">Compass is a licensed real estate brokerage that abides by Equal Housing Opportunity laws. All material presented herein is intended for informational purposes only. All measurements and square footages are approximate. This is not intended to solicit property already listed.</div>""")
# The call-out stats of the style guide, its own figures and words: six of them as a table of contents, two as columns of different height
REACH = [("3", "Compass offices in Back Bay,<br>Cambridge, and Chestnut Hill"), ("30", "Compass locations nationwide"), ("90", "Top-producing local agents"), ("1,400+", "Compass agents coast to coast"), ("$900M+", "Total yearly sales volume<br>in Greater Boston"), ("$4.5B", "Value of Compass exclusives<br>nationwide as of Q4 2016")]
# the stats sheet is set apart, by itself: compass_stats.py
F = compass_type.FONTS
FONTS = {"L": "CompassSerif-Regular.ttf", "B": "CompassSerif-SemiBold.ttf", "M": "CompassSans-Medium.ttf", "S": "CompassSans-Bold.ttf", "R": "CompassSans-Regular.ttf", "X": "CompassSans-Bold.ttf", "O": "CompassSans-Bold.ttf"}
RISE = {"L": (1.036, .23), "B": (1.043, .24), "R": (.965, .257)}  # the line box the sheets were laid out on, above and below the baseline
def rise(k): return RISE.get(k, (.973, .257))
def face(k): return F + FONTS[k]
CSS = "".join(f'@font-face{{font-family:{k};src:url("file://{face(k)}");ascent-override:{rise(k)[0] * 100:.1f}%;descent-override:{rise(k)[1] * 100:.1f}%;line-gap-override:0%}}' for k in FONTS) + f"""[data-s]{{font-family:S}}[data-m]{{font-family:M}}[data-r]{{font-family:R}}
*{{box-sizing:border-box;margin:0;padding:0}}html,body{{background:#fff}}body{{position:relative;overflow:hidden;font-family:L;color:{INK};font-kerning:normal;font-variant-ligatures:none}}
body.pc{{background:{PAPER}}}body.dk{{background:{INK};color:{PAPER}}}
.abs{{position:absolute}}.c{{left:0;right:0;text-align:center}}.c .logo{{display:inline-block;vertical-align:top}}.b{{display:block}}.tw,.say{{font-family:B;font-weight:400}}h5{{font-family:S;font-weight:400}}h4{{font-family:X;font-weight:400}}.logo{{display:block}}
.sp{{position:absolute;left:0;top:0;width:1224px;height:792px;background:{PAPER};display:flex}}.pg{{position:relative;width:612px;height:792px}}
.fo{{position:absolute;bottom:26px;display:flex;gap:14px;font-size:9.5px;line-height:11.4px}}.lt .fo{{left:36px}}.fo span+span{{font-family:B}}.rt .fo{{right:36px;flex-direction:row-reverse}}
.col{{position:absolute;top:32px;bottom:52px;display:flex;flex-direction:column}}h4{{font-size:17px;line-height:19px;margin-bottom:3px;white-space:nowrap}}
.tx{{font-size:9.5px;line-height:11.4px;text-align:left}}.tx p+p,.in p+p{{text-indent:14px}}.tx p.l{{margin-top:11.4px;text-indent:0}}.ft{{margin-top:auto;font-size:9.5px;line-height:11.4px}}h5{{font-size:9.5px;line-height:11.4px}}
.cap{{font-size:9.5px;line-height:11.4px}}.cap b{{display:block;font-family:B;font-weight:400}}.cap b.no{{font-family:X;font-size:17px;line-height:19px}}.cap b.ol{{font-family:O;font-size:24px;line-height:27px}}.cap b.no:empty{{display:none}}.in{{margin-top:5.7px}}.cap .sm,.tx.sm{{font-size:7px;line-height:8.6px}}.cap .sm{{margin-top:5.7px}}
.mk{{margin-bottom:11px}}.mr{{display:flex;align-items:center;height:11.4px;white-space:nowrap}}.mr span{{width:62px}}.mr i{{height:3px;background:#a6a6a6}}
.ax b{{position:relative;width:108px;height:4px;border-top:.5px solid {INK};font-weight:400}}.ax{{height:25px;align-items:flex-start;margin-top:-3px}}.ax u{{position:absolute;top:3px;transform:translateX(-50%);text-decoration:none;font-size:7px;line-height:9px}}
.mc{{left:36px;bottom:226px;font-size:9.5px;line-height:11.4px}}
.sc{{position:absolute;top:32px;width:256px}}.sc h4{{margin-bottom:6px}}.key{{font-size:9.5px;line-height:11.4px;margin-bottom:12px}}.key i{{display:inline-block;margin:0 4px 0 12px}}.key .k1{{margin-left:0}}.k1{{width:2.1px;height:8px;background:#a6a6a6;vertical-align:-1px}}.k2{{width:12px;height:1px;background:{INK};vertical-align:2.5px}}
.sr{{margin-bottom:27px}}.sr h5{{margin-bottom:5px}}.sr svg{{display:block;margin-left:27px}}.hd{{font-family:S;font-size:17px;line-height:22px;white-space:nowrap}}.nl,.nv,.nt,.nf{{font-family:R;white-space:nowrap}}.nl,.nv{{font-size:11.5px;line-height:18px}}.nl.me{{font-family:S}}.nv.me{{font-family:S;font-size:34px;line-height:36px}}
.nt{{width:40px;text-align:center;font-size:8px;line-height:11px}}.nf{{font-size:8px;line-height:10.6px;white-space:normal}}
.mp{{font-family:R;font-size:9.6px;line-height:13px}}.mp b{{display:block;font-family:S;font-weight:400;white-space:nowrap}}.mn+p{{white-space:nowrap}}.mp .tx,.mf{{font-family:R;font-size:9.6px;line-height:13px}}.mp .tx{{margin-top:6.5px}}.ma .tx{{margin-top:0}}.mh{{font-family:L;font-size:40px;line-height:44px;margin:-6px 0 8px;white-space:nowrap}}
.mo,.pg1{{white-space:nowrap}}.pg1.nm{{font-family:S}}.mp.pg1.pr{{text-align:right;font-size:9.6px;line-height:13px}}.mc2{{font-family:S;font-size:7.4px;line-height:10px;white-space:nowrap}}.mc2.sm{{font-family:R;font-size:7.4px}}.mc2.mid{{text-align:center}}.rv.n15{{font-size:15px;line-height:20px}}.tx.b17{{font-size:16px;line-height:20.8px}}.mc2.rt,.mc2.rt3{{text-align:right}}
.hn{{font-family:L;white-space:nowrap}}.hs,.hf{{font-family:R;font-size:9.5px;line-height:12px;white-space:nowrap}}.hs b{{display:block;font-family:L;font-weight:400;font-size:17px;line-height:20px;margin-bottom:2px}}.hf{{bottom:26px;display:flex;gap:14px}}
.mn{{font-family:L;font-size:14.8px;line-height:19px}}.ml{{font-size:9.6px;line-height:13px}}.ml p.l{{margin:0}}.ml .ast{{display:block}}.mt{{font-size:86px;line-height:82px;white-space:nowrap}}.tx.mf{{font-size:7.4px;line-height:9.4px}}
.rv{{font-family:R;font-size:17px;line-height:24px;text-wrap:pretty}}.rv.r{{text-align:right}}.rv.bio p+p{{text-indent:17px}}.rv.sm{{font-size:13px;line-height:17px}}.rv.sm p+p{{text-indent:13px}}
.lg{{font-family:R;font-size:8.2px;line-height:10.4px;text-wrap:pretty}}
.pp{{font-family:R;font-size:10.6px;line-height:12.6px}}.ph{{font-family:B;margin:12.6px 0 5px 34px}}.ph:first-child{{margin-top:0}}.pl{{position:relative;padding-left:34px}}.pl b{{position:absolute;left:0;top:0;width:15px;text-align:right;font-family:R;font-weight:400}}.pl i{{display:block;font-style:normal;padding-left:14px}}
.tx,.cap,.fo,.ft,.key,.mk,.mc,.ml{{font-family:R}}.fo span+span,.cap b,.ph{{font-family:S}}
.tx.bk{{font-size:15px;line-height:19.5px}}.tx.bk p+p{{text-indent:18px}}.tx.b14{{font-size:14px;line-height:18.2px}}.tx.bk p.l{{margin:0}}.tx.bk p.l+p{{text-indent:0}}h6{{font-family:S;font-weight:400;font-size:14px;line-height:18.2px;text-align:center}}.tx.rg p+p,.tx.rg.go p{{text-indent:42px}}.tx.bk.of{{font-size:12.75px;line-height:15px}}.tx.bk.of p+p{{text-indent:12.75px}}.tx.bk.of p.l,.tx.bk.of p.l+p{{text-indent:0}}.tx.sb,.pr.sb{{font-family:S}}.pr{{font-family:R;font-size:11.5px;line-height:14px;white-space:nowrap}}.pr.inv{{color:#fff}}.tx.b12{{font-size:12.5px;line-height:16px}}.mid{{text-align:center}}.rv.in2 p+p{{margin-top:17px;text-indent:0}}
.sr text{{font-family:R;font-size:7px;fill:{INK}}}
"""
def sheets(): return [sale(1), sale(0), sale_new(1), sale_new(0), card_name(), card_news(), broker_logo(), broker_title(), ad(), billboard(), brochure(), brochure_back(), brochure_inside(), erez(), erez_back(), report_cover(), letter(), figures(), listings(), sold(), mailer(), reverse(), numbers(), numbers_plan(), neighborhood(), catalog(), la_josh(), la_anja(), la_commonwealth(), la_barn(), la_east(), la_dc(), la_reservoir(), la_glen()]

# ---------- layout to outlines ----------
# The sheets are laid out by a browser and saved as vector: every letter becomes an outline from the font file, as in the style
# guide section, so no font is served and the pieces stay sharp at any size. layout() writes a page for the mockup server
# (_mockup/serve.py), which posts back where each letter fell; outline() turns that into assets/compass/print/*.svg.
MOCK = os.path.join(HERE, "_mockup")
# Letter and word spacing: the smaller the type the more air between letters, the larger the
# tighter; capitals always opened; word gaps kept small; narrow columns ragged, since justifying them tears holes. The amounts are ours,
# set by eye from the printed size in points (PT is points per layout pixel on each sheet).
PT = {"card-name": .271, "card-news": .271, "billboard": 2.88, "sale-black": .52, "sale-white": .52, "sale-new-black": .68, "sale-new-white": .68, "ad": .72, "numbers-plan": .72, "brochure": .72, "erez": .72, "brochure-back": .72, "brochure-inside": .72, "erez-back": .72, "neighborhood": .72} | {k: .72 for k in ("ads-catalog", "ads-josh", "ads-anja", "ads-commonwealth", "ads-barn", "ads-east-end", "ads-dc", "ads-reservoir", "ads-glen-oak")}
# The brochure inside follows Hochuli, Detail in Typography, to the letter: at reading size the face keeps the fit it was drawn with, larger type
# closes gradually, and a word space is a quarter of the body, a little less when large.
# a telephone number is opened a little, as the font draws its figures and points close together
TRACK = r"""for(const b of document.querySelectorAll('.sheet')){{const w=document.createTreeWalker(b,NodeFilter.SHOW_TEXT),T=[];let n;while(n=w.nextNode())if(/\d{3}\.\d{3}\.\d{4}/.test(n.data)&&!n.parentElement.closest('svg,.tx'))T.push(n);
for(const n of T){const f=document.createDocumentFragment();for(const t of n.data.split(/(\d{3}\.\d{3}\.\d{4})/))if(/^\d{3}\./.test(t)){const e=document.createElement('span');e.dataset.tel='';e.textContent=t;f.append(e);}else f.append(t);n.replaceWith(f);}}
const w=document.createTreeWalker(b,NodeFilter.SHOW_TEXT),E=new Set();let n;while(n=w.nextNode())if(n.data.trim())E.add(n.parentElement);
for(const e of E){const c=getComputedStyle(e),f=c.fontFamily[0],p=parseFloat(c.fontSize)*b.dataset.pt,t=e.textContent;let k,w;
{k=p<14?.026*Math.min(1,Math.log2(14/p)):-.011*Math.log2(p/14);k=Math.max(k,-.028);if('LB'.includes(f)&&p<14)k+=.008;if('tel' in e.dataset)k+=.035;w=p<14?-.02:-.01;}
if(b.id=='brochure-inside'){k=p<=12?0:-.012*Math.log2(p/12);w=(p<=16?.25:.225)-{R:.3,M:.281,S:.268,L:.225}[f]-k;}
e.style.letterSpacing=k.toFixed(4)+'em';e.style.wordSpacing=w+'em';}}"""
# Columns set as a compositor would (justified in the report, ragged in the mailer, whose measure is too narrow to justify): every way of breaking the paragraph is weighed at once, words divide at dictionary
# points, and what is left over on a line is shared between word gaps and, by a hair, the letters, so no line tears open.
JUST = "const HY=" + json.dumps(DATA["hyphens"]) + r""";
for(const e of document.querySelectorAll('.mo p')){const a=document.createRange();a.selectNodeContents(e);const d=a.getBoundingClientRect().width-e.parentElement.clientWidth;if(d>0&&d<8)e.style.letterSpacing=parseFloat(getComputedStyle(e).letterSpacing)-(d+.5)/e.textContent.length+'px';}
for(const p of document.querySelectorAll('.tx p:not(.l)')){const c=getComputedStyle(p),fs=parseFloat(c.fontSize),W=p.clientWidth,ls=parseFloat(c.letterSpacing)||0,ws=parseFloat(c.wordSpacing)||0,ind=parseFloat(c.textIndent)||0,rag=!!p.closest('.mp,.ml,.mf,.rg'),nh=!p.closest('[id^=report]')/* words stay whole everywhere but in the old report */;
const x=document.createElement('canvas').getContext('2d');x.font=c.fontSize+' '+c.fontFamily;x.fontKerning='normal';const M=t=>x.measureText(t).width+t.length*ls+(t.split(/[ \u00a0]/).length-1)*ws;
const t=p.textContent.replace(/[ \n]+/g,' ').replace(/ \| /g,'\u00a0| ').trim(),B=[[0,0]];
for(const m of t.matchAll(/ |[a-z]-(?=[a-z])|[a-z]{5,}/g)){if(m[0]==' ')B.push([m.index,1]);else if(nh)continue;else if(m[0][1]=='-')B.push([m.index+2,2]);else for(const h of rag&&/[A-Z]/.test(t[m.index-1]||'')?[]:HY[m[0]]||[])if(m[0].length-h>2)B.push([m.index+h,3]);}
B.push([t.length,4]);B.sort((a,b)=>a[0]-b[0]);const best=[{k:0,from:-1}];
for(let j=1;j<B.length;j++){best[j]={k:1e18};for(let i=j-1;i>=0;i--){if(best[i].k>=1e18)continue;
const s=t.slice(B[i][0]+(B[i][1]==1?1:0),B[j][0])+(B[j][1]==3?'-':''),w=M(s)-ls+(i?0:ind),sl=W-w,n=s.split(/[ \u00a0]/).length-1,g=s.length-1;if(w>W*(rag?1.0005:1.06))break;
let r=sl>=0?sl/(n*fs*.11+g*fs*.010+.01):sl/(n*fs*.045+g*fs*.006+.01);const end=B[j][1]==4;if(end&&sl>=0)r=0;if(r<-1)continue;if(rag&&r)r=Math.max(0,sl/W-.02)/.16;
let k=(1+100*Math.abs(r)**3)**2+(B[j][1]==3?rag?9000:2500:rag&&B[j][1]==2?6000:0)+(B[j][1]==3&&B[i][1]==3?6000:0)+(end&&(s.length<8||i&&!s.includes(' '))?1e7:end&&s.length<12?90000:0);
if(best[i].k+k<best[j].k)best[j]={k:best[i].k+k,from:i,s,sl,n,g,r,end};}}
const L=[];for(let j=B.length-1;j>0;j=best[j].from)L.unshift(best[j]);p.textContent='';p.style.textIndent=0;
L.forEach((l,i)=>{const e=document.createElement('span');e.textContent=l.s;const v=rag||l.end&&l.sl>=0?0:Math.max(-1,Math.min(1.6,l.r))*fs*(l.r>=0?.010:.006),q=rag||l.end&&l.sl>=0?0:(l.sl-v*l.g)/(l.n||1);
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
b.querySelectorAll('img').forEach(i=>{const q=i.getBoundingClientRect();im.push([i.src.split('/').pop(),q.left-o.left,q.top-o.top,q.width,q.height,parseFloat(getComputedStyle(i).objectPosition.split(' ')[1])/100]);});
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

def outline(*only):
    import base64, io
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.ttLib import TTFont
    from PIL import Image
    J = json.load(open(os.path.join(MOCK, "out/cprint-layout.png"))); os.makedirs(DST, exist_ok=True)
    ft = {k: TTFont(face(k)) for k in FONTS}; em = {k: v["head"].unitsPerEm for k, v in ft.items()}; gs = {k: v.getGlyphSet() for k, v in ft.items()}
    r2 = lambda v: f"{v:.2f}".rstrip("0").rstrip(".") or "0"
    for name, w, h, dark, _ in sheets():
        if only and name not in only: continue
        L = J[name]; cls = kind(name, dark); fg, bg = (PAPER, INK) if cls == "dk" else (INK, PAPER if cls else "#fff")
        defs, runs = {}, {}
        slabs = [r for r in L["r"] if cls != "dk" and r[4] == "rgb(0, 0, 0)" and min(r[2:4]) > 100]  # a panel printed black inside a white sheet
        for c in L["g"]:
            ch, x, y, f, s = c[:5]; f = f if f in ft else "L"
            if len(c) < 6: y += round(rise(f)[0] * s)
            gn = ft[f].getBestCmap()[ord(ch)]; gid = f"{f}{ord(ch):x}"
            if gid not in defs:
                p = SVGPathPen(gs[f], lambda v: str(round(v))); gs[f][gn].draw(p); defs[gid] = p.getCommands()
            runs.setdefault((s, round(y, 2), em[f], any(a <= x < a + p and b <= y < b + q for a, b, p, q, _ in slabs)), []).append((x, gid))
        o = f'<rect width="{w}" height="{h}" fill="{bg}"/>' + "".join(f'<rect x="{r2(x)}" y="{r2(y)}" width="{r2(a)}" height="{r2(b)}"/>' for x, y, a, b, _ in slabs)
        for src, x, y, a, b, v in L["im"]:
            im = Image.open(f"{SRC}/graded/{src}").convert("RGB"); W, H = im.size; t = a / b
            cw, chh = (W, W / t) if W / H < t else (H * t, H)
            im = im.crop((round((W - cw) / 2), round((H - chh) * v), round((W + cw) / 2), round((H - chh) * v + chh)))
            m = min(1, a * 3.2 / im.width); im = im.resize((round(im.width * m), round(im.height * m)), Image.LANCZOS)
            bf = io.BytesIO(); im.save(bf, "WEBP", quality=84, method=6)
            o += f'<image x="{r2(x)}" y="{r2(y)}" width="{r2(a)}" height="{r2(b)}" preserveAspectRatio="none" href="data:image/webp;base64,{base64.b64encode(bf.getvalue()).decode()}"/>'
        for x, y, a, b, c in (r for r in L["r"] if r not in slabs): o += f'<rect x="{r2(x)}" y="{r2(y)}" width="{r2(a)}" height="{r2(b)}" fill="{c}"/>'
        for x, y, a, b, vb, inner in L["sv"]: o += f'<svg x="{r2(x)}" y="{r2(y)}" width="{r2(a)}" height="{r2(b)}" viewBox="{vb}" overflow="visible" fill="none" color="{fg}">{inner}</svg>'
        for (s, y, u, inv), gl in runs.items():
            k = s / u; o += f'<g transform="translate(0 {r2(y)}) scale({k:.6f} -{k:.6f})"{f" fill={chr(34)}{PAPER}{chr(34)}" if inv else ""}>' + "".join(f'<use href="#{g}" x="{round(x / k)}"/>' for x, g in gl) + "</g>"
        d = "".join(f'<path id="{k}" d="{v}"' + (f' fill="none" stroke="{fg}" stroke-width="22"' if k[0] == "O" else "") + "/>" for k, v in defs.items())
        open(f"{DST}/{name}.svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="{fg}"><defs>{d}</defs>{o}</svg>')
        print(name, w, h, os.path.getsize(f"{DST}/{name}.svg") // 1024, "KB")
# ---------- Polina's own 2018 ads ----------
# As they stand in the Campaign Style Guide, from the outlines compass_guide.py uses. ad() and billboard() above are later settings, off the page.
ORIGINALS = {"ad-original": ("print", False), "billboard-original": ("billboards", True)}
def original(key, dark, ground=True):
    J = json.load(open(os.path.join(HERE, "compass_outlines.json"))); a = J["ads"][key]; fg, bg = (PAPER, INK) if dark else (INK, PAPER); L = a["L"] / 2; o = ""
    d = "".join(f"M{x - L * math.cos(t):.2f} {y - L * math.sin(t):.2f}L{x + L * math.cos(t):.2f} {y + L * math.sin(t):.2f}" for x, y, t in ((x, y, math.radians(t)) for x, y, t in a["segs"]))
    for n, b in a["place"].items():
        q = J["pieces"][n]; k = (b[2] - b[0]) / (q["o"][2] - q["o"][0])
        o += f'<path transform="translate({b[0] - q["o"][0] * k:.2f} {b[1] - q["o"][1] * k:.2f}) scale({k:.5f})" d="{q["d"]}" fill="{fg}" fill-rule="evenodd"/>'
    w, h = a["w"], a["h"]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">' + (f'<rect width="{w}" height="{h}" fill="{bg}"/>' if ground else "")
            + f'<path d="{d}" fill="none" stroke="{fg}" stroke-width="{a["B"]}"/>{o}</svg>')
def originals():
    for n, (key, dark) in ORIGINALS.items(): open(f"{DST}/{n}.svg", "w").write(original(key, dark))
# ---------- the section on the page ----------
# Rows of (piece, caption, note at the right); a number is an original figure. Captions: client, dash, title, in
# plain black at the left. No years: the project is dated once at the top. The Market Report is shown flat, page by page (compass_capture.py makes it as a printed thing).
ROWS = [("is-tall", ("sale-new-black", "For Sale card"), ("sale-new-white", "For Sale card")),
        ("", ("card-name", "Business card"), ("card-news", "Announcement card")), ("", ("broker-logo", "Broker cover"), ("broker-title", "Broker cover")),
        ("cp-free", ("ad-original", "Print ad"), ("billboard-original", "Billboard")), ("cp-turn", ("brochure", "Brochure, Compass and you")), ("cp-spread", ("brochure-inside", "Brochure, inside")), ("cp-book", ("neighborhood", "245 10th Avenue", "Neighborhood Points of Interest")),
        ("cp-spread", ("ads-catalog", "Listing Advertising")), ("", ("ads-josh", "Listing ad", "Josh Goldstein"), ("ads-anja", "Listing ad", "Anja Breden")), ("", ("ads-commonwealth", "Listing ad", "25 Commonwealth Avenue"), ("ads-barn", "Listing ad", "10700 Red Barn Lane")),
        ("", ("ads-east-end", "Listing ad", "The East End"), ("ads-dc", "Listing ad", "DC’s Finest Homes")), ("", ("ads-reservoir", "Listing ad", "57 Reservoir Street"), ("ads-glen-oak", "Listing ad", "7 Glen Oak Court"))]
def mailer_fig(r, ver):  # both sides, first in the Print Design chapter of the guide, in place of the originals (drop09, drop10)
    return (f'<figure><div class="cg-fold"><img src="{r}assets/compass/print/mailer.svg?v={ver}" width="1836" height="792" alt="Brooklyn Market Report, the mailer: a black panel on eating, drinking and doing in Brooklyn, the letter from Lior Barak and Christine Blackburn, and the cover with the Brooklyn Bridge" loading="lazy" decoding="async"></div>'
            '<figcaption>Brooklyn Market Report, mailer</figcaption></figure>'
            f'<figure><div class="cg-fold"><img src="{r}assets/compass/print/mailer-reverse.svg?v={ver}" width="1836" height="792" alt="The back of the mailer: nine current listings, the market report for the second quarter of 2017 with its charts on black, and nine homes recently sold" loading="lazy" decoding="async"></div>'
            '</figure>' + original_mailer(r) + compass_versions.figures(r, ver, "mailer"))
def original_mailer(r):  # the mailer as first printed, both sides
    from PIL import Image
    def f(n, alt, cap):
        w, h = Image.open(os.path.join(HERE, f"assets/compass/{n}-3600.webp")).size; src = f"{r}assets/compass/{n}"
        return (f'<figure class=cg-full><div class="cg-fold"><img src="{src}-2400.webp" srcset="{", ".join(f"{src}-{q}.webp {q}w" for q in (1200, 1600, 2400, 3600))}" sizes="94vw" width="{w}" height="{h}" alt="{alt}" loading="lazy" decoding="async"></div>'
                f'<figcaption>{cap}</figcaption></figure>')
    return (f("drop09", "Brooklyn Market Report, the original mailer: eating, drinking and doing in three rows on white, the letter, and the cover with the Brooklyn Bridge above the title", "Brooklyn Market Report, original mailer")
            + f("drop10", "The back of the original mailer, with the listings, the market report and the homes recently sold", "Brooklyn Market Report, back of original mailer"))
def erez_figs(r, ver):  # both sides, in the Art Direction chapter
    f = lambda k, alt, cap="": f'<figure><img src="{r}assets/compass/print/{k}.svg?v={ver}" width="1100" height="850" alt="{alt}" loading="lazy" decoding="async">{f"<figcaption>{cap}</figcaption>" if cap else ""}</figure>'
    return (f("erez", "Agent introduction, Hey, it’s Erez, Your Chelsea Real Estate Expert, with his portrait at a green door", "Agent introduction, Hey, it’s Erez")
            + f("erez-back", "The back of the agent introduction: About Erez, with his recent sales in Chelsea") + compass_versions.figures(r, ver, "erez"))
def html(r, ver, figs, media):
    from PIL import Image
    size = {n: (w, h) for n, w, h, *_ in sheets()} | {"ad-original": (1500, 2100), "billboard-original": (1556, 1556)}
    def turning(cap):  # one card, front and back, turned over by js/turn.js; a click stops it
        img = lambda k, cls, alt: f'<img{cls} src="{r}assets/compass/print/{k}.svg?v={ver}" width="850" height="1100" alt="{alt}" loading="lazy" decoding="async">'
        return ('<figure class="stack-item turn" data-panels="1"><div class="stack-frame"><span class="turn-sheet">' + img("brochure", "", "Compass, Brochure, Compass and you")
                + img("brochure-back", ' class="turn-back"', "The back of the brochure: Our Vision, Realized, the mission of Compass and its cities") + f'</span></div>{cap}</figure>')
    def cell(c):
        k, t, *note = c; cap = f'<figcaption><span>Compass – {esc(t)}</span>{"".join(f"<span>{n}</span>" for n in note)}</figcaption>'
        if k == "brochure": return turning(cap)
        if isinstance(k, int): return f'<figure class="stack-item"><div class="stack-frame">{media(figs[k], r, 2, "(max-width: 900px) 94vw, 48vw")}</div>{cap}</figure>'
        f = f"{k}.webp" if k.endswith("-photo") else f"{k}.svg"; w, h = size.get(k) or Image.open(f"{DST}/{f}").size
        return f'<figure class="stack-item"><div class="stack-frame"><img src="{r}assets/compass/print/{f}?v={ver}" width="{w}" height="{h}" alt="{esc(" ".join(["Compass,", t, *note]))}" loading="lazy" decoding="async"></div>{cap}</figure>'
    o = "".join(f'<div class="stack-row {"stack-pair cp-pair" if len(cells) > 1 else "stack-full"} {cls}">' + "".join(map(cell, cells)) + "</div>" + compass_versions.rows(r, ver, cells[0][0]) for cls, *cells in ROWS)
    return (f'<section class="sec stack cp" aria-label="Print and collateral"><link rel="stylesheet" href="{r}css/compass-print.css?v={ver}">'
            f'<h2 class="sec-h">Print and collateral</h2>{o}<script src="{r}js/turn.js?v={ver}" defer></script></section>')
if __name__ == "__main__": {"layout": layout, "outline": outline, "originals": originals}[sys.argv[1]](*sys.argv[2:])
