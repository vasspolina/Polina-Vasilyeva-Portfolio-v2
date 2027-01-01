"""Van Meekren Advocatuur brand book: a live section on the project page.

Nothing here is a picture: the wordmark, the business card and the invoice are set in the identity's own two typefaces
(PP Editorial New Ultralight, PP Mori ExtraLight) at the proportions measured from the artwork, and the colours
are the website's. Wording is only what the identity itself carries. Interaction: js/van-guide.js.

    import van_guide; van_guide.html("../", VER)
"""
COLORS = ["#E8F0FE", "#002E6D", "#B32A1C", "#0E1ADF"]
import specimen
FACES = {"serif": ("PP Editorial New Ultralight", "var(--serif)", "prototypes/van-meekren/fonts/PPEditorialNew-Ultralight.woff2", 400),
         "sans": ("PP Mori ExtraLight", "var(--sans)", "prototypes/van-meekren/fonts/PPMori-Extralight.woff2", 400)}
# the specimen's words are the website's own (prototypes/van-meekren/team.html) and the business card's
BIO = ["Bram Horenblas is a criminal lawyer at heart. He earned his bachelor’s degree in law cum laude in two years while completing his studies in history. In 2015, Bram completed his master’s degree in criminal law.",
       "Bram enjoyed his training as a lawyer at a large commercial corporate law firm. There he advised companies on financial-economic criminal law and health law. He has been building on this ever since. He has never lost his interest in social issues.",
       "Since 2023, Bram has also been involved as a (guest) lecturer at the Law Firm School of the UvA. At the Law Firm School, motivated students are given the opportunity to work out a stimulating case from practice under supervision."]
TYPE = [{"kind": "fit", "face": "serif", "text": "Van Meekren"},
        [{"kind": "text", "face": "serif", "text": BIO[0]}, {"kind": "text", "face": "sans", "text": BIO[1]}, {"kind": "text", "face": "serif", "text": BIO[2]}],
        {"kind": "para", "face": "sans", "text": "In recent years, he worked in the criminal law section of the renowned Prakken d’Oliveira Human Rights Lawyers. In 2023, he founded Van Meekren Advocatuur.", "ink": "var(--red)"},
        {"kind": "stack", "face": "serif", "text": ["Herengracht 478", "1017 CB Amsterdam"], "ink": "#0e1adf", "half": False},
        {"kind": "fit", "face": "sans", "text": "Advocatuur", "ink": "var(--red)"}]

def rgb(h): return ", ".join(str(int(h[i:i+2], 16)) for i in (1, 3, 5))
def word(cls): return f'<p class="{cls}"><span class="vg-s">Van Meekren</span><span class="vg-a">Advocatuur</span></p>'

# invoice: a template, so number, dates and amounts stay zeros; the services are the website's fields of expertise, the foot is the website's
WORK = [("00-00-0000", "Criminal law", "0.0"), ("00-00-0000", "Health law", "0.0"), ("00-00-0000", "General civil law", "0.0")]
def invoice():
    rows = "".join(f'<p><span>{d}</span><span class="vg-s">{t}</span><span>{h}</span><span>0.00</span></p>' for d, t, h in WORK)
    sums = "".join(f'<p{c}><span></span><span>{t}</span><span></span><span>{v}</span></p>' for t, v, c in (("Subtotal", "0.00", ""), ("VAT 21%", "0.00", ""), ("Total", "\u20ac 0.00", ' class="vg-total"')))
    return f"""<div class="vg-sheet" role="img" aria-label="Invoice">{word("vg-logo")}
  <p class="vg-no"><span class="vg-s">Invoice</span><span>0000-000</span><span>00-00-0000</span></p>
  <div class="vg-rows">{rows}</div><div class="vg-rows vg-sums">{sums}</div>
  <p class="vg-foot"><span>Herengracht 478<br>1017 CB Amsterdam</span><span>T: +31 (0)20 303 3899<br>E: info@<span class="vg-r">vanmeekren.nl</span></span><span>KvK: 89512804</span></p></div>"""

def html(r, ver):
    cols = "".join(f'<button type="button" class="vg-c" style="background:{h}" data-hex="{h}" aria-label="Copy {h}"><span>{h}</span><span>{rgb(h)}</span></button>' for h in COLORS)
    grounds = "".join(f'<button type="button" data-g="{g}" aria-pressed="{"true" if g == "blue" else "false"}">{t}</button>' for g, t in (("blue", "#E8F0FE"), ("white", "#FFFFFF")))
    return f"""<section class="sec vg" aria-label="Van Meekren Advocatuur brand book"><link rel="stylesheet" href="{r}css/van-guide.css?v={ver}">{specimen.links(r, ver)}
<h2 class="sec-h">Brand book</h2>
<div class="vg-book">
<div class="vg-ch"><h3>Logo</h3><div class="vg-body"><div class="vg-stage" data-g="blue" role="img" aria-label="Van Meekren Advocatuur wordmark">{word("vg-word")}</div>
  <div class="vg-pick" role="group" aria-label="Ground">{grounds}</div></div></div>
<div class="vg-ch"><h3>Color</h3><div class="vg-body"><div class="vg-cols">{cols}</div><p class="vg-say" role="status">Select a color to copy it</p></div></div>
<div class="vg-ch"><h3>Type</h3><div class="vg-body">{specimen.html(FACES, TYPE)}</div></div>
<div class="vg-ch"><h3>Business card</h3><div class="vg-body"><div class="vg-desk"><div class="vg-card">{word("vg-logo")}
  <p class="vg-who"><span class="vg-s">A.J. (Bram) Horenblas</span><span>+31 (0)6 5335 0364</span><span>bram.horenblas@ <span class="vg-r">vanmeekren.nl</span></span><span>Herengracht 478</span><span>1017 CB Amsterdam</span></p></div></div></div></div>
<div class="vg-ch"><h3>Invoice</h3><div class="vg-body"><div class="vg-desk">{invoice()}</div></div></div>
</div><script src="{r}js/van-guide.js?v={ver}" defer></script></section>"""
