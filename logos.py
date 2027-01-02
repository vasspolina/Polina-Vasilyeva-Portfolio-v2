"""The projects' logos for the front page, the hero and the Work page: live vector or live type on the brand's own
ground, each with one small motion of its own (css/logos.css). Poster projects show their poster instead.

    import logos; logos.tile("verizon", "") -> html, or None when the project is shown by its poster
"""
import html as _h, json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
J = lambda f: json.load(open(os.path.join(HERE, f)))
S, VZ, CO, IG = J("identity_shapes.json"), J("verizon_outlines.json"), J("compass_outlines.json"), J("indoor_outlines.json")
from furniture_site import OL as FU, MARK as FMARK
from indoor_guide import DROPS
def rd(p): return open(os.path.join(HERE, p)).read()
def P(d, cls="", ex=""): return f'<path class="{cls}" fill="currentColor" fill-rule="evenodd" {ex} d="{d}"/>'
def V(vb, inner): return f'<svg viewBox="{vb}" aria-hidden="true">{inner}</svg>'
def subs(d): return re.findall(r"M[^M]+", d)
def letters(txt): return "".join(f'<span style="--i:{i}">{"&nbsp;" if c == " " else _h.escape(c)}</span>' for i, c in enumerate(txt))

def verizon():
    o, s = VZ["logo"], 292/484
    return V(f'0 0 {o["w"]-1.7+292:.1f} {o["h"]+49.8:.1f}', f'<g transform="translate(0 49.8)">{P(o["d"], "lg-up")}</g><g transform="translate({o["w"]-1.7:.1f} 0) scale({s:.4f})"><path class="lg-ck" fill="#e00" d="M0 289.7H88L176 482.9 396 0H484L220 579.4H132Z"/></g>')
def haworth():
    s = rd("prototypes/haworth/img/wordmark.svg"); d = re.search(r' d="([^"]+)"', s).group(1)
    return V("0 0 409.6 49.51", P(d, "lg-wipe"))
def aw():
    ps = re.findall(r'<path([^>]*)/?>', rd("assets/alexander-wang/guide/wordmark-black.svg")); out = ""
    for i, a in enumerate(ps):
        t = re.search(r'transform="([^"]*)"', a); d = re.search(r'\bd="([^"]+)"', a).group(1)
        out += f'<g transform="{t.group(1) if t else ""}">' + P(d, "lg-l", f'style="--i:{i}"') + "</g>"
    return V("0 0 1000 98", out)
def furniture():
    w = FU["word"]
    return V(f'78 70 {w["x"]+w["w"]-78:.0f} 270', P(FMARK, "lg-reach") + f'<g transform="translate({w["x"]:.1f} {w["y"]:.1f})">{P(w["d"], "lg-wipe")}</g>')
def koerber():
    d = subs(re.search(r' d="([^"]+)"', rd("prototypes/koerber/img/logo.svg")).group(1))
    return V("0 0 330 192.57", P(d[2]+d[3], "lg-wipe") + P("".join(d[:2]+d[4:]), "lg-up"))
def bts():
    ds = re.findall(r'<path d="([^"]+)"', rd("prototypes/bts-advocaten/assets/logo.svg"))
    return V("0 0 545.213 236", "".join(P(d, "lg-l", f'style="--i:{i}"') for i, d in enumerate(ds)))
def clinique():
    s = rd("clinique_guide.py"); d = re.findall(r'd="([^"]+)"', re.search(r'id="cg-lockup".*?</symbol>', s, re.S).group(0))
    m = re.search(r'<symbol id="cg-lockup"[^>]*>(.*?)</symbol>', s, re.S).group(1)
    return V("0 0 478 536", m)
def compass():
    """The letters hold still; only the needle inside the O moves."""
    ps = subs(CO["pieces"]["logo"]["d"]); needle = 8
    return V("528.4 482.1 863.2 115.8", P("".join(p for i, p in enumerate(ps) if i != needle), "") + P(ps[needle], "lg-needle"))
def indoor():
    drops = "".join(f'<path class="lg-l" style="--i:{i}" fill="{c}" transform="translate({x} {y})" d="{IG["drop"]}"/>' for i, (c, x, y) in enumerate(DROPS))
    return V("-504.5 -140 1009 280", f'<g transform="translate(-412 0)">{drops}</g>' + P(IG["word"], "lg-wipe"))
def pratt():
    p = S["pratt"]; cut = ' clip-path="url(#lg-cut)"'
    return V(f'-4 -4 {p["w"]+8} {p["h"]+8}', f'<defs><clipPath id="lg-cut"><path d="{p["blob"]}"/></clipPath></defs><path class="lg-form" d="{p["blob"]}"/>' + "".join(f'<g{cut if q.get("cut") else ""}><g transform="translate({q["x"]} {q["y"]})"><path class="lg-l lg-line" style="--i:{i}" fill-rule="evenodd" d="{q["d"]}"/></g></g>' for i, q in enumerate(p["let"])) + f'<path class="lg-edge" d="{p["blob"]}"/>')
def T(k, h=None): o = S[k] if h is None else S[k][h]; return V(f'0 0 {o["w"]} {o["h"]}', P(o["d"], "lg-up"))
def willow(): return V("60 0 880 1000" if 0 else f'0 0 {S["willow"]["w"]} {S["willow"]["h"]}', "".join(f'<g transform="translate({q["x"]} {q["y"]})">{P(q["d"], "lg-l", chr(115)+"tyle="+chr(34)+"--i:"+str(i)+chr(34))}</g>' for i, q in enumerate(S["willow"]["p"])))

def fadaa():
    w = J("fadaa_shapes.json")["word"]; return V(f'0 0 {w["w"]} {w["h"]}', f'<path class="lg-wipe" fill="currentColor" d="{w["d"]}"/>')

# slug: (ground, ink, width of the logo in % of the tile, drawing)
import chess_guide
L = {
    "chess-irl": ("#F9F8F6", "#A8B0DA", 100, chess_guide.tile),
    "verizon": ("#FFFFFF", "#000000", 62, verizon), "haworth": ("#2B313E", "#F5F0DF", 66, haworth), "alexander-wang": ("#E0271D", "#FFFFFF", 70, aw),
    "furniture": ("#6B59FF", "#FFFFFF", 66, furniture), "koerber": ("#0060FF", "#FFFFFF", 46, koerber), "bts-advocaten": ("#D8F1FA", "#5A000F", 52, bts),
    "clinique": ("#11852D", "#FFFFFF", 27, clinique), "indoor-plant-care": ("#FFFFFF", "#1A3C34", 70, indoor),
    "pratt": ("#CCDFDB", "#000000", 66, pratt), "chobani": ("#1A3C34", "#EAE8E1", 58, lambda: T("chobani")), "wsj": ("#16A076", "#FFFFFF", 74, lambda: T("wsj", "word")),
    "fadaa": ("#FEEA51", "#231F20", 60, fadaa),
    "compass": ("#1F1E1D", "#FFFFFF", 60, compass),
    "willow-and-wu": ("#000000", "#FFFFFF", 52, willow),
    "applecare-one": ("#000000", "#FFFFFF", 0, lambda: f'<b class="lg-t is-apple">{letters("AppleCare One")}</b>'),
    "lenka-ilic": ("#FFFFFF", "#6F6F6F", 0, lambda: '<b class="lg-t is-lenka"><span>Lenka Ilic</span></b>'),
    "van-meekren": ("#E8F0FE", "#002E6D", 0, lambda: '<b class="lg-t is-van"><span>Van Meekren</span><i>Advocatuur</i></b>'),
    "dada": ("#FFFFFF", "#000000", 0, lambda: f'<b class="lg-t is-dada">{letters("DADA")}</b>'),
    "spiritual-labour": ("#000000", "#FFFFFF", 0, lambda: f'<b class="lg-t is-spirit"><span>SPIRITUAL</span><span style="--i:4">LABOUR</span></b>'),
}
# projects that are posters are shown by one, and the monograph by its cover
POSTER = {"literature-paper": "literature-paper/drop05-1839.webp", "isaac-howell": "isaac-howell/drop12-3600.webp", "sasha-sedelnikov": "sasha-sedelnikov/drop01-3508.webp",
          "sarah-crowner": "sarah-crowner/drop01-1053.webp", "willow-and-wu": "willow-and-wu/poster-2480.webp"}   # Willow and Wu has a title tile too; its card shows the film poster
BOOK = {"sarah-crowner"}  # said as a book cover in the alt text

MOVING = {"literature-paper"}  # its poster plays in the tile (js/site.js mounts it over the still one)

def tile(slug, root=""):
    if slug not in L: return None
    g, k, w, fn = L[slug]
    return f'<span class="lg lg-{slug}" style="--g:{g};--k:{k};--w:{w}%">{fn().replace("{root}", root)}</span>'
