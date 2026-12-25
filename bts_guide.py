"""BTS Advocaten brand book: a live section on the project page.

Nothing here is a picture: the wordmark and both sides of the business card are set in the identity's own two
typefaces (PP Mori Regular, PP Eiko Regular) at the sizes and positions measured from the artwork; the colours are
the website's. The wordmark moves with the website's own mark.js; the text samples are the website's home page. Wording is only what the identity itself carries. Interaction: js/bts-guide.js.

    import bts_guide; bts_guide.html("../", VER)
"""
COLORS = ["#5A000F", "#EC180E", "#D8F1FA", "#0808FF"]
GLYPHS = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789&@().,:;!?"
FACES = [("sans", "PP Mori Regular", "BEKTESEVIC TER STEEG", "B"), ("serif", "PP Eiko Regular", "ADVOCATEN", "A")]

def rgb(h): return ", ".join(str(int(h[i:i+2], 16)) for i in (1, 3, 5))
def face(k, name, sample, big):
    gl = "".join(f'<button type="button">{g.replace("&", "&amp;")}</button>' for g in GLYPHS)
    return f"""<div class="bg-face is-{k}"><p class="bg-name">{name}</p>
  <p class="bg-try" contenteditable="plaintext-only" spellcheck="false" role="textbox" aria-label="{name}, type to try it">{sample}</p>
  <div class="bg-spec"><p class="bg-big" aria-hidden="true">{big}</p><div class="bg-gl">{gl}</div></div></div>"""

def html(r, ver):
    cols = "".join(f'<button type="button" class="bg-c" style="background:{h}" data-hex="{h}" aria-label="Copy {h}"><span>{h}</span><span>{rgb(h)}</span></button>' for h in COLORS)
    grounds = "".join(f'<button type="button" data-g="{g}" aria-pressed="{"true" if g == "white" else "false"}">{t}</button>' for g, t in (("white", "#FFFFFF"), ("sky", "#D8F1FA")))
    return f"""<section class="sec bg" aria-label="BTS Advocaten brand book"><link rel="stylesheet" href="{r}css/bts-guide.css?v={ver}">
<h2 class="sec-h">Brand book</h2>
<div class="bg-book">
<div class="bg-ch"><h3>Logo</h3><div class="bg-body"><div class="bg-stage" data-g="white" role="img" aria-label="Bektesevic Ter Steeg Advocaten wordmark">
  <p class="bg-word"><span>BEKTESEVIC</span><span>TER STEEG</span><span><span class="bg-e">ADVOCATEN</span></span></p></div>
  <div class="bg-pick"><div role="group" aria-label="Ground">{grounds}</div><button type="button" class="bg-play" hidden>Pause</button></div>
  <div class="bg-lock"><div class="bg-front" role="img" aria-label="Wordmark centered, website front page"><p><span><b>B</b>EKTESEVIC</span><span><b>T</b>ER <b>S</b>TEEG</span><span><span class="bg-e">ADVOCATEN</span></span></p></div>
  <div class="bg-head" role="img" aria-label="Wordmark, website header"><p><span><b>B</b>EKTESEVIC</span><span><b>T</b>ER <b>S</b>TEEG</span><span><span class="bg-e">ADVOCATEN</span></span></p></div></div></div></div>
<div class="bg-ch"><h3>Color</h3><div class="bg-body"><div class="bg-cols">{cols}</div><p class="bg-say" role="status">Select a color to copy it</p></div></div>
<div class="bg-ch"><h3>Type</h3><div class="bg-body">{"".join(face(*f) for f in FACES)}</div></div>
<div class="bg-ch"><h3>Text</h3><div class="bg-body bg-read">
  <div><p>There is no body of law in which the stakes are as high as in <span class="bg-e">criminal law</span>. A government can profoundly infringe on the life of a citizen, and often, <span class="bg-e">the citizen stands alone</span>.</p></div>
  <div class="is-sky"><p>In every case, we seek <span class="bg-e">creative solutions</span> and formulate <span class="bg-e">innovative legal arguments</span> aimed at achieving the best possible outcome.</p></div></div></div>
<div class="bg-ch"><h3>Art direction</h3><div class="bg-body bg-shots">{"".join(f'<img src="{r}prototypes/bts-advocaten/assets/{n}.png" width="550" height="550" alt="{t}" loading="lazy" decoding="async">' for n, t in (("dino", "Portrait of Dino Bektesevic in black and white"), ("laura", "Portrait of Laura ter Steeg in black and white"), ("lotte", "Portrait of Lotte in black and white")))}</div></div>
<div class="bg-ch"><h3>Business card</h3><div class="bg-body"><div class="bg-desk">
  <div class="bg-card"><p style="--y:123"><span class="bg-w">BEKTESEVIC TER STEEG</span><span><span class="bg-e">ADVOCATEN</span></span></p>
    <p style="--y:310"><span>BTSADVOCATEN.NL</span><span>+31 (0) 20 215 15 03</span></p>
    <p style="--y:490" class="bg-e"><span>KEIZERSGRACHT 332</span><span>1016 EZ AMSTERDAM</span></p></div>
  <div class="bg-card"><p style="--y:126"><span class="bg-w">LAURA TER STEEG</span></p>
    <p style="--y:450" class="bg-e"><span>+31 (0) 634 35 65 98</span><span>LAURA@</span><span>BTSADVOCATEN.NL</span></p></div></div></div></div>
</div><script src="{r}prototypes/bts-advocaten/assets/mark.js?v={ver}" defer></script><script src="{r}js/bts-guide.js?v={ver}" defer></script></section>"""
