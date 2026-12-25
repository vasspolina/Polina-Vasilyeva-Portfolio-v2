"""SISTERS in live vector: lettering lifted as outlines from the campaign decks, photographs as clean crops.
Writes sisters_outlines.json (read by sisters_title.py) and assets/alexander-wang/sis-*.webp."""
import fitz, io, json, os
from PIL import Image
B = os.path.expanduser("~/Documents/AW Visa/AW/"); D = "assets/alexander-wang/"
soc, tea, ifc = (fitz.open(B + f) for f in ("sisters social.pdf", "310521_sisters poster teasers.pdf", "sisters IFC stills.pdf"))

def outlines(page, box, to):
    """Letters whose outline sits in box, moved to start at (x, y) with width w: one path each, in reading order."""
    wide = .6 * (box[2] - box[0])
    got = [d for d in page.get_drawings() if d["fill"] and min(d["fill"]) > .96 and fitz.Rect(box).contains(d["rect"]) and (d["rect"].width < wide or box[3] - box[1] > box[2] - box[0] and d["rect"].height < 100)]   # not the glow behind the word
    r = fitz.Rect(got[0]["rect"])
    for d in got: r |= d["rect"]
    x0, y0, w = to; k = w / r.width; P = lambda p: f"{x0 + (p.x - r.x0) * k:.2f} {y0 + (p.y - r.y0) * k:.2f}"
    out = []
    for d in got:
        s, last = "", None
        for it in d["items"]:
            if it[0] == "re":
                q = it[1]; s += f"M{P(q.tl)}L{P(q.tr)}L{P(q.br)}L{P(q.bl)}Z"; last = None; continue
            if it[0] == "qu":
                q = it[1]; s += f"M{P(q.ul)}L{P(q.ur)}L{P(q.lr)}L{P(q.ll)}Z"; last = None; continue
            if last is None or abs(it[1] - last) > .01: s += ("Z" if s and last is not None else "") + f"M{P(it[1])}"
            s += f"L{P(it[2])}" if it[0] == "l" else f"C{P(it[2])} {P(it[3])} {P(it[4])}"
            last = it[-1]
        out.append((d["rect"], s + ("Z" if last is not None else "")))
    return out, r.height * k
ltr = lambda o: [s for r, s in sorted(o[0], key=lambda t: t[0].x0)]
up = lambda o: [s for r, s in sorted(o[0], key=lambda t: -t[0].y0)]   # the upright frame reads from the foot
A = {"title": ltr(outlines(soc[8], (996, 440, 1272, 591), (541, 234, 918))),
     "warrior": ltr(outlines(soc[6], (441, 322, 648, 354), (33.5, 56.4, 272))),
     "mentor": ltr(outlines(soc[9], (473, 291, 751, 331), (33.5, 56.4, 272))),
     "princess": ltr(outlines(soc[6], (1262, 326, 1488, 350), (33.5, 56.4, 272))),
     "upright": up(outlines(soc[9], (836, 290, 1084, 742), (48.4, 55.8, 242.2)))}
json.dump(A, open("sisters_outlines.json", "w")); print({k: len(v) for k, v in A.items()})

def pic(doc, x): return Image.open(io.BytesIO(doc.extract_image(x)["image"])).convert("RGB")
def save(im, name, box=None, w=None):
    if box: im = im.crop(box)
    if w and im.width > w: im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    im.save(f"{D}sis-{name}.webp", quality=80, method=6); print(name, im.size, os.path.getsize(f"{D}sis-{name}.webp"))
def tall(im, cx=.5):
    w = round(im.height * 339 / 602.7); x = min(max(round(im.width * cx - w / 2), 0), im.width - w); return (x, 0, x + w, im.height)
wa, me, pr = pic(tea, 538), pic(tea, 523), pic(tea, 387)
save(wa, "warrior", tall(wa, .5)); save(me, "mentor", tall(me), 900); save(pr, "princess", tall(pr, .53))
for n, x in (("bikes", 4), ("table", 9), ("squad", 22)): save(pic(ifc, x), n, None, 1800)
