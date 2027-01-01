"""BTS Advocaten brand book: a live section on the project page.

Nothing here is a picture: the wordmark and both sides of the business card are set in the identity's own two
typefaces (PP Mori Regular, PP Eiko Regular) at the sizes and positions measured from the artwork; the colours are
the website's. The wordmark moves with the website's own mark.js; the type tiles, the letter and the invoice take their words from the website. The art direction notes are written for this page. Interaction: js/bts-guide.js.

    import bts_guide; bts_guide.html("../", VER)
"""
import os
from fontTools.ttLib import TTFont
import specimen

COLORS = ["#5A000F", "#EC180E", "#D8F1FA", "#0808FF"]
FACES = {"sans": ("PP Mori Regular", "PPMori-Regular"), "serif": ("PP Eiko Regular", "PPEiko-Regular")}
# type tiles: columns of six, typeface, ground, words from the website
TILES = [(6, "serif", "sky", "the citizen stands alone"), (3, "sans", "wine", "realism"), (3, "serif", "red", "ambition"),
         (2, "sans", "blue", "fraud"), (4, "serif", "white", "Supreme Court"), (6, "sans", "sky", "There is no body of law")]
_adv = {}

def rgb(h): return ", ".join(str(int(h[i:i+2], 16)) for i in (1, 3, 5))
def width(face, text):
    """Set width in em, so every line fills its tile without JS."""
    if face not in _adv:
        t = TTFont(os.path.join(os.path.dirname(os.path.abspath(__file__)), "prototypes/bts-advocaten/assets/fonts", FACES[face][1] + ".woff2"))
        _adv[face] = (t.getBestCmap(), t["hmtx"], t["head"].unitsPerEm)
    cmap, hmtx, upm = _adv[face]
    return sum(hmtx[cmap[ord(c)]][0] for c in text) / upm
def tile(span, face, ground, text):
    return (f'<div class="bg-tile is-{face}" data-g="{ground}" style="--n:{span};--w:{width(face, text):.3f}"><button type="button" class="bg-name" aria-label="Change the typeface">{FACES[face][0]}</button>'
            f'<p><span class="bg-try" contenteditable="plaintext-only" spellcheck="false" role="textbox" aria-label="Type to try it">{text}</span></p></div>')
# specimen: the website's own sentences, in both faces
SPEC_FACES = {k: (v[0], f"var(--{k})", f"prototypes/bts-advocaten/assets/fonts/{v[1]}.woff2", 400) for k, v in FACES.items()}
SPEC = [{"kind": "para", "face": "serif", "text": "There is no body of law in which the stakes are as high as in criminal law.", "ink": "var(--red)"},
        [{"kind": "text", "face": "sans", "text": "A government can profoundly infringe on the life of a citizen, and often, the citizen stands alone."},
         {"kind": "text", "face": "serif", "text": "In every case, we seek creative solutions and formulate innovative legal arguments aimed at achieving the best possible outcome."},
         {"kind": "text", "face": "sans", "text": "Our team combines realism with ambition. Each case receives the greatest possible care, and every day we continue deepening and broadening our legal knowledge."}],
        {"kind": "stack", "face": "sans", "text": ["the greatest", "possible care"], "ink": "#0808ff"}]

MARK = '<p class="bg-mark"><span>BEKTESEVIC</span><span>TER STEEG</span><span><span class="bg-e">ADVOCATEN</span></span></p>'
CONTACT = """<div class="bg-row bg-foot"><p>Contact</p><p>info@btsadvocaten.nl<br>+31 (0)20 215 15 03</p><p>Keizersgracht 332<br>1016 EZ Amsterdam</p><p>btsadvocaten.nl</p></div>"""
LETTER = f"""<div class="bg-sheet" role="img" aria-label="Letterhead">{MARK}
  <div class="bg-row bg-letter"><p>Letter</p><div><p>There is no body of law in which the stakes are as high as in <span class="bg-e">criminal law</span>. A government can profoundly infringe on the life of a citizen, and often, <span class="bg-e">the citizen stands alone</span>.</p>
  <p>In every case, we seek <span class="bg-e">creative solutions</span> and formulate <span class="bg-e">innovative legal arguments</span> aimed at achieving the best possible outcome.</p>
  <p>Our team combines <span class="bg-e">realism with ambition</span>. Each case receives <span class="bg-e">the greatest possible care</span>, and every day we continue <span class="bg-e">deepening and broadening our legal knowledge</span>.</p></div></div>
  <div class="bg-row bg-sign"><p></p><p>Laura ter Steeg<br><span class="bg-e">+31 (0)6 34 35 65 98<br>laura@btsadvocaten.nl</span></p></div>{CONTACT}</div>"""
# invoice: a template, so dates and amounts stay zeros; the services are the website's fields of expertise
WORK = [("January", [("00", "Criminal law", "0.0"), ("00", "Litigation before the Supreme Court", "0.0")]),
        ("February", [("00", "Support and representation of victims", "0.0"), ("00", "Financial crimes", "0.0"), ("00", "Legal assistance to a witness", "0.0")])]
def invoice():
    rows = "".join(f'<div class="bg-month">' + "".join(f'<p><span>{m if not i else ""}</span><span>{d}</span><span class="bg-e">{t}</span><span>{h}</span><span>0.00</span></p>' for i, (d, t, h) in enumerate(l)) + "</div>" for m, l in WORK)
    sums = "".join(f'<p{c}><span></span><span></span><span>{t}</span><span></span><span>{v}</span></p>' for t, v, c in (("Subtotal", "0.00", ""), ("VAT 21%", "0.00", ""), ("Total", "\u20ac 0.00", ' class="bg-total"')))
    return f"""<div class="bg-sheet" role="img" aria-label="Invoice">{MARK}
  <div class="bg-row bg-meta"><p>Invoice</p><p>2026-000</p><p>00.00.2026</p><p></p></div>
  <div class="bg-row"><p>Client</p><p>Name<br>Address</p></div>
  <div class="bg-row bg-work"><p>Services</p><div><p class="bg-heads"><span>2026</span><span></span><span></span><span>Hours</span><span>Amount</span></p>{rows}<div class="bg-month">{sums}</div></div></div>{CONTACT}</div>"""

# art direction: what the portraits do, one line each
PHOTO = [("Light", "One soft light from the side. Part of the face falls into shadow, the eyes stay sharp."),
         ("Frame", "Straight on, from the chest up, with the eyes in the upper third. Everyone at the same distance."),
         ("Background", "A plain gray wall and nothing else in the picture."),
         ("Clothing", "Dark and simple, so the face is what you see first."),
         ("Color", "Black and white. On the website the same portraits are printed in wine, #5A000F.")]

def html(r, ver):
    cols = "".join(f'<button type="button" class="bg-c" style="background:{h}" data-hex="{h}" aria-label="Copy {h}"><span>{h}</span><span>{rgb(h)}</span></button>' for h in COLORS)
    grounds = "".join(f'<button type="button" data-g="{g}" aria-pressed="{"true" if g == "white" else "false"}">{t}</button>' for g, t in (("white", "#FFFFFF"), ("sky", "#D8F1FA")))
    return f"""<section class="sec bg" aria-label="BTS Advocaten brand book"><link rel="stylesheet" href="{r}css/bts-guide.css?v={ver}">{specimen.links(r, ver)}
<h2 class="sec-h">Brand book</h2>
<div class="bg-book">
<div class="bg-ch"><h3>Logo</h3><div class="bg-body"><div class="bg-stage" data-g="white" role="img" aria-label="Bektesevic Ter Steeg Advocaten wordmark">
  <p class="bg-word"><span>BEKTESEVIC</span><span>TER STEEG</span><span><span class="bg-e">ADVOCATEN</span></span></p></div>
  <div class="bg-pick"><div role="group" aria-label="Ground">{grounds}</div><button type="button" class="bg-play" hidden>Pause</button></div></div></div>
<div class="bg-ch"><h3>Color</h3><div class="bg-body"><div class="bg-cols">{cols}</div><p class="bg-say" role="status">Select a color to copy it</p></div></div>
<div class="bg-ch is-wide"><h3>Type</h3><div class="bg-body"><div class="bg-tiles">{"".join(tile(*t) for t in TILES)}</div>{specimen.html(SPEC_FACES, SPEC)}</div></div>
<div class="bg-ch is-wide"><h3>Stationery</h3><div class="bg-body bg-sheets">{LETTER}{invoice()}</div></div>
<div class="bg-ch"><h3>Art direction</h3><div class="bg-body"><p class="bg-lead">Our lawyers look <span class="bg-e">straight at you</span>.</p>
  <div class="bg-shots">{"".join(f'<img src="{r}assets/bts-advocaten/portrait-{n}.webp" width="1067" height="1334" alt="{t}" loading="lazy" decoding="async">' for n, t in (("laura", "Portrait of Laura ter Steeg in black and white"), ("dino", "Portrait of Dino Bektesevic in black and white")))}</div>
  <dl class="bg-rules">{"".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in PHOTO)}</dl></div></div>
<div class="bg-ch"><h3>Business card</h3><div class="bg-body"><div class="bg-desk">
  <div class="bg-card"><p style="--y:123"><span class="bg-w">BEKTESEVIC TER STEEG</span><span><span class="bg-e">ADVOCATEN</span></span></p>
    <p style="--y:310"><span>BTSADVOCATEN.NL</span><span>+31 (0) 20 215 15 03</span></p>
    <p style="--y:490" class="bg-e"><span>KEIZERSGRACHT 332</span><span>1016 EZ AMSTERDAM</span></p></div>
  <div class="bg-card"><p style="--y:126"><span class="bg-w">LAURA TER STEEG</span></p>
    <p style="--y:450" class="bg-e"><span>+31 (0) 634 35 65 98</span><span>LAURA@</span><span>BTSADVOCATEN.NL</span></p></div></div></div></div>
</div><script src="{r}prototypes/bts-advocaten/assets/mark.js?v={ver}" defer></script><script src="{r}js/bts-guide.js?v={ver}" defer></script></section>"""
