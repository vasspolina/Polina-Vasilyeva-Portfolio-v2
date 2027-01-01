"""Posters and wallpapers for the Dada page. python3 dada_posters.py <dada ball_last_1-9 2.pdf> <folder with the three wallpapers>
Three sheets for Everything Is Dada are set here in Polina's typeface; the nine Dada Ball sheets come from her own file."""
import sys, os, site, io
sys.path.append(site.getusersitepackages()); sys.path += [p for p in os.environ.get("DADA_LIBS", "").split(":") if p]
import fitz, uharfbuzz as hb
from PIL import Image
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen
OUT = "assets/dada/"; TT = TTFont("fonts/Dada-Regular.woff2"); GS = TT.getGlyphSet(); ORD = TT.getGlyphOrder()
TT.flavor = None; _b = io.BytesIO(); TT.save(_b); FONT = hb.Font(hb.Face(_b.getvalue()))
def shape(t):
    b = hb.Buffer(); b.add_str(t); b.guess_segment_properties(); hb.shape(FONT, b); x, out = 0, []
    for i, p in zip(b.glyph_infos, b.glyph_positions): out.append((ORD[i.codepoint], x + p.x_offset)); x += p.x_advance
    return out
def line(t, x, y, w, fill):
    """t set to the width w, its capitals standing on y. Gives the path and the height of a capital."""
    g = shape(t); bp = BoundsPen(GS)
    for n, dx in g: GS[n].draw(TransformPen(bp, (1, 0, 0, 1, dx, 0)))
    a, _, b, _ = bp.bounds; k = w / (b - a); p = SVGPathPen(GS, lambda v: f"{v:.1f}")
    for n, dx in g: GS[n].draw(TransformPen(p, (k, 0, 0, -k, x + (dx - a) * k, y)))
    return f'<path fill="{fill}" d="{p.getCommands()}"/>', 714 * k
def height(t, w): return line(t, 0, 0, w, "")[1]
X, WD = 110, 1220
FOOT = ["YALE UNIVERSITY ART GALLERY", "FEBRUARY 12–JULY 3, 2016"]
def sheet(rows, ground, ink, gap, top):
    """Rows of type, each as wide as the sheet, spread from top to foot."""
    y = 2160 - 100; art = ""
    for t in reversed(FOOT): d, h = line(t, X, y, WD, ink); art += d; y -= h + 46
    y = top
    for t, g in rows: h = height(t, WD); y += h; art += line(t, X, y, WD, ink)[0]; y += gap + g
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1440 2160" width="1440" height="2160"><rect width="1440" height="2160" fill="{ground}"/>{art}</svg>', y
def png(svg):
    d = fitz.open(stream=svg.encode(), filetype="svg"); q = d[0]; z = 1440 / q.rect.width; m = q.get_pixmap(matrix=fitz.Matrix(z, z)); return Image.frombytes("RGB", (m.width, m.height), m.samples)
def put(im, name, sizes=(1200,)):
    for s in sizes: im.resize((s, round(s * im.height / im.width)), Image.LANCZOS).save(f"{OUT}{name}-{s}.webp", quality=88, method=6)
ART = [("everything", [("EVERY", 0), ("THING IS", 0), ("DADA", 0)], "#ffffff", "#000000", 170, 130), ("conquers", [("DADA", 0), ("CON", 0), ("QUERS", 0)], "#0000ff", "#ffffff", 120, 110),
       ("dead", [("ART", 0), ("IS DEAD!", 0)], "#000000", "#ffffff", 250, 130)]
if __name__ == "__main__":
    for n, rows, g, i, gap, top in ART:
        s, y = sheet(rows, g, i, gap, top); print(n, round(y)); put(png(s), "poster-" + n)
    d = fitz.open(sys.argv[1])
    for k, q in enumerate(d):
        m = q.get_pixmap(matrix=fitz.Matrix(.5, .5)); put(Image.frombytes("RGB", (m.width, m.height), m.samples), f"ball-{k + 1}")
    W = sys.argv[2] + "/"
    for f, n in (("dada collage-Recovered.jpg", "wall-arp"), ("dl/dada1.jpg", "wall-collage")): Image.open(W + f).convert("RGB").save(f"{OUT}{n}-1500.webp", quality=90)
    can = Image.open(W + "dl/w3.tif").convert("L").crop((500, 290, 1825, 2880)); can.resize((900, round(900 * can.height / can.width)), Image.LANCZOS).save(OUT + "wall-can-900.webp", quality=88)
    Image.open(W + "dl/biba1-9.jpeg").convert("RGB").save(OUT + "lounge-1035.webp", quality=90)

def lounge(src=OUT + "lounge-1035.webp"):
    """The gallery photo at twice its size, sharpened, and the patch of it where the jellyfish neon is out:
    the page lays the patch over the photo and lets it show for an instant, so the neon flickers on the wall."""
    import numpy as np
    from PIL import ImageFilter
    im = Image.open(src).convert("RGB"); big = im.resize((im.width * 2, im.height * 2), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=2.2, percent=70, threshold=2))
    big.save(OUT + "lounge-2070.webp", quality=90, method=6)
    x0, y0, x1, y1 = 1440, 400, 1750, 740; a = np.asarray(big.crop((x0, y0, x1, y1))).astype(float)  # the neon and its halo
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]; cx, cy = a.shape[1] / 2 + 4, a.shape[0] / 2 - 10
    m = np.clip(1.25 - np.hypot((xx - cx) / (a.shape[1] * .5), (yy - cy) / (a.shape[0] * .5)) * 1.25, 0, 1) ** 1.2; m = np.clip(m * 2.2, 0, 1)[..., None]
    wall = np.percentile(a.reshape(-1, 3), 12, axis=0); low = np.minimum(a, wall)
    tube = np.clip((a.mean(2, keepdims=True) - 215) / 40, 0, 1)  # the glass itself stays a pale grey line
    out = low + (a - low) * (1 - m * (.93 - .2 * tube))
    Image.fromarray(out.round().clip(0, 255).astype("uint8")).save(OUT + "lounge-off.webp", quality=95, method=6)
    print("patch", x0 / big.width, y0 / big.height, (x1 - x0) / big.width, (y1 - y0) / big.height)
