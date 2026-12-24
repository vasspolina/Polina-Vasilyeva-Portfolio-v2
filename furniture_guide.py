"""Furniture.com brand guidelines (September 2022), digitised: a live section on the Furniture.com page.

Text is live in Axiforma; the logo, icons, patterns and colour are vector. Only photographs come from the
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
VIVID = [("Iris", "#6B59FF", "Primary action"), ("Orchid violet", "#B47FF3", ""), ("Sky blue", "#65CAD0", ""), ("Amber yellow", "#FFA903", ""), ("Red", "#E9014D", "Promotion and sale"),
         ("Midnight blue", "#01336F", ""), ("Teal blue", "#008085", ""), ("Forest green", "#254001", ""), ("Olive green", "#5F7800", ""), ("Rusty orange", "#D44405", ""), ("Burgundy red", "#7B002D", "")]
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
def card(t, p): return f'<div class="fg-card fg-note"><h4><i></i>{esc(t)}</h4><p>{esc(p)}</p></div>'
def sw(h, name="", role="", cls=""):
    return (f'<button type="button" class="fg-sw {cls}" data-hex="{h}" style="background:{h};color:{ink(h)}" aria-label="Copy {(name + " ") if name else ""}{h}">'
            f'<span>{name}{f"<small>{role}</small>" if role else ""}</span><b>{h}</b></button>')

def html(r, ver):
    g = f"{r}assets/furniture/guide/"
    def img(k, w, h, alt): return f'<img src="{g}{k}.webp" width="{w}" height="{h}" alt="{esc(alt)}" loading="lazy" decoding="async">'
    hero = f"""<div class="fg-hero"><canvas class="fg-dots" data-mark="{MARK}" aria-hidden="true"></canvas>
  <h3 class="fg-title">{line("The home")}{line("of furniture")}</h3></div>"""
    idea = band(head("Trusted as the place to find", "Furniture.com is the home of furniture, trusted as the place to find. The F mark visualizes this by suggesting a reaching movement, and invites action.",
                     "The visual direction makes use of iconography that truly represents furniture.")
        + '<div class="fg-grid is-3">' + card("Inviting action", "Search comes first. Every page opens with a way to start looking.")
        + card("Trust to find", "A calm base in black and white lets the products be found.")
        + card("A household name", "The ambition is to become a household name in furniture.") + "</div>")
    lg = band(head("Logo", "A single line logo. The F and its dot form a recognizable brand mark, and the word mark matches it in style and weight.")
        + f'<div class="fg-card fg-pane is-wide is-white">{logo("fg-logo")}</div>', "is-gray")
    col = band(head("Color", "The palette is drawn from the world of interior design. Black and white give it a solid base.",
                    "Bright tones bring energy. A smaller set of soft tones adjusts the mood, for a base that is neutral yet warm.")
        + '<div class="fg-fabs">' + "".join(f'<figure class="fg-card">{img(f"fab{i}", 153, 325, "")}<figcaption>{n}</figcaption></figure>' for i, n in enumerate(FAB, 1) if i not in (3, 7)) + "</div>"  # 3 and 7 are seen elsewhere on the page
        + '<h4 class="fg-sub">Vibrant</h4><div class="fg-sws is-v">' + "".join(sw(h, n, ro) for n, h, ro in VIVID) + "</div>"
        + '<h4 class="fg-sub">Soft</h4><div class="fg-sws is-8">' + "".join(sw(h) for h in SOFT) + "</div>"
        + '<h4 class="fg-sub">Base</h4><div class="fg-sws is-7">' + "".join(sw(h) for h in WEB + ["#FFFFFF"]) + '</div><p class="fg-say" role="status">Select a color to copy its value.</p>')
    ty = band(head("Typography", "Axiforma leads. It is a modern sans with enough character to stand out large and small, and its details echo the forms of the logo.",
                   "FK Roman is the second voice, a serif that contrasts with Axiforma and widens the range.")
        + f"""<div class="fg-grid is-2 fg-faces"><div class="fg-card fg-face is-white"><p class="fg-aa">Aa</p><p class="fg-fn">Axiforma</p>
    <div class="fg-wts"><p style="font-weight:400">Regular</p><p style="font-weight:500">Medium</p><p style="font-weight:600">SemiBold</p><p style="font-weight:700">Bold</p></div></div>
  <div class="fg-card fg-face is-mauve"><div class="fg-fk">{spec("fk-regular", "FK Roman Regular specimen")}{spec("fk-medium", "FK Roman Medium specimen")}{spec("fk-bold", "FK Roman Bold specimen")}{spec("fk-black", "FK Roman Black specimen")}</div><p class="fg-fn">FK Roman</p><div class="fg-wts"><p>Regular</p><p>Medium</p><p>Bold</p><p>Black</p></div></div></div>
<div class="fg-card fg-hier is-white"><dl>
  <div><dt>FK Roman Regular</dt><dd class="s1">New</dd></div>
  <div><dt>Axiforma Medium</dt><dd class="s2">The place for all your furniture</dd></div>
  <div><dt>Axiforma Book</dt><dd class="s3">Search one place for sofas, tables, beds and lighting, then see what is near you.</dd></div>
  <div><dt>FK Roman Regular</dt><dd class="s4">Find the perfect piece</dd></div>
  <div><dt>Axiforma Medium</dt><dd><span class="fg-btn">Start shopping</span></dd></div></dl></div>""", "is-gray")
    pals = [("#B47FF3", "#fff"), ("#FFA903", "#111"), ("#01336F", "#fff"), ("#65CAD0", "#111"), ("#7B002D", "#fff"), ("#D3EADC", "#111"), ("#D44405", "#fff")]
    disc = "".join(f'<li><button type="button" class="fg-disc" style="--b:{pals[i % 7][0]};--c:{pals[i % 7][1]}" aria-pressed="false" aria-label="{NAMES[k]}">{icon(k)}</button>{NAMES[k]}</li>' for i, k in enumerate(ORDER))
    ic = band(head("Iconography", "Icons illustrate products and categories. Rounded lines draw sophisticated forms, and each icon sits in a circle.")
        + f'<ul class="fg-icons">{disc}</ul>')
    # Each picture appears once on the whole page: anything used by the website, campaign or social work is left out here.
    def photos(t, p, w, h, items): return (f'<div class="fg-strip"><h4>{t}</h4><p>{p}</p><div class="fg-grid is-2 fg-photos">' + "".join(f'<div class="fg-card">{img(k, w, h, a)}</div>' for k, a in items) + "</div></div>")
    ph = band(head("Photography")
        + photos("In context", "Furniture in the rooms it belongs to.", 817, 688, [("ctx1", "Mustard velvet armchair"), ("ctx2", "White floor lamp by a window"), ("ctx4", "Red velvet sofa in a red room"), ("ctx5", "Leather headboard with striped cushions")])
        + photos("Cut out", "A single piece on a color from the palette.", 817, 457, [("cut1", "Cream armchair on sand"), ("cut3", "Wishbone chair on forest green"), ("cut5", "Round table on violet"), ("cut6", "Arc lamp on olive")])
        + photos("People", "People at ease with their furniture.", 817, 688, [("ppl2", "Woman standing by a bookcase"), ("ppl6", "Man leaning back on a sofa")]), "is-gray")
    seq = "".join(f'<span class="fg-f" style="background:{b};color:{c}">{icon(k)}</span>' for k, (b, c) in zip(["sofa", "lamp", "armchair", "sideboard", "pendant"], pals))
    mo = band(head("Motion", "The animation reaches out from the mark and shows the range of products by turning into the icons.")
        + f'<div class="fg-stage"><div class="fg-morph">{seq}<span class="fg-f is-mark on">{mark()}</span></div><button type="button" class="fg-play">Play again</button></div>')
    return f"""<section class="sec fg" aria-label="Furniture.com brand guidelines">
<link rel="stylesheet" href="{r}css/furniture-guide.css?v={ver}">
<h2 class="sec-h">Brand guidelines</h2>
<div class="fg-site">
{hero}{idea}{lg}{col}{ty}{ic}{ph}{mo}
</div>
<script src="{r}js/furniture-guide.js?v={ver}" defer></script>
</section>"""

STORIES = ["Search it, woman on her phone", "Find it, search field on teal", "Buy it, green velvet sofa", "Search it, woman by a doorway", "Search it, woman with a tablet",
           "Buy it, violet bedding", "Buy it, white armchair", "Build your space", "Search it. Find it. Buy it., violet sofa"]

def work(r):
    """Social, display and billboard work, cut out of the presentation slides: no black ground, no page numbers."""
    a = f"{r}assets/furniture/work/"
    def im(n, w, h, alt): return f'<img src="{a}{n}.webp" width="{w}" height="{h}" alt="{esc(alt)}" loading="lazy" decoding="async">'
    phones = "".join(f'<div class="fw-phone">{im(f"story-{i}", 815, 1666, t)}</div>' for i, t in enumerate(STORIES, 1))
    return f"""<section class="sec fw" aria-label="Social media"><h2 class="sec-h">Social media</h2><div class="fw-phones">{phones}</div></section>
<section class="sec fw" aria-label="Posts, display and out of home"><h2 class="sec-h">Posts, display and out of home</h2>
<div class="fw-ad">{im("display", 2997, 749, "Your new chair is waiting, display banner")}</div>
<div class="fw-pair"><div class="fw-bill">{im("billboard", 2400, 1602, "Search it, Find it, Buy it on a city billboard")}</div><div class="fw-post">{im("post", 1336, 1737, "Everything for your bedroom, social post")}</div></div></section>"""
