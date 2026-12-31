"""Fadaa's marks, taken as they are from Polina's own files: the wordmark and the logogram from the Pratt portfolio PDF
(page 19), the calligraphy from FADAA_03_polina_edits newfont.pdf (page 1). Nothing is traced.

    python3 fadaa_shapes.py portfolio.pdf fadaa_03.pdf      # writes fadaa_shapes.json
"""
import json, os, sys

def path(shapes, rect):
    x0, y0, x1, y1 = rect; n = lambda v: f"{v:.2f}".rstrip("0").rstrip("."); q = lambda p: f"{n(p.x - x0)} {n(p.y - y0)}"
    out = ""
    for s in shapes:
        last = None
        for it in s["items"]:
            a = it[1]
            if last is None or abs(a.x - last.x) + abs(a.y - last.y) > .01: out += ("Z" if last is not None else "") + "M" + q(a)
            out += "L" + q(it[2]) if it[0] == "l" else "C" + " ".join(q(p) for p in it[2:5])
            last = it[-1]
        out += "Z"
    return {"w": round(x1 - x0, 2), "h": round(y1 - y0, 2), "d": out}

if __name__ == "__main__":
    import fitz
    def box(ss):
        r = fitz.Rect(ss[0]["rect"])
        for s in ss[1:]: r |= s["rect"]
        return tuple(r)
    a = fitz.open(sys.argv[1])[18].get_drawings(); b = fitz.open(sys.argv[2])[0].get_drawings()
    sets = {"word": a[1:3], "mark": a[3:4], "script": b[32:39]}
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump({k: path(v, box(v)) for k, v in sets.items()}, open(os.path.join(here, "fadaa_shapes.json"), "w"))
