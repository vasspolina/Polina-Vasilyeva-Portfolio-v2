"""Type specimen, set the way a type foundry shows a typeface: a hairline, the face's name and the size it is set at,
then the face at work, from one word across the whole width down to reading text. No big letter, no alphabet grid
(those stay with Dada, a typeface drawn for the project).

A specimen is a list of rows; a row is one block or several side by side. A block is a dict:
    kind   "fit" (one line across the width), "para" (a sentence, large), "text" (reading text), "stack" (lines, one under another)
    face   a key of the faces given to html(): (name, css font-family, font file for the fitted width, css font-weight)
    text   the words: only what the brand itself says. A list of lines for "stack".
    ink    a colour, optional
    half   True puts a lone block in the right half of the row

    import specimen; specimen.html(FACES, ROWS)          css/specimen.css, js/specimen.js
"""
import os, html as _h
from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
_adv = {}

def width(path, text):
    """Set width in em, so a fitted line fills its row without JS."""
    if path not in _adv:
        t = TTFont(os.path.join(HERE, path)); _adv[path] = (t.getBestCmap(), t["hmtx"], t["head"].unitsPerEm)
    cmap, hmtx, upm = _adv[path]
    return sum(hmtx[cmap[ord(c)]][0] for c in text if ord(c) in cmap) / upm

def block(faces, b):
    name, family, path, weight = faces[b["face"]]
    kind, text = b["kind"], b["text"]
    style = f"font-family:{family};font-weight:{weight}" + (f";color:{b['ink']}" if b.get("ink") else "")
    ed = f'contenteditable="plaintext-only" spellcheck="false" role="textbox" aria-label="{_h.escape(name)}, type to try it"'
    if kind == "fit": style += f";--w:{width(path, text):.3f}"
    body = "<br>".join(_h.escape(t) for t in text) if kind == "stack" else _h.escape(text)
    return (f'<div class="ts-b is-{kind}{" is-half" if b.get("half") else ""}"><p class="ts-l"><span>{_h.escape(name)}</span><span class="ts-px"></span></p>'
            f'<p class="ts-s" style="{_h.escape(style)}" {ed}>{body}</p></div>')

def html(faces, rows):
    out = []
    for row in rows:
        row = row if isinstance(row, list) else [row]
        out.append(f'<div class="ts-r" style="--n:{len(row)}">' + "".join(block(faces, b) for b in row) + "</div>")
    return '<div class="ts">' + "".join(out) + "</div>"

def links(r, ver):
    return f'<link rel="stylesheet" href="{r}css/specimen.css?v={ver}"><script src="{r}js/specimen.js?v={ver}" defer></script>'
