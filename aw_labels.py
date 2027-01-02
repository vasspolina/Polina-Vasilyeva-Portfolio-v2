"""Alexander Wang bodywear: the Illustration chapter. Every garment drawn in full and set in its own label, as the stickers are.

The garments are the ones on the packs (aw_garments.json), finished: micro rib down the body and along the sleeves, flat bindings,
the inside of the neck and the waistband, sewn hems. Blue, red and white; black for the pieces in black.

    python3 aw_labels.py        # writes assets/alexander-wang/labels/*.svg (needs the desktop fonts)
    import aw_labels; aw_labels.html("../", VER)
"""
import json, math, os, random, re
import aw_stickers as s, aw_flats as F, aw_garments as Q
A, R, B, W, K = s.A, s.R, s.B, s.W, "#111"
at, sc, P, circ, rect, ct = s.at, s.sc, s.P, s.circ, s.rect, s.ct
OUT = "assets/alexander-wang/labels/"
LW, LH = 480, 600
def long_sleeve():
    """The long sleeve for its label: a full length body, the sleeves as wide as an arm and hanging close beside it, both ending near one line."""
    b, tip, pit, hem, cuff, inn = Q.bez, (116, 290), (106, 424), (110, 664), (214, 650), (165, 664)
    neck, rib = b((50, 256), ((47, 288), (27, 311), (0, 311))), b((61, 260), ((57, 303), (33, 328), (0, 328)))
    back, label = b((50, 256), ((36, 267), (18, 270), (0, 270))), b((0, 285), ((17, 285), (32, 283), (50, 273)))
    out = b((61, 260), ((82, 267), (102, 272), tip), ((146, 330), (186, 500), cuff)); under = b(pit, ((120, 480), (150, 590), inn)); side = b(pit, ((101, 500), (103, 590), hem)); seam = b(tip, ((101, 320), (97, 376), pit))
    n, m = (cuff[0] - inn[0], cuff[1] - inn[1]), math.dist(cuff, inn); f = lambda t, d=11: (inn[0] + n[0] * t + n[1] / m * d, inn[1] + n[1] * t - n[0] / m * d)
    band = Q.since(Q.until([f(-.3), f(.5), f(1.3)], out), under); line = lambda d: Q.whole(b((0, hem[1] + 2 - d), ((40, hem[1] + 2 - d), (80, hem[1] + 1 - d), (hem[0] - d * .02, hem[1] - d))))
    return [[Q.whole(neck), Q.whole(back), Q.whole(rib), line(0)] + Q.both([neck[0], rib[0]], out + [inn], under, side), [Q.whole(Q.until(label, neck))] + Q.both(seam), {"stitch": [line(11)] + Q.both(band)}]
G = {**F.G, "long sleeve crewnecks": long_sleeve()}
def off(p, L):
    """How far a point lies from a line."""
    d = 9e9
    for (a, b), (c, e) in zip(L, L[1:]):
        q = (c - a) ** 2 + (e - b) ** 2; t = max(0, min(1, ((p[0] - a) * (c - a) + (p[1] - b) * (e - b)) / q)) if q else 0
        d = min(d, math.hypot(p[0] - a - t * (c - a), p[1] - b - t * (e - b)))
    return d
poly = lambda L, z="z": "".join("M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in l) + z for l in L)

def garment(name, uid, cx, cy, w=None, h=None, black=False, rot=0, ground=None):
    """The piece laid flat, its middle on cx, cy. ground: the color behind it, for the gap between straps."""
    a, b, C = G[name]; X = [p[0] for l in a for p in l]; Y = [p[1] for l in a for p in l]; x0, x1, y0, y1 = min(X), max(X), min(Y), max(Y)
    k = min(w / (x1 - x0) if w else 9e9, h / (y1 - y0) if h else 9e9); t = lambda v: f"{v / k:.3f}"      # t: a width on the sheet
    cloth, ink, rib = (K, W, "#6a6a6a") if black else (W, B, "#8fb2e0")
    line = lambda L, c, v, e="": f'<path fill="none" stroke="{c}" stroke-width="{t(v)}"{e} d="{poly(L, "")}"/>' if L else ""
    body = C["body"] if "body" in C else [F.ring([a[i] for i in F.OUTER[name]])]
    tee, top, pants = "crew" in name, "crew" in name or "tanks" in name, name in ("briefs", "thongs", "boxer briefs")
    c = f"{uid}b"; o = f'<clipPath id="{c}"><path d="{poly(body)}"/></clipPath>'; gap = 5.4 / k
    fan = lambda v0, v1: [v0 + (i + .5) * gap for i in range(int((v1 - v0) / gap))]
    up = "".join(f"M{x:.2f} {y0:.1f}V{y1:.1f}" for x in (q for d in fan(0, x1) for q in (d, -d)))
    ribs = lambda d, e="": f'<path fill="none" stroke="{rib}" stroke-width="{t(1.05)}"{e} d="{d}"/>'
    if name == "triangle bralettes":       # the back straps first, then the front ones
        o += line(a[15:], ink, 7.5) + line(a[15:], cloth, 3.4)
        for l, m in ((a[7], a[9]), (a[8], a[10])): o += f'<path fill="{cloth}" stroke="{ink}" stroke-width="{t(2.4)}" d="{poly([l + m[::-1]])}"/>'
    o += f'<path fill="{cloth}" d="{poly(body)}"/>'
    if tee:        # the rib turns with each sleeve at its seam
        sr, sl = b[1], b[2]; torso = [(sl[0][0], y0 - 9), *sl, *a[11], *a[3], *a[10][::-1], *sr[::-1], (sr[0][0], y0 - 9)]
        o += f'<clipPath id="{uid}t" clip-path="url(#{c})"><path d="{poly([torso])}"/></clipPath>' + ribs(up, f' clip-path="url(#{uid}t)"')
        cuff, inn = a[6][-2], a[6][-1]; tip, pit = sr[0], sr[-1]; m0 = ((tip[0] + pit[0]) / 2, (tip[1] + pit[1]) / 2); m1 = ((cuff[0] + inn[0]) / 2, (cuff[1] + inn[1]) / 2)
        L = math.dist(m0, m1); u = ((m1[0] - m0[0]) / L, (m1[1] - m0[1]) / L); n = (-u[1], u[0])
        for sg, seam, side, e in ((1, sr, a[10], "r"), (-1, sl, a[11], "l")):
            arm = [(sg * x1 * 1.2, y0 - 9), (seam[0][0], y0 - 9), *seam, *side, (sg * x1 * 1.2, y1)]
            d = "".join(f"M{sg * (m0[0] + n[0] * v - u[0] * 60):.2f} {m0[1] + n[1] * v - u[1] * 60:.2f}L{sg * (m1[0] + n[0] * v + u[0] * 20):.2f} {m1[1] + n[1] * v + u[1] * 70:.2f}" for v in fan(-70, 70))
            o += f'<clipPath id="{uid}{e}" clip-path="url(#{c})"><path d="{poly([arm])}"/></clipPath>' + ribs(d, f' clip-path="url(#{uid}{e})"')
    else: o += ribs(up, f' clip-path="url(#{c})"')
    # bindings: plain cloth between an edge and the seam beside it
    def bind(edge, seam):
        v = sorted(off(p, edge) for p in seam)[len(seam) // 2]; return f'<path clip-path="url(#{c})" fill="none" stroke="{cloth}" stroke-width="{2 * v:.2f}" d="{poly([edge], "")}"/>'
    if tee: o += bind(a[0], a[2])
    elif "tanks" in name: o += bind(a[0], b[1]) + bind(a[5], b[2]) + bind(a[6], b[3])
    elif name == "v-neck bralettes": o += bind(a[0], b[0]) + bind(a[5], b[2]) + bind(a[6], b[3])
    elif name == "triangle bralettes": o += bind(a[3], b[2]) + bind(a[4], b[3]) + bind(a[0][:len(a[0]) // 2], b[1]) + bind(a[0][len(a[0]) // 2:], b[0])
    elif name == "briefs": o += "".join(bind(a[i], b[j]) for i, j in ((6, 0), (7, 1), (8, 2), (9, 3)))
    elif name == "thongs": o += bind(a[6], b[0]) + bind(a[7], b[1])
    st = C["stitch"][1:] if "band" in C and len(C["stitch"]) > 1 else ([] if "word" in C else C["stitch"])
    o += line(b[1:] if top else b, ink, 2) + line(st, ink, 1.9, f' stroke-dasharray="{t(6)} {t(4.4)}"')
    if tee: o += line([a[2]], ink, 2)
    if name == "briefs": o += line(a[6:8], ink, 2)
    o += f'<path fill="none" stroke="{ink if not black else K}" stroke-width="{t(3.2)}" d="{poly(body)}"/>'
    if top: o += f'<path fill="{R}" stroke="{ink}" stroke-width="{t(2.6)}" d="{poly([a[0] + a[1][::-1]])}"/>' + line([b[0]], W, 2.4)
    if "word" in C:       # the elastic: dark inside at the back, white in front, its two stripes, its name
        edge = K if black else B
        band = C["band"] if "band" in C else [F.ring([a[1], a[5], a[2], a[6]])]
        if pants: o += f'<path fill="{edge}" stroke="{edge}" stroke-width="{t(3)}" d="{poly(band[:1])}"/>'; band = band[1:]
        o += f'<clipPath id="{uid}e"><path d="{poly(band)}"/></clipPath><path fill="{W}" d="{poly(band)}"/><g clip-path="url(#{uid}e)">' + line(C["red"], R, 2.9 * k) + line(C["blue"], B, 2.9 * k) + "</g>"
        o += f'<path fill="none" stroke="{edge}" stroke-width="{t(3)}" d="{poly(band)}"/>'
        wx, wy, ww, wc = C["word"]; z = 100; _, lo, hi = A._run("alexanderwang", "Bold", z); z *= ww * 1.12 / (hi - lo); g, lo, hi = A._run("alexanderwang", "Bold", z); q = (lo + hi) / 2
        o += f'<path fill="{edge}" transform="translate({wx - q:.2f} {wy:.2f})" d="{A._bend(g, wc, q)}"/>'
    return at(cx, cy, f'<g stroke-linejoin="round" stroke-linecap="butt" transform="scale({k:.4f}) translate({-(x0 + x1) / 2:.2f} {-(y0 + y1) / 2:.2f})">{o}</g>', rot)

def tank(uid, cx, cy, h, racer=False, rot=0, edge=B):
    """A tank with a body in it: the ribs follow the waist, the bindings are ribbed across, the inside of the back shows its own binding and label."""
    b = Q.bez
    if racer: top, tip, pit, low, back = (40, -165), (74, -160), (101, -30), -40, -124
    else: top, tip, pit, low, back = (54, -165), (88, -159), (112, -46), -76, -132
    neck = b(top, ((top[0] - 2, low - 52), (top[0] * .62, low), (0, low))); arm = b(tip, ((tip[0] - 11, -112), (tip[0] - 7, pit[1] - 18), pit)); rear = b(top, ((top[0] - 7, back - 12), (top[0] * .5, back), (0, back)))
    w = pit[0]; side = b(pit, ((w - 9, 14), (w - 13, 66), (w + 1, 158))); hem = b((w + 1, 158), ((w * .66, 167), (w * .3, 170), (0, 170)))
    half = neck[::-1] + arm + side[1:] + hem[1:]; body = half + [(-x, y) for x, y in half[::-1]]; k = h / 335; c, rib, bw = f"{uid}b", "#8fb2e0", 11.5
    st = lambda L, col, v, e="": f'<path fill="none" stroke="{col}" stroke-width="{v}"{e} d="{poly(L, "")}"/>'
    ribs = []
    for i in range(1, 40):        # each rib keeps its share of the width, so they draw in at the waist
        f = (i - .5) * 6 / w
        if f > 1.02: break
        l = [(x * f, y) for x, y in side]; l = [(l[0][0], -170)] + l + [(l[-1][0], 175)]; ribs += [l, Q.mir(l)]
    def ticks(L):
        o, run = "", 0
        for (x, y), (u, v) in zip(L, L[1:]):
            d = math.hypot(u - x, v - y); run += d
            if run > 4.6 and d: run = 0; n = ((v - y) / d, -(u - x) / d); o += f"M{x:.2f} {y:.2f}l{n[0] * bw:.2f} {n[1] * bw:.2f}m{-2 * n[0] * bw:.2f} {-2 * n[1] * bw:.2f}L{x:.2f} {y:.2f}"
        return o
    edges = [Q.whole(neck), arm, Q.mir(arm)]
    seams = [[p for p in L if p[1] > -164] for L in (Q.whole(Q.beside(neck, bw)), Q.beside(arm, -bw), Q.mir(Q.beside(arm, -bw)))]
    o = f'<clipPath id="{c}"><path d="{poly([body])}"/></clipPath>'
    hole = poly([Q.whole(neck) + Q.whole(rear)[::-1]]); o += f'<clipPath id="{uid}n"><path d="{hole}"/></clipPath><path fill="{R}" d="{hole}"/><g clip-path="url(#{uid}n)">' + st([Q.whole(rear)], W, 17) + st([Q.whole([(x, y + 8.5) for x, y in rear])], B, 1.8)
    o += rect(-15, back + 8, 30, 13, W) + P(f"M-15 {back + 8}v13h30v-13", "none", B, 1.6) + P(f"M-9 {back + 14.5}h18", "none", B, 2.2) + "</g>"
    o += f'<path fill="{W}" d="{poly([body])}"/><g clip-path="url(#{c})">' + st(ribs, rib, 1.1) + st(edges, W, 2 * bw) + f'<path fill="none" stroke="{rib}" stroke-width="1" d="{"".join(ticks(L) for L in edges)}"/>' + st(seams, B, 2)
    line = lambda d: Q.whole([(x * (1 - d * .0006), y - d) for x, y in hem]); o += st([line(9), line(13)], B, 1.7, ' stroke-dasharray="5.4 3.8"')
    for m in (1, -1):         # where the cloth gives: under the arm and at the waist
        for x, y, u, v, q in ((w - 3, -20, w - 40, 8, 9), (w - 8, 44, w - 50, 58, 7), (w - 9, 70, w - 36, 74, 5)): o += f'<path fill="{B}" d="M{m * x} {y}Q{m * (x + u) / 2} {(y + v) / 2 + q} {m * u} {v}Q{m * (x + u) / 2} {(y + v) / 2 + q - 3.6} {m * x} {y - 2}z"/>'
    o += "</g>" + f'<path fill="none" stroke="{edge}" stroke-width="3" d="{poly([body])}"/>' + st([Q.whole(rear)], B, 2.4)
    return at(cx, cy, f'<g stroke-linejoin="round" transform="scale({k:.4f})">{o}</g>', rot)

# ---------- frames ----------
def name(g, y, c, width=412, cap=40, lead=1.42, c2=None):
    """The name in two lines, both at one size; y, the middle of the block."""
    L = A.SPLIT[g] if g in A.SPLIT else g.upper().split(" ", 1); z = cap / s.CAP
    wide = max(A._run(l, "Bold", z)[2] - A._run(l, "Bold", z)[1] for l in L); cap = min(cap, cap * width / wide)
    return "".join(ct(l, LW / 2, y + (i - (len(L) - 1) / 2) * cap * lead, cap=cap, c=(c2 or c) if i else c) for i, l in enumerate(L))
ground = lambda c: rect(0, 0, LW, LH, c)
def clip(u, d, body): return f'<clipPath id="{u}">{d}</clipPath><g clip-path="url(#{u})">{body}</g>'
def rays(cx, cy, n, c, r=620, x=0):
    h = math.pi / n / 2; return "".join(f'<path fill="{c}" d="M{cx} {cy}L{cx + r * math.cos(t - h):.1f} {cy + r * math.sin(t - h):.1f}L{cx + r * math.cos(t + h):.1f} {cy + r * math.sin(t + h):.1f}z"/>' for t in (2 * math.pi * i / n + h + x for i in range(n)))
def scallop(cx, cy, r, n, c):
    e = r * math.sin(math.pi / n) * 1.04; return f'<path fill="{c}" d="M' + "".join(f"{cx + r * math.cos(t):.1f} {cy + r * math.sin(t):.1f}A{e:.1f} {e:.1f} 0 0 1 " for t in (2 * math.pi * i / n for i in range(n))) + f'{cx + r} {cy}z"/>'
inner = lambda c, m=14, v=4: f'<rect x="{m}" y="{m}" width="{LW - 2 * m}" height="{LH - 2 * m}" fill="none" stroke="{c}" stroke-width="{v}"/>'
def rings(seed, n=26):
    """Cereal, round the edge only."""
    q = random.Random(seed); o, L = "", []
    for _ in range(4000):
        x, y, r = q.uniform(0, LW), q.uniform(0, 436), q.choice((18, 24, 30))
        if math.hypot((x - 240) / 196, (y - 226) / 214) < 1.06 or math.hypot(abs(x - 240) - 146, y - 372) < r * .99 + 34 or any(math.hypot(x - a, y - b) < r + c + 7 for a, b, c in L): continue
        L.append((x, y, r)); o += circ(round(x), round(y), r * .68, "none", (W, R)[len(L) % 2], r * .62)
        if len(L) > n: break
    return o
def line(x0, sag):
    return P(f"M-10 {x0}Q240 {x0 + 2 * sag} 490 {x0}", "none", W, 3.5)
peg = lambda x, y, r=0: at(x, y, rect(-5.5, -15, 11, 36, R, ' rx="2.5"') + P("M-5.5-2h11", "none", W, 2.4), r)
cy = 232

L = {}   # file: garment, black, label
def put(n, g, black, body): L[n] = (g, black, body)
put("v-neck-bralettes", "v-neck bralettes", 0, ground(R) + s.at(240, cy, s.star(28, 214, 182, B)) + garment("v-neck bralettes", "a", 240, cy - 8, 284) + name("v-neck bralettes", 524, W))
put("briefs", "briefs", 0, ground(B) + line(104, 20) + garment("briefs", "a", 240, 262, 330) + peg(108, 136, 4) + peg(372, 136, -4) + name("briefs", 524, W))
put("briefs-black", "briefs", 1, ground(W) + clip("f", rect(0, 0, LW, 452, W), rays(240, cy, 20, R)) + circ(240, cy, 188, W) + garment("briefs", "a", 240, cy + 4, 296, black=True) + rect(0, 452, LW, 148, R) + name("briefs", 526, W) + P("M3 3H477V597H3z", "none", R, 6))
put("v-neck-bralettes-black", "v-neck bralettes", 1, ground(B) + circ(240, cy, 204, W) + circ(240, cy, 190, "none", R, 9) + garment("v-neck bralettes", "a", 240, cy - 6, 262, black=True) + name("v-neck bralettes", 524, W))
put("triangle-bralettes", "triangle bralettes", 0, ground(W) + "".join(rect(i * 480 / 11, 0, 480 / 11, LH, B) for i in range(0, 11, 2)) + circ(240, cy, 206, W) + circ(240, cy, 192, R) + garment("triangle bralettes", "a", 240, cy - 10, 268) + rect(0, 452, LW, 148, W) + rect(0, 452, LW, 9, B) + rect(0, 591, LW, 9, B) + name("triangle bralettes", 526, B, c2=R))
put("thongs", "thongs", 0, P("M84 0H396L480 84V600H0V84z", R) + circ(240, 42, 15, W) + scallop(240, 266, 184, 26, W) + circ(240, 266, 174, B) + garment("thongs", "a", 240, 272, 286) + name("thongs", 530, W))
edge = "".join(circ(x, y, 9, W) for x in (0, LW) for y in range(0, LH + 1, 30)) + "".join(circ(x, y, 9, W) for x in range(0, LW + 1, 30) for y in (0, LH))
put("boxer-briefs", "boxer briefs", 0, ground(B) + edge + rect(28, 28, 424, 544, R) + P("M28 28H452V572H28z", "none", W, 4) + garment("boxer briefs", "a", 240, 236, 320) + name("boxer briefs", 496, W, 380))
put("boxer-briefs-black", "boxer briefs", 1, ground(W) + "".join(rect(i * 480 / 15, 0, 480 / 15, LH, R) for i in range(0, 15, 2)) + at(240, cy, f'<ellipse rx="208" ry="190" fill="{W}"/><ellipse rx="196" ry="178" fill="none" stroke="{R}" stroke-width="5"/>') + garment("boxer briefs", "a", 240, cy + 2, 282, black=True) + P("M24 462H456V588H24z", W, R, 6) + name("boxer briefs", 525, R, 380))
put("short-sleeve-crewnecks", "short sleeve crewnecks", 0, ground(W) + clip("f", rect(0, 0, LW, 452, W), rays(240, cy, 24, R)) + circ(240, cy, 206, W) + circ(240, cy, 196, B) + garment("short sleeve crewnecks", "a", 240, cy + 4, None, 290) + rect(0, 452, LW, 148, B) + name("short sleeve crewnecks", 526, W) + P("M3 3H477V597H3z", "none", B, 6))
put("long-sleeve-crewnecks", "long sleeve crewnecks", 0, ground(B) + rings(5) + garment("long sleeve crewnecks", "a", 240, cy, None, 316) + name("long sleeve crewnecks", 526, W))
# the racer on a running track, in the middle of its lanes
lane = lambda d, f, c="none", v=0: P(f"M{240 - 132 - d} 178V178A{132 + d} {132 + d} 0 0 1 {372 + d} 178V286A{132 + d} {132 + d} 0 0 1 {108 - d} 286z", f, c, v)
def track():
    o = "".join(lane(d, R, W, 6) for d in range(168, 0, -28)) + lane(0, B, W, 10)
    return o + "".join(rect(372 + 5 + i * 11.6, 236 + j * 11.6, 11.6, 11.6, (W, B)[(i + j) % 2]) for i in range(11) for j in range(3))
put("classic-racer-tanks", "classic racer tanks", 0, ground(R) + clip("f", rect(0, 0, LW, 462, W), track()) + tank("a", 240, 230, 284, racer=True) + rect(0, 458, LW, 142, R) + rect(0, 454, LW, 6, W) + name("classic racer tanks", 530, W))
# the tank as a sail; the hull is the waistband, the sea is the one on its pack
def boat():
    hull = "M92 340H388C380 372 362 396 336 404H144C118 396 100 372 92 340z"; z = 30; g, lo, hi = A._run("alexanderwang", "Bold", z); z *= 196 / (hi - lo); g, lo, hi = A._run("alexanderwang", "Bold", z)
    o = circ(240, 236, 154, W) + circ(240, 236, 144, R) + rect(236.5, 12, 7, 332, W) + P("M243 13L300 27L243 42z", W)
    o += P("M240 20L124 64L96 340M240 20L356 64L384 340", "none", W, 2.6) + tank("a", 240, 198, 258) + rect(118, 62, 244, 9, W, ' rx="4.5"') + P("M118 71h244", "none", B, 2) + "".join(P(f"M{x} 59v15", "none", B, 3.4) for x in (192, 205, 275, 288))
    o += f'<clipPath id="h"><path d="{hull}"/></clipPath><path fill="{W}" d="{hull}"/><g clip-path="url(#h)">' + rect(80, 347, 320, 5, R) + rect(80, 355, 320, 5, B) + f'<path fill="{B}" transform="translate({240 - (lo + hi) / 2:.2f} 383)" d="{A._bend(g, 0, 240)}"/></g>' + P(hull, "none", B, 3)
    def sea(y, x, c, v=11, n=40): return P(f"M{x - n} {y}" + "".join(f"q{n / 2} {v * 1.7} {n} 0" for _ in range(15)) + "V470H-60z", c, W, 5)
    return o + sea(394, -14, B) + sea(412, -34, R) + sea(432, -14, B)
put("classic-tanks", "classic tanks", 0, ground(B) + boat() + rect(0, 456, LW, 144, B) + name("classic tanks", 526, W))

def write():
    d = os.path.join(A.HERE, OUT); os.makedirs(d, exist_ok=True)
    for n, (_, _, b) in L.items():
        b = re.sub(r"-?\d+\.\d\d\d+", lambda m: f"{float(m.group()):.2f}", b)
        open(f"{d}{n}.svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {LW} {LH}" width="{LW}" height="{LH}">{b}</svg>')
def html(r, ver):
    return '<div class="aw-flats">' + "".join(f'<img src="{r}{OUT}{n}.svg?v={ver}" width="{LW}" height="{LH}" alt="Label: {("classic " if g in ("briefs", "thongs", "boxer briefs") else "") + g} in {"black" if k else "white"}, ribbed, seams and hems drawn" loading="lazy" decoding="async">' for n, (g, k, _) in L.items()) + "</div>"
if __name__ == "__main__":
    write(); print({n: os.path.getsize(os.path.join(A.HERE, OUT, n + ".svg")) // 1024 for n in L})
