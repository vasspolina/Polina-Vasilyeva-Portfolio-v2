"""PRINCESS as outlines and the clean photographs of the announcement posts and the first story, for js/aw-posts.js.
Adds "post" to sisters_outlines.json (post-40, its frame 400 wide) and writes assets/alexander-wang/sisters/pic-*.webp."""
import fitz, io, json, os
from PIL import Image
T = fitz.open(os.path.expanduser("~/Documents/AW Visa/AW/310521_sisters poster teasers.pdf")); O = "assets/alexander-wang/sisters/"
x0, y0 = 135, 290; got = []
for d in T[4].get_drawings():
    r = d["rect"]
    if not (d["fill"] and d["fill"][0] > .9 and r.x1 < 401 and r.y0 > 669 and r.height > 100): continue
    s, last = "", None; P = lambda p: f"{p.x - x0:.2f} {p.y - y0:.2f}"
    for it in d["items"]:
        if it[0] in ("re", "qu"):
            q = it[1]; c = (q.tl, q.tr, q.br, q.bl) if it[0] == "re" else (q.ul, q.ur, q.lr, q.ll); s += "M" + "L".join(map(P, c)) + "Z"; last = None; continue
        if last is None or abs(it[1] - last) > .01: s += ("Z" if s and last is not None else "") + "M" + P(it[1])
        s += "L" + P(it[2]) if it[0] == "l" else f"C{P(it[2])} {P(it[3])} {P(it[4])}"; last = it[-1]
    got.append((r.x0, s + ("Z" if last is not None else "")))
A = json.load(open("sisters_outlines.json")); A["post"] = [s for _, s in sorted(got)]; json.dump(A, open("sisters_outlines.json", "w")); print(len(A["post"]))
for n, x in (("40", 567), ("51", 247), ("72", 387), ("53", 251), ("90", 445)):
    im = Image.open(io.BytesIO(T.extract_image(x)["image"])).convert("RGB"); im.save(f"{O}pic-{n}.webp", quality=88, method=6); print(n, im.size)
