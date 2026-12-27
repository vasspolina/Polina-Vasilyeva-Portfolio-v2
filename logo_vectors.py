#!/usr/bin/env python3
"""The projects' wordmarks as exact vectors, best source first: the brand's own vector, then the typeface it is set in,
and only then a trace of the largest original, with nodes at the extremes as a type designer would place them.
Writes into identity_shapes.json, verizon_outlines.json and furniture_outlines.json; run it after identity_trace.py.

    python3 logo_vectors.py [name ...]
"""
import json, os, re, sys
import cv2
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); HOME = os.path.expanduser("~")
DESK = os.path.join(HOME, "Documents", "Desktop items")
n1 = lambda v, q=2: f"{round(float(v), q):g}"

# ------------------------------------------------------------ vector sources
def pdf_path(x, ox, oy, k):
    """A PyMuPDF drawing as one path, moved to ox, oy and scaled by k."""
    out, last = [], None; T = lambda p: f"{n1((p.x-ox)*k)} {n1((p.y-oy)*k)}"
    for it in x["items"]:
        if it[0] == "re":
            r = it[1]; out.append(f"M{n1((r.x0-ox)*k)} {n1((r.y0-oy)*k)}H{n1((r.x1-ox)*k)}V{n1((r.y1-oy)*k)}H{n1((r.x0-ox)*k)}Z"); last = None; continue
        a, b = it[1], it[-1]
        if last is None or abs(a - last) > .01: out.append(("Z" if out and last is not None else "") + "M" + T(a))
        out.append("L" + T(b) if it[0] == "l" else "C" + " ".join(T(p) for p in it[2:])); last = b
    return "".join(out) + "Z"
def font_path(font, text, k=1.0, x=0.0, y=0.0, track=0.0):
    """Text set in a font file, kerned, as one path per letter: [(char, d)], width. k is units per font unit."""
    from fontTools.ttLib import TTFont
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen
    from PIL import ImageFont
    f = TTFont(font); gs, cm, up = f.getGlyphSet(), f.getBestCmap(), f["head"].unitsPerEm; pil = ImageFont.truetype(font, up); o = []
    for i, c in enumerate(text):
        at = pil.getlength(text[:i+1]) - pil.getlength(c) + track*i     # kerning included
        p = SVGPathPen(gs, lambda v: n1(v)); gs[cm[ord(c)]].draw(TransformPen(p, (k, 0, 0, -k, x + at*k, y)))
        if p.getCommands(): o.append((c, p.getCommands()))
    return o

# ------------------------------------------------------------ the trace
def bez(q, t): u = 1 - t; return (u**3)[:, None]*q[0] + (3*u*u*t)[:, None]*q[1] + (3*u*t*t)[:, None]*q[2] + (t**3)[:, None]*q[3]
def unit(v): return v/(np.linalg.norm(v) or 1)
def cubic(P, a, b, err, out, deep=0):
    """Cubic through P leaving along a and arriving against b; split where it is worst."""
    n = len(P); L = np.linalg.norm(np.diff(P, axis=0), axis=1).sum()
    if n < 4 or L < .6: d = np.linalg.norm(P[-1]-P[0])/3; out.append((P[0], P[0]+a*d, P[-1]+b*d, P[-1])); return
    t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]/L; best = None
    for _ in range(24):
        u = 1 - t; b1, b2 = 3*u*u*t, 3*u*t*t
        R = P - (u**3 + b1)[:, None]*P[0] - (b2 + t**3)[:, None]*P[-1]; A, B = b1[:, None]*a, b2[:, None]*b
        M = np.array([[(A*A).sum(), (A*B).sum()], [(A*B).sum(), (B*B).sum()]]); v = np.array([(A*R).sum(), (B*R).sum()])
        s = np.linalg.solve(M, v) if abs(np.linalg.det(M)) > 1e-9 else np.array([L/3, L/3])
        if s.min() < .02*L or s.max() > 1.5*L: s = np.clip(s, .02*L, 1.5*L)
        q = (P[0], P[0]+a*s[0], P[-1]+b*s[1], P[-1]); C = bez(q, t); e = np.linalg.norm(C-P, axis=1)
        if best is None or e.max() < best[0]: best = (e.max(), int(e.argmax()), q)
        tt = np.linspace(0, 1, 400); D = bez(q, tt)                      # nearest parameter, kept in order
        t = np.maximum.accumulate(tt[((P[:, None]-D[None])**2).sum(2).argmin(1)]) if n < 900 else t; t[0], t[-1] = 0, 1
    if best[0] <= err or deep > 5: out.append(best[2]); return
    k = min(max(best[1], 3), n-4) if n > 8 else n//2; w = max(3, min(12, n//6))
    m = unit(P[max(k-w, 0)] - P[min(k+w, n-1)]); cubic(P[:k+1], a, m, err, out, deep+1); cubic(P[k:], -m, b, err, out, deep+1)

def loops(cov, up):
    m = cv2.resize(cv2.copyMakeBorder(cov, 4, 4, 4, 4, cv2.BORDER_CONSTANT, value=0), None, fx=up, fy=up, interpolation=cv2.INTER_CUBIC)
    cs, _ = cv2.findContours((m > .5).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    return [(c[:, 0].astype(float) + .5)/up - 4 for c in cs]
def outline(c, err, corner, step=.5, soft=3):
    """One closed contour, in pixels, to segments: lines (None handles) and cubics."""
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[c, c[:1]], axis=0), axis=1))]; m = max(24, int(s[-1]/step)); q = np.linspace(0, s[-1], m, endpoint=False)
    raw = np.stack([np.interp(q, s, np.r_[c, c[:1]][:, i]) for i in (0, 1)], 1); w = max(3, int(round(2.6/step)))
    g = lambda v, r: sum(np.roll(v, j, 0)*z for j, z in zip(range(-r, r+1), (lambda e: e/e.sum())(np.exp(-.5*(np.arange(-r, r+1)/(r/2))**2))))
    p1 = g(raw, 2); f, b = np.roll(p1, -w, 0)-p1, p1-np.roll(p1, w, 0)
    ang = np.degrees(np.abs((np.arctan2(f[:, 1], f[:, 0])-np.arctan2(b[:, 1], b[:, 0])+np.pi) % (2*np.pi)-np.pi))
    ks = [i for i in range(m) if ang[i] > corner and ang[i] == max(ang[(i+j) % m] for j in range(-w-1, w+2))]; ks = [k for j, k in enumerate(ks) if j == 0 or k-ks[j-1] > w]
    start = ks[0] if ks else int(raw[:, 0].argmin()); raw = np.roll(raw, -start, 0); ks = [k-start for k in ks] or [0]; segs = []
    closed = np.r_[raw, raw[:1]]
    for j, k0 in enumerate(ks):
        k1 = ks[j+1] if j+1 < len(ks) else m; P = closed[k0:k1+1].copy(); real = ang.max() > corner
        if real:                                                             # smooth inside the run only, so corners stay sharp
            pad = np.r_[2*P[0]-P[1:soft*2+1][::-1], P, 2*P[-1]-P[-soft*2-1:-1][::-1]] if len(P) > soft*2+2 else P
            S = g(pad, soft)[soft*2:-soft*2] if len(P) > soft*2+2 else P
            if len(S) == len(P): S[0], S[-1] = P[0], P[-1]; P = S
        else: P = g(closed[:-1], soft); P = np.r_[P, P[:1]]
        d = P[-1]-P[0]; L = np.linalg.norm(d)
        if real and L > 1 and np.abs(d[0]*(P[:, 1]-P[0, 1])-d[1]*(P[:, 0]-P[0, 0])).max()/L < err: segs.append([P[0], None, None, P[-1]]); continue
        marks = {}                                                           # index -> direction at that node
        for ax in (0, 1):
            v = P[:, ax]; ext = []; hi = lo = 0; way = 0; h = .5
            for i in range(1, len(v)):
                if v[i] > v[hi]: hi = i
                if v[i] < v[lo]: lo = i
                if way >= 0 and v[hi]-v[i] > h: ext.append(hi) if way or not real or hi > 0 else None; way, lo = -1, i
                elif way <= 0 and v[i]-v[lo] > h: ext.append(lo) if way or not real or lo > 0 else None; way, hi = 1, i
            for e in ext:
                a = b_ = e
                while a > 0 and abs(v[a-1]-v[e]) < .14: a -= 1
                while b_ < len(v)-1 and abs(v[b_+1]-v[e]) < .14: b_ += 1
                di = np.zeros(2); di[1-ax] = np.sign(P[min(b_+2, len(P)-1), 1-ax]-P[max(a-2, 0), 1-ax]) or 1
                if a <= 6 or b_ >= len(v)-7:
                    if real: continue
                if (b_-a)*step > 26: mid = np.median(v[a:b_+1]); P[a:b_+1, ax] = mid; marks[a] = (di, True); marks[b_] = (di, False)
                else: marks[(a+b_)//2] = (di, False)
        ix = sorted(marks); ix = [i for n_, i in enumerate(ix) if n_ == 0 or i-ix[n_-1] > 3]; z = max(3, min(8, len(P)//4))
        if real: st, en = unit(P[z]-P[0]), unit(P[-1-z]-P[-1])
        else: st = marks[0][0] if 0 in marks else unit(P[3]-P[-4]); en = -st; ix = [i for i in ix if 3 < i < len(P)-4]
        nodes = [(0, st, False)] + [(i,)+marks[i] for i in ix if 2 < i < len(P)-3] + [(len(P)-1, -en, False)]
        for (i0, d0, flat), (i1, d1, _) in zip(nodes, nodes[1:]):
            Q = P[i0:i1+1]
            if flat: segs.append([Q[0], None, None, Q[-1]]); continue
            o = []; cubic(Q, d0, -d1, err, o); segs += [list(q_) for q_ in o]
    return segs
def trace(cov, H=1000, err=.22, corner=40, up=8, small=12, soft=3, q=1):
    """One path for a 0..1 coverage picture; H is the height in units."""
    S = [outline(c, err, corner, soft=soft) for c in loops(cov.astype(np.float32), up) if cv2.contourArea(c.astype(np.float32)) > small]
    pts = np.array([p for s in S for q in s for p in (q[0], q[3])]); x0, y0 = pts.min(0); x1, y1 = pts.max(0); k = H/(y1-y0); T = lambda v: f"{n1((v[0]-x0)*k, q)} {n1((v[1]-y0)*k, q)}"
    d = "".join("M" + T(s[0][0]) + "".join("L"+T(g_[3]) if g_[1] is None else "C"+" ".join(T(v) for v in g_[1:]) for g_ in s) + "Z" for s in S)
    return {"w": round((x1-x0)*k, 1), "h": H, "d": d}, (x0, y0, k)

# ------------------------------------------------------------ the marks
def verizon():
    """The masterbrand logo, straight from the design guidelines (page 15), at the scale of the older outline."""
    import fitz
    ds = [x for x in fitz.open(os.path.join(HOME, "Downloads", "210528-DESIGNED-BY-VERIZON-GUIDELINES-5-28.pdf"))[14].get_drawings() if len(x["items"]) >= 7]
    word = next(x for x in ds if len(x["items"]) > 50); r = word["rect"]; ck = max((x for x in ds if len(x["items"]) == 7), key=lambda x: x["rect"].x0)["rect"]
    k = 292/ck.width                                                         # the mark is 292 units wide in verizon_guide.py
    return {"w": round(r.width*k, 2), "h": round(r.height*k, 2), "d": pdf_path(word, r.x0, r.y0, k), "cx": round((ck.x0-r.x0)*k, 2), "cy": round((r.y0-ck.y0)*k, 2)}
def deck_mask(page, wide):
    """The transparency of a logo picture placed in the 2023 portfolio, the largest copy of it on file."""
    import fitz
    d = fitz.open(os.path.join(DESK, "Portfolio_Polina_Vasilyeva_2023.pdf")); im = next(m for m in d[page].get_images() if m[2] == wide); p = fitz.Pixmap(d, im[1])
    return np.frombuffer(p.samples, np.uint8).reshape(p.height, p.width).astype(np.float32)/255
def chobani(): return trace(cv2.GaussianBlur(deck_mask(1, 1173), (0, 0), .6), err=.5, soft=7, up=6, corner=60)[0]
def wsj():
    from identity_trace import big, cover
    return trace(cover(big("wsj/drop09"), (.06, .08, .94, .126), (0, 0, 0), (255,)*3), up=4, err=.4, soft=5, corner=45)[0]
def furniture():
    """Only a soft picture of this word exists, but it is plain monoline geometry: straight stems, round bowls. Drawn from
    edges measured to a tenth of a pixel on that picture (furniture_site.py draws the round mark the same way)."""
    from fontTools.svgLib.path import parse_path
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen
    q = .5523
    def oval(cx, cy, rx, ry, cw=1):
        a, b = rx*q, ry*q*cw; r = ry*cw
        return f"M{cx-rx} {cy}C{cx-rx} {cy-b} {cx-a} {cy-r} {cx} {cy-r}C{cx+a} {cy-r} {cx+rx} {cy-b} {cx+rx} {cy}C{cx+rx} {cy+b} {cx+a} {cy+r} {cx} {cy+r}C{cx-a} {cy+r} {cx-rx} {cy+b} {cx-rx} {cy}Z"
    def corner(x0, y0, x1, y1, first):  # a quarter of an ellipse; first: which way it sets off
        return f"C{x0+(x1-x0)*q} {y0} {x1} {y1-(y1-y0)*q} {x1} {y1}" if first == "h" else f"C{x0} {y0+(y1-y0)*q} {x1-(x1-x0)*q} {y1} {x1} {y1}"
    B, X = 274.5, 176.1
    f = f"M425.4 {B}V186C425.4 155 446 136.9 478.500 136.9C493 136.9 506 141 517.6 148.3L507.5 165C499 159.6 489 156.6 478.5 156.6C457.5 156.6 446.6 167.5 446.6 188V196.5H502.1V215.6H446.6V{B}Z"
    u = lambda x: (f"M{x} {X}V236.4" + corner(x, 236.4, x+44.2, 277, "v") + corner(x+44.2, 277, x+88.4, 236.4, "h") + f"V{X}H{x+67.55}V234.9" + corner(x+67.55, 234.9, x+44.2, 257.9, "v") + corner(x+44.2, 257.9, x+20.9, 234.9, "h") + f"V{X}Z")
    r = lambda x: f"M{x} {B}V{X}H{x+20.7}V188C{x+27} 178.5 {x+38} 173.3 {x+51} 173.3C{x+54.5} 173.3 {x+58} 173.6 {x+61.2} 174.2L{x+58.5} 194C{x+56} 193.4 {x+53} 193.2 {x+50} 193.2C{x+31} 193.2 {x+20.7} 205 {x+20.7} 224V{B}Z"
    n = (f"M688 {B}V{X}H709V187.4C715.500 178.500 728 173.3 744.1 173.3" + corner(744.1, 173.3, 779.8, 211.3, "h") + f"V{B}H758.6V220" + corner(758.6, 220, 733.8, 192.1, "v") + corner(733.8, 192.1, 709, 220, "h") + f"V{B}Z")
    i = f"M797.3 {X}H817.7V{B}H797.3Z" + oval(807.5, 148.3, 13.8, 13.8)
    t = f"M847.7 149.8H868.5V{X}H903V193H868.5V240C868.5 252 874 258 884.500 258C892 258 900 256 906.6 252.8L910.2 271C902 274.6 892 277.1 880.5 277.1C858.5 277.1 847.7 264 847.7 241V193H827.2V{X}H847.7Z"
    e = ("M1175.5 233H1097.6C1100.500 248 1111 258 1126.3 258C1140 258 1152 254 1162.3 246.8L1171.4 259.8C1159 271 1144 277.1 1126 277.1" + corner(1126, 277.1, 1076.1, 225.3, "h") + corner(1076.1, 225.3, 1125.9, 173.4, "v") + corner(1125.9, 173.4, 1175.7, 225.3, "h") + "Q1175.7 229 1175.5 233Z"
         "M1097.6 216.3H1154.3C1151.5 200.5 1141 191.5 1126 191.5C1111 191.5 1100.4 200.5 1097.6 216.3Z")
    c = "M1313.3 199.8C1304.6 183.500 1287.5 173.4 1267 173.4" + corner(1267, 173.4, 1213.8, 225.35, "h") + corner(1213.8, 225.35, 1267, 277.3, "v") + "C1287.5 277.3 1305 267 1313.7 249.9L1296 241.1C1290.3 251.8 1280 258 1267 258" + corner(1267, 258, 1234.9, 225.2, "h") + corner(1234.9, 225.2, 1267, 192.4, "v") + "C1279.5 192.4 1289.500 198.9 1295.3 209.9Z"
    o = oval(1370.9, 225.35, 53.4, 51.95) + oval(1370.9, 225.2, 32.1, 32.9, -1)
    m = (f"M1434.8 {B}V{X}H1455.9V187.5C1462.4 178.7 1473 173.3 1486 173.3C1499 173.3 1510 178.500 1517.4 188.2C1525 178.500 1540 173.3 1557.9 173.3" + corner(1557.9, 173.3, 1593.1, 211.3, "h") + f"V{B}H1572.4V220"
         + corner(1572.4, 220, 1548.7, 192.1, "v") + corner(1548.7, 192.1, 1525, 220, "h") + f"V{B}H1504.1V220" + corner(1504.1, 220, 1480, 192.1, "v") + corner(1480, 192.1, 1455.9, 220, "h") + f"V{B}Z")
    p = SVGPathPen(None, n1); parse_path(f + u(514.8) + r(618) + n + i + t + u(915) + r(1019.6) + e + oval(1195.5, 264.5, 12.9, 12.9) + c + o + m, TransformPen(p, (1, 0, 0, 1, -425.4, -134.5)))
    return {"w": 1167.7, "h": 142.8, "x": 425.4, "y": 134.5, "d": p.getCommands()}
def fit_words(font, rows, H):
    """Rows of type, each letter centred on the box it has in the original; boxes are (x, y, w, h) in pixels."""
    from fontTools.svgLib.path import parse_path
    from fontTools.pens.boundsPen import BoundsPen
    out = []
    for text, boxes, cap in rows:
        let = [font_path(font, c)[0] for c in text.replace(" ", "")]; bs = []
        for _, d in let: p = BoundsPen(None); parse_path(d, p); bs.append(p.bounds)
        flat = [i for i, (c, _) in enumerate(let) if c in "HINEAWLD"]; k = float(np.mean([boxes[i][3]/(bs[i][3]-bs[i][1]) for i in flat])) if not cap else cap/(bs[flat[0]][3]-bs[flat[0]][1])
        base = float(np.median([boxes[i][1]+boxes[i][3] for i in flat]))
        for i, (c, _) in enumerate(let):
            x = boxes[i][0]+boxes[i][2]/2-(bs[i][0]+bs[i][2])/2*k; out.append((c, font, k, x, base))
    return out
def set_letters(L):
    from fontTools.ttLib import TTFont
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen
    from fontTools.pens.boundsPen import BoundsPen
    f = TTFont(L[0][1]); gs, cm = f.getGlyphSet(), f.getBestCmap(); B = []
    for c, _, k, x, y in L: b = BoundsPen(gs); gs[cm[ord(c)]].draw(TransformPen(b, (k, 0, 0, -k, x, y))); B.append(b.bounds)
    def d(i, ox, oy, z): c, _, k, x, y = L[i]; p = SVGPathPen(gs, lambda v: n1(v)); gs[cm[ord(c)]].draw(TransformPen(p, (k*z, 0, 0, -k*z, (x-ox)*z, (y-oy)*z))); return p.getCommands()
    return B, d
def font_file(n): return next(p for p in (os.path.join(HOME, "Library/Fonts", n), os.path.join("/Library/Fonts", n)) if os.path.exists(p))
def crown():
    """Fakt Pro Bold, each letter where it sits on the cover."""
    from identity_trace import big
    im = big("sarah-crowner/drop01"); h, w = im.shape[:2]; a = im[int(.19*h):int(.42*h), int(.07*w):int(.92*w)]
    m = ((a[..., 0]-a[..., 2] > 25) & (a[..., 0] > 90)).astype(np.uint8); m = cv2.morphologyEx(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5))), cv2.MORPH_OPEN, np.ones((5, 5)))
    st = sorted([s for s in cv2.connectedComponentsWithStats(m)[2][1:].tolist() if s[4] > 900], key=lambda s: (s[1] > 150, s[0])); assert len(st) == 12
    B, d = set_letters(fit_words(font_file("FaktPro-Bold.otf"), [("SARAH", st[:5], 106.6), ("CROWNER", st[5:], 106.6)], 0))
    x0, y0, x1, y1 = min(b[0] for b in B), min(b[1] for b in B), max(b[2] for b in B), max(b[3] for b in B); z = 1000/(y1-y0)
    return {"w": round((x1-x0)*z, 1), "h": 1000, "d": "".join(d(i, x0, y0, z) for i in range(len(B)))}
def willow():
    """PP Pangram Sans Compressed Extrabold, letter by letter in the places they have on the poster."""
    o = json.load(open(os.path.join(HERE, "identity_shapes.json")))["willow"]; p = [[q["x"], q["y"], q["w"], q["h"]] for q in o["p"]]; assert len(p) == 11
    B, d = set_letters(fit_words(font_file("PPPangramSans-CompressedExtrabold.otf"), [("WILLOW", p[:6], None), ("AND WU", p[6:], None)], 0))
    for q, b, i in zip(o["p"], B, range(11)):
        print("  ", "WILLOWANDWU"[i], [round(v, 1) for v in (b[0]-q["x"], b[1]-q["y"], b[2]-b[0]-q["w"], b[3]-b[1]-q["h"])]) if "-v" in sys.argv else None
        q.update(x=round(b[0], 1), y=round(b[1], 1), w=round(b[2]-b[0], 1), h=round(b[3]-b[1], 1), d=d(i, b[0], b[1], 1))
    return o

def run(n): return n, globals()[n]()
def put(f, fn): p = os.path.join(HERE, f); o = json.load(open(p)); fn(o); open(p, "w").write(json.dumps(o, separators=(",", ":"), ensure_ascii=False))
KEEP = {"verizon": ("verizon_outlines.json", lambda o, v: o.update(logo=v)), "furniture": ("furniture_outlines.json", lambda o, v: o.update(word=v)),
        "chobani": ("identity_shapes.json", lambda o, v: o.update(chobani=v)), "willow": ("identity_shapes.json", lambda o, v: o.update(willow=v)),
        "wsj": ("identity_shapes.json", lambda o, v: o["wsj"].update(word=v)), "crown": ("identity_shapes.json", lambda o, v: o["crown"].update(title=v))}
if __name__ == "__main__":
    from multiprocessing import Pool
    with Pool(6) as p:
        for n, v in p.imap_unordered(run, [a for a in sys.argv[1:] if a in KEEP] or list(KEEP)): put(KEEP[n][0], lambda o: KEEP[n][1](o, v)); print(n, v["w"], v["h"], flush=True)
