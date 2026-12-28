"""Alexander Wang bodywear: the nine garments as technical flats, laid out straight on, every line parallel to the page.

Each is drawn from the real piece laid flat. Tees and racer tank: alexanderwang.com product photographs. Triangle bralette:
the piece as sold at Bloomingdale's. Briefs, boxer briefs, tank and V-neck bralette: the patterns measured for the cloth renders
(_mockup/aw/brief.js, garments.js). The thong is the brief's band and rise with a thong's leg.
Only the right half is drawn; the left is its mirror. x right, y down, each garment in its own units.
A garment is (outlines, seams, more). more: stitch, dashed lines; red and blue, the two stripes; band, closed shapes of white elastic;
body, the closed outline for a garment in black; word, the woven alexanderwang: baseline at the middle, width, how fast its ends rise.

    python3 aw_garments.py [sheet.svg]      # writes aw_garments.json; aw_art.garment() reads it
"""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))

def bez(*P, n=60):
    """Joined cubic curves: a start, then (handle, handle, end) for each; a lone point is a straight."""
    o = [P[0]]
    for q in P[1:]:
        a = o[-1]
        if len(q) == 2: o.append(q); continue
        b, c, d = q; o += [tuple((1 - t) ** 3 * a[k] + 3 * (1 - t) ** 2 * t * b[k] + 3 * (1 - t) * t * t * c[k] + t ** 3 * d[k] for k in (0, 1)) for t in (i / n for i in range(1, n + 1))]
    return o
def beside(L, d):
    """The same line, d to the left of its run: a binding, a hem."""
    o = []
    for i, (x, y) in enumerate(L):
        (a, b), (c, e) = L[max(i - 1, 0)], L[min(i + 1, len(L) - 1)]; h = math.hypot(c - a, e - b) or 1; o.append((x + (e - b) / h * d, y - (c - a) / h * d))
    return o
mir = lambda L: [(-x, y) for x, y in L]
def whole(L):
    """One line right across from a half that ends or begins on the middle."""
    L = L if abs(L[0][0]) < 1e-6 else L[::-1]; return mir(L)[::-1][:-1] + L
def both(*lines): return [m for l in lines for m in (l, mir(l))]
def cross(p, q, M):
    for r, s in zip(M, M[1:]):
        d = (q[0] - p[0]) * (s[1] - r[1]) - (q[1] - p[1]) * (s[0] - r[0])
        if abs(d) < 1e-12: continue
        t = ((r[0] - p[0]) * (s[1] - r[1]) - (r[1] - p[1]) * (s[0] - r[0])) / d; u = ((r[0] - p[0]) * (q[1] - p[1]) - (r[1] - p[1]) * (q[0] - p[0])) / d
        if 0 <= t <= 1 and 0 <= u <= 1: return p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])
def until(L, M):
    """L from its start to where it first crosses M; it is run straight on if it stops short."""
    (a, b), (c, d) = L[-2:]; h = math.hypot(c - a, d - b); e = math.dist(L[0], L[-1]) * .2 / h; L = L + [(c + (c - a) * e, d + (d - b) * e)]
    for i, (p, q) in enumerate(zip(L, L[1:])):
        x = cross(p, q, M)
        if x: return L[:i + 1] + [x]
    return L[:-1]
since = lambda L, M: until(L[::-1], M)[::-1]      # and from there to its end

def tape(back, label, neck):
    """The tape inside the back of the neck, in the two stripes: they run between the neck edge and the tape's own edge."""
    f = lambda t: whole(until([(x + (u - x) * t, y + (v - y) * t) for (x, y), (u, v) in zip(back[::-1], label)], neck)); return {"red": [f(.34)], "blue": [f(.72)]}
def tee(long):
    if long:
        tip, pit, hem, cuff, inn = (121, 238), (98, 352), (112, 612), (238, 748), (180, 763)
        neck, rib = bez((60, 180), ((56, 214), (32, 236), (0, 236))), bez((71, 184.5), ((66, 230), (38, 254), (0, 254)))
        back, label = bez((60, 180), ((44, 192), (22, 195), (0, 195))), bez((0, 211), ((20, 211), (38, 209), (60, 199)))
        out = bez((71, 184.5), ((93, 193), (111, 212), tip), ((141, 332), (190, 566), cuff)); under = bez(pit, ((118, 480), (150, 630), inn)); side = bez(pit, ((96, 440), (102, 530), hem)); seam = bez(tip, ((105, 268), (97, 308), pit))
    else:
        tip, pit, hem, cuff, inn = (117, 285), (107, 424), (112, 660), (186, 372), (136, 442)
        neck, rib = bez((50, 256), ((47, 288), (27, 311), (0, 311))), bez((61, 260), ((57, 303), (33, 328), (0, 328)))
        back, label = bez((50, 256), ((36, 267), (18, 270), (0, 270))), bez((0, 285), ((17, 285), (32, 283), (50, 273)))
        out = bez((61, 260), ((80, 267), (101, 272), tip), ((143, 306), (168, 340), cuff)); under = bez(pit, ((116, 432), (126, 438), inn)); side = bez(pit, ((101, 500), (103, 590), hem)); seam = bez(tip, ((101, 318), (96, 376), pit))
    n, m = (cuff[0] - inn[0], cuff[1] - inn[1]), math.dist(cuff, inn); f = lambda t, d=9: (inn[0] + n[0] * t + n[1] / m * d, inn[1] + n[1] * t - n[0] / m * d)
    band = since(until([f(-.2), f(.5), f(1.3)], out), under); hemline = lambda d: whole(bez((0, hem[1] + 2 - d), ((40, hem[1] + 2 - d), (80, hem[1] + 1 - d), (hem[0] - d * .12, hem[1] - d))))
    return ([whole(neck), whole(back), whole(rib), hemline(0)] + both([neck[0], rib[0]], out + [inn], under, side), [whole(until(label, neck))] + both(seam), {"stitch": [hemline(9)] + both(band), **tape(back, label, neck)})

def tank(racer):
    w, y = 7.5, 671
    if racer: neck, back, arm, side = bez((47, 261), ((43, 322), (31, 386), (0, 386))), bez((47, 261), ((34, 274), (17, 277), (0, 277))), bez((80, 268), ((67, 330), (66, 412), (97, 448))), bez((97, 448), ((90, 520), (84, 590), (84, y)))
    else: neck, back, arm, side = bez((62, 261), ((58, 318), (38, 357), (0, 357))), bez((62, 261), ((46, 285), (24, 293), (0, 293))), bez((92, 268), ((84, 330), (81, 392), (113, 416))), bez((113, 416), ((106, 490), (101, 590), (103, y)))
    edge = [neck[0], arm[0]]; bind, armb = since(beside(neck, w), edge), until(since(beside(arm, -w), edge), side); label = [(x, y + 13) for x, y in back[::-1]]
    hem = lambda d: whole(bez((0, y + 2 - d), ((30, y + 2 - d), (60, y + 1 - d), (side[-1][0], y - d))))
    return [whole(neck), whole(back), hem(0)] + both(edge, arm, side), [whole(bind), whole(until(label, neck))] + both(armb), {"stitch": [hem(9)], **tape(back, label, neck)}

def vneck():
    X = [297 * i / 60 for i in range(61)]; row = lambda y: whole([(x, y - 8 * (1 - (x / 297) ** 2)) for x in X])
    neck, arm, side = bez((208, 50), ((204, 170), (120, 322), (0, 412))), bez((260, 50), ((258, 170), (256, 300), (303, 410))), bez((303, 410), ((302, 445), (299, 480), (297, 508)))
    edge = [neck[0], arm[0]]; mid = [(0, 300), (0, 600)]; bind, armb = until(since(beside(neck, 14), edge), mid), until(since(beside(arm, -14), edge), side)
    cup = since(until(bez((275, 290), ((205, 305), (146, 400), (130, 505))), row(508)), armb)
    return [whole(neck), row(508), row(581)] + both(edge, arm, side + [(296, 581)]), [whole(bind), [bind[-1], (0, 500)]] + both(armb, cup), {
        "stitch": [row(514)], "blue": [row(556)], "red": [row(568)], "band": [row(508) + [(297, 581)] + row(581)[::-1]], "word": (0, 537, 318, 8 / 297 ** 2),
        "body": [closed(neck[::-1] + arm + side + [(296, 575)])]}

def triangle():
    row = lambda y, w=262: whole([(w * i / 60, y - 5 * (1 - (i / 60) ** 2)) for i in range(61)]); top = row(890)
    neck, arm = bez((204, 614), ((187, 740), (92, 832), (0, 885))), bez((220, 614), ((236, 690), (292, 792), (262, 890)))
    bind, armb = until(beside(neck, 12)[3:], top), until(beside(arm, -12)[3:], top); bind = since(bind, armb); armb = [bind[0]] + [p for p in armb if p[1] > bind[0][1]]
    s0, s1 = bez((205, 598), ((202, 540), (197, 490), (190, 444))), bez((219, 598), ((216, 540), (211, 490), (204, 444)))      # the strap, turned over at the shoulder and down to the back
    b0, b1 = until(bez((190, 444), ((183, 560), (168, 670), (140, 762))), neck), until(since(bez((201, 470), ((196, 570), (181, 680), (154, 770))), s0), neck)
    return ([whole(neck), top, row(958, 260)] + both(arm, [(262, 890), (260, 958)], s0, s1, [s0[-1], s1[-1]], [(200, 598), (224, 598), (224, 614), (200, 614), (200, 598)], b0, b1), both(bind, armb, [(200, 606), (224, 606)]), {
        "stitch": [row(896)], "blue": [row(934, 260.6)], "red": [row(946, 260.3)], "word": (0, 919, 276, 5 / 262 ** 2)})

closed = lambda L: L + mir(L)[::-1]
W, B = 5.85, 1.25
dip = lambda x: .5 * (1 - (x / W) ** 2)
def waist():
    """The elastic: its front edge dips, its back edge stands behind it, two lines run round near the top."""
    r = lambda y: whole([(W * i / 60, y + dip(W * i / 60)) for i in range(61)]); back = whole(bez((0, -.3), ((2.6, -.3), (4.8, -.2), (W, 0)))); return [r(0), r(B), back], [], {
        "stitch": [r(B + .12)], "red": [r(.2)], "blue": [r(.42)], "band": [back + r(0)[::-1], r(0) + r(B)[::-1]], "word": (0, 1.0 + dip(0), 5.4, -.5 / W ** 2)}
def briefs():
    big, fine, more = waist(); F, K = bez((W, 2.84), ((4.4, 2.86), (2.9, 2.95), (2.2, 3.6)), ((1.35, 4.4), (.85, 6.6), (1.2, 8.85))), bez((W, 2.84), ((4.9, 3.95), (2.5, 7.0), (1.5, 8.85)))
    base = whole(bez((0, 9.0), ((.5, 9.0), (.9, 8.96), (1.2, 8.85)))); gus = whole(until(bez((0, 6.1), ((.4, 6.1), (.7, 6.07), (.8, 6.02))), beside(F, -.28)))
    seat = since(beside(K, -.28), F); seat = seat[:next((i for i, p in enumerate(seat) if p[1] > 8.8), len(seat))]
    seat = next((seat[:i + 1] + [cross(p, q, F)] for i, (p, q) in enumerate(zip(seat, seat[1:])) if i > 5 and cross(p, q, F)), seat)
    return big + [base] + both([(W, 0), (W, 2.84)], F, K + [(1.2, 8.85)]), fine + both(until(since(beside(F, -.28), [(W, 0), (W, 9)]), base), seat), {
        **more, "stitch": more["stitch"] + [gus], "body": [closed([(W, 0), (W, 2.84)] + K + base[len(base) // 2:][::-1])]}
def thongs():
    big, fine, more = waist(); F = bez((W, 2.0), ((4.1, 2.1), (2.7, 3.4), (1.75, 5.3)), ((1.2, 6.4), (.95, 7.6), (.86, 8.7))); base = whole(bez((0, 8.82), ((.35, 8.82), (.6, 8.79), (.86, 8.7)))); f = until(since(beside(F, -.28), [(W, 0), (W, 9)]), base)
    return big + [base] + both([(W, 0), (W, 2.0)], F), fine + both(f), {**more, "stitch": more["stitch"] + [whole(until(bez((0, 6.1), ((.4, 6.1), (.8, 6.05), (1.0, 6.0))), f))]}
def boxers():
    big, fine, more = waist(); side, ins = bez((W, B), ((6.05, 3.6), (6.4, 6.6), (6.58, 9.15))), bez((0, 6.95), ((.35, 7.6), (.62, 8.6), (.72, 9.5)))
    hem = lambda d: bez((6.58, 9.15 - d), ((4.6, 9.4 - d), (2.6, 9.5 - d), (.72, 9.5 - d))); fly = bez((2.05, B + dip(2.05)), ((2.55, 3.6), (1.95, 5.6), (0, 6.95)))
    return big + both([(W, 0), (W, B)], side, ins, hem(0)), fine + both(fly), {**more, "stitch": more["stitch"] + both(since(until(hem(.62)[1:], ins), side)), "body": [closed([(W, 0), (W, B)] + side + hem(0) + ins[::-1])]}

GARMENTS = {"short sleeve crewnecks": lambda: tee(0), "long sleeve crewnecks": lambda: tee(1), "classic racer tanks": lambda: tank(1), "classic tanks": lambda: tank(0), "v-neck bralettes": vneck, "triangle bralettes": triangle,
            "briefs": briefs, "thongs": thongs, "boxer briefs": boxers}

def thin(l, e):
    """Fewer points, the same line."""
    keep, st = {0, len(l) - 1}, [(0, len(l) - 1)]
    while st:
        a, b = st.pop(); (x, y), (u, v) = l[a], l[b]; m = math.hypot(u - x, v - y)
        if b - a < 2: continue
        d = [abs((p - x) * (v - y) - (q - y) * (u - x)) / m if m > 1e-9 else math.hypot(p - x, q - y) for p, q in l[a + 1:b]]; i = d.index(max(d))
        if d[i] > e: keep.add(a + 1 + i); st += [(a, a + 1 + i), (a + 1 + i, b)]
    return [l[i] for i in sorted(keep)]

if __name__ == "__main__":
    J = {}
    for n, f in GARMENTS.items():
        d = f(); X = [p[0] for l in d[0] for p in l]; k = 200 / (max(X) - min(X))      # 200 wide
        fit = lambda part: [[[round(x * k, 2), round(y * k, 2)] for x, y in thin(l, .015 / k)] for l in part]
        J[n] = [fit(d[0]), fit(d[1]), {m: [v[0] * k, v[1] * k, v[2] * k, v[3] / k] if m == "word" else fit(v) for m, v in d[2].items()}]
    json.dump(J, open(os.path.join(HERE, "aw_garments.json"), "w"), separators=(",", ":"))
    if sys.argv[1:]:
        import aw_art
        o = "".join(aw_art.garment(n, 200 + i % 5 * 400, 220 + i // 5 * 430, 330, 380, 1.8) for i, n in enumerate(J))
        open(sys.argv[1], "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2000 870" width="2000" height="870"><rect width="2000" height="870" fill="#fff"/>{o}</svg>')
