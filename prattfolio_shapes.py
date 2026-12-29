"""Prattfolio, Fall/Winter 2017: the shapes and letters of the cover taken apart, each as its own vector, to float under the printed cover.

    python3 prattfolio_shapes.py            # writes assets/pratt/pf-*.svg
    python3 prattfolio_shapes.py --check F  # draws the traced outlines over the scan, to F

Everything is in the units of the scan at 1800 wide. The letters are Apercu's own; the free shapes are traced on the cover, and where the edge of
the page cut one off its line is run on and closed. Colours, light edges and soft shadows, up and to the left, are those of the cover.
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "assets/pratt/"); ABC = json.load(open(os.path.join(HERE, "identity_shapes.json")))["pratt"]["abc"]
RED, YEL, BLU, INK = "#E32B31", "#FFF100", "#1C97E8", "#111"
# free shapes: points on the outline; a third value marks a corner
HAND = [(960,1217,1),(1035,1185),(1057,1150),(1037,1112),(960,1078),(905,1030),(880,968),(893,915),(945,893),(1080,926),(1195,972),(1247,990),(1238,930),(1192,825),(1173,740),(1193,672),(1262,641),(1345,668),(1398,745),(1422,850),(1438,980),(1465,1090),(1500,1143),(1548,1146),(1625,1072),(1720,925),(1800,797),(1860,728),(1893,752),(1868,870),(1800,1025),(1675,1267),(1570,1395),(1420,1430),(1240,1375),(1085,1282)]
SWOOP = [(25,902,1),(68,815),(98,690),(118,560),(152,450),(192,402),(262,443),(370,545),(450,600),(530,619),(598,602),(645,560,1),(649,612),(607,690),(530,735),(400,775),(240,825),(110,868)]
DRIP = [(952,25,1),(1035,58),(1105,60),(1140,38),(1163,11),(1200,22),(1262,72),(1335,113),(1366,98),(1369,20),(1395,-28),(1450,16),(1515,80),(1590,130),(1645,141),(1690,112),(1712,45),(1735,-22),(1790,-42),(1822,10),(1802,96),(1745,132),(1695,172),(1650,238),(1575,258),(1490,247),(1430,218),(1350,279),(1240,215),(1100,158),(952,112,1)]
def free(P, t=.5):
    """A smooth closed outline through the points."""
    n = len(P); o = f"M{P[0][0]} {P[0][1]}"
    def tan(i):
        if len(P[i]) > 2: return 0, 0
        a, b = P[i-1], P[(i+1) % n]; return (b[0]-a[0])*t, (b[1]-a[1])*t
    for i in range(n):
        a, b = P[i], P[(i+1) % n]; L = ((b[0]-a[0])**2+(b[1]-a[1])**2)**.5; c = []
        for j, s in ((i, 1), ((i+1) % n, -1)):
            u, v = tan(j); m = (u*u+v*v)**.5 or 1; k = L*.36/m*s; c += [P[j][0]+u*k, P[j][1]+v*k]
        o += "C"+" ".join(f"{v:.1f}" for v in (*c, b[0], b[1]))
    return o+"Z"
def letter(c, cap=558): w, d, e = ABC[c][:3]; return d, cap/700, w*cap/700, cap, e
SH = (-58, -42, 11)       # the shadow: how far left and up, and how soft
def piece(name, d, box, fill, k=1, line=INK, light=0, defs="", weight=0, shadow=.72):
    """light 1: a clear white line inside the edges that face left; 2: a soft bevel."""
    x, y, w, h = box; p = 40; X, Y = x+SH[0]-p, y+SH[1]-p; W, H = w-SH[0]+2*p, h-SH[1]+2*p
    g = f'transform="scale({k:.5f})" ' if k != 1 else ""; P = lambda a, more="": f'<path {g}{more} fill-rule="evenodd" d="{d}" {a}/>'
    s = f'<defs>{defs}<filter id="s" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="{SH[2]}"/></filter><filter id="b" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="{5 if light == 2 else 1.1}"/></filter><clipPath id="c">{P("", "clip-rule=" + chr(34) + "evenodd" + chr(34))}</clipPath></defs>'
    if shadow: s += f'<g transform="translate({SH[0]} {SH[1]})" filter="url(#s)" opacity="{shadow}">{P("fill=" + chr(34) + INK + chr(34))}</g>'
    if weight: s += P(f'fill="{line}" stroke="{line}" stroke-width="{weight+3/k:.2f}"')
    s += P(f'fill="{fill}"'+(f' stroke="{fill}" stroke-width="{weight}"' if weight else ""))
    if light:
        at = lambda dx, dy, col, sw, o: f'<g transform="translate({dx} {dy})" filter="url(#b)" opacity="{o}">{P(f"""fill="none" stroke="{col}" stroke-width="{sw/k:.1f}" """)}</g>'
        s += '<g clip-path="url(#c)">'+(at(3 if weight else 8, 1, "#fff", 4, .95) if light == 1 else at(-5, -4, "#7a0d12", 11, .55)+at(5, 4, "#FFE9DC", 9, .8))+"</g>"
    if not weight: s += P(f'fill="none" stroke="{line}" stroke-width="{1.5/k:.2f}" stroke-linejoin="round"')
    open(f"{OUT}pf-{name}.svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" height="{H:.0f}" viewBox="{X:.0f} {Y:.0f} {W:.0f} {H:.0f}">{s}</svg>\n'); return W, H
def ramp(*S, y0=0, y1=1): return '<linearGradient id="g" x1="0" y1="0" x2="0" y2="1">'+"".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in S)+"</linearGradient>"
def box(P): X, Y = [p[0] for p in P], [p[1] for p in P]; return min(X), min(Y), max(X)-min(X), max(Y)-min(Y)
def make():
    N = {}
    def L(name, c, fill, **a): d, k, w, h, e = letter(c); N[name] = piece(name, d, (0, 0, w, h), fill, k, weight=e, **a)
    L("w-red", "W", "url(#g)", light=2, line="#8d2a22", defs=ramp((0, "#EDC6C0"), (.3, "#E48A70"), (.62, "#DF5A3F"), (.9, RED)))
    L("h-yellow", "H", "url(#g)", line="#c8641e", defs=ramp((0, "#C5DA35"), (.24, YEL)))
    L("y-blue", "Y", BLU, light=1); L("o-blue", "O", BLU, light=1); L("h-white", "H", "#fff"); L("w-yellow", "W", YEL, line="#c8641e")
    N["hand"] = piece("hand", free(HAND), box(HAND), "url(#g)", line="#c8641e", defs='<linearGradient id="g" gradientUnits="userSpaceOnUse" x1="880" y1="940" x2="1090" y2="1010"><stop offset="0" stop-color="#B4CF33"/><stop offset="1" stop-color="#FFF100"/></linearGradient>')
    N["swoop"] = piece("swoop", free(SWOOP), box(SWOOP), YEL, line="#c8641e")
    N["drip"] = piece("drip", free(DRIP), box(DRIP), "url(#g)", light=2, line="#8d2a22", defs=ramp((0, "#F3B79D"), (.35, "#E8704F"), (.75, RED)))
    return {k: (round(a), round(b)) for k, (a, b) in N.items()}
# where they float: left, top and width in hundredths of the stage, 1600 x 1000; seconds and distance of the drift. Later ones lie in front
STAGE = [("drip", 4, -1, 48, 23, -9), ("w-yellow", 5, 50, 33, 24, 7), ("h-white", 77, 2, 23, 19, 8), ("o-blue", -1, 30, 26, 26, 8), ("w-red", 28, 20, 38, 21, -7), ("swoop", 65, 66, 34, 18, -8), ("h-yellow", 61, 13, 23, 22, -8), ("hand", 32, 46, 43, 27, 9), ("y-blue", 80, 43, 19, 20, 7)]
def html(r, ver):
    N = json.load(open(OUT+"pf.json"))
    return ('<div class="pf-stage" role="img" aria-label="The shapes and letters of the Prattfolio cover taken apart and floating on white: WHY and HOW in red, yellow, blue and white, with their soft shadows">'
        +"".join(f'<img class="pf" src="{r}assets/pratt/pf-{n}.svg?v={ver}" width="{N[n][0]}" height="{N[n][1]}" alt="" decoding="async" style="left:{x}%;top:{y}%;width:{w}%;--t:{t}s;--d:{d}px">' for n, x, y, w, t, d in STAGE)+"</div>")
if __name__ == "__main__":
    json.dump(make(), open(OUT+"pf.json", "w"))
    if "--check" in sys.argv:
        import base64
        im = base64.b64encode(open(OUT+"prattfolio-2017-1600.webp", "rb").read()).decode()
        open(sys.argv[-1], "w").write(f'<body style="margin:0"><svg xmlns="http://www.w3.org/2000/svg" width="1800" height="1500" viewBox="0 -60 1900 1500"><image href="data:image/webp;base64,{im}" width="1800" height="1267"/><g fill="none" stroke="#0f0" stroke-width="4">'+"".join(f'<path d="{free(P)}"/>' for P in (HAND, SWOOP, DRIP))+"</g></svg>")
