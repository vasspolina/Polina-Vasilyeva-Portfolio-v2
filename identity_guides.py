"""Live brand guidelines for seven identities that used to be flat pictures: Körber, The Wall Street Journal,
Pratt Shows, Lenka Ilic, the Yale Literature Paper, Sarah Crowner and Willow and Wu.

Each one is a run of full-screen panels on the project page. A panel carries its ground and ink (data-tone,
data-ink) and js/site.js turns the whole page to them as it passes, so the page wears the identity while its
guidelines are read. Every guide has its own layout, motion and way of annotating, taken from the work itself.
Lettering and forms are traced from the originals (identity_trace.py); wording is only what the work, its design
library and its captions already say.

    import identity_guides; identity_guides.html("wsj", "../", VER)
"""
import html as _h, json, os, re
esc = _h.escape
HERE = os.path.dirname(os.path.abspath(__file__))
S = json.load(open(os.path.join(HERE, "identity_shapes.json")))

def svg(o, cls="", label=""):
    a = f'role="img" aria-label="{esc(label)}"' if label else 'aria-hidden="true"'
    return f'<svg class="{cls}" viewBox="0 0 {o["w"]} {o["h"]}" {a}><path fill="currentColor" fill-rule="evenodd" d="{o["d"]}"/></svg>'
def pieces(o, cls="", label="", tag="ig-l"):
    a = f'role="img" aria-label="{esc(label)}"' if label else 'aria-hidden="true"'
    p = "".join(f'<g transform="translate({q["x"]} {q["y"]})"><path class="{tag}" style="--i:{i}" fill="currentColor" fill-rule="evenodd" d="{q["d"]}"/></g>' for i, q in enumerate(sorted(o["p"], key=lambda q: (round((q["y"] + q["h"]) / o["h"] * 4), q["x"])) if cls == "is-read" else o["p"]))
    return f'<svg class="{cls}" viewBox="0 0 {o["w"]} {o["h"]}" {a}>{p}</svg>'
def panel(cls, tone, ink, inner, notes=(), attrs=""):
    """notes: (corner, text). Corners: tl, tr, bl, br, b."""
    n = "".join(f'<p class="ip-n is-{c}">{t if t.startswith("<") else esc(t)}</p>' for c, t in notes)
    return f'<div class="ip {cls}" data-tone="{tone}" data-ink="{ink}" style="--b:{tone};--f:{ink}" {attrs}>{inner}{n}</div>'
def swatches(cols, cls=""):
    lum = lambda h: sum(int(h[i:i+2], 16)*k for i, k in ((1, .299), (3, .587), (5, .114)))
    return f'<div class="ip-cols {cls}">' + "".join(
        f'<button type="button" class="ip-col" style="background:{h};color:{"#000" if lum(h) > 140 else "#fff"}" data-copy="{h}" aria-label="Copy {h}"><span>{esc(n)}</span><span>{h}</span></button>' for n, h in cols) + '</div>'

# ---------------------------------------------------------------- The Wall Street Journal
def wsj(r):
    w = S["wsj"]; OX, RED, G, Y, D = "#701900", "#FF3601", "#16A076", "#F4F501", "#2F2F2F"
    mast = svg(w["word"], "ws-mast", "The Wall Street Journal")
    dol = w["price"]["1"]["p"]; dol = min(dol, key=lambda q: q["w"]*q["h"])
    field = "".join(f'<use href="#ws-d" x="{c*62+14}" y="{l*128+16}" style="--i:{c+l*2}"/>' for l in range(8) for c in range(18))
    one = panel("ws-one", OX, "#FFFFFF", f'{mast}<div class="ws-sq"><svg viewBox="0 0 1144 1040" aria-hidden="true"><defs><symbol id="ws-d" viewBox="0 0 {dol["w"]} {dol["h"]}" width="58" height="104" preserveAspectRatio="none"><path d="{dol["d"]}" fill-rule="evenodd"/></symbol></defs><g class="ws-field" fill="{OX}">{field}</g></svg>{svg(w["1"], "ws-fig", "$1")}</div>',
                [("b", "One dollar, offer on dollar field")])
    four = panel("ws-four", G, "#FFFFFF", f'{mast}<div class="ws-roll" data-roll>{svg(w["4"], "ws-fig is-on", "$4")}{svg(w["6"], "ws-fig", "$6")}</div>'
                 f'<div class="ws-under"><p class="is-on">WSJ Digital</p><p>WSJ Digital Bundle</p></div>', [("b", "Price as picture")])
    data = panel("ws-data", RED, "#FFFFFF", f'<div class="ws-bits" data-bits aria-hidden="true"><svg hidden><symbol id="ws-0" viewBox="0 0 {w["b0"]["w"]} 1000"><path d="{w["b0"]["d"]}" fill-rule="evenodd"/></symbol><symbol id="ws-1" viewBox="0 0 {w["b1"]["w"]} 1000"><path d="{w["b1"]["d"]}" fill-rule="evenodd"/></symbol></svg></div>',
                 [("b", "Real Time Data, binary field")])
    ti = [("opin", "Listen To Opinions", G, "#000000"), ("crit", "Get Critical Perspective", Y, G), ("learn", "Learn and Stay Informed", D, "#FFFFFF"),
          ("news", "What’s News", G, "#FFFFFF"), ("tech", "Tech News Briefing", OX, RED), ("future", "WSJ’s The Future of Everything", Y, "#000000")]
    shows = panel("ws-shows", G, "#000000", f'{mast}<div class="ws-titles">' + "".join(f'<div class="ws-t{" is-on" if i == 0 else ""}">{svg(w[k], "", t)}</div>' for i, (k, t, _, _) in enumerate(ti)) + '</div>'
                  + '<div class="ws-tabs" role="group" aria-label="Podcast titles">' + "".join(f'<button type="button" data-t="{a}" data-k="{b}" aria-pressed="{"true" if i == 0 else "false"}">{esc(t)}</button>' for i, (_, t, a, b) in enumerate(ti)) + '</div>',
                  [], "data-shows")
    pod = panel("ws-pod", OX, RED, f'<div class="ws-scatter" data-scatter>{pieces(w["pod"], "", "Podcasts")}{svg(w["wsj"], "ws-mid")}</div>', [("b", "Podcasts, display lockup")])
    chal = panel("ws-chal", OX, RED, f'<div class="ws-duo"><div class="ws-habits">{svg(w["habits"], "", "Healthy Habits")}</div><div class="ws-heap" data-drop>{pieces(w["chal"], "", "Challenge")}</div></div>',
                 [("b", "Healthy Habits, course unit")])
    esc_ = panel("ws-face", "#FFFFFF", "#000000", f'{svg(w["list"], "ws-list", "Listen To WSJ Podcasts")}{swatches([("", c) for c in (OX, RED, G, Y, D, "#FFFFFF")])}', [])
    return "Brand guidelines", one + four + data + shows + pod + chal + esc_

# ---------------------------------------------------------------- Körber
def koerber(r):
    raw = re.search(r' d="([^"]+)"', open(os.path.join(HERE, "prototypes/koerber/img/logo.svg")).read()).group(1)
    subs = re.findall(r"M[^M]+", raw); word = "".join(subs[:2] + subs[4:]); rings = subs[2] + subs[3]
    def logo(cls=""): return f'<svg class="ko-logo {cls}" viewBox="0 0 330 192.57" role="img" aria-label="Körber"><g fill="currentColor"><path class="ko-ring" d="{rings}"/><path class="ko-word" d="{word}"/></g></svg>'
    modes = [("Light", "#FBFAF9", "#00050D"), ("Mid", "#F0EEEA", "#00050D"), ("White", "#FFFFFF", "#00050D"), ("Blue", "#0060FF", "#FFFFFF"), ("Dark", "#00050D", "#FFFFFF")]
    sem = [("surface/default", ("warm-grey/0", "#FBFAF9"), ("warm-grey/200", "#F0EEEA"), ("neutral/0", "#FFFFFF"), ("blue/500", "#0060FF"), ("neutral/1000", "#00050D")),
           ("text/default", ("neutral/1000", "#00050D"), ("neutral/1000", "#00050D"), ("neutral/1000", "#00050D"), ("neutral/0", "#FFFFFF"), ("warm-grey/0", "#FBFAF9")),
           ("action/primary", ("blue/500", "#0060FF"), ("blue/500", "#0060FF"), ("blue/500", "#0060FF"), ("neutral/0", "#FFFFFF"), ("neutral/0", "#FFFFFF")),
           ("action/strong", ("blue/600", "#004CCC"), ("blue/600", "#004CCC"), ("blue/600", "#004CCC"), ("neutral/0", "#FFFFFF"), ("neutral/0", "#FFFFFF")),
           ("focus", ("blue/800", "#002666"), ("blue/800", "#002666"), ("blue/800", "#002666"), ("blue/200", "#CCDFFF"), ("blue/400", "#4C8FFF")),
           ("alert", ("red/500", "#D93025"), ("red/500", "#D93025"), ("red/500", "#D93025"), ("#ff9a9a", "#FF9A9A"), ("#ff9a9a", "#FF9A9A"))]
    rows = "".join(f'<li data-v="{esc(json.dumps([list(v) for v in x[1:]]))}"><span>{x[0]}</span><i style="background:{x[4][1]}"></i><b>{x[4][0]}</b></li>' for x in sem)
    one = panel("ko-mode", "#0060FF", "#FFFFFF", f'{logo("is-big")}<div class="ko-side"><p class="ko-lab">Semantic</p><ul class="ko-sem">{rows}</ul></div>'
                '<div class="ko-tabs" role="group" aria-label="Mode">' + "".join(f'<button type="button" data-t="{a}" data-k="{b}" aria-pressed="{"true" if n == "Blue" else "false"}">{n}</button>' for n, a, b in modes) + '</div>', [], "data-modes")
    ramps = [("Blue", [("100", "E5EFFF"), ("200", "CCDFFF"), ("400", "4C8FFF"), ("500", "0060FF"), ("600", "004CCC"), ("800", "002666"), ("900", "001C4C")]),
             ("Warm grey", [("0", "FBFAF9"), ("100", "F5F3F1"), ("200", "F0EEEA"), ("300", "E6E2DC"), ("500", "BFB8AF"), ("800", "5C5A58"), ("900", "454342")]),
             ("Neutral", [("0", "FFFFFF"), ("100", "F2F2F2"), ("200", "D8D9DA"), ("400", "B2B4B6"), ("500", "7F8286"), ("700", "4C5055"), ("900", "191E25"), ("1000", "00050D")]),
             ("Accent", [("yellow/300", "FFEB6D"), ("yellow/500", "FFE32F"), ("orange/300", "FEC037"), ("orange/500", "FE8623"), ("red/500", "D93025"), ("purple/500", "9747FF"), ("blue/highlight", "91BFFA")])]
    lum = lambda h: int(h[:2], 16)*.299 + int(h[2:4], 16)*.587 + int(h[4:], 16)*.114
    col = panel("ko-color", "#FFFFFF", "#00050D", '<p class="ko-lab">Colour</p><div class="ko-ramps">' + "".join(
        f'<div class="ko-ramp"><b>{n}</b>' + "".join(f'<button type="button" data-copy="#{h}" aria-label="Copy #{h}" style="--i:{i};background:#{h};color:{"#00050D" if lum(h) > 130 else "#fff"}"><span>{k}</span><span>{h}</span></button>' for i, (k, h) in enumerate(c)) + '</div>' for n, c in ramps) + '</div>')
    ty = [("Display", 80, "1.2", "Shaping tomorrow", ""), ("Headline 1", 56, "1.1", "Transforming industries", ""), ("Headline 2", 48, "1.1", "Seamless solutions", ""), ("Title", 32, "1.2", "Our ecosystem approach", ""),
          ("Subtitle", 24, "1.4", "Future-focused thinking", ""), ("Body", 20, "1.5", "We turn bold ideas into impact.", "is-body"), ("Label", 12, "1.5", "DRIVING IMPACT TODAY", "is-mono")]
    typ = panel("ko-type", "#FBFAF9", "#00050D", '<p class="ko-lab">Typography</p><div class="ko-lines">' + "".join(
        f'<div class="{c}" style="--s:{s};--lh:{lh}"><span>{n}</span><p><i>{esc(t)}</i></p><span>{s} / {lh}</span></div>' for n, s, lh, t, c in ty) + '</div>')
    ar = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M2.500 8h11M9 3.500 13.500 8 9 12.500"/></svg>'; al = ar.replace("<path", '<path transform="rotate(180 8 8)"')
    kinds = [("Primary", "p", f"View all {ar}"), ("Hero", "h", f"See solutions <i>{ar}</i>"), ("Outlined", "o", f"Explore {ar}"), ("On colour", "c", f"Get in touch {ar}")]
    btn = panel("ko-btn", "#FBFAF9", "#00050D", '<p class="ko-lab">Buttons</p><div class="ko-kit">' + "<span></span>" + "".join(f"<span>{s}</span>" for s in ("Enabled", "Hovered", "Focused", "Pressed", "Disabled"))
                + "".join(f"<span>{n}</span>" + "".join(f'<span><button type="button" class="kb kb-{k} is-{s}"{" disabled" if s == "disabled" else ""}{"" if s == "live" else " tabindex=-1"}>{t}</button></span>' for s in ("live", "hover", "focus", "press", "disabled")) for n, k, t in kinds)
                + "<span>Icon</span>" + "".join(f'<span><button type="button" class="kb kb-i is-{s}" aria-label="Previous"{" disabled" if s == "disabled" else ""}{"" if s == "live" else " tabindex=-1"}>{al}</button><button type="button" class="kb kb-i is-{s}" aria-label="Next"{" disabled" if s == "disabled" else ""}{"" if s == "live" else " tabindex=-1"}>{ar}</button></span>' for s in ("live", "hover", "focus", "press", "disabled")) + '</div>')
    sh = "".join(f'<figure><i style="--r:{v}"></i><figcaption>{n}</figcaption></figure>' for n, v in (("XS · 4", "4px"), ("S · 8", "8px"), ("M · 20", "20px"), ("L · 32", "32px"), ("XL · 40", "40px"), ("Full · pill", "999px")))
    sp = "".join(f'<i style="--v:{v}"><span>{v}</span></i>' for v in (4, 8, 16, 20, 24, 32, 40, 48, 64, 80))
    fnd = panel("ko-fnd", "#0060FF", "#FFFFFF", f"""<div class="ko-f is-shape"><p class="ko-lab">Shape</p><div class="ko-shapes">{sh}</div></div>
<div class="ko-f is-motion"><p class="ko-lab">Motion</p><svg viewBox="-8 -10 416 220" aria-hidden="true"><path pathLength="1" d="M0 200C160 200 80 0 400 0"/><circle r="9"/></svg><p>cubic-bezier(.4, 0, .2, 1) · 150ms buttons · 300ms cards</p></div>
<div class="ko-f is-grid"><p class="ko-lab">Grid · 4 to 12 columns</p><div class="ko-cols" data-n="4">{"<i></i>" * 12}</div><div class="ko-bps">{"".join(f'<button type="button" data-n="{n}" aria-pressed="{"true" if b == 375 else "false"}">{b}</button>' for b, n in ((375, 4), (600, 8), (768, 8), (1100, 12), (1440, 12), (1600, 12)))}</div></div>
<div class="ko-f is-space"><p class="ko-lab">Spacing</p><div class="ko-bars">{sp}</div></div>""")
    return "Design library", one + col + typ + btn + fnd

# ---------------------------------------------------------------- Pratt Shows
def pratt_glyph(ch, i=0):   # the black line is 12 units; a letter with extra weight carries it in its stroke
    if ch == " ": return '<i class="pr-sp"></i>'
    w, d, e, *y = S["pratt"]["abc"][ch]; pre = f'<svg viewBox="-24 -24 {w+48} 748" style="--w:{w+48};--i:{i}" aria-hidden="true"><path '
    at = f'fill-rule="evenodd" d="{d}"' + (f' transform="translate(0 {y[0]})"' if y else "")
    return pre + (f'{at} stroke="#000" stroke-width="{e+12:g}"/><path {at} fill="currentColor" stroke="currentColor" stroke-width="{e-12:g}"/></svg>' if e else f'{at} fill="currentColor" stroke="#000" stroke-width="12"/></svg>')
def pratt(r):
    p = S["pratt"]; W, H = p["w"], p["h"]
    let = "".join(f'<g{" clip-path=" + chr(34) + "url(#pr-cut)" + chr(34) if q.get("cut") else ""}><g transform="translate({q["x"]} {q["y"]})"><path class="ig-l" style="--i:{i}" fill-rule="evenodd" d="{q["d"]}"/></g></g>' for i, q in enumerate(p["let"]))
    def small(o, x, y, w): k = w/o["w"]; return f'<path transform="translate({x} {y}) scale({k:.4f})" fill-rule="evenodd" d="{o["d"]}"/>'
    sets = [("#CCDFDB", "#FFFFFF", "#FFFF00", "Pratt Shows Spring 2018, postcard"), ("#B2B3B7", "#CCDFDB", "#FFFFFF", "White on grey"), ("#FDDCE3", "#CCDFDB", "#B2B3B7", "Grey on pink")]
    tabs = "".join(f'<button type="button" data-t="{a}" data-form="{b}" data-let="{c}" data-cap="{esc(t)}" aria-pressed="{"true" if i == 0 else "false"}" aria-label="{esc(t)}"><i style="background:{a}"></i><i style="background:{b}"></i><i style="background:{c}"></i></button>' for i, (a, b, c, t) in enumerate(sets))
    one = panel("pr-lock", "#CCDFDB", "#000000", f'<svg class="pr-svg" viewBox="-4 -4 {W+8} {H+8}" role="img" aria-label="Spring 2018, Pratt Shows" style="--form:#fff;--let:#FFFF00"><defs><clipPath id="pr-cut"><path d="{p["blob"]}"/></clipPath></defs><path class="pr-form is-fill" d="{p["blob"]}"/><g class="pr-let">{let}</g><path class="pr-form is-line" pathLength="1" d="{p["blob"]}"/>{small(p["spring"], 555.23, 31.98, 486.7)}{small(p["logo"], 1398.78, 816.38, 171.15)}</svg>'
                f'<div class="pr-tabs" role="group" aria-label="Colourways">{tabs}</div>', [("br", "<span data-cap>Pratt Shows Spring 2018, postcard</span>")], "data-pratt")
    pics = [("prototypes/pratt/img/painting-rect.webp", ""), ("prototypes/pratt/img/msaud-model.webp", "")]
    win = panel("pr-win", "#FFFF00", "#000000", f'<svg class="pr-svg" viewBox="-4 -4 {W+8} {H+8}" role="img" aria-label="The form as a window over student work"><defs><clipPath id="pr-clip"><path d="{p["blob"]}"/></clipPath></defs><g clip-path="url(#pr-clip)" data-cycle>'
                + "".join(f'<image class="{"is-on" if i == 0 else ""}" href="{r}{f}" width="{W}" height="{H}" preserveAspectRatio="xMidYMid slice"/>' for i, (f, _) in enumerate(pics)) + f'</g><path class="pr-form is-line" pathLength="1" d="{p["blob"]}"/></svg>')
    # a specimen as a type foundry sets one: the shows' own titles (prototypes/pratt), each across the whole width, so the size falls line by line
    lines = ["PRATT SHOWS", "SPRING 2018", "BOILING POINT", "ARCHITECTURE UNDERGRADUATE", "ARCHITECTURE AND URBAN DESIGN MSAUD"]
    units = [sum(374 if c == " " else p["abc"][c][0] + 48 for c in t) / 748 for t in lines]   # a line's width in letter heights
    row = lambda t, u: (f'<div class="pr-lab" aria-hidden="true"><span>Pratt Shows</span><span class="pr-px"></span></div><p style="--u:{u:.3f}">' + "".join(pratt_glyph(c, i) for i, c in enumerate(t)) + "</p>")
    face = panel("pr-face", "#FDDCE3", "#000000", f'<div class="pr-lines" role="img" aria-label="Pratt Shows lettering: {esc(", ".join(lines))}" style="--sum:{sum(1 / u for u in units):.4f}">' + "".join(row(t, u) for t, u in zip(lines, units)) + "</div>")
    return "Brand guidelines", f'<style>@font-face{{font-family:"Pratt Shows";src:url("{r}prototypes/pratt/pratt-shows.woff2") format("woff2");font-display:block}}</style>' + one + win + face

# ---------------------------------------------------------------- Lenka Ilic: no captions on this page
# The debossed mark, measured. The artwork (drop07) is 3376 x 3600 px, the inside face of the 12 x 12 x 12 in Stand less its two
# 3/8 in sides (11.25 x 12 in) at 300 px to the inch. Every number below is read off it, in those pixels.
LE_W, LE_H, LE_X, LE_R, LE_T, LE_B = 3376, 3600, 350, 2789, 352, 1120   # face; the mark's left, right, top, bottom
LE_LINES = [("Conscious Stand by Lenka Ilic", 180.8, 482), ("MADE FROM RECYCLED ALUMINUM IN THE US", 98.8, 600), ("23/05/2024", 98.8, 712), ("SN 25886", 98.8, 1119)]  # text, size, baseline
LE_SIGN = (348, 753, 730, 239)
def le_mark(sign):
    x, y, w, h = LE_SIGN
    t = "".join(f'<text x="341.7" y="{b}" font-size="{z}">{esc(c)}</text>' for c, z, b in LE_LINES)
    return f'{t}<svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="0 0 {sign["w"]} {sign["h"]}" preserveAspectRatio="none"><path fill="currentColor" fill-rule="evenodd" d="{sign["d"]}"/></svg>'
def le_dim(x1, y1, x2, y2, text, side=1):
    """a dimension line with end ticks; side puts the figure on one side of it or the other"""
    v = x1 == x2
    tk = "".join(f'M{x-34} {y}H{x+34}' if v else f'M{x} {y-34}V{y+34}' for x, y in ((x1, y1), (x2, y2)))
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    lab = f'<text class="le-n" x="{mx + side * 60}" y="{my}" dy=".35em" text-anchor="{"start" if side > 0 else "end"}">{text}</text>' if v else \
          f'<text class="le-n" x="{mx}" y="{my + (150 if side > 0 else -60)}" text-anchor="middle">{text}</text>'
    return f'<path class="le-l" d="M{x1} {y1}L{x2} {y2}{tk}"/>{lab}'
def le_in(px): return f"{px / 300:.2f}″"
def le_stand(sign):
    """the Stand on its side, open to the viewer, drawn to the same scale as the mark inside it"""
    from math import sin, cos, radians
    a, p, k, t = radians(25), radians(33), 100, .375
    P = lambda x, y, z: (k * (x * cos(a) - z * sin(a)), k * (-y * cos(p) + (x * sin(a) + z * cos(a)) * sin(p)))
    face = lambda c, *q: f'<path class="le-f {c}" d="M' + "L".join("%.1f %.1f" % P(*v) for v in q) + 'Z"/>'
    o, D = P(t, 12, t), 12 - t
    m = "matrix(%.5f %.5f 0 %.5f %.2f %.2f)" % (k * cos(a) / 300, k * sin(a) * sin(p) / 300, k * cos(p) / 300, *o)
    def lab(q, dx, dy, s, an="middle"):
        x, y = P(*q); return f'<text class="le-n" x="{x + dx:.0f}" y="{y + dy:.0f}" text-anchor="{an}">{s}</text>'
    return ('<svg class="le-stand" viewBox="-560 -1120 1840 2110" role="img" aria-label="The Stand, 12 by 12 by 12 inches, with the mark at the top left of its inside face">'
            + face("", (t, 0, t), (D, 0, t), (D, 12, t), (t, 12, t)) + f'<g transform="{m}">{le_mark(sign)}</g>'
            + face("is-side", (t, 0, t), (t, 0, 12), (t, 12, 12), (t, 12, t)) + face("", (0, 0, 12), (t, 0, 12), (t, 12, 12), (0, 12, 12))
            + face("is-side", (12, 0, 0), (12, 0, 12), (12, 12, 12), (12, 12, 0)) + face("", (D, 0, 12), (12, 0, 12), (12, 12, 12), (D, 12, 12))
            + face("", (0, 12, 0), (12, 12, 0), (12, 12, 12), (D, 12, 12), (D, 12, t), (t, 12, t), (t, 12, 12), (0, 12, 12))
            + lab((6, 12, 0), 20, -50, "12″") + lab((0, 12, 6), -40, -20, "12″", "end") + lab((12, 6, 0), 40, 20, "12″", "start") + lab((D, 0, 12), 0, 90, "⅜″") + '</svg>')
LE_PIECES = {"stand": (12, 12, 48, "mark", "Conscious Stand"), "bench": (36, 18, 96, "mark-bench", "Conscious Bench")}   # length, height, eye distance, stamp, name
def le_front(piece="stand", attrs='class="le-front"', pitch=40.9):
    """a piece lying on its side, hairline on white, through a real camera aimed at its middle: every edge, and the stamp on
    the inside face, is projected from the same eye. The pitch is solved from the studio photograph of the Stand (drop17).
    Sizes from the spec sheets: Stand 12 x 12 x 12 in, Bench 36 x 12 x 18 in, both of 3/8 in sheet."""
    from math import sin, cos, radians
    L, H, dist, key, name = LE_PIECES[piece]
    t, D, i = .375, L - .375, .08   # sheet thickness, the far leg, the inset of the strip on the leg ends, equal on all four sides
    cp, sp = cos(radians(pitch)), sin(radians(pitch))
    def P(x, y, z):
        x, y, z = x - L / 2, y - 6, z - H / 2
        y, z = y * cp - z * sp, y * sp + z * cp
        return 100 * dist * x / (dist - z), -100 * dist * y / (dist - z)
    pts = []
    def face(*q):
        v = [P(*p) for p in q]; pts.extend(v)
        return '<path class="le-h" d="M' + "L".join("%.1f %.1f" % p for p in v) + 'Z"/>'
    nums = lambda m: " ".join("%.2f %.2f" % P(t + float(x) / 300, 12 - float(y) / 300, t) for x, y in re.findall(r"(-?[\d.]+) (-?[\d.]+)", m[0]))
    mark = re.sub(r"-?[\d.]+ -?[\d.]+(?: -?[\d.]+ -?[\d.]+)*", nums, S["lenka"][key])
    end = lambda a, b: face((a, 12, H), (b, 12, H), (b, 0, H), (a, 0, H)) + face((a + i, 12 - i, H), (b - i, 12 - i, H), (b - i, i, H), (a + i, i, H))
    body = (face((t, 12, t), (D, 12, t), (D, 0, t), (t, 0, t)) + f'<path fill-rule="evenodd" d="{mark}"/>'
            + face((t, 12, t), (t, 12, H), (t, 0, H), (t, 0, t)) + face((D, 12, H), (D, 12, t), (D, 0, t), (D, 0, H)) + end(0, t) + end(D, L)
            + face((0, 12, 0), (L, 12, 0), (L, 12, H), (D, 12, H), (D, 12, t), (t, 12, t), (t, 12, H), (0, 12, H)))
    xs, ys = zip(*pts)
    return (f'<svg {attrs} viewBox="{min(xs) - 10:.0f} {min(ys) - 10:.0f} {max(xs) - min(xs) + 20:.0f} {max(ys) - min(ys) + 20:.0f}" role="img" '
            f'aria-label="Line drawing of the {name} on its side, with the stamp on its inside face">{body}</svg>')
# The identity on the page and on paper, read off the website (prototypes/lenka-ilic/site.css): one weight of Roobert, two sizes,
# rank by indent and by grey and blue. Wording is the site's own; sizes are the 1936 px and 360 px design frames'.
LE_NAV = [(0, "Lenka Ilic", "is-brand"), (0, "Conscious Object", ""), (1, "Desk", "is-on"), (1, "Sideboard", ""), (1, "Bed Platform", ""), (1, "Console", ""), (1, "Bench", ""),
          (1, "Table 1", ""), (1, "Table 2", ""), (1, "Stand", ""), (2, "Philosophy & bio", ""), (2, "Life Cycle", ""), (3, "Contact", "")]
LE_COLS = [("Ink", "#000000"), ("Grey", "#757575"), ("Line", "#8A8A8A"), ("Blue", "#1467F5"), ("White", "#FFFFFF")]
LE_TYPE = [("le-t-word", "Lenka Ilic", "213 px", "39.6 px", "0.78", "−0.019 em", "#757575"),
           ("le-t-big is-grey", "Conscious Object", "37.5 px", "23.4 px", "1.08", "0", "#757575"),
           ("le-t-big", "Every piece is unique and is embossed with a unique serial number.", "37.5 px", "23.4 px", "1.075", "0", "#000000"),
           ("le-t-big is-blue", "Download catalog as PDF", "37.5 px", "23.4 px", "1.075", "0", "#1467F5"),
           ("le-t-small", "Price available upon request.", "22 px", "17.55 px", "1", "0", "#000000")]
def le_brand():
    W, B = "#FFFFFF", "#000000"
    word = panel("le-word", W, B, '<p class="le-w" role="img" aria-label="Lenka Ilic wordmark">Lenka Ilic</p>')
    row = lambda c, t, *v: f'<tr><th scope="row"><span class="{c}">{esc(t)}</span></th>' + "".join(f"<td>{x}</td>" for x in v) + "</tr>"
    sizes = panel("le-sizes", W, B, '<table class="le-table"><thead><tr><th scope="col">Roobert Regular</th><th scope="col">1936 px</th><th scope="col">360 px</th><th scope="col">Line height</th><th scope="col">Letter spacing</th><th scope="col">Color</th></tr></thead><tbody>'
                   + "".join(row(*r) for r in LE_TYPE) + "</tbody></table>")
    nav = panel("le-rank", W, B, '<ul class="le-nav" aria-label="Website menu, four indents">' + "".join(f'<li class="{c}" style="--lv:{lv}">{esc(t)}</li>' for lv, t, c in LE_NAV) + "</ul>")
    cols = panel("le-cols", W, B, swatches(LE_COLS))
    return word + sizes + nav + cols
def lenka(r, marks=""):
    s = S["lenka"]["sign"]
    d = (le_dim(0, -130, LE_X, -130, le_in(LE_X), -1) + le_dim(LE_X, -130, LE_R, -130, le_in(LE_R - LE_X), -1) + le_dim(LE_R, -130, LE_W, -130, le_in(LE_W - LE_R), -1)
         + le_dim(-130, 0, -130, LE_T, le_in(LE_T), -1) + le_dim(-130, LE_T, -130, LE_B, le_in(LE_B - LE_T), -1) + le_dim(-130, LE_B, -130, LE_H, le_in(LE_H - LE_B), -1)
         + le_dim(0, LE_H + 130, LE_W, LE_H + 130, "11.25″") + le_dim(LE_W + 130, 0, LE_W + 130, LE_H, "12″"))
    g = f'<path class="le-g" d="M{LE_X} -96V{LE_H}M{LE_R} -96V{LE_H}M-96 {LE_T}H{LE_W}M-96 {LE_B}H{LE_W}"/>'
    face = (f'<svg class="le-face" viewBox="-620 -340 4440 4260" role="img" aria-label="The inside face of the Stand, 11.25 by 12 inches, with the mark set 1.17 inches from the top and the left">'
            f'<rect class="le-f" width="{LE_W}" height="{LE_H}"/>{g}{le_mark(s)}{d}</svg>')
    cap = lambda z: round(z * .7, 1)
    lines = "".join(f'M300 {b}H2860M300 {b - cap(z):.0f}H2860' for _, z, b in LE_LINES)
    L = LE_LINES
    pt = lambda px: f"{px * .24:.1f} pt"
    spec = (f'<svg class="le-spec" viewBox="0 290 3330 900" role="img" aria-label="The mark with its cap heights and line heights"><path class="le-g" d="{lines}"/>{le_mark(s)}'
            + "".join(le_dim(250, round(b - cap(z)), 250, b, le_in(cap(z)), -1) for _, z, b in L) + le_dim(250, 753, 250, 992, le_in(239), -1)
            + "".join(le_dim(2920, L[i][2], 2920, L[i + 1][2], pt(L[i + 1][2] - L[i][2])) for i in range(3)) + '</svg>')
    row = lambda *c: "<tr>" + f'<th scope="row">{c[0]}</th>' + "".join(f"<td>{x}</td>" for x in c[1:]) + "</tr>"
    rows = [row(esc(c), pt(z), le_in(cap(z)), pt(b - L[i - 1][2]) if i else "") for i, (c, z, b) in enumerate(L)]
    rows.insert(3, row("Signature", "", le_in(239), ""))
    table = ('<table class="le-table"><thead><tr><th scope="col">Roobert Regular</th><th scope="col">Type size</th><th scope="col">Height</th><th scope="col">Line height</th></tr></thead><tbody>'
             + "".join(rows) + "</tbody></table>")
    font = f'<style>@font-face{{font-family:"Roobert LI";src:url("{r}prototypes/lenka-ilic/fonts/Roobert-Regular.woff2") format("woff2");font-display:block}}</style>'
    return "Brand guidelines", (font + le_brand() + "".join(panel("le-draw", "#FFFFFF", "#000000", le_front(k)) for k in LE_PIECES) + panel("le-place", "#FFFFFF", "#000000", le_stand(s) + face) + panel("le-type", "#FFFFFF", "#000000", spec + table)
                                   + (panel("le-marks", "#FFFFFF", "#000000", marks) if marks else ""))

# ---------------------------------------------------------------- Yale Literature Paper
def lit(r):
    o = S["lit"]
    text = ("The first issue of Yale School of Art literature paper is about vegetables. We named it after our first cover submission “páng xiè.” The paper is a collection of wonderful stories and drawings we collected "
            "from current students at the Yale School of Art and their friends. Enjoy reading and don’t forget to contribute for the next issue. Polina and Jacob")
    put = [("bird", .02, .1, .5), ("bottle", .67, .02, .62), ("tomato", .3, .5, .46), ("boot", .55, .42, .5)]
    forms = "".join(f'<svg class="li-form" data-x="{x}" data-y="{y}" data-h="{h}" viewBox="0 0 {o[k]["w"]} 1000" tabindex="0" role="button" aria-label="Paper form, drag to move it"><path fill="{o[k]["c"]}" d="{o[k]["d"]}"/></svg>' for k, x, y, h in put)
    wrap = panel("li-wrap", "#FFFFFF", "#000000", f'<div class="li-stage" data-wrap><p class="li-text">{esc(text)}</p>{forms}</div>')
    row = panel("li-row", "#FFFFFF", "#000000", '<div class="li-forms">' + "".join(f'<button type="button" style="--i:{i};flex:{v["w"]/1000:.3f} 1 0" data-t="{v["c"]}" data-copy="{v["c"]}" aria-label="Copy {v["c"]}"><svg viewBox="0 0 {v["w"]} 1000" aria-hidden="true"><path fill="{v["c"]}" d="{v["d"]}"/></svg><span>{v["c"]}</span></button>' for i, v in enumerate(o.values())) + '</div>', [], "data-forms")
    return "Brand guidelines", wrap + row

# ---------------------------------------------------------------- Sarah Crowner
def crown(r):
    o = S["crown"]; T, B = "#8E2A2C", "#0A73A2"
    cover = panel("cr-title", B, "#FFFFFF", f'<svg class="cr-tiles" aria-hidden="true"></svg><div class="cr-name" style="color:{T}">{svg(o["title"], "", "Sarah Crowner")}</div>', [], "data-tiles")
    cols = [("red", 2, "#F3EDE1"), ("blue", 3, "#E03718"), ("navy", 2, "#A3C900"), ("lime", 2, "#162E7C"), ("red", 3, "#232120")]
    ink = {"red": "#E03718", "blue": "#193A9F", "navy": "#0E3A64", "lime": "#A3C900"}
    tot = panel("cr-tot", "#0E3A64", "#FFFFFF", '<div class="cr-panels">' + "".join(
        f'<div class="cr-p" style="background:{g};color:{ink[k]}">' + "".join(f'<svg style="--i:{i};--j:{j}" viewBox="0 0 {o[k]["w"]} 1000" preserveAspectRatio="none" aria-hidden="true"><path fill="currentColor" d="{o[k]["d"]}"/></svg>' for i in range(n)) + '</div>'
        for j, (k, n, g) in enumerate(cols)) + '</div>', [], "data-totem")
    return "Brand guidelines", cover + tot

# ---------------------------------------------------------------- Willow and Wu
def willow(r):
    w = S["willow"]
    ti = panel("wi-title", "#000000", "#FFFFFF", f'<div class="wi-bars">{pieces(w, "is-read", "Willow and Wu")}</div>')
    return "Film identity", ti

# ---------------------------------------------------------------- art direction, the last chapter of each
KO_PICS = [("warehouse-hero", "Automated warehouse with blue and yellow racking"), ("pharma-hero", "Vials moving along a filling line"), ("contact", "Engineer standing in front of a machine"),
           ("pharma-help", "Two people at work in a laboratory"), ("ecosystem", "Production floor"), ("warehouse-crate", "Crate on an automated line")]
ART = {"wsj": ("#701900", "#FFFFFF"), "koerber": ("#FBFAF9", "#00050D"), "pratt": ("#CCDFDB", "#000000"), "lenka-ilic": ("#FFFFFF", "#000000"),
       "literature-paper": ("#FFFFFF", "#000000"), "sarah-crowner": ("#F3EDE1", "#0E3A64"), "willow-and-wu": ("#000000", "#FFFFFF")}
def art(slug, r, shots, posters=""):
    """shots: figures made by build.art_figs; Körber's come from its website."""
    tone, ink = ART[slug]
    name = {"literature-paper": "Publication design", "willow-and-wu": "Film poster"}.get(slug, "Art direction")
    if slug == "koerber":
        shots = "".join(f'<figure><img src="{r}prototypes/koerber/img/{n}.webp" alt="{esc(a)}" loading="lazy" decoding="async"></figure>' for n, a in KO_PICS)
    word = "".join(map(pratt_glyph, "ART DIRECTION")) if slug == "pratt" else name
    mast = svg(S["wsj"]["word"], "ws-mast", "The Wall Street Journal") if slug == "wsj" else ""
    below = f'<div class="ip-posters">{posters}</div>' if posters else ""
    if slug == "literature-paper":  # the launch poster, cut into its pieces and set in motion: prototypes/literature-paper/poster.js
        below = f'<div class="ip-posters"><iframe class="li-poster" src="{r}prototypes/literature-paper/poster.html?v=2" title="Launch party poster, animated" loading="lazy"></iframe></div>'
    lab = ' aria-label="Art direction"' if slug == "pratt" else ""
    if slug == "literature-paper":  # the cover and spreads lie as if dropped on a table: css .li-table; they can be moved by hand
        n = iter(range(9))
        shots = re.sub(r"<figcaption>.*?</figcaption>", "", shots)
        shots = re.sub(r'<figure[^>]*>(?=<img[^>]*?alt="([^"]*)")', lambda m: f'<figure class="li-p{next(n)}" tabindex="0" role="group" aria-label="{m[1]}, drag to move it">', shots)
        return panel("ip-art", tone, ink, f'<h3 class="ip-h">{word}</h3><div class="li-table" data-table>{shots}</div>{below}')
    if slug == "willow-and-wu":  # the poster, and under it the movie titles, two cards: the title from its vector, the credits from the print file (assets/willow-and-wu/credits.webp), so both stay sharp
        ti = pieces(S["willow"], "", "Willow and Wu", "wi-t").replace('viewBox="0 0 1000 618.4"', 'viewBox="46.4 32.8 884.9 556.8"')
        cr = f'<img src="{r}assets/willow-and-wu/credits.webp" width="1882" height="297" alt="Directed by Kathy Meng; written by Harry Bacon and Kathy Meng; cast: Aolan Guo, Yves Yan, Waley Wang, Rachel Lu, Moon Eldridge; produced by Sam Stulin, Jenna You; executive producer: Nic Murphy" loading="lazy" decoding="async">'
        shots = re.sub(r'<figure><img[^>]*?alt="Movie titles"[^>]*>', lambda m: f'<figure class="wi-titles"><div class="wi-cards"><div>{ti}</div><div>{cr}</div></div>', shots)
        st = json.load(open(os.path.join(HERE, "willow_street.json")))  # willow_street.py: a bus stop and three stands, straight from the front; no heading, no captions
        fig = lambda k: f'<figure style="--w:{st[k]["w"]};--h:{st[k]["h"]}">{st[k]["svg"].replace("{r}", r)}</figure>'
        street = f'{fig("stop")}<div class="wi-stands">{fig("posts")}{fig("frame")}{fig("pole")}</div>'
        A = r + "assets/willow-and-wu/"  # willow_series.py: one ink on one colour, after the film poster; the cards lie on the black page and can be moved (the table of the Literature Paper, css .wi-table)
        pic = lambda n, ws, w, h, sz, alt: f'<img src="{A}{n}-1200.webp" srcset="{", ".join(f"{A}{n}-{x}.webp {x}w" for x in ws)}" sizes="{sz}" width="{w}" height="{h}" alt="{alt}" loading="lazy" decoding="async">'
        over = lambda k, ink: pieces(S["willow"], "wi-over", "Willow and Wu").replace('viewBox="0 0 1000 618.4"', 'viewBox="46.4 32.8 884.9 556.8"').replace("<svg ", f'<svg style="--k:{k};color:{ink}" ', 1)   # the title is live and comes up letter by letter
        series = "".join(f'<figure>{pic("series-" + n + "-open", (600, 1200, 1600, 2400), 2480, 3508, "(max-width: 800px) 90vw, 31vw", a)}{over(k, ink)}</figure>' for k, (n, ink, a) in enumerate(
                         (("girl", "#26305A", "Navy on peach: a young woman looking past her video camera"), ("desk", "#0C3F36", "Green on brass yellow: she reads to the man across his desk"), ("man", "#5E1D18", "Red brown on jade: the man at his desk"))))
        cards = "".join(f'<figure class="wi-c{i}" tabindex="0" role="group" aria-label="{a}, drag to move it">{pic("card-" + n, (600, 1200, 1600), 2400, 1600, "(max-width: 800px) 66vw, 34vw", a)}</figure>' for i, (n, a) in enumerate(
                        (("title-peach", "Card with the title, navy on peach"), ("still-b", "Card with the man at his desk"), ("title-brass", "Card with the title, green on brass yellow"),
                         ("tunnel", "Card with the two walking through a tunnel"), ("title-jade", "Card with the title, red brown on jade"), ("still-a", "Card with the woman and her camera"))))
        return (panel("ip-art", tone, ink, f'<h3 class="ip-h">{word}</h3><div class="wi-stack">{shots}</div>')
                + panel("ip-art", tone, ink, f'<div class="wi-series">{series}</div>')
                + panel("ip-art", tone, ink, f'<h3 class="ip-h">Cards</h3><div class="wi-table" data-table>{cards}</div>')
                + panel("ip-art", tone, ink, f'<div class="wi-street">{street}</div>'))
    return panel("ip-art", tone, ink, f'{mast}<h3 class="ip-h"{lab}>{word}</h3><div class="ip-row" tabindex="0" role="group" aria-label="{name}, pictures">{shots}</div>{below}')

def html(slug, r, ver, shots="", posters=""):
    fn = {"wsj": wsj, "koerber": koerber, "pratt": pratt, "lenka-ilic": lenka, "literature-paper": lit, "sarah-crowner": crown, "willow-and-wu": willow}[slug]
    if slug == "lenka-ilic": (title, body), posters = lenka(r, posters), ""  # its extra pictures are the mark on the metal
    else: title, body = fn(r)
    return f"""<section class="sec idg idg-{slug}" aria-label="{esc(title)}"><link rel="stylesheet" href="{r}css/identity-guides.css?v={ver}">
<h2 class="sec-h">{esc(title)}</h2>
{body}{art(slug, r, shots, posters)}
<script src="{r}js/identity-guides.js?v={ver}" defer></script></section>"""
