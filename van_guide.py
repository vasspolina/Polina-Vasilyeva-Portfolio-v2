"""Van Meekren Advocatuur brand book: a live section on the project page.

Nothing here is a picture: the wordmark and the business card are set in the identity's own two typefaces
(PP Editorial New Ultralight, PP Telegraf Light) at the proportions measured from the artwork, and the colours
are the website's. Wording is only what the identity itself carries. Interaction: js/van-guide.js.

    import van_guide; van_guide.html("../", VER)
"""
COLORS = ["#E8F0FE", "#002E6D", "#B32A1C", "#0E1ADF"]
GLYPHS = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789&@().,:;!?"
FACES = [("serif", "PP Editorial New Ultralight", "Van Meekren", "V"), ("sans", "PP Telegraf Light", "Advocatuur", "A")]

def rgb(h): return ", ".join(str(int(h[i:i+2], 16)) for i in (1, 3, 5))
def word(cls): return f'<p class="{cls}"><span class="vg-s">Van Meekren</span><span class="vg-a">Advocatuur</span></p>'

def face(k, name, sample, big):
    gl = "".join(f'<button type="button">{g.replace("&", "&amp;")}</button>' for g in GLYPHS)
    return f"""<div class="vg-face is-{k}"><p class="vg-name">{name}</p>
  <p class="vg-try" contenteditable="plaintext-only" spellcheck="false" role="textbox" aria-label="{name}, type to try it">{sample}</p>
  <div class="vg-spec"><p class="vg-big" aria-hidden="true">{big}</p><div class="vg-gl">{gl}</div></div></div>"""

def html(r, ver):
    cols = "".join(f'<button type="button" class="vg-c" style="background:{h}" data-hex="{h}" aria-label="Copy {h}"><span>{h}</span><span>{rgb(h)}</span></button>' for h in COLORS)
    grounds = "".join(f'<button type="button" data-g="{g}" aria-pressed="{"true" if g == "blue" else "false"}">{t}</button>' for g, t in (("blue", "#E8F0FE"), ("white", "#FFFFFF")))
    return f"""<section class="sec vg" aria-label="Van Meekren Advocatuur brand book"><link rel="stylesheet" href="{r}css/van-guide.css?v={ver}">
<h2 class="sec-h">Brand book</h2>
<div class="vg-book">
<div class="vg-ch"><h3>Logo</h3><div class="vg-body"><div class="vg-stage" data-g="blue" role="img" aria-label="Van Meekren Advocatuur wordmark">{word("vg-word")}</div>
  <div class="vg-pick" role="group" aria-label="Ground">{grounds}</div></div></div>
<div class="vg-ch"><h3>Color</h3><div class="vg-body"><div class="vg-cols">{cols}</div><p class="vg-say" role="status">Select a color to copy it</p></div></div>
<div class="vg-ch"><h3>Type</h3><div class="vg-body">{"".join(face(*f) for f in FACES)}</div></div>
<div class="vg-ch"><h3>Art direction</h3><div class="vg-body vg-shots">
  <img src="{r}prototypes/van-meekren/img/herengracht.webp" width="2400" height="781" alt="Canal houses on the Herengracht, printed in navy on pale blue" loading="lazy" decoding="async">
  <img src="{r}prototypes/van-meekren/img/horenblas.webp" width="677" height="962" alt="Portrait of Bram Horenblas in front of the office" loading="lazy" decoding="async">
  <img src="{r}prototypes/van-meekren/img/janszen.webp" width="677" height="962" alt="Portrait of K. Janszen in front of the office" loading="lazy" decoding="async"></div></div>
<div class="vg-ch"><h3>Business card</h3><div class="vg-body"><div class="vg-desk"><div class="vg-card">{word("vg-logo")}
  <p class="vg-who"><span class="vg-s">A.J. (Bram) Horenblas</span><span>+31 (0)6 5335 0364</span><span>bram.horenblas@ <span class="vg-r">vanmeekren.nl</span></span><span>Herengracht 478</span><span>1017 CB Amsterdam</span></p></div></div></div></div>
</div><script src="{r}js/van-guide.js?v={ver}" defer></script></section>"""
