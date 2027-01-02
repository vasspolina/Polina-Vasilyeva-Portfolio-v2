"""Pratt Young Alumni: the identity live. Five panels on the page's own guide frame (css/identity-guides.css), moved by js/young-alumni.js.

    from young_alumni_axo.html(); python3 build.py writes it into the Pratt page.

The name is the T-shirt's arrangement, letter for letter, on the four grounds of the shirt and the pins; the pattern is the measured one.
"""
import json, math
from young_alumni_axo import A, ABC, COL, L_
GROUNDS = ("blk", "yel", "blu", "wht")

def glyph(c, k, x, y, r, sx, sy):
    w, d, e = ABC[c][:3]; s = (sx+sy)/2
    if c == "L": p = f'<path transform="translate({-x:g} {-y:g})" d="{L_}"/>'          # the shirt's own, longer L
    else: p = f'<path transform="matrix({sx} 0 0 {sy} {-w/2*sx:.3f} {-350*sy:.3f})" stroke-width="{e}" fill-rule="evenodd" d="{d}"/>'
    return f'<g class="yl c-{k}" data-x="{x}" data-y="{y}" data-r="{math.degrees(r):.2f}" transform="translate({x} {y}) rotate({math.degrees(r):.2f})">{p}</g>'

def bar(k, x0, y0, x1, y1):
    m = math.hypot(x1-x0, y1-y0); return f'<rect class="yb c-{k}" x="{-m/2:.2f}" y="-2.3" width="{m:.2f}" height="4.6" style="transform:translate({(x0+x1)/2:.1f}px,{(y0+y1)/2:.1f}px) rotate({math.degrees(math.atan2(y1-y0, x1-x0)):.1f}deg)"/>'

def html(r, ver):
    ink = {"blk": "#FFFFFF", "yel": "#111111", "blu": "#111111", "wht": "#111111"}; hexa = {k: (v if len(v) == 7 else "#"+"".join(c*2 for c in v[1:])).upper() for k, v in COL.items()}
    tabs = "".join(f'<button type="button" data-g="{g}" data-t="{hexa[g]}" data-k="{ink[g]}" aria-pressed="{"true" if g == "blu" else "false"}" aria-label="Young Alumni on {n}" style="background:{hexa[g]}"></button>' for g, n in zip(GROUNDS, ("black", "yellow", "blue", "white")))
    name = (f'<div class="ip ya-name g-blu" data-tone="{hexa["blu"]}" data-ink="#111111" style="--b:{hexa["blu"]};--f:#111111"><svg class="ya-art" viewBox="176 176 360 316" role="img" aria-label="Young Alumni, in its turned letters">{"".join(glyph(*l) for l in A["shirt"])}</svg>'
            f'<div class="ya-tools"><div class="ya-grounds" role="group" aria-label="Grounds">{tabs}</div><input class="ya-type" type="text" value="Young Alumni" maxlength="24" aria-label="Name" autocomplete="off" autocapitalize="words" spellcheck="false"><a class="ya-save" href="#" download="young-alumni.svg" aria-label="Download as SVG">SVG ↓</a></div></div>')
    x, y, w, h = A["pattern"]; cell = "".join(f'<path fill="{COL[k]}" stroke="{COL[k] if ABC[c][2] else "none"}" transform="matrix({sx} 0 0 {sy} {cx-ABC[c][0]/2*sx:.3f} {cy-350*sy:.3f})" stroke-width="{ABC[c][2]}" fill-rule="evenodd" d="{ABC[c][1]}"/>' for c, k, cx, cy, _, sx, sy in A["cell"])
    use = "".join(f'<use href="#ya-cell" x="{301*i}" y="{172.5*j:g}"/>' for i in range(4) for j in range(4))
    x, y, w, h = 85.5, 85.4, 1204, 690          # whole names only, with the same air at every edge; js/young-alumni.js fits the count to the panel
    inside = [b for b in A["pattern_bars"] if all(x+6 < p < x+w-6 for p in b[1::2]) and all(y+6 < p < y+h-6 for p in b[2::2])]; bars = inside+[b for b in A["pattern_bars"] if b not in inside]
    field = (f'<div class="ip ya-field" data-tone="{hexa["yel"]}" data-ink="#111111" style="--b:{hexa["yel"]};--f:#111111"><button type="button" aria-label="Scatter the bars"><svg viewBox="{x} {y} {w} {h}" aria-hidden="true"><defs><g id="ya-cell">{cell}</g></defs><g class="ya-names">{use}</g><g>{"".join(bar(*b) for b in bars)}</g></svg></button></div>')
    lum = lambda v: sum(int(v[i:i+2], 16)*k for i, k in ((1, .299), (3, .587), (5, .114)))
    cols = "".join(f'<button type="button" class="ip-col" style="background:{hexa[k]};color:{"#000" if lum(hexa[k]) > 140 else "#fff"}" data-copy="{hexa[k]}" aria-label="Copy {hexa[k]}"><span></span><span>{hexa[k]}</span></button>' for k in ("yel", "org", "blu", "nav", "blk", "wht"))
    col = f'<div class="ip ya-cols" data-tone="{hexa["yel"]}" data-ink="#111111" style="--b:{hexa["yel"]};--f:#111111"><div class="ip-cols">{cols}</div></div>'
    abc = json.dumps({c: [v[0], v[1], v[2]] for c, v in sorted(ABC.items())}, separators=(",", ":"))
    import young_alumni_tumble as yt; fall, script = yt.html(r, ver)
    return (f'<section class="sec idg idg-ya" aria-label="Young Alumni"><h2 class="sec-h">Young Alumni</h2>{fall}{name}{field}{col}{yt.steps()}'
            f'<p class="ya-cap">Pratt Young Alumni, identity and pattern for a global network of young professionals who graduated from Pratt</p>'
            f'<script type="application/json" id="ya-abc">{abc}</script><script src="{r}js/young-alumni.js?v={ver}" defer></script>{script}</section>\n')
