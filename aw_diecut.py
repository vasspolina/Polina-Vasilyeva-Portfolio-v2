"""Alexander Wang bodywear: two die-cut stickers in blue and white, on blue. Each has a ring its animal is too big for, and one thick white edge cut round the whole.

    python3 aw_diecut.py        # writes assets/alexander-wang/stickers/cut-*.svg (needs the desktop fonts)
    import aw_diecut; aw_diecut.html("../", VER)
"""
import os, re
import aw_stickers as s
B, W, P, at, both, ct, circ = s.B, s.W, s.P, s.at, s.both, s.ct, s.circ
BOX = (-490, -372, 980, 760)
EDGE = 46
rings = circ(0, 0, 268, W) + circ(0, 0, 262, "none", B, 11) + circ(0, 0, 241, "none", B, 11)
def cut(shapes):
    """The white under everything: every outline of the drawing, and the ring, grown by the same amount."""
    return circ(0, 0, 268, W, W, EDGE) + "".join(P(d, W, W, EDGE) for d in shapes)
clear = lambda shapes, t=22: "".join(P(d, W, W, t) for d in shapes)      # the white that breaks the rings

# ---------- the cow: ears, horns and muzzle outside the ring ----------
EAR = "M176-170H318C378-170 424-148 446-112C420-62 358-42 292-42H176A64 64 0 0 1 176-170z"
HORN = "M44-196C96-204 134-238 128-330C186-262 168-172 92-150L44-150z"
HEAD = "M-98-196H98L86-30H-86z"
MUZZLE = "M-176 86H176C222 86 240 122 232 164C220 250 166 326 92 326H-92C-166 326-220 250-232 164C-240 122-222 86-176 86z"
def cow():
    pair = lambda d, *a: both(P(d, *a))
    o = both(cut((EAR, HORN))) + cut((HEAD, MUZZLE)) + rings + both(clear((EAR, HORN))) + clear((HEAD, MUZZLE))
    o += pair(HORN, B) + P(HEAD, B) + pair(EAR, B) + pair("M196-136H312C352-136 384-126 404-108C380-84 340-74 292-74H196A31 31 0 0 1 196-136z", W)
    o += P("M-20-196H20L0-96z", W)
    o += both(P("M20-104H80A30 30 0 0 1 20-104z", W) + P("M36-104H62A13 13 0 0 1 36-104z", B))
    o += P(MUZZLE, B) + ct("100%", 0, 29, cap=70) + ct("COTTON", 0, 142, 348, c=W)
    return o + both(f'<ellipse cx="74" cy="226" rx="27" ry="17" fill="{W}" transform="rotate(14 74 226)"/>') + P("M-70 278C-40 296 40 296 70 278", "none", W, 9)

# ---------- the swan: seen from the back, its body a pair of briefs ----------
FEATHER = [f"M{104 + d} {y}H{x}L{x - 32} {y + 38}H{104 + d}A19 19 0 0 1 {104 + d} {y}z" for y, x, d in ((-196, 462, 0), (-150, 408, 0), (-104, 354, 0))]
BODY = "M-172 42H172V138C172 206 104 250 46 292H-46C-104 250-172 206-172 138z"
LEG = "C112 154 62 210 46 282"
BRIEF = "M-178 96H178L172 138" + LEG + "H-46C-62 210-112 154-172 138z"
NECK = "M-34-66L-26-236C-26-262-52-272-66-252L-84-226C-112-226-132-242-130-272C-126-322-84-346-42-344C10-342 30-306 28-262L34-66z"
BEAK = "M-122-296L-196-262C-198-246-180-238-164-240L-112-246z"
TAIL = ["M-17 256H17L26 352H-26z", "M28 250L58 236L106 322L56 346z"]
def swan():
    o = both(cut(FEATHER + TAIL[1:])) + cut((NECK, BEAK, TAIL[0], BODY)) + rings + both(clear(FEATHER + TAIL[1:])) + clear((NECK, BEAK, TAIL[0], BODY))
    o += P("M-208-150H208V60H-208z", W) + both("".join(P(d, B) for d in FEATHER)) + P(BEAK, B) + P(NECK, B, W, 7) + circ(-82, -296, 8, W)
    o += P(TAIL[0], B) + both(P(TAIL[1], B)) + ct("CLASSIC", 0, -19, 362) + P(BODY, B)
    # the briefs, from the back: waistband, high legs, a bound edge
    o += P("M-178 38H178V98H-178z", W) + P("M-178 43H178", "none", B, 7, ' style="stroke-linecap:butt"') + P("M-178 55H178", "none", B, 7, ' style="stroke-linecap:butt"') + s.A.wordmark(0, 84, 214, B)
    return o + P(BRIEF, W, B, 7) + P("M-178 96V43M178 96V43", "none", B, 7) + both(P("M170 126C100 144 46 204 31 280", "none", B, 3.5)) + ct("BRIEFS", 0, 131, 196)

S = {"cow": ("Die-cut sticker: a blue cow whose ears, horns and muzzle stick out of a round badge, 100% cotton", cow()),
     "swan": ("Die-cut sticker: a blue swan seen from the back, wings out past a round badge, its body in a pair of white briefs, classic briefs", swan())}
def write():
    for n, (_, b) in S.items():
        b = re.sub(r"\d+\.\d\d+", lambda m: f"{float(m.group()):.{1 if float(m.group()) > 20 else 3}f}", b)
        open(os.path.join(s.A.HERE, s.OUT, f"cut-{n}.svg"), "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{" ".join(map(str, BOX))}" width="{BOX[2]}" height="{BOX[3]}">{b}</svg>')
def html(r, ver):
    return '<div class="aw-cut">' + "".join(f'<img src="{r}{s.OUT}cut-{n}.svg?v={ver}" width="{BOX[2]}" height="{BOX[3]}" alt="{a}" loading="lazy" decoding="async">' for n, (a, _) in S.items()) + "</div>"

if __name__ == "__main__": write()
