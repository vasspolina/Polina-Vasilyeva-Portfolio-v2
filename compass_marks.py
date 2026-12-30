#!/usr/bin/env python3
"""The Compass agent and city marks, in vector: the Benjamin Gernandt logo sheet and the three coordinate marks.

Traced at subpixel precision from the full-size originals (drop11 to drop14), nothing redrawn by hand. The monogram is outlined
once and set in its three places; the folio of the sheet is left out. In a coordinate mark the dial and the needle are apart, so
the dial can turn about its own centre and the needle can swing and settle (css/compass-marks.css).

    python3 compass_marks.py            writes assets/compass/print/gernandt.svg and compass_marks.json
    import compass_marks; compass_marks.html("../", VER)
"""
import html as _h, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "compass_marks.json")
INK = "#231f20"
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
    im = big("compass/drop11"); H, W = im.shape[:2]; g = im.mean(2); dark = cover(im, 255, 33)
    # the gray panel, then the rules, then everything that is lettering
    ys, xs = np.where(np.abs(g - 210) < 6); k = np.bincount(ys, minlength=H) > W * .4; py = np.where(k)[0]; q = np.bincount(xs, minlength=W) > len(py) * .6; px = np.where(q)[0]
    X0, X1, Y0, Y1 = px[0], px[-1] + 1, py[0], py[-1] + 1; panel = np.median(g[Y0 + 5:Y1 - 5, X0 + 5:X0 + 200])
    white = np.clip((g[Y0 + 6:Y1 - 6, X0 + 6:X1 - 6] - panel - 2) / (253 - panel), 0, 1).astype(np.float32); dark[Y0 - 3:Y1 + 3, X0 - 3:X1 + 3] = 0
    lab = cv2.connectedComponentsWithStats((dark > .5).astype(np.uint8), connectivity=8)[2][1:]; rules = [r for r in lab if r[2] > 400 and r[3] < 12]; svg = ""
    for x, y, w, h, _ in rules:
        t = dark[y - 3:y + h + 3, x + 20:x + w - 20].mean(1); yy = (t * np.arange(len(t))).sum() / t.sum() + y - 3 + .5; svg += f'<rect x="{x}" y="{n2(yy - t.sum() / 2)}" width="{w}" height="{n2(t.sum())}"/>'; dark[y - 4:y + h + 4, x - 4:x + w + 4] = 0
    print("rules", [tuple(r[:4]) for r in rules], "panel", X0, Y0, X1, Y1, panel)
    dark[Y1 + 20:, W // 2:] = 0  # the folio
    mono = sorted((r for r in lab if r[3] > 200), key=lambda r: r[0]); m = mono[0]; pad = 6
    d = "".join(p for p, _ in outline(dark[m[1] - pad:m[1] + m[3] + pad, m[0] - pad:m[0] + m[2] + pad].copy(), -pad, -pad, .3))
    wl = cv2.connectedComponentsWithStats((white > .5).astype(np.uint8), connectivity=8)[2][1:]; wm = max(wl, key=lambda r: r[3])
    use = f'<use href="#m" x="{m[0]}" y="{m[1]}"/><use href="#m" x="{mono[1][0]}" y="{mono[1][1]}"/>'; wuse = f'<use href="#m" x="{wm[0] + X0 + 6}" y="{wm[1] + Y0 + 6}"/>'
    for r in mono: dark[r[1] - 5:r[1] + r[3] + 5, r[0] - 5:r[0] + r[2] + 5] = 0
    white[wm[1] - 5:wm[1] + wm[3] + 5, wm[0] - 5:wm[0] + wm[2] + 5] = 0
    print("monogram", [tuple(r[:4]) for r in mono], tuple(wm[:4]))
    def words(mask, x, y):  # line by line, so the enlarged image stays small
        b = cv2.dilate((mask > .3).astype(np.uint8), np.ones((5, 61), np.uint8)); o = ""
        for a, c, w, h, n in cv2.connectedComponentsWithStats(b)[2][1:]:
            a0, c0 = max(a - 4, 0), max(c - 4, 0); o += "".join(p for p, _ in outline(mask[c0:c + h + 4, a0:a + w + 4].copy(), x + a0, y + c0, .16, 8))
        return o
    tone = f"#{int(round(panel)):02x}" + f"{int(round(panel)):02x}" * 2
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="3240" height="2040" viewBox="180 160 3240 2040" fill="{INK}" fill-rule="evenodd"><defs><path id="m" d="{d}"/></defs>'
           f'<rect x="{X0}" y="{Y0}" width="{X1 - X0}" height="{Y1 - Y0}" fill="{INK}"/>{svg}{use}<path d="{words(dark, 0, 0)}"/><g fill="#fff">{wuse}<path d="{words(white, X0 + 6, Y0 + 6)}"/></g></svg>')
    p = os.path.join(HERE, "assets/compass/print/gernandt.svg"); open(p, "w").write(svg); print("gernandt.svg", len(svg) // 1024, "KB")

def html(r, ver):
    A = 838; o = ""  # half the side of each square, the dial in its middle
    for m in json.load(open(OUT)).values():
        x, y = m["c"]
        o += (f'<figure class="cm-item"><svg class="cm" viewBox="{n2(x - A)} {n2(y - A)} {2 * A} {2 * A}" role="img" aria-label="{_h.escape(m["name"])}, the coordinate mark" style="--o:{x}px {y}px;--n:{m["n"][0]}px {m["n"][1]}px">'
              f'<path class="cm-dial" fill-rule="evenodd" d="{m["dial"]}"/><path class="cm-needle" d="{m["needle"]}"/></svg><figcaption>{_h.escape(m["name"])}, the coordinate mark</figcaption></figure>')
    return (f'<section class="sec cms" aria-label="Logo concepts"><link rel="stylesheet" href="{r}css/compass-marks.css?v={ver}"><h2 class="sec-h">Logo concepts</h2>'
            f'<figure class="cm-sheet"><img src="{r}assets/compass/print/gernandt.svg?v={ver}" width="3240" height="2040" alt="Benjamin Gernandt logo concepts: the monogram, the primary lock-up and the white logo" loading="lazy" decoding="async">'
            f'<figcaption>Benjamin Gernandt logo concepts</figcaption></figure><div class="cm-row">{o}</div></section>')

if __name__ == "__main__": trace(); import compass_black; compass_black.main()
