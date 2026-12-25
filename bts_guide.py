"""BTS Advocaten brand book: a live section on the project page.

Nothing here is a picture: the wordmark and both sides of the business card are set in the identity's own two
typefaces (PP Mori Regular, PP Eiko Regular) at the sizes and positions measured from the artwork; the colours are
the website's. Wording is only what the identity itself carries. Interaction: js/bts-guide.js.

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
  <label class="bg-size"><span>Size</span><input type="range" min="24" max="100" value="100" aria-label="{name} size"></label>
  <div class="bg-spec"><p class="bg-big" aria-hidden="true">{big}</p><div class="bg-gl">{gl}</div></div></div>"""

def html(r, ver):
    cols = "".join(f'<button type="button" class="bg-c" style="background:{h}" data-hex="{h}" aria-label="Copy {h}"><span>{h}</span><span>{rgb(h)}</span></button>' for h in COLORS)
    grounds = "".join(f'<button type="button" data-g="{g}" aria-pressed="{"true" if g == "white" else "false"}">{t}</button>' for g, t in (("white", "#FFFFFF"), ("sky", "#D8F1FA")))
    return f"""<section class="sec bg" aria-label="BTS Advocaten brand book"><link rel="stylesheet" href="{r}css/bts-guide.css?v={ver}">
<h2 class="sec-h">Brand book</h2>
<div class="bg-book">
<div class="bg-ch"><h3>Logo</h3><div class="bg-body"><div class="bg-stage" data-g="white" role="img" aria-label="Bektesevic Ter Steeg Advocaten wordmark">
  <p class="bg-word"><span>BEKTESEVIC</span><span>TER STEEG</span><span class="bg-e">ADVOCATEN</span></p></div>
  <div class="bg-pick" role="group" aria-label="Ground">{grounds}</div></div></div>
<div class="bg-ch"><h3>Color</h3><div class="bg-body"><div class="bg-cols">{cols}</div><p class="bg-say" role="status">Select a color to copy it</p></div></div>
<div class="bg-ch"><h3>Type</h3><div class="bg-body">{"".join(face(*f) for f in FACES)}</div></div>
<div class="bg-ch"><h3>Business card</h3><div class="bg-body"><div class="bg-desk">
  <div class="bg-card"><p style="--y:123"><span class="bg-w">BEKTESEVIC TER STEEG</span><span class="bg-e">ADVOCATEN</span></p>
    <p style="--y:310"><span>BTSADVOCATEN.NL</span><span>+31 (0) 20 215 15 03</span></p>
    <p style="--y:490" class="bg-e"><span>KEIZERSGRACHT 332</span><span>1016 EZ AMSTERDAM</span></p></div>
  <div class="bg-card"><p style="--y:126"><span class="bg-w">LAURA TER STEEG</span></p>
    <p style="--y:450" class="bg-e"><span>+31 (0) 634 35 65 98</span><span>LAURA@</span><span>BTSADVOCATEN.NL</span></p></div></div></div></div>
</div><script src="{r}js/bts-guide.js?v={ver}" defer></script></section>"""
