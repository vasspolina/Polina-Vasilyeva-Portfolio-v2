"""Alexander Wang bodywear: eight stickers as whole little labels, two inks on white.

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
def cow():
    o = both(P("M-50-34C-78-66-122-66-138-44C-124-14-84-2-54-10z", W, B) + P("M-66-31C-86-48-108-50-120-41C-108-26-86-18-66-20z", R)
             + P("M-44-62C-66-74-72-98-58-122C-54-100-38-90-20-84z", W, B))
    o += P("M0-88C38-88 62-70 61-38C60-8 46 18 46 46C46 78 26 92 0 92C-26 92-46 78-46 46C-46 18-60-8-61-38C-62-70-38-88 0-88z", W, B)
    o += P("M-4-88C-42-88-62-70-61-38C-60-14-52 4-48 24C-26 22-10 4-8-22C-7-44 0-62-4-88z", B)
    o += P("M-24-92C-18-76-10-66 2-58C2-68 6-72 10-64C14-70 20-72 20-62C30-70 32-82 26-92C12-100-10-100-24-92z", B, W, 2.5)
    o += P("M0 30C40 30 66 46 66 72C66 98 38 112 0 112C-38 112-66 98-66 72C-66 46-40 30 0 30z", R, W, 5)
    o += both(P("M-34 60C-28 52-16 54-14 64C-18 72-30 70-34 60z", W)) + P("M-34 88C-18 98 18 98 34 88", "none", W, 3.5)
    o += f'<ellipse cx="-30" cy="-20" rx="13" ry="16" fill="{W}"/>' + circ(-28, -17, 7.5, B) + circ(-25.5, -20.5, 2.4, W) + f'<path class="lid" fill="{B}" d="M-45-38h30v36h-30z"/>'
    o += P("M18-16C24-26 38-26 44-16M44-16L52-20M40-21L46-29", "none", B, 3.5)
    # the flower it is chewing
    o += P("M30 91C54 96 72 90 84 72", "none", B, 3.5) + P("M58 93C62 106 74 110 84 104C80 94 70 90 58 93z", B)
    return o + at(88, 62, "".join(at(0, 0, f'<circle cy="-12" r="8.5" fill="{W}" stroke="{B}" stroke-width="2.5"/>', i * 60) for i in range(6)) + circ(0, 0, 7.5, R, B, 2.5))
ringa = "".join(at(262 * math.sin(t), -262 * math.cos(t), letter_a(25, W), math.degrees(t)) for t in (2 * math.pi * i / 24 for i in range(24)))
label("fresh", -308, -308, 616, 616, "Round seal: packed with 100% Fresh! good taste, a cow chewing a flower inside a ring of small letters a",
      circ(0, 0, 305, W, B, 4) + circ(0, 0, 262, "none", B, 50) + circ(0, 0, 228, "none", B, 2.5) + circ(0, 0, 220, "none", B, 2.5) + f'<g class="turn">{ringa}</g>'
      + A.arc("packed with", 163, 58, R, False, .05) + A.arc("good taste", 199, 58, R, True, .05)
      + at(0, -54, sc(.8, cow())) + f'<path fill="{B}" stroke="{W}" stroke-width="3" paint-order="stroke" fill-rule="evenodd" transform="translate(0 92) scale(2.3) translate(-2.2 .3)" d="{A.FRESH}"/>')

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
label("valu", 0, 0, pw, ph, "Label like a comic cover: Val-u packed, 3 servings per package, a woman with a tall beehive in a blue ribbed tank",
      rect(0, 0, pw, ph, B) + rect(f, f, pw - 2 * f, ph - 2 * f, W) + f'<clipPath id="a"><path d="M{f} {f}H{pw - f}V{ph - f}H{f}z"/></clipPath><g clip-path="url(#a)">'
      + f'<ellipse cx="270" cy="176" rx="310" ry="152" fill="{R}"/>' + ct("VAL-U", 270, 118, 448, c=W)
      + at(196, 486, sc(.86, woman()))
      + "".join(ct(t, 362, 394 + i * 29, cap=14.6, c=R, a="s") for i, t in enumerate(("SERVINGS", "PER", "PACKAGE"))) + "</g>"
      + at(0, 0, f'<path fill="{B}" d="M344 232L500 212V270L344 290z"/>' + ct("PACKED", 422, 251, 128, c=W, rot=-7.3))
      + circ(426, 552, 66, W, R, 5) + circ(426, 552, 57, "none", R, 2.5) + ct("3", 426, 552, cap=70, c=R))

# ---------- 3  the wrapper with lightning ----------
def bolt(k=1): return f'<g transform="scale({k} 1)">' + P("M0 0L-60 22L-50 29L-98 47L-87 55L-140 82L-70 57L-80 50L-34 33L-44 26z", W, R, 4, ' style="stroke-linejoin:miter"') + "</g>"
w, h = 640, 340
bar = lambda: rect(-268, -17, 536, 34, R) + slog("Treat Your Body Right!", 26, 0, 262)
label("fiber", 0, 0, w, h, "Wrapper label: HI-FIBER micro ribbed cotton, 100%, Treat Your Body Right! on two red bars, lightning in the corners",
      rect(0, 0, w, h, B) + rect(20, 20, w - 40, h - 40, W) + at(320, 72, bar(), 180) + at(320, 268, bar())
      + at(606, 34, bolt()) + at(34, 34, bolt(-1)) + at(606, 306, f'<g transform="scale(1 -1)">{bolt()}</g>')
      + ct("HI-FIBER", 384, 172, 372) + ct("micro ribbed", 202, 118, cap=18, c=R, a="s") + ct("cotton", 202, 226, cap=18, c=R, a="s")
      + at(114, 172, f'<g class="step">{star(16, 66, 47, W, R, 4)}</g>' + ct("100%", 0, 0, 72)))

# ---------- 4  size M: the tabby carries its own M ----------
def cat():
    o = P("M-128 176C-150 120-150 60-140 12L-150-116C-148-128-138-130-130-122L-66-62C-24-76 24-76 66-62L130-122C138-130 148-128 150-116L140 12C150 60 150 120 128 176C60 204-60 204-128 176z", B)
    o += both(P("M-132-98L-126-26C-114-42-102-50-86-56z", R) + P("M-146 40C-126 36-112 40-100 50M-148 66C-128 60-114 62-102 70M-144 92C-126 86-116 86-106 90", "none", W, 5)
              + P("M-88 30C-76 6-36 6-22 40C-42 56-74 54-88 30z", W) + f'<ellipse cx="-54" cy="31" rx="8" ry="19" fill="{R}"/>'
              + f'<path class="lid" fill="{B}" stroke="{B}" stroke-width="3" d="M-88 30C-76 6-36 6-22 40C-42 56-74 54-88 30z"/>'
              + P("M-4 104C-8 124-40 126-48 108", "none", W, 4.5) + "".join(circ(x, y, 2.6, W) for x, y in ((-40, 92), (-52, 100), (-28, 98)))
              + P("M-66 98C-110 92-150 92-196 102M-66 106C-108 108-146 116-186 134M-64 114C-98 124-128 140-156 164", "none", W, 7) + P("M-66 98C-110 92-150 92-196 102M-66 106C-108 108-146 116-186 134M-64 114C-98 124-128 140-156 164", "none", R, 3))
    return o + P("M-15 78C-8 73 8 73 15 78C14 90 6 97 0 99C-6 97-14 90-15 78z", R) + P("M0 99V106", "none", W, 4.5) + ct("M", 0, -24, cap=58, c=W) + P("M-10 150C-6 158 6 158 10 150", "none", W, 4.5)
sizes = ("x-small", "small", "medium", "large", "x-large")
label("m", -308, -308, 616, 616, "Round size sticker: a blue tabby cat with the letter M on its forehead, the five sizes running round it",
      circ(0, 0, 300, W, R, 12) + circ(0, 0, 222, "none", B, 10) + f'<clipPath id="b"><circle r="217"/></clipPath><g clip-path="url(#b)">{at(0, 24, sc(1.16, cat()))}</g>'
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

COLS = (("fiber", "valu", "three"), ("fresh", "brief", "m"), ("day", "a"))
def html(r, ver):
    img = lambda n: f'<img class="is-{n}" src="{r}{OUT}{n}.svg?v={ver}" width="{S[n][2]}" height="{S[n][3]}" alt="{S[n][4]}" loading="lazy" decoding="async">'
    return '<div class="aw-stickers">' + "".join("<div>" + "".join(map(img, c)) + "</div>" for c in COLS) + "</div>"

if __name__ == "__main__":
    write(); print({n: os.path.getsize(os.path.join(A.HERE, OUT, n + ".svg")) for n in S})
