"""Pratt Shows: Design, the 2017 full-page ad for the Metropolis design guide, set again.

    python3 pratt_print.py             # writes assets/pratt/shows-design-ad.svg
    python3 pratt_print.py --type FONT # first reads Apercu Regular Pro, and Apercu Bold as embedded in the 2017 ad itself, into pratt_type.json

The words, size, colours and typeface are those of the printed ad; the layout is new. From Experimental Jetset's posters it takes the letters
piled up in columns that merge into one another, the title set to the full width, and the small text hung in the space the columns leave.
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); TYPE = os.path.join(HERE, "pratt_type.json"); OUT = "assets/pratt/shows-design-ad.svg"
import young_alumni_print as y
T = json.load(open(TYPE)) if os.path.exists(TYPE) else None
AQUA, NAVY, WHITE = "#9fd9dd", "#0b3357", "#fff"; W, H, M = 1000, 1400, 50
f_ = y.f_
class Face:
    def __init__(s, g, k, track=0): s.g, s.k, s.t = g, k, track
    def side(s, c, right=False):
        d = s.g[c][1]
        if not d: return 0
        X = [p[0] for r in y.rings(d) for p in r]; return s.g[c][0]-max(X) if right else min(X)
    def one(s, c, x, by, size): k = size/1000; d = s.g[c][1]; return f'<path transform="matrix({k:.5f} 0 0 {-k:.5f} {f_(x)} {f_(by)})" d="{d}"/>' if d else ""
    def width(s, t, size): return (sum(s.g[c][0]+y.after(s.g, s.k, t, i, size, s.t) for i, c in enumerate(t))-s.side(t[0])-s.side(t[-1], True))*size/1000
    def line(s, x, by, t, size):
        """The ink of the first letter starts on x."""
        x -= s.side(t[0])*size/1000; o = ""
        for i, c in enumerate(t): o += s.one(c, x, by, size); x += (s.g[c][0]+y.after(s.g, s.k, t, i, size, s.t))*size/1000
        return o, x
g = lambda col, s: f'<g fill="{col}">{s}</g>'

def ad():
    R, B = Face(T["g"], T["k"], 6), Face(T["b"], {}, 0); big = Face(T["b"], {}, 0); s = f'<path fill="{AQUA}" d="M0 0H{W}V{H}H0Z"/>'
    # the title, to the full width
    t = "PRATT SHOWS:"; ti = Face(T["b"], {}, 34); z = 100*(W-2*M)/ti.width(t, 100); cap = .7*z; s += g(WHITE, ti.line(M, M+cap, t, z)[0])
    # DESIGN: every letter piled up, one fewer than the letter before it; each covers the lower part of the one behind
    t = "DESIGN"; z = 100*(W-2*M)/big.width(t, 100); c = .7*z; step = c*.56; x = M-big.side("D")*z/1000; at = []
    for i, l in enumerate(t): at.append(x); x += (big.g[l][0]+y.after(big.g, {}, t, i, z, 0))*z/1000
    for n in range(6, -1, -1):
        s += g((NAVY, WHITE)[n % 2], "".join(big.one(l, at[i], H-M-n*step, z) for i, l in enumerate(t) if n < 6-i))
    # what is left between them: the line of the ad, and the small text hung from one height
    y0 = M+cap+44; q = 50
    for i, (l, col) in enumerate((("SEE", NAVY), ("WHAT’S", NAVY), ("NEXT IN", NAVY), ("DESIGN", NAVY), ("MAY 11–17,", WHITE), ("2017", WHITE))): s += g(col, Face(T["g"], T["k"], 40).line(M, y0+.7*q+i*q*.98, l, q)[0])
    X, z, lead = at[3]+big.side("I")*z/1000, 23, 30; by = y0+.7*z
    for l in ["A curated exhibition of work by", "exceptional graduating students", "in the School of Design, School", "of Architecture, and School of Art", "", "Pratt Brooklyn Campus, ARC Building", "200 Willoughby Avenue", "", "*MAY 12–17, 9 AM–9 PM", "Free and open to the public", "",
              "*MAY 11, 6–9 PM", "*CHAMPAGNE RECEPTION FOR ALUMNI", "*AND INDUSTRY PROFESSIONALS", "RSVP online at", "prattshowsdesign2017.eventbrite.com", "", "Shuttles will be provided between", "the Pratt Manhattan campus on", "14th street and the Brooklyn Campus", "on May 11th between 5:30–9:30 PM", "", "*VISIT PRATTSHOWS.ORG| to see a list", "of more than 20 events and exhibitions", "of student work."]:
        if l:
            if l[0] == "*": a, _, b = l[1:].partition("|"); o, x = B.line(X, by, a, z); o += R.line(x+y.WORD*z/1000, by, b.strip(), z)[0] if b else ""
            else: o = R.line(X, by, l, z)[0]
            w = X+(B if l[0] == "*" else R).width(l.strip("*").split("|")[0], z); assert w <= W-M+.5, (l, w); s += g(NAVY, o)
        by += lead if l else lead*.6
    print("small text ends at", round(by-lead), "the columns below it start at", round(H-M-2*step-c))
    # the two logos of the printed ad stand over the N, the one letter without a pile
    x = at[5]+big.side("N")*100*(W-2*M)/big.width("DESIGN", 100)/1000; w = W-M-x; ny = T["nyc"]; h = w*y.LOGO["h"]/y.LOGO["w"]; b = H-M-c-44
    s += f'<path transform="translate({f_(x)} {f_(b-h)}) scale({w/y.LOGO["w"]:.5f})" fill="{WHITE}" fill-rule="evenodd" d="{y.LOGO["d"]}"/>'
    k = w/ny["w"]; return s+f'<path transform="translate({f_(x)} {f_(b-h-36-ny["h"]*k)}) scale({k:.5f})" fill="{WHITE}" fill-rule="evenodd" d="{ny["d"]}"/>'
def nyc():
    """The NYCxDesign mark, out of the 2017 PDF."""
    import fitz, glob
    from pratt_shapes import AD
    D = [d for d in fitz.open(glob.glob(AD % "RFINAL_revised")[0])[0].get_drawings() if d["rect"].x0 > 120]; x0, y0 = min(d["rect"].x0 for d in D), min(d["rect"].y0 for d in D); o = ""; seen = set()
    p = lambda q: f"{q.x-x0:.2f} {q.y-y0:.2f}"
    for d in D:
        end = None
        if str(d["items"]) in seen: continue      # some parts lie there twice
        seen.add(str(d["items"]))
        for i in d["items"]:
            if i[0] == "re": r = i[1]; o += "M"+"L".join(p(q) for q in (r.tl, r.tr, r.br, r.bl))+"Z"; end = None; continue
            if i[0] == "qu": r = i[1]; o += "M"+"L".join(p(q) for q in (r.ul, r.ur, r.lr, r.ll))+"Z"; end = None; continue
            if end is None or abs(i[1]-end) > .01: o += "M"+p(i[1])
            o += ("L"+p(i[2])) if i[0] == "l" else "C"+" ".join(p(q) for q in i[2:5]); end = i[-1]
        o += "Z"
    return {"d": o, "w": round(max(d["rect"].x1 for d in D)-x0, 2), "h": round(max(d["rect"].y1 for d in D)-y0, 2)}

def read(font):
    from pratt_shapes import apercu
    from fontTools.pens.svgPathPen import SVGPathPen
    chars = {chr(i) for i in range(32, 127)} | set("’–“”©"); y.USED.clear(); y.USED.update(chars); keep, y.TYPE = y.TYPE, TYPE; y.read_type(font); y.TYPE = keep; J = json.load(open(TYPE)); J.pop("n")
    name = {"space": " ", "comma": ",", "endash": "–", "period": ".", "one": "1", "two": "2", "six": "6", "seven": "7", "nine": "9"}; c = apercu("RFINAL_revised", True); b = {}
    for n in c.keys():
        if n == ".notdef": continue
        p = SVGPathPen(None, lambda v: f"{round(v):g}"); q = c[n]; q.draw(p); b[name.get(n, n)] = [round(q.width), p.getCommands()]
    # the subset has no colon: two of its own points, the upper one at the height of the lower case
    d = b["."][1]; X = y.rings(d); h = max(p[1] for r in X for p in r); up = 490-h; import re
    pts = [r for r in X]; b[":"] = [b["."][0], d+"".join("M"+"L".join(f"{p[0]:.1f} {p[1]+up:.1f}" for p in r)+"Z" for r in pts)]; J["b"] = b; J["nyc"] = nyc(); json.dump(J, open(TYPE, "w"), ensure_ascii=False, separators=(",", ":")); return J

if __name__ == "__main__":
    os.chdir(HERE)
    if "--type" in sys.argv: T = read(sys.argv[sys.argv.index("--type")+1])
    open(OUT, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">{ad()}</svg>')
