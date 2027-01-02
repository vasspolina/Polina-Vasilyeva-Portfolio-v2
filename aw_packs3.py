"""Alexander Wang page: Packaging v3, boxes in one ink each, red or blue, that wear the underwear they hold.

White underwear: the garment is the white of the board and covers most of the box, the ink shows at its openings.
Black underwear: the same drawing turned over, the garment in solid ink and the openings white.
Briefs have their waistband round the top of the box, bralettes round the foot, so one stands on the other as a set.
Panels in hundredths of an inch, 5.45 x 2.7 x 6.5 like the v2 bralettes box; type, seams and folding from aw_flats.py.

    python3 aw_packs3.py                    # writes assets/alexander-wang/flats/v3-*.svg (needs the desktop fonts)
    import aw_packs3; aw_packs3.html("../", VER)
"""
import math, os, re
HERE = os.path.dirname(os.path.abspath(__file__)); DIR = "assets/alexander-wang/flats/"
BOXES = (("briefs", "blue", "white", "Classic briefs"), ("bralettes", "red", "white", "V-neck bralettes"), ("briefs", "blue", "black", "Classic briefs"), ("bralettes", "red", "black", "V-neck bralettes"))

# ---------- page ----------
def _img(r, ver, n, alt):
    w, h = re.search(r'width="(\d+)" height="(\d+)"', open(os.path.join(HERE, DIR, n + ".svg")).read(400)).groups()
    return f'<img src="{r}{DIR}{n}.svg?v={ver}" width="{w}" height="{h}" alt="{alt}" loading="lazy" decoding="async">'
def html(r, ver):
    figs = "".join(f'<figure><figcaption>{t}, {c}</figcaption>' + _img(r, ver, f"v3-{g}-{c}", f"{t} box laid open for {c} underwear, " + (f"white with a little {i}" if c == "white" else f"{i} with a little white") + ", the garment drawn round all four walls") + "</figure>" for g, i, c, t in BOXES)
    return f"""<div class="aw-ch awp awp3"><h3>Packaging v3</h3>
  <div class="awp3-set">{_img(r, ver, "v3-set", "Bralettes boxes standing on briefs boxes: mostly white with red or blue for white underwear, mostly red or blue for black underwear")}</div>
  <div class="awp3-flats">{figs}</div></div>"""

# ---------- art ----------
FW, SD, H = 545, 270, 650; RUN = 2 * (FW + SD); FC, BC = FW / 2, FW * 1.5 + SD
def draw():
    import aw_flats as F
    A, W, ct, rect, at, line = F.A, F.W, F.ct, F.rect, F.at, F.line
    def hole(d, skin, body, seam):
        """An opening with its binding: a seam and a row of stitches running beside the edge."""
        p = lambda c, w, x="": f'<path fill="none" stroke="{c}" stroke-width="{w}"{x} d="{d}"/>'
        return p(seam, 50) + p(body, 43) + p(seam, 29, ' stroke-dasharray="9 7"') + p(body, 23) + f'<path fill="{skin}" stroke="{seam}" stroke-width="5" d="{d}"/>' + (edges(seam, skin, d) if skin == W else "")
    def edges(seam, skin, d=None):
        """The corners of a box standing up (class e, left out of the flats): white in the ink, ink across the white openings."""
        ids[0] += 1; i = f"h{ids[0]}"; l = f'<path class="e" fill="none" stroke="{{}}" stroke-width="5" d="M0 0H{RUN}' + "".join(f"M{x} 0V{H}" for x in (0, FW, FW + SD, 2 * FW + SD, RUN)) + '"/>'
        return f'<clipPath id="{i}"><path d="{d}"/></clipPath><g clip-path="url(#{i})">{l.format(blank[seam])}</g>' if d else l.format(seam)
    def band(y, h, ink, low):
        """White elastic round the box with its two lines, in the ink of the box."""
        o = rect(0, y, RUN, h, W)
        a = y + h - 38 if low else y + 14
        o += rect(0, a, RUN, 9, ink) + rect(0, a + 16, RUN, 9, ink) + rect(0, y if low else y + h - 5, RUN, 5, ink)
        b = y + 46 if low else y + h - 22
        for c in (FC, BC): o += A.wordmark(c, b, 440, ink)
        for c in (FW + SD / 2, RUN - SD / 2): o += A.bodywear(c, b, 196, ink)
        return o
    ids = [0]; blank = {W: None}
    stitch = lambda y, c: f'<path stroke="{c}" stroke-width="3" stroke-dasharray="9 7" d="M0 {y}H{RUN}"/>'
    def star(x, y, r, f, t, l1, l2=""):
        return at(x, y, F.burst(r, r, 16, r * .16, f) + (ct(l1, 0, -r * .2, r * 1.2, None, t) + ct(l2, 0, r * .24, r * 1.2, None, t) if l2 else ct(l1, 0, 0, r * 1.36, None, t)), -12)
    def box(g, ink, color):
        body, skin = (W, ink) if color == "white" else (ink, W); seam = skin; n = f"3-{g}-{color}"; o = rect(0, 0, RUN, H, body); sides = (-SD / 2, FW + SD / 2, RUN - SD / 2)
        blank[seam] = ink
        if color == "black": o += edges(W, W)
        mini = lambda m, x, y, w: F.solid(m, x, y, w, None, body, seam, skin, 2, (W, 2) if g == "briefs" and color == "black" else None, 0, False).replace(A.RED, ink).replace(A.BLUE, ink)
        t = lambda s, x, y, w, c=seam, cap=None, rot=0: ct(s, x, y, w, cap, c, rot)
        if g == "briefs":
            for i, s in enumerate(sides):
                # the front leg is cut higher than the back; on the next side the two change places
                f, b = (349.5, 300) if i == 1 else (300, 349.5)
                o += (hole(f"M{s - f} 700C{s - f + 8} 520 {s - 190} 352 {s} 346C{s + 190} 352 {s + b - 8} 520 {s + b} 700z", skin, body, seam))
                o += f'<path stroke="{seam}" stroke-width="4" d="M{s} 104V322"/>'
            o += band(0, 104, ink, False) + stitch(114, seam)
            o += t("CLASSIC", FC, 178, 420) + t("BRIEFS", FC, 281, 420) + t("MICRO", FC, 388, 170) + t("RIBBED", FC, 430, 170)
            o += f'<path fill="none" stroke="{seam}" stroke-width="3" stroke-dasharray="9 7" d="M{FC - 84} 560Q{FC} 578 {FC + 84} 560"/>'
            o += star(466, 556, 66, body, skin, "100%", "COTTON") + t("3", 72, 530, None, body, 74) + t("SERVINGS", 84, 594, 120, body) + t("PER PACKAGE", 84, 619, 120, body)
            o += F.facts(BC - 150, 176, 300, 17, 31, seam) + mini("briefs", BC, 462, 132) + F.bars(BC - 80, 556, 160, 56, seam)
            for s in sides[1:]: o += t(color.upper(), s, 500, 226, body)
        else:
            for s in sides: o += hole(f"M{s - 190} -60C{s - 176} 120 {s - 160} 318 {s} 322C{s + 160} 318 {s + 176} 120 {s + 190} -60z", skin, body, seam)
            for c, y in ((FC, 302), (BC, 168)): o += hole(f"M{c - 136} -60C{c - 128} {y * .42:.0f} {c - 66} {y * .76:.0f} {c} {y}C{c + 66} {y * .76:.0f} {c + 128} {y * .42:.0f} {c + 136} -60z", skin, body, seam)
            o += band(546, 104, ink, True) + stitch(536, seam)
            o += t("V-NECK", FC, 398, 300) + t("BRALETTES", FC, 481, 440) + star(FC, 92, 78, body, skin, "100%", "COTTON")
            o += mini("v-neck bralettes", BC, 62, 112) + F.facts(BC - 190, 246, 380, 19, 39, seam)
            for s in sides[1:]: o += t(color.upper(), s, 84, 200, body) + t("3 SERVINGS", s, 154, 200, body) + t("PER PACKAGE", s, 188, 200, body) + t("MICRO", s, 398, 200) + t("RIBBED", s, 466, 200)
        for k, x, w in (("front", 0, FW), ("right", FW, SD), ("back", FW + SD, FW), ("left", 2 * FW + SD, SD)): F.panel(f"{n}-{k}", w, H, f'<use href="#{n}-run" x="{-x:g}"/>')
        RUNS[n] = o
        # the lid: the inside of the waistband, or the two straps going over; the foot: the gusset, or the slogan
        if g == "briefs":
            F.panel(n + "-top", FW, SD, rect(0, 0, FW, SD, body), A.lockup(FC, 92, 430, seam, seam))
            F.panel(n + "-bottom", FW, SD, rect(0, 0, FW, SD, skin), f'<path fill="{body}" stroke="{seam}" stroke-width="5" d="M{FC - 64} -9H{FC + 64}L{FC + 110} {SD + 9}H{FC - 110}z"/>', t("VAL-U", FC, 135, 130), )
        else:
            strap = lambda x: rect(x, -9, 78, SD + 18, body) + "".join(f'<path stroke="{seam}" stroke-width="3.5" d="M{x + u} 0V{SD}"/>' for u in (22, 56))
            F.panel(n + "-top", FW, SD, rect(0, 0, FW, SD, skin), strap(FC - 214), strap(FC + 136), A.lockup(FC, 112, 232, body, body))
            F.panel(n + "-bottom", FW, SD, rect(0, 0, FW, SD, body), t("TREAT YOUR", FC, 92, 430), t("BODY RIGHT!", FC, 176, 430))
        return n
    def flat(n, ink):
        x = FW; p = lambda k, x, y: F.put(f"{n}-{k}", x, y); y = SD
        o = p("top", 0, 0) + p("front", 0, y) + p("right", FW, y) + p("back", FW + SD, y) + p("left", 2 * FW + SD, y) + p("bottom", 0, y + H)
        cut = f"M0 0H{FW}V{y}H{RUN}V{y + H}H{FW}V{y + H + SD}H0z"
        fold = f"M0 {y}H{FW}V{y + H}H0M{FW + SD} {y}V{y + H}M{2 * FW + SD} {y}V{y + H}"
        o += f'<path fill="none" stroke="{W}" stroke-width="4" d="{fold}"/><path fill="none" stroke="{ink}" stroke-width="4" stroke-dasharray="13 9" d="{fold}"/>' + line(cut, ink, 4.5)
        return F.sheet(RUN, H + 2 * SD, "<style>.e{display:none}</style>" + o)
    def save(n, s):
        runs = "".join(f'<g id="{k}-run">{v}</g>' for k, v in RUNS.items() if f'"#{k}-run"' in s); i = s.index(">") + 1
        open(os.path.join(HERE, DIR, n + ".svg"), "w").write(re.sub(r"(\d\.\d)\d+", r"\1", s[:i] + f"<defs>{runs}</defs>") + s[i:])
    N = {}; RUNS = {}
    for g, i, c, _ in BOXES:
        ink = A.RED if i == "red" else A.BLUE; N[g, c] = (box(g, ink, c), ink); save(f"v3-{g}-{c}", flat(*N[g, c]))
    s = F.Scene(24)
    box2 = []
    def hull(P):
        P = sorted(P); c = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]); R = []
        for Q in (P, P[::-1]):
            k = []
            for q in Q:
                while len(k) > 1 and c(k[-2], k[-1], q) <= 0: k.pop()
                k.append(q)
            R += k[:-1]
        return R
    def stand(g, c, x, z, yaw, y=0):
        n, ink = N[g, c]; s.box(x, z, yaw, FW, H, SD, {k: f"{n}-{k}" for k in ("front", "right", "left", "top")}, y, ink if c == "white" else "none", lay=y / 400)
        q = hull([s.pt(a * FW / 2, b * H, d * SD / 2, math.radians(yaw), (x, y, z)) for a in (-1, 1) for b in (0, 1) for d in (-1, 1)]); box2.extend(q)
        l, z0, art = s.items[-1]; s.items[-1] = (l, z0, art + line("M" + "L".join(f"{u:.1f} {v:.1f}" for u, v in q) + "z", ink, 5))
    for d, c in ((0, "white"), (1830, "black")):
        stand("briefs", c, d, 0, 27); stand("bralettes", c, d, 0, 27, H)
        stand("briefs", c, d + 740, 210, -27); stand("bralettes", c, d + 1130, -260, -27)
    X, Y = [q[0] for q in box2], [q[1] for q in box2]; m = 6
    save("v3-set", s.svg(math.floor(min(X)) - m, math.floor(min(Y)) - m, math.ceil(max(X)) + m, math.ceil(max(Y)) + m))
    print({f: os.path.getsize(os.path.join(HERE, DIR, f)) // 1024 for f in sorted(os.listdir(os.path.join(HERE, DIR))) if f.startswith("v3")})

if __name__ == "__main__": draw()
