"""The typeface of Choreographed Creation of a Font, digitized from the wall.

Every letter is written the way Ouliana wrote it: one or more brush strokes, each a centre line with the width of the
brush along it, in the units of research_lettering.json (the lettering traced from the poster, 1500 x 470). The lines are
snapped to the middle of the traced ink, smoothed, and swept into outlines.

    python3 research_font.py     writes research_font.json (strokes and outlines for the page), fonts/Choreographed-Regular
                                 .woff2 and .otf, and with CHECK=folder an overlay on the wall lettering
Needs numpy, opencv, pymupdf, fonttools and skia-pathops (union of the strokes).
"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
# x, y, width; strokes in writing order; ! keeps a line as written, where two strokes run into one pool of ink. base: the line the letter stands on.
S = {
"O": dict(base=262, strokes=[
 "85,100,10 60,110,11 40,133,12 29,170,12 34,200,12 47,230,13 65,248,13 100,258,14 135,250,13 157,228,13 171,195,9 176,165,6 177,140,8 170,125,10 150,112,11 115,103,11 85,100,10",
 "104,106,9 92,114,10 87,128,8 83,150,8 90,168,8 105,173,5 130,171,5 148,160,6 149,150,6 138,143,6 115,140,7 90,147,7 70,156,7 62,170,5 64,183,5",
 "54,191,6 75,182,6 100,175,8 130,177,6 146,182,7",
 "148,116,9 158,135,7 157,160,6 148,182,8 135,200,8 115,215,6 90,224,5 65,227,5 52,223,7",
 "66,198,2.5 70,210,4 80,214,4.5 100,207,7 118,202,7 138,188,8"]),
"P": dict(base=262, strokes=[
 "203,97,6 198,84,8 187,85,9 181,92,8 189,104,8 203,113,8 212,126,9 222,145,7",
 "207,93,10 213,115,10 225,133,9 236,150,9 241,170,9 239,190,11 233,215,11 230,240,11 221,255,9 215,270,9 225,280,9 235,270,9 234,257,8 230,243,8",
 "243,181,10 222,171,9 205,172,9 204,184,9 222,182,8 239,189,8",
 "208,97,9 235,92,10 265,91,10 300,95,11 330,108,13 352,128,12 364,152,9 360,170,9 345,185,10 315,193,10 280,194,10 250,194,12 239,190,11"]),
"E": dict(base=259, strokes=[
 "388,84,8 370,71,8 353,61,8 353,72,8 362,90,7 374,103,8 389,113,9 386,123,7 368,127,6",
 "389,86,7 393,105,7 396,125,9 397,138,8 396,152,7",
 "359,114,6 372,99,8 388,87,8 410,79,9 435,79,10 470,87,11 490,101,10 494,115,10 493,128,9 480,140,10 450,151,9 420,156,10 395,156,10 378,148,12 364,145,12",
 "383,154,13 382,166,14 372,182,14 363,205,14 367,225,13 380,243,13 400,257,11 430,258,10 452,250,13 470,236,13 481,220,11 485,205,12"]),
"N": dict(base=253, strokes=[
 "543,86,9 528,90,12 513,92,12 499,80,11 495,66,11 508,56,8 523,62,8 532,75,8 536,92,8 538,110,7 538,130,8 541,150,8 548,175,9 554,197,10 561,215,8 565,230,8 561,245,7",
 "519,251,18 528,250,16 536,243,12 545,222,11 552,200,11 556,175,9 555,140,9 553,110,9 546,88,10 548,75,10 558,65,12 575,75,12 595,95,13 620,125,12 640,148,10 655,172,9 664,193,8 668,212,8 672,228,8 681,241,10 694,247,11 706,247,12",
 "655,33,11 642,45,10 625,53,9 612,65,10 612,76,10 622,86,8 638,88,7 650,84,7 668,77,8 681,63,7 680,50,7 669,43,6 660,47,7 648,60,8 645,75,7 647,90,7 656,102,8 672,122,9 685,140,8 683,158,8 673,175,6 671,190,8 665,204,10 654,212,14 650,223,15 658,238,13 672,244,11"]),
"S": dict(base=250, strokes=[
 "836,106,9 820,104,13 811,117,16 821,129,14 838,126,14 851,110,16 845,95,15 825,86,11 805,82,10 787,88,8 770,95,9 750,105,9 735,115,8 730,128,8 738,145,8 755,155,9 780,157,8 808,156,9 822,168,20 845,174,14 868,181,15 875,191,15 862,206,14 835,212,15 810,205,14 790,196,14 765,191,16 745,195,14 733,201,11",
 "736,200,11 741,210,15 750,220,14 760,231,11 763,241,6"]),
"T": dict(base=254, strokes=[
 "!806,25,7 785,23,9 768,29,10 764,41,11 777,48,11 800,40,16 820,33,21 838,38,19 853,49,18 868,64,18 884,80,20 900,95,20 916,93,12 926,80,12 919,67,9 905,67,9 895,73,8 890,84,10",
 "905,98,14 918,92,10 935,84,9 955,74,10 980,71,9 992,80,10 985,92,10 965,99,11 935,95,10 912,96,10",
 "897,92,16 901,115,14 902,140,12 908,160,14 914,175,15 908,205,20 906,232,19 905,247,16"]),
"U": dict(base=258, strokes=[
 "912,121,10 932,124,12 941,133,11 931,150,9 931,170,9 941,195,11 953,222,13 963,246,12 985,257,13 1010,253,14 1035,235,14 1049,210,15 1050,190,14 1042,170,13 1027,148,12 1012,132,12 999,125,15 988,126,9",
 "988,126,10 1000,116,17 1013,109,20"]),
"D": dict(base=240, strokes=[
 "1041,52,16 1047,65,17 1060,78,14 1064,95,11 1062,125,9 1060,150,10 1060,175,10 1065,200,12 1066,220,14 1065,234,15",
 "1064,235,14 1080,230,13 1105,228,13 1130,217,13 1152,190,13 1167,160,12 1168,135,12 1155,105,12 1135,83,12 1115,73,13 1095,73,12 1070,80,12 1050,83,15 1034,90,17"]),
"I": dict(base=274, strokes=[
 "1143,40,7 1160,33,10 1185,34,11 1200,45,11 1203,62,11 1196,78,11 1182,87,11 1165,84,11 1150,75,9 1146,62,9 1151,48,10 1165,38,12 1176,50,16 1171,68,13 1177,86,12 1192,100,12 1202,120,13 1193,145,11 1192,165,11 1187,190,13 1189,210,14 1200,232,15 1212,250,12 1211,265,13 1200,272,13 1187,269,10",
 "1199,229,14 1188,241,11"]),
"O.end": dict(base=250, strokes=[
 "1290,71,9 1262,66,8 1245,72,9 1225,92,8 1211,117,8 1203,145,9 1201,170,11 1209,195,12 1225,213,14 1245,232,14 1265,242,15 1285,238,13 1308,225,11 1325,195,10 1332,165,9 1330,135,9 1320,103,10 1300,79,10 1280,67,9",
 "1289,138,13 1268,147,18 1245,151,14 1225,160,14 1211,174,14 1219,195,10 1230,208,8 1245,211,6 1262,211,6 1285,200,6 1303,183,6 1309,160,5 1308,142,4 1300,125,9 1285,108,11 1275,95,9 1255,92,7 1238,98,8 1225,113,8 1219,132,7 1207,155,7"]),
"S.end": dict(base=244, strokes=[
 "1456,68,7 1470,69,8 1481,58,9 1474,44,9 1456,39,9 1442,44,16 1444,62,24 1437,85,16",
 "1436,76,22 1422,57,24 1405,46,14 1380,32,11 1345,26,10 1312,32,10 1292,50,9 1283,66,8 1278,85,9 1287,108,11 1305,127,9 1325,134,10 1347,137,22 1365,136,18 1380,134,9 1400,150,8 1422,165,9 1430,178,10 1422,190,11 1400,190,14 1375,184,11 1355,182,12 1337,190,9 1342,205,13 1358,213,15 1378,219,13 1386,230,12 1374,240,11 1357,236,11 1346,221,13 1335,201,12"]),
"2": dict(base=386, k=5.3, strokes=[
 "326,298,10 335,302,11 343,296,12 358,280,13 378,267,12 400,261,13 440,259,13 465,265,13 483,280,12 487,293,12 475,302,13 450,309,13 430,316,12 415,330,12 395,352,12 378,368,12 360,370,18",
 "360,368,18 378,379,15 400,375,10 420,384,16 445,379,13 475,368,12 492,363,13 505,366,10"]),
"0": dict(base=357, k=5.9, strokes=[
 "588,268,7 602,279,14 615,298,12 612,318,11 601,334,11 585,349,9 565,353,7 540,354,7 522,350,8 510,335,8 510,315,7 518,290,8 532,267,9 548,255,11 580,252,11 610,257,11 635,270,12 648,290,12 645,312,11 630,327,11 610,331,10"]),
"1": dict(base=398, k=5.3, strokes=[
 "!656,312,5 664,319,11 678,304,13 686,285,13 696,270,13 706,266,12 706,277,10 696,298,10 692,330,9 696,355,10 699,375,9 694,387,12 694,398,5"]),
"6": dict(base=390, k=5.0, strokes=[
 "846,256,7 835,267,13 818,265,26 802,252,13 785,250,9 765,251,9 745,261,9 725,275,9 710,292,10 703,315,11 707,340,12 720,362,12 742,378,12 770,383,13 795,380,14 808,365,13 808,345,9 803,320,10 795,300,10 778,285,11 760,278,9 740,281,9 725,290,7 718,308,7 722,330,7 735,345,7 752,355,11 770,366,8 790,363,8 806,354,8",
 "742,283,8 735,300,7 736,325,7 745,345,7 760,350,7 775,343,10 780,325,8 773,307,7 758,291,8 745,283,7",
 "795,384,6 820,388,5 846,381,3"]),
}
ORDER = ["O", "P", "E", "N", "S", "T", "U", "D", "I", "O.end", "S.end", "2", "0", "1", "6"]
UNIT, WIDTH = 4.0, 4.0   # font units per wall unit: letters are 700 high

def parse(s): return np.array([[float(v) for v in p.split(",")] for p in s.lstrip("!").split()])

def spline(P, step=1.0):
    """Centripetal Catmull-Rom through the points, resampled evenly."""
    closed = np.allclose(P[0, :2], P[-1, :2])
    Q = np.vstack([P[-2] if closed else 2 * P[0] - P[1], P, P[1] if closed else 2 * P[-1] - P[-2]]); out = []
    for i in range(1, len(Q) - 2):
        p = Q[i - 1:i + 3]; t = np.concatenate([[0], np.cumsum(np.sqrt(np.linalg.norm(np.diff(p[:, :2], axis=0), axis=1)) + 1e-6)])
        u = np.linspace(t[1], t[2], 24, endpoint=False)[:, None]
        L = lambda a, b, ta, tb: ((tb - u) * a + (u - ta) * b) / (tb - ta)
        A = [L(p[j], p[j + 1], t[j], t[j + 1]) for j in range(3)]
        B = [L(A[j], A[j + 1], t[j], t[j + 2]) for j in range(2)]
        out.append(L(B[0], B[1], t[1], t[2]))
    return resample(np.vstack(out + [P[-1:]]), step), closed

def resample(C, step):
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C[:, :2], axis=0), axis=1))]); n = max(4, int(s[-1] / step))
    return np.stack([np.interp(np.linspace(0, s[-1], n), s, C[:, k]) for k in range(3)], 1)

def smooth(a, sig, closed):
    n = int(3 * sig); g = np.exp(-.5 * (np.arange(-n, n + 1) / sig) ** 2); g /= g.sum()
    if closed: b = np.vstack([a[-n - 1:-1], a, a[1:n + 1]])
    else: b = np.vstack([2 * a[0] - a[n:0:-1], a, 2 * a[-1] - a[-2:-n - 2:-1]]) if len(a) > n + 1 else None
    if b is None: return a
    return np.stack([np.convolve(b[:, k], g, "valid") for k in range(a.shape[1])], 1)

def normals(C):
    t = np.gradient(C[:, :2], axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9
    return np.stack([-t[:, 1], t[:, 0]], 1)

def snap(C, closed, ink, K):
    """Move each point to the middle of the ink it lies on, where the ink there is one stroke wide."""
    N = normals(C); d = np.zeros((len(C), 2)); ok = np.zeros(len(C))
    for i, (c, n) in enumerate(zip(C, N)):
        def run(s):
            r = 0
            while r < c[2] * 1.3:
                x, y = ((c[:2] + s * n * r) * K).astype(int)
                if not ink[min(max(y, 0), ink.shape[0] - 1), min(max(x, 0), ink.shape[1] - 1)]: return r
                r += .2
            return r
        a, b = run(1), run(-1); w = a + b
        if .6 * c[2] < w < 1.35 * c[2]: d[i] = [(a - b) / 2, w - c[2]]; ok[i] = 1
    g = lambda v: smooth(v[:, None], 5, closed)[:, 0]
    W = g(ok) + .15; off, dw = g(d[:, 0] * ok) / W, g(d[:, 1] * ok) / W
    C = C.copy(); C[:, :2] += N * np.clip(off, -4, 4)[:, None]; C[:, 2] += np.clip(dw, -4, 4)
    return C

def fit(P, tol):
    """Cubic segments through a dense run of points: even pieces, tangents read from the run itself, halved until they fit."""
    n = len(P); T = np.zeros_like(P); loop = np.allclose(P[0], P[-1]); m = 4 if n > 30 else 1
    for i in range(n):
        v = (P[(i + m) % (n - 1)] - P[(i - m) % (n - 1)]) if loop else P[min(i + m, n - 1)] - P[max(i - m, 0)]
        T[i] = v / (np.linalg.norm(v) + 1e-9)
    def go(i, j, depth):
        p = P[i:j + 1]; t1, t2 = T[i], -T[j]; s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); L = s[-1]
        line = [p[0], p[0] + t1 * L / 3, p[-1] + t2 * L / 3, p[-1]]
        if len(p) < 5 or L < 1e-6: return [line]
        u = s / L; best, err = line, 1e9
        for _ in range(6):
            b1, b2 = 3 * (1 - u) ** 2 * u, 3 * (1 - u) * u ** 2
            A = np.stack([b1[:, None] * t1, b2[:, None] * t2], 2); r = p - ((1 - u) ** 3 + b1)[:, None] * p[0] - (b2 + u ** 3)[:, None] * p[-1]
            a = np.linalg.lstsq(np.einsum("nki,nkj->ij", A, A), np.einsum("nki,nk->i", A, r), rcond=None)[0]
            if min(a) < L * .12 or max(a) > L * .9: a = np.array([L / 3, L / 3])
            b = np.array([p[0], p[0] + t1 * a[0], p[-1] + t2 * a[1], p[-1]]); w = u[:, None]
            q = (1 - w) ** 3 * b[0] + 3 * (1 - w) ** 2 * w * b[1] + 3 * (1 - w) * w ** 2 * b[2] + w ** 3 * b[3]; e = np.linalg.norm(q - p, axis=1).max()
            if e < err: best, err = list(b), e
            d = 3 * (1 - w) ** 2 * (b[1] - b[0]) + 6 * (1 - w) * w * (b[2] - b[1]) + 3 * w ** 2 * (b[3] - b[2])
            u = np.clip(u - ((q - p) * d).sum(1) / ((d * d).sum(1) + 1e-9), 0, 1); u[0], u[-1] = 0, 1
        if err < tol or depth > 7: return [best]
        k = (i + j) // 2; return go(i, k, depth + 1) + go(k, j, depth + 1)
    return go(0, n - 1, 0)

def outline(C, closed, tol):
    """One stroke as contours of cubic segments."""
    N = normals(C); r = C[:, 2:] / 2; L, R = C[:, :2] + N * r, C[:, :2] - N * r
    if closed:
        L[-1], R[-1] = L[0], R[0]; return [fit(L, tol), fit(R[::-1], tol)]
    def cap(i, s):
        a0 = np.arctan2(*(s * N[i])[::-1]); a = a0 - np.linspace(0, np.pi, 24)
        return C[i, :2] + r[i] * np.stack([np.cos(a), np.sin(a)], 1)
    return [fit(L, tol) + fit(cap(-1, 1), tol) + fit(R[::-1], tol) + fit(cap(0, -1), tol)]

def union(contours):
    import pathops
    p = pathops.Path()
    for c in contours:
        p.moveTo(*c[0][0])
        for s in c: p.cubicTo(*s[1], *s[2], *s[3])
        p.close()
    p.simplify(fix_winding=True, keep_starting_points=False, clockwise=False); return p

def d_of(p, k=1, dx=0, dy=0, flip=1):
    out = []; f = lambda q: f"{round(q[0] * k + dx, 1):g} {round(flip * q[1] * k + dy, 1):g}"
    for v, a in p.segments:
        out.append({"moveTo": "M", "lineTo": "L", "curveTo": "C", "qCurveTo": "Q", "closePath": "Z", "endPath": ""}[v] + " ".join(map(f, a)) if v != "qCurveTo" else
                   "".join("Q" + f(a[i]) + " " + f(a[i + 1] if i == len(a) - 2 else tuple((np.array(a[i]) + a[i + 1]) / 2)) for i in range(len(a) - 1)))
    return "".join(out)

def build():
    import fitz
    d = json.load(open(os.path.join(HERE, "research_lettering.json")))["d"]; K = 4
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="6000" height="1880" viewBox="0 0 1500 470"><rect width="1500" height="470" fill="#fff"/><path fill-rule="evenodd" d="{d}"/></svg>'
    px = fitz.open(stream=svg.encode(), filetype="svg")[0].get_pixmap(); ink = np.frombuffer(px.samples, "uint8").reshape(px.height, px.width, -1)[..., 0] < 128
    G = {}
    for n in ORDER:
        g = S[n]; k = g.get("k", UNIT); lines = []
        for s in g["strokes"]:
            C, cl = spline(parse(s))
            for _ in range(2): C = resample(smooth(C if s[0] == "!" else snap(C, cl, ink, K), 3.4, cl), 1)
            if cl: C[-1] = C[0]
            lines.append((C, cl))
        G[n] = dict(k=k, base=g["base"], lines=lines)
    return G, ink

# the small words of the poster, each letter where it was on the 2016 sheet: letter, x, baseline
SMALL = ("Y 77 335|a 84 362|l 74 418|e 69 491|S 209 329|c 217 358|h 214 388|o 213 423|o 217 468|l 210 513|o 307 356|f 308 390|a 349 427|r 354 472|t 348 508|"
         "A 544 391|p 555 419|r 548 453|i 544 489|l 544 523|2 771 438|n 775 466|d 771 511|- 840 478|3 891 361|r 892 390|d 891 425|1 1200 460|2 1197 495|t 1273 307|o 1275 360|6 1435 330|p 1427 409|m 1427 447")

def small(size=32):
    from fontTools.ttLib import TTFont
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen
    f = TTFont(os.path.join(HERE, "fonts", "PPTelegraf-Regular.woff2")); gs, cm, k = f.getGlyphSet(), f.getBestCmap(), size / f["head"].unitsPerEm; p = SVGPathPen(gs, lambda v: f"{v:.1f}")
    for q in SMALL.split("|"):
        c, x, y = q.split(); g = cm[ord("\u2013" if c == "-" else c)]; gs[g].draw(TransformPen(p, (k, 0, 0, -k, float(x) - gs[g].width * k / 2, float(y))))
    return p.getCommands()

def poster(page):
    """The Open Studios poster, written in the digitized letters."""
    open(os.path.join(HERE, "assets/research/poster.svg"), "w").write(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="21 17 1466 507" width="1466" height="507"><path fill="#fff" d="{"".join(g["wall"] for g in page.values())}{small()}"/></svg>')

def main():
    import pathops
    from fontTools.fontBuilder import FontBuilder
    from fontTools.pens.t2CharStringPen import T2CharStringPen
    G, ink = build(); glyphs, page, wall = {}, {}, []
    for n, g in G.items():
        k, b = g["k"], g["base"]; fl = []
        x0 = min((C[:, 0] - C[:, 2] / 2 * WIDTH / k).min() for C, _ in g["lines"])
        for C, cl in g["lines"]:
            wall += outline(C, cl, .25)
            fl.append((np.stack([(C[:, 0] - x0) * k, (b - C[:, 1]) * k, C[:, 2] * WIDTH], 1), cl))
        ct = [c for C, cl in fl for c in outline(C[::1], cl, 1.0)]; body = union(ct)
        adv = round(max((C[:, 0] + C[:, 2] / 2).max() for C, _ in fl))
        glyphs[n] = (body, adv)
        page[n] = dict(w=adv, d=d_of(body, flip=-1),
                       wall=d_of(union([c for C, cl in g["lines"] for c in outline(C, cl, .25)])),
                       s=[dict(d="M" + " ".join(f"{x:.0f} {-y:.0f}" for x, y, _ in resample(C, 14)), w=round(float(C[:, 2].max()) + 10), a=[round(float(C[0, 0])), -round(float(C[0, 1]))],
                               z=[round(float(C[-1, 0])), -round(float(C[-1, 1]))], o=d_of(union(outline(C, cl, 1.0)), flip=-1)) for C, cl in fl])
    json.dump(page, open(os.path.join(HERE, "research_font.json"), "w"), separators=(",", ":"))

    # upper and lower case are the same letters
    nm = lambda n: {"0": "zero", "1": "one", "2": "two", "6": "six"}.get(n, n); SB = 14
    order, cmap, cs, mt = [".notdef", "space"], {32: "space"}, {}, {}
    def add(name, p, w):
        pen = T2CharStringPen(w, None); q = pathops.Path(); tr = q.getPen()
        from fontTools.pens.transformPen import TransformPen
        p.draw(TransformPen(tr, (1, 0, 0, 1, SB, 0)))
        for v, a in q.segments:                                   # quadratics from the union as cubics
            if v == "qCurveTo":
                from fontTools.pens.basePen import decomposeQuadraticSegment
                for c, e in decomposeQuadraticSegment(a):
                    l = last; pen.curveTo((l[0] + 2 / 3 * (c[0] - l[0]), l[1] + 2 / 3 * (c[1] - l[1])), (e[0] + 2 / 3 * (c[0] - e[0]), e[1] + 2 / 3 * (c[1] - e[1])), e); last = e
            else:
                getattr(pen, v)(*a)
                if a: last = a[-1]
        cs[name] = pen.getCharString(); mt[name] = (w, 0)
    for n in (".notdef", "space"): cs[n] = T2CharStringPen(260, None).getCharString(); mt[n] = (260, 0)
    for n in ORDER:
        body, w = glyphs[n]; a = nm(n); w += 2 * SB
        add(a, body, w); order.append(a)
        if "." not in n:
            cmap[ord(n)] = a
            if n.isalpha(): cmap[ord(n.lower())] = a
    fb = FontBuilder(1000, isTTF=False); fb.setupGlyphOrder(order); fb.setupCharacterMap(cmap)
    fb.setupCFF("Choreographed-Regular", {"FullName": "Choreographed Regular", "FamilyName": "Choreographed", "Weight": "Regular"}, cs, {})
    fb.setupHorizontalMetrics(mt); fb.setupHorizontalHeader(ascent=980, descent=-320)
    fb.setupNameTable(dict(familyName="Choreographed", styleName="Regular", fullName="Choreographed Regular", psName="Choreographed-Regular", version="Version 1.000",
                           designer="Polina Vasilyeva, written by Ouliana Ermolova", copyright="2016 Polina Vasilyeva"))
    fb.setupOS2(sTypoAscender=980, sTypoDescender=-320, usWinAscent=1000, usWinDescent=320, sCapHeight=700, sxHeight=700, usWeightClass=400); fb.setupPost()
    fb.addOpenTypeFeatures("""
feature calt { sub I O' by O.end; } calt;
feature calt { sub O.end S' by S.end; } calt;
feature kern { pos S T -260; } kern;
feature ss01 { sub O by O.end; sub S by S.end; } ss01;
""")
    out = os.path.join(HERE, "fonts", "Choreographed-Regular"); fb.save(out + ".otf"); fb.font.flavor = "woff2"; fb.save(out + ".woff2")

    poster(page)
    if os.environ.get("CHECK"):
        import fitz, cv2
        w = union(wall); sv = f'<svg xmlns="http://www.w3.org/2000/svg" width="6000" height="1880" viewBox="0 0 1500 470"><rect width="1500" height="470" fill="#fff"/><path d="{d_of(w)}"/></svg>'
        sv = sv.replace("NaN", "0"); px = fitz.open(stream=sv.encode(), filetype="svg")[0].get_pixmap(); m = np.frombuffer(px.samples, "uint8").reshape(px.height, px.width, -1)[..., 0] < 128
        im = np.full(ink.shape + (3,), 255, "uint8"); im[ink & m] = (60, 60, 60); im[ink & ~m] = (60, 60, 255); im[m & ~ink] = (255, 160, 0)
        cv2.imwrite(os.path.join(os.environ["CHECK"], "overlay.png"), cv2.resize(im, (2600, 815), interpolation=cv2.INTER_AREA))
        t = cv2.morphologyEx(ink.astype("uint8"), cv2.MORPH_OPEN, np.ones((13, 13))) > 0
        print("ink covered", round((t & m).sum() / t.sum(), 3), "| drawn on ink", round((m & ink).sum() / m.sum(), 3))

if __name__ == "__main__": main()
