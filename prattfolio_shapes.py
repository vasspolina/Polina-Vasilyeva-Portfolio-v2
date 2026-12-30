"""Prattfolio, Fall/Winter 2017: the shapes and letters of the cover taken apart, each as its own vector, to float under the printed cover.

    python3 prattfolio_shapes.py            # writes assets/pratt/pf-*.svg
    python3 prattfolio_shapes.py --check F  # draws the traced outlines over the scan, to F

Everything is in the units of the scan at 1800 wide. The letters are Apercu's own; the free shapes are traced on the cover, and where the edge of
the page cut one off its line is run on and closed. Colours, light edges and soft shadows, up and to the left, are those of the cover.
"""
import json, math, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "assets/pratt/"); ABC = json.load(open(os.path.join(HERE, "identity_shapes.json")))["pratt"]["abc"]
RED, YEL, BLU, INK = "#E32B31", "#FFF100", "#058FE0", "#111"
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
def flat(d, k):
    """The outline as polygons, in units of the scan."""
    out, P, c = [], [], (0, 0)
    for op, a in re.findall(r"([MLHVCZ])([^MLHVCZ]*)", d):
        v = [float(x) for x in re.findall(r"-?[\d.]+", a)]
        if op == "Z": out.append(P); P = []; continue
        if op == "C":
            for j in range(0, len(v), 6):
                q = [c]+[(v[j+i], v[j+i+1]) for i in (0, 2, 4)]
                for i in range(1, 25):
                    t = i/24; w = ((1-t)**3, 3*t*(1-t)**2, 3*t*t*(1-t), t**3); P.append(tuple(sum(w[m]*q[m][n] for m in range(4)) for n in (0, 1)))
                c = q[3]
            continue
        pts = [(x, c[1]) for x in v] if op == "H" else [(c[0], y) for y in v] if op == "V" else list(zip(v[::2], v[1::2])); P += pts; c = pts[-1]
    R = []
    for P in out:
        P = [(x*k, y*k) for x, y in P]; R.append([q for i, q in enumerate(P) if math.dist(q, P[i-1]) > .05])
    return R
def normals(polys):
    """The outward normal of every edge; counters run the other way round, so one rule serves both."""
    A = sum(sum(P[i-1][0]*P[i][1]-P[i][0]*P[i-1][1] for i in range(len(P))) for P in polys); s = 1 if A > 0 else -1; R = []
    for P in polys:
        N = []
        for i, a in enumerate(P):
            b = P[(i+1) % len(P)]; l = math.dist(a, b); N.append((s*(b[1]-a[1])/l, -s*(b[0]-a[0])/l))
        R.append(N)
    return R
def shift(polys, D):
    """Every corner moved out along both its edges by D (inwards when negative; D may vary per corner)."""
    R = []
    for n, (P, N) in enumerate(zip(polys, normals(polys))):
        Q = []
        for i, (x, y) in enumerate(P):
            (a, b), (c, d) = N[i-1], N[i]; m = max(1+a*c+b*d, .25); e = D[n][i] if isinstance(D, list) else D; Q.append((x+(a+c)*e/m, y+(b+d)*e/m))
        R.append(Q)
    return R
def path(polys): return "".join("M"+"L".join(f"{x:.2f} {y:.2f}" for x, y in P)+"Z" for P in polys)
def glint(polys, inset=1.8, width=5.4, L=(-1, .12)):
    """The line of light: just inside the edges that face left and only those, thinning away as an edge turns up or down."""
    def lit(n): t = min(1, max(0, (n[0]*L[0]+n[1]*L[1]-.42)/.42)); return t*t*(3-2*t)
    NN = normals(polys); W = [[width*max(lit(N[i-1]), lit(N[i])) for i in range(len(N))] for N in NN]
    A, B = shift(polys, -inset), shift(polys, [[-inset-w for w in r] for r in W]); o = ""
    for a, b, N in zip(A, B, NN):
        n = len(a); on = [lit(v) > .01 for v in N]
        for i in range(n):
            if on[i] and not on[i-1]:
                r = [i]
                while on[r[-1] % n] and len(r) <= n: r.append(r[-1]+1)
                o += path([[a[j % n] for j in r]+[b[j % n] for j in reversed(r)]])
    return o
# the Y and the W as measured on the cover
CUT = {"Y": [(0,0),(81,0),(211,264),(341,0),(422,0),(248,338),(248,558),(174,558),(174,338)],
       "W": [(0,0),(74,0),(187,455),(305,59),(369,59),(487,455),(600,0),(674,0),(524,558),(452,558),(337,174),(222,558),(150,558)]}
def letter(c, cap=558):
    """A letter at the size and weight it has on the cover, as polygons. The H and O come from the bold drawing, taken in to the cover's stem of 71."""
    if c in CUT: P = [CUT[c]]
    else:
        P = shift(flat(ABC[c][1], cap/700), -11); k = cap/(cap-22); P = [[((x-11)*k, (y-11)*k) for x, y in Q] for Q in P]
    return P, max(x for Q in P for x, y in Q), cap
SH = (-58, -42, 11)       # the shadow: how far left and up, and how soft
def piece(name, polys, box, fill, line=INK, light="", defs="", shadow=.72, over="", w=1.3):
    """over: what the cover shows through or across the shape. light: "glint" a crisp white line, "bevel" a soft peach edge at the left and
    a black one at the right, "gloss" a soft line of light with the black edge."""
    x, y, bw, h = box; p = 40; X, Y = x+SH[0]-p, y+SH[1]-p; W, H = bw-SH[0]+2*p, h-SH[1]+2*p; d = polys if isinstance(polys, str) else path(polys)
    P = lambda a: f'<path fill-rule="evenodd" d="{d}" {a}/>'
    blur = lambda i, v: f'<filter id="{i}" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="{v}"/></filter>'
    s = f'<defs>{defs}{blur("s", SH[2])}{blur("b", 4.2)}{blur("n", .45)}{blur("m", 1.5)}<clipPath id="c">{P("clip-rule=" + chr(34) + "evenodd" + chr(34))}</clipPath>'
    s += f'<linearGradient id="k" gradientUnits="userSpaceOnUse" x1="0" y1="{y}" x2="0" y2="{y+h}"><stop offset="0" stop-color="#4a1a12" stop-opacity=".55"/><stop offset=".55" stop-color="#1c0b08" stop-opacity=".95"/></linearGradient></defs>'
    if shadow: s += f'<g transform="translate({SH[0]} {SH[1]})" filter="url(#s)" opacity="{shadow}">{P("fill=" + chr(34) + INK + chr(34))}</g>'
    s += P(f'fill="{fill}"')
    # everything outside the shape, pushed in over its edge and softened
    edge = lambda dx, dy, col, o: f'<path transform="translate({dx} {dy})" filter="url(#b)" fill-rule="evenodd" fill="{col}" opacity="{o}" d="M{x-99} {y-99}h{bw+198}v{h+198}h-{bw+198}Z{d}"/>'
    g = over
    if light == "bevel": g += edge(8, 5, "#FFDCC4", .85)+edge(-7, -4, "url(#k)", 1)
    if light == "gloss": g += edge(-5, -3, "url(#k)", .9)+f'<path d="{glint(flat(d, 1), 3.5, 6.5, (-1, -.45))}" fill="#FFE2CC" filter="url(#m)"/>'
    if light == "glint": g += f'<path d="{glint(polys)}" fill="url(#w)" filter="url(#n)"/>'
    if g: s += f'<g clip-path="url(#c)">{g}</g>'
    s += P(f'fill="none" stroke="{line}" stroke-width="{w}" stroke-linejoin="miter"')
    open(f"{OUT}pf-{name}.svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" height="{H:.0f}" viewBox="{X:.0f} {Y:.0f} {W:.0f} {H:.0f}">{s}</svg>\n'); return W, H
def ramp(*S, y0=0, y1=1): return '<linearGradient id="g" x1="0" y1="0" x2="0" y2="1">'+"".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in S)+"</linearGradient>"
def box(P): X, Y = [p[0] for p in P], [p[1] for p in P]; return min(X), min(Y), max(X)-min(X), max(Y)-min(Y)
def lin(i, x1, y1, x2, y2, *S): return f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">'+"".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in S)+"</linearGradient>"
RIM, RED_RIM = "#D8432A", "#2A1512"   # the thin line round the yellow shapes and round the red ones
# the Y: deeper blue where the cover's shapes cross it, hard-edged as there, and the dark falling on the edge of its left arm
Y_OVER = ('<path d="M-20 -20H190V92H-20Z" fill="url(#y1)"/><path d="M-20 92H190V260H-20Z" fill="url(#y2)"/><path d="M80 -5L160 160" stroke="#0a1c44" stroke-width="13" fill="none" filter="url(#b)" opacity=".6"/>'
          '<path d="M316 49C328 80 341 115 347 155L352 240L312 217C296 205 278 193 250 184Z" fill="#0F6FC6"/>')
# the white H: the greys of the O, the W and the swoop seen through its legs
H_OVER = ('<path d="M-9 384L22 377C48 425 56 480 54 560H-9Z" fill="url(#h1)"/><path d="M22 377C48 425 56 480 54 560" stroke="#c9cbca" fill="none"/>'
          '<path d="M388 300L420 296V600H318L326 540Z" fill="url(#h2)" filter="url(#b)"/><path d="M-9 143C25 170 48 186 74 203V175C48 178 20 166 -9 143Z" fill="#c4c6c5" opacity=".75" filter="url(#n)"/>')
# the hand: the green of the blue shapes and the amber of the red ones under its yellow
HAND_OVER = ('<path d="M860 860H1140V1100H860Z" fill="url(#a1)"/><path d="M900 885L920 899L970 935C1010 962 1050 985 1088 1008C1050 990 1000 975 945 965L870 957V885Z" fill="url(#a2)"/>'
             '<path d="M870 1000L935 998C980 1002 1020 1022 1052 1048L1010 1100H870Z" fill="url(#a3)"/>'
             '<path d="M1150 620H1312V655L1301 702.5H1224L1220 687L1181 777H1150Z" fill="url(#a4)"/>')
def make():
    N = {}
    def L(name, c, fill, **a): P, w, h = letter(c); N[name] = piece(name, P, (0, 0, w, h), fill, **a)
    white = lambda *S: lin("w", 0, 0, 0, 558, *S)
    L("w-red", "W", "url(#g)", light="bevel", line=RED_RIM, defs=ramp((0, "#F2D0C6"), (.12, "#F2C0AE"), (.2, "#F2A98D"), (.3, "#EF9073"), (.42, "#ED6F59"), (.56, "#EB4B43"), (.7, "#E7363B"), (1, "#E22832")))
    L("h-yellow", "H", "url(#g)", line=RIM, defs=ramp((0, "#B9DB3E"), (.05, "#CCE231"), (.1, "#DAE626"), (.17, "#F6E31A"), (.25, "#FEF20A"), (.4, YEL)))
    L("y-blue", "Y", BLU, light="glint", over=Y_OVER, defs=lin("w", 205, 0, 345, 0, (0, "#fff", 1), (.34, "#fff", 1), (.37, "#fff", .85), (.77, "#fff", .8), (.8, "#fff", .4), (1, "#fff", .1))
        +lin("y1", 0, 0, 0, 92, (0, "#1257B0", 1), (1, "#1263BC", 1))+lin("y2", 0, 92, 0, 260, (0, "#0B7ACB", 1), (1, BLU, 0)))
    L("o-blue", "O", BLU, light="glint", defs=white((0, "#fff", .5), (.3, "#fff", 1), (1, "#fff", 1)))
    L("h-white", "H", "#fff", over=H_OVER, defs=lin("h1", 0, 380, 0, 558, (0, "#E8E9E8", 1), (.75, "#E2E3E2", 1), (1, "#CFD1D0", 1))+lin("h2", 0, 300, 0, 558, (0, "#DDDFDE", 1), (1, "#C6C9C7", 1)))
    L("w-yellow", "W", YEL, line=RIM)
    N["hand"] = piece("hand", free(HAND), box(HAND), YEL, line=RIM, over=HAND_OVER, defs=lin("a1", 880, 940, 1100, 985, (0, "#D6C41F", 1), (.45, "#E6D91A", .9), (1, YEL, 0))
        +lin("a2", 880, 930, 1088, 1008, (0, "#97B52C", 1), (.6, "#B4C426", .9), (1, "#D6D21E", .5))+lin("a3", 885, 1010, 1040, 1075, (0, "#9DB92B", 1), (.5, "#C2CC22", .8), (1, YEL, 0))
        +lin("a4", 0, 640, 0, 790, (0, "#D3B42A", 1), (.45, "#E0C423", 1), (1, "#F0DE16", .8)))
    N["swoop"] = piece("swoop", free(SWOOP), box(SWOOP), YEL, line=RIM)
    N["drip"] = piece("drip", free(DRIP), box(DRIP), "url(#g)", light="gloss", line=RED_RIM, defs=ramp((0, "#F7C6A4"), (.19, "#F4B08A"), (.33, "#F08C68"), (.46, "#ED6751"), (.56, "#EA4C42"), (.75, "#E42A34")))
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
