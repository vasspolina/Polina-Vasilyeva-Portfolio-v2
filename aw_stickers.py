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

CSS = """.turn{animation:t 120s linear infinite}@keyframes t{to{transform:rotate(360deg)}}
.lid{animation:l 5.2s steps(1) infinite}@keyframes l{0%,92%{opacity:0}93%,97%{opacity:1}98%,100%{opacity:0}}
.step{animation:s 2.4s steps(1) infinite}@keyframes s{0%{transform:none}50%{transform:rotate(11.25deg)}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}"""
S = {}
def label(n, x, y, w, h, alt, body): S[n] = (x, y, w, h, alt, body)

# ---------- 1  the seal: a cow, for the milk carton ----------
flower = lambda: "".join(at(0, 0, f'<circle cy="-12" r="8.5" fill="{W}" stroke="{B}" stroke-width="2.5"/>', i * 60) for i in range(6)) + circ(0, 0, 7.5, R, B, 2.5)
def cow(patch=B, lick=False):
    """Winking with a flower in its mouth; or, lick, both eyes open and the tongue out."""
    o = both(P("M-50-34C-78-66-122-66-138-44C-124-14-84-2-54-10z", W, B) + P("M-66-31C-86-48-108-50-120-41C-108-26-86-18-66-20z", R)
             + P("M-44-62C-66-74-72-98-58-122C-54-100-38-90-20-84z", W, B))
    o += P("M0-88C38-88 62-70 61-38C60-8 46 18 46 46C46 78 26 92 0 92C-26 92-46 78-46 46C-46 18-60-8-61-38C-62-70-38-88 0-88z", W, B)
    o += P("M-4-88C-42-88-62-70-61-38C-60-14-52 4-48 24C-26 22-10 4-8-22C-7-44 0-62-4-88z", patch)
    o += P("M-24-92C-18-76-10-66 2-58C2-68 6-72 10-64C14-70 20-72 20-62C30-70 32-82 26-92C12-100-10-100-24-92z", patch, W, 2.5)
    o += P("M0 30C40 30 66 46 66 72C66 98 38 112 0 112C-38 112-66 98-66 72C-66 46-40 30 0 30z", R, W, 5)
    o += both(P("M-34 60C-28 52-16 54-14 64C-18 72-30 70-34 60z", W)) + P("M-34 88C-18 98 18 98 34 88", "none", W, 3.5)
    o += f'<ellipse cx="-30" cy="-20" rx="13" ry="16" fill="{W}"/>' + circ(-28, -17, 7.5, B) + circ(-25.5, -20.5, 2.4, W) + f'<path class="lid" fill="{B}" d="M-45-38h30v36h-30z"/>'
    if lick:
        o += f'<ellipse cx="30" cy="-20" rx="13" ry="16" fill="{W}" stroke="{B}" stroke-width="3"/>' + circ(32, -17, 7.5, B) + circ(34.5, -20.5, 2.4, W) + f'<path class="lid" fill="{W}" d="M14-39h32v38h-32z"/><path class="lid" fill="none" stroke="{B}" stroke-width="3.5" stroke-linecap="round" d="M18-16Q30-8 42-16"/>'
        return o + P("M8 94C6 118 12 136 28 136C44 136 48 116 42 88C32 93 20 95 8 94z", R, W, 4) + P("M26 97L28 119", "none", W, 3)
    o += P("M18-16C24-26 38-26 44-16M44-16L52-20M40-21L46-29", "none", B, 3.5)
    # the flower it is chewing
    o += P("M30 91C54 96 72 90 84 72", "none", B, 3.5) + P("M58 93C62 106 74 110 84 104C80 94 70 90 58 93z", B)
    return o + at(88, 62, flower())
ringa = "".join(at(262 * math.sin(t), -262 * math.cos(t), letter_a(25, W), math.degrees(t)) for t in (2 * math.pi * i / 24 for i in range(24)))
label("taste", -308, -308, 616, 616, "Round seal: packed with good taste, a cow chewing a flower inside a ring of small letters a",
      circ(0, 0, 305, W, B, 4) + circ(0, 0, 262, "none", B, 50) + circ(0, 0, 228, "none", B, 2.5) + circ(0, 0, 220, "none", B, 2.5) + f'<g class="turn">{ringa}</g>'
      + A.arc("packed with", 172, 50, R, False, .07) + A.arc("good taste", 207, 50, R, True, .07) + at(0, 10, sc(1.06, cow())))

# ---------- 1b  its pair: a bottle cap, the cow with its tongue out ----------
n, ro = 32, 286
cap = "M" + "".join(f"{ro * math.cos(t):.1f} {ro * math.sin(t):.1f}A30.5 30.5 0 0 1 " for t in (2 * math.pi * i / n for i in range(n))) + f"{ro} 0z"
label("fresh", -308, -308, 616, 616, "Round bottle cap: 100% Fresh! twice round a white cow with its tongue out on blue",
      P(cap, R) + circ(0, 0, 200, B, W, 8)
      + A.arc("100% Fresh!", 223, 62, W, False, .06) + A.arc("100% Fresh!", 266.5, 62, W, True, .06)
      + both(at(245, 0, sc(1.15, flower()))) + at(0, 6, sc(1.25, cow(R, True))))

# ---------- 2  the poster: a woman with a great deal of hair ----------
def woman():
    """About 0, 0 at the chin; shoulders run off below."""
    # hair: a beehive in rolls
    o = P("M-92-60C-128-74-134-118-112-142C-138-170-128-214-98-230C-112-262-88-300-56-306C-46-336 30-344 48-312C86-310 112-272 98-240C132-226 140-178 116-150C138-122 132-76 94-60C100-20 92 14 74 30L-74 30C-92 14-98-20-92-60z", B, W, 7)
    o += P("M-112-142C-70-190 62-196 116-150M-98-230C-56-270 58-278 98-240M-104-126C-60-172 56-176 106-134M-92-214C-50-252 52-260 92-224M-56-306C-30-318 26-320 48-312M-64-290C-30-304 30-306 60-296", "none", W, 3)
    o += P("M-116-176C-60-218 62-224 120-184M-90-262C-50-292 50-296 88-266", "none", W, 3)
    # neck, shoulders and the ribbed tank
    o += P("M-30-16V44C-34 64-96 66-132 88C-156 104-166 140-170 190H170C166 140 156 104 132 88C96 66 34 64 30 44V-16z", W, B)
    o += P("M-78 70C-74 118-98 142-112 190H112C98 142 74 118 78 70L50 62C44 122-44 122-50 62z", B, B)
    o += P("".join(f"M{u} {y}L{u * 1.05:.0f} 190" for u, y in ((-84, 148), (-70, 120), (-56, 106), (-42, 117), (-28, 123), (-14, 126), (0, 127), (14, 126), (28, 123), (42, 117), (56, 106), (70, 120), (84, 148))), "none", W, 2.4)
    o += P("M-50 62C-44 122 44 122 50 62M-78 70C-74 118-98 142-112 190M78 70C74 118 98 142 112 190", "none", R, 7)
    o += P("M-30 14C-14 30 14 30 30 14V2H-30z", B)
    # face
    o += P("M-64-92C-64-132-38-150 0-150C38-150 64-132 64-92C64-40 40 6 0 6C-40 6-64-40-64-92z", W, B)
    o += P("M-66-96C-60-128-34-134 4-154C12-132 52-126 66-96C74-150 46-166 0-166C-46-166-74-150-66-96z", B)
    e = P("M-50-78C-42-92-22-92-14-76C-24-68-42-68-50-78z", W, B, 2.6) + P("M-50-78C-42-92-22-92-14-76z", B) + P("M-50-79L-61-85M-46-85L-56-94M-39-89L-45-99", "none", B, 3)
    o += both(e + P("M-54-102L-16-97", "none", B, 5.5)) + circ(-30, -75, 5, B) + circ(34, -75, 5, B)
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
      + "".join(P("M566 284C590 262 622 262 624 286C626 310 598 312 600 290C602 262 622 244 614 214", "none", c, t) for c, t in ((W, 10), (B, 5))))

# ---------- 4  size M: a strongman, the M across his tank ----------
def strongman():
    """Both arms up; 0, 0 is the pit of the neck, the waist runs off below."""
    arm = P("M20-44C34-30 58-32 78-30C96-32 108-24 114-12C118-46 146-54 154-28C152-52 142-72 128-88L160-98C188-66 202-22 192 10C184 34 150 46 104 46C98 90 84 130 82 230H0V-44z", W, B, 5)
    arm += P("M114-12C118 0 116 12 108 20M154-28C156-18 162-10 170-8", "none", B, 4)
    arm += P("M118-92C106-104 106-126 118-136C130-146 156-146 166-134C174-122 172-104 162-94C150-86 130-86 118-92z", W, B, 5) + P("M111-114C124-119 138-118 146-108M128-142L130-124M143-144L144-124M157-141L157-122", "none", B, 3.5)
    arm += P("M126-84L160-95", "none", R, 9)
    o = both(arm) + P("M-22-60H22V-40L36-36C36 30-36 30-36-36L-22-40z", W) + both(P("M22-52V-44", "none", B, 5))
    # the ribbed tank
    tank = "M-62-31C-62 20-84 40-94 62C-92 110-84 150-82 232H82C84 150 92 110 94 62C84 40 62 20 62-31L38-33C38 34-38 34-38-33z"
    o += P(tank, B, B, 5) + f'<clipPath id="k"><path d="{tank}"/></clipPath><g clip-path="url(#k)">' + P("".join(f"M{x} -40V232" for x in range(-88, 89, 11)), "none", W, 1.8) + "</g>"
    o += P("M-38-33C-38 34 38 34 38-33M-62-31C-62 20-84 40-94 62M62-31C62 20 84 40 94 62", "none", W, 11) + P("M-38-33C-38 34 38 34 38-33M-62-31C-62 20-84 40-94 62M62-31C62 20 84 40 94 62", "none", R, 6)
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
      + "".join(F.solid("briefs", x, Y(x) + 40, 108, None, W, B, R, 1.8, word=False) + peg(x - 46, Y(x) + 2) + peg(x + 46, Y(x) + 2) for x in (164, 320, 476)))

# ---------- 8  the rooster, for the cereal box ----------
def rooster():
    """Crowing to the right; the eye is about 0, 0."""
    o = P("M-58-34C-96-44-112-84-92-108C-84-92-74-86-62-86C-76-120-58-152-28-156C-34-136-28-118-16-108C-16-140 12-164 44-154C30-142 26-124 32-108C46-126 72-130 88-114C68-106 60-84 58-62z", R)
    o += P("M44-10L146-62C150-34 128-4 92 10L60 14z", W, B, 4) + P("M60 14L92 10C118 22 128 44 118 66C96 66 64 52 44 30z", W, B, 4) + P("M62 16C78 18 92 28 98 42C82 40 66 32 56 24z", R)
    o += P("M58-62C34-84-34-76-58-34C-84 16-96 86-150 150L-150 260H150C132 200 100 150 70 110C52 84 44 58 46 32C60 22 66 4 60-18C66-34 66-50 58-62z", B)
    hackle = ((-72, 40, -118, 136), (-50, 30, -84, 158), (-26, 34, -50, 176), (0, 42, -14, 186), (22, 56, 22, 182), (38, 84, 58, 184))
    for x, y, u, v in hackle:
        o += P(f"M{x} {y}C{x - 14} {y + 44} {u - 10} {v - 54} {u} {v}C{u + 20} {v - 46} {x + 22} {y + 52} {x} {y}z", B, W, 3) + P(f"M{x} {y + 22}C{x - 4} {y + 60} {u + 2} {v - 50} {u + 2} {v - 20}", "none", W, 2)
    o += P("M34 30C58 26 70 48 66 72C62 98 42 106 32 88C22 70 20 40 34 30z", R, W, 4)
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
