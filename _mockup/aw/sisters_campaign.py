"""SISTERS campaign pieces, cut clean out of the decks and saved as assets/alexander-wang/sisters/*.webp.
Film stills from the press pages sit in the folder given as the first argument."""
import fitz, io, os, sys
from multiprocessing import Pool
from PIL import Image
B = os.path.expanduser("~/Documents/AW Visa/AW/"); O = "assets/alexander-wang/sisters/"; ST = sys.argv[1] + "/"
POSTS = ("40", "51", "53", "72")
TEA, SOC, IFC, MIL = "310521_sisters poster teasers.pdf", "sisters social.pdf", "sisters IFC stills.pdf", "Alexander Wang_ sisters _ now playing _ Milled.pdf"

def render(f, i, k, clip=None):
    p = fitz.open(B + f)[i]; x = p.get_pixmap(matrix=fitz.Matrix(k, k), clip=clip); return Image.frombytes("RGB", (x.width, x.height), x.samples)
def runs(line, least):
    out, s = [], None
    for i, v in enumerate(list(line) + [False]):
        if v and s is None: s = i
        if not v and s is not None:
            if i - s >= least: out.append((s, i))
            s = None
    return out
def pieces(f, i, k):
    """Each piece on a white page, left to right, trimmed two pixels inside its own edge."""
    im = render(f, i, k); ink = im.convert("L").point(lambda v: 255 if v < 247 else 0); W, H = im.size
    cols = ink.resize((W, 1), Image.BOX).tobytes(); got = []
    for a, b in runs([v > 12 for v in cols], 100 * k):
        rows = ink.crop((a, 0, b, H)).resize((1, H), Image.BOX).tobytes()
        c, d = max(runs([v > 60 for v in rows], 60 * k), key=lambda t: t[1] - t[0]); got.append(im.crop((a + 2, c + 2, b - 2, d - 2)))
    return got
def save(im, n, w):
    if im.width > w: im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    im.convert("RGB").save(f"{O}{n}.webp", quality=80, method=5); return n, im.size, os.path.getsize(f"{O}{n}.webp") // 1024
def job(j):
    kind, *a = j
    if kind == "set":
        f, i, n, w, k = a; return [save(p, f"{n}-{i}{q}", w) for q, p in enumerate(pieces(f, i, k)) if n != "post" or f"{i}{q}" in POSTS]
    if kind == "ifc":
        i, n = a; r = fitz.open(B + IFC)[i].rect; return [save(render(IFC, i, 2560 / r.width), n, 2400)]
    if kind == "jpg":
        p, n, w = a; return [save(Image.open(p), n, w)]
    if kind == "couch":
        d = fitz.open(B + SOC); return [save(Image.open(io.BytesIO(d.extract_image(692)["image"])), "still-couch", 1400)]
    if kind == "mail":
        d = fitz.open(B + MIL); ims = [Image.open(io.BytesIO(d.extract_image(x)["image"])).convert("RGB") for x in (29, 40, 41)]
        m = Image.new("RGB", (1500, sum(x.height for x in ims)), "white"); y = 0
        for x in ims: m.paste(x, (0, y)); y += x.height
        line = m.convert("L").resize((1, y), Image.BOX).tobytes()
        while line[y - 1] > 235: y -= 1
        return [save(m.crop((0, 0, 1500, y - 3)), "email", 1100)]
    if kind == "cards":
        out = []
        for n, y0 in (("warrior", 60), ("princess", 416), ("mentor", 768)):
            im = render(SOC, 1, 4, fitz.Rect(512, y0, 962, y0 + 246)); px = im.convert("L").point(lambda v: 255 if v < 60 else 0); out.append(save(im.crop(px.getbbox()), "card-" + n, 1760))
        return out
    if kind == "heiress":
        im = Image.open("_source-portfolio/source/alexander-wang/heiress-bag-3d.png").convert("RGB"); out = []
        for q, (a, b) in enumerate(((0, 927), (984, 1889), (1946, 2872), (2929, 3856))):
            c = (a + b) / 2; out.append(save(im.crop((round(c - 448), 8, round(c + 448), 1084)), f"heiress-{q + 1}", 900))
        return out
if __name__ == "__main__":
    os.makedirs(O, exist_ok=True)
    J = [("set", TEA, i, "poster", 940, 2.2) for i in range(4)] + [("set", TEA, i, "post", 940, 2.4) for i in range(4, 8)] + [("set", TEA, 9, "story", 940, 2.8)]
    J += [("ifc", 1, "ifc-bikes"), ("ifc", 2, "ifc-table"), ("ifc", 3, "ifc-squad"), ("ifc", 4, "ifc-logo"), ("couch",), ("mail",), ("cards",), ("heiress",)]
    J += [("jpg", B + "C7869C7B-3459-407A-BB63-74DB9AE7F0E0.jpg", "shelter-1", 1500), ("jpg", B + "F93A41F8-4D69-4529-AAA5-10B32BE1504B.jpg", "shelter-2", 1500)]
    J += [("jpg", f"{ST}dn_0{i}.jpg", f"still-{i}", 2000) for i in (1, 2, 4, 5)] + [("jpg", ST + "dl.jpg", "still-mop", 2400)]
    with Pool(6) as p:
        for r in p.map(job, J):
            for x in r: print(*x)
