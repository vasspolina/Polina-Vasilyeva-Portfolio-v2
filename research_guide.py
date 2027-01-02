"""How to write the font: each letter stroke by stroke, beside the gesture it was read from.

The frieze of fifteen figures picks the letter; the letter stands on the same floor as the figure, between the same lines.
Outlines and strokes come from research_font.py (research_font.json), the figures from research_figures.py.
"""
import json, os
import research_figures as F
HERE = os.path.dirname(os.path.abspath(__file__))
G = json.load(open(os.path.join(HERE, "research_font.json"))); KEYS = list(G)
WORDS = (range(0, 4), range(4, 11), range(11, 15))
# what each stroke of a letter is, in the order it is written
PARTS = {"O": "Bowl,Counter,Crossbar,Counter,Counter", "P": "Serif,Stem,Serif,Bowl", "E": "Serif,Stem,Bowl,Aperture", "N": "Stem,Diagonal,Ascender", "S": "Spine,Serif", "T": "Crossbar,Crossbar,Stem",
         "U": "Bowl,Serif", "D": "Stem,Bowl", "I": "Stem,Serif", "O.end": "Bowl,Crossbar", "S.end": "Terminal,Spine", "2": "Spine,Serif", "0": "Bowl", "1": "Stem", "6": "Ascender,Bowl,Terminal"}
ASC, DESC = -950, 90          # of the letters, baseline 0
name = lambda i: KEYS[i][0]

def bounds(d):
    from fontTools.svgLib.path import parse_path
    from fontTools.pens.boundsPen import BoundsPen
    b = BoundsPen(None); parse_path(d, b); return b.bounds
BOX = [bounds(G[k]["d"]) for k in KEYS]

def frieze():
    o = ""
    for w in WORDS:
        o += "<div>"
        for i in w:
            a, b = F.extent(i); x0, y0, x1, y1 = BOX[i]; k = .125
            o += (f'<button type="button" style="--w:{b - a:.0f}" data-i="{i}" aria-label="{name(i)}, letter {i + 1} of 15"{" aria-pressed=true" if i == 0 else ""}><svg viewBox="{a:.0f} -16 {b - a:.0f} 572" aria-hidden="true"><g id="fg{i}">{F.figure(i)}</g>'
                  f'<path class="rg-c" transform="translate({(a + b) / 2 - k * (x0 + x1) / 2:.1f} 544) scale({k})" d="{G[KEYS[i]]["d"]}"/></svg></button>')
        o += "</div>"
    return f'<div class="rg-row">{o}</div>'

def stage():
    lines = lambda names: "".join(f'<path class="rg-h" d="M-4000 {y}H6000"/>' + (f'<text x="0" y="{y - 14}">{t}</text>' if names else "") for t, y in (("Ascender", ASC), ("Baseline", 0), ("Descender", DESC)))
    return (f'<div class="rg-stage"><svg class="rg-fig" viewBox="0 -1010 1050 1120" preserveAspectRatio="xMinYMax" aria-hidden="true">{lines(True)}<g></g></svg>'
            f'<svg class="rg-let" viewBox="0 -1010 1050 1120" preserveAspectRatio="xMidYMax" role="img" aria-label="O, written stroke by stroke">{lines(False)}<g></g></svg><ol class="rg-parts"></ol></div>')

def html():
    data = []
    for i, k in enumerate(KEYS):
        a, b = F.extent(i); x0, y0, x1, y1 = BOX[i]; p = PARTS[k].split(","); assert len(p) == len(G[k]["s"]), k
        data.append(dict(n=name(i), x=round(525 - (x0 + x1) / 2), f=round((a + b) / 2), s=[dict(d=s["d"], w=s["w"], o=s["o"], p=q) for s, q in zip(G[k]["s"], p)]))
    return (f'<section class="rs-guide" aria-label="How each letter is written">{frieze()}{stage()}'
            f'<script type="application/json" id="rg-data">{json.dumps(data, separators=(",", ":"))}</script></section>')
