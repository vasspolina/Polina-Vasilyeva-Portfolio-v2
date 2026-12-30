"""The Compass ads where they ran, line drawings in place of the photographs: the full page in an open newspaper, the tall banner on an iPhone.

The newspaper is after assets/compass/guide/newspapers-2000.webp.

Parallel projection from the front and the right, so the stack of sheets shows along the bottom and the right edge. The page has the
proportions of the ad (1500 x 2100); the columns, pictures and rules of the left page are placed after the photograph. The curve of the
paper at the fold and the thickness of the stack are estimates. The ad is the vector of the 2018 guide, bent with the paper;
only it is white, everything else is lines on the black page. The masthead has no exact vector, so its place stays empty.

The iPhone is a mockup seen straight on, not a line drawing: Apple's sizes for the 6.3 inch iPhone 17 Pro, body 71.9 x 150 mm, screen 402 x 874 points. The
radii and the places of the buttons are estimates. The ad is the black version of the 2018 guide, as in the photograph (banners-2000.webp), at its own
300 x 600 points; the news page round it is bars, not words.

    python3 compass_lines.py      writes assets/compass/guide/axo-newspaper.svg, axo-iphone.svg and their sizes to axo.json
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

def advert(AD=AD, right=right, K=K, INK=INK, PAPER=PAPER):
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

def iphone():
    """In points of the screen, whose corner is 0, 0."""
    w, h, m = 402, 874, 16; R = lambda x, y, w, h, r, c, more="": f'<rect x="{f2(x)}" y="{f2(y)}" width="{f2(w)}" height="{f2(h)}" rx="{r}" fill="{c}"{more}/>'
    metal = '<linearGradient id="rim"><stop offset="0" stop-color="#5d5b58"/><stop offset=".006" stop-color="#d9d6d1"/><stop offset=".014" stop-color="#8d8a85"/><stop offset=".5" stop-color="#a5a29d"/><stop offset=".986" stop-color="#8d8a85"/><stop offset=".994" stop-color="#d9d6d1"/><stop offset="1" stop-color="#5d5b58"/></linearGradient><linearGradient id="key"><stop offset="0" stop-color="#6b6965"/><stop offset=".5" stop-color="#bbb8b3"/><stop offset="1" stop-color="#6b6965"/></linearGradient>'
    o = f'<defs>{metal}<clipPath id="glass"><rect width="{w}" height="{h}" rx="62"/></clipPath></defs>'
    o += "".join(R(x, y, 5, l, 1.6, "url(#key)") for x, y, l in ((-m - 3, 150, 32), (-m - 3, 212, 62), (-m - 3, 290, 62), (w + m - 2, 236, 100)))
    o += R(-m, -m, w + 2 * m, h + 2 * m, 78, "url(#rim)") + R(4 - m, 4 - m, w + 2 * m - 8, h + 2 * m - 8, 74.5, "#0b0b0b") + R(5.5 - m, 5.5 - m, w + 2 * m - 11, h + 2 * m - 11, 73, "#000")
    g = '<rect width="402" height="874" fill="#fff"/>'
    bar = lambda x, y, l, t=5, c="#d5d5d5": R(x, y, l, t, t / 2, c)
    # the head of the site: menu, search
    line = lambda d, c="#111", s=1.8: f'<path fill="none" stroke="{c}" stroke-width="{s}" stroke-linecap="round" d="{d}"/>'
    g += line("M20 80H40M20 86.5H40M20 93H40M376 91L381.5 96.5") + '<circle cx="370.5" cy="85.5" r="7" fill="none" stroke="#111" stroke-width="1.8"/>' + line("M0 112H402", "#d9d9d9", 1)
    y = 131
    for l in (362, 340, 214): g += bar(20, y, l); y += 15
    ad = J["ads"]["b600"]; ax, ay = 51, 190
    g += advert(ad, lambda x, y: (ax + x, ay + y), 1, "#fff", "#000") + bar(ax, ay + 607, 74, 3, "#dcdcdc")
    y = 826
    for l in (356, 362, 330, 350): g += bar(20, y, l); y += 15
    # the time, signal, wireless, battery
    from fontTools.ttLib import TTFont; from fontTools.pens.svgPathPen import SVGPathPen; from fontTools.varLib.instancer import instantiateVariableFont
    F = TTFont("/System/Library/Fonts/SFNS.ttf"); F = instantiateVariableFont(F, {a.axisTag: 590 if a.axisTag == "wght" else 17 if a.axisTag == "opsz" else a.defaultValue for a in F["fvar"].axes})
    gs, cm = F.getGlyphSet(), F.getBestCmap(); u = 17 / F["head"].unitsPerEm; s = "4:21"; x = 68 - sum(gs[cm[ord(c)]].width for c in s) * u / 2; d = ""
    for c in s:
        q = SVGPathPen(gs); gs[cm[ord(c)]].draw(q); d += "".join(path([(x + a * u, 39.5 - b * u) for a, b in r], True) for r in flat(q.getCommands())); x += gs[cm[ord(c)]].width * u
    g += f'<path fill="#000" d="{d}"/>' + "".join(R(302 + i * 5, 39 - t, 3.2, t, 1, "#000") for i, t in enumerate((4, 6.2, 8.6, 11.2)))
    arc = lambda r: f"M{f2(335 - r * .72)} {f2(39 - r * .72)}A{r} {r} 0 0 1 {f2(335 + r * .72)} {f2(39 - r * .72)}"
    g += "".join(f'<path fill="none" stroke="#000" stroke-width="2.3" d="{arc(r)}"/>' for r in (12, 8)) + '<path fill="#000" d="M335 39.4L331.9 36.2A4.4 4.4 0 0 1 338.1 36.2Z"/>'
    g += R(350.5, 27.5, 24, 12, 3.8, "none", ' stroke="#000" stroke-opacity=".4"') + R(352.3, 29.3, 20.4, 8.4, 2.3, "#000") + '<path fill="#000" fill-opacity=".45" d="M376 31.4A2.3 2.3 0 0 1 376 35.6Z"/>'
    o += f'<g clip-path="url(#glass)">{g}</g>' + R(138, 14, 126, 37, 18.5, "#000") + '<circle cx="245" cy="32.5" r="5.4" fill="#10131c"/><circle cx="245" cy="32.5" r="2.4" fill="#1e2a4a"/>' + R(132, 861, 138, 5, 2.5, "#000")
    W, H, e = w + 2 * m + 8, h + 2 * m + 2, 4; p = D + "/axo-iphone.svg"
    open(p, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-m - e} {-m - 1} {W} {H}">{o}</svg>'); n = json.load(open(D + "/axo.json")); n.pop("ipad", 0); n["iphone"] = {"w": W * 2, "h": H * 2, "k": 1, "marks": []}
    json.dump(n, open(D + "/axo.json", "w"), indent=1); print(p, os.path.getsize(p) // 1024, "KB")

def save(name, body, K):
    v = [float(q) for d in re.findall(r' d="([^"]*)"', body) for q in re.findall(r"-?\d+\.?\d*", d)]; xs, ys = v[::2], v[1::2]
    x0, y0, w, h = min(xs) - 5, min(ys) - 5, max(xs) - min(xs) + 10, max(ys) - min(ys) + 10
    p = D + f"/axo-{name}.svg"
    open(p, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{f2(x0)} {f2(y0)} {f2(w)} {f2(h)}" stroke-linejoin="round" stroke-linecap="butt">{body}</svg>')
    n = json.load(open(D + "/axo.json")); n[name] = {"w": round(w), "h": round(h), "k": round(K / w * 100, 4), "marks": []}; json.dump(n, open(D + "/axo.json", "w"), indent=1)
    print(p, round(w), "x", round(h), os.path.getsize(p) // 1024, "KB")
if __name__ == "__main__": newspaper(); iphone()
