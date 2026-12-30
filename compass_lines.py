"""The Compass ads where they ran, line drawings in place of the photographs: the full page in an open newspaper, the tall banner on an iPad.

The newspaper is after assets/compass/guide/newspapers-2000.webp.

Parallel projection from the front and the right, so the stack of sheets shows along the bottom and the right edge. The page has the
proportions of the ad (1500 x 2100); the columns, pictures and rules of the left page are placed after the photograph. The curve of the
paper at the fold and the thickness of the stack are estimates. The ad is the vector of the 2018 guide, bent with the paper;
only it is white, everything else is lines on the black page. The masthead has no exact vector, so its place stays empty.

The iPad is the 13 inch iPad Pro of 2024 in place of the older one in the photograph (banners-2000.webp), with Apple's sizes: 281.6 x 215.5 x 5.1 mm,
the screen 2752 x 2064 pixels at 264 to an inch. It stands upright, seen from a little above and the right, so its top and right edges show.
The radii, the buttons and the holes in the upper edge are estimates. The news site is placed
after the photograph and goes on below where that was cut off.

    python3 compass_lines.py      writes assets/compass/guide/axo-newspaper.svg, axo-ipad.svg and their sizes to axo.json
"""
import json, math, os, re
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "assets/compass/guide")
J = json.load(open(os.path.join(HERE, "compass_outlines.json"))); AD, PC = J["ads"]["print"], J["pieces"]
W, H, K = AD["w"], AD["h"], .37
AZ, EL = math.radians(24), math.radians(52)
LINE, FINE, INK, PAPER = .9, .55, "#1f1e1d", "#fff"
SHEETS, THICK, OUT = 8, 11, 7                       # sheets on each side, the step down from one to the next, how far each sticks out

def rise(d, i=0):  # height of sheet i at d from the fold: down into the fold, a crown beside it, then flat
    return (SHEETS - i) * THICK * (1 - math.exp(-d / 110)) + 95 * (1 - math.exp(-d / 85)) * math.exp(-d / 430)
def view(x, y, z, K=K):
    s, c = math.sin(AZ), math.cos(AZ)
    return (x * c - z * s) * K, ((x * s + z * c) * math.sin(EL) - y * math.cos(EL)) * K
right = lambda u, v: view(u, rise(u), v)
left = lambda u, v: view(u - W, rise(W - u), v)

def flat(d):
    """Path data as rings of points, close enough together to bend with the paper."""
    t = re.findall(r"[MLHVQCZ]|-?\d*\.?\d+(?:e-?\d+)?", d); i, op, p, ring, out = 0, "", (0, 0), [], []
    def take(n):
        nonlocal i; v = [float(q) for q in t[i:i + n]]; i += n; return v
    while i < len(t):
        if t[i].isalpha(): op = t[i]; i += 1
        if op == "Z": out.append(ring); ring = []; continue
        if op == "M":
            if ring: out.append(ring)
            p = tuple(take(2)); ring = [p]; op = "L"; continue
        if op in "LHV":
            q = tuple(take(2)) if op == "L" else (take(1)[0], p[1]) if op == "H" else (p[0], take(1)[0])
            ring.append(q)
        else:
            c = [p] + [tuple(take(2)) for _ in range(2 if op == "Q" else 3)]; m = len(c) - 1
            ring += [tuple(sum(math.comb(m, k) * (1 - s) ** (m - k) * s ** k * c[k][a] for k in range(m + 1)) for a in (0, 1)) for s in [j / 8 for j in range(1, 9)]]
            q = ring[-1]
        p = q
    return out + ([ring] if ring else [])
f2 = lambda v: f"{v:.2f}".rstrip("0").rstrip(".")
def path(P, close=False): return "M" + "L".join(f"{f2(x)} {f2(y)}" for x, y in P) + ("Z" if close else "")
def run(page, a, b, step=24):  # a straight line on the page
    n = max(1, math.ceil(abs(b[0] - a[0]) / step)); return [page(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)]
def frame(page, x0, y0, x1, y1): return run(page, (x0, y0), (x1, y0)) + run(page, (x1, y1), (x0, y1))
def stroke(d, w, c=PAPER): return f'<path fill="none" stroke="{c}" stroke-width="{w}" d="{d}"/>'

def front():
    """The left page. Places are read in the photograph, in its own pixels."""
    X = lambda x: (x - 250) / 755 * W; Y = lambda y: (y - 122) / 1036 * H
    text, rules, bold, pics = [], [], [], []
    ln = lambda o, x0, x1, y: o.append(run(left, (X(x0), Y(y)), (X(x1), Y(y))))
    def column(x0, x1, y0, n, last=.6, lead=9.6):
        for i in range(n): ln(text, x0, x1 if i < n - 1 else x0 + (x1 - x0) * last, y0 + i * lead)
    for y in (160, 352, 380, 1056): ln(rules, 283, 988, y)
    for x in (328, 470, 611, 749, 877):                         # the five sections under the masthead
        ln(bold, x + 12, x + 58, 285); column(x + 28, x + 106, 303, 3, .8, 15.5)
    ln(text, 285, 390, 368); ln(text, 575, 732, 366)
    ln(bold, 286, 322, 414); ln(bold, 960, 987, 410)
    ln(text, 424, 862, 452)
    pics += [(287, 485, 831, 815), (473, 940, 831, 1048), (882, 617, 967, 685), (882, 868, 967, 936), (540, 1066, 593, 1116), (793, 1068, 832, 1122), (281, 187, 425, 243)]
    ln(rules, 281, 425, 219); rules.append(run(left, (X(843), Y(485)), (X(843), Y(1056))))
    for y in (497, 501, 738): ln(rules, 868, 986, y)
    ln(text, 288, 502, 826)
    column(364, 459, 851, 9, 1, 9.5); column(287, 459, 939, 11, .75); column(474, 648, 852, 8, .7); column(664, 831, 854, 8, .7)
    for y, n in ((553, 6), (702, 3), (791, 3), (830, 3), (958, 8)): column(869, 985, y, n)
    for y in (519, 532, 756, 769): ln(bold, 869, 980 if y in (519, 756) else 940, y)
    column(287, 515, 1088, 3, .75); ln(bold, 287, 430, 1071); column(604, 769, 1073, 5, .6); column(842, 974, 1077, 5, .7)
    from fontTools.ttLib import TTFont; from fontTools.pens.svgPathPen import SVGPathPen
    f = TTFont("/System/Library/Fonts/Supplemental/Times New Roman.ttf"); gs, cm = f.getGlyphSet(), f.getBestCmap(); type_ = ""
    def word(s, x0, x1, base):
        adv = [gs[cm[ord(c)]].width for c in s]; k = (X(x1) - X(x0)) / sum(adv); x = X(x0); o = ""
        for c, a in zip(s, adv):
            p = SVGPathPen(gs); gs[cm[ord(c)]].draw(p)
            o += "".join(path([left(x + u * k, Y(base) - v * k) for u, v in r], True) for r in flat(p.getCommands())); x += a * k
        return o
    type_ = word("2018 STOCK MARKET FORECAST", 345, 939, 427) + word("L", 287, 357, 918)
    j = lambda o: "".join(map(path, o))
    return (stroke(j(text), .45) + stroke(j(rules) + "".join(path(frame(left, X(a), Y(b), X(c), Y(d)), True) for a, b, c, d in pics), FINE)
            + stroke(j(bold), 1.3) + f'<path fill="{PAPER}" d="{type_}"/>')

def advert(AD=AD, right=right, K=K):
    W, H, L = AD["w"], AD["h"], AD["L"] / 2; d = ""
    for x, y, t in AD["segs"]:
        c, s = L * math.cos(math.radians(t)), L * math.sin(math.radians(t)); d += path(run(right, (max(x - c, 0), y - s), (min(x + c, W), y + s), 8))
    art = ""
    for k, b in AD["place"].items():
        o = PC[k]["o"]; s = (b[2] - b[0]) / (o[2] - o[0])
        art += f'<path fill="{INK}" fill-rule="evenodd" d="' + "".join(path([right(b[0] + (x - o[0]) * s, b[1] + (y - o[1]) * s) for x, y in r], True) for r in flat(PC[k]["d"])) + '"/>'
    return f'<path fill="{PAPER}" d="{path(frame(right, 0, 0, W, H), True)}"/>' + stroke(d, round(AD["B"] * K, 2), INK) + art

def newspaper():
    E = lambda side, i: [view(side * d, rise(d, i), H + i * 1.5) for d in [q * (W + i * OUT) / 60 for q in range(61)]]
    stack = ""
    for i in range(1, SHEETS + 1):
        x = W + i * OUT; y = rise(x, i)
        stack += path([view(x, y, i * 1.5)] + E(1, i)[::-1]) + path(E(-1, i))
        stack += path([view(-x, rise(x, i), H + i * 1.5), left(0, H)]) if i == SHEETS else ""
    a, b = view(W + SHEETS * OUT, rise(W, SHEETS), SHEETS * 1.5), right(W, 0)
    body = stroke(stack + path([a, b]), FINE) + stroke(path(frame(left, 0, 0, W, H), True), LINE) + front() + advert()
    save("newspaper", body, K)

def rounded(x0, y0, x1, y1, r, n=14):
    return [(cx + r * math.cos(t), cy + r * math.sin(t)) for cx, cy, a in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 1), (x0 + r, y0 + r, 2), (x1 - r, y0 + r, 3)) for t in [(a + i / n) * math.pi / 2 for i in range(n + 1)]]
def ipad():
    w, h, t, k = 215.5, 281.6, 5.1, 3.3; sw, sh = 2064 / 264 * 25.4, 2752 / 264 * 25.4; bx, by = (w - sw) / 2, (h - sh) / 2
    s, c, se, ce = math.sin(AZ), math.cos(AZ), math.sin(math.radians(20)), math.cos(math.radians(20))
    stand = lambda x, y, z=0: ((x * c + z * s) * k, ((x * s - z * c) * se - (h - y) * ce) * k)     # x across, y down the glass, z back from it
    top = stand; q = sw / 1062; at = lambda x, y: top(bx + (x - 478) * q, by + (y - 222) * q)     # the screen, in the pixels of the photograph
    ring = lambda P, f=top: path([f(*p) for p in P], True); line = lambda x0, x1, y: path([at(x0, y), at(x1, y)])
    body = rounded(0, 0, w, h, 17); N = len(body)
    seen = [(i, (x - min(max(x, 17), w - 17)) * s * ce - (y - min(max(y, 17), h - 17)) * se > 0) for i, (x, y) in enumerate(body)]
    a = next(i for i, v in seen if v and not seen[i - 1][1]); run_ = []
    while seen[a % N][1]: run_.append(body[a % N]); a += 1
    foot = lambda x, y: stand(x, y, t)
    out = ring(body) + path([top(*run_[0])] + [foot(*p) for p in run_] + [top(*run_[-1])])
    fine = ring(rounded(1.3, 1.3, w - 1.3, h - 1.3, 15.7)) + ring(rounded(bx, by, bx + sw, by + sh, 5.5)) + ring([(w - by / 2 + 1.3 * math.cos(u * math.pi / 12), h / 2 + 1.3 * math.sin(u * math.pi / 12)) for u in range(24)])
    pill = lambda at, l: path([at(e * (l / 2 - .8) + .8 * math.cos(u), .8 * math.sin(u)) for e, b in ((1, -.5), (-1, .5)) for u in [(b + i / 8) * math.pi for i in range(9)]], True)
    fine += "".join(pill(lambda a, b: stand(w * m + i * 3.2 + a, 0, t / 2 + b), 1.6) for m in (.16, .84) for i in range(-4, 5) if m < .5 or i < 3)      # the speakers
    fine += "".join(pill(lambda a, b: stand(w, y + a, t / 2 + b), 11) for y in (32, 46))                                   # louder, quieter
    box = lambda x0, y0, x1, y1: ring([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], at)
    fine += "".join(line(478, 1540, y) for y in (267, 353, 408)) + box(522, 431, 1131, 772) + box(522, 899, 1131, 1065) + box(544, 982, 846, 1014) + box(856, 982, 917, 1014)
    fine += "".join(line(522, 543, y) for y in (302, 309, 316)) + ring([(657 + 7 * math.cos(u * math.pi / 12), 308 + 7 * math.sin(u * math.pi / 12)) for u in range(24)], at) + path([at(662, 313), at(668, 319)])
    text = "".join(line(x0, x1, 381) for x0, x1 in ((522, 668), (712, 761), (781, 843), (864, 958), (979, 1029), (1050, 1108), (1128, 1229), (1250, 1310), (1482, 1514)))
    text += line(522, 1077, 792) + line(522, 1021, 811) + line(522, 615, 864) + line(552, 647, 998) + line(866, 908, 998) + line(545, 613, 1039) + line(522, 688, 1104) + line(1174, 1266, 1096)
    y = 1140
    for row in ((1127, 1122), (1055, 1051, 878), (1118, 1096, 1124, 960), (1088, 1120, 1012), (1110, 1074)):
        for x in row: text += line(575 if y < 1175 else 522, x, y); y += 29
        y += 20
    bold = line(522, 666, 845) + line(544, 1075, 932) + line(544, 787, 955)
    f = 330 / 300; ad = J["ads"]["b600"]
    from fontTools.ttLib import TTFont; from fontTools.pens.svgPathPen import SVGPathPen
    g = TTFont("/System/Library/Fonts/Supplemental/Georgia Bold.ttf"); p = SVGPathPen(g.getGlyphSet()); g.getGlyphSet()["F"].draw(p); u = 46 / (g["OS/2"].sCapHeight or 1419)
    cap = "".join(ring([(522 + x * u, 1177 - y * u) for x, y in r], at) for r in flat(p.getCommands()))
    save("ipad", stroke(out, LINE) + stroke(fine, FINE) + stroke(text, FINE) + stroke(bold, 1.3) + f'<path fill="{PAPER}" d="{cap}"/>'
         + advert(ad, lambda x, y: at(1174 + x * f, 428 + y * f), q * f * k), k)

def save(name, body, K):
    v = [float(q) for d in re.findall(r' d="([^"]*)"', body) for q in re.findall(r"-?\d+\.?\d*", d)]; xs, ys = v[::2], v[1::2]
    x0, y0, w, h = min(xs) - 5, min(ys) - 5, max(xs) - min(xs) + 10, max(ys) - min(ys) + 10
    p = D + f"/axo-{name}.svg"
    open(p, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{f2(x0)} {f2(y0)} {f2(w)} {f2(h)}" stroke-linejoin="round" stroke-linecap="butt">{body}</svg>')
    n = json.load(open(D + "/axo.json")); n[name] = {"w": round(w), "h": round(h), "k": round(K / w * 100, 4), "marks": []}; json.dump(n, open(D + "/axo.json", "w"), indent=1)
    print(p, round(w), "x", round(h), os.path.getsize(p) // 1024, "KB")
if __name__ == "__main__": newspaper(); ipad()
