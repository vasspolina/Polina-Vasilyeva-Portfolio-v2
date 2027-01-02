"""The Open Studios poster as it was in 2016, and how it was written.

Traced from Polina's own file (open stud poster.pdf: the painted lettering with its drips, and the small words running down
the drips letter by letter). Every stroke is cut out of the ink along the centre lines of research_font.py and carries the
moment of the film at which Ouliana's brush passed: HAND was read off the master frame by frame, stroke, then second and
place on the line (1 to 0 where she paints it the other way round).

    python3 research_poster.py <open stud poster.pdf>     writes js/research-lettering.js and assets/research/poster.svg
Units: pixels of the lettering in the file, 1762 x 604; the sheet is SHEET.
"""
import json, os, re, sys
import cv2, numpy as np
import research_font as RF
HERE = os.path.dirname(os.path.abspath(__file__))
SHEET = (-1.1, 2.0, 1761.1, 644.9)
TO = np.array([[1.1608505, .00019782, 8.9042], [-.00008797, 1.1595923, 10.1274]])      # research_font.py to the file, overlaid on it
HAND = {
"O": [(1, [(3.0, 0), (4.1, .62), (5.0, .64), (6.0, 1)]), (4, [(6.1, 1), (7.6, 0)]), (2, [(8.1, 0), (9.3, .3), (11.6, 1)]), (3, [(11.7, 0), (12.8, 1)]), (5, [(13.0, 0), (14.9, 1)])],
"P": [(4, [(18.6, 0), (19.7, .04), (20.5, .32), (21.4, .76), (24.6, 1)]), (3, [(24.8, 1), (26.0, 0)]), (2, [(26.2, 1), (28.0, .42), (28.9, 0)]), (1, [(28.9, 0), (30.1, 1)])],
"E": [(3, [(36.9, 0), (37.7, .34), (38.7, .5), (39.6, .55), (40.5, .7), (41.6, .9), (43.0, 1)]), (4, [(44.9, 1), (46.0, .96), (47.8, .45)]), (1, [(48.9, 0), (50.2, .6)]), (2, [(50.2, 0), (50.9, 1)]), (1, [(50.9, .6), (51.4, 1)]), (4, [(51.5, 0), (52.0, .12), (53.6, .16), (55.2, .46)])],
"N": [(1, [(58.9, 0), (60.6, .46), (62.0, .62), (63.3, 1)]), (2, [(63.6, 0), (66.7, .36), (68.2, .43), (69.7, .5), (71.2, .57), (72.7, .86), (75.6, 1)]), (3, [(75.9, 1), (77.3, .84), (78.8, .74), (80.3, .64), (81.9, .44), (83.4, .14), (87.7, .14), (88.9, 0)])],
"S": [(1, [(94.1, 0), (96.3, .05), (98.4, .24), (99.4, .44), (100.5, .6), (103.3, .63), (104.7, .76), (106.8, 1)]), (2, [(110.2, 0), (111.4, 1)])],
"T": [(3, [(118.6, 1), (119.7, .68), (121.6, .36), (123.5, 0)]), (2, [(123.7, 0), (125.4, .28), (126.7, 1)]), (1, [(127.6, .7), (128.4, .5), (129.3, 0)]), (1, [(129.8, .7), (131.6, 1)])],
"U": [(2, [(134.9, 1), (136.3, 0)]), (1, [(136.4, 1), (137.6, .5), (138.3, .36), (139.0, .28), (139.7, .2), (140.4, .12), (142.4, 0)])],
"D": [(2, [(146.3, 1), (147.7, .93), (148.4, .6), (148.9, .4), (149.6, 0)]), (1, [(149.8, 1), (151.4, .12), (152.1, .1), (152.7, 0)])],
"I": [(1, [(156.3, 1), (157.4, .84)]), (2, [(157.4, 1), (157.7, 0)]), (1, [(157.7, .84), (158.0, .68), (158.7, .55), (159.3, .44), (160.0, .25), (161.0, .1), (162.1, 0)])],
"O.end": [(1, [(168.6, .22), (169.3, .42), (170.0, 1)]), (1, [(170.1, 0), (170.7, .22)]), (2, [(170.9, 1), (171.7, .84), (172.5, .62), (173.4, .34)]), (2, [(173.9, .33), (175.4, .2), (177.0, 0)])],
"S.end": [(1, [(180.9, 0), (181.6, .5), (182.6, 1)]), (2, [(182.8, 0), (183.4, .1), (184.2, .5), (186.8, .56), (188.0, .58), (190.4, .76), (193.2, 1)])],
"2": [(1, [(214.1, 0), (215.4, .3), (216.6, .56), (217.6, .86), (219.0, 1)]), (2, [(220.6, 0), (223.4, .12), (225.6, 1)])],
"0": [(1, [(232.6, .62), (233.8, .5), (235.2, .24), (236.5, 0)]), (1, [(236.7, .62), (238.8, 1)])],
"1": [(1, [(250.9, 0), (255.0, .2), (257.6, .36)]), (1, [(257.7, .36), (260.3, 1)])],
"6": [(1, [(266.9, .28), (268.3, .42), (269.9, .6), (271.5, .72), (275.0, 1)]), (2, [(279.3, 0), (281.1, .55), (282.8, 1)]), (1, [(283.4, .28), (285.5, .2), (290.6, 0)]), (3, [(290.8, 0), (292.6, 1)])]}
K = 3      # the ink is traced three times enlarged

def line(key, n):
    C, _ = RF.spline(RF.parse(RF.S[key]["strokes"][n - 1]), 1.0); p = C[:, :2] @ TO[:, :2].T + TO[:, 2]; return np.column_stack([p, C[:, 2] * 1.16])
def cut(C, u0, u1):
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C[:, :2], axis=0), axis=1))]); n = max(3, int(abs(u1 - u0) * s[-1] / 2)); q = np.linspace(u0, u1, n) * s[-1]
    return np.column_stack([np.interp(q, s, C[:, k]) for k in range(3)])
def d_line(P):
    out = f"M{P[0][0]:.1f} {P[0][1]:.1f}"
    for b in RF.fit(P[:, :2], .5): out += "C" + " ".join(f"{v:.1f}" for p in b[1:] for v in p)
    return out
def trace(m, tol=.42):
    """Outlines of a soft mask, its holes included."""
    m = cv2.GaussianBlur(cv2.resize(m, None, fx=K, fy=K, interpolation=cv2.INTER_CUBIC), (0, 0), 1.1); cs, _ = cv2.findContours((m > .5).astype("uint8"), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); o = ""
    for c in cs:
        if abs(cv2.contourArea(c)) < 9 * K: continue
        p = (c[:, 0].astype(float) + .5) / K; n = len(p); g = np.exp(-.5 * (np.arange(-4, 5) / 1.2) ** 2); g /= g.sum(); p = np.stack([np.convolve(np.r_[p[-4:, j], p[:, j], p[:4, j]], g, "valid") for j in (0, 1)], 1); p = np.vstack([p, p[:1]])
        o += f"M{p[0][0]:.1f} {p[0][1]:.1f}" + "".join("C" + " ".join(f"{v:.1f}" for q in b[1:] for v in q) for b in RF.fit(p, tol)) + "Z"
    return o

def small(pdf):
    """The small words, every letter where it stands on the sheet (the file has more beside it, which stays out)."""
    import fitz
    p = fitz.open(pdf)[0]; k = 1762 / 1191.18408; svg = p.get_svg_image(text_as_path=True); sym = dict(re.findall(r'<path id="(font_[^"]+)" d="([^"]*)"', svg)); o = []
    for m in re.finditer(r'<use ([^>]*)/>', svg):
        a = dict(re.findall(r'([\w:-]+)="([^"]*)"', m[1])); h = a.get("xlink:href", a.get("href", ""))[1:]
        if h not in sym or not sym[h].strip(): continue
        if not a.get("data-text", "").isalnum(): continue
        t = [float(v) for v in re.findall(r"-?[\d.]+(?:e-?\d+)?", a["transform"])]; (t[4] > 0) and o.append(dict(c=a.get("data-text", ""), m=[round(t[0] * k, 3), round(t[3] * k, 3), round((t[4] - .7213) * k, 1), round((t[5] + 1.3287) * k, 1)], d=sym[h]))
    return o

def build(pdf):
    import fitz
    d = fitz.open(pdf); x = fitz.Pixmap(fitz.csGRAY, fitz.Pixmap(d, d[0].get_images()[0][0])); im = np.frombuffer(x.samples, "uint8").reshape(x.height, x.stride)[:, :x.width * x.n:x.n]; ink = 1 - im.astype("float32") / 255; H, W = ink.shape
    P = []
    for key, hand in HAND.items():
        for n, ks in hand:
            C = line(key, n); q = cut(C, ks[0][1], ks[-1][1]); P.append(dict(l=key, q=q, t=[a for a, _ in ks], u=[round(abs(b - ks[0][1]) / abs(ks[-1][1] - ks[0][1]), 3) for _, b in ks]))
    best = np.full((H, W), 1e9, "float32"); who = np.full((H, W), -1, "int32"); yy, xx = np.mgrid[0:H, 0:W]
    for i, p in enumerate(P):                                   # whose ink: the nearest stroke, by its own width
        q = p["q"]; x0, y0, x1, y1 = (int(v) for v in (max(0, q[:, 0].min() - 40), max(0, q[:, 1].min() - 40), min(W, q[:, 0].max() + 40), min(H, q[:, 1].max() + 40)))
        gx, gy = xx[y0:y1, x0:x1].ravel(), yy[y0:y1, x0:x1].ravel(); D = np.full(len(gx), 1e9)
        for c in np.array_split(q[::2], max(1, len(q) // 80)):
            e = np.sqrt((gx[:, None] - c[:, 0]) ** 2 + (gy[:, None] - c[:, 1]) ** 2) - c[:, 2] / 2; D = np.minimum(D, e.min(1))
        D = D.reshape(y1 - y0, x1 - x0); b = best[y0:y1, x0:x1]; m = D < b; b[m] = D[m]; who[y0:y1, x0:x1][m] = i
    who[best > 9] = -1                                          # further out it is a drip or a splash
    near = (best < 9).astype("uint8"); thick = cv2.morphologyEx((ink > .5).astype("uint8"), cv2.MORPH_OPEN, np.ones((5, 5), "uint8")); thick = cv2.dilate(thick, np.ones((3, 3), "uint8"))
    who[(thick == 0) & (best > 2.5)] = -1
    # thick ink a little further out still belongs to its stroke
    far = np.full((H, W), -1, "int32"); lab, cc = cv2.connectedComponents(((thick > 0) & (who < 0)).astype("uint8"))
    for j in range(1, lab):
        m = cc == j; r = cv2.dilate(m.astype("uint8"), np.ones((5, 5), "uint8")) > 0; v = who[r & (who >= 0)]
        if len(v): who[m] = np.bincount(v).argmax()
    out = {}; rest = ink * (who < 0)
    for i, p in enumerate(P):
        m = (who == i).astype("uint8"); m = cv2.dilate(m, np.ones((5, 5), "uint8")).astype("float32") * ink; p["o"] = trace(m); q = p["q"]
        # brush wide enough to lay bare all the ink of the stroke
        ys, xs = np.nonzero((who == i) & (ink > .5)); w = 2 * max((np.sqrt(((q[::3, :2] - (a, b)) ** 2).sum(1)).min() for a, b in zip(xs[::5], ys[::5])), default=10) + 5; p["w"] = round(float(min(w, 46)), 1)
    # what ran down: thin upright pieces, one under the other
    n, lab, st, _ = cv2.connectedComponentsWithStats((rest > .45).astype("uint8"), connectivity=8); pcs = [(j, *st[j]) for j in range(1, n) if st[j, 4] >= 5]; runs = []
    for j, x0, y0, w, h, a in sorted(pcs, key=lambda v: v[2]):
        cx = x0 + w / 2
        g = next((r for r in runs if abs(r["x"] - cx) < 7 and -3 <= y0 - r["y1"] < 60), None)
        if g: g["j"].append(j); g["y1"] = max(g["y1"], y0 + h); g["x"] = cx if h > 20 else g["x"]; g["a"] += a
        else: runs.append(dict(j=[j], x=cx, y0=y0, y1=y0 + h, a=a))
    for r in runs:
        m = np.isin(lab, r["j"]).astype("uint8"); m = cv2.dilate(m, np.ones((5, 3), "uint8")).astype("float32") * np.where(who < 0, ink, ink * cv2.dilate(m, np.ones((5, 1), "uint8"))); r["d"] = trace(m, .4)
        e = [(np.hypot(p["q"][:, 0] - r["x"], (p["q"][:, 1] - r["y0"]) * (1 if r["y1"] - r["y0"] > 25 else 1)).min(), i) for i, p in enumerate(P)]; k = min(e)[1]; q = P[k]["q"]; s = np.hypot(q[:, 0] - r["x"], q[:, 1] - r["y0"]).argmin() / (len(q) - 1)
        r.update(p=k, s=round(float(s), 3), x=round(r["x"], 1), y0=int(r["y0"]), y1=int(r["y1"])); ys, xs = np.nonzero(m > .3); r["b"] = [int(xs.min()) - 2, int(ys.min()) - 2, int(xs.max() - xs.min()) + 5, int(ys.max() - ys.min()) + 5] if len(xs) else None
    runs = [r for r in runs if r["d"] and r["b"]]
    txt = small(pdf); L = [dict(l=p["l"], t=p["t"], u=p["u"], d=d_line(p["q"]), n=round(float(np.linalg.norm(np.diff(p["q"][:, :2], axis=0), axis=1).sum())), w=p["w"], o=p["o"]) for p in P]
    R = [dict(p=r["p"], s=r["s"], b=r["b"], d=r["d"], h=r["y1"] - r["y0"]) for r in runs]; return L, R, txt

if __name__ == "__main__":
    L, R, txt = build(sys.argv[1]); clips = json.load(open(os.path.join(HERE, "research_film.json")))["clips"]; keys = list(HAND)
    data = dict(v=SHEET, k=keys, c=[c["t"] for c in clips], s=L, r=R, t=txt); js = "window.LETTERING=" + json.dumps(data, separators=(",", ":"), ensure_ascii=False) + ";\n"; open(os.path.join(HERE, "js/research-lettering.js"), "w").write(js)
    g = "".join(f'<path transform="matrix({t["m"][0]} 0 0 {t["m"][1]} {t["m"][2]} {t["m"][3]})" d="{t["d"]}"/>' for t in txt)
    open(os.path.join(HERE, "assets/research/poster.svg"), "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{" ".join(map(str, SHEET))}" width="1761" height="645"><path fill="#fff" d="M-2 0H1763V650H-2z"/><path d="{"".join(s["o"] for s in L)}{"".join(r["d"] for r in R)}" fill-rule="nonzero"/>{g}</svg>')
    print(len(js) // 1024, "KB", len(L), "strokes", len(R), "runs", len(txt), "letters")
