"""Pratt Young Alumni: invitations, the Alumni Day calendar, cards and pins, as flat vector.

    python3 young_alumni_print.py              # writes assets/pratt/ya-*.svg
    python3 young_alumni_print.py --type FONT  # first reads the letters it needs from Apercu Regular Pro into young_alumni_type.json
    python3 young_alumni_print.py --set        # places the turned letters again, into young_alumni_set.json

Two letters either cross by at least a whole stroke or stand clear of each other; place() sees to it and check() measures it.
All dates, times and places are from Pratt's own event pages. Pin sizes are the usual 3, 2 1/4 and 1 1/4 inch; thickness is estimated.
"""
import json, math, os, random, re, sys
from young_alumni_axo import COL, OUT, ABC, A, bar
from axo import iso, path as line_path, dashes, INK, HAIR, FINE
HERE = os.path.dirname(os.path.abspath(__file__)); TYPE, SET = (os.path.join(HERE, f"young_alumni_{n}.json") for n in ("type", "set"))
T = json.load(open(TYPE)) if os.path.exists(TYPE) else {"g": {}, "k": {}}
P = json.load(open(SET)) if os.path.exists(SET) else {}
ABC = {**ABC, **T.get("n", {})}   # figures from the font itself
USED = set(); MED = 30            # Medium from Regular: 15 units heavier each side, as in pratt_shapes.py
LOGO = json.load(open(os.path.join(HERE, "identity_shapes.json")))["pratt"]["logo"]
f_ = lambda v: f"{v:.2f}".rstrip("0").rstrip(".")

# ---------- set type ----------
def width(s, size, med, track):
    k = size/1000; w = sum(T["g"].get(c, [500])[0]+track for c in s)+sum(T["k"].get(a+b, 0) for a, b in zip(s, s[1:])); return (w-track)*k
def text(x, y, s, size, col="blk", med=False, track=None, align=0):
    """One line of Apercu; y is the baseline; align 0 left, .5 middle, 1 right. Capitals close, small type slightly open."""
    USED.update(s); track = (-12 if med else 8) if track is None else track; k = size/1000; o = ""; x -= width(s, size, med, track)*align; prev = ""
    for c in s:
        if c not in T["g"]: continue
        x += T["k"].get(prev+c, 0)*k; adv, d = T["g"][c]
        if d: o += f'<path transform="matrix({k:.5f} 0 0 {-k:.5f} {f_(x)} {f_(y)})" d="{d}"/>'
        x += (adv+track)*k; prev = c
    return f'<g fill="{COL[col]}"'+(f' stroke="{COL[col]}" stroke-width="{MED}" stroke-linejoin="miter"' if med else "")+f'>{o}</g>'
def lines(x, y, L, size, lead, **k): return "".join(text(x, y+i*lead, s, size, **k) for i, s in enumerate(L) if s)
def head(x, y, L, size, col="blk", **k): return lines(x, y+size*.7, L, size, size*.86, col=col, med=True, track=-22, **k)
def logo(x, y, h, col="blk"): return f'<path transform="translate({x} {y}) scale({h/LOGO["h"]:.5f})" fill="{COL[col]}" fill-rule="evenodd" d="{LOGO["d"]}"/>'

# ---------- turned letters ----------
def rings(d, n=8):
    o = []; x = y = 0; cur = []
    for c, a in re.findall(r"([MLHVCZ])([^MLHVCZ]*)", d):
        v = [float(t) for t in re.findall(r"-?\d*\.?\d+", a)]
        if c == "M": cur = [(v[0], v[1])]; v = v[2:]; o.append(cur); x, y = cur[-1]; c = "L"
        if c == "L": cur += list(zip(v[::2], v[1::2]))
        elif c == "H": cur += [(t, y) for t in v]
        elif c == "V": cur += [(x, t) for t in v]
        elif c == "C":
            for i in range(0, len(v), 6):
                p = [cur[-1]]+list(zip(v[i:i+6:2], v[i+1:i+6:2])); cur += [tuple((1-t)**3*p[0][j]+3*(1-t)**2*t*p[1][j]+3*(1-t)*t*t*p[2][j]+t**3*p[3][j] for j in (0, 1)) for t in (m/n for m in range(1, n+1))]
        if cur: x, y = cur[-1]
    return o
def mat(l):
    c, k, x, y, r, s = l; q, z = math.cos(r)*s, math.sin(r)*s; w = ABC[c][0]; return q, z, x-q*w/2+z*350, y-z*w/2-q*350
def glyph(l):
    q, z, e, f = mat(l); w, d, b = ABC[l[0]][:3]; return f'<path transform="matrix({q:.5f} {z:.5f} {-z:.5f} {q:.5f} {f_(e)} {f_(f)})" fill="{COL[l[1]]}" stroke="{COL[l[1]]}" stroke-width="{b}" fill-rule="evenodd" d="{d}"/>'
def mask(l, box, up):
    import cv2, numpy as np
    q, z, e, f = mat(l); x0, y0, w, h = box; m = np.zeros((int(h*up), int(w*up)), np.uint8)
    R = [np.round(np.array([((q*a-z*b+e-x0)*up*16, (z*a+q*b+f-y0)*up*16) for a, b in r])).astype(np.int32) for r in rings(ABC[l[0]][1])]
    cv2.fillPoly(m, R, 1, shift=4); b = ABC[l[0]][2]*l[5]*up
    if b >= 1: cv2.polylines(m, R, True, 1, max(1, round(b)), shift=4)
    return m
STROKE = 114                      # a stem of the Medium, in units
def pairs(L, box):
    """For each two letters: how thick their crossing is and how far apart they stand, both in stems."""
    import cv2, numpy as np
    up = 14/(STROKE*L[0][5]); M = [mask(l, box, up) for l in L]; D = [cv2.distanceTransform(1-m, cv2.DIST_L2, 3) for m in M]; o = []
    for i in range(len(L)):
        for j in range(i):
            both = M[i] & M[j]; a = 2*float(cv2.distanceTransform(np.pad(both, 1), cv2.DIST_L2, 3).max())/14 if both.any() else 0; o.append((i, j, a, 0 if a else float(D[i][M[j] > 0].min())/14))
    return o, M
CROSS, CLEAR = .8, .3             # how thick the crossing is at its thickest, and the least gap; in stems
def bad(o): return [(i, j, round(a, 2), round(g, 2)) for i, j, a, g in o if (a and a < CROSS) or (not a and g < CLEAR)]
def cost(L, home, box, inside, want):
    import numpy as np
    o, M = pairs(L, box); s = L[0][5]*700
    c = sum(6+4*(CROSS-a) if a and a < CROSS else 6+8*(CLEAR-g) if not a and g < CLEAR else .5*max(0, a-1.6)**2 for _, _, a, g in o)
    c += 1.6*abs(sum(1 for t in o if t[2])-want)
    c += sum(((l[2]-h[2])**2+(l[3]-h[3])**2)/s**2*5+(l[4]-h[4])**2*3 for l, h in zip(L, home))
    for m in M: c += 60*float((m*(1-inside)).sum())/max(1, m.sum())
    return c
def place(name, home, box, want, r=None, seed=5, steps=2600):
    """Moves and turns the letters a little from where they were put until the rule holds. r: keep inside a circle of this radius round 0."""
    import numpy as np
    rnd = random.Random(seed); up = 14/(STROKE*home[0][5]); H, W = int(box[3]*up), int(box[2]*up); inside = np.zeros((H, W), np.uint8); e = int(16*up); inside[e:H-e, e:W-e] = 1
    if name == "cover": inside[int(640*up):, int(420*up):] = 0        # the logo
    if r: y, x = np.mgrid[:H, :W]; inside = (((x/up+box[0])**2+(y/up+box[1])**2) < r*r).astype(np.uint8)
    L = [list(l) for l in home]; c = cost(L, home, box, inside, want); best = (c, [l[:] for l in L]); s = home[0][5]*700
    for t in range(steps):
        h = 1-t/steps; i = rnd.randrange(len(L)); old = L[i][:]
        L[i][2] += rnd.gauss(0, .1*s*h+.01*s); L[i][3] += rnd.gauss(0, .1*s*h+.01*s); L[i][4] += rnd.gauss(0, .1*h+.01)
        n = cost(L, home, box, inside, want)
        if n < c or rnd.random() < math.exp((c-n)/(.6*h+1e-3)): c = n
        else: L[i] = old
        if c < best[0]: best = (c, [l[:] for l in L])
    P[name] = [[l[0], l[1]]+[round(v, 4) for v in l[2:]] for l in best[1]]; o, _ = pairs(P[name], box); print(name, "cost", round(best[0], 2), "crossings", sum(1 for t in o if t[2]), "left to fix", bad(o))
def turned(name): return "".join(glyph(l) for l in P[name])

def row(s, cols, x, y, k, gap, turn): # letters side by side, as a start
    o = []; x0 = x
    for c, col, r in zip(s, cols, turn): w = ABC[c][0]*k; o.append([c, col, x0+w/2, y, r, k]); x0 += w+gap
    return o
def homes():
    k = .222; R = lambda *a: [t for r in a for t in r]
    yield "cover", R(row("YOU", ["blk", "wht", "org"], 34, 104, k, 24, (0, 0, -.2)), row("NG", ["blu", "nav"], 60, 264, k, 14, (.12, -.1)),
                     row("ALU", ["wht", "org", "blk"], 60, 422, k, 28, (0, 0, .16)), row("MNI", ["nav", "blu", "wht"], 44, 584, k, 26, (-.12, .2, -.1))), (0, 0, 500, 700), 6, None
    yield "n18", [["1", "org", 180, 432, -.12, .44], ["8", "blu", 286, 436, .1, .44]], (0, 0, 500, 700), 1, None
    yield "n28", [["2", "yel", 160, 432, -.1, .44], ["8", "org", 300, 436, .14, .44]], (0, 0, 500, 700), 1, None
    yield "n29", [["2", "org", 0, 0, -.12, .1], ["9", "blu", 48, 2, .12, .1]], (-60, -60, 170, 120), 1, None
    for n, c in (("w", ("nav", "org", "blu", "yel", "org", "blu", "yel", "nav", "org", "blu", "nav")), ("y", ("blk", "wht", "org", "wht", "nav", "wht", "org", "blu", "blk", "wht", "org")), ("k", ("blu", "wht", "org", "yel", "blu", "org", "yel", "wht", "blu", "yel", "org"))):
        k = .058; yield "pin-"+n, R(row("YOUNG", c[:5], -72, -21, k, -1, (0, .1, -.22, .06, -.12)), row("ALUMNI", c[5:], -74, 23, k, -1, (0, 0, .14, .24, -.12, .1))), (-100, -100, 200, 200), 5, 88
    for n, c in (("w", ("org", "nav")), ("b", ("yel", "wht")), ("o", ("wht", "blk"))):
        yield "ya-"+n, [["Y", c[0], -24, -12, -.14, .15], ["A", c[1], 26, 14, .12, .15]], (-100, -100, 200, 200), 1, 88

# ---------- the prints ----------
def sheet(name, w, h, *panels):
    """panels: [x, y, w, h, ground, art]. White paper on the white page has a hairline edge."""
    m = 1; s = "".join(f'<g transform="translate({x} {y})"><clipPath id="c{i}"><path d="M0 0H{a}V{b}H0Z"/></clipPath><path fill="{COL[g]}" d="M0 0H{a}V{b}H0Z"/><g clip-path="url(#c{i})">{art}</g>'
        +(f'<path fill="none" stroke="{INK}" stroke-width=".8" d="M0 0H{a}V{b}H0Z"/>' if g == "wht" else "")+"</g>" for i, (x, y, a, b, g, art) in enumerate(panels))
    return save(name, (-m, -m, w+2*m, h+2*m), s)
def save(name, box, s):
    open(f"{OUT}ya-{name}.svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{" ".join(f_(v) for v in box)}">{s}</svg>'); N[name] = {"w": round(box[2]), "h": round(box[3])}
N = {}
PLACE = ["Pratt Institute", "200 Willoughby Avenue", "Brooklyn, NY 11205"]
def cover(): sheet("invite", 500, 700, (0, 0, 500, 700, "yel", turned("cover")+logo(436, 662, 15)))
def event(name, ground, ink, title, month, num, left, right):
    s = head(28, 28, title, 47, ink)+num+text(28, 246, month, 47, ink, med=True, track=-22)
    s += lines(28, 640, left, 11.5, 15.5, col=ink)+lines(262, 640, right, 11.5, 15.5, col=ink)+logo(436, 662, 15, ink)
    sheet(name, 500, 700, (0, 0, 500, 700, ground, s))
def big(c, col, x, y, k, r=0): return glyph([c, col, x, y, r, k])
def calendar():
    W, H = 1100, 780; s = head(W/2, 40, ["SEPTEMBER 2018"], 62, align=.5); y = 128; k = .0737*1.0; day = "Saturday Sunday Monday Tuesday Wednesday Thursday Friday".split(); n = 1
    for c in (5, 6, 5, 4, 4, 3, 3):
        items = []
        for _ in range(c): items.append(str(n)); n += 1
        size = 82; ws = [width(t, size, True, -30) for t in items]; gap = 13; x = W/2-(sum(ws)+gap*(c-1))/2
        for t, w in zip(items, ws):
            d = int(t); s += text(x+w/2, y, day[(d-1) % 7], 8.2, {20: "blu", 29: "org"}.get(d, "blk"), align=.5)
            if d == 29: s += f'<g transform="translate({x+w/2-20:.1f} {y+38})">{turned("n29")}</g>'
            else: s += text(x, y+66, t, size, "blu" if d == 20 else "blk", med=True, track=-30)
            x += w+gap
        y += 88
    L = head(32, 40, ["ALUMNI DAY"], 25, "org")+lines(32, 78, ["September 29, 2018", "10:30 AM–10:30 PM"], 12.5, 17, col="org")
    L += lines(32, 130, ["Brooklyn campus"]+PLACE[1:], 12.5, 17)+lines(32, 200, ["Online registration", "closes September 20"], 12.5, 17, col="blu")
    R = lines(872, 57, ["Creative workshops", "and discussions", "", "Plein-air sketching and", "live horse drawing", "in the Rose Garden", "", "Campus Gallery Hop", "and Wine social mixer", "", "“Best in Class” dinner", "2018 Alumni Achievement Award", "50th Reunion Class", "", "“After Dark” party"], 12.5, 17)
    sheet("calendar", W, H, (0, 0, W, H, "wht", s+L+R+logo(32, H-50, 18)))
def cards():
    f = f'<g transform="translate(122 88) scale(1.3)">{turned("pin-k")}</g>'+lines(16, 184, ["Mentorship Program"], 9.6, 13, col="wht")+logo(296, 173, 11, "wht")
    b = head(16, 16, ["YOUNG ALUMNI"], 19)+lines(16, 47, ["Mentorship Program"], 9.6, 13)+lines(16, 146, PLACE, 9.6, 13)+lines(190, 159, ["Office of Alumni Engagement", "alumni@pratt.edu"], 9.6, 13)+logo(296, 17, 11)
    sheet("cards", 350, 430, (0, 0, 350, 200, "blk", f), (0, 230, 350, 200, "wht", b))

# ---------- pins ----------
def hull(Q):
    Q = sorted(set(Q)); h = []
    for S in (Q, Q[::-1]):
        a = []
        for p in S:
            while len(a) > 1 and (a[-1][0]-a[-2][0])*(p[1]-a[-2][1])-(a[-1][1]-a[-2][1])*(p[0]-a[-2][0]) <= 0: a.pop()
            a.append(p)
        h += a[:-1]
    return h
def ring(V, x, y, z, r, n=96): return [V((x+r*math.cos(2*math.pi*i/n), y, z+r*math.sin(2*math.pi*i/n))) for i in range(n)]
DOME = [(1, .06), (1, .13), (.975, .2), (.92, .255)]       # radius, height, of a pin of radius 1
def face(V, x, y, z, r, turn, art, clip, i):
    """Artwork drawn 100 units to the radius, laid on the pin; it runs over the edge."""
    c, q = math.cos(turn)*r/100, math.sin(turn)*r/100; o = V((x, y, z)); u = V((x+c, y, z+q)); w = V((x-q, y, z+c))
    m = (u[0]-o[0], u[1]-o[1], w[0]-o[0], w[1]-o[1], *o)
    return f'<clipPath id="p{i}"><path d="{line_path(clip)}"/></clipPath><g clip-path="url(#p{i})"><g transform="matrix({" ".join(f"{v:.5f}" for v in m)})">{art}</g></g>'
pen = lambda d, w=HAIR, c=INK: f'<path fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round" d="{d}"/>'
def pin(V, x, z, r, turn, ground, art, i, y=0):
    R = [ring(V, x, y+h*r, z, a*r) for a, h in DOME]; body = hull([p for q in R for p in q]); edge = INK if ground == "wht" else COL[ground]
    s = f'<path fill="{COL[ground]}" stroke="{INK}" stroke-width="{HAIR}" d="{line_path(body)}"/>'
    return s+face(V, x, y+.255*r, z, r, turn, art, body, i)+(pen(line_path(R[3]), FINE) if ground == "wht" else pen(line_path(R[3]), FINE, "#111" if ground != "blk" else "#fff"))+pen(line_path(body))
def back(V, x, z, r, turn, y=0):
    """Lying on its face: the rolled edge, the sunk back and the wire pin across it."""
    h = .2*r; R = [ring(V, x, y+a*r, z, b*r) for b, a in ((.92, 0), (1, .1), (1, .17), (.95, .2))]; s = f'<path fill="#fff" d="{line_path(hull([p for q in R for p in q]))}"/>'+pen(line_path(hull([p for q in R for p in q])))
    s += pen(line_path(ring(V, x, y+h, z, .95*r)), FINE)+pen(line_path(ring(V, x, y+h, z, .8*r)))+pen(line_path(ring(V, x, y+h*.6, z, .76*r)), FINE)
    c, q = math.cos(turn), math.sin(turn); at = lambda a, b: V((x+(a*c-b*q)*r, y+h*1.1, z+(a*q+b*c)*r))
    arc = lambda cx, cy, rr, a, b: [at(cx+rr*math.cos(a+(b-a)*t/20), cy+rr*math.sin(a+(b-a)*t/20)) for t in range(21)]
    pi = math.pi; fix = arc(0, 0, .77, -.75*pi, .06*pi); arm = [at(.6, .1), at(-.42, -.02)]+arc(-.5, -.1, .11, .5*pi, 2.2*pi)[:21]
    wire = lambda Q: pen(line_path(Q, False), 3.4)+pen(line_path(Q, False), 1.8, "#fff")
    return s+wire(fix)+wire([at(-.545, -.545), at(-.5, -.21)])+wire(arm)+wire([at(.755, .145), at(.62, .2), at(.52, .1)])
def bars(seed, cols, n=17):
    rnd = random.Random(seed); put = []; o = ""; t = 0
    while len(put) < n and t < 4000:
        t += 1; a, x, y, l = rnd.uniform(0, math.pi), rnd.uniform(-92, 92), rnd.uniform(-92, 92), rnd.uniform(26, 38); e = (x-math.cos(a)*l/2, y-math.sin(a)*l/2, x+math.cos(a)*l/2, y+math.sin(a)*l/2)
        
        if max(math.hypot(*e[:2]), math.hypot(*e[2:])) > 86: continue
        S = [(e[0]+(e[2]-e[0])*i/8, e[1]+(e[3]-e[1])*i/8) for i in range(9)]
        if all(math.dist(p, q) > 15 for Q in put for p in Q for q in S): put.append(S); o += bar(cols[len(put) % len(cols)], *e, 7)
    return o
def mark(col, w=124): h = w*LOGO["h"]/LOGO["w"]; return logo(-w/2, -h/2, h, col)
def arts():
    return {"w": ("wht", turned("pin-w")), "y": ("yel", turned("pin-y")), "k": ("blk", turned("pin-k")), "aw": ("wht", turned("ya-w")), "ab": ("blu", turned("ya-b")), "ao": ("org", turned("ya-o")),
            "by": ("yel", bars(4, ["blk", "wht", "org"])), "bk": ("blk", bars(9, ["org", "blu", "yel", "wht"])), "bw": ("wht", bars(12, ["org", "blu", "yel", "nav"])), "p": ("wht", mark("blk")), "pn": ("nav", mark("wht"))}
PINS = [("y", 1.5), ("w", 1.5), ("k", 1.5), ("w", 1.5), ("y", 1.5), ("k", 1.12), ("ab", 1.12), ("back", 1.12), ("bk", 1.12), ("y", 1.12), ("ao", 1.12), ("p", .62), ("pn", .62), ("by", .62), ("bw", .62), ("aw", .62), ("ao", .62), ("back", .62), ("aw", .62)]
def scatter(w=12.6, d=10.4, gap=.24):
    """Thrown on a table, large ones first, none touching: the tightest of many throws. [art, radius, x, z, turn]"""
    best = None
    for seed in range(260):
        rnd = random.Random(seed); o = []
        for a, r in PINS:
            c = [(rnd.uniform(r, w-r), rnd.uniform(r, d-r)) for _ in range(160)]
            c = [(x, z) for x, z in c if all(math.dist((x, z), q[2:4]) > r+q[1]+gap for q in o)]
            if not c: break
            # beside its neighbours, but away from its own kind
            x, z = min(c, key=lambda p: sum(sorted(math.dist(p, q[2:4])-r-q[1] for q in o)[:3])-.35*min([9]+[math.dist(p, q[2:4]) for q in o if q[0] == a])); o.append((a, r, x, z, rnd.uniform(-.55, .55)))
        else:
            m = lambda i: max(q[i]+q[1] for q in o)-min(q[i]-q[1] for q in o); k = m(2)*m(3)
            if best is None or k < best[0]: best = (k, o)
    return best[1]
def field(name, V):
    """The table is turned 45 degrees, so its near edge runs level on the page."""
    A_ = arts(); s = ""; c = math.sqrt(.5); F = [(a, r, (x-z)*c, (x+z)*c, t+math.pi/4) for a, r, x, z, t in scatter()]
    for i, (a, r, x, z, t) in sorted(enumerate(F), key=lambda t: V((t[1][2], 0, t[1][3]))[1]): s += back(V, x, z, r, t) if a == "back" else pin(V, x, z, r, t, *A_[a], i)
    Q = [p for a, r, x, z, t in F for y in (0, .26*r) for p in ring(V, x, y, z, r)]; x0, y0 = min(p[0] for p in Q)-3, min(p[1] for p in Q)-3
    save(name, (x0, y0, max(p[0] for p in Q)+3-x0, max(p[1] for p in Q)+3-y0), s)
def parts():
    """One pin taken apart, upwards: the back with its wire, the steel shell, the printed paper, the clear film."""
    V = iso(100); A_ = arts(); g, art = A_["y"]; s = back(V, 0, 0, 1.12, .9); up = [0, 1.3, 2.7, 4.55]; s = dashes(V, *[[(a, .2, a), (a, up[3], a)] for a in (-.79, .79)])+s
    R = [ring(V, 0, up[1]+h*1.12, 0, a*1.12) for a, h in DOME]; b = hull([p for q in R for p in q]); s += f'<path fill="#fff" d="{line_path(b)}"/>'+pen(line_path(b))+pen(line_path(R[3]), FINE)
    c = ring(V, 0, up[2], 0, 1.24); s += f'<path fill="{COL[g]}" d="{line_path(c)}"/>'+face(V, 0, up[2], 0, 1.12, .62, art, c, "part")+pen(line_path(c))
    d = ring(V, 0, up[3], 0, 1.24); s += pen(line_path(d))
    Q = c+d+R[0]+ring(V, 0, 0, 0, 1.12); x0, y0 = min(p[0] for p in Q)-3, min(p[1] for p in Q)-3; save("pin-parts", (x0, y0, max(p[0] for p in Q)+3-x0, max(p[1] for p in Q)+3-y0), s)

def read_type(font):
    """Outlines and kerning of only the characters used here."""
    from fontTools.ttLib import TTFont
    from fontTools.pens.svgPathPen import SVGPathPen
    F = TTFont(font); cm, gs = F.getBestCmap(), F.getGlyphSet(); G = {}; n = {}
    for c in sorted(USED):
        p = SVGPathPen(gs, lambda v: f"{round(v):g}"); gs[cm[ord(c)]].draw(p); G[c] = [gs[cm[ord(c)]].width, p.getCommands()]; n[cm[ord(c)]] = c
    from fontTools.pens.boundsPen import BoundsPen
    from fontTools.pens.transformPen import TransformPen
    D = {}; q = .959
    for c in "0123456789":
        b = BoundsPen(gs); gs[cm[ord(c)]].draw(b); x0, _, x1, _ = b.bounds; p = SVGPathPen(gs, lambda v: f"{round(v, 1):g}")
        gs[cm[ord(c)]].draw(TransformPen(p, (1.015*q, 0, 0, -q, -x0*1.015*q, 700-350*(1-q)))); D[c] = [round((x1-x0)*1.015*q), p.getCommands(), round(30*q, 1)]
    K = {}; g = F["GPOS"].table; ids = {i for f in g.FeatureList.FeatureRecord if f.FeatureTag == "kern" for i in f.Feature.LookupListIndex}
    for i in sorted(ids):
        for st in g.LookupList.Lookup[i].SubTable:
            st = getattr(st, "ExtSubTable", st)
            if st.LookupType != 2: continue
            for a in set(st.Coverage.glyphs) & set(n):
                if st.Format == 1: it = [(r.SecondGlyph, r.Value1) for r in st.PairSet[st.Coverage.glyphs.index(a)].PairValueRecord]
                else: c1 = st.ClassDef1.classDefs.get(a, 0); it = [(b, st.Class1Record[c1].Class2Record[st.ClassDef2.classDefs.get(b, 0)].Value1) for b in n]
                for b, v in it:
                    if b in n and v and getattr(v, "XAdvance", 0): K.setdefault(n[a]+n[b], v.XAdvance)
    json.dump({"g": G, "k": K, "n": D}, open(TYPE, "w"), ensure_ascii=False, separators=(",", ":")); T.update(g=G, k=K); ABC.update(D); print(len(G), "characters,", len(K), "kerns")

def make():
    cover()
    event("bbq", "wht", "blk", ["YOUNG ALUMNI", "SUMMER BBQ"], "JULY", turned("n18"), ["July 18, 2025", "5:30–7:30 PM", "Classes of 2014–2025"], ["East Hall Plaza", "Pratt Institute", "Brooklyn, NY 11205"])
    event("mixer", "blk", "wht", ["PRATT ALUMNI", "BOSTON NETWORK", "MIXER"], "FEBRUARY", turned("n28"), ["Thursday, February 28, 2019", "6:30–9:30 PM"], ["The Ginger Man", "148 State Street", "Boston, MA 02109"])
    event("game", "blu", "blk", ["PRATT ALUMNI-", "STUDENT GAME", "NIGHT"], "APRIL", big("2", "yel", 170, 434, .44, -.12), ["April 2, 2026", "6:30–8:00 PM"], ["Game Arts Center", "Myrtle Hall, 3rd Floor", "Brooklyn, NY 11205"])
    calendar(); cards(); field("pins", iso(64)); parts()
def html(r, ver):
    """The printed pieces and the pins, for the Young Alumni section."""
    N = json.load(open(os.path.join(HERE, OUT, "ya.json")))
    fig = lambda n, alt: f'<figure class="ya-fig"><img src="{r}{OUT}ya-{n}.svg?v={ver}" width="{N[n]["w"]}" height="{N[n]["h"]}" alt="{alt}" loading="lazy" decoding="async"></figure>'
    return ('<div class="ya-cards">'+fig("invite", "Young Alumni invitation, yellow: the name in large turned letters, black, white, orange and blue, crossing one another")
        +fig("bbq", "Invitation to the Young Alumni Summer BBQ, July 18, 2025, 5:30 to 7:30 PM, East Hall Plaza, Pratt Institute, Brooklyn")
        +fig("mixer", "Invitation to the Pratt Alumni Boston Network Mixer, Thursday, February 28, 2019, 6:30 to 9:30 PM, The Ginger Man, 148 State Street, Boston")
        +fig("game", "Invitation to the Pratt Alumni-Student Game Night, April 2, 2026, 6:30 to 8:00 PM, Game Arts Center, Myrtle Hall, Brooklyn")
        +'</div><div class="ya-wide">'+fig("calendar", "Alumni Day calendar, September 2018, in large figures: the 29th, Alumni Day, in orange and blue, and the 20th, when registration closes, in blue")
        +'</div><div class="ya-wide">'+fig("pins", "Line drawing of Young Alumni pins scattered on a table, in isometric view, with the name in turned coloured letters; two lie on their face and show the wire pin")
        +'</div><div class="ya-pair">'+fig("pin-parts", "One pin taken apart, in isometric view: clear film, printed paper, steel shell, and the back with its wire")+fig("cards", "Young Alumni Mentorship Program card, black front and white back")+'</div>')

if __name__ == "__main__":
    os.chdir(HERE); a = sys.argv
    if "--one" in a: h = next(h for h in homes() if h[0] == a[-1]); place(*h); print(json.dumps({h[0]: P[h[0]]})); sys.exit()
    if "--type" in a: make(); read_type(a[a.index("--type")+1])
    if "--set" in a:
        import subprocess
        X = [subprocess.Popen([sys.executable, __file__, "--one", h[0]], stdout=subprocess.PIPE, text=True) for h in homes()]
        for x in X: note, got = x.communicate()[0].strip().rsplit("\n", 1); print(note); P.update(json.loads(got))
        json.dump(P, open(SET, "w"), separators=(",", ":"))
    make(); J = json.load(open(OUT+"ya.json")); J.update(N); json.dump(J, open(OUT+"ya.json", "w"), indent=1)
    B = {h[0]: h[2] for h in homes()}; print({n: bad(pairs(L, B[n])[0]) for n, L in P.items() if bad(pairs(L, B[n])[0])} or "every pair crosses fully or stands clear")
