"""Alexander Wang flagship guidelines: façade, logo, type, gradient, stores, live on the project page.

Photos are in color and their gradient light runs, slowly (js/aw-flag.js with the maps of aw_lights.py). The façade is drawn
from the head-on photograph (aw_art.py writes facade.svg and the wordmarks). Words are the project's own captions.
The section is complete without JS.
"""
import glob, os, re
from aw_lights import LIGHT
HERE = os.path.dirname(os.path.abspath(__file__))
D = "assets/alexander-wang/"
# The blue is read off the store wall, the rest off the two finished videos.
BLUE = ["#2C60F0", "#5166F1", "#8575F4", "#B374F6"]
STOPS = [("blue", "Gradient video installation", 800, 960, BLUE),
         ("beijing-gradient", "The gradient, running", 800, 960, ["#CC0061", "#EF389F", "#DF00B5", "#A533E1"]),
         ("gradient-strip", "The gradient, LED strip", 2880, 312, ["#FCFEB2", "#FCEBBC", "#FBD2C5", "#FBB9CF"])]
# heading, line under it, photos (name, width, height, alt)
STORES = [("Gradient installation", "", [[("b038", 1999, 1071, "Ribbed wall and a pink gradient room behind the lit logo"), ("drop04", 1443, 1299, "Main entrance, blue and red room")]]),
          ("Retail", "Video installation, animation", [[("b040-1", 1182, 1563, "Storefront at night, logo over lit tubes"), ("b040-2", 1193, 1696, "Table on scaffold legs in front of the gradient wall"),
                       ("b041-1", 1182, 1692, "Display table beside a mirrored column"), ("b041-2", 1193, 1696, "Logo on the glass, gradient behind")],
                       [("b043", 1999, 1131, "Stepped mirror display in front of the gradient wall"), ("store-hongkong", 1200, 750, "Mall storefront with a ribbed metal fascia")]]),
          ("Sanya Haitang Bay", "3D catwalk animation", [[("b044-2", 1404, 1606, "A catwalk figure crossing the wall"), ("b045-1", 1404, 1692, "Storefront entrance under the ribbed fascia"),
                       ("store-sanya", 1404, 1646, "The store from outside at night")]]),
          ("New York flagship", "3D avatar", [[("ny-avatar", 3822, 2142, "The avatar across the store walls"), ("b047", 1999, 1131, "The avatar above the display units")]])]

# the screens carry the whole gradient: turns of it in the height of the photo, where it starts, its speed, and whether the tubes run (js/aw-flag.js)
FLOW = {"drop06": "3.6,.71,4,1", "drop03": "2.4,.66,4,1", "b040-1": "1.1,0,4,1"}; TURNS = "1.1,0,4"
# said of the new Beijing store: the words, who and when, the article
PRESS = ("appearing to turn the walls into mood lights", "Dave Haynes on the new Beijing store, Sixteen:Nine, September 2021", "https://invidis.com/sixteen-nine/2021/09/02/fashion-designer-wang-sets-shopper-mood-in-nyc-with-84-foot-led-feature-wall/")
def html(r, ver):
    def photo(n, w, h, alt, sizes):
        v = sorted((int(m.group(1)), os.path.basename(f)) for f in glob.glob(f"{HERE}/{D}{n}-*.webp") if (m := re.search(rf"/{re.escape(n)}-(\d+)\.webp$", f)))
        src = next((f for k, f in v if k >= 1200), v[-1][1])
        light = ",".join(str(x) for x in LIGHT[n][0])
        flow = f' data-flow="{FLOW.get(n, TURNS)}"'
        return (f'<div class="fl-ph" data-light="{light}"{flow} data-map="{r}{D}guide/light-{n}.webp?v={ver}" style="--ar:{w / h:.4f}">'
                f'<img src="{r}{D}{src}" srcset="{", ".join(f"{r}{D}{f} {k}w" for k, f in v)}" sizes="{sizes}" width="{w}" height="{h}" alt="{alt}" loading="lazy" decoding="async"></div>')
    art = lambda n, alt="": f'<img src="{r}{D}guide/{n}.svg?v={ver}" alt="{alt}" loading="lazy" decoding="async">'
    # the gradient slides up on a strip twice its height, its bottom color fills the panel, then it slides back: one seamless loop
    flow = lambda cs, alt: f'<div class="fl-flow" role="img" aria-label="{alt}"><i style="background-image:linear-gradient({", ".join(f"{c} {i / (len(cs) - 1) * 50:.2f}%" for i, c in enumerate(cs))})"></i></div>'
    full = "(max-width: 900px) 94vw, 92vw"
    weights = "".join(f'<button type="button" data-w="{w}" aria-pressed="{"true" if w == 700 else "false"}" style="font-weight:{w}">{n}</button>' for n, w in (("Light", 300), ("Regular", 400), ("Medium", 500), ("Bold", 700)))
    chip = lambda c: f'<button type="button" class="fl-c" data-hex="{c}" style="--c:{c}" aria-label="Copy {c}"><i></i><span>{c}</span></button>'
    grads = "".join(f'<figure class="fl-g is-{"tall" if h > w else "wide"}">{flow(cs, t)}<figcaption>{t}</figcaption><div class="fl-stops">{"".join(chip(c) for c in cs)}</div></figure>' for n, t, w, h, cs in STOPS)
    stores = ""
    for t, sub, rows in STORES:
        stores += (f'<div class="fl-ch"><h3>{t}</h3>{f"<p class=fl-sub>{sub}</p>" if sub else ""}'
                   + "".join(f'<div class="fl-row n{len(row)}">' + "".join(photo(*p, f"(max-width: 900px) 94vw, {92 // len(row)}vw") for p in row) + "</div>" for row in rows) + "</div>")
    live = photo("drop03", 1080, 1350, "Storefront, the lit logo wall, angled crop", "(max-width: 900px) 94vw, 46vw")
    return f"""<section class="sec fl" aria-label="Alexander Wang flagship guidelines"><link rel="stylesheet" href="{r}css/aw-flag.css?v={ver}">
<h2 class="sec-h">Flagship installations and animation</h2>
<div class="fl-book">
<div class="fl-open">{photo("drop06", 3600, 2393, "Beijing flagship, the full façade head on at night", full)}</div>
<div class="fl-ch fl-idea"><h3>Ambient light</h3>
  <div><p>A very slow ambient animation changes the light in the store and activates the space. Blue drifts to violet, violet to pink, over the walls, the windows and the floor in front of them.</p>
  <blockquote cite="{PRESS[2]}"><p>“{PRESS[0]}”</p><footer><a href="{PRESS[2]}">{PRESS[1]}</a></footer></blockquote></div></div>
<div class="fl-ch"><h3>Beijing flagship</h3><p class="fl-sub">Façade animation</p>
  <div class="fl-elev">{art("facade", "Line drawing of the Beijing façade: lit tubes, the logo, and a row of windows below, light running through all of it")}</div>
  <div class="fl-row is-one">{live}<div class="fl-tubes">{art("wordmark-white", "alexanderwang logo on the tubes")}</div></div></div>
<div class="fl-ch"><h3>Logo</h3><div class="fl-logos"><div class="is-k">{art("wordmark-white", "alexanderwang logo, white on black")}</div><div class="is-w">{art("wordmark-black", "alexanderwang logo, black on white")}</div></div></div>
<div class="fl-ch is-white"><h3>Type</h3><div class="fl-w" role="group" aria-label="Weight">{weights}</div>
  <p class="fl-try" contenteditable="plaintext-only" spellcheck="false" role="textbox" aria-label="AW Chinatown Grotesque, type to try it">alexanderwang</p>
  <p class="fl-abc">abcdefghijklmnopqrstuvwxyz 0123456789</p><p><b>AW Chinatown Grotesque</b></p></div>
<div class="fl-ch"><h3>Color</h3><div class="fl-grads">{grads}</div><p class="fl-say" role="status">Select a color to copy it</p></div>
{stores}
</div><script src="{r}js/aw-flag.js?v={ver}" defer></script></section>"""
