"""Compass Campaign Style Guide 2018 (version 1), digitised: a live section on the Compass page.

Source: "Compass 2018 Campaign Style Guide_JPS_R01.pdf". Everything here is on a page of that book; add nothing that is not.
The one exception is the start of chapter 1 (logo, needle, typography, color): the parts and tints are the book's, the full alphabets come from
the typefaces of the brand, Compass Serif, Compass Sans and GT Pressura Mono (compass_type.py).
Its body copy is placeholder Latin and its contents page has no numbers, so neither is shown, and there are no written rules to quote.
Lettering is outlines taken from the book (Compass Sans, Compass Serif, GT Pressura Mono), never a web font. The ads are redrawn as
vector: every dash sits at the place and angle measured from the artwork. compass_outlines.json holds the outlines and coordinates.
Added for the screen only: the data layouts are galleries, dashes turn towards the pointer, tables sort, stats and cities can be singled out (js/compass-guide.js).

    import compass_guide; compass_guide.html("../", VER)
"""
import html as _h, json, math, os, re
import compass_type
esc = _h.escape
J = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "compass_outlines.json")))
HD, PG, ADS, PC = J["head"], J["pages"], J["ads"], J["pieces"]
n = lambda v: f"{v:.1f}".rstrip("0").rstrip(".")

TY = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "compass_type.json")))
J["glyphs"].update({f"m{ord(c):x}": TY["m"][c][1] for c in "/L"})  # not among the letters of the book
J["glyphs"] = {k: d for k, d in J["glyphs"].items() if k[0] != "t"}

# ---------- lettering ----------
def glyphs(g): return "".join(f'<use href="#cg-{k}" x="{x}"/>' if x else f'<use href="#cg-{k}"/>' for k, x in g)
def T(key, cls=""):
    """one line of the book's lettering, sized by font-size like text"""
    l = HD[key] if isinstance(key, str) else key
    w = round((l["r"] - l["x"]) / l["s"] * 1000) + 10
    return f'<svg class="cg-t {cls}" viewBox="0 -960 {w} 1260" style="width:{w / 1000:.3f}em" aria-hidden="true" focusable="false">{glyphs(l["g"])}</svg>'
def say(*keys): return " ".join(HD[k]["t"] for k in keys)
def put(l):
    rot = f' rotate({90 * l["v"]})' if l["v"] else ""
    return f'<g transform="translate({n(l["x"])} {n(l["y"])}){rot} scale({l["s"] / 1000:.4f})"{" class=cg-w" if l["w"] else ""}>{glyphs(l["g"])}</g>'
def draw(s):
    c = "cg-k" if s["k"] == "f" and s["fw"] else "cg-f" if s["k"] == "f" else "cg-l"
    return f'<path class="{c}" d="{s["d"]}"' + (f' stroke-width="{s["w"]}"' if c == "cg-l" else "") + "/>"
def box(ts, ss, pad=4):
    b = [(t["x"], t["y"] - t["s"] * .85, t["r"], t["y"] + t["s"] * .28) for t in ts if not t["v"]] + [tuple(s["b"]) for s in ss]
    b += [(t["x"] - t["s"], t["y"] - 153, t["x"] + 6, t["y"] + 2) for t in ts if t["v"]]
    return min(x[0] for x in b) - pad, min(x[1] for x in b) - pad, max(x[2] for x in b) + pad, max(x[3] for x in b) + pad
def svg(b, inner, u=1.65, cls="", extra=""):
    w, h = b[2] - b[0], b[3] - b[1]
    return f'<svg class="cg-s {cls}" viewBox="{n(b[0])} {n(b[1])} {n(w)} {n(h)}" style="width:{w * u:.0f}px"{extra}>{inner}</svg>'
def grp(k, ts, ss, tag=' tabindex="0" role="img"'):
    return f'<g class="cg-g" data-k="{k}"{tag} aria-label="{esc(" ".join(t["t"] for t in ts))}">' + "".join(map(draw, ss)) + "".join(map(put, ts)) + "</g>"

# ---------- chapter 1: the ads ----------
def ad(k, label, tone=""):
    a = ADS[k]; L = a["L"] / 2
    d = "".join(f'M{n(x - L * math.cos(math.radians(t)))} {n(y - L * math.sin(math.radians(t)))}L{n(x + L * math.cos(math.radians(t)))} {n(y + L * math.sin(math.radians(t)))}' for x, y, t in a["segs"])
    art = ""
    for nm, b in a["place"].items():
        o = PC[nm]["o"]; s = (b[2] - b[0]) / (o[2] - o[0])
        art += f'<use href="#cg-p-{nm}" transform="translate({b[0] - o[0] * s:.2f} {b[1] - o[1] * s:.2f}) scale({s:.4f})"/>'
    return (f'<svg class="cg-ad is-{k}{tone}" viewBox="0 0 {a["w"]} {a["h"]}" style="--r:{a["w"] / a["h"]:.4f}" role="img" aria-label="{esc(label)}">'
            f'<path class="cg-dash" d="{d}" stroke-width="{a["B"]}"/>{art}</svg>')
LINE = "Compass. America’s most innovative real estate company has arrived."
FORMATS = [("billboards", ["billboards"], "", 0), ("newspapers", ["print"], "", 0),
           ("banners", ["b300", "b600", "b728", "b970"], "", 0), ("bus", ["bus"], "", 0)]

DRAWN = {"billboards": (("billboard", "Section through a building that carries two square black Compass billboards: shops with bookshelves, tables and a bar at street level, cars in a garage below, a water tank on the roof, trees along the street and a tower behind"),
                        ("billboard-plan", "Plan of the same building at street level: desks, a stair, bookshelves, tables and a bar between solid walls, the two billboards along the front, trees, parked cars and the ramp to the garage")),
         "newspapers": (("newspaper", "Line drawing of an open newspaper seen from the front and the right: columns and drawn pictures of houses and trees on the left page, the black full page ad with its dash pattern on the right"),),
         "banners": (("iphone", "An iPhone seen straight on, a news page on its screen with the tall black Compass banner and its dash pattern"),),
         "bus": (("bus", "Elevation of a city bus in front of four street trees, the black ad with its dash pattern between the wheels, seats behind the windows"),
                 ("bus-plan", "Plan of the same bus: the driver, rows of seats, the doors on the kerb, the black ad along its side"))}
def drawing(r, k, ver):  # line drawings in place of photographs (compass_scenes.py, compass_lines.py); a plan lies under its elevation at the same scale
    J = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets/compass/guide/axo.json")))
    return f'<div class="cg-axo is-{DRAWN[k][0][0]}">' + "".join(f'<img src="{r}assets/compass/guide/axo-{f}.svg?v={ver}" width="{J[f]["w"]}" height="{J[f]["h"]}" alt="{alt}" loading="lazy" decoding="async">' for f, alt in DRAWN[k]) + "</div>"

def tone(k): return f'<div class="cg-tones" role="group" aria-label="{esc(say(k))}, version"><button type="button" class="is-white" data-tone="white" aria-pressed="false" aria-label="White version"></button><button type="button" class="is-black" data-tone="black" aria-pressed="true" aria-label="Black version"></button></div>'
def formats(r, ver):
    """One section for each format, under its own title; the table of contents leads to them."""
    out = ""
    for k, ads, alt, big in FORMATS:
        pic = drawing(r, k, ver) if k in DRAWN else ""
        if alt:
            p = f"{r}assets/compass/guide/{k}"
            ss = f'{p}-1080.webp 1080w' + (f', {p}-2000.webp 2000w' if big == 2000 else "")
            pic = f'<img class="cg-photo" src="{p}-1080.webp" srcset="{ss}" sizes="(max-width: 1500px) 96vw, 1440px" width="1080" height="700" alt="{esc(alt)}" loading="lazy" decoding="async">'
        if k == "banners":  # as on page 14 of the guide: every size in black and in white, the squares one over the other, the towers side by side, the strips at the right
            pair = lambda a: ad(a, LINE + " Black version", " is-dark") + ad(a, LINE + " White version")
            out += band(k, ('<div class="cg-banners">' + "".join(f'<div class="is-{a}s">{pair(a)}</div>' for a in ads) + f"</div>{pic}", "", ""), "ga"); continue
        arts = "".join(ad(a, LINE) for a in ads)
        tones = tone(k)
        out += band(k, (f'{tones}<div class="cg-stage">{arts}</div>{pic}', "", ""), "ga", ' data-tone="black"')
    return out

# ---------- chapter 2: the data pages ----------
KEYS = {"$4.5B": "v", "30": "l", "$900M+": "b"}
def near(ts, ss, test): return [t for t in ts if test(t["x"], t["y"])], [s for s in ss if test((s["b"][0] + s["b"][2]) / 2, (s["b"][1] + s["b"][3]) / 2)]
def stats():
    p = PG["24"]; six = ""
    for lo, hi in ((0, 450), (450, 900)):
        for (a, b), k in (((0, 420), "v"), ((420, 800), "l"), ((800, 1200), "b")):
            ts, ss = near(p["text"], p["shapes"], lambda x, y: a <= x < b and lo <= y < hi)
            six += svg(box(ts, ss), grp(k, ts, ss))
    one = f'<div class="cg-six">{six}</div>'
    p = PG["25"]; t, s = p["text"], p["shapes"]
    q = [("v", [t[0], t[3], t[4]], s[0:2]), ("l", [t[1], t[5], t[6]], s[2:4]), ("b", [t[2], t[7], t[8]], s[4:6])]
    two = '<div class="cg-scroll" tabindex="0">' + svg(box(t, s), "".join(grp(*x) for x in q), 1.65, "is-wide") + "</div>"
    p = PG["26"]; t, s = p["text"], p["shapes"]
    q = [("v", t[0:3], s[0:1]), ("l", [t[3], t[5], t[6]], s[1:3]), ("b", [t[4], t[7], t[8]], s[3:5])]
    three = svg(box(t, s), "".join(grp(*x) for x in q), 1.9)
    def trio(pg):
        p = PG[pg]; g = ""
        for k, f in (("g", lambda x, y: y < 455 and x < 600), ("h", lambda x, y: y < 455 and x >= 600), ("c", lambda x, y: y >= 455)):
            ts, ss = near(p["text"], p["shapes"], f); g += svg(box(ts, ss), grp(k, ts, ss))
        return f'<div class="cg-trio">{g}</div>'
    return picker("stats", [one, two, three, faces(trio("27"), trio("28"), "Compass Sans")])
def faces(a, b, name):
    return (f'<div class="cg-face" data-face="a"><div class="cg-a">{a}</div><div class="cg-b">{b}</div>'
            f'<div class="cg-seg" role="group" aria-label="Numerals"><button type="button" data-face="a" aria-pressed="true">{name}</button><button type="button" data-face="b" aria-pressed="false">GT Pressura Mono</button></div></div>')
def picker(key, views):
    N = len(views); name = esc(say(key))
    pn = "".join(f'<div class="cg-view" role="group" id="cg-{key}-{i}" aria-label="{name}, layout {i} of {N}">{v}</div>' for i, v in enumerate(views, 1))
    # the count, then the arrows, close the line of the title; the count is in the lightest face of the brand, GT Pressura Mono Light
    ct = "".join(f'<span role="img" aria-label="{i} of {N}"><b>{sans(str(i), "g", 0)}</b><i>{sans(f"/{N}", "g", 0)}</i></span>' for i in range(1, N + 1))
    ar = "".join(f'<button type="button" class="cg-go" data-go="{d}" aria-label="{name}, {w} layout"><svg viewBox="0 0 72 44" aria-hidden="true" focusable="false"><path d="{path}"/></svg></button>'
                 for d, w, path in ((-1, "previous", "M68 22H1.4M21.4 2L1.4 22L21.4 42"), (1, "next", "M4 22H70.6M50.6 2L70.6 22L50.6 42")))
    # a click anywhere on a layout goes on to the next; in the tables a click sorts, so there only the arrows turn the page
    return (f'<div class="cg-gal{"" if key == "tables" else " is-click"}"><div class="cg-views">{pn}</div></div>',
            f'<div class="cg-count" aria-live="polite">{ct}</div>', f'<div class="cg-arrows">{ar}</div>')
def rows(ts, ss, cuts):
    """split a column of lines at the given heights"""
    out = []
    for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
        out.append(grp(f"r{i}", [t for t in ts if a <= t["y"] < b], []))
    return "".join(map(draw, ss)) + "".join(out)
def multi():
    p = PG["30"]; a = svg(box(p["text"], p["shapes"], .5), rows(p["text"], [s for s in p["shapes"] if not s["sw"]], [0, 345, 395, 434, 473, 512, 551, 700]), 1.7)
    def col(pg, cuts): p = PG[pg]; return svg(box(p["text"], p["shapes"], .5), rows(p["text"], p["shapes"], cuts), 1.7)
    return picker("multi", [a, faces(col("32", [0, 300, 379, 448, 517, 587, 700]), col("33", [0, 310, 387, 457, 526, 595, 700]), "Compass Sans")])

# the tables as plain lists: the label alone in the first column, always in one place; one rule under the heads, none between the rows.
# They are examples, so each shows only as many entries as stand on one screen.
def sans(t, f="r", track=4):
    """a line in a Compass typeface, with its own kerning"""
    x, o = 0, ""
    for i, c in enumerate(t):
        if c == " ": x += 255 + track; continue
        w, d = TY[f][c]; o += f'<path d="{d}"' + (f' transform="translate({x})"' if x else "") + "/>"; x += w + track + TY["kern"].get(f + t[i:i + 2], 0)
    return f'<svg class="cg-t" viewBox="0 -960 {x} 1260" style="width:{x / 1000:.3f}em" aria-hidden="true" focusable="false">{o}</svg>'
def num(t):
    t = t.replace("$", "").replace(",", "")
    try: return float(t)
    except ValueError: return -1
def inventory(count):
    """the heads and the first rows of page 35"""
    ts = [t for t in PG["35"]["text"] if not t["v"] and t["y"] > 250]; ys = sorted({round(t["y"], 1) for t in ts}); heads = sorted((t for t in ts if round(t["y"], 1) == ys[0]), key=lambda t: t["x"])
    mid = lambda t: (t["x"] + t["r"]) / 2; rows = []
    for y in ys[1:count + 1]:
        r = [""] * len(heads)
        for t in ts:
            if round(t["y"], 1) == y: r[min(range(len(heads)), key=lambda i: abs(mid(heads[i]) - mid(t)) if i > 1 else abs(heads[i]["x"] - t["x"]))] = t["t"]
        rows.append(r)
    return [h["t"] for h in heads], rows
def label():
    p = PG["35"]["text"]; v = next(t for t in p if t["v"]); h = next(t for t in p if t["s"] == 14)
    return f'<div class="cg-label"><p role="img" aria-label="{esc(v["t"])}">{sans(v["t"], "s", 0)}</p><p role="img" aria-label="{esc(h["t"])}">{sans(h["t"], "b")}</p></div>'
def tables():
    heads, rows = inventory(10)
    hs = "".join(f'<span role="columnheader"><button type="button" class="cg-sort" data-i="{i}" aria-label="Sort by {esc(h)}">{sans(h, "b")}</button></span>' for i, h in enumerate(heads))
    rs = ""
    for r in rows:
        v = [x if i < 2 else num(x) for i, x in enumerate(r)]
        rs += f'<div class="cg-row" role="row" data-v="{esc(json.dumps(v))}">' + "".join(f'<span role="cell" aria-label="{esc(x)}">{sans(x)}</span>' for x in r) + "</div>"
    one = f'<div class="cg-scroll" tabindex="0"><div class="cg-list" role="table" aria-label="2017 Inventory Summary"><div class="cg-heads" role="row">{hs}</div>{rs}</div></div>'
    p = PG["37"]["text"]; homes = {}
    for t in p:
        if t["s"] == 9: homes[t["t"]] = [q["t"] for q in sorted((q for q in p if q["s"] == 8 and abs(q["x"] - t["x"]) < 2 and 0 < q["y"] - t["y"] < 25), key=lambda q: q["y"])]
    def home(a):
        price, d = homes[a]; d = [" ".join(q.split()).replace("2 H", "2H") for q in re.split(r" {3}", d)]
        return f'<li aria-label="{price}, {esc(a)}, {", ".join(d)}"><p class="cg-no">{sans(price, "b", 0)}</p><p>{sans(a, "b")}</p>{"".join(f"<p>{sans(q)}</p>" for q in d)}</li>'
    order = ("6219 Kennedy Dr", "5304 Sunset Ln", "6419 Shadow Rd", "5509 Chamberlin Ave", "6404 Highland Dr", "6615 Radnor Rd", "6605 Kennedy Dr", "6205 Brookside Dr", "6105 Kennedy Dr")
    two = f'<ul class="cg-homes">{"".join(map(home, order))}</ul>'      # the prices and type of page 37 in the columns of page 35
    return picker("tables", [f'<div class="cg-page">{label()}{one}</div>', two])
def maps():
    p = PG["39"]; dots = [s for s in p["shapes"] if s["k"] == "fs" and s["w"] > 12]; rest = [s for s in p["shapes"] if s not in dots]
    j = lambda f: "".join(s["d"] for s in rest if f(s))
    st = {}
    for s in rest:
        if s["k"] == "s": st[s["w"]] = st.get(s["w"], "") + s["d"]
    base = f'<g class="cg-base"><path class="cg-f" d="{j(lambda s: s["k"] == "f" and not s["fw"])}"/>' + "".join(f'<path class="cg-l" d="{d}" stroke-width="{w}"/>' for w, d in st.items()) + f'<path class="cg-k" d="{j(lambda s: s["fw"])}"/></g>'
    c = ""; chips = ""
    for t in p["text"]:
        m = (t["x"] + t["r"]) / 2, t["y"] - 2
        s = min(dots, key=lambda s: math.dist(m, ((s["b"][0] + s["b"][2]) / 2, (s["b"][1] + s["b"][3]) / 2)))
        cx, cy, r = (s["b"][0] + s["b"][2]) / 2, (s["b"][1] + s["b"][3]) / 2, (s["b"][2] - s["b"][0]) / 2 + s["w"] / 2
        c += f'<g class="cg-g" data-k="{t["t"]}"><circle class="cg-f" cx="{n(cx)}" cy="{n(cy)}" r="{n(r)}"/>{put(t)}</g>'
        chips += f'<button type="button" data-k="{t["t"]}" aria-pressed="false" aria-label="{t["t"]}">{T(t)}</button>'
    return f'<div class="cg-map">{svg(box([], p["shapes"]), base + c, 2, "is-map", " role=img aria-label=" + chr(34) + "Map of the United States drawn in small shapes, with thirteen cities marked" + chr(34))}<div class="cg-chips" role="group" aria-label="Cities">{chips}</div></div>'

def band(key, inner, kick="dv", extra=""):
    inner, count, arrows = inner if isinstance(inner, tuple) else (inner, "", "")
    turn = f'<div class="cg-turn">{count}{arrows}</div>' if arrows else ""
    return f'<div class="cg-band" id="cg-{key}"{extra}><p class="cg-kick" aria-hidden="true">{T(kick)}</p><div class="cg-head"><div class="cg-name"><h3 class="cg-h" aria-label="{esc(say(key))}">{T(key)}</h3></div>{turn}</div><i class="cg-rule"></i>{inner}</div>'
def chapter(*keys): return f'<div class="cg-chap"><h3 aria-label="{esc(say(*keys))}">{"".join(T(k) for k in keys)}</h3></div>'

def set_line(t):
    """a new line in the medium of Compass Sans, spaced and kerned by the font"""
    x, g = 0, []
    for i, c in enumerate(t):
        if c == " ": x += 260; continue
        g.append([f"m{ord(c):x}", x]); x += TY["m"][c][0] + TY["kern"].get("m" + t[i:i + 2], 0)
    return {"t": t, "x": 0, "y": 0, "r": x, "s": 1000, "w": False, "v": 0, "g": g}

# ---------- chapter 1: the brand itself, before the ads ----------
NEW = {"word": "Logo", "needle": "Needle", "type": "Typography", "color": "Color"}
HD.update({k: set_line(t) for k, t in NEW.items()})
def wordmark():
    """The needle inside the O is a piece of its own and turns to the pointer."""
    p = PC["logo"]; x0, y0, x1, y1 = p["o"]; parts = re.findall(r"M[^M]*", p["d"]); nd = next(s for s in parts if s.startswith("M741.37"))
    return (f'<div class="cg-ground"><svg class="cg-word" viewBox="{x0:.1f} {y0:.1f} {x1 - x0:.1f} {y1 - y0:.1f}" role="img" aria-label="Compass"><path fill-rule="evenodd" d="{"".join(s for s in parts if s is not nd)}"/>'
            f'<path class="cg-turns" d="{nd}"/></svg></div>', "", "")
def turning(b, still, needle, c, label):
    return (f'<div class="cg-ground"><svg class="cg-word" data-c="{c[0]:.2f} {c[1]:.2f}" viewBox="{b[0]:.1f} {b[1]:.1f} {b[2] - b[0]:.1f} {b[3] - b[1]:.1f}" role="img" aria-label="{esc(label)}">'
            f'<path fill-rule="evenodd" d="{"".join(still)}"/><path class="cg-turns" style="transform-origin:{c[0]:.2f}px {c[1]:.2f}px" d="{needle}"/></svg></div>')
def field():
    """The needles of the double page ad, without the ad: at rest each keeps the angle it has there."""
    a, L = ADS["double"], ADS["double"]["L"] / 2; s = [q for q in a["segs"] if q[0] < 1326 and q[1] < 610]
    w, h = round(max(q[0] for q in s) + min(q[0] for q in s)), round(max(q[1] for q in s) + min(q[1] for q in s))
    d = "".join(f'M{n(x - L * math.cos(math.radians(t)))} {n(y - L * math.sin(math.radians(t)))}L{n(x + L * math.cos(math.radians(t)))} {n(y + L * math.sin(math.radians(t)))}' for x, y, t in s)
    logo = re.findall(r"M[^M]*", PC["logo"]["d"]); mark = re.findall(r"M[^M]*", PC["mark"]["d"]); xy = lambda d: [float(v) for v in re.findall(r"-?\d*\.?\d+", d)]
    mid = lambda d: ((min(xy(d)[::2]) + max(xy(d)[::2])) / 2, (min(xy(d)[1::2]) + max(xy(d)[1::2])) / 2)
    x0, y0, x1, y1 = PC["mark"]["o"]; c = ((x0 + x1) / 2, (y0 + y1) / 2); nd = min(mark, key=lambda d: math.dist(mid(d), c))
    pair = '<div class="cg-pair">' + turning((658.6, 482.1, 774.4, 597.9), logo[:2], logo[8], (716.52, 540), "The O of the wordmark, a needle in a ring") + turning((x0, y0, x1, y1), [d for d in mark if d is not nd], nd, mid(nd), "The needle in a ring of type, Dallas, TX, with its coordinates") + "</div>"
    return pair + f'<div class="cg-stage is-wide"><svg class="cg-ad is-field" viewBox="0 0 {w} {h}" role="img" aria-label="A field of needles, each turned a little from the next"><path class="cg-dash" d="{d}" stroke-width="{a["B"]}"/></svg></div>', "", ""
def typography():
    # a specimen as a type foundry sets one: lines of the book itself, each across the whole width, so the size falls line by line
    def face(f, lines):
        return '<div class="cg-spec">' + "".join(re.sub(r'style="width:[^"]*"', "", sans(t, f), 1) for t in lines) + "</div>"
    def view(name, faces, first):
        a = "".join(f'<div class="cg-{s}">{face(f, first)}</div>' for s, (f, _) in zip("abc", faces))
        seg = f'<div class="cg-seg" role="group" aria-label="Weight">' + "".join(f'<button type="button" data-face="{s}" aria-pressed="{"true" if s == "a" else "false"}" aria-label="{w}">{sans(w, f)}</button>' for s, (f, w) in zip("abc", faces)) + "</div>" if len(faces) > 1 else ""
        return f'<div class="cg-face is-type" data-face="a"><div class="cg-face-h"><h4 aria-label="{name}">{sans(name, faces[0][0])}</h4>{seg}</div><div role="img" aria-label="{name}: {esc(", ".join(first))}">{a}</div></div>'
    # every face in the job it has in the book, set as a table: the name at the left, a line of the book at the right
    use = (("m", "Compass Sans Medium", "Campaign Style Guide 2018", 3), ("e", "Compass Serif SemiBold", "Data Visualization", 2.4), ("s", "Compass Serif Regular", "America’s most innovative", 2),
           ("b", "Compass Sans Bold", "$3,700,000", 1.6), ("r", "Compass Sans Regular", "6 BD  5.5 BA  6 DOM", 1.6), ("g", "GT Pressura Mono", "$900M+", 1.6))
    table = '<ul class="cg-uses">' + "".join(f'<li aria-label="{esc(a)}: {esc(b)}"><p>{sans(a, f)}</p><p style="font-size:{k}em">{sans(b, f)}</p></li>' for f, a, b, k in use) + "</ul>"
    # the three typefaces stand one under the other
    a = "".join([view("Compass Sans", [("m", "Medium"), ("b", "Bold"), ("r", "Regular")], ("Billboards", "Transportation Wrap: Bus", "Glossy Magazines: Double Page")), view("Compass Serif", [("s", "Regular"), ("e", "SemiBold")], ("Newspapers", "Activation Context", "Multi-Stat Containers")), view("GT Pressura Mono", [("g", "")], ("National Maps", "Call-Out Stats", "Table of Contents"))])
    return f'<div class="cg-types">{a}</div>' + table, "", ""
def color():
    """Each color is a button: it widens under the pointer, and a click copies its value."""
    tints = (("#FFFFFF", "#000"), ("#A1A3A6", "#000"), ("#231F20", "#fff"), ("#000000", "#fff"))
    return ('<div class="cg-color">' + "".join(f'<button type="button" class="cg-tint{" is-dark" if t == "#fff" else ""}" data-hex="{c}" style="background:{c};color:{t}" aria-label="Copy {c}"><span class="cg-hex">{sans(c)}</span><span class="cg-done">{sans("Copied")}</span></button>' for c, t in tints)
            + '</div><p class="cg-say" role="status"></p>', "", "")
def brand():
    return band("word", wordmark(), "ga") + band("needle", field(), "ga") + band("type", typography(), "ga") + band("color", color(), "ga")

def printed(shots):
    return f'<div class="cg-chap"><h3 aria-label="Print Design">{T(set_line("Print Design"))}</h3></div><div class="cg-art">{shots}</div>'

def versions(r, ver):  # the stats sheet, while Polina is choosing (compass_versions.py)
    import compass_versions
    v = compass_versions.figures(r, ver, "stats-list"); return f'<div class="cg-art is-versions">{v}</div>' if v else ""

def html(r, ver, shots=""):
    defs = "".join(f'<path id="cg-{k}" d="{d}"/>' for k, d in J["glyphs"].items()) + "".join(f'<path id="cg-p-{k}" d="{p["d"]}" fill-rule="evenodd"/>' for k, p in PC.items())
    links = lambda ks: "".join(f'<li><a href="#cg-{k}" aria-label="{esc(say(k))}">{T(k)}</a></li>' for k in ks)
    return f"""<section class="sec cg" aria-label="Compass Campaign Style Guide 2018">
<link rel="stylesheet" href="{r}css/compass-guide.css?v={ver}">
<h2 class="sec-h">Brand guidelines</h2>
<svg class="cg-defs" aria-hidden="true" focusable="false"><defs>{defs}</defs></svg>
<div class="cg-site">
<div class="cg-cover"><i class="cg-rule"></i><h3 aria-label="{esc(say("c1", "c2"))}">{T("c1")}{T("c2")}</h3></div>
<nav class="cg-band cg-toc" aria-label="{esc(say("toc"))}"><p class="cg-h" aria-hidden="true">{T("toc")}</p><i class="cg-rule"></i>
<div class="cg-cols"><div><p aria-hidden="true">{T("ga")}</p><ul>{links([*NEW, *(f[0] for f in FORMATS)])}</ul></div><div><p aria-hidden="true">{T("dv")}</p><ul>{links(["stats", "multi", "tables", "maps"])}</ul></div></div></nav>
{chapter("g1", "g2")}
{brand()}
{formats(r, ver)}
{chapter("d1", "d2")}
<div class="cg-flat" tabindex="0" role="group" aria-label="Compass DC, By the Numbers"><img src="{r}assets/compass/print/by-the-numbers.svg?v={ver}" width="1224" height="792" alt="Compass DC, By the Numbers. Washington, DC market share by volume: Compass 12.2%, L&amp;F 12%, TTR 11.7%, WFP 11%, Keller Williams 6.5%, Coldwell Banker 5.5%. January to September 2017 against 2016: Compass 41.8%, WFP 17.8%, Redfin 15.3%, TTR 13%, Keller Williams −3.7%, Coldwell Banker −5%, L&amp;F −5.1%. Days on market for homes priced $1.5 million and above: Compass 22, L&amp;F 47, Coldwell Banker 50, WFP 56, TTR 57." loading="lazy" decoding="async"></div>
<figure class="cg-sheet"><div class="cg-fold"><img src="{r}assets/compass/print/numbers-plan.svg?v={ver}" width="1224" height="792" alt="Compass DC, By the Numbers, drawn as a building: market share as a floor plan with Compass the solid black room, days on market as an elevation, growth as a section through the ground" loading="lazy" decoding="async"></div></figure>
{band("stats", stats())}{band("multi", multi())}<figure class="cg-sheet"><div class="cg-fold"><img src="{r}assets/compass/print/stats-list.svg?v={ver}" width="1224" height="792" alt="Local Expertise with National Reach: 3 Compass offices in Back Bay, Cambridge, and Chestnut Hill; 30 locations nationwide; 90 top-producing local agents; 1,400+ agents coast to coast; $900M+ yearly sales volume in Greater Boston; $4.5B value of Compass exclusives. $7B, Our Growth. 58K, Our Homes" loading="lazy" decoding="async"></div></figure>{versions(r, ver)}{band("tables", tables())}{band("maps", maps())}
{printed(shots)}
</div>
<script src="{r}js/compass-guide.js?v={ver}" defer></script>
</section>"""
