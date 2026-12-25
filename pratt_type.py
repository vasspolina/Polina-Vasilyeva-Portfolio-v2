#!/usr/bin/env python3
"""Pratt Shows lettering, for prototypes/pratt only.

The 2018 site is set in Apercu Medium, which is not among the font files. This draws the letters the
prototype needs from the website stills (assets/pratt/web-*.webp) and, for letters the stills never show,
from the Metropolis ad, brought up to the stills' weight. Spacing and kerning are measured from the same
lines. It is a display subset for this page, not a copy of Apercu to release or reuse.

Run: python3 pratt_type.py  ->  prototypes/pratt/pratt-shows.woff2
"""
import os
import cv2
import numpy as np
from PIL import Image
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, "assets", "pratt")
CAP = 700                  # cap height in font units
PX = .5                    # canvas pixels per font unit
PAD, BASE, CW, CH = 100, 900, 600, 620   # canvas: left pad (units), baseline (units), size (px)
FLAT = set("ABDEFHIKLMNPRTXYZ")   # flat on top and on the baseline
FEET = set("fhiklmnrx1")          # flat on the baseline

HOME, MS, AD = "web-home-2400.webp", "web-msaud-2400.webp", "metropolis-ad-1800.webp"
# file, crop box, text, style
LINES = [(HOME, (20, y, 560, y + 42), t, "nav") for y, t in
         [(340, "ABOUT"), (393, "PRATT PORTFOLIOS")]]
LINES += [(MS, (20, 288, 560, 330), "HOME", "nav")]
LINES += [(HOME, (72, 495, 160, 540), "A–Z", "sort"), (HOME, (246, 495, 360, 540), "DATE", "sort")]
LINES += [(HOME, (20, y - 6, 560, y + 38), t, "row") for y, t in [
    (630, "#INFOSHOW"), (718, "ARCHITECTURE AND"), (763, "URBAN DESIGN"), (808, "MSAUD"), (938, "ARCHITECTURE MA"),
    (1067, "ARCHITECTURE MS"), (1196, "ARCHITECTURE MS"), (1326, "ARCHITECTURE"), (1371, "UNDERGRADUATE")]]
LINES += [(HOME, (20, y - 5, 560, y + 28), t, "sub") for y, t in [
    (861, "PRATT SHOWS: DESIGN"), (990, "PRATT SHOWS: DESIGN"), (1119, "PRATT SHOWS: DESIGN"),
    (1249, "BROOKLYN DESIGNS"), (1423, "PRATT SHOWS: DESIGN")]]
LINES += [(HOME, (565, y - 5, 780, y + 28), t, "date") for y, t in [
    (628, "5.11"), (716, "5.11-5.16"), (936, "5.11-5.16"), (1065, "5.11-5.16"), (1194, "5.11-5.13"), (1324, "5.11-5.16")]]
LINES += [(MS, (915, 1074, 2230, 1118), "ARCHITECTURE AND URBAN DESIGN MSAUD AT PRATT", "row"),
          (MS, (915, 1119, 1400, 1163), "SHOWS DESIGN", "row"), (MS, (915, 1164, 1400, 1216), "May 11–16", "when"),
          (MS, (923, 896, 1380, 944), "School of Architecture", "hl"),
          (MS, (923, 960, 1743, 1008), "Graduate Architecture and Urban Design", "hl"),
          (MS, (915, 1276, 1300, 1324), "ARC Building", "venue"), (MS, (915, 1383, 1059, 1424), "200 Will", "venue")]
LINES += [(AD, (900, y, 1760, y + 56), t, "ad") for y, t in [
    (84, "A curated exhibition of work by"), (137, "exceptional graduating students"), (190, "in the School of Design, School"),
    (243, "of Architecture, and School of Art"), (350, "Pratt Brooklyn Campus, ARC Building"), (403, "200 Willoughby Avenue"),
    (562, "Free and open to the public"), (934 - 53, "RSVP online at"), (934, "prattshowsdesign2017.eventbrite.com"),
    (1041, "Shuttles will be provided between"), (1094, "the Pratt Manhattan campus on"),
    (1147, "14th street and the Brooklyn Campus"), (1200, "on May 11th between 5:30-9:30 PM"),
    (1413, "of more than 20 events and exhibitions"), (1466, "of student work.")]]
LINES += [("drop03-3600.webp", (1200, 50, 2400, 215), "SPRING 2018", "spring"), (AD, (60, 1040, 880, 1230), "NEXT IN", "head")]
LINES += [(AD, (900, y, 1760, y + 48), t, "adb") for y, t in [
    (509, "MAY 12–17, 9 AM–9 PM"), (775, "CHAMPAGNE RECEPTION FOR ALUMNI"), (828, "AND INDUSTRY PROFESSIONALS")]]


def coverage(f, b, cache={}):
    a = cache.setdefault(f, np.asarray(Image.open(os.path.join(IMG, f)).convert("L")).astype(np.float32))
    a = a[b[1]:b[3], b[0]:b[2]]
    bg = np.median(a)
    fg = np.percentile(a, .5) if bg > 128 else np.percentile(a, 99.5)
    return np.clip((bg - a) / (bg - fg), 0, 1)


def boxes(c):
    n, lab, st, _ = cv2.connectedComponentsWithStats((c > .35).astype("uint8"), connectivity=8)
    b = sorted([st[i][0], st[i][0] + st[i][2], [i]] for i in range(1, n) if st[i][4] > 5)
    out = []
    for q in b:
        if out and min(q[1], out[-1][1]) - max(q[0], out[-1][0]) > .6 * min(q[1] - q[0], out[-1][1] - out[-1][0]):
            out[-1] = [min(q[0], out[-1][0]), max(q[1], out[-1][1]), out[-1][2] + q[2]]
        else:
            out.append(q)
    return lab, out


def cross(p, rev=False):
    """sub-pixel place where profile p first rises through half its height"""
    p = p[::-1] if rev else p
    i = int(np.argmax(p > .5)); a = p[i - 1] if i else 0
    e = i + .5 - (p[i] - .5) / max(p[i] - a, 1e-6)
    return len(p) - e if rev else e


def instances():
    raw = []
    for f, b, t, style in LINES:
        c = coverage(f, b); lab, bx = boxes(c); ch = t.replace(" ", "")
        if len(bx) != len(ch):
            raise SystemExit(f"{t!r}: {len(bx)} shapes for {len(ch)} characters")
        gl, tops, bots = [], [], []
        for (x0, x1, ids), g in zip(bx, ch):
            m = cv2.dilate(np.isin(lab, ids).astype("uint8"), np.ones((5, 5), "uint8"))
            other = (lab > 0) & ~np.isin(lab, ids)
            q = c * m * ~other
            rp, cp = np.sort(q, 1)[:, -3:].mean(1), np.sort(q, 0)[-3:].mean(0)
            if g in ".:": rp, cp = q.max(1), q.max(0)
            gl.append([g, q, cross(cp), cross(cp, True)])
            if g in FLAT: tops.append(cross(rp))
            if g in FLAT or g in FEET: bots.append(cross(rp, True))
        raw.append(dict(t=t, s=style, g=gl, top=np.median(tops) if tops else None, bot=np.median(bots) if bots else None))
    size = {}
    for s in {r["s"] for r in raw}:
        h = [r["bot"] - r["top"] for r in raw if r["s"] == s and r["top"] is not None]
        size[s] = np.median(h) if h else None
    size["date"] = size["sub"]; size["when"] = size["row"] = size["nav"] = np.median([size["nav"], size["row"]])
    for r in raw:
        r["k"] = CAP / size[r["s"]]
    print({s: round(float(v), 2) for s, v in size.items()})
    return raw


def canvas(q, x0, bot, k):
    s = k * PX
    # pixel centres: source (x+.5) -> canvas
    M = np.float32([[s, 0, (PAD - x0 * k) * PX + .5 * s - .5], [0, s, (BASE - bot * k) * PX + .5 * s - .5]])
    return cv2.warpAffine(q.astype(np.float32), M, (CW, CH), flags=cv2.INTER_CUBIC)


def sdf(c):
    b = (c > .5).astype("uint8")
    return (cv2.distanceTransform(b, cv2.DIST_L2, 5) - cv2.distanceTransform(1 - b, cv2.DIST_L2, 5)) / PX


def stem(c):
    """width in units through the middle of a straight letter"""
    y = int((BASE - 200) * PX)
    return float(np.mean(c[y - 20:y + 20].clip(0, 1).sum(1))) / PX


def contours(c):
    big = cv2.GaussianBlur(cv2.resize(c, None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC), (0, 0), 3)
    cs, hier = cv2.findContours((big > .5).astype("uint8"), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    out = []
    for i, p in enumerate(cs):
        if cv2.contourArea(p) < 400: continue
        p = p[:, 0].astype(float); n = len(p); w = 9
        ker = np.hanning(2 * w + 3)[1:-1]; ker /= ker.sum()
        sm = np.stack([np.convolve(np.r_[p[-w:, d], p[:, d], p[:w, d]], ker, "valid") for d in (0, 1)], 1)
        # leave corners where they are
        a, b = np.roll(p, 14, 0) - p, np.roll(p, -14, 0) - p
        cos = (a * b).sum(1) / (np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1) + 1e-9)
        mix = np.clip((cos + .9) / .4, 0, 1)[:, None]
        q = sm * (1 - mix) + p * mix
        hole = hier[0][i][3] >= 0
        q = np.stack([(q[:, 0] + .5) / 4 / PX - PAD, BASE - (q[:, 1] + .5) / 4 / PX], 1)
        q = crisp(q)
        xy = [tuple(v) for v in cv2.approxPolyDP(q.astype(np.float32)[:, None], .7, True)[:, 0].astype(float)]
        area = sum(xy[j - 1][0] * xy[j][1] - xy[j][0] * xy[j - 1][1] for j in range(len(xy)))
        if (area > 0) != hole: xy = xy[::-1]    # outer clockwise, inner counter-clockwise
        out.append([(round(x), round(y)) for x, y in xy])
    return out


def crisp(p):
    """the stills round every corner by half a pixel; run the straight edges either side back to where they meet"""
    n0 = len(p); d = np.r_[0, np.cumsum(np.linalg.norm(np.roll(p, -1, 0) - p, axis=1))]; L = d[-1]
    n = int(L / 2); t = np.arange(n) * L / n; c = np.r_[p, p[:1]]          # one point every 2 units
    q = np.stack([np.interp(t, d, c[:, i]) for i in (0, 1)], 1)
    near, far = 10, 21
    def line(i, sg):
        s = q[[(i + sg * k) % n for k in range(near, far)]]; m = s.mean(0); _, sv, v = np.linalg.svd(s - m)
        u = v[0] * np.sign(v[0] @ (s[-1] - s[0])); return m, u, sv[1] / np.sqrt(len(s))
    F = [(line(i, -1), line(i, 1)) for i in range(n)]
    turn = np.array([np.degrees(np.arccos(np.clip(-(a[1] @ b[1]), -1, 1))) if max(a[2], b[2]) < 1.3 else 0 for a, b in F])
    used = np.zeros(n, bool); fix = {}
    for i in np.argsort(-turn):
        if turn[i] < 38: break
        if used[[(i + k) % n for k in range(-near, near + 1)]].any(): continue
        (m, u, _), (o, v, _) = F[i]
        k = np.linalg.solve(np.stack([u, -v], 1), o - m); x = m + u * k[0]
        best = min(range(-6, 7), key=lambda j: np.linalg.norm(q[(i + j) % n] - x)); j = (i + best) % n
        if np.linalg.norm(q[j] - x) > 34: continue
        used[[(j + k) % n for k in range(-near, near + 1)]] = True; fix[j] = x
    keep = [fix.get(i, q[i]) for i in range(n) if i in fix or not used[i]]
    return np.array(keep) if len(keep) > 3 else p


def main():
    raw = instances()
    big, small, ad = {}, {}, {}
    ink, extra = {}, {}
    for r in raw:
        if r["s"] in ("spring", "head"):    # large settings, used only for the two characters seen nowhere else
            for g, q, x0, x1 in r["g"]:
                if g in "8X": extra[g] = (canvas(q, x0, r["bot"], r["k"]), (x1 - x0) * r["k"])
                if g in "1I": extra["stem" + r["s"]] = stem(canvas(q, x0, r["bot"], r["k"]))
            continue
        dst = ad if r["s"] == "ad" else big if r["s"] not in ("sub", "date", "adb") else small
        for g, q, x0, x1 in r["g"]:
            if r["s"] == "adb": continue
            dst.setdefault(g, []).append(canvas(q, x0, r["bot"], r["k"]))
            ink.setdefault((g, r["s"] == "ad"), []).append((x1 - x0) * r["k"])
    mean = {}
    for d in (small, big):
        for g, l in d.items(): mean[g] = np.mean(l, 0)
    reg = {g: np.mean(l, 0) for g, l in ad.items()}
    grow = np.mean([stem(mean[g]) - stem(reg[g]) for g in "lihI" if g in mean and g in reg and g in "li"])
    print("stem", round(stem(mean["l"])), "ad", round(stem(reg["l"])), "grow", round(grow, 1))
    print("from the stills:", "".join(sorted(mean)), " from the ad:", "".join(sorted(set(reg) - set(mean))))
    width = {g: np.median(ink[g, False]) for g in mean}
    more = {g: grow for g in set(reg) - set(mean)}
    for g, k, ref in (("8", "stemspring", "1"), ("X", "stemhead", "I")):
        reg[g], ink[g, True] = extra[g][0], [extra[g][1]]; more[g] = stem(mean[ref]) - extra[k]
    print("8 and X change weight by", round(more["8"]), round(more["X"]))
    for g, grow in more.items():
        d = sdf(reg[g]) + grow / 2
        c = 1 / (1 + np.exp(-d.clip(-60, 60) / 1.0)).astype(np.float32)
        ys = np.where((c > .5).any(1))[0]; y0 = np.where((reg[g] > .5).any(1))[0]
        s = (y0[-1] - y0[0] + 1) / (ys[-1] - ys[0] + 1)
        if g in ".,:-–": s = 1
        M = np.float32([[1, 0, grow / 2 * PX], [0, s, y0[-1] - s * ys[-1]]])
        mean[g] = cv2.warpAffine(c, M, (CW, CH)); width[g] = np.median(ink[g, True]) + grow

    # spacing: gap = rsb(a) + lsb(b) + tracking(style) [+ space + tracking]
    names = sorted(mean); ix = {g: i for i, g in enumerate(names)}; n = len(names)
    st = ["row", "nav", "sort", "sub", "date", "when", "hl", "venue", "ad"]
    A, y, W, obs = [], [], [], []
    for r in raw:
        if r["s"] in ("adb", "spring", "head"): continue
        k = 0; prev = None; sp = 0
        for ch in r["t"]:
            if ch == " ": sp += 1; continue
            g = r["g"][k]; k += 1
            if prev:
                v = np.zeros(2 * n + len(st) + 1); v[ix[prev[0]]] += 1; v[n + ix[ch]] += 1
                v[2 * n + st.index(r["s"])] = 1 + sp; v[-1] = sp
                gap = (g[2] - prev[3]) * r["k"] 
                A.append(v); y.append(gap); W.append(.3 if r["s"] == "ad" else 1); obs.append((prev[0], ch, r["s"], sp))
            prev = (ch, None, None, g[3]); sp = 0
    A, y, W = np.array(A), np.array(y), np.array(W)
    # gentle priors: round and diagonal sides sit closer; venue text carries no tracking
    pr = lambda g: 12 if g in "AVWXYTvwxykZz" else 45 if g in "OCGQScdeoqSas" else 75 if g not in ".,:-–" else 55
    R = np.zeros((2 * n + 1, A.shape[1])); ry = np.zeros(2 * n + 1)
    for g in names:
        R[ix[g], ix[g]] = R[n + ix[g], n + ix[g]] = .25; ry[ix[g]] = ry[n + ix[g]] = .25 * pr(g)
    R[-1, 2 * n + st.index("venue")] = 50
    w = W.copy()
    for _ in range(25):                 # robust: true kerns should not bend the sidebearings
        M = np.vstack([A * w[:, None], R]); sol = np.linalg.lstsq(M, np.r_[y * w, ry], rcond=None)[0]
        res = y - A @ sol; w = W / np.sqrt(1 + (res / 12) ** 2)
    rsb, lsb = sol[:n], sol[n:2 * n]; track = dict(zip(st, sol[2 * n:-1])); space = sol[-1]
    print("tracking, em:", {s: round(v / 1000, 3) for s, v in track.items()}, "space", round(space))
    kern = {}
    for (a, b, s, sp), e in zip(obs, res):
        if not sp and s != "ad": kern.setdefault((a, b), []).append(e)
    for (a, b, s, sp), e in zip(obs, res):
        if not sp and s == "ad" and (a, b) not in kern: kern[a, b] = [e]
    kern = {p: round(float(np.median(e))) for p, e in kern.items() if abs(np.median(e)) >= 5}
    # dates the stills never show: every figure keeps the hyphen distance measured in "5.11-5.16"
    even = rsb[ix["-"]] + lsb[ix["5"]] + kern.get(("-", "5"), 0)
    for g in "0123456789":
        l, r = (lsb[ix[g]], rsb[ix[g]])
        kern.setdefault((g, "-"), round(float(even - r - lsb[ix["-"]]))); kern.setdefault(("-", g), round(float(even - rsb[ix["-"]] - l)))
    print("rms gap error, units:", round(float(np.sqrt(np.mean([(e - kern.get((a, b), 0)) ** 2 for (a, b, s, sp), e in zip(obs, res) if s != "ad" and not sp]))), 1))

    shapes = {g: contours(mean[g]) for g in names}
    S = stem(mean["l"]); H = S * .92
    def add(g, cs, l, r, wd): shapes[g] = cs; ix[g] = None; side[g] = (l, r); width[g] = wd
    side = {g: (lsb[ix[g]], rsb[ix[g]]) for g in names}
    xh = max(y_ for c in shapes["x"] for _, y_ in c)
    # three letters no still or ad shows: z follows Z, J follows U
    zw = 385
    add("z", [[(0, 0), (0, round(H * .85)), (round(zw - S * 1.45), round(xh - H)), (12, round(xh - H)), (12, round(xh)), (zw - 4, round(xh)),
               (zw - 4, round(xh - H * .85)), (round(S * 1.4), round(H)), (zw, round(H)), (zw, 0)]], 38, 38, zw)
    ro, cx, jw = 172, 150, 322
    def arc(r_, a0, a1): return [(round(cx + r_ * np.cos(t)), round(ro - 10 + r_ * np.sin(t))) for t in np.linspace(a0, a1, 22)]
    J = [(round(cx + ro), 700)] + arc(ro, 0, -np.pi * .86) + arc(ro - S, -np.pi * .86, 0) + [(round(cx + ro - S), 700)]
    mnx = min(x for x, _ in J); add("J", [[(x - mnx, y_) for x, y_ in J]], 20, side["U"][1], cx + ro - mnx)
    for g, base in (("é", "e"), ("á", "a")):
        w0 = width[base]; m = w0 / 2
        acc = [(round(m - 34), round(xh + 62)), (round(m + 26), round(xh + 205)), (round(m + 116), round(xh + 205)), (round(m + 32), round(xh + 62))]
        add(g, shapes[base] + [acc], *side[base], w0)
    side["‑"] = side.get("-")

    order = [".notdef", "space"]; cmap = {32: "space", 160: "space"}; gl = {}; hm = {}
    e = TTGlyphPen(None); gl[".notdef"] = gl["space"] = e.glyph(); hm[".notdef"] = (500, 0); hm["space"] = (round(space), 0)
    nm = lambda g: f"uni{ord(g):04X}"
    for g in sorted(shapes):
        l, r = side[g]; pen = TTGlyphPen(None); x0 = min(x for c in shapes[g] for x, _ in c)
        for c in shapes[g]:
            pen.moveTo((round(c[0][0] - x0 + l), c[0][1])); [pen.lineTo((round(x - x0 + l), y_)) for x, y_ in c[1:]]; pen.closePath()
        order.append(nm(g)); cmap[ord(g)] = nm(g); gl[nm(g)] = pen.glyph(); hm[nm(g)] = (round(l + width[g] + r), round(l))
    fb = FontBuilder(1000, isTTF=True); fb.setupGlyphOrder(order); fb.setupCharacterMap(cmap); fb.setupGlyf(gl); fb.setupHorizontalMetrics(hm)
    fb.setupHorizontalHeader(ascent=950, descent=-250); fb.setupOS2(sTypoAscender=950, sTypoDescender=-250, usWinAscent=1000, usWinDescent=300, sCapHeight=700, usWeightClass=500)
    fb.setupNameTable({"familyName": "Pratt Shows", "styleName": "Regular", "description": "Lettering drawn from the Pratt Shows 2018 artwork, for the portfolio prototype only."}); fb.setupPost()
    fea = "languagesystem DFLT dflt; languagesystem latn dflt; feature kern {\n" + "".join(f"pos {nm(a)} {nm(b)} {v};\n" for (a, b), v in sorted(kern.items())) + "} kern;"
    addOpenTypeFeaturesFromString(fb.font, fea)
    fb.font.flavor = "woff2"; out = os.path.join(HERE, "prototypes", "pratt", "pratt-shows.woff2"); fb.font.save(out)
    print(len(shapes), "characters,", len(kern), "kerns,", os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
