"""Compass Campaign Style Guide 2018 (version 1), digitised: a live section on the Compass page.

Source: "Compass 2018 Campaign Style Guide_JPS_R01.pdf". Everything here is on a page of that book; add nothing that is not.
Its body copy is placeholder Latin and its contents page has no numbers, so neither is shown, and there are no written rules to quote.
Lettering is outlines taken from the book (Compass Sans, Compass Serif, GT Pressura Mono), never a web font. The ads are redrawn as
vector: every dash sits at the place and angle measured from the artwork. compass_outlines.json holds the outlines and coordinates.
Added for the screen only: the data layouts are galleries, dashes turn towards the pointer, tables sort, stats and cities can be singled out (js/compass-guide.js).

    import compass_guide; compass_guide.html("../", VER)
"""
import html as _h, json, math, os
esc = _h.escape
J = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "compass_outlines.json")))
HD, PG, ADS, PC = J["head"], J["pages"], J["ads"], J["pieces"]
n = lambda v: f"{v:.1f}".rstrip("0").rstrip(".")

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
def ad(k, label):
    a = ADS[k]; L = a["L"] / 2
    d = "".join(f'M{n(x - L * math.cos(math.radians(t)))} {n(y - L * math.sin(math.radians(t)))}L{n(x + L * math.cos(math.radians(t)))} {n(y + L * math.sin(math.radians(t)))}' for x, y, t in a["segs"])
    art = ""
    for nm, b in a["place"].items():
        o = PC[nm]["o"]; s = (b[2] - b[0]) / (o[2] - o[0])
        art += f'<use href="#cg-p-{nm}" transform="translate({b[0] - o[0] * s:.2f} {b[1] - o[1] * s:.2f}) scale({s:.4f})"/>'
    return (f'<svg class="cg-ad is-{k}" viewBox="0 0 {a["w"]} {a["h"]}" style="--r:{a["w"] / a["h"]:.4f}" role="img" aria-label="{esc(label)}">'
            f'<path class="cg-dash" d="{d}" stroke-width="{a["B"]}"/>{art}</svg>')
LINE = "Compass. America’s most innovative real estate company has arrived."
FORMATS = [("billboards", ["billboards"], "", 0), ("newspapers", ["print"], "Full page ad in the Chicago Tribune", 2000),
           ("banners", ["b300", "b600", "b728", "b970"], "Banner on a news site, on a tablet", 2000), ("single", ["print"], "", 0),
           ("double", ["double"], "Open magazine with the double page ad", 2000), ("bus", ["bus"], "Bus with the ad along its side", 1080)]

def drawing(r):  # the billboard as a line drawing, in place of its photograph (compass_axo.py)
    d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets/compass/guide/axo.json")))["billboard"]
    return f'<div class="cg-axo"><img src="{r}assets/compass/guide/axo-billboard.svg" width="{d["w"]}" height="{d["h"]}" alt="Line drawing of the billboard seen from below: two square boards with the dash pattern on a mesh screen, a building behind" loading="lazy" decoding="async"></div>'

def formats(r):
    tabs = "".join(f'<button type="button" role="tab" id="cg-tab-{k}" aria-controls="cg-{k}" aria-selected="{"true" if i == 0 else "false"}" aria-label="{esc(say(k))}">{T(k)}</button>' for i, (k, *_) in enumerate(FORMATS))
    out = ""
    for k, ads, alt, big in FORMATS:
        pic = ""
        if alt:
            p = f"{r}assets/compass/guide/{k}"
            ss = f'{p}-1080.webp 1080w' + (f', {p}-2000.webp 2000w' if big == 2000 else "")
            pic = f'<img class="cg-photo" src="{p}-1080.webp" srcset="{ss}" sizes="(max-width: 1500px) 96vw, 1440px" width="1080" height="700" alt="{esc(alt)}" loading="lazy" decoding="async">'
        arts = "".join(ad(a, LINE) for a in ads)
        out += f'<div class="cg-panel" role="tabpanel" id="cg-{k}" aria-labelledby="cg-tab-{k}"><div class="cg-stage{" is-set" if len(ads) > 1 else ""}">{arts}</div>{pic}{drawing(r) if k == "billboards" else ""}</div>'
    tones = '<div class="cg-tones" role="group" aria-label="Version"><button type="button" class="is-white" data-tone="white" aria-pressed="true" aria-label="White version"></button><button type="button" class="is-black" data-tone="black" aria-pressed="false" aria-label="Black version"></button></div>'
    return f'<div class="cg-band cg-formats" data-tone="white"><p class="cg-kick" aria-hidden="true">{T("ga")}</p><div class="cg-pick"><div class="cg-tabs" role="tablist" aria-label="Formats">{tabs}</div>{tones}</div>{out}</div>'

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
    # the count stands next to the title, the arrows at the end of the same line
    ct = "".join(f'<span role="img" aria-label="{i} of {N}">{T(set_line(f"{i} of {N}"))}</span>' for i in range(1, N + 1))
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

def num(t):
    t = t.replace("$", "").replace(",", "")
    try: return float(t)
    except ValueError: return -1
def table(pg, wide):
    p = PG[pg]; ts = p["text"]; hy = 260.39 if wide else 284.28
    top = [t for t in ts if t["y"] < hy - 5 or t["v"]]; heads = [t for t in ts if abs(t["y"] - hy) < 1 and not t["v"]]
    body = {}
    for t in ts:
        if t["y"] > hy + 5 and not t["v"]: body.setdefault(t["y"], []).append(t)
    ys = sorted(body); mids = [(h["x"] + h["r"]) / 2 for h in heads]; out = ""
    for y in ys:
        cell = {}
        for t in body[y]: cell[min(range(len(mids)), key=lambda i: abs(mids[i] - (t["x"] + t["r"]) / 2))] = t["t"]
        vals = [cell.get(i, "") for i in range(len(heads))]
        v = [x if heads[i]["t"] in ("Stat", "Address") else num(x) for i, x in enumerate(vals)]
        lab = ", ".join(f'{heads[i]["t"]} {x}' for i, x in enumerate(vals))
        out += f'<g class="cg-g cg-row" data-y="{y}" data-v="{esc(json.dumps(v))}" role="img" aria-label="{esc(lab)}"><rect class="cg-hit" x="{heads[0]["x"] - 20}" y="{y - 11}" width="300" height="{ys[1] - ys[0]:.1f}"/>' + "".join(map(put, body[y])) + "</g>"
    hs = "".join(f'<g class="cg-sort" data-i="{i}" tabindex="0" role="button" aria-label="Sort by {esc(h["t"])}"><rect class="cg-hit" x="{h["x"] - 7}" y="{h["y"] - 13}" width="{h["r"] - h["x"] + 14:.1f}" height="19"/>{put(h)}<path class="cg-u" d="M{h["x"]} {h["y"] + 3.2}H{h["r"]}"/></g>' for i, h in enumerate(heads))
    lines = "".join(s["d"] for s in p["shapes"])
    grid = f'<path class="cg-l" d="{lines}" stroke-width=".25"/>' if lines else ""
    s = svg(box(ts, p["shapes"]), grid + "".join(map(put, top)) + hs + out, 2.7, "is-table" + (" is-wide" if wide else ""))
    return f'<div class="cg-scroll" tabindex="0">{s}</div>' if wide else s
def tables():
    p = PG["37"]; ts = p["text"]; g = ""
    for i in range(0, len(ts)):
        if ts[i]["s"] != 9: continue
        g += grp(f"h{i}", [t for t in ts if t["x"] == ts[i]["x"] and 0 <= t["y"] - ts[i]["y"] < 25], [])
    return picker("tables", [table("35", True), table("36", False), svg(box(ts, p["shapes"]), "".join(map(draw, p["shapes"])) + g, 2)])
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

def band(key, inner, kick="dv"):
    inner, count, arrows = inner if isinstance(inner, tuple) else (inner, "", "")
    return f'<div class="cg-band" id="cg-{key}"><p class="cg-kick" aria-hidden="true">{T(kick)}</p><div class="cg-head"><div class="cg-name"><h3 class="cg-h" aria-label="{esc(say(key))}">{T(key)}</h3>{count}</div>{arrows}</div><i class="cg-rule"></i>{inner}</div>'
def chapter(*keys): return f'<div class="cg-chap"><h3 aria-label="{esc(say(*keys))}">{"".join(T(k) for k in keys)}</h3></div>'

def set_line(t):
    """a new line in the book's Compass Sans, spaced with the advances measured from its own headings"""
    adv = {}
    for l in HD.values():
        for (a, x), (_, y) in zip(l["g"], l["g"][1:]): adv[a] = min(adv.get(a, 9999), y - x)  # the smallest one has no word space in it
    adv["m66"] = 330  # the f is only ever measured before a word space
    x, g = 0, []
    for c in t:
        k = f"m{ord(c):x}"
        if c == " ": x += 260; continue
        g.append([k, x]); x += adv.get(k, 560)
    return {"t": t, "x": 0, "y": 0, "r": x, "s": 1000, "w": False, "v": 0, "g": g}

def art(shots):
    ls = [set_line("Art"), set_line("Direction")]
    return f'<div class="cg-chap"><h3 aria-label="Art Direction">{"".join(T(l) for l in ls)}</h3></div><div class="cg-art">{shots}</div>'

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
<div class="cg-cols"><div><p aria-hidden="true">{T("ga")}</p><ul>{links([f[0] for f in FORMATS])}</ul></div><div><p aria-hidden="true">{T("dv")}</p><ul>{links(["stats", "multi", "tables", "maps"])}</ul></div></div></nav>
{chapter("g1", "g2")}
{formats(r)}
{chapter("d1", "d2")}
<div class="cg-flat" tabindex="0" role="group" aria-label="Compass DC, By the Numbers"><img src="{r}assets/compass/print/by-the-numbers.svg?v={ver}" width="1224" height="792" alt="Compass DC, By the Numbers. Washington, DC market share by volume: Compass 12.2%, L&amp;F 12%, TTR 11.7%, WFP 11%, Keller Williams 6.5%, Coldwell Banker 5.5%. January to September 2017 against 2016: Compass 41.8%, WFP 17.8%, Redfin 15.3%, TTR 13%, Keller Williams −3.7%, Coldwell Banker −5%, L&amp;F −5.1%. Days on market for homes priced $1.5 million and above: Compass 22, L&amp;F 47, Coldwell Banker 50, WFP 56, TTR 57." loading="lazy" decoding="async"></div>
<figure class="cg-sheet"><div class="cg-fold"><img src="{r}assets/compass/print/numbers-plan.svg?v={ver}" width="1224" height="792" alt="Compass DC, By the Numbers, drawn as a building: market share as a floor plan with Compass the solid black room, days on market as an elevation, growth as a section through the ground" loading="lazy" decoding="async"></div></figure>
{band("stats", stats())}{band("multi", multi())}<figure class="cg-sheet"><div class="cg-fold"><img src="{r}assets/compass/print/stats-list.svg?v={ver}" width="1224" height="792" alt="Local Expertise with National Reach: 3 Compass offices in Back Bay, Cambridge, and Chestnut Hill; 30 locations nationwide; 90 top-producing local agents; 1,400+ agents coast to coast; $900M+ yearly sales volume in Greater Boston; $4.5B value of Compass exclusives. $7B, Our Growth. 58K, Our Homes" loading="lazy" decoding="async"></div></figure>{band("tables", tables())}{band("maps", maps())}
{art(shots)}
</div>
<script src="{r}js/compass-guide.js?v={ver}" defer></script>
</section>"""
