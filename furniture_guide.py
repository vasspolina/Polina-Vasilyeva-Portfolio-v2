"""Furniture.com brand guidelines (September 2022), digitised: a live section on the Furniture.com page.

Every line of text is the deck's own wording (Furniture.com final design presentation, slides 5 to 56); add nothing
that is not on a slide. Text is live in Axiforma; the logo, icons, patterns and colour are vector. Only photographs come from the
slides. FK Roman is on hand as a trial copy only, so its specimen lines are outlines traced from the slides.
Motion (js/furniture-guide.js) follows sui.io/security: a dot-matrix mark, headlines that rise line by line,
dotted rules, cards that arrive once.

    import furniture_guide; furniture_guide.html("../", VER)
"""
import html as _h
from furniture_site import OL, ICONS, MARK, icon, logo
esc = _h.escape
NAMES = dict(sofa="Sofas", armchair="Armchairs", chair="Chairs", divan="Divans", bed="Beds", cushions="Cushions", table="Tables",
             desk="Desks", console="Consoles", sideboard="Sideboards", nightstand="Nightstands", lamp="Floor lamps", mushroom="Table lamps", pendant="Pendants")
ORDER = [k for k in NAMES if k in ICONS]
FAB = ["Midnight blue", "Orchid violet", "Burgundy red", "Rusty orange", "Off-white", "Forest green", "Olive green", "Teal blue", "Sky blue", "Amber yellow"]
FABHEX = ["#01336F", "#B47FF3", "#7B002D", "#D44405", "#EBE0D8", "#254001", "#5F7800", "#008085", "#65CAD0", "#FFA903"]
VIVID = ["#6B59FF", "#65CAD0", "#5F7800", "#E9014D", "#FFA903", "#B47FF3", "#01336F", "#008085", "#254001", "#7B002D", "#D44405"]
SOFT = ["#D3EADC", "#C9E2E9", "#E7D7E3", "#EBE0D8", "#B6D6C0", "#ACD3DF", "#E3C6DA", "#D0B8B2"]
WEB = ["#010101", "#2A2522", "#57534D", "#D8D3D0", "#E6E7E1", "#F7F8F2"]

def dark(h):
    r, g, b = (int(h[i:i+2], 16) / 255 for i in (1, 3, 5))
    f = lambda c: c / 12.92 if c <= .03928 else ((c + .055) / 1.055) ** 2.4
    return .2126 * f(r) + .7152 * f(g) + .0722 * f(b) < .2
def ink(h): return "#fff" if dark(h) else "#111"
def mark(cls="fg-mark"): return f'<svg class="{cls}" viewBox="78 68 272 272" aria-hidden="true"><path fill="currentColor" fill-rule="evenodd" d="{MARK}"/></svg>'
def line(t): return f'<span class="fg-line"><span>{t}</span></span>'
def spec(k, label):
    o = OL[k]
    return f'<svg class="fg-ol" style="width:{o["w"]/1168.1*100:.2f}%" viewBox="0 0 {o["w"]} {o["h"]}" role="img" aria-label="{label}"><path fill="currentColor" fill-rule="evenodd" d="{o["d"]}"/></svg>'
def head(t, *ps):
    return (f'<header class="fg-head"><h3 class="fg-h" data-split>{esc(t)}</h3><i class="fg-rule"></i>'
            + (f'<div class="fg-intro">{"".join(f"<p data-split>{esc(p)}</p>" for p in ps)}</div>' if ps else "") + "</header>")
def band(inner, cls=""): return f'<div class="fg-band {cls}">{inner}</div>'
def sws(cls, *hexes): return f'<div class="fg-sws {cls}" aria-hidden="true">' + "".join(f'<i style="background:{h}"></i>' for h in hexes) + "</div>"

def html(r, ver):
    g = f"{r}assets/furniture/guide/"
    def img(k, w, h, alt): return f'<img src="{g}{k}.webp" width="{w}" height="{h}" alt="{esc(alt)}" loading="lazy" decoding="async">'
    hero = f"""<div class="fg-hero"><canvas class="fg-dots" data-mark="{MARK}" aria-hidden="true"></canvas>
  <h3 class="fg-title">{line("The home")}{line("of furniture")}</h3></div>"""
    prism = (("Leading principle", "Inviting action"), ("Positioning", "Trust to find"), ("Strategic objective", "Become a household name in furniture"))
    idea = band(head("Inviting action", "Furniture.com is the home of furniture, trusted as the place to find. The ‘F’ mark visualizes this by suggesting a reaching movement (trust to find) and invites action. The visual direction makes use of iconography that truly represents furniture.")
        + '<div class="fg-grid is-3">' + "".join(f'<div class="fg-card fg-note"><h4><i></i>{a}</h4><p>{b}</p></div>' for a, b in prism) + "</div>")
    lg = band(head("Logo", "Single line logo", "Recognizable ‘F’ + dot as the brand mark", "The ‘F’ visualizes a reaching movement; inviting action", "A matching word mark in both style and weight")
        + f'<div class="fg-card fg-pane is-wide is-white">{logo("fg-logo")}</div>', "is-gray")
    # the violet pillow (2) is in the social stories, so that color is shown without its photo
    fabs = "".join(f'<figure class="fg-card fg-fab" style="background:{h};color:{ink(h) if n != "Amber yellow" else "#111"}"><figcaption>{n}</figcaption>{img(f"fab{i}", 153, 325, "") if i != 2 else ""}</figure>' for i, (n, h) in enumerate(zip(FAB, FABHEX), 1))
    col = band(head("Color", "The color palette is drawn from the world of interior design", "Black and white forming a solid base", "A set of bright tones that are vibrant and provide the brand with energy",
                    "A smaller set of soft tones to adjust the tone where necessary or to provide a neutral yet warm base")
        + f'<h4 class="fg-sub">Drawing from the world of interior design</h4><div class="fg-fabs">{fabs}</div>'
        + '<h4 class="fg-sub">Primary colors</h4>' + sws("is-p", "#010101", "#FFFFFF")
        + '<h4 class="fg-sub">Secondary colors: vibrant tones</h4>' + sws("is-v", *VIVID)
        + '<h4 class="fg-sub">Secondary colors: soft tones</h4>' + sws("is-s", *SOFT)
        + '<h4 class="fg-sub">Website specific colors</h4><div class="fg-web">'
        + f'<figure>{sws("", "#6B59FF")}<figcaption>Primary action color</figcaption></figure><figure>{sws("", "#E9014D")}<figcaption>Promotional colors (sale)</figcaption></figure>'
        + f'<figure class="is-grey">{sws("is-w", *WEB)}<figcaption>Warm grey tones for UI based on McKinsey design</figcaption></figure></div>')
    ABC = "ABCDEFGHIJKLMNOPQRSTUVWXYZ<br>abcdefghijklmnopqrstuvwxyz"
    ax = "".join(f'<div><p class="fg-wt">Axiforma {n}</p><p class="fg-abc" style="font-weight:{w}">{ABC}</p></div>' for n, w in (("Extra Bold", 800), ("Bold", 700), ("Semi Bold", 600), ("Medium", 500), ("Regular", 400)))
    fk = "".join(f'<div><p class="fg-wt">FK Roman {n}</p>{spec("fk-" + n.lower(), "FK Roman " + n + " alphabet")}</div>' for n in ("Black", "Bold", "Medium", "Regular"))
    ty = band(head("Typography", "Axiforma is the primary typeface", "Axiforma is a modern sans-serif design with enough character to stand out in large and smaller sizes", "The details of Axiforma reference forms of the logo",
                   "FK Roman is the secondary typeface", "FK Roman is a serif design that can contrast the Axiforma and provide a wider range for communication")
        + f"""<div class="fg-grid is-2 fg-faces"><div class="fg-card fg-face is-white"><h4>Primary typeface: Axiforma</h4>{ax}</div><div class="fg-card fg-face is-mauve"><h4>Secondary typeface: FK Roman</h4>{fk}</div></div>
<div class="fg-card fg-hier is-white"><h4>Example hierarchy</h4><dl>
  <div><dt>Axiforma Medium</dt><dd class="s2">The place for all your furniture</dd></div>
  <div><dt>Axiforma Book</dt><dd class="s3">Aenean lacinia bibendum nulla sed consectetur. Sociis late nat oque penatibus et magnis dis parturient montes, nascetur ridiculus mus. Aenean lacinia bibum nulla sed consectetur. Nulla vitae elit libero, a phare.</dd></div>
  <div><dt>FK Roman Regular /<br>Axiforma Book</dt><dd><p class="s4">Example subheading</p><p class="s5">Nullam quis risus eget urna mollis ornare vel eu leo. Curabitur blandit tempus porttitor. Vivamus sagittis lacus vel augue laoreet rutrum faucibus dolor auctor. Praesent commodo cursus magna, vel scelerisque nisl consectetur et.</p></dd></div></dl></div>""", "is-gray")
    pals = [("#B47FF3", "#fff"), ("#FFA903", "#111"), ("#01336F", "#fff"), ("#65CAD0", "#111"), ("#7B002D", "#fff"), ("#D3EADC", "#111"), ("#D44405", "#fff")]
    disc = "".join(f'<li><button type="button" class="fg-disc" style="--b:{pals[i % 7][0]};--c:{pals[i % 7][1]}" aria-pressed="false" aria-label="{NAMES[k]} icon">{icon(k)}</button></li>' for i, k in enumerate(ORDER))
    ic = band(head("Iconography", "A set of icons that illustrate products and product categories", "The iconography is characterized by rounded lines", "The sophisticated forms and elegant lines contribute to a recognizable brand")
        + f'<ul class="fg-icons">{disc}</ul>')
    # Each picture appears once on the whole page: anything used by the website, campaign or social work is left out here.
    # (the website prototype's own pictures don't count: they sit further down its pages)
    def strip(t, w, h, items): return (f'<div class="fg-strip"><h4>{t}</h4><div class="fg-row" tabindex="0" role="group" aria-label="{t}">' + "".join(img(k, w, h, a) for k, a in items) + "</div></div>")
    ph = band(head("Photography", "There are three kinds of photography:")
        + strip("Furniture in context", 817, 688, [("ctx1", "Mustard velvet armchair"), ("ctx2", "White floor lamp by a window"), ("ctx4", "Red velvet sofa in a red room"), ("ctx5", "Leather headboard with striped cushions")])
        + strip("Cut out furniture", 817, 457, [("cut1", "Cream armchair on sand"), ("cut2", "Pink shell chair on violet"), ("cut3", "Wishbone chair on forest green"), ("cut4", "Yellow sofa on amber"), ("cut5", "Round table on violet"), ("cut6", "Arc lamp on olive"), ("cut8", "Pendant lights on midnight blue")])
        + strip("People interacting with furniture", 817, 688, [("ppl2", "Woman standing by a bookcase"), ("ppl3", "Two children on a patterned rug"), ("ppl5", "Child lying on a bed"), ("ppl6", "Man leaning back on a sofa")]), "is-gray")
    seq = "".join(f'<span class="fg-f" style="background:{b};color:{c}">{icon(k)}</span>' for k, (b, c) in zip(["sofa", "lamp", "armchair", "sideboard", "pendant"], pals))
    mo = band(head("Motion", "The logo animation evolves around reaching out and showing the broad range of products by transforming into the brand’s colorful iconography.")
        + f'<div class="fg-stage"><div class="fg-morph">{seq}<span class="fg-f is-mark on">{mark()}</span></div><button type="button" class="fg-play">Play again</button></div>')
    return f"""<section class="sec fg" aria-label="Furniture.com brand guidelines">
<link rel="stylesheet" href="{r}css/furniture-guide.css?v={ver}">
<h2 class="sec-h">Brand guidelines</h2>
<div class="fg-site">
{hero}{idea}{lg}{col}{ty}{ic}{ph}{work(r)}{mo}
</div>
<script src="{r}js/furniture-guide.js?v={ver}" defer></script>
</section>"""

STORIES = [[("11", "Search it, woman on her phone"), ("12", "Find it, search field on teal"), ("13", "Buy it, green velvet sofa"), ("14", "Search it. Find it. Buy it., violet sofa")],
           [("21", "Search it, woman by a doorway"), ("22", "Find it, search field on violet"), ("23", "Buy it, violet bedding"), ("24", "Build your space")],
           [("31", "Search it, woman with a tablet"), ("32", "Find it, search field on sand"), ("33", "Buy it, white sofa")]]
PROMOS = [("home", "Everything for your home", 1350), ("chair", "The chair for you", 1350), ("find-chair", "Find it, orange armchair", 1154), ("find-lamp", "Find it, arc lamp", 1154),
          ("living-room", "Everything for your living room", 1350), ("family", "Room for the whole family", 1350), ("search-find-buy", "Search it, Find it, Buy it", 1350), ("place", "The place for all your furniture", 1350),
          ("bedroom", "Everything for your bedroom", 1350), ("billboard", "Search it, Find it, Buy it on a city billboard", 1350)]

def work(r):
    """The Art direction chapter. Campaign pieces two in a row (each opens large) and social stories on three phones (tap or swipe through),
    cut out of the presentation slides: no black ground, no page numbers. Interaction: js/furniture-guide.js."""
    a = f"{r}assets/furniture/work/"
    promos = "".join(f'<button type="button" class="fw-promo" data-full="{a}{n}-2400.webp" aria-label="Enlarge: {esc(t)}"><img src="{a}{n}-1200.webp" srcset="{a}{n}-1200.webp 1200w, {a}{n}-2400.webp 2400w" sizes="(max-width: 700px) 96vw, 48vw" width="2400" height="{h}" alt="{esc(t)}" loading="lazy" decoding="async"></button>' for n, t, h in PROMOS)
    phones = "".join(f'<div class="fw-story"><div class="fw-phone"><div class="fw-screen" tabindex="0" role="group" aria-label="Story {i}, swipe or tap for the next screen">'
                     + "".join(f'<img src="{a}story-{n}.webp" width="814" height="1664" alt="{esc(t)}" loading="lazy" decoding="async">' for n, t in st)
                     + '</div></div><div class="fw-dots">' + "".join(f'<button type="button" aria-label="Screen {k}"{" aria-current=true" if k == 1 else ""}></button>' for k in range(1, len(st) + 1)) + "</div></div>" for i, st in enumerate(STORIES, 1))
    return f"""<div class="fg-band fw"><div class="fg-head"><h3 class="fg-h" data-split>Art direction</h3><i class="fg-rule" aria-hidden="true"></i></div>
<div class="fg-strip"><h4>Campaign</h4><div class="fw-promos">{promos}</div>
<dialog class="fw-big" aria-label="Campaign piece, enlarged"><img alt=""><button type="button" class="fw-x" aria-label="Close">×</button></dialog></div>
<div class="fg-strip"><h4>Social media</h4><div class="fw-phones">{phones}</div></div></div>"""
