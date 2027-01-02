"""Willow and Wu, the page. Three references, in Polina's words: the animation of Holographik's Filecoin (one line stacked down the
screen, typed in a falling diagonal, taken back, typed again, emptied from the left), and the pages of GT Cinetype (a wall of square
moving frames, pictures edge to edge) and of Grilli Type's Wild Rift (one wide column, the credits standing beside it).

Only the film's own lettering (identity_shapes.json) and its own stills; no colour added, no copy added. css/willow.css, js/willow.js.

    python3 willow_page.py       writes the stills, assets/willow-and-wu/film-*.webp
"""
import json, os, re
from html import escape as esc
import identity_guides as ig
HERE = os.path.dirname(os.path.abspath(__file__)); A = "assets/willow-and-wu/"
STILLS = {"girl": (1911, 658, "Young woman behind her video camera"), "man": (1911, 687, "Man at his desk, in front of green curtains"),
          "desk": (955, 652, "She reads a page aloud at the desk, he listens"), "tunnel": (956, 696, "The two walk through a tunnel towards the river")}

def stills():
    import willow_series as ws
    for n, im in (("girl", ws.GIRL), ("man", ws.MAN), ("desk", ws.DESK), ("tunnel", ws.TUNNEL)):
        for w in (960, im.width): im.resize((w, round(im.height * w / im.width)), ws.Image.LANCZOS).save(os.path.join(HERE, A, f"film-{n}-{w if w != im.width else 'full'}.webp"), quality=90, method=6) if w <= im.width else None
        print(n, im.size)

def still(r, n, sizes, lazy=True):
    w, h, alt = STILLS[n]; full = f"{r}{A}film-{n}-full.webp"
    ss = f' srcset="{r}{A}film-{n}-960.webp 960w, {full} {w}w" sizes="{sizes}"' if w > 1000 else ""
    return f'<img src="{full}"{ss} width="{w}" height="{h}" alt="{esc(alt)}"{" loading=lazy" if lazy else ""} decoding="async">'

def glyphs():
    """The eleven letters on one line: x from the left of the line, y from the top of the capitals."""
    ps = sorted(ig.S["willow"]["p"], key=lambda q: (q["y"] > 200, q["x"])); one, two = ps[:6], ps[6:]
    gap = two[3]["x"] - two[2]["x"] - two[2]["w"]                       # its own word space, AND to WU
    x1, x2 = one[0]["x"], two[0]["x"]; end = one[-1]["x"] + one[-1]["w"] - x1
    out = [(q["d"], q["x"] - x1, q["y"] - 36.3, q["w"]) for q in one] + [(q["d"], q["x"] - x2 + end + gap, q["y"] - 332.7, q["w"]) for q in two]
    return [dict(d=d, x=round(x, 1), y=round(y, 1), w=w) for d, x, y, w in out]

def html(r, ver, p, shots, h1, meta, nav):
    parts = ig.willow_parts(r, shots); G = glyphs()
    sym = '<svg class="wk-defs" width="0" height="0" aria-hidden="true">' + "".join(f'<symbol id="wk{i}" overflow="visible"><path fill-rule="evenodd" d="{g["d"]}"/></symbol>' for i, g in enumerate(G)) + "</svg>"
    data = json.dumps([[g["x"], g["y"], g["w"]] for g in G], separators=(",", ":"))
    big = lambda i: f'<svg viewBox="0 0 203.9 253.1" aria-hidden="true"><use href="#wk{i}" fill="currentColor"/></svg>'
    sz = "(max-width: 800px) 50vw, 34vw"
    tile = lambda kind, inner="", cls="": f'<div class="wk-t {cls}" data-wk="{kind}">{inner}</div>'
    wall = (tile("title", still(r, "girl", "100vw")) + tile("stack", cls="is-k") + tile("", still(r, "tunnel", sz))
            + tile("draw", cls="is-w") + tile("title", still(r, "desk", sz)) + tile("letters", cls="is-k")
            + tile("", still(r, "man", "100vw"), "is-man") + tile("echo", cls="is-w") + tile("leave", cls="is-k"))
    text = "".join(f'<p class="wk-lead">{esc(x)}</p>' for x in p["desc"])
    T = 'data-tone="#000000" data-ink="#FFFFFF"'
    return f"""<main id="main" class="page project wk">
<link rel="stylesheet" href="{r}css/identity-guides.css?v={ver}"><link rel="stylesheet" href="{r}css/willow.css?v={ver}">
{sym}
<div class="wk-open" {T} data-wk="open" data-glyphs='{data}' aria-hidden="true"></div>
<section class="wk-case">
  <div class="wk-main">{h1}{text}
    <div class="wk-pair" aria-hidden="true"><div class="is-w">{big(0)}</div><div class="is-k">{big(9)}</div></div>
    {parts["poster"]}
  </div>
  {meta}
</section>
<section class="wk-wall" aria-label="Title in motion and stills from the film">{wall}</section>
<section class="wk-sheet" aria-label="Stills and title">{still(r, "girl", "100vw")}<div class="wk-line" data-wk="line" role="img" aria-label="Willow and Wu"></div>{still(r, "man", "100vw")}</section>
<section class="idg idg-willow-and-wu" aria-label="Posters, cards and displays">{parts["titles"]}{parts["series"]}{parts["cards"]}{parts["street"]}</section>
{nav}
<script src="{r}js/identity-guides.js?v={ver}" defer></script><script src="{r}js/willow.js?v={ver}" defer></script>
</main>
"""
if __name__ == "__main__": stills()
