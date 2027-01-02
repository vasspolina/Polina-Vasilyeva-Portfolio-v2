"""Alexander Wang page: Packaging v2, the two-ink packs in a line-up, laid flat, folding up, and grouped.

The art is drawn by aw_flats.py; this only places it, so the site builds without the brand fonts.
    import aw_packs; aw_packs.html("../", VER)
"""
import os, re
import aw_expansion
DIR = "assets/alexander-wang/flats/"; HERE = os.path.dirname(os.path.abspath(__file__))
ROWS = ((("v-neck-bralettes", "Bralettes", "V-neck bralettes box laid open, white oval in a blue burst on red"),
         ("long-sleeve-crewnecks", "Cereal Box", "Long sleeve crewnecks box laid open, VAL-U on four walls, a crewneck and boxer briefs dancing"),
         ("triangle-bralettes", "Bralettes", "Triangle bralettes box laid open, white on red"),
         ("classic-tanks", "Polybag", "Classic tanks polybag, a blue tank over red and blue waves")),
        (("classic-briefs", "1/2 Gallon Milk Carton", "Classic briefs milk carton laid open, blue and red stripes with three briefs"),
         ("boxer-briefs", "Polybag", "Two striped boxer briefs bags with tilted labels"),
         ("classic-thongs", "Clothing tag", "Classic thongs tag, a cotton cloud on red"),
         ("classic-racer-tanks", "Cereal Box", "Classic racer tanks cereal box laid open, red and white cereal rings on blue")))
def size(n):
    return re.search(r'width="(\d+)" height="(\d+)"', open(os.path.join(HERE, DIR, n + ".svg")).read(400)).groups()
def img(r, ver, n, alt):
    w, h = size(n); return f'<img src="{r}{DIR}{n}.svg?v={ver}" width="{w}" height="{h}" alt="{alt}" loading="lazy" decoding="async">'
def html(r, ver):
    fig = lambda n, l, a: f'<figure style="--w:{size(n)[0]}"><figcaption>{l}</figcaption>{img(r, ver, n, a)}</figure>'
    rows = "".join('<div class="awp-row">' + "".join(fig(*x) for x in row) + "</div>" for row in ROWS)
    return f"""<div class="aw-ch awp"><link rel="stylesheet" href="{r}css/aw-packs.css?v={ver}"><h3>Packaging v2</h3>
  {aw_expansion.scale(r, ver, "xscale2")}
  <div class="awp-flats">{rows}</div>
  <div class="awp-fold" data-src="{r}{DIR}" data-v="{ver}" role="img" aria-label="Boxes stand in a row; one after another opens out flat and folds shut again"><canvas></canvas></div>
  <div class="awp-pile">{img(r, ver, "pile", "All the packs folded and grouped, in red, blue and white")}</div>
  <script src="{r}js/aw-fold.js?v={ver}" defer></script></div>"""
