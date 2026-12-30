#!/usr/bin/env python3
"""The Compass agent and city marks, in vector: Polina's Minnette Murray logo and the three coordinate marks.

The Minnette Murray logo comes straight from the vector of the logo page in Polina's presentation (page 10 of
_incoming/compass-logos/minnette-murray.pdf, from Google Drive). The coordinate marks are traced at subpixel precision from the full-size
originals (drop12 to drop14), nothing redrawn by hand. In a coordinate mark the dial and the needle are apart, so the dial can turn about
its own centre and the needle can swing and settle (css/compass-marks.css).

    python3 compass_marks.py            writes compass_marks.json
    python3 compass_marks.py logos      writes compass_logos.json (needs PyMuPDF)
    import compass_marks; compass_marks.html("../", VER)
"""
import html as _h, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "compass_marks.json")
LOGOS = os.path.join(HERE, "compass_logos.json")
# each logo: its name, the shapes it is made of on the page, and the middle of its window; the windows are all one size, so the three keep the scale of the sheet
CELLS = [("primary logo", range(14, 16), (300.4, 300)), ("alternate lock-up", range(16, 32), (878.4, 300)), ("logo and Compass", [*range(1, 10), *range(32, 48)], (907.3, 646.4))]
MARKS = [("drop12", "Los Angeles"), ("drop13", "New York City"), ("drop14", "The Hamptons")]
n2 = lambda v: f"{v:.2f}".rstrip("0").rstrip(".") or "0"

def trace():
    import cv2, numpy as np
    from identity_trace import big, edge, curve
    def cover(im, paper, ink): return np.clip((paper - im.mean(2)) / (paper - ink), 0, 1).astype(np.float32)
    def outline(m, x, y, err, up=4):
        """The shapes of a coverage image as path data, moved to x, y; one string per outer shape, its holes with it."""
        cs, h = edge(m, up); o = {}
        for i, c in enumerate(cs):
            if len(c) < 12: continue
            c = c + .5 / up + (x, y); s = curve(c, err); d = "M" + " ".join(map(n2, s[0][0]))
            for p, a, b, q in s: d += ("L" + " ".join(map(n2, q))) if a is None else "C" + " ".join(n2(v) for w in (a, b, q) for v in w)
            o.setdefault(i if h[i][3] < 0 else h[i][3], []).append((d + "Z", c))
        return [("".join(d for d, _ in v), v[0][1]) for v in o.values()]
    out = {}
    for f, name in MARKS:
        im = big("compass/" + f); H, W = im.shape[:2]; got = outline(cover(im, 255, 33), 0, 0, .35, 3)
        got.sort(key=lambda g: -np.ptp(g[1], 0).max()); nd, ring = got[0], got[1:]
        cen = np.array([(c.max(0) + c.min(0)) / 2 for _, c in ring]); size = np.array([cv2.contourArea(c.astype(np.float32)) ** .5 for _, c in ring])
        P = np.concatenate([c for _, c in ring]); far = []   # the dial's centre: the circle through the outermost ink all round
        ctr = nd[1].mean(0); (nx, ny), _, _ = cv2.minAreaRect(nd[1].astype(np.float32))
        for _ in range(20):
            v = P - ctr; a = ((np.degrees(np.arctan2(v[:, 1], v[:, 0])) + 180) // 12).astype(int); r = np.hypot(*v.T)
            Q = np.array([P[a == k][r[a == k].argmax()] for k in range(30) if (a == k).any()]); R = np.hypot(*(Q - ctr).T); Q = Q[R > np.percentile(R, 40)]
            A = np.c_[2 * Q, np.ones(len(Q))]; s = np.linalg.lstsq(A, (Q ** 2).sum(1), rcond=None)[0]; ctr = s[:2]
        rad = (s[2] + ctr @ ctr) ** .5
        out[f] = dict(name=name, w=W, h=H, c=[round(float(v), 2) for v in ctr], r=round(float(rad), 1), n=[round(nx, 2), round(ny, 2)], needle=nd[0], dial="".join(d for d, _ in ring))
        print(name, W, H, "centre", ctr.round(1), "radius", round(rad, 1), "needle", round(nx, 1), round(ny, 1), len(ring), "shapes")
    json.dump(out, open(OUT, "w"))

def logos():
    import fitz
    D = fitz.open(os.path.join(HERE, "_incoming/compass-logos/minnette-murray.pdf"))[9].get_drawings(); out = []
    pt = lambda p: f"{n2(p.x)} {n2(p.y)}"
    def path(g):
        d, at = "", None
        for k, *v in g["items"]:
            if k == "re": r = v[0]; d += f"M{pt(r.tl)}H{n2(r.x1)}V{n2(r.y1)}H{n2(r.x0)}Z"; at = None; continue
            if k == "qu": q = v[0]; d += f"M{pt(q.ul)}L{pt(q.ur)}L{pt(q.lr)}L{pt(q.ll)}Z"; at = None; continue
            if at is None or abs(at - v[0]) > .01: d += ("Z" if at else "") + "M" + pt(v[0])
            d += "L" + pt(v[1]) if k == "l" else "C" + " ".join(map(pt, v[1:])); at = v[-1]
        return d + ("Z" if at else "")
    for name, ids, (x, y) in CELLS: out.append(dict(name=name, box=[round(x - 220, 1), round(y - 130, 1), 440, 260], d="".join(path(D[i]) for i in ids)))
    json.dump(out, open(LOGOS, "w")); print("logos", [len(o["d"]) for o in out])

def html(r, ver):
    A = 838; o = l = ""  # half the side of each square, the dial in its middle
    for m in json.load(open(LOGOS)):
        l += (f'<figure><svg class="cm" viewBox="{" ".join(map(n2, m["box"]))}" role="img" aria-label="Minnette Murray, {m["name"]}"><path d="{m["d"]}"/></svg>'
              f'<figcaption>Minnette Murray, {m["name"]}</figcaption></figure>')
    for m in json.load(open(OUT)).values():
        x, y = m["c"]
        o += (f'<figure class="cm-item"><svg class="cm" viewBox="{n2(x - A)} {n2(y - A)} {2 * A} {2 * A}" role="img" aria-label="{_h.escape(m["name"])}, the coordinate mark" style="--o:{x}px {y}px;--n:{m["n"][0]}px {m["n"][1]}px">'
              f'<path class="cm-dial" fill-rule="evenodd" d="{m["dial"]}"/><path class="cm-needle" d="{m["needle"]}"/></svg><figcaption>{_h.escape(m["name"])}, the coordinate mark</figcaption></figure>')
    return (f'<section class="sec cms" aria-label="Logo concepts"><link rel="stylesheet" href="{r}css/compass-marks.css?v={ver}"><h2 class="sec-h">Logo concepts</h2>'
            f'<div class="cm-row cm-logos">{l}</div><div class="cm-row">{o}</div></section>')

if __name__ == "__main__": logos() if "logos" in sys.argv else trace()
