#!/usr/bin/env python3
"""Traces the drawn parts of the identities to vector, from the full-size originals: identity_shapes.json.

Lettering is thresholded between its own two colours, outlined at subpixel precision, split at its corners
and fitted with cubic curves (Schneider). Nothing is redrawn by hand.

    python3 identity_trace.py && python3 logo_vectors.py   # the second puts the exact logos back over the traced ones
"""
import glob, json, os, re
import cv2
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))

def big(base):
    fs = glob.glob(os.path.join(HERE, "assets", base + "-*.webp"))
    fs = [f for f in fs if re.fullmatch(re.escape(os.path.basename(base)) + r"-\d+\.webp", os.path.basename(f))]
    return np.asarray(Image.open(max(fs, key=lambda f: int(re.findall(r"-(\d+)\.webp", f)[0]))).convert("RGB")).astype(np.float32)

def B(t): u = 1 - t; return np.stack([u**3, 3*t*u*u, 3*t*t*u, t**3], 1)
def fit(P, t0, t1, err, out):
    """Least-squares cubic through P with end tangents t0, t1; splits at the worst point."""
    n = len(P); d = np.linalg.norm(P[-1] - P[0])
    if n < 3: out.append((P[0], P[0] + t0*d/3, P[-1] + t1*d/3, P[-1])); return
    u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; L = u[-1]; u = u/L
    for it in range(5):
        b = B(u); A1, A2 = b[:, 1:2]*t0, b[:, 2:3]*t1
        R = P - (b[:, :1] + b[:, 1:2])*P[0] - (b[:, 2:3] + b[:, 3:])*P[-1]
        c = np.array([[(A1*A1).sum(), (A1*A2).sum()], [(A1*A2).sum(), (A2*A2).sum()]]); x = np.array([(A1*R).sum(), (A2*R).sum()])
        det = np.linalg.det(c)
        a = np.linalg.solve(c, x) if abs(det) > 1e-9 else np.array([L/3, L/3])
        if a.min() < 1e-3*L or a.max() > 3*L: a = np.array([L/3, L/3])
        C = np.stack([P[0], P[0] + t0*a[0], P[-1] + t1*a[1], P[-1]])
        Q = b @ C; e = ((Q - P)**2).sum(1); k = int(e.argmax())
        if e[k] < err*err: out.append(tuple(C)); return
        d1 = 3*(C[1:] - C[:-1]); v = 1 - u
        q1 = (v*v)[:, None]*d1[0] + (2*u*v)[:, None]*d1[1] + (u*u)[:, None]*d1[2]
        d2 = 2*(d1[1:] - d1[:-1]); q2 = v[:, None]*d2[0] + u[:, None]*d2[1]
        den = (q1*q1).sum(1) + ((Q - P)*q2).sum(1)
        u = np.clip(u - ((Q - P)*q1).sum(1)/np.where(abs(den) < 1e-9, 1, den), 0, 1); u[0], u[-1] = 0, 1
        if (np.diff(u) <= 0).any(): break
    k = min(max(k, 1), n - 2); a, b_ = max(k - 6, 0), min(k + 6, n - 1)
    t = P[a] - P[b_]; t = t/(np.linalg.norm(t) or 1)
    fit(P[:k+1], t0, t, err, out); fit(P[k:], -t, t1, err, out)

def edge(mask, up):
    """Outlines of a 0..1 coverage image, enlarged so the edge lands between pixels."""
    m = cv2.resize(mask, None, fx=up, fy=up, interpolation=cv2.INTER_CUBIC)
    m = cv2.GaussianBlur(m, (0, 0), up*.45)
    cs, h = cv2.findContours((m > .5).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    return [c[:, 0].astype(float)/up for c in cs], (h[0] if h is not None else [])

def curve(c, err, corner=38, w=None):
    n = len(c); ln = np.linalg.norm(np.diff(np.r_[c, c[:1]], axis=0), axis=1).sum()
    m = max(int(min(n, ln*1.5)), 12); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[c, c[:1]], axis=0), axis=1))]
    q = np.linspace(0, s[-1], m, endpoint=False); cc = np.r_[c, c[:1]]
    p = np.stack([np.interp(q, s, cc[:, k]) for k in (0, 1)], 1)
    for _ in range(2): p = (np.roll(p, 1, 0) + 2*p + np.roll(p, -1, 0))/4   # takes the pixel steps off
    w = w or max(4, min(9, m//14))
    f, b = np.roll(p, -w, 0) - p, p - np.roll(p, w, 0)
    ang = np.degrees(np.abs((np.arctan2(f[:, 1], f[:, 0]) - np.arctan2(b[:, 1], b[:, 0]) + np.pi) % (2*np.pi) - np.pi))
    ks = [i for i in range(m) if ang[i] > corner and ang[i] >= max(ang[(i + j) % m] for j in range(-w, w + 1))]
    ks = [k for j, k in enumerate(ks) if j == 0 or k - ks[j-1] > w//2]
    if not ks: ks = [0]
    segs = []
    for j, k in enumerate(ks):
        e = ks[(j + 1) % len(ks)]; e = e if e > k else e + m
        P = p[np.arange(k, e + 1) % m]
        g = min(6, len(P) - 1); z = min(1, max(0, len(P) - 2))
        a = P[g] - P[0]; b_ = P[-1-g] - P[-1]
        if len(ks) == 1 and ang[ks[0]] <= corner: a = p[(k + 3) % m] - p[k - 3]; b_ = -a
        u, v = P[-1] - P[0], P - P[0]; dev = np.abs(u[0]*v[:, 1] - u[1]*v[:, 0])/(np.linalg.norm(P[-1] - P[0]) or 1)
        if dev.max() < err*1.1 and len(ks) > 1: segs.append((P[0], None, None, P[-1])); continue
        fit(P, a/(np.linalg.norm(a) or 1), b_/(np.linalg.norm(b_) or 1), err, segs)
    return segs

def path(cs, ox, oy, k, err, corner):
    o = []
    for c in cs:
        s = curve(c, err, corner)
        T = lambda v: f"{round((v[0]-ox)*k, 1):g} {round((v[1]-oy)*k, 1):g}"
        o.append("M" + T(s[0][0]) + "".join(("L" + T(q[3])) if q[1] is None else "C" + " ".join(T(x) for x in q[1:]) for q in s) + "Z")
    return "".join(o)

def cover(im, box, ink, ground):
    h, w = im.shape[:2]; x0, y0, x1, y1 = [int(v) for v in (box[0]*w, box[1]*h, box[2]*w, box[3]*h)]
    c = im[y0:y1, x0:x1]; a, b = np.array(ink, float), np.array(ground, float)
    return np.clip(((c - b) @ (a - b))/((a - b) @ (a - b)), 0, 1).astype(np.float32)

def word(im, box, ink, ground, H=1000, err=.35, corner=38, minarea=.0004, keep=None, up=None):
    """One path for everything inked in the box; H is the height in units."""
    m = cover(im, box, ink, ground); m = cv2.copyMakeBorder(m, 4, 4, 4, 4, cv2.BORDER_CONSTANT, value=0)
    up = up or max(2, min(6, round(1600/max(m.shape))))
    cs, h = edge(m, up); A = m.size
    cs = [c for i, c in enumerate(cs) if cv2.contourArea(c.astype(np.float32)) > A*minarea]
    pts = np.concatenate(cs); x0, y0 = pts.min(0); x1, y1 = pts.max(0); k = H/(y1 - y0); err = max(err, (y1 - y0)*.0013)
    return {"w": round((x1-x0)*k, 1), "h": H, "d": path(cs, x0, y0, k, err, corner)}

def parts(im, box, ink, ground, W=1000, err=.35, corner=38, minarea=.0004, fill=False, close=0):
    """Every separate shape in the box with its own path and place; the box is W units wide."""
    m = cover(im, box, ink, ground)
    if close: m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (close, close)))
    k = W/m.shape[1]; H = m.shape[0]*k; m = cv2.copyMakeBorder(m, 4, 4, 4, 4, cv2.BORDER_CONSTANT, value=0)
    up = max(2, min(4, round(1600/max(m.shape)))); cs, h = edge(m, up); o = []; err = max(err, m.shape[1]*.0009)
    for i, c in enumerate(cs):
        if h[i][3] >= 0 or cv2.contourArea(c.astype(np.float32)) < m.size*minarea: continue
        kids = [] if fill else [cs[j] for j in range(len(cs)) if h[j][3] == i and cv2.contourArea(cs[j].astype(np.float32)) > m.size*minarea*.1]
        a, b = c.min(0), c.max(0)
        o.append({"x": round((a[0]-4)*k, 1), "y": round((a[1]-4)*k, 1), "w": round((b[0]-a[0])*k, 1), "h": round((b[1]-a[1])*k, 1), "d": path([c]+kids, a[0], a[1], k, err, corner)})
    return {"w": W, "h": round(H, 1), "p": o}

def hexs(im, x, y, n=6):
    h, w = im.shape[:2]; c = im[int(y*h)-n:int(y*h)+n, int(x*w)-n:int(x*w)+n].reshape(-1, 3); return "#%02X%02X%02X" % tuple(int(round(v)) for v in np.median(c, 0))
def rgb(h): return tuple(int(h[i:i+2], 16) for i in (1, 3, 5))

def cut(im, box, hue, sat=.42, close=9, H=1000, err=1.1, val=(0, 1)):
    """The largest single form of one hue in the box, text inside it filled in: the cut paper shapes."""
    h, w = im.shape[:2]; c = im[int(box[1]*h):int(box[3]*h), int(box[0]*w):int(box[2]*w)]
    c = cv2.bilateralFilter(c/255, 7, .12, 5); hsv = cv2.cvtColor(c, cv2.COLOR_RGB2HSV)
    d = np.abs((hsv[..., 0] - hue + 180) % 360 - 180)
    m = ((d < 24) & (hsv[..., 1] > sat) & (hsv[..., 2] > val[0]) & (hsv[..., 2] < val[1])).astype(np.uint8)
    E_ = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))
    m = cv2.copyMakeBorder(m, 20, 20, 20, 20, cv2.BORDER_CONSTANT, value=0)
    m = cv2.morphologyEx(cv2.morphologyEx(m, cv2.MORPH_CLOSE, E_(close)), cv2.MORPH_OPEN, E_(7))
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); b = max(cs, key=cv2.contourArea)
    f = np.zeros(m.shape, np.uint8); cv2.drawContours(f, [b], -1, 1, -1)
    f = cv2.GaussianBlur(f.astype(np.float32), (0, 0), 2.2); cs, _ = edge(f, 2); b = max(cs, key=lambda q: cv2.contourArea(q.astype(np.float32)))
    a, z = b.min(0), b.max(0); k = H/(z[1] - a[1])
    px = c[np.asarray(m[20:-20, 20:-20], bool)]; col = "#%02X%02X%02X" % tuple(int(round(v*255)) for v in np.median(px, 0))
    return {"w": round((z[0]-a[0])*k, 1), "h": H, "c": col, "d": path([b], a[0], a[1], k, err*k, 34)}

W_, K, G, Y, RED, OX, D = (255,)*3, (0,)*3, rgb("#16A076"), rgb("#F4F501"), rgb("#FF3601"), rgb("#701900"), rgb("#2F2F2F")

def wsj():
    o = {}  # The Wall Street Journal
    d9, d8, d3, d2, d5 = (big(f"wsj/drop{i}") for i in ("09", "08", "03", "02", "05"))
    ws = o["wsj"] = {
        "word": word(d9, (.06, .08, .94, .126), K, W_, minarea=.00005), "4": word(d9, (.12, .33, .85, .74), W_, G),
        "1": word(d3, (.28, .2, .7, .585), W_, RED, minarea=.02), "6": word(big("wsj/drop10"), (.17, .125, .84, .295), W_, G),
        "b0": word(d2, (.26, .15, .47, .277), W_, RED, minarea=.02), "b1": word(d2, (.04, .283, .225, .408), W_, RED, minarea=.02),
        "news": word(d8, (.1, .325, .9, .46), W_, G), "opin": word(big("wsj/drop11"), (.12, .098, .88, .226), K, G),
        "crit": word(big("wsj/drop12"), (.08, .098, .92, .212), G, Y), "learn": word(big("wsj/drop13"), (.05, .098, .95, .198), W_, D),
        "list": word(d5, (.05, .29, .95, .5), K, W_), "future": word(d5, (.04, .83, .57, .955), K, W_), "tech": word(d5, (.04, .56, .57, .685), K, W_),
        "pod": parts(big("wsj/drop14"), (0, .005, 1, .455), RED, OX, minarea=.002), "wsj": word(big("wsj/drop14"), (.4, .22, .6, .27), W_, OX),
        "chal": parts(big("wsj/drop15"), (0, .295, 1, .728), RED, OX, minarea=.004), "habits": word(big("wsj/drop15"), (.2, .13, .8, .27), W_, OX)}
    ws["price"] = {k: parts(im, bx, W_, gd, minarea=.01) for k, im, bx, gd in
                   (("1", d3, (.28, .2, .7, .585), RED), ("4", d9, (.12, .33, .85, .74), G), ("6", big("wsj/drop10"), (.17, .125, .84, .295), G))}
    return o

def pratt():
    o = {}  # Pratt Shows
    y, g = big("pratt/postcard-yellow"), big("pratt/drop02")
    mint = rgb("#CCDFDB"); h, w = y.shape[:2]
    out = (np.abs(y - np.array(mint)).sum(2) < 40).astype(np.uint8)   # the ground outside the form
    n, lab, st, _ = cv2.connectedComponentsWithStats(out, connectivity=4)
    grd = np.isin(lab, [i for i in range(1, n) if st[i, 4] > 9000 and (st[i, 0] == 0 or st[i, 1] == 0 or st[i, 0]+st[i, 2] == w or st[i, 1]+st[i, 3] == h)])
    blob = (~grd).astype(np.uint8); blob[:235, 495:] = 0; blob = cv2.morphologyEx(blob, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    n, lab, st, _ = cv2.connectedComponentsWithStats(blob); blob = (lab == 1 + st[1:, 4].argmax()).astype(np.float32)
    cs, _ = edge(blob, 2); b = max(cs, key=lambda q: cv2.contourArea(q.astype(np.float32))); k = 1600/w
    let = parts(y, (.09, .13, .91, .84), (255, 255, 0), W_, W=.82*1600, minarea=.004)
    for p in let["p"]: p["x"] = round(p["x"] + .09*1600, 1); p["y"] = round(p["y"] + .13*h*k, 1)
    o["pratt"] = {"w": 1600, "h": round(h*k, 1), "blob": path([b], 0, 0, k, 1.2, 38), "let": let["p"],
                  "spring": word(y, (.3, .02, .7, .1), K, mint, minarea=.0002), "logo": word(y, (.86, .89, .995, .985), K, mint, minarea=.0002)}
    return o

def lit():
    o = {}  # Yale Literature Paper
    a, c, e, f = (big(f"literature-paper/drop0{i}") for i in (1, 3, 4, 2))
    o["lit"] = {"bird": cut(a, (.01, .02, .46, .555), 14), "tomato": cut(a, (0, .52, .41, .995), 14, close=15), "bottle": cut(a, (.49, .02, .97, .99), 57, close=21),
                "boot": cut(c, (.17, .02, .56, .76), 222, close=17), "leaf": cut(c, (.5, .6, .74, .998), 150, sat=.25, close=15, val=(0, .6)),
                "turnip": cut(e, (.34, .04, .5, .37), 322, close=13), "shard": cut(e, (.5, .47, .73, .995), 322, close=13)}
    return o

def crown():
    o = {}  # Sarah Crowner: the sewn totems, and the cover title
    t = big("sarah-crowner/drop04"); q = []
    for nm, bx, hu, val in (("red", (.1, .37, .24, .79), 9, (.4, 1)), ("blue", (.24, .11, .355, .79), 226, (.3, 1)), ("navy", (.355, .27, .47, .79), 210, (.15, .7)), ("lime", (.61, .23, .74, .79), 73, (.4, 1))):
        q.append((nm, cut(t, bx, hu, sat=.5, close=3, err=.7, val=val)))
    o["crown"] = {k: v for k, v in q}
    o["crown"]["title"] = word(big("sarah-crowner/drop01"), (.07, .19, .92, .42), rgb("#8E2A2C"), rgb("#0A73A2"), minarea=.0015, err=.8)
    return o

def lenka():
    return {"lenka": {"sign": word(big("lenka-ilic/drop06"), (.085, .625, .635, .822), (60, 60, 60), (255,)*3, minarea=.0002)}}

def willow():
    o = {}  # Willow and Wu
    o["willow"] = parts(big("willow-and-wu/b100"), (.29, .15, .71, .8), W_, K)
    return o

def logos():
    o = {}  # logos that only exist as small bitmaps
    for nm, fp in (("chobani", "prototypes/chobani/img/logo.png"),):
        im = Image.open(os.path.join(HERE, fp)).convert("RGBA"); al = np.asarray(im)[..., 3].astype(np.float32)
        o[nm] = word(np.repeat(al[..., None], 3, 2), (0, 0, 1, 1), W_, K, minarea=.0002)
    return o

def run(f): return globals()[f]()
def main():
    from multiprocessing import Pool
    o = {}
    with Pool(4) as p:
        for d in p.map(run, ["wsj", "pratt", "lit", "crown", "lenka", "willow", "logos"], 1): o.update(d)
    for k, n in (("pratt", "let"), ("willow", "p")): o[k][n].sort(key=lambda q: (q["y"] + q["h"] / 2 > o[k]["h"] / 2, q["x"]))   # reading order
    f = os.path.join(HERE, "identity_shapes.json"); json.dump(o, open(f, "w"), separators=(",", ":")); print(os.path.getsize(f)//1024, "KB")

if __name__ == "__main__": main()
