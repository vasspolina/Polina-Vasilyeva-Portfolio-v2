"""Pratt Young Alumni: invitations, the Alumni Day calendar, card and pins, as flat vector.

    python3 young_alumni_print.py              # writes assets/pratt/ya-*.svg
    python3 young_alumni_print.py --type FONT  # first reads the letters it needs from Apercu Regular Pro into young_alumni_type.json
    python3 young_alumni_print.py --set        # places the turned letters again, into young_alumni_set.json

The name in turned letters is always the T-shirt's own arrangement, mix(). One margin M on every piece, the same as around the logo; capitals hang
from it at the top and the last baselines stand on it at the bottom. One small size, SM. Turned figures cross by a whole stroke or stand clear; place().
Dates and places are from Pratt's event pages and the 2017 Young Alumni email. Pin sizes are the usual 3 and 1 1/4 inch; thickness is estimated.
"""
import json, math, os, random, re, sys
from young_alumni_axo import COL, OUT, ABC, A, letter, shirt_l, L_, hull
from axo import path as line_path, INK, HAIR, FINE
HERE = os.path.dirname(os.path.abspath(__file__)); TYPE, SET = (os.path.join(HERE, f"young_alumni_{n}.json") for n in ("type", "set"))
T = json.load(open(TYPE)) if os.path.exists(TYPE) else {"g": {}, "k": {}}
P = json.load(open(SET)) if os.path.exists(SET) else {}
ABC = {**ABC, **T.get("n", {})}   # figures from the font itself
USED = set(); M = 28; SM = 15; LEAD = 20   # the margin, the small size and its line, in hundredths of an inch
LOGO = json.load(open(os.path.join(HERE, "identity_shapes.json")))["pratt"]["logo"]
f_ = lambda v: f"{v:.2f}".rstrip("0").rstrip(".")

# ---------- set type ----------
# Spacing after Jost Hochuli, Detail in Typography: small type a little open, close word spaces, capitals opened, more when smaller; an en dash
# free of its neighbours; large letters and figures by the white between them, not by the font's table. Wide capitals are a choice and stay wide.
LARGE = 24; WORD = 225
_prof = {}
def profile(G, c):
    """The white left and right of a letter at each height, from its box."""
    if (id(G), c) not in _prof:
        rows = range(20, 690, 15); X = {q: [] for q in rows}
        for g in rings(G[c][1]):
            for (a, b), (d, e) in zip(g, g[1:]+g[:1]):
                for q in rows:
                    if (b <= q < e) or (e <= q < b): X[q].append(a+(d-a)*(q-b)/(e-b))
        _prof[id(G), c] = [(min(v), G[c][0]-max(v)) if v else (999, 999) for v in X.values()]
    return _prof[id(G), c]
def white(G, a, b):
    """How far b must move for the white between a and b to equal that between two upright stems."""
    P = [p[1]+q[0] for p, q in zip(profile(G, a), profile(G, b))]; least = min(P); H = [p[1]+q[0] for p, q in zip(profile(G, "H"), profile(G, "H"))]
    see = lambda v: sum(min(t, min(v)+190) for t in v)/len(v)     # deep hollows count only so far
    d = (see(H)*.93-see(P))*.8; return max(d, 52-least)
def after(G, K, s, i, size, track):
    """What is added after letter i of the line, in thousandths."""
    if i == len(s)-1: return 0
    a, b = s[i], s[i+1]; al = lambda c: c.isalnum() and c in G and G[c][1]; o = track
    if size >= LARGE and al(a) and al(b): o += white(G, a, b)
    else: o += K.get(a+b, 0)
    if size < LARGE:
        if a.isupper() and b.isupper(): o += 38
        if "–" in (a, b): o += 34
        if a == "1" and b == "1": o -= 14
    if a == " ": o += (WORD if size < LARGE else WORD-25)-G[" "][0]
    return o
def width(s, size=None, track=6):
    size = size or SM; return sum(T["g"].get(c, [500])[0]+after(T["g"], T["k"], s, i, size, track) for i, c in enumerate(s))*size/1000
def side(c, right=False):
    """The white a letter carries on its left or right, taken off so that every line starts on the margin itself."""
    if c not in T["g"] or not T["g"][c][1]: return 0
    X = [p[0] for r in rings(T["g"][c][1]) for p in r]; return T["g"][c][0]-max(X) if right else min(X)
def text(x, y, s, size=SM, col="blk", track=6, align=0, cols=None):
    """One line of Apercu Regular; y is the baseline; align 0 left, .5 middle, 1 right; cols: a colour for each letter."""
    USED.update(s+"H"); k = size/1000; o = ""; x += -width(s, size, track)*align-side(s[0])*k*(1-align)+side(s[-1], True)*k*align+(side(s[-1], True)-side(s[0]))*k*.5*(align == .5)
    for i, c in enumerate(s):
        if c not in T["g"]: continue
        adv, d = T["g"][c]
        if d: o += f'<path transform="matrix({k:.5f} 0 0 {-k:.5f} {f_(x)} {f_(y)})"'+(f' fill="{COL[cols[i]]}"' if cols else "")+f' d="{d}"/>'
        x += (adv+after(T["g"], T["k"], s, i, size, track))*k
    return f'<g fill="{COL[col]}">{o}</g>'
CAP = .7                          # capitals, of the size
def top(x, y, L, size=SM, lead=None, **k):
    """Lines hung by their capitals from y."""
    return "".join(text(x, y+size*CAP+i*(lead or LEAD), s, size, **k) for i, s in enumerate(L) if s)
def foot(x, y, L, **k): return "".join(text(x, y-(len(L)-1-i)*LEAD, s, **k) for i, s in enumerate(L) if s)   # the last line stands on y
def head(x, y, L, size, track=60, **k): return top(x, y, L, size, size*.98, track=track, **k)
LH = 18; LW = LH*LOGO["w"]/LOGO["h"]
def logo(x, y, h, col="blk"): return f'<path transform="translate({x:.2f} {y:.2f}) scale({h/LOGO["h"]:.5f})" fill="{COL[col]}" fill-rule="evenodd" d="{LOGO["d"]}"/>'
def corner(w, h, col="blk"): return logo(w-M-LW, h-M-LH, LH, col)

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
def turned(name): return "".join(glyph(l) for l in P.get(name, []))

def homes():
    for a, b, d in (("n24", "4", "blu"), ("n28", "8", "org")): yield a, [["2", "org" if d == "blu" else "yel", 160, 424, -.1, .44], [b, d, 306, 428, .14, .44]], (0, 0, 500, 700), 1, None
def ink(l):
    """The points of one letter of the T-shirt, where it lies."""
    if l[0] == "L": return rings(L_)[0]
    c, _, x, y, r, sx, sy = l; w = ABC[c][0]; q, z = math.cos(r), math.sin(r); return [(x+q*sx*(a-w/2)-z*sy*(b-350), y+z*sx*(a-w/2)+q*sy*(b-350)) for g in rings(ABC[c][1]) for a, b in g]
INKS = [p for l in A["shirt"] for p in ink(l)]
def mix(x, y, w=None, h=None, r=None, swap={}):
    """The turned letters of the T-shirt, order and place untouched: from corner x y to a width or height, or inside a circle r round x y.
    swap: another colour for a letter that has the colour of the ground."""
    X, Y = [p[0] for p in INKS], [p[1] for p in INKS]; x0, x1, y0, y1 = min(X), max(X), min(Y), max(Y)
    if r:
        cx, cy = (x0+x1)/2, (y0+y1)/2; far = lambda c: max(math.dist(c, p) for p in INKS)
        for t in range(400): p = max(INKS, key=lambda p: math.dist((cx, cy), p)); cx += (p[0]-cx)/(t+2); cy += (p[1]-cy)/(t+2)
        k = r/far((cx, cy)); m = (x-cx*k, y-cy*k)
    else: k = w/(x1-x0) if w else h/(y1-y0); m = (x-x0*k, y-y0*k)
    s = "".join(shirt_l(swap.get(l[1], l[1])) if l[0] == "L" else letter(l[0], swap.get(l[1], l[1]), *l[2:]) for l in A["shirt"])
    return f'<g transform="translate({f_(m[0])} {f_(m[1])}) scale({k:.5f})">{s}</g>'
YEL, WHT, BLU = {"yel": "blk"}, {"wht": "blk"}, {"blu": "blk"}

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
def cover(): sheet("invite", 500, 700, (0, 0, 500, 700, "yel", mix(M, M, w=500-2*M, swap=YEL)+foot(M, 700-M, ["The next big thing is here."])+corner(500, 700)))
def event(name, ground, ink, title, month, num, left, right):
    s = head(M, M, title, 41, col=ink)+num+head(M, M+41*.98*3+22, [month], 41, col=ink)+foot(M, 700-M, left, col=ink)+foot(262, 700-M, right, col=ink)+corner(500, 700, ink)
    sheet(name, 500, 700, (0, 0, 500, 700, ground, s))
def big(c, col, x, y, k, r=0): return glyph([c, col, x, y, r, k])
def calendar():
    """The month as a programme sheet: weekdays written once, a hairline between weeks and no frames, everything hung from the line above it and
    flush with its day; the title and the logo hang from the top margin, the programme of the 29th in the days after the 30th."""
    W, H, size, rows, top_, bot = 1240, 820, 66, 6, 136, 664; col = (W-2*M)/7; X = lambda c: M+c*col; pad = 13; step = (bot-top_)/(rows-1); Y = lambda r: top_+r*step
    s = "".join(top(X(i), top_-26, [d]) for i, d in enumerate("Sunday Monday Tuesday Wednesday Thursday Friday Saturday".split()))
    s += "".join(f'<path stroke="{INK}" stroke-width=".9" d="M{M} {Y(r):.1f}H{W-M}"/>' for r in range(rows))
    s += head(X(0), M, ["SEPTEMBER 2018"], size, 150)
    for d in range(1, 31):
        r, c = divmod(d+5, 7); s += text(X(c), Y(r)+pad+size*CAP, str(d), size, "blu" if d == 20 else "blk", 20, 0, ["org", "blu"] if d == 29 else None)
    note = lambda d, L, col: top(X((d+5) % 7), Y((d+5)//7)+pad+size*CAP+10, L, lead=17, col=col)
    s += note(20, ["Online registration", "closes September 20"], "blu")+note(29, ["Alumni Day"], "org")
    y = Y(5)+pad; s += top(X(1), y, ["September 29, 2018", "10:30 AM–10:30 PM"], col="org")+top(X(1), y+60, ["Brooklyn campus"]+PLACE[1:])
    for c, L in ((3, ["Creative workshops", "and discussions", "", "Plein-air sketching", "and live horse drawing", "in the Rose Garden"]), (4, ["Campus Gallery Hop", "and Wine social mixer"]), (5, ["“Best in Class” dinner", "2018 Alumni", "Achievement Award", "50th Reunion Class"]), (6, ["“After Dark” party"])): s += top(X(c), y, L)
    sheet("calendar", W, H, (0, 0, W, H, "wht", s+corner(W, M+LH+M)))
def cards():
    f = mix(M, M, h=200-2*M)+top(350-M-width("Mentorship", SM), M, ["Mentorship", "Program"], col="wht")+corner(350, 200, "wht")
    b = top(M, M, ["Office of Alumni Engagement", "alumni@pratt.edu"])+foot(M, 200-M, PLACE)+corner(350, 200)
    sheet("cards", 724, 200, (0, 0, 350, 200, "blk", f), (374, 0, 350, 200, "wht", b))

# ---------- pins ----------
def ring(V, x, y, z, r, n=96): return [V((x+r*math.cos(2*math.pi*i/n), y, z+r*math.sin(2*math.pi*i/n))) for i in range(n)]
DOME = [(1, .06), (1, .13), (.975, .2), (.92, .255)]       # radius, height, of a pin of radius 1
def face(V, x, y, z, r, turn, art, clip, i):
    """Artwork drawn 100 units to the radius, laid on the pin; it runs over the edge."""
    c, q = math.cos(turn)*r/100, math.sin(turn)*r/100; o = V((x, y, z)); u = V((x+c, y, z+q)); w = V((x-q, y, z+c))
    m = (u[0]-o[0], u[1]-o[1], w[0]-o[0], w[1]-o[1], *o)
    return f'<clipPath id="p{i}"><path d="{line_path(clip)}"/></clipPath><g clip-path="url(#p{i})"><g transform="matrix({" ".join(f"{v:.5f}" for v in m)})">{art}</g></g>'
pen = lambda d, w=HAIR, c=INK: f'<path fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round" d="{d}"/>'
def pin(V, x, z, r, turn, ground, art, i, y=0):
    R = [ring(V, x, y+h*r, z, a*r) for a, h in DOME]; body = hull([p for q in R for p in q])
    s = f'<path fill="{COL[ground]}" stroke="{INK}" stroke-width="{HAIR}" d="{line_path(body)}"/>'
    return s+face(V, x, y+.255*r, z, r, turn, art, body, i)+(pen(line_path(R[3]), FINE) if ground == "wht" else pen(line_path(R[3]), FINE, "#111" if ground != "blk" else "#fff"))+pen(line_path(body))
def high(k, tilt=64):
    """Looking down at a table from where one stands: nothing is turned, depth is only a little shorter."""
    a = math.radians(tilt); return lambda p: (k*p[0], k*(p[2]*math.sin(a)-p[1]*math.cos(a)))
def back(V, x, z, r, turn, ground):
    """Lying on its face: the printed paper folded over the rim, the sunk back, and one steel wire sprung round it and bent across."""
    R = [ring(V, x, a*r, z, b*r) for b, a in ((.94, 0), (1, .07), (1, .14), (.96, .2))]; body = line_path(hull([p for q in R for p in q])); at_ = lambda rr, h: line_path(ring(V, x, h*r, z, rr*r))
    s = f'<path fill="{COL[ground]}" d="{body}"/>'+pen(body)+f'<path fill="#fff" d="{at_(.84, .2)}"/>'+pen(at_(.84, .2))+pen(at_(.8, .13), FINE)
    c, q = math.cos(turn), math.sin(turn); at = lambda a, b: V((x+(a*c-b*q)*r, .16*r, z+(a*q+b*c)*r)); pi = math.pi
    arc = lambda cx, cy, rr, a, b, n=40: [(cx+rr*math.cos(a+(b-a)*t/n), cy+rr*math.sin(a+(b-a)*t/n)) for t in range(n+1)]
    # round inside the rim, a tight turn, straight back across; the point lies under the hook that the other end makes
    round_ = arc(0, 0, .745, .1, -1.06*pi, 90); e = round_[-1]; loop = arc(e[0]+.13, e[1], .13, pi, .42*pi, 24); a = loop[-1]; hx, hy = round_[0]
    arm = [(a[0]+(.69-a[0])*t/12, a[1]+(.0-a[1])*t/12-.03*math.sin(pi*t/12)) for t in range(13)]; hook = arc(hx-.075, hy, .075, 0, pi, 16)+[(hx-.15, hy-.13)]
    w = .052*r*K_; wire = lambda Q, cap="butt": "".join(pen(line_path([at(*p) for p in Q], False), a, b) for a, b in ((w, INK), (w-1.7, "#fff"))).replace('linecap="round"', f'linecap="{cap}"')
    return s+wire(round_+loop+arm[1:])+wire(hook[::-1]+round_[:5], "round")+wire(round_[2:12])
def mark(col, w=124): h = w*LOGO["h"]/LOGO["w"]; return logo(-w/2, -h/2, h, col)
K_ = 100
PINS = [("y", 1.5), ("w", 1.5), ("b", 1.5), ("back", 1.5), ("w", 1.5), ("y", 1.5), ("b", 1.5), ("pw", .62), ("py", .62), ("pb", .62), ("pw", .62)]
def arts(): return {"w": ("wht", mix(0, 0, r=84, swap=WHT)), "y": ("yel", mix(0, 0, r=84, swap=YEL)), "b": ("blu", mix(0, 0, r=84, swap=BLU)), "pw": ("wht", mark("blk")), "py": ("yel", mark("blk")), "pb": ("blu", mark("wht"))}
def scatter(w=13.2, d=8, gap=.3):
    """Thrown on a table, large ones first, none touching: the tightest of many throws. [art, radius, x, z, turn]"""
    best = None
    for seed in range(300):
        rnd = random.Random(seed); o = []
        for a, r in PINS:
            c = [(rnd.uniform(r, w-r), rnd.uniform(r, d-r)) for _ in range(160)]
            c = [(x, z) for x, z in c if all(math.dist((x, z), q[2:4]) > r+q[1]+gap for q in o)]
            if not c: break
            # beside its neighbours, but away from its own kind
            x, z = min(c, key=lambda p: sum(sorted(math.dist(p, q[2:4])-r-q[1] for q in o)[:3])-.35*min([9]+[math.dist(p, q[2:4]) for q in o if q[0] == a])); o.append((a, r, x, z, rnd.uniform(-.3, .3)))
        else:
            m = lambda i: max(q[i]+q[1] for q in o)-min(q[i]-q[1] for q in o); k = m(2)*m(3)
            if best is None or k < best[0]: best = (k, o)
    return best[1]
def field(name, V):
    A_ = arts(); s = ""; F = scatter()
    for i, (a, r, x, z, t) in sorted(enumerate(F), key=lambda t: t[1][3]): s += back(V, x, z, r, t-.35, "yel") if a == "back" else pin(V, x, z, r, t, *A_[a], i)
    Q = [p for a, r, x, z, t in F for y in (0, .26*r) for p in ring(V, x, y, z, r)]; x0, y0 = min(p[0] for p in Q)-3, min(p[1] for p in Q)-3
    save(name, (x0, y0, max(p[0] for p in Q)+3-x0, max(p[1] for p in Q)+3-y0), s)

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
    event("nyc", "wht", "blk", ["YOUNG ALUMNI", "MEETUP SERIES"], "OCTOBER", turned("n24"), ["October 24"], ["One World", "Observatory", "New York City"])
    event("mixer", "blk", "wht", ["PRATT ALUMNI", "BOSTON NETWORK", "MIXER"], "FEBRUARY", turned("n28"), ["Thursday", "February 28, 2019", "6:30–9:30 PM"], ["The Ginger Man", "148 State Street", "Boston, MA 02109"])
    event("bay", "blu", "blk", ["PRATT ALUMNI", "BAY AREA NETWORK", "HOLIDAY PARTY"], "DECEMBER", big("6", "yel", 170, 430, .44, .12), ["Thursday", "December 6, 2018", "6:00–9:00 PM"], ["Parallel 37", "The Ritz-Carlton", "San Francisco, CA"])
    calendar(); cards(); field("pins", high(K_))
def html(r, ver):
    """The printed pieces and the pins, for the Young Alumni section."""
    N = json.load(open(os.path.join(HERE, OUT, "ya.json")))
    fig = lambda n, alt: f'<figure class="ya-fig"><img src="{r}{OUT}ya-{n}.svg?v={ver}" width="{N[n]["w"]}" height="{N[n]["h"]}" alt="{alt}" loading="lazy" decoding="async"></figure>'
    return ('<div class="ya-cards">'+fig("invite", "Young Alumni poster, yellow: the name in the turned letters of the T-shirt, across the full width")
        +fig("nyc", "Invitation to the first Young Alumni Meetup Series event, October 24, One World Observatory, New York City")
        +fig("mixer", "Invitation to the Pratt Alumni Boston Network Mixer, Thursday, February 28, 2019, 6:30 to 9:30 PM, The Ginger Man, 148 State Street, Boston")
        +fig("bay", "Invitation to the Pratt Alumni Bay Area Network Holiday Party, Thursday, December 6, 2018, 6 to 9 PM, Parallel 37, San Francisco")
        +'</div><div class="ya-wide">'+fig("calendar", "Alumni Day calendar, September 2018: the month in large figures, a hairline between the weeks, the 29th, Alumni Day, in orange and blue with its programme below it, and the 20th, when registration closes, in blue")
        +'</div><div class="ya-wide ya-card">'+fig("cards", "Young Alumni Mentorship Program card, black front with the turned letters and white back")
        +'</div><div class="ya-wide">'+fig("pins", "Line drawing of Young Alumni pins on a table, seen from above: the name in its turned letters on white, blue and yellow, small Pratt pins, and one lying on its face with the wire pin across its back")+'</div>')

if __name__ == "__main__":
    os.chdir(HERE); a = sys.argv
    if "--one" in a: h = next(h for h in homes() if h[0] == a[-1]); place(*h); print(json.dumps({h[0]: P[h[0]]})); sys.exit()
    if "--type" in a: make(); read_type(a[a.index("--type")+1])
    if "--set" in a:
        import subprocess
        X = [subprocess.Popen([sys.executable, __file__, "--one", h[0]], stdout=subprocess.PIPE, text=True) for h in homes()]
        for x in X: note, got = x.communicate()[0].strip().rsplit("\n", 1); print(note); P.update(json.loads(got))
        for n in set(P)-{h[0] for h in homes()}: del P[n]
        json.dump(P, open(SET, "w"), separators=(",", ":"))
    make(); J = json.load(open(OUT+"ya.json")); J.update(N); json.dump(J, open(OUT+"ya.json", "w"), indent=1)
    B = {h[0]: h[2] for h in homes()}; print({n: bad(pairs(L, B[n])[0]) for n, L in P.items() if bad(pairs(L, B[n])[0])} or "every pair crosses fully or stands clear")
