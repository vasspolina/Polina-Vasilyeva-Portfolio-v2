#!/usr/bin/env python3
"""Pratt Shows as clean vectors: the form, the lettering, the alphabet and the Pratt logo -> identity_shapes.json.

The form and PRATT SHOWS are fitted to the lossless 4000 px postcard, on the centre of its black line, with as few
curves as the drawing needs (nodes on the corners and extremes). The last S is the first S, cut by the form.
The rest of the alphabet and the logo are the outlines inside the Metropolis ad's PDF.

    python3 pratt_shapes.py
"""
import glob, io, json, os
import cv2, fitz
import numpy as np
from PIL import Image
from fontTools.cffLib import CFFFontSet
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont
from identity_trace import B
HERE = os.path.dirname(os.path.abspath(__file__))
AD = os.path.expanduser("~/Documents/untitled folder/2677*/*/2677_pratt show_metropolis _ad %s.pdf")
K = 1600 / 4000
LINE = 5          # the black line, px

def outline(cov, up=4):
    """The outer and inner edges of a 0..1 coverage image, sub-pixel, one point per px."""
    m = cv2.resize(cov.astype(np.float32), None, fx=up, fy=up, interpolation=cv2.INTER_CUBIC)
    cs, h = cv2.findContours((cv2.GaussianBlur(m, (0, 0), up*.5) > .5).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    out = []
    for c, q in zip(cs, h[0]):
        if cv2.contourArea(c) < 400*up*up: continue
        p = (c[:, 0].astype(float) + .5)/up - .5; p = np.r_[p, p[:1]]
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = int(s[-1]); t = np.linspace(0, s[-1], n, endpoint=False)
        p = np.stack([np.interp(t, s, p[:, i]) for i in (0, 1)], 1)
        for _ in range(3): p = (np.roll(p, 1, 0) + 2*p + np.roll(p, -1, 0))/4
        out.append((p, q[3] >= 0))
    return out

def unit(v): return v/(np.linalg.norm(v) or 1)
def axis(v, deg):
    """a direction within deg of horizontal or vertical is made exactly so"""
    for a in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        if np.degrees(np.arccos(np.clip(unit(v) @ a, -1, 1))) < deg: return np.array(a, float)
    return unit(v)
def ends(P, first, w=14):
    q = P[:w] if first else P[-w:]; q = q - q.mean(0); v = np.linalg.svd(q)[2][0]
    return v*np.sign(v @ ((P[w-1] - P[0]) if first else (P[-1] - P[-w])))

def cubic(P, a, b):
    """one least-squares cubic from P[0] to P[-1] with end directions a, b; returns it and its error"""
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; L = s[-1]; u = s/L
    for _ in range(40):
        M = B(u); X, Y = M[:, 1:2]*a, -M[:, 2:3]*b
        R = P - (M[:, :1] + M[:, 1:2])*P[0] - (M[:, 2:3] + M[:, 3:])*P[-1]
        A = np.array([[(X*X).sum(), (X*Y).sum()], [(X*Y).sum(), (Y*Y).sum()]]); k = np.linalg.solve(A + np.eye(2)*1e-9, [(X*R).sum(), (Y*R).sum()])
        k = np.clip(k, L*.05, L*.9); C = np.stack([P[0], P[0] + a*k[0], P[-1] - b*k[1], P[-1]])
        t = np.linspace(0, 1, 400); Q = B(t) @ C; d = ((P[:, None] - Q[None])**2).sum(2); j = d.argmin(1); u = np.maximum.accumulate(t[j]); u[0], u[-1] = 0, 1
    e = np.sqrt(d.min(1)); return C, e.max(), int(e.argmax())

def curve(P, a, b, tol, out):
    C, e, k = cubic(P, a, b)
    if e < tol or len(P) < 50: out.append(C); return
    k = min(max(k, 24), len(P) - 25); t = axis(ends(P[k-12:k+13], True, 25), 2.5)
    curve(P[:k+1], a, t, tol, out); curve(P[k:], t, b, tol, out)

def straight(P, tol=.45):
    d = unit(P[-1] - P[0]); v = P - P[0]; return np.abs(v[:, 0]*d[1] - v[:, 1]*d[0]).max() < tol
def run(P, square):
    """how far from the start the outline stays on one line, and that line's direction"""
    if len(P) < 80: return 0, None
    v = unit(P[40] - P[3]); v = axis(v, 1.2) if square else v; o = P[:40].mean(0)
    for _ in range(3):
        d = np.abs((P - o)[:, 0]*v[1] - (P - o)[:, 1]*v[0]); far = np.flatnonzero(d[8:] > (.3 if square else .9)); i = 8 + (far[0] if len(far) else len(P) - 9)
        if not square and i > 60: v = unit(P[i-6] - P[3]); o = P[3:i-5].mean(0)
    i = max(i - 14, 0); return (i, v) if i > 45 else (0, None)

def fit(p, off, tol, corner=24, square=True):
    """segments of a closed outline, moved off px to its right-hand side (outward for these outlines)"""
    n = len(p); w = 12
    f, b = np.roll(p, -w, 0) - p, p - np.roll(p, w, 0)
    ang = np.degrees(np.abs((np.arctan2(f[:, 1], f[:, 0]) - np.arctan2(b[:, 1], b[:, 0]) + np.pi) % (2*np.pi) - np.pi))
    ks = [i for i in range(n) if ang[i] > corner and ang[i] >= max(ang[(i + j) % n] for j in range(-w, w + 1))]
    ks = [k for j, k in enumerate(ks) if j == 0 or k - ks[j-1] > w]
    t = np.roll(p, -4, 0) - np.roll(p, 4, 0); t /= np.linalg.norm(t, axis=1)[:, None]; q = p + off*np.stack([t[:, 1], -t[:, 0]], 1)
    if not ks: ks = [int(q[:, 1].argmin())]; loop = True
    else: loop = False
    secs = []
    for j, k in enumerate(ks):
        e = ks[(j + 1) % len(ks)]; e += n if e <= k else 0
        g = 0 if loop else 9; secs.append(q[np.arange(k + g, e - g + 1) % n])
    if loop: secs[0][-1] = secs[0][0]
    else:
        for j in range(len(secs)):   # corners: where the two sides meet when they are run on
            A, C = secs[j-1], secs[j]; u, v = ends(A, False, min(30, len(A)//2)), ends(C, True, min(30, len(C)//2))
            if straight(A): u = unit(A[-1] - A[0])
            if straight(C): v = unit(C[-1] - C[0])
            if square: u, v = axis(u, .8), axis(v, .8)
            a0, c0 = (A.mean(0) if straight(A) else A[-3:].mean(0)), (C.mean(0) if straight(C) else C[:3].mean(0))
            s = np.linalg.solve(np.stack([u, -v], 1), c0 - a0); X = a0 + u*s[0]
            secs[j-1] = np.r_[A, [X]]; secs[j] = np.r_[[X], C]
    segs = []; worst = 0
    for P in secs:
        if not loop and straight(P, .9): segs.append((P[0], None, None, P[-1])); continue
        (i, va), (j, vb) = ((0, None), (0, None)) if loop else (run(P, square), run(P[::-1], square)); j = len(P) - 1 - j; P = P.copy()
        if i: P[i] = P[0] + va*((P[i] - P[0]) @ va)
        if j < len(P) - 1: P[j] = P[-1] + vb*((P[j] - P[-1]) @ vb)
        if i: segs.append((P[0], None, None, P[i]))
        Q = P[i:j+1]
        a = unit(P[i] - P[0]) if i else ends(Q, True); b_ = unit(P[-1] - P[j]) if j < len(P) - 1 else ends(Q, False)
        if square or loop: a, b_ = axis(a, 3), axis(b_, 3)
        d = np.gradient(cv2.GaussianBlur(Q.astype(np.float32), (1, 21), 5, borderType=cv2.BORDER_REPLICATE), axis=0)
        cut = [m for ax in (0, 1) for m in range(24, len(Q) - 24) if d[m-1, ax]*d[m, ax] <= 0 and np.abs(d[m-12, ax] - d[m+12, ax]) > .02]
        cut = sorted(cut); cut = [m for x, m in enumerate(cut) if x == 0 or m - cut[x-1] > 24]
        nodes = [0] + cut + [len(Q) - 1]; dirs = [a] + [axis(d[m], 20) for m in cut] + [b_]
        for x in range(len(nodes) - 1): curve(Q[nodes[x]:nodes[x+1]+1], dirs[x], dirs[x+1], tol, segs)
        if j < len(P) - 1: segs.append((P[j], None, None, P[-1]))
    return segs

def path(loops, ox=0, oy=0, k=K, dp=2):
    T = lambda v: f"{round((v[0]-ox)*k, dp):g} {round((v[1]-oy)*k, dp):g}"; o = ""
    for s in loops: o += "M" + T(s[0][0]) + "".join("L" + T(q[3]) if q[1] is None else "C" + " ".join(T(x) for x in q[1:]) for q in s) + "Z"
    return o

def postcard():
    a = np.asarray(Image.open(os.path.join(HERE, "_source-portfolio/source/pratt/postcard-yellow.png")).convert("RGB")).astype(np.float32)
    H, W = a.shape[:2]; pad = 24; mint = np.array([204, 223, 219.])
    g = np.pad(a, ((pad, pad), (pad, pad), (0, 0)), constant_values=0); g[:pad] = g[-pad:] = mint; g[:, :pad] = g[:, -pad:] = mint
    m = (np.abs(g - mint).sum(2) < 60).astype(np.uint8); n, lab = cv2.connectedComponents(m, connectivity=4); out = lab == lab[2, 2]
    near = cv2.dilate(out.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    cov = 1 - np.where(near, g[..., 1]/mint[1], 0).clip(0, 1); cov[260:, :][:, :][m[260:, :] == 0] = np.maximum(cov[260:], 0)[m[260:, :] == 0]
    n, lab, st, _ = cv2.connectedComponentsWithStats((cov > .5).astype(np.uint8)); big = 1 + st[1:, 4].argmax()
    cov = np.where(cv2.dilate((lab == big).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0, cov, 0); cov[cv2.erode((lab == big).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0] = 1
    p, _ = max((c for c in outline(cov, 3) if not c[1]), key=lambda c: len(c[0]))
    form = fit(p - pad, side(p)*-LINE/2, 1.1, 30, square=False)
    yel = (a[..., 0] > 200) & (a[..., 2] < 60); n, lab, st, _ = cv2.connectedComponentsWithStats(yel.astype(np.uint8))
    ids = sorted([i for i in range(1, n) if st[i, 4] > 9000], key=lambda i: (st[i, 1] > H/2, st[i, 0])); L = []
    for i in ids[:-1]:
        x, y, w, h, _ = st[i]; b = 10; z = lab[y-b:y+h+b, x-b:x+w+b] == i
        c = np.where(cv2.dilate(z.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0, a[y-b:y+h+b, x-b:x+w+b, 0]/255, 0)
        loops = [fit(q, side(q)*LINE/2*(-1 if hole else 1), .6) for q, hole in outline(c)]
        pts = np.array([v for s in loops for g_ in s for v in (g_[0], g_[3])]); o = pts.min(0); e = pts.max(0)
        L.append({"x": round((x-b+o[0])*K, 2), "y": round((y-b+o[1])*K, 2), "w": round((e-o)[0]*K, 2), "h": round((e-o)[1]*K, 2), "d": path(loops, *o)})
    s = L[5]; dx = (st[ids[-1], 0] - st[ids[5], 0])*K
    L.append({**s, "x": round(s["x"] + dx, 2), "cut": 1})
    return {"w": 1600, "h": round(H*K, 1), "blob": path([form]), "let": L}
def side(p): x, y = p.T; return np.sign((x*np.roll(y, -1) - np.roll(x, -1)*y).sum())


def small(box, tol=1.):
    """black type or a mark on the mint, from a small part of the postcard enlarged 4 times; one path"""
    x0, y0, x1, y1 = box; U = 4
    a = np.asarray(Image.open(os.path.join(HERE, "_source-portfolio/source/pratt/postcard-yellow.png")).convert("RGB").crop(box).resize(((x1-x0)*U, (y1-y0)*U), 3)).astype(np.float32)
    loops = [(fit(q, 0, tol, 30), q) for q, _ in outline(1 - (a[..., 1]/223).clip(0, 1), 2)]
    return [l for l, _ in loops], U
def piece(loops, U, H=1000):
    v = np.array([q for s in loops for g in s for q in (g[0], g[3])]); o, e = v.min(0), v.max(0); k = H/(e - o)[1]
    return {"w": round((e - o)[0]*k, 1), "h": H, "d": path(loops, *o, k, 1)}, o, e

BOLD, SQ = 30, .959     # Medium from the ad's Regular: each side 15 units heavier, then back to the cap height
def alphabet(let):
    """Every letter on a 700-unit cap height, Apercu Medium: [width, outline, extra weight]"""
    R, D = apercu("RFINAL_revised"), apercu("R4b"); out = {}
    name = dict(zip("0123456789", "zero one two three four five six seven eight nine".split()))
    for ch in "ABCDEFGHIJMNOPRSTUVWXY01234579":
        cs = R if name.get(ch, ch) in R else D; g = cs[name.get(ch, ch)]; b = BoundsPen(None); g.draw(b); x0, _, x1, _ = b.bounds
        p = SVGPathPen(None, lambda v: f"{round(v, 1):g}"); g.draw(TransformPen(p, (1.015*SQ, 0, 0, -SQ, -x0*1.015*SQ, 700 - 350*(1 - SQ)))); out[ch] = [round((x1 - x0)*1.015*SQ), p.getCommands(), round(BOLD*SQ, 1)]
        if ch == "9":
            w = (x1 - x0)*1.015*SQ; p = SVGPathPen(None, lambda v: f"{round(v, 1):g}"); g.draw(TransformPen(p, (-1.015*SQ, 0, 0, SQ, x1*1.015*SQ, 350*(1 - SQ)))); out["6"] = [round(w), p.getCommands(), round(BOLD*SQ, 1)]
    k = 700/(let[6]["h"])
    for ch, q in zip("PRATTSHOW", let):      # the letters of the lockup itself
        n = [float(v) for v in __import__("re").findall(r"-?[\d.]+", q["d"])]; it = iter(n); oy = 0 if q["h"] < 250 else (let[6]["h"] - q["h"])/2; odd = [False]
        def num(m): odd[0] = not odd[0]; v = float(m[0]); return f"{round((v if odd[0] else v + oy)*k, 1):g}"
        out[ch] = [round(q["w"]*k), __import__("re").sub(r"-?[\d.]+", num, q["d"]), 0]
    out["L"] = [418, "M0 0H115V592H418V700H0Z", 0]                 # not in the ad: drawn with its stem and bar
    out["Z"] = [491, "M21 0H477V50L156 592H491V700H0V650L333 108H21Z", 0]
    out["K"] = [526, "M0 0H115V263L363 0H496L214 310L526 700H380L115 356V700H0Z", 0]
    return out

def apercu(tag, bold=False):
    d = fitz.open(glob.glob(AD % tag)[0])
    for x in d[0].get_fonts():
        n, _, _, b = d.extract_font(x[0])
        if n.endswith("Bold") == bold: c = CFFFontSet(); c.decompile(io.BytesIO(b), None); return c[0].CharStrings
def main():
    f = os.path.join(HERE, "identity_shapes.json"); S = json.load(open(f)); P = S["pratt"]; P.update(postcard())
    loops, U = small((1360, 60, 2640, 230)); P["spring"], o, e = piece(loops, U); print("spring at", (1360 + o[0]/U)*K, (60 + o[1]/U)*K, (e - o)[0]/U*K, len(loops))
    x = [max(q[3][0] for q in s) for s in loops]; X = max(x); last = [s for s in loops if min(q[0][0] for q in s) > X - 130*4*.75]   # the 8
    P["abc"] = alphabet(P["let"]); eight, *_ = piece(last, U, 716); P["abc"]["8"] = [round(eight["w"]), eight["d"], 0, -8]
    loops, U = small((3440, 2010, 3980, 2220)); P["logo"], o, e = piece(loops, U); print("logo at", (3440 + o[0]/U)*K, (2010 + o[1]/U)*K, (e - o)[0]/U*K, len(loops))
    json.dump(S, open(f, "w"), separators=(",", ":")); print("form", P["blob"].count("C"), "curves;", len(P["abc"]), "letters", len(json.dumps(P))//1024, "KB")
if __name__ == "__main__": main()
