"""Furniture.com website prototype, rebuilt from the September 2022 design presentation.

    python3 furniture_site.py      writes prototypes/furniture/{index,seating,sofa}.html

The logo's wordmark and the icons are outlines traced from the slides (furniture_outlines.json); the
mark is redrawn from its geometry. The deck frame is 1280 wide, the prototype desktop 1440: 1 deck px = 1.125.
"""
import html, json, os, time
HERE = os.path.dirname(os.path.abspath(__file__))
OL = json.load(open(os.path.join(HERE, "furniture_outlines.json")))
esc = html.escape
ICONS = [k for k in OL if k != "word" and not k.startswith("fk-")]
MARK = ("M110 290.7A134 134 0 1 1 132 311.7V225H238V202H132A81 81 0 0 1 277 152L290 131A105 105 0 0 0 110 203Z"
        "M322 213A13 13 0 1 0 296 213A13 13 0 1 0 322 213Z")

def icon(name, cls="ic"):
    o = OL[name]
    return (f'<svg class="{cls}" viewBox="0 0 {o["w"]} {o["h"]}" style="width:{o["w"]*.178:.1f}%" aria-hidden="true">'
            f'<path fill="currentColor" fill-rule="evenodd" d="{o["d"]}"/></svg>')
def logo(cls="logo"):
    w = OL["word"]
    return (f'<svg class="{cls}" viewBox="78 70 {w["x"]+w["w"]-78:.0f} 270" role="img" aria-label="Furniture.com"><g fill="currentColor" fill-rule="evenodd">'
            f'<path d="{MARK}"/><path transform="translate({w["x"]:.1f} {w["y"]:.1f})" d="{w["d"]}"/></g></svg>')
def g(d, cls="g", vb="0 0 24 24"): return f'<svg class="{cls}" viewBox="{vb}" aria-hidden="true"><path d="{d}"/></svg>'
PIN = '<svg class="g" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 22s7-7.2 7-12.3A7 7 0 0 0 5 9.7C5 14.800 12 22 12 22Z"/><circle cx="12" cy="9.700" r="2.300"/></svg>'
FIND = '<svg class="g" viewBox="0 0 24 24" aria-hidden="true"><circle cx="10.500" cy="10.500" r="6.500"/><path d="M15.300 15.300 21 21"/></svg>'
OUT = g("M7 17 17 7M9 7h8v8"); CH = g("m6 9.500 6 6 6-6", "g chev"); CLOSE = g("M5 5l14 14M19 5 5 19")
TUNE = '<svg class="g" viewBox="0 0 24 24" aria-hidden="true"><path d="M3 8h9M18 8h3M3 16h3M12 16h9"/><circle cx="15" cy="8" r="3"/><circle cx="9" cy="16" r="3"/></svg>'
EYE = '<svg class="g" viewBox="0 0 24 24" aria-hidden="true"><path d="M2 12s3.600-6.500 10-6.500S22 12 22 12s-3.600 6.500-10 6.500S2 12 2 12Z"/><circle cx="12" cy="12" r="3"/></svg>'
TRUCK = '<svg class="g" viewBox="0 0 24 24" aria-hidden="true"><path d="M8 17.500h7V5H2v12.500h2M15 9h4l3 3.500v5h-2"/><circle cx="6" cy="17.500" r="2"/><circle cx="18" cy="17.500" r="2"/></svg>'
MAP = g("M3 5v14l6-2 6 2 6-2V3l-6 2-6-2ZM9 3v14M15 5v14")

def cat(name): return "seating.html?c=" + name.replace("&", "%26").replace(" ", "+")

CATS = [("Sofas & Sectionals", "sofa", "amber"), ("Storage", "sideboard", "violet"), ("Seating", "chair", "sky"),
        ("Beds & Mattresses", "cushions", "teal"), ("Tables and Desks", "console", "olive"), ("Lighting", "mushroom", "burgundy"),
        ("Armchairs", "armchair", "orange"), ("Nightstands", "nightstand", "navy")]
ROOMS = ["Living Room", "Bedroom", "Home Office", "Kitchen & Dining Room", "Baby & Kids Room", "Outdoor & Patio", "Bathroom"]
MENU = {
    "Furniture": [("Seating", ["Sofas & Sectionals", "Chairs and Recliners", "Benches and Stools"]), ("Storage", ["Sideboards", "Nightstands", "Dressers"]), ("Tables", ["Dining Tables", "Coffee Tables", "Desks"])],
    "Living": [("Seating", ["Sofas & Sectionals", "Chairs and Recliners", "Benches and Stools"]), ("Living room", ["Coffee Tables", "Side Tables", "Sideboards"])],
    "Dining": [("Tables", ["Dining Tables", "Console Tables"]), ("Seating", ["Dining Chairs", "Benches and Stools"])],
    "Beds & Mattresses": [("Mattresses & Box Springs", ["Mattresses", "Mattress Cover", "Box Springs & Foundations"]), ("Beds & headboards", ["Headboards", "Beds", "Bedframes"]), ("Shop Beds by Size", ["California King", "King", "Queen", "Full", "Twin"])],
    "Outdoor": [("Seating", ["Outdoor Sofas", "Outdoor Chaises"]), ("Tables", ["Outdoor Dining Tables", "Outdoor Side Tables"])],
    "Rugs & Decor": [("Rugs", ["Area Rugs", "Runners"]), ("Lighting", ["Pendants", "Floor Lamps", "Table Lamps"])],
    "Kids": [("Beds", ["Bunk Beds", "Twin"]), ("Storage", ["Dressers", "Nightstands"])],
    "Rooms": [("Rooms", ROOMS[:4]), ("More rooms", ROOMS[4:])],
}
POPULAR = ["Leather", "Motion Seating", "Reclining Seating", "Outdoor Chaises", "Sleepers", "Storage Beds"]
PROD = {"blue": ("Colesby Blue Sofa", 799, 1), "sun": ("Highland Sunflower Sofa", 525, 1), "red": ("Bonavista Red Sofa", 549, 1), "green": ("Zaria Green Sofa", 999, 0)}
SRC = {"sun": "sun-1"}

def price(n): return f'<span class="price"><sup>$</sup>{n}<sup>.92</sup></span>'
def product(k, extra=True):
    n, p, new = PROD[k]
    st = '<ul class="stock"><li>In stock, ready to ship</li><li>Viewable in person</li></ul>' if extra else ""
    return f"""<article class="prod" data-k="{k}" data-price="{p}" data-name="{esc(n)}">
  <a class="prod-a" href="sofa.html?p={k}"><span class="prod-img"><img src="img/{SRC.get(k, k)}.webp" alt="" loading="lazy" decoding="async"></span>
  <span class="new">{"New" if new else "&nbsp;"}</span><b>{esc(n)}</b><span class="brand">Rooms To Go</span>{price(p)}</a>
  {st}<a class="shop" href="sofa.html?p={k}" aria-label="Shop {esc(n)}">Shop Now {OUT}</a>
  <button class="eye" type="button" data-quick="{k}" aria-label="Quick look, {esc(n)}">{EYE}</button></article>"""

def links(xs): return "".join(f'<li><a href="{cat(x)}">{esc(x)}</a></li>' for x in xs)
def header(home=False):
    nav, mob = "", ""
    for i, (n, cols) in enumerate(MENU.items()):
        c = "".join(f'<div><h3>{esc(h)}</h3><ul>{links(x)}</ul></div>' for h, x in cols)
        im, al, to = ("menu-dining", "New dining tables, explore now", "Dining Tables") if i % 2 == 0 else ("menu-sofa", "Discover our sofas and sectionals", "Sofas & Sectionals")
        nav += (f'<li><button type="button" class="nav-b" aria-expanded="false" aria-controls="m{i}">{esc(n)}</button>'
                f'<div class="mega" id="m{i}"><div class="mega-in"><div class="mega-cols">{c}</div><div class="mega-pop"><h3>Popular Pages</h3><ul>{links(POPULAR)}</ul></div>'
                f'<a class="mega-ad" href="{cat(to)}"><img src="img/{im}.webp" alt="{al}" loading="lazy"></a></div></div></li>')
        mob += f'<details name="mm"><summary>{esc(n)}{CH}</summary><ul>{links([y for _, x in cols for y in x])}</ul></details>'
    return f"""<a class="skip" href="#main">Skip to content</a>
<header class="top{' is-home' if home else ''}">
  <button type="button" class="loc" data-open="where">{PIN}<span class="dk">My location <span data-city>Atlanta</span></span><span class="mb">Showing availability for <span data-city>Atlanta</span></span></button>
  <div class="bar"><a href="index.html" class="logo-a" aria-label="Furniture.com, home">{logo()}</a>
    <nav aria-label="Main"><ul class="nav">{nav}</ul></nav>
    <button type="button" class="find" data-open="search">{FIND}<span>Find it…</span></button>
    <button type="button" class="burger" data-open="menu" aria-label="Menu"><i></i><i></i><i></i></button></div>
</header>
<dialog id="menu" class="sheet" aria-label="Menu"><div class="sheet-top">{logo()}<button type="button" class="x" data-close aria-label="Close menu">{CLOSE}</button></div>{mob}</dialog>
<dialog id="search" class="panel" aria-label="Search">
  <form class="s-form" role="search">{FIND}<input type="search" name="q" placeholder="Find it…" aria-label="Find furniture" autocomplete="off"><button type="button" class="x" data-close aria-label="Close search">{CLOSE}</button></form>
  <div class="s-res" aria-live="polite"></div></dialog>
<dialog id="where" class="card" aria-label="Choose your location"><div class="card-top"><h2>My location</h2><button type="button" class="x" data-close aria-label="Close">{CLOSE}</button></div>
  <div class="cities"></div></dialog>
<dialog id="quick" class="card quick" aria-label="Quick look"><button type="button" class="x" data-close aria-label="Close">{CLOSE}</button><div class="q-body"></div></dialog>
"""
SOC = ('<a href="#" aria-label="Facebook"><svg viewBox="0 0 24 24"><path d="M12 2a10 10 0 0 0-1.600 19.900v-7H7.900V12h2.500V9.800c0-2.500 1.500-3.900 3.800-3.900 1.100 0 2.200.2 2.200.2v2.500h-1.300c-1.200 0-1.600.8-1.600 1.500V12h2.800l-.4 2.900h-2.400v7A10 10 0 0 0 12 2Z"/></svg></a>'
       '<a href="#" aria-label="Instagram"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17" cy="7" r=".6"/></svg></a>'
       '<a href="#" aria-label="Twitter"><svg viewBox="0 0 24 24"><path d="M22 5.900c-.7.300-1.500.500-2.400.600.900-.500 1.500-1.300 1.800-2.200-.800.500-1.700.800-2.600 1a4.100 4.100 0 0 0-7 3.700A11.600 11.600 0 0 1 3.400 4.700a4.100 4.100 0 0 0 1.300 5.500c-.7 0-1.300-.2-1.900-.5 0 2 1.400 3.700 3.300 4.100-.6.200-1.200.2-1.800.1.500 1.600 2 2.800 3.800 2.800A8.200 8.200 0 0 1 2 18.400 11.600 11.600 0 0 0 19.900 8c.8-.600 1.500-1.300 2.100-2.100Z"/></svg></a>')
FOOT = f"""<footer class="foot"><div class="foot-l"><ul><li><a href="#">Terms &amp; conditions</a></li><li><a href="#">Privacy policy</a></li></ul><ul><li><a href="#">About us</a></li><li><a href="#">Careers</a></li><li><a href="#">Contact us</a></li></ul></div>
<div class="foot-b"><p>©2022 furniture.com. All rights reserved.</p><div class="soc">{SOC}</div></div></footer>"""

def page(title, body, home=False):
    v = str(int(time.time()))
    data = json.dumps({"prod": {k: dict(n=n, p=p, img=SRC.get(k, k)) for k, (n, p, _) in PROD.items()},
                       "cats": [[n, i, c] for n, i, c in CATS], "rooms": ROOMS, "icons": {i: icon(i) for _, i, _ in CATS}}).replace("</", "<\\/")
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="Furniture.com website prototype"><meta name="robots" content="noindex">
<link rel="preload" href="fonts/Axiforma-Medium.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="site.css?v={v}"></head>
<body>{header(home)}<main id="main">{body}</main>{FOOT}
<script type="application/json" id="data">{data}</script><script src="site.js?v={v}" defer></script></body></html>
"""

def rail(small, big, items, cls="", more=""):
    return f"""<section class="rail {cls}"><div class="rail-h"><p class="serif">{small}</p><h2>{big}</h2>{more}</div>
<div class="rail-s" tabindex="0" role="region" aria-label="{small} {esc(big.replace('<br>', ' ').replace('&amp;', '&'))}">{items}</div><div class="rail-p" aria-hidden="true"><i></i></div></section>"""

cats = "".join(f'<a class="cat" href="{cat(n)}" style="--c:var(--{c})"{" data-light" if c in ("teal","olive","burgundy","orange","navy") else ""}><span class="disc">{icon(i)}</span>{esc(n)}</a>' for n, i, c in CATS)
FRAME = '<svg class="frame" viewBox="620 0 660 643" aria-hidden="true"><path d="M1290 575H699A63 63 0 0 1 636 512V123A63 63 0 0 1 699 60H1158A63 63 0 0 1 1221 123V650"/></svg>'
hero = f"""<section class="hero" aria-label="Featured"><div class="hero-s" tabindex="0">
  <div class="hs h-find"><picture><source media="(max-width:767px)" srcset="img/hero-m.webp"><img src="img/hero.webp" alt="A woman reading in a green wing chair by the window" fetchpriority="high"></picture>
    <div class="pill"><button type="button" class="pill-f" data-open="search"><span class="disc" data-disc>{icon("sofa")}</span><span>Find your <span data-word>sofa</span></span></button><button type="button" class="pill-c" data-open="where">{PIN}<span>in <span data-city>Atlanta</span></span></button></div></div>
  <div class="hs h-relax"><img src="img/relax.webp" alt="A green velvet sofa in a bright living room"><div class="copy" style="background:#243f01"><span class="disc s" style="background:var(--amber);color:#111">{icon("sofa")}</span><h2>Kick back<br>and relax</h2><p class="serif">Say hi to your new sofa</p><a class="btn" href="{cat('Sofas & Sectionals')}">Start searching</a></div></div>
  <div class="hs h-sofa"><div class="copy"><p class="serif">Sofas</p><h2 class="big">Find the<br>sofa for you</h2><a class="btn" href="{cat('Sofas & Sectionals')}">Start searching</a></div><div class="art">{FRAME}<img src="img/cut-sofa.webp" alt="A pale teal two seat sofa"></div></div>
</div><div class="dots"><button type="button" aria-label="Slide 1" aria-current="true"></button><button type="button" aria-label="Slide 2"></button><button type="button" aria-label="Slide 3"></button></div></section>"""
kids = f"""<section class="band b-kids"><div class="copy"><span class="disc s" style="background:var(--violet);color:#fff">{icon("cushions")}</span><h2>Furniture for<br>your little ones</h2><p class="serif">Find the perfect piece</p><a class="btn" href="{cat('Baby & Kids Room')}">Start searching</a></div><img src="img/kids.webp" alt="Two girls playing on a red patterned rug" loading="lazy"></section>"""
lamp = f"""<section class="band b-lamp"><img src="img/chandelier.webp" alt="Three glass pendant lights" loading="lazy"><div class="copy"><p class="serif">Lighting</p><h2 class="big">The chandelier<br>for you</h2><a class="btn" href="{cat('Lighting')}">Start searching</a></div></section>"""
rooms = '<section class="rooms"><div class="rail-h"><p class="serif">Browse</p><h2>Rooms</h2></div>' + "".join(
    f'<a class="room" href="{cat(n)}"><img src="img/room{i+1}.webp" alt="" loading="lazy">{esc(n)}</a>' for i, n in enumerate(ROOMS)) + "</section>"
index = page("Furniture.com", '<h1 class="vh">Furniture.com, the place for all your furniture</h1>' + hero + rail("Featured", "Categories", cats, "r-cat") + kids
    + rail("Featured", "Sofas &amp; <br>Sectionals", "".join(product(k, False) for k in ("blue", "sun", "red", "green")), "r-prod", f'<a class="btn" href="{cat("Sofas & Sectionals")}">See all</a>')
    + lamp + rooms, True)

chair = f"""<a class="promo p-chair" href="{cat('Chairs and Recliners')}"><span class="promo-t"><strong>The chair<br>that fits</strong><span class="serif">Find the perfect piece</span><span class="btn">Shop now</span></span>
<span class="promo-a"><svg viewBox="0 0 400 400" aria-hidden="true"><circle cx="200" cy="200" r="195"/></svg><img src="img/cut-chair.webp" alt="A pink shell armchair" loading="lazy"></span></a>"""
DV = OL["divan"]
hlp = f"""<a class="promo p-help" href="#"><span class="promo-t"><strong>We are<br>happy to<br>help</strong><span class="btn">Get in touch</span></span><svg class="line" viewBox="0 0 {DV['w']} {DV['h']}" aria-hidden="true"><path fill="currentColor" fill-rule="evenodd" d="{DV['d']}"/></svg></a>"""
order = ["blue", "sun", "red", "green", chair, hlp]  # each product once
grid = "".join(product(x) if x in PROD else x for x in order)
sw = "".join(f'<label class="sw"><input type="checkbox" value="{k}"><i style="background:{c}"></i>{n}</label>' for k, n, c in (("blue", "Blue", "#274a80"), ("sun", "Yellow", "#b89b4a"), ("red", "Red", "#a62a3c"), ("green", "Green", "#a9ba95")))
pr = "".join(f'<label class="ck"><input type="radio" name="max" value="{v}"{" checked" if v == 9999 else ""}><span>{n}</span></label>' for v, n in ((9999, "Any price"), (600, "Under $600"), (800, "Under $800")))
seating = page("Seating, Furniture.com", f"""<nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">Home</a><a href="{cat('Furniture')}">Furniture</a><span data-title>Seating</span></nav>
<section class="cat-h"><h1 data-title>Seating</h1><div class="tiles">{"".join(f'<a href="{cat(n)}"><span><img src="img/{i}.webp" alt=""></span>{n}</a>' for n, i in (("Benches and Stools", "t-bench"), ("Chairs and Recliners", "t-chair"), ("Sofas and Sectionals", "t-sofa")))}</div></section>
<section class="all" id="all"><div class="all-h"><h2>All Products</h2><p class="count" aria-live="polite"><span data-count>429</span> Results</p>
<div class="tools"><button type="button" class="tool" data-filters aria-expanded="false" aria-controls="filters">{TUNE}<span class="dk">Show filters</span><span class="mb">Sort &amp; Filter</span></button>
<label class="tool sort"><span class="vh">Sort by</span><select data-sort><option value="">Sort</option><option value="up">Price, low to high</option><option value="down">Price, high to low</option><option value="name">Name</option></select>{CH}</label></div></div>
<form class="filters" id="filters" hidden><fieldset><legend>Color</legend>{sw}</fieldset><fieldset><legend>Price</legend>{pr}</fieldset><fieldset class="mb"><legend>Sort</legend><label class="ck"><input type="radio" name="ms" value="up"><span>Low to high</span></label><label class="ck"><input type="radio" name="ms" value="down"><span>High to low</span></label></fieldset><button type="reset" class="tool">Clear</button></form>
<div class="grid">{grid}</div></section>""")

FIN = [("Olive", "#57583e", "olive"), ("Stone", "#cdc3bb", "stone"), ("Slate", "#44546a", "slate"), ("Honey", "#a5722f", "honey"), ("Sunflower", "#a58143", ""), ("Pine", "#254b46", "pine")]
fin = "".join(f'<button type="button" class="fin" data-fin="{k}" data-n="{n if not k else ""}" aria-label="{n if not k else f"Finish {i}"}" aria-pressed="{"true" if not k else "false"}" style="--f:{c}"></button>' for i, (n, c, k) in enumerate(FIN, 1))
def acc(t, sub, inner, op=True, cls=""): return f'<details class="acc {cls}"{" open" if op else ""}><summary><span><b>{t}</b>{f"<small>{sub}</small>" if sub else ""}</span>{CH}</summary><div>{inner}</div></details>'
gal = "".join(f'<figure class="g{i}"><img src="img/{s}.webp" data-base="{s}" alt="{a}"{"" if i == 1 else " loading=lazy"}></figure>' for i, (s, a) in enumerate(
    (("sun-1", "Highland Sunflower Sofa, front"), ("sun-room", "The sofa in a living room"), ("sun-side", "The arm, from the side"), ("sun-angle", "The sofa, at an angle"), ("sun-chair", "The matching armchair")), 1))
sofa = page("Highland Sunflower Sofa, Furniture.com", f"""<nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">Home</a><a class="dk" href="{cat('Furniture')}">Furniture</a><a class="dk" href="seating.html">Seating</a><a href="{cat('Sofas & Sectionals')}" class="last">Sofas &amp; Sectionals</a></nav>
<section class="pdp"><div class="gal-w"><div class="gal" tabindex="0" role="region" aria-label="Product photos">{gal}</div><div class="gal-d" aria-hidden="true"></div></div>
<div class="buy"><p class="serif">Rooms To Go</p><h1 data-name>Highland<br>Sunflower Sofa</h1><p class="pr"><s data-was>{price(799)}</s> <span class="sale" data-price>{price(525)}</span></p>
{acc("Finish", '<span data-finname>Sunflower</span>', f'<div class="fins">{fin}</div>', cls="a-fin")}
{acc("Size", '<span data-sizename>Twin</span>', '<div class="sizes">' + "".join(f'<button type="button" aria-pressed="{"true" if s == "Twin" else "false"}">{s}</button>' for s in ("Twin", "Full", "Queen")) + '</div>')}
<ul class="ship"><li>{TRUCK}In stock, ready to ship<i></i></li><li>{PIN}Viewable in person near <button type="button" data-open="where" data-city>Atlanta</button><i></i></li></ul>
<div class="box"><p>Sold and shipped by <b>Rooms To Go</b></p><button type="button" class="go" data-go>Shop Now {OUT}</button><button type="button" class="store" data-open="where">{MAP}Find nearest store</button></div>
<div class="desc"><h2>Description</h2><p>Beauty, versatility and comfort all rolled into one, the Graceland 6-piece sectional truly shines. Its modern style boasts clean lines and luxuriously soft chenille upholstery. Although it is pretty to look at, Graceland also comes packed with function. You’ll get features like cupholders, power-reclining seats and headrests and USB charging ports. No matter what, you’ll find that the best part about Graceland is its flexibility when it comes to decorating.</p><p class="sku">SKU <b>093.056.24</b></p></div></div></section>"""
    + rail("Related", "You may<br>also like", "".join(product(k, False) for k in ("blue", "red", "green")), "r-prod"))

if __name__ == "__main__":
    d = os.path.join(HERE, "prototypes", "furniture")
    for n, s in (("index", index), ("seating", seating), ("sofa", sofa)): open(os.path.join(d, n + ".html"), "w").write(s)
    print("ok")
