"""Alexander Wang flagship guidelines, in black and white: façade, logo, type, gradient, stores, live on the project page.

Photos sit in grayscale and light up in color on hover or tap, the way the stores do. The façade is drawn from the
head-on photograph (aw_art.py writes facade.svg and the wordmarks), its tubes, letters and windows run on their own; the opening photo stays lit.
Interaction: js/aw-flag.js. Words are the project's own captions. The section is complete without JS.
"""
import glob, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
D = "assets/alexander-wang/"
# The blue is read off the store wall (b040-2), the rest off the two finished videos.
BLUE = ["#2C60F0", "#5166F1", "#8575F4", "#B374F6"]
STOPS = [("blue", "Gradient video installation", 800, 960, BLUE),
         ("beijing-gradient", "The gradient, running", 800, 960, ["#CC0061", "#EF389F", "#DF00B5", "#A533E1"]),
         ("gradient-strip", "The gradient, LED strip", 2880, 312, ["#FCFEB2", "#FCEBBC", "#FBD2C5", "#FBB9CF"])]
# heading, line under it, photos (name, width, height, alt)
STORES = [("Gradient installation", "", [("b038", 1557, 832, "Ribbed wall and a pink gradient room behind the lit logo"), ("drop04", 1443, 1299, "Main entrance, blue and red room")]),
          ("Retail", "Video installation, animation", [("b040-1", 1182, 1563, "Storefront at night, logo over lit tubes"), ("b040-2", 1193, 1696, "Table on scaffold legs in front of the gradient wall"),
                       ("b041-1", 1182, 1692, "Display table beside a mirrored column"), ("b041-2", 1193, 1696, "Logo on the glass, gradient behind"),
                       ("b043", 1557, 878, "Stepped mirror display in front of the gradient wall"), ("b042", 797, 450, "Mall storefront with a ribbed metal fascia")]),
          ("Sanya Haitang Bay", "3D catwalk animation", [("b044-1", 1404, 1606, "Catwalk figures on the walls around a stepped display"), ("b044-2", 1404, 1606, "A catwalk figure crossing the wall"),
                       ("b045-1", 1404, 1692, "Storefront entrance under the ribbed fascia"), ("b045-2", 1404, 1688, "The store from outside at night")]),
          ("New York flagship", "3D avatar", [("ny-avatar", 3822, 2142, "The avatar across the store walls"), ("b047", 1557, 878, "The avatar above the display units")])]

def html(r, ver):
    def photo(n, w, h, alt, sizes, lit=False):
        v = sorted((int(m.group(1)), os.path.basename(f)) for f in glob.glob(f"{HERE}/{D}{n}-*.webp") if (m := re.search(rf"/{re.escape(n)}-(\d+)\.webp$", f)))
        src = next((f for k, f in v if k >= 1200), v[-1][1])
        return (f'<button type="button" class="fl-ph" aria-pressed="{str(lit).lower()}" aria-label="Show in color: {alt}" style="--ar:{w / h:.4f}">'
                f'<img src="{r}{D}{src}" srcset="{", ".join(f"{r}{D}{f} {k}w" for k, f in v)}" sizes="{sizes}" width="{w}" height="{h}" alt="{alt}" loading="lazy" decoding="async"></button>')
    art = lambda n, alt="": f'<img src="{r}{D}guide/{n}.svg?v={ver}" alt="{alt}" loading="lazy" decoding="async">'
    def video(n, w, h, alt):
        if n == "blue": return f'<div class="fl-blue" role="img" aria-label="{alt}" style="background-image:linear-gradient({",".join(BLUE)})"></div>'
        p = {"beijing-gradient": "beijing-gradient-800", "gradient-strip": "gradient-strip-2400"}[n]
        return f'<video src="{r}{D}{n}.mp4" poster="{r}{D}{p}.webp" width="{w}" height="{h}" aria-label="{alt}" muted loop playsinline preload="none"></video>'
    full = "(max-width: 900px) 94vw, 92vw"
    weights = "".join(f'<button type="button" data-w="{w}" aria-pressed="{"true" if w == 700 else "false"}" style="font-weight:{w}">{n}</button>' for n, w in (("Light", 300), ("Regular", 400), ("Medium", 500), ("Bold", 700)))
    chip = lambda c: f'<button type="button" class="fl-c" data-hex="{c}" style="--c:{c}" aria-label="Copy {c}"><i></i><span>{c}</span></button>'
    grads = "".join(f'<figure class="fl-g is-{"tall" if h > w else "wide"}">{video(n, w, h, t)}<figcaption>{t}</figcaption><div class="fl-stops">{"".join(chip(c) for c in cs)}</div></figure>' for n, t, w, h, cs in STOPS)
    stores = ""
    for t, sub, ph in STORES:
        rows = [ph[i:i + 2] for i in range(0, len(ph), 2)]
        stores += (f'<div class="fl-ch"><h3>{t}</h3>{f"<p class=fl-sub>{sub}</p>" if sub else ""}'
                   + "".join('<div class="fl-row">' + "".join(photo(*p, "(max-width: 900px) 94vw, 46vw") for p in row) + "</div>" for row in rows) + "</div>")
    # the storefront photo runs its lights on hover: the letter map comes from _mockup/aw/letters.py
    live = (photo("drop03", 1080, 1350, "Storefront, the lit logo wall, angled crop", "(max-width: 900px) 94vw, 46vw")
            .replace('class="fl-ph"', f'class="fl-ph is-live" data-src="{r}{D}drop03-1080.webp" data-map="{r}{D}guide/storefront-letters.webp?v={ver}"'))
    return f"""<section class="sec fl" aria-label="Alexander Wang flagship guidelines"><link rel="stylesheet" href="{r}css/aw-flag.css?v={ver}">
<h2 class="sec-h">Flagship installations and animation</h2>
<div class="fl-book">
<div class="fl-open">{photo("drop06", 3600, 2393, "Beijing flagship, the full façade head on at night", full, True)}</div>
<div class="fl-ch"><h3>Beijing flagship</h3><p class="fl-sub">Façade animation</p>
  <div class="fl-elev">{art("facade", "Line drawing of the Beijing façade: lit tubes, the logo, and a row of windows below, light running through all of it")}</div>
  <div class="fl-row is-one">{live}<div class="fl-tubes">{art("wordmark-white", "alexanderwang logo on the tubes")}</div></div></div>
<div class="fl-ch"><h3>Logo</h3><div class="fl-logos"><div class="is-k">{art("wordmark-white", "alexanderwang logo, white on black")}</div><div class="is-w">{art("wordmark-black", "alexanderwang logo, black on white")}</div></div></div>
<div class="fl-ch is-white"><h3>Type</h3><div class="fl-w" role="group" aria-label="Weight">{weights}</div>
  <p class="fl-try" contenteditable="plaintext-only" spellcheck="false" role="textbox" aria-label="AW Chinatown Grotesque, type to try it">alexanderwang</p>
  <p class="fl-abc">abcdefghijklmnopqrstuvwxyz 0123456789</p><p><b>AW Chinatown Grotesque</b></p></div>
<div class="fl-ch"><h3>Color</h3><div class="fl-bw">{chip("#000000")}{chip("#FFFFFF")}</div><div class="fl-grads">{grads}</div><p class="fl-say" role="status">Select a color to copy it</p></div>
{stores}
</div><script src="{r}js/aw-flag.js?v={ver}" defer></script></section>"""
