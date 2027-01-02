"""Alexander Wang bodywear: nine stickers as whole little labels, two inks on white.

Blue and red from the packs, type outlined AW Chinatown Grotesque, the slogan slanted Helvetica Neue Condensed Black.
Every word is one already printed on the packs. A few parts move slowly; all of it rests if motion is reduced.

    python3 aw_stickers.py        # writes assets/alexander-wang/stickers/*.svg (needs the desktop fonts)
    import aw_stickers; aw_stickers.html("../", VER)
"""
import math, os, re
import aw_art as A
R, B, W, K = A.RED, A.BLUE, "#fff", "#000"
OUT = "assets/alexander-wang/stickers/"
CAP = .701
at = A.at

def ct(s, cx, cy, width=None, cap=None, c=B, rot=0, w="Bold", a="m", track=None):
    """Capitals centred on cy; as wide as width or with a cap height."""
    size = (cap or 50) / CAP
    if width: _, lo, hi = A._run(s, w, size, track); size *= width / (hi - lo)
    return at(cx, cy, A.text(s, 0, size * CAP / 2, size, w, c, a, track), rot)
def slog(s, x, y, width, c=W, rot=0):
    _, lo, hi = A._run(s, "Slogan", 100, None, 1, .2); z = 100 * width / (hi - lo)
    return at(x, y, A.text(s, 0, z * .357, z, "Slogan", c, "m", None, 1, .2), rot)
rect = lambda x, y, w, h, f, e="": f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{f}"{e}/>'
circ = lambda x, y, r, f, s="none", t=0: f'<circle cx="{x}" cy="{y}" r="{r}" fill="{f}" stroke="{s}" stroke-width="{t}"/>'
def P(d, f="none", s="none", t=3, e=""): return f'<path fill="{f}" stroke="{s}" stroke-width="{t}" stroke-linejoin="round" stroke-linecap="round"{e} d="{d}"/>'
mir = lambda s: f'<g transform="scale(-1 1)">{s}</g>'
both = lambda s: s + mir(s)
def star(n, a, b, f, s="none", t=0, turn=0):
    p = [((a if i % 2 == 0 else b) * math.cos(math.pi * i / n + turn), (a if i % 2 == 0 else b) * math.sin(math.pi * i / n + turn)) for i in range(2 * n)]
    return f'<path fill="{f}" stroke="{s}" stroke-width="{t}" stroke-linejoin="miter" d="M' + "L".join(f"{x:.1f} {y:.1f}" for x, y in p) + 'z"/>'
sc = lambda k, s: f'<g transform="scale({k})">{s}</g>'
def letter_a(h, c): return A.text("a", 0, h / 2, h / .565, "Bold", c, "m")

def ring(s, out, size, c, under=False, track=.07):
    """A word on a circle about 0, 0, set by its ink: the outermost point of any letter lies exactly at radius out. Letters are spaced at mid height, so over and under match."""
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    f, gs, cm, upm = A._font("Bold"); k = size / upm; sg = -1 if under else 1; L = []; x = 0
    for ch in s:
        g = gs[cm[ord(ch)]]; pen = DecomposingRecordingPen(gs); g.draw(pen); pts = [(p[0] * k, p[1] * k) for _, a in pen.value for p in a if p]
        lo, hi = (min(p[0] for p in pts), max(p[0] for p in pts)) if pts else (0, g.width * k)
        L.append((ch, x + (lo + hi) / 2, [(p[0] - (lo + hi) / 2, p[1]) for p in pts])); x += g.width * k + track * size
    a, b = L[0][1] + min(p[0] for p in L[0][2]), L[-1][1] + max(p[0] for p in L[-1][2])
    r = out - max(sg * p[1] for _, _, q in L for p in q)
    for _ in range(8): r += out - max(math.hypot(p[0], r + sg * p[1]) for _, _, q in L for p in q)
    m = r + sg * .28 * size
    return "".join(at(r * math.sin(t), -sg * r * math.cos(t), A.text(ch, 0, 0, size, "Bold", c, "m"), sg * math.degrees(t)) for ch, u, q in L if q for t in [(u - (a + b) / 2) / m])

CSS = """.turn{animation:t 120s linear infinite}@keyframes t{to{transform:rotate(360deg)}}
.lid{animation:l 5.2s steps(1) infinite}@keyframes l{0%,92%{opacity:0}93%,97%{opacity:1}98%,100%{opacity:0}}
.step{animation:s 2.4s steps(1) infinite}@keyframes s{0%{transform:none}50%{transform:rotate(11.25deg)}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}"""
S = {}
def label(n, x, y, w, h, alt, body): S[n] = (x, y, w, h, alt, body)

# ---------- 1  the seal: a cow, for the milk carton ----------
flower = lambda: "".join(at(0, 0, f'<circle cy="-14" r="7" fill="{W}" stroke="{B}" stroke-width="1.9"/>', i * 60) for i in range(6)) + circ(0, 0, 7, R, B, 1.9)
HEAD = "M0-88C38-88 62-70 61-38C60-8 46 18 46 46C46 78 26 92 0 92C-26 92-46 78-46 46C-46 18-60-8-61-38C-62-70-38-88 0-88z"
def cow(patch=B, lick=False):
    """Drawn about its own axis. Winking with a flower in its mouth; or, lick, both eyes open and the tongue out."""
    k = "h2" if lick else "h1"
    o = both(P("M-50-36C-74-68-118-70-140-46C-122-14-82-4-50-12z", W, B) + P("M-70-28C-84-47-106-51-123-43C-110-27-90-20-70-28z", R)
             + P("M-44-62C-68-74-76-98-61-125C-56-103-40-92-20-87z", W, B))
    o += P(HEAD, W) + f'<clipPath id="{k}"><path d="{HEAD}"/></clipPath><g clip-path="url(#{k})">' + P("M-80-110H0C0-76-4-48-8-22C-12 6-30 24-80 26z", patch) + "</g>" + P(HEAD, "none", B)
    o += P("M-29-85C-20-101 20-101 29-85C29-73 24-63 15-56C14-62 12-66 8-70C7-60 4-52 0-46C-4-52-7-60-8-70C-12-66-14-62-15-56C-24-63-29-73-29-85z", patch, W, 3)
    o += P("M0 30C40 30 66 46 66 72C66 98 38 112 0 112C-38 112-66 98-66 72C-66 46-40 30 0 30z", R, W, 5)
    o += both(at(-25, 60, f'<ellipse rx="10" ry="6.5" fill="{W}"/>', 16))
    smile = P("M-34 84C-20 96 20 96 34 84", "none", W, 3.5)
    o += f'<ellipse cx="-30" cy="-20" rx="13" ry="16" fill="{W}"/>' + circ(-28, -17, 7.5, B) + circ(-25.5, -20.5, 2.4, W) + f'<path class="lid" fill="{patch}" d="M-45-38h30v36h-30z"/>'
    if lick:
        o += f'<ellipse cx="30" cy="-20" rx="13" ry="16" fill="{W}" stroke="{B}" stroke-width="3"/>' + circ(32, -17, 7.5, B) + circ(34.5, -20.5, 2.4, W) + f'<path class="lid" fill="{W}" d="M14-39h32v38h-32z"/><path class="lid" fill="none" stroke="{B}" stroke-width="3.5" stroke-linecap="round" d="M18-16Q30-8 42-16"/>'
        return o + P("M2 93V116C2 126 7 133 15 133C23 133 28 126 28 116V87.600C20 91.500 11 93 2 93z", R, W, 4) + smile + P("M15 100V117", "none", W, 3)
    o += P("M18-16C24-26 38-26 44-16M41.500-20L50-24M36-23.500L41-31", "none", B, 3.5) + smile
    # the flower it is chewing
    stem = "M22 90.300C50 96 76 88 88 62"
    return o + P("M62 90C67 102 79 107 92 102C86 91 74 86 62 90z", B) + P(stem, "none", W, 7.5) + P(stem, "none", B, 3.5) + at(90, 56, flower())
ringa = "".join(at(262 * math.sin(t), -262 * math.cos(t), letter_a(25, W), math.degrees(t)) for t in (2 * math.pi * i / 24 for i in range(24)))
label("taste", -308, -308, 616, 616, "Round seal: packed with good taste, a cow chewing a flower inside a ring of small letters a",
      circ(0, 0, 305, W, B, 4) + circ(0, 0, 262, "none", B, 50) + circ(0, 0, 228, "none", B, 2.5) + circ(0, 0, 220, "none", B, 2.5) + f'<g class="turn">{ringa}</g>'
      + ring("packed with", 208, 48, R) + ring("good taste", 208, 48, R, True) + at(0, 10, sc(1.06, cow())))

# ---------- 1b  its pair: a bottle cap, the cow with its tongue out ----------
n, ro = 32, 286
cap = "M" + "".join(f"{ro * math.cos(t):.1f} {ro * math.sin(t):.1f}A30.5 30.5 0 0 1 " for t in (2 * math.pi * i / n for i in range(n))) + f"{ro} 0z"
label("fresh", -308, -308, 616, 616, "Round bottle cap: 100% Fresh! twice round a white cow with its tongue out on blue",
      P(cap, R) + circ(0, 0, 200, B, W, 8)
      + ring("100% Fresh!", 271, 60, W, False, .05) + ring("100% Fresh!", 271, 60, W, True, .05)
      + both(at(245, 0, sc(1.15, flower()))) + at(0, 6, sc(1.25, cow(R, True))))

# ---------- 2  the poster: a woman with a great deal of hair ----------
def woman():
    """About 0, 0 at the chin; shoulders run off below."""
    # hair: a beehive in rolls
    o = P("M-94-60C-134-78-138-126-116-150C-140-180-130-226-96-240C-108-272-86-310-52-310C-46-330-24-338 0-338C24-338 46-330 52-310C86-310 108-272 96-240C130-226 140-180 116-150C138-126 134-78 94-60C100-20 92 14 74 30H-74C-92 14-100-20-94-60z", B, W, 7)
    o += P("M-116-150C-66-194 66-194 116-150M-114-182C-62-222 62-222 114-182M-92-212C-50-252 50-252 92-212M-96-240C-54-276 54-276 96-240M-84-266C-46-302 46-302 84-266M-52-310C-26-322 26-322 52-310", "none", W, 3)
    # neck, shoulders and the ribbed tank
    body = "M-30-16V44C-34 62-84 66-120 84C-152 100-166 140-170 190H170C166 140 152 100 120 84C84 66 34 62 30 44V-16z"
    trim = "M-50 50C-50 126 50 126 50 50M-78 56C-72 116-98 142-112 190M78 56C72 116 98 142 112 190"
    o += P(body, W) + f'<clipPath id="w"><path d="{body}"/></clipPath><g clip-path="url(#w)">' + P("M-78 56C-72 116-98 142-112 190H112C98 142 72 116 78 56H50C50 126-50 126-50 56z", B)
    o += P("".join(f"M{u} 60V190" for u in range(-98, 99, 14)), "none", W, 2.4) + P("M-130 40H-78C-72 116-98 142-112 190H-130zM130 40H78C72 116 98 142 112 190H130zM-50 40V50C-50 126 50 126 50 50V40z", W) + P(trim, "none", R, 7) + "</g>" + P(body, "none", B)
    o += P("M-30 14C-14 30 14 30 30 14V-20H-30z", B)
    # face
    o += P("M-64-92C-64-132-38-150 0-150C38-150 64-132 64-92C64-40 40 6 0 6C-40 6-64-40-64-92z", W, B)
    o += P("M-66-96C-60-128-34-130 0-144C34-130 60-128 66-96C74-150 46-166 0-166C-46-166-74-150-66-96z", B)
    e = P("M-50-78C-42-92-22-92-14-76C-24-68-42-68-50-78z", W, B, 2.6) + P("M-50-78C-42-92-22-92-14-76z", B) + P("M-50-79L-60-83M-46-84L-55-91M-39-88L-45-96", "none", B, 2.6)
    o += both(e + P("M-52-104C-42-112-28-112-17-105", "none", B, 5)) + circ(-30, -75, 5, B) + circ(34, -75, 5, B)
    o += P("M-9-92C-4-76-8-56-12-44C-10-36 2-34 10-40", "none", B, 3)
    o += P("M-22-18C-14-26-6-28 0-24C6-28 14-26 22-18C14-6-14-6-22-18z", R) + P("M-22-18C-8-15 8-15 22-18", "none", W, 2.4) + circ(28, -36, 3, B)
    o += both(circ(-72, -36, 15, "none", R, 5.5))
    return o
pw, ph, f = 540, 660, 20
# the words are exactly as wide as the round 3 below them, 24 from the frame on the right and at the foot
z3 = 20
for _ in range(6): _, lo, hi = A._run("SERVINGS", "Bold", z3); z3 *= 137 / (hi - lo)
label("valu", 0, 0, pw, ph, "Label like a comic cover: Val-u packed, 3 servings per package, a woman with a tall beehive in a blue ribbed tank",
      rect(0, 0, pw, ph, B) + rect(f, f, pw - 2 * f, ph - 2 * f, W) + f'<clipPath id="a"><path d="M{f} {f}H{pw - f}V{ph - f}H{f}z"/></clipPath><g clip-path="url(#a)">'
      + f'<ellipse cx="270" cy="176" rx="310" ry="152" fill="{R}"/>' + ct("VAL-U", 270, 118, 448, c=W)
      + at(196, 486, sc(.86, woman()))
      + "".join(ct(t, 359, 398 + i * 27, cap=z3 * CAP, c=R, a="s") for i, t in enumerate(("SERVINGS", "PER", "PACKAGE"))) + "</g>"
      + at(0, 0, f'<path fill="{B}" d="M344 232L500 212V270L344 290z"/>' + ct("PACKED", 422, 251, 128, c=W, rot=-7.3))
      + circ(427.5, 547.5, 66, W, R, 5) + circ(427.5, 547.5, 57, "none", R, 2.5) + ct("3", 427.5, 547.5, cap=70, c=R))

# ---------- 3  a spool of cotton, the label is its paper band ----------
w, h = 640, 340
wind = "".join(f"M{x} 20C{x + 5} 110 {x + 13} 230 {x + 18} 320" for x in range(28, 600, 9))
flange = rect(0, 0, 56, h, R, ' rx="12"') + P("M44 14V326", "none", W, 3)
label("fiber", 0, 0, w, h, "Label shaped like a spool of blue thread with red ends, HI-FIBER on its paper band: micro ribbed cotton, 100%, Treat Your Body Right!",
      f'<clipPath id="e"><path d="M50 30Q320 14 590 30V310Q320 326 50 310z"/></clipPath><g clip-path="url(#e)">' + rect(50, 0, 540, h, B) + P(wind, "none", W, 2) + "</g>"
      + rect(50, 76, 540, 188, W) + P("M50 85H590M50 255H590", "none", R, 5)
      + ct("HI-FIBER", 320, 170, 464)
      + ct("micro ribbed", 88, 115, cap=19, c=R, a="s") + ct("100%", 552, 115, cap=19, c=R, a="e")
      + ct("cotton", 88, 226, cap=19, c=R, a="s") + slog("Treat Your Body Right!", 433, 226, 226, R)
      + flange + at(640, 0, mir(flange))
      # the loose end, looped over the right flange
      + '<clipPath id="f"><path d="M584 0H640V340H500V264H584z"/></clipPath><g clip-path="url(#f)">' + "".join(P("M540 250C550 284 590 262 610 270C630 278 626 308 611 308C594 308 598 284 606 264C613 246 618 230 612 210", "none", c, t) for c, t in ((W, 10), (B, 5))) + "</g>")

# ---------- 4  size M: a strongman, the M across his tank ----------
def strongman():
    """Both arms up; 0, 0 is the pit of the neck, the waist runs off below."""
    limb = "M22-62V-48C34-32 58-32 78-30C96-32 108-24 114-12C118-46 146-54 154-28C152-52 142-72 128-88L160-98C188-66 202-22 192 10C184 34 150 46 104 46C98 90 84 130 82 230H0V-62z"
    fist = '<rect x="-26" y="-23" width="52" height="43" rx="16" ' + f'fill="{W}" stroke="{B}" stroke-width="5"/>' + P("M-12-21V-5M1-21V-5M14-21V-5M-24 2H2A6.500 6.500 0 0 1 2 15H-10", "none", B, 3.5)
    arm = P(limb, W, B, 5) + P("M114-12C118 0 116 12 108 20M154-28C156-18 162-10 170-8", "none", B, 4)
    arm += at(139, -117, fist, -16) + P("M127.500-84.900L165-96.500", "none", B, 14, ' style="stroke-linecap:butt"') + P("M130-85.700L162.500-95.700", "none", R, 7, ' style="stroke-linecap:butt"')
    o = both(arm) + P("M-19.500-62H19.500V-46L40-30V40H-40V-30L-19.500-46z", W)
    # the ribbed tank
    tank = "M-62-44C-62 20-84 40-94 62L-106 88V232H106V88L94 62C84 40 62 20 62-44H38C38 34-38 34-38-44z"
    neck = "M-38-44C-38 34 38 34 38-44M-62-44C-62 20-84 40-94 62L-106 88M62-44C62 20 84 40 94 62L106 88"
    o += f'<clipPath id="q"><path d="{limb}"/><path d="{limb}" transform="scale(-1 1)"/></clipPath><clipPath id="k"><path d="{tank}"/></clipPath><g clip-path="url(#q)">' + P(tank, B) + '<g clip-path="url(#k)">' + P("".join(f"M{x} -40V232" for x in range(-77, 78, 11)), "none", W, 1.8) + "</g>"
    o += P(neck, "none", W, 11) + P(neck, "none", R, 6) + "</g>" + both(P("M22-62V-48C34-32 58-32 78-30M104 46C98 90 84 130 82 230", "none", B, 5))
    o += rect(-64.5, 57, 129, 94, B) + ct("M", 0, 104, cap=80, c=W)
    # head
    o += both(P("M50-112C64-122 72-108 66-96C62-84 54-82 48-86z", W, B, 5))
    o += P("M-52-128C-54-170-30-188 0-188C30-188 54-170 52-128C52-78 34-44 0-44C-34-44-52-78-52-128z", W, B, 5)
    o += P("M-55-118C-64-172-36-198 0-198C36-198 64-172 55-118C50-130 48-142 46-150C26-150 8-158 0-172C-8-158-26-150-46-150C-48-142-50-130-55-118z", B)
    o += both(P("M14-133C22-141 34-141 42-134", "none", B, 6) + circ(27, -117, 6, B) + circ(37, -93, 8, R)
              + P("M0-91C10-100 24-98 32-88C40-80 52-82 54-94C66-82 58-62 38-62C20-62 8-70 0-80z", B, W, 2.5))
    o += P("M-4-120C-6-108-12-102-8-96C-4-92 4-92 8-96", "none", B, 4) + P("M-11-65C-6-58 6-58 11-65C6-68-6-68-11-65z", R)
    return o + f'<path class="lid" fill="{W}" d="M-36-125h72v15h-72z"/>' + f'<path class="lid" fill="none" stroke="{B}" stroke-width="4" stroke-linecap="round" d="M-35-116Q-27-110-19-116M19-116Q27-110 35-116"/>'
sizes = ("x-small", "small", "medium", "large", "x-large")
label("m", -308, -308, 616, 616, "Round size sticker: a strongman with a curled moustache flexing both arms, the letter M across his blue ribbed tank, the five sizes running round it",
      circ(0, 0, 300, W, R, 12) + circ(0, 0, 222, "none", B, 10) + f'<clipPath id="b"><circle r="217"/></clipPath><g clip-path="url(#b)">{circ(0, 0, 217, R)}{at(0, 10, strongman())}</g>'
      + "".join(at(0, 0, A.arc(s, 245, 41, B, False, .07), i * 72) for i, s in enumerate(sizes)))

# ---------- 5  the letter a, a pack laid open ----------
w, h = 560, 640
rays = "".join(f'<path fill="{R}" d="M0 0L{620 * math.cos(t - .0654):.1f} {620 * math.sin(t - .0654):.1f}L{620 * math.cos(t + .0654):.1f} {620 * math.sin(t + .0654):.1f}z"/>' for t in (2 * math.pi * i / 24 for i in range(24)))
label("a", 0, 0, w, h, "Label laid open: a red letter a on a white disc in red rays, bodywear in white on a blue band, alexanderwang on the flap",
      rect(70, 0, 420, 84, B) + A.wordmark(280, 52, 350, W) + f'<clipPath id="c"><path d="M0 84H560V464H0z"/></clipPath><g clip-path="url(#c)">' + at(280, 274, rays) + "</g>"
      + circ(280, 274, 166, W) + at(280, 274, letter_a(196, R)) + P("M1.500 84H558.500V464H1.500z", "none", R, 3) + rect(0, 464, 560, 92, B) + A.bodywear(280, 528, 380, W)
      + "".join(rect(70, 564 + i * 8, 420, 3, B) for i in range(7)) + rect(70, 622, 420, 18, R))

# ---------- 6  one classic brief, black ----------
import aw_flats as F
w, h = 640, 340
ribs = "".join(rect(x, 0, 2.4, h, W) for x in range(8, 262, 9))
label("brief", 0, 0, w, h, "Red label: micro ribbed classic brief in black, x-small",
      rect(0, 0, w, h, R) + ribs + circ(136, 170, 112, W) + F.solid("briefs", 136, 172, 168, None, K, W, K, 2.4, word=False)
      + A.text("bodywear is pre-shrunk with a universal fit to", 296, 52, 12.4, "Bold", K, "s", width=324) + A.text("keep them looking good wear after wear.", 296, 69, 12.4, "Bold", K, "s", width=324 * .87)
      + rect(296, 100, 344, 140, K) + A.text("micro ribbed", 316, 158, 46, "Bold", W, "s", width=296) + A.text("classic brief", 316, 212, 46, "Bold", R, "s", width=296)
      + ct("x-small", 296, 288, cap=23, c=W, a="s") + ct("black", 620, 288, cap=23, c=K, a="e"))

# ---------- 7  three white, drying ----------
w, h = 640, 330
side = lambda: rect(0, 40, 38, 250, B) + rect(38, 40, 38, 250, R) + ct("WHITE", 19, 165, cap=17, c=W, rot=-90) + ct("size M", 57, 165, cap=17, c=W, rot=-90)
peg = lambda x, y: rect(x - 4, y - 15, 8, 27, R, ' rx="2"') + P(f"M{x - 4} {y - 3}h8", "none", W, 2)
Y = lambda x: 178 + 12 * (1 - ((x - 320) / 244) ** 2)
label("three", 0, 0, w, h, "Wrapper label: 3 white, size M, three white briefs pegged on a washing line",
      side() + at(640, 330, side(), 180) + rect(76, 0, 488, 330, R) + rect(76, 40, 488, 250, W) + rect(76, 156, 488, 134, B)
      + ct("3", 98, 98, cap=82, c=R, a="s") + ct("WHITE", 542, 98, 324, a="e")
      + P("M76 178Q320 202 564 178", "none", W, 3)
      + "".join(at(x, Y(x), F.solid("briefs", 0, 40, 108, None, W, B, R, 1.8, word=False) + peg(-46, 2) + peg(46, 2), math.degrees(math.atan(-24 * (x - 320) / 244 ** 2))) for x in (164, 320, 476)))

# ---------- 8  the rooster, for the cereal box ----------
def rooster():
    """Crowing to the right; the eye is about 0, 0."""
    o = P("M-58-34C-96-44-112-84-92-108C-84-92-74-86-62-86C-76-120-58-152-28-156C-34-136-28-118-16-108C-16-140 12-164 44-154C30-142 26-124 32-108C46-126 72-130 88-114C68-106 60-84 58-62z", R)
    o += P("M44-10L146-62C150-34 128-4 92 10L60 14z", W, B, 4) + P("M60 14L92 10C118 22 128 44 118 66C96 66 64 52 44 30z", W, B, 4) + P("M50 12C78 14 94 27 99 43C80 43 62 36 46 24z", R)
    o += P("M58-62C34-84-34-76-58-34C-84 16-96 86-150 150L-150 260H150C132 200 100 150 70 110C52 84 44 58 46 32C60 22 66 4 60-18C66-34 66-50 58-62z", B)
    # the hackle: one feather, fanned
    feather = P("M0 0C-17 42-13 92 0 132C13 92 17 42 0 0z", B, W, 3) + P("M0 24V108", "none", W, 2)
    o += "".join(at(-68 + 19 * i, 46 - 1.6 * (i - 2.5) ** 2, feather, 24 - 7.2 * i) for i in (0, 5, 1, 4, 2, 3))
    o += P("M41 28C58 28 68 50 66 72C64 97 44 105 33 88C22 70 22 28 41 28z", R, W, 4)
    o += circ(14, -24, 21, W) + circ(19, -25, 11, B) + circ(23, -29, 3.6, W) + P("M-10-42C2-54 24-54 38-42", "none", W, 4)
    return o + f'<path class="lid" fill="{B}" stroke="{W}" stroke-width="3" d="M-7-24a21 21 0 0 1 42 0a21 21 0 0 1 -42 0z"/>'
w, h = 540, 660
label("day", 0, 0, w, h, "Tall red label: a blue rooster crowing in a white sun, All Day Every Day!",
      rect(0, 0, w, h, R) + circ(270, 262, 232, W) + f'<clipPath id="d"><path d="M0 0H540V262H502A232 232 0 0 1 38 262H0z"/></clipPath><g clip-path="url(#d)">{at(252, 236, sc(1.12, rooster()))}</g>'
      + rect(0, 452, w, 148, B) + slog("All Day Every Day!", 270, 526, 476) + "".join(rect(0, 608 + i * 9, w, 3.4, W) for i in range(5)))

def write():
    d = os.path.join(A.HERE, OUT); os.makedirs(d, exist_ok=True)
    for n, (x, y, w, h, _, s) in S.items():
        s = re.sub(r"\d+\.\d\d+", lambda m: f"{float(m.group()):.{1 if float(m.group()) > 20 else 3}f}", s)
        open(d + n + ".svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x} {y} {w} {h}" width="{w}" height="{h}">' + (f"<style>{CSS}</style>" if "class=" in s else "") + s + "</svg>")

COLS = (("fiber", "fresh", "a"), ("taste", "valu", "brief"), ("day", "m", "three"))
def html(r, ver):
    img = lambda n: f'<img class="is-{n}" src="{r}{OUT}{n}.svg?v={ver}" width="{S[n][2]}" height="{S[n][3]}" alt="{S[n][4]}" loading="lazy" decoding="async">'
    return '<div class="aw-stickers">' + "".join("<div>" + "".join(map(img, c)) + "</div>" for c in COLS) + "</div>"

if __name__ == "__main__":
    write(); print({n: os.path.getsize(os.path.join(A.HERE, OUT, n + ".svg")) for n in S})
