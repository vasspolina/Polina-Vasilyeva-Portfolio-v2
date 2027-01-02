"""Pratt Young Alumni: the name in letters as tall as a third of the screen that falls, piles up with the things from the stickers and can be thrown;
and the three words of the name in stepped sizes. After the way Grilli Type shows GT Eesti, with Pratt's own letters, bars, colours and animals.

    html() is called by young_alumni_guide.html(); js/young-alumni-tumble.js moves it. Without the script it is the name, standing.

Everything is in the letters' own units, capitals 700 high. Each piece is a drawing and the convex parts it is solid in.
"""
import json, math
import young_alumni_stickers as s
from young_alumni_axo import COL
Y, O, B, N, W, K = (COL[k] for k in ("yel", "org", "blu", "nav", "wht", "blk"))
BOLD = 46                                     # the weight of the stickers' letters
f = s.f

# ---------- what each letter is solid in; b is how far its outline stands out ----------
box = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
flip = lambda P, m: [(2*m-x, y) for x, y in P]
def oval(cx, cy, rx, ry, n=24, a0=0, a1=360): return [(cx+rx*math.cos(math.radians(a0+(a1-a0)*i/n)), cy+ry*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+(a1-a0 != 360))]
def solid(ch):
    if ch == "I": return [box(-37, -23, 123, 723)]
    if ch == "L": return [box(-23, -23, 138, 723), box(-23, 569, 441, 723)]
    if ch == "O": return [oval(321.5, 350, 345, 381)]
    if ch == "G": return [oval(290, 350, 327, 380)+[(612, 722), (614, 330)]]
    if ch == "U": return [box(-37, -23, 123, 470), box(354, -23, 514, 470)]+[oval(238.5, 457, 275, 273, 4, a, a+45)+oval(238.5, 457, 116, 119, 1, a, a+45) for a in (0, 45, 90, 135)]
    if ch == "N": return [box(-37, -23, 123, 723), box(371, -23, 531, 723), [(-37, -23), (121, -23), (531, 723), (372, 723)]]
    if ch == "M": d = [(-37, -23), (130, -23), (340, 661), (234, 661)]; return [box(-37, -23, 123, 723), box(451, -23, 611, 723), d, flip(d, 287)]
    if ch == "A": d = [(-33, 723), (134, 723), (367, -23), (227, -23)]; return [d, flip(d, 297), box(150, 395, 444, 550)]
    if ch == "Y": d = [(-60, -23), (117, -23), (322, 390), (162, 404)]; return [box(162, 380, 322, 723), d, flip(d, 242.4)]

# ---------- the other pieces: the pattern's bars, and parts of the stickers ----------
def bar(w, col): h = 58; return s.box(-w/2, -h, w, 2*h, col), [box(-w/2, -h, w/2, h)]
def ball(r, col):
    k = r/38; return s.clip(f"M{-r} 0a{r} {r} 0 1 0 {2*r} 0a{r} {r} 0 1 0 {-2*r} 0z", s.c(0, 0, r, col)+s.g(s.p("M-46 -13C-15 2 15 2 46 -17M-46 15C-15 30 15 30 46 11", "none", W, 8), 0, 0, k)), [oval(0, 0, r, r)]
def sun(r, col): return s.p(f"M{-r} 0A{r} {r} 0 0 1 {r} 0Z", col), [oval(0, 0, r, r, 14, 180, 360)]
def hat():
    P = [(-190, 250), (190, 250), (0, -250)]; d = "M"+"L".join(f"{x} {y}" for x, y in P)+"Z"
    return s.clip(d, s.p(d, Y)+s.p("M-260 130L120 -250M-260 330L260 -190M-60 330L260 10", "none", O, 52)), [P]
def pencil():
    k = 3.6; return s.g(s.pencil(210, Y, K, W, O), 0, 0, k), [[(-105*k, -50), (71*k, -50), (105*k, 0), (71*k, 50), (-105*k, 50)]]
def burst(): return s.burst(0, 0, 215, 160, 14, O)+s.g(s.word("29", 0, 75, 150, W, BOLD, .5)), [oval(0, 0, 196, 196)]
def disc(r, ground, art, x, y, q):
    """A character's head in a disc; x, y: the middle of the head in its own drawing, q: what fits the disc."""
    k = r/q; return s.clip(f"M{-r} 0a{r} {r} 0 1 0 {2*r} 0a{r} {r} 0 1 0 {-2*r} 0z", s.c(0, 0, r, ground)+s.g(art, -x*k, -y*k, k)), [oval(0, 0, r, r)]
def dome(r, ground, art, x, y, q):
    k = r/q; return s.clip(f"M{-r} 0A{r} {r} 0 0 1 {r} 0Z", s.p(f"M{-r} 0A{r} {r} 0 0 1 {r} 0Z", ground)+s.g(art, -x*k, -y*k, k)), [oval(0, 0, r, r, 14, 180, 360)]
def things():
    return [disc(330, W, s.cat(), 0, -38, 142), bar(820, O), ball(140, O), bar(560, W), sun(330, O), bar(400, Y), disc(270, Y, s.pigeon(), -32, -72, 86), bar(760, B), hat(),
            dome(420, B, s.lion(), 14, 46, 205), bar(300, W), pencil(), burst(), bar(640, Y), ball(115, B), bar(480, O), sun(240, Y), bar(260, B)]

def html(r, ver):
    LEAD = 850; P = []; art = ""; back = ""; cols = {"YOUNG": (Y, O, B, W, O), "ALUMNI": (B, W, O, Y, B, O)}; wide = 0
    for l, w in enumerate(("YOUNG", "ALUMNI")):
        X, full = s.adv(w, 700, BOLD, 0); wide = max(wide, full)
        for ch, x, col in zip(w, X, cols[w]):
            art += f'<g class="yt" transform="translate({f(x)} {l*LEAD})">{s.glyph(ch, 0, 700, 700, col, BOLD)}</g>'; P.append({"p": solid(ch), "h": [round(x, 1), l*LEAD]})
    for a, p in things(): back += f'<g class="yt" visibility="hidden">{a}</g>'; P.append({"p": p})
    for q in P: q["p"] = [[[round(a), round(b)] for a, b in p] for p in q["p"]]
    data = json.dumps({"w": round(wide), "l": LEAD, "b": P}, separators=(",", ":"))
    fall = (f'<div class="ip yt-pile" data-tone="#111111" data-ink="#FFFFFF" style="--b:#111111;--f:#FFFFFF"><svg viewBox="-60 -60 {wide+120:.0f} {LEAD+820}" role="img" aria-label="Young Alumni in large letters that fall and pile up with coloured bars, balls, a party hat, a pencil, the cat, the pigeon and the sea lion of the stickers">{art}{back}</svg>'
            f'<script type="application/json" class="yt-data">{data}</script></div>')
    return fall, f'<script src="{r}js/young-alumni-tumble.js?v={ver}" defer></script>'

def steps():
    """PRATT YOUNG ALUMNI, each word five times, each time larger; the gaps grow with the letters."""
    o = ""; H = (46, 66, 92, 122, 156)
    for w, col in (("PRATT", N), ("YOUNG", O), ("ALUMNI", B)):
        y = 0; a = ""; top = max(s.adv(w, H[-1]*1.0, BOLD, 0)[1] for w in ("PRATT", "YOUNG", "ALUMNI"))
        for h in H: y += h; a += s.word(w, h*.06, y+4, h, col, BOLD); y += h*.2
        o += f'<svg viewBox="0 0 {top+14:.0f} {y-h*.2+12:.0f}" role="img" aria-label="{w.capitalize()}">{a}</svg>'
    return f'<div class="ip yt-steps" data-tone="#FFFFFF" data-ink="#111111" style="--b:#FFFFFF;--f:#111111">{o}</div>'
