"""Verizon retail presentations, digitised: the Retail Design System deck, its future state, the Next Gen
Reset and the growth strategy slide, as one live section in place of the slideshow (figs 40 to 94).

Every word is from the slides. Text, tables, the roadmap, print panels, shelf headers, screens and icons are
live type and vector; the store renders are pictures, cut from the largest originals with the notes that
were printed on them lifted off and set as text below. Slides that repeat another are shown once.
Uses the bands and type of css/verizon-guide.css.

    import verizon_store; verizon_store.html("../", VER)
"""
import html as _h, json, os
from verizon_retail import APPLE, CHECK
esc = _h.escape
HERE = os.path.dirname(os.path.abspath(__file__))
SZ = json.load(open(os.path.join(HERE, "assets/verizon/store/sizes.json")))
br = lambda t: "<br>".join(esc(x) for x in t.split("|"))
CK = f'<svg class="vs-ck" viewBox="0 0 484 567" aria-hidden="true"><path d="{CHECK}"/></svg>'
AP = f'<svg class="vs-ap" viewBox="0 0 24 24" aria-hidden="true"><path d="{APPLE}"/></svg>'

# ---- growth strategy: five line icons, in the slide's own coordinates
def dots(d, c=""): return f'<path class="is-dot {c}" d="{d}"/>'
def tip(x, y, a, c=""): return f'<path class="{c}" transform="translate({x} {y}) rotate({a})" d="M-9 -9L0 0L-9 9"/>'
MAN = '<ellipse cx="0" cy="-30" rx="12" ry="14"/><path d="M-9 -9Q-20 -8 -24 0L-31 21L-18 26L-13 13M9 -9Q20 -8 24 0L31 21L18 26L13 13M-9 -9Q0 -3 9 -9"/>'
ICONS = [
    ("30 14 310 304", "5G|Adoption", '<path d="M55 145A136 136 0 1 1 188 304"/>' + dots("M180 303.500A136 136 0 0 1 53 176") + tip(53, 169, -90)
     + '<path d="M106 118l11 4 17-4 55 1 21 5-8 8v12h9v-10h8l8 11 9-9 14-2 4-11h7l9-6h6v10l-11 11v10l-13 13v20l-11 10 14 31h-5l-23-24h-21l-6 6h-13l-6 17h-7l-17-17-36-10-14-35 4-26z"/>'
     + "".join(f'<path class="is-r" d="M{x} {y}L{u} {v}"/>' + tip(u, v, a, "is-r") for x, y, u, v, a in ((126, 105, 99, 78, -135), (251, 105, 278, 78, -45), (126, 230, 99, 257, 135), (251, 230, 278, 257, 45)))),
    ("438 14 310 304", "Network|Monetization", '<circle cx="521" cy="111" r="15"/><path d="M491 90q-10 21 0 43M551 90q10 21 0 43M473 76q-18 35 0 70M569 76q18 35 0 70M455 63q-24 48 0 96M588 63q24 48 0 96M443 289H742"/>'
     '<path class="is-r" d="M517 126L475 284L569 188L592 203L616 170L640 190L711 117M525 126L569 284L495 209"/>' + tip(711, 117, -45, "is-r") + "".join(dots(f"M{x} {y}V282") for x, y in ((569, 202), (592, 214), (616, 184), (640, 202), (663, 178), (687, 154), (710, 134)))),
    ("834 14 310 304", "Next-gen B2B|Applications", '<path d="M839 80H1042V227H839ZM839 110H1042M986 169H1140V280H986ZM1042 190H1140"/><circle cx="994" cy="132" r="6"/><circle cx="1013" cy="132" r="6"/><circle cx="1103" cy="208" r="5"/><circle cx="1118" cy="208" r="5"/>'
     f'<g transform="translate(931 178)">{MAN}</g><g transform="translate(1062 243) scale(.76)">{MAN}</g>' + dots("M1046 84L1137 163") + dots("M843 233L982 278") + '<text class="is-r" x="1013" y="210" text-anchor="middle" font-size="37">$</text>'),
    ("1245 14 310 304", "Customer|Differentiation", '<circle cx="1284" cy="276" r="15"/><path d="M1284 261V46M1299 276H1514"/>' + tip(1284, 45, -90) + tip(1515, 276, 0) + dots("M1294 72H1488V268") + dots("M1294 208H1352V268") + dots("M1294 140H1420V268", "is-r")
     + '<path d="M1446 97h17v17h-17zM1319 233l8 16h-16z"/><circle class="is-r" cx="1386" cy="173" r="8.500"/>'),
    ("1650 14 310 304", "New|Markets", '<path d="M1784 191L1810 78A116 116 0 1 0 1891 146ZL1672 164M1784 191L1697 266M1784 191L1859 278"/><path class="is-r" d="M1834 129L1861 17A115 115 0 0 1 1941 85Z"/>' + dots("M1803 166L1829 60") + dots("M1812 164L1904 126") + tip(1831, 53, -76) + tip(1911, 122, -22)),
]

def html(r, ver):
    g = f"{r}assets/verizon/store/"
    def img(n, alt, sizes="(max-width:760px) 92vw, 90vw"):
        w, h = SZ[n]
        ss = f' srcset="{g}{n}-s.webp 1200w, {g}{n}.webp {w}w" sizes="{sizes}"' if os.path.exists(os.path.join(HERE, f"assets/verizon/store/{n}-s.webp")) else ""
        return f'<img src="{g}{n}.webp"{ss} width="{w}" height="{h}" alt="{esc(alt)}" loading="lazy" decoding="async">'
    def notes(*t):
        if not t: return ""
        if len(t) == 1 and t[0].startswith("="): return f'<figcaption class="vs-notes"><p><b>{esc(t[0][1:])}</b></p></figcaption>'
        return '<figcaption class="vs-notes">' + "".join(f"<p><b>{i}</b>{esc(x)}</p>" for i, x in enumerate(t, 1)) + "</figcaption>"
    def shot(n, alt, *t): return f'<figure class="vs-shot"><div class="vg-ph">{img(n, alt)}</div>{notes(*t)}</figure>'
    def duo(*f): return f'<div class="vs-duo">{"".join(f)}</div>'.replace("90vw", "46vw")
    def band(inner, cls=""): return f'<div class="vg-band vs-band {cls}">{inner}</div>'
    def chapter(t, n="", cls=""): return f'<h3 class="vs-ch {cls}">{f"<span>{n}</span>" if n else ""}{t}</h3>'
    def head(t, cls=""): return f'<h4 class="vs-h {cls}">{t}</h4>'

    agenda = band('<h3 class="vs-agenda">Agenda</h3><ol class="vs-ag"><li><b>1<br>Retail<br>Design<br>System</b><p>Review short- and long-term updates to current stores.</p></li>'
                  '<li><b>2<br>Next<br>Gen<br>Reset</b><p>Review design, costs and plan for new store format.</p></li></ol>')

    # ---- the two statements share their first three columns; in the second they step back
    C = [("Holistic|Principles", ["Color", "Type", "Imagery", "Copy", "Campaign"]), ("Customer|Journey", ["Entry", "Wayfinding", "Live Try", "Back Wall", "Business", "Accessories", "Aisle Fixture", "Collab Table"]),
         ("Experience|Components", ["Digital", "Hardware", "Fixturing", "Displays"])]
    def cols(items, dim=False): return "".join(f'<div{" class=is-dim" if dim else ""}><h5>{br(a)}</h5><ul>{"".join(f"<li>{x}</li>" for x in b)}</ul></div>' for a, b in items)
    state = band(head('We are optimizing our <em>holistic Retail Design System</em> — stabilizing the environment — as we head into Q4 and beyond, with a focus on:')
                 + f'<div class="vs-cols">{cols(C)}</div>', "is-line") + band(
                 head('We are leading the way to a <em>responsive retail environment</em> and system while maximizing investment, with a vision towards:')
                 + f'<div class="vs-cols">{cols(C, True)}<div class="is-new"><h5>Experience<br>Integration</h5><ul><li>Cross Platform Intelligence</li><li>Integrated Experiences<ul><li>Retail Fixtures</li><li>Digital Destinations</li></ul></li><li>Responsive Screens</li></ul></div></div>', "is-line")

    # ---- roadmap: column 1 holds the names, 2 to 5 the quarters of 2022, 6 the year 2023, 7 to 10 its quarters
    q = {"22": 2, "23": 7}
    R = [("Fleet", [("22", 3, "Continue consolidating to NG"), ("23", 2, "NG Reset pilot"), ("23", 3, "NG Reset rollout")]), ("Typography", [("22", 3, "Continue leveraging universal type scale")]),
         ("Campaign", [("22", 3, "Intentional “campaign” moments")]), ("Color", [("22", 4, "Gradient removed|Consistent white base")]), ("Imagery", [("22", 4, "New product photography introduced")]),
         ("Copy", [("22", 4, "New wayfinding introduced")]), ("Digital", [("22", 4, "New digital pilots"), ("23", 2, "Continue digital integration")]), ("Environment", [("23", 2, "NG structural updates")])]
    top = '<th scope="col">2022</th>' + "".join(f'<th scope="col" class="is-q"><span>Q{i}</span></th>' for i in range(1, 5)) + '<th scope="col" class="is-y">2023</th>' + "".join(f'<th scope="col" class="is-q"><span>Q{i}</span></th>' for i in range(1, 5))
    rows = ""
    for name, ev in R:
        at = {q[y] + n - 1: t for y, n, t in ev}
        cell = lambda t: f'<td><span class="{"is-n" if t.startswith("NG Reset") else ""}">{br(t)}</span></td>' if t else "<td></td>"
        rows += f'<tr><th scope="row">{name}</th>' + "".join(cell(at.get(c)) for c in range(2, 11)) + "</tr>"
    road = band(head("<em>What is happening, when</em>") + f'<div class="vs-scroll" tabindex="0" role="region" aria-label="What is happening, when"><table class="vs-road"><thead><tr>{top}</tr></thead><tbody>{rows}</tbody></table></div>', "is-line")

    entry = chapter("Entry") + band(duo(shot("entry-gray", "Store floor from the entry, gray back wall, red product posters"), shot("entry", "The same floor with a white back wall"))
        + notes("S2D, Spotlight and Ticker deliver P1 brand story.", "Leverage a consistent white background to lighten up the space.", "Gradient and “ultra” no longer present.").replace("figcaption", "div"))

    def tier(n, t, inner, cls=""): return f'<div class="vs-tier"><p><b>Tier {n}</b>{t}</p><div class="{cls}">{inner}</div></div>'
    way = chapter("Wayfinding") + band(head("<em>These are the 3 types of wayfinding in the store.</em>") + '<div class="vs-tiers">'
        + tier(1, "Single word treatment for macro categories of Home and Business.", '<span>Home</span><span>Business</span>', "is-1")
        + tier(2, "Brand differentiating phrases for priority product categories.", '<b>Gaming. On the network<br>built for gamers.</b><b>Get the best internet<br>for your business.</b>', "is-2")
        + tier(3, "Product-focused images with a hint of humanity for intuitive categories.", img("phone", "Hands holding a phone", "30vw") + img("tablet-hand", "Hand carrying a tablet in a black case", "30vw"), "is-3") + '</div>')

    # ---- entertainment bay: three attract loops as frames, the tablet live, the bay itself
    def f(t="", c="is-k", pic="", big=""):
        if pic: return f'<li>{img(pic, "", "12vw")}</li>'
        if big: return f'<li class="{c}"><span class="is-big">{big}</span></li>'
        return f'<li class="{c}">{f"<span>{t}</span>" if t else ""}</li>'
    chk = f'<li class="is-w is-chk">{CK}</li>'
    loops = [("Mobile", f("Get the best in<br><em>entertainment</em>") + f(big="ertain") + f("with our<br>Unlimited plans.", "is-r") + f(pic="f-mobile1") + f(pic="f-mobile2") + chk),
             ("Home", f("Enjoy the best<br>in entertainment<br><em>at home</em>") + f(big="home") + f("with reliable<br>Verizon Home Internet.", "is-r") + f(pic="f-home") + f("Starting at<br><em>$25/mo.</em>", "is-w") + chk),
             ("+play", f() + f(pic="f-play") + f("All your<br><em>entertainment</em>") + f(big="ertain") + f("All in one place", "is-r") + f(f"The<br>network<br>America<br>relies on{CK}", "is-w"))]
    tabs = "".join(f'<span class="{c}">{t}{ARROW}</span>' for t, c in (("Plans", "is-short"), ("Streaming", "is-on"), ("Gaming", ""), ("Smart home", ""), ("+play", "")))
    ent = band(head("Entertainment bay digital strategy") + '<div class="vs-ent"><div class="vs-pass"><h5>Passive</h5><p>Drive awareness for Home and Mobile entertainment, and +play via a compelling attract loop.</p>'
        + "".join(f'<h6>{a}</h6><ul class="vs-loop">{b}</ul>' for a, b in loops) + '</div><div class="vs-int"><h5>Interactive</h5><p>Explore Home and Mobile plans, related products and +play via an immersive tablet experience.</p>'
        + f'<div class="vs-tab"><div>{img("tablet", "Desert road with a red truck, the tablet’s home screen", "40vw")}<b>Get more of the best, on us.</b><p>{tabs}</p><i>Tap tiles to explore</i><small>English<u></u>Español</small></div></div></div>'
        + f'<div class="vs-bay">{img("bay", "The entertainment bay: screen above, tablet on the shelf", "24vw")}</div></div>', "is-line")
    back = chapter("Back Wall") + band(shot("backwall", "The Home wall with print posters and shelves", "=Near term. Keep using print.")).replace("Near term. Keep using print.", "Near term<br>Keep using print.") + ent

    biz = chapter("Business") + band(shot("business", "The Business counter and wall bay", "Refined SMB aisle fixture typography.", "Updated SMB wall bay wayfinding."))

    # ---- live try print
    def panel(n, t, inner, cls=""): return f'<figure class="vs-p {cls}"><figcaption>{"".join(f"<i>{x}</i>" for x in n)}{t}</figcaption><div>{inner}</div></figure>'
    def promo(n, t, h, small=""): return panel([n], t, f'<b class="vs-pb">{h}</b>' + (f"<small>{small}</small>" if small else ""), "is-s")
    na = ["5G Nationwide", "5G Ultra Wideband"]
    home = "Ultra-fast home internet for only $25/mo."
    mix = [("5G Get More", "Our best plan ever.", "Top performance and 6x the entertainment included.", na + ["Unlimited premium network access", "50GB hotspot data", home],
            [AP + "Music", AP + "Arcade or Google Play Pass", "hulu, Disney+, ESPN+", "Travel Pass (1 day/mo)", "50% off connected devices plan", "600GB cloud storage"], "", "$90"),
           ("5G Do More", "Connectivity is everything.", "Plug in with more devices in more places.", na + ["Premium network access", "25GB hotspot data", home],
            ["Travel Pass (1 day/mo)", "50% off connected devices plan", "600 GB cloud storage"], "Disney+, Apple Arcade or Google Play Pass, and Apple Music for 6 mos", "$80"),
           ("5G Play More", "Stream your heart out.", "Watch tons of shows, movies and sports.", na + ["Premium network access", "25GB hotspot data", home], [AP + "Arcade or Google Play Pass", "hulu, Disney+, ESPN+"], "Apple Music for 6 mos", "$80"),
           ("5G Start", "Just the basics.", "Unlimited talk, text, data.", ["5G Nationwide", "5GB hotspot data"], [], "Disney+, Apple Arcade or Google Play Pass, and Apple Music for 6 mos", "$70")]
    li = lambda x: "<ul>" + "".join(f"<li>{i}</li>" for i in x) + "</ul>"
    mixh = '<div class="vs-mix">' + "".join(f'<div><h5>{a}</h5><p><b>{b}</b>{c}</p><div><b>Network Access</b>{li(d)}</div>' + (f"<div><b>Plan benefits</b>{li(e)}</div>" if e else "")
        + f'<footer>{f"<small><b>Try on us</b>{t}</small>" if t else ""}<strong>{p}</strong></footer></div>' for a, b, c, d, e, t, p in mix) + '</div>'
    fuji = (f'<div class="vs-fuji"><b class="vs-pb">One<br>unlimited{CK}<br><em>for iPhone</em></b><b class="is-sub">Your Apple favorites. All in one plan.</b><div><b>Unlimited 5G Ultra</b>'
            + li(["5G Ultra Wideband", "Unlimited premium network access", "25 GB hotspot data", home, "50% off connected devices plan"]) + '<b>Plan benefits</b>' + li([AP + "One", "Apple Music", "Apple TV+", "Apple Arcade", "iCloud+"]) + '<strong>$50</strong></div></div>')
    net = f'<div class="vs-net"><b class="vs-pb">The network<br>America relies on{CK}</b><p><b>The most reliable<br>5G network in America<br>—RootMetrics<sup>®</sup></b><b>The most awarded network<br>for network quality<br>—J.D. Power</b></p></div>'
    off = "<em>Special offer</em><br>"
    prints = band(head("Live try print overview") + '<div class="vs-print">' + panel("1", "Fuji", fuji) + promo("2", "Promo", off + "Get the new<br>iPhone 14 Pro,<br>on us.", "With select trade-in and select 5G Unlimited plans. Plus, $200 when you switch.")
        + panel("3", "Network", net) + promo("4", "Promo", off + "Save on<br>Apple Watch<br>Series 8.", "When you buy one Apple Watch Series 8, get another half off.")
        + panel("57", "Mix and match", mixh, "is-mix") + '<div class="vs-two">' + promo("6", "MM CTA", "Save more on<br><em>Unlimited</em><br>with every line<br>you add.") + promo("8", "Promo", off + "Up to 30% off<br>Google Pixel 7<br>accessories.") + '</div></div>', "is-gray")
    live = chapter("Live Try") + band(shot("livetry", "The Live Try wall with print panels, and the checkmark on the wall", "Removed Ultra, gradient.")) + prints

    H = [("Apple", "Make something|beautiful with|Apple."), ("Samsung", "Innovations|for everyday life|with Galaxy."), ("Google", "Google,|built around you."), ("Verizon branded", "Good for the|environment,|great for you."),
         ("Magsafe", "Click in,|power up."), ("Audio, Headphones", "Get “whoaaa”|quality sound."), ("Audio, Speakers", "Get “whoaaa”|quality sound."), ("Wearables, Connected", "Stay a little|more|connected."),
         ("Wearables, Bluetooth", "Accessorize|and track|your life."), ("3P Screen protectors (no display products)", "Safety first.|Style...also first.", "protector", "Hand holding a phone"), ("Chargers (no display products)", "Always|be charging.", "charger", "Hand lowering a phone onto a charger"),
         ("Smart home", "Make your|house a home|with smart tech."), ("Gaming", "Level up|with the best|in gaming.")]
    heads = '<div class="vs-heads">' + "".join(f'<figure><figcaption>{a}</figcaption><div><b>{br(b)}</b><span>{img(*p, "20vw") if p else ""}</span></div></figure>' for a, b, *p in H) + '</div>'
    aisle = chapter("Aisle Fixtures") + band(shot("aisle", "Two aisle fixtures with framed headers", "=Introduction of frame on header and paper white “stage” behind products.")) + band(heads, "is-gray")

    future = chapter("Future<br>State", "1.2", "is-k") + band(
        duo(shot("floor-gray", "Store floor with screens and a gray back wall", "Current gray back wall.")
        , shot("floor", "Store floor with screens and a white back wall", "Digital integration: Back Wall, Live Try, Collab, Bundles.", "Continue to optimize omnichannel backend system.", "Integrate Tier 3 wayfinding throughout (cases, audio, bundles, smart home, gaming)."))
        + shot("homewall", "The Home wall with a screen and product imagery", "Leverage screen for VHI", "Structural update to add product imagery")
        + shot("livetry-digital", "The Live Try wall with screens in place of print", "Digital replaces print on Live Try.", "Plans on 40 inch. (2)", "Offers on 15 inch. (2)")
        + duo(shot("approach", "Live Try wall and aisle fixtures from the entry"), shot("wide", "The floor towards the Business wall")) + shot("collab", "The collaboration table with a welcome screen")
        + shot("lockers", "Express Pickup Lockers in the Business wall", "Three types of wayfinding living together.", "Flush forward and set back signage creates a rhythmic experience."))

    T = [("A", "Vertical screen", "Apple", ["iPad Pro W/ Magic Keyboard & Pen", "iPad Air", "iPad Mini"]), ("B", "Vertical screen", "One Unlimited", ["13 Pro Max", "13 Pro", "13 Plus", "", "Watch Series 7 45mm", "Watch Series 7 41mm"]),
         ("C", "Vertical screen", "Samsung", ["13", "13 Mini", "AirPod Demo", "", "Watch SE44mm", "Watch SE 40mm"]), ("D", "Hero device", "Samsung S22 Ultra", ["Galaxy S22 Ultra", "S Pen Pro", "Galaxy S22+", "Galaxy S22 Purple", "", "Samsung Buds", "Samsung Buds 2"]),
         ("E", "Vertical screen", "Plans", ["Galaxy Z Fold 4", "Galaxy Z Flip 4", "Galaxy Watch 4 Pink 40mm", "Galaxy Watch 4 Black 46mm", "", "Samsung A7 Tablet", "Samsung S8+"]), ("F", "Hero product", "Galaxy Z Fold 4", ["TCL Tab Pro 5G", "TCL 30 V 5G", "Orbic Tab8 5G", "Orbic Myra 5G UW", "Kyocera DuraForce Ultra 5G UW"]),
         ("G", "Vertical screen", "Motorola", ["Moto Edge+ 5G UW", "Moto Razr", "Moto Edge 5G", "Moto G Power", "Moto One 5G UW"]), ("H", "Vertical screen", "Google", ["Google Pixel 7", "Google Pixel 7 Pro", "", "Google Pixel Buds", "Google Pixel 6a", "Google Watch"])]
    def side(x): return f'<div><p>{x[1]}<b>{x[2]}</b></p><ul>{"".join(f"<li>{esc(i)}</li>" if i else "<li class=is-gap></li>" for i in x[3])}</ul></div>'
    table = band(head("Product Table - Merchandising") + '<div class="vs-trays">' + "".join(f'<div class="vs-tray"><div><b>{T[k][0]}</b>{img(f"tray{k//2+1}", f"Product table {T[k][0]} and {T[k+1][0]} from above", "120px")}<b>{T[k+1][0]}</b></div>{side(T[k])}{side(T[k+1])}</div>' for k in range(0, 8, 2)) + '</div>', "is-line")
    gen = chapter("Next<br>Gen<br>Reset", "2", "is-k") + band(shot("ng-front", "The storefront") + shot("ng-floor", "The main floor: product tables, screens and the Home and Business walls")
        + duo(shot("ng-tables", "Product tables in front of the Business wall"), shot("ng-play", "The +play wall with seating")) + shot("ng-home", "The Home wall and collaboration table", "Digital integration facilitates product discovery and less clutter.")) + table

    grow = band('<div class="vs-grow"><h3>Executing Growth Across 5 Vectors</h3><ul>' + "".join(f'<li><svg viewBox="{vb}" aria-hidden="true">{d}</svg><b>{br(t)}</b></li>' for vb, t, d in ICONS) + '</ul></div>', "is-line")

    return f"""<section class="sec vg vs" aria-label="Verizon retail strategy and future state">
<link rel="stylesheet" href="{r}css/verizon-store.css?v={ver}">
<h2 class="sec-h">Retail SEM, strategy and future state</h2>
<div class="vg-site">
{agenda}{state}{road}
{entry}{way}{back}{biz}{live}{aisle}
{future}
{gen}
{grow}
</div>
</section>"""

ARROW = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M1 8H15M9 2L15 8L9 14"/></svg>'
