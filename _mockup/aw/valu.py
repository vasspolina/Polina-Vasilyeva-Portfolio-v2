"""Val-u packed arrow stickers: lettering in AW Chinatown Grotesque Bold, set on the arrow's own curve."""
import math
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
F = TTFont("prototypes/alexander-wang/fonts/AWChinatownGrotesque-Bold.woff2"); G = F.getGlyphSet(); M = F.getBestCmap()
ARROW = "M-39.5-35.5C-19-35.5 1-31 19-22.5L24-35.5C36-22 46-1 48 20C31 29 13 34 -4.50 36L.5 23C-14 15 -31 12 -48 12C-46-4 -43-20 -39.5-35.5Z"
CX, CY = -44, 118            # both long edges of the arrow run round this point
CAP, MID = 9.6, 20.5         # cap height; angle the lines are centred on, degrees from straight up
KERN = {"VA": -.11, "PA": -.07, "L-": -.05}   # em

def bounds(c):
    b = BoundsPen(G); G[M[ord(c)]].draw(b); return b.bounds
b = bounds("E"); s = CAP / (b[3] - b[1]); em = F["head"].unitsPerEm

def line(text, r):
    pen = SVGPathPen(G, ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip("."))
    x, at = 0, []
    for i, c in enumerate(text):
        at.append(x); x += G[M[ord(c)]].width + (KERN.get(text[i:i + 2], 0) + .02) * em
    l = at[0] + bounds(text[0])[0]; e = at[-1] + bounds(text[-1])[2]
    for c, x in zip(text, at):
        w = G[M[ord(c)]].width / 2; a = math.radians(MID) + (x + w - (l + e) / 2) * s / (r + CAP / 2); k, n = math.cos(a), math.sin(a)
        up = 0 if c != "-" else (b[1] + b[3]) / 2 - (bounds("-")[1] + bounds("-")[3]) / 2   # hyphen centred on capitals
        G[M[ord(c)]].draw(TransformPen(pen, (s * k, s * n, s * n, -s * k, CX + r * n - w * s * k + up * s * n, CY - r * k - w * s * n - up * s * k)))
    return pen.getCommands()

d = line("VAL-U", 132.4) + line("PACKED", 118.2)
for name, col in (("valu", "#0150B4"), ("valu-red", "#E0271D")):
    open(f"assets/alexander-wang/guide/sticker-{name}.svg", "w").write(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-51 -44 102 88"><path fill="{col}" stroke="{col}" stroke-width="4" stroke-linejoin="round" d="{ARROW}"/><path fill="#fff" d="{d}"/></svg>')
