"""Willow and Wu, the page. It opens on one line stacked down the screen, typed in a falling diagonal, taken back, typed again, emptied
from the left. Then the film titles, whose letters turn over in their slots, the poster in the middle of the page, a thin line with two short
columns, the cards and the phone.

Only the film's own lettering (identity_shapes.json) and its own stills; no colour added, no copy added. css/willow.css, js/willow.js.

    python3 willow_page.py       writes the stills, assets/willow-and-wu/film-*.webp
"""
import json, os
from html import escape as esc
import identity_guides as ig
HERE = os.path.dirname(os.path.abspath(__file__)); A = "assets/willow-and-wu/"

def stills():
    import willow_series as ws
    for n, im in (("girl", ws.GIRL), ("man", ws.MAN), ("desk", ws.DESK), ("tunnel", ws.TUNNEL)):
        for w in (960, im.width): im.resize((w, round(im.height * w / im.width)), ws.Image.LANCZOS).save(os.path.join(HERE, A, f"film-{n}-{w if w != im.width else 'full'}.webp"), quality=90, method=6) if w <= im.width else None
        print(n, im.size)

def glyphs():
    """The eleven letters on one line: x from the left of the line, y from the top of the capitals."""
    ps = sorted(ig.S["willow"]["p"], key=lambda q: (q["y"] > 200, q["x"])); one, two = ps[:6], ps[6:]
    gap = two[3]["x"] - two[2]["x"] - two[2]["w"]                       # its own word space, AND to WU
    x1, x2 = one[0]["x"], two[0]["x"]; end = one[-1]["x"] + one[-1]["w"] - x1
    out = [(q["d"], q["x"] - x1, q["y"] - 36.3, q["w"]) for q in one] + [(q["d"], q["x"] - x2 + end + gap, q["y"] - 332.7, q["w"]) for q in two]
    return [dict(d=d, x=round(x, 1), y=round(y, 1), w=w) for d, x, y, w in out]

def html(r, ver, p, shots, nav):
    parts = ig.willow_parts(r, shots); G = glyphs()
    sym = '<svg class="wk-defs" width="0" height="0" aria-hidden="true">' + "".join(f'<symbol id="wk{i}" overflow="visible"><path fill-rule="evenodd" d="{g["d"]}"/></symbol>' for i, g in enumerate(G)) + "</svg>"
    data = json.dumps([[g["x"], g["y"], g["w"]] for g in G], separators=(",", ":"))
    text = "".join(f'<p>{esc(x)}</p>' for x in p["desc"])
    T = 'data-tone="#000000" data-ink="#FFFFFF"'
    return f"""<main id="main" class="page project wk">
<link rel="stylesheet" href="{r}css/identity-guides.css?v={ver}"><link rel="stylesheet" href="{r}css/willow.css?v={ver}">
{sym}
<div class="wk-open" {T} data-wk="open" data-glyphs='{data}' aria-hidden="true"></div>
<h1 class="vh">{esc(p["name"])}</h1>
<section class="idg idg-willow-and-wu" aria-label="Film titles">{parts["titles"]}</section>
<section class="wk-sheet" aria-label="Poster">{parts["poster"]}</section>
<section class="wk-note" aria-label="Overview">{text}</section>
<section class="idg idg-willow-and-wu" aria-label="Cards and phone">{parts["cards"]}{parts["street"]}</section>
{nav}
<script src="{r}js/identity-guides.js?v={ver}" defer></script><script src="{r}js/willow.js?v={ver}" defer></script>
</main>
"""
if __name__ == "__main__": stills()
