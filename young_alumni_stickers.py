"""Pratt Young Alumni: six stickers drawn like old labels, and the T-shirt, tote bag and scarf that carry them.

    python3 young_alumni_stickers.py        # writes assets/pratt/ya-sticker-*.svg, ya-tee.svg, ya-bag.svg, ya-scarf.svg

Flat shapes in the six Young Alumni colours, two or three to a label, one weight of line. Every word is from the programme itself: its name, its
line, its chapters and dates. Letters are the identity's own (identity_shapes.json), made bolder by their outline; small type is Apercu.
The five characters are drawn round 0, 0, about 300 high, so the same drawing serves the sticker and the scarf.
"""
import math, random
import young_alumni_print as y
import young_alumni_axo as ax
from young_alumni_axo import COL, flat, note
G = y.ABC
Y, O, B, N, W, K = (COL[k] for k in ("yel", "org", "blu", "nav", "wht", "blk"))
f = y.f_

# ---------- shapes ----------
def p(d, fill="none", line=None, w=5, more=""):
    return f'<path fill="{fill}"'+(f' stroke="{line}" stroke-width="{w}"' if line else "")+f'{more} d="{d}"/>'
def c(x, y_, r, fill="none", line=None, w=5, ry=None):
    return f'<ellipse cx="{f(x)}" cy="{f(y_)}" rx="{f(r)}" ry="{f(ry or r)}" fill="{fill}"'+(f' stroke="{line}" stroke-width="{w}"' if line else "")+"/>"
def box(x, y_, w, h, fill, line=None, lw=5): return p(f"M{f(x)} {f(y_)}h{f(w)}v{f(h)}h{f(-w)}z", fill, line, lw)
def g(s, x=0, y_=0, k=1, r=0, sx=None): return f'<g transform="translate({f(x)} {f(y_)}) rotate({f(r)}) scale({k if sx is None else sx} {k})">{s}</g>'
mirror = lambda s: s+f'<g transform="scale(-1 1)">{s}</g>'
n_ = [0]
def clip(d, s): n_[0] += 1; i = f"st{n_[0]}"; return f'<clipPath id="{i}"><path d="{d}"/></clipPath><g clip-path="url(#{i})">{s}</g>'
def burst(x, y_, r, q, n, fill, line=None, w=5, t=0):
    P = [(x+math.cos(t+math.pi*i/n)*(r if i % 2 == 0 else q), y_+math.sin(t+math.pi*i/n)*(r if i % 2 == 0 else q)) for i in range(2*n)]
    return p("M"+"L".join(f"{f(a)} {f(b)}" for a, b in P)+"Z", fill, line, w)
def bars(P, w=7): return "".join(f'<path stroke="{k}" stroke-width="{w}" d="M{f(a)} {f(b)}L{f(d)} {f(e)}"/>' for k, a, b, d, e in P)

# ---------- letters ----------
def adv(s, h, bold, track):
    X = [0]
    for a, b in zip(s, s[1:]):
        if " " in (a, b): X.append(X[-1]+(G[a][0]+bold if a != " " else 215+bold*.5)); continue
        X.append(X[-1]+G[a][0]+y.white(G, a, b)+(G[a][2]+G[b][2])/2+bold+12+track)
    return [v*h/700 for v in X], (X[-1]+G[s[-1]][0])*h/700
def glyph(ch, x, base, h, fill, bold, r=0):
    """x, base: the left foot of the letter; turned round the middle of its foot."""
    w, d, e = G[ch][:3]; k = h/700
    return f'<path transform="translate({f(x+w*k/2)} {f(base)}) rotate({f(r)}) scale({k:.5f}) translate({f(-w/2)} -700)" fill="{fill}" stroke="{fill}" stroke-width="{f(e+bold)}" fill-rule="evenodd" d="{d}"/>'
def word(s, x, base, h, fill, bold=46, align=0, track=0, fit=None, cols=None):
    """Capitals h high standing on base; fit: the height follows from this width."""
    if fit: h = h*fit/adv(s, h, bold, track)[1]
    X, w = adv(s, h, bold, track); x -= w*align
    return "".join(glyph(ch, x+a, base, h, cols[i % len(cols)] if cols else fill, bold) for i, (ch, a) in enumerate(zip(s, X)) if ch != " ")
def high(s, h, fit, bold=46, track=0): return h*fit/adv(s, h, bold, track)[1]
def arc(s, r, h, fill, bold=46, track=0, under=False, mid=0):
    """Round 0, 0: over the top, or under it and still upright. r: where the letters stand."""
    X, w = adv(s, h, bold, track); R = r+h*.42 if not under else r-h*.42; o = ""
    for ch, a in zip(s, X):
        if ch == " ": continue
        v = (a+G[ch][0]*h/1400-w/2)/R; gw = G[ch][0]*h/700
        o += f'<g transform="rotate({f(math.degrees(v if not under else -v)+mid)})">{glyph(ch, -gw/2, -r if not under else r, h, fill, bold)}</g>'
    return o
small = lambda s, x, base, size, k, **q: y.text(x, base, s, size, k, track=q.pop("track", 4), **q)

# ---------- five characters ----------
def board(k=N, tassel=Y, edge=W):
    """The mortarboard, its middle on 0, 0."""
    return (p("M-50 8V42C-26 58 26 58 50 42V8Z", k)+p("M0 -36L104 0L0 36L-104 0Z", k, edge, 5)
            +p("M0 0C40 2 72 8 84 18V58", "none", tassel, 6)+p("M84 52L94 94H74Z", tassel)+c(0, 0, 7, tassel, None, 0, 4))
def pencil(l=190, body=Y, line=K, tip=W, end=O):
    """Lying, its middle on 0, 0."""
    a = l/2
    return (p(f"M{-a+22} -12H{a-34}L{a} 0L{a-34} 12H{-a+22}Z", body, line, 4)+p(f"M{a-34} -12L{a} 0L{a-34} 12L{a-40} 6L{a-34} 0L{a-40} -6Z", tip, line, 4)
            +p(f"M{a-13} -4.6L{a} 0L{a-13} 4.6Z", line, line, 3)+p(f"M{-a+22} -4H{a-38}M{-a+22} 4H{a-38}", "none", line, 2.4)
            +p(f"M{-a+22} -12H{-a+6}C{-a-4} -12 {-a-4} 12 {-a+6} 12H{-a+22}Z", end, line, 4)+p(f"M{-a+22} -12V12M{-a+30} -12V12", "none", line, 4))
def cat(k=K, edge=W, hat=N, line=None):
    """Campus cat, sitting, a pencil in its teeth."""
    line = line or k; halo = f' stroke-linejoin="round"'
    tail = "M52 124C112 138 134 92 118 50C108 22 74 26 80 52C84 66 100 62 98 52"
    s = p(tail, "none", k, 23, ' stroke-linecap="round"')
    s += p("M-46 22C-76 62 -86 108 -84 142C-84 150 -78 154 -70 154H70C78 154 84 150 84 142C86 108 76 62 46 22Z", k)
    s += p("M-26 84C-30 108 -30 128 -27 153M26 84C30 108 30 128 27 153M0 104V153", "none", edge, 4, ' stroke-linecap="round"')
    s += p("M-58 154C-58 142 -52 136 -44 136M58 154C58 142 52 136 44 136", "none", edge, 4, ' stroke-linecap="round"')
    s += p("M-18 60L0 72L18 60", "none", edge, 4, ' stroke-linecap="round"')
    s += p("M-56 -62C-72 -74 -92 -84 -104 -84C-104 -62 -98 -40 -86 -24C-92 20 -48 46 0 46C48 46 92 20 86 -24C98 -40 104 -62 104 -84C92 -84 72 -74 56 -62C22 -76 -22 -76 -56 -62Z", k, edge, 5, halo)
    s += p("M-92 -72C-90 -58 -87 -48 -81 -38L-66 -56C-74 -63 -83 -69 -92 -72ZM92 -72C90 -58 87 -48 81 -38L66 -56C74 -63 83 -69 92 -72Z", O)
    eye = c(40, -14, 24, Y)+c(40, -14, 8, k, None, 0, 19)+c(45, -22, 4.6, W); s += eye+c(-40, -14, 24, Y)+c(-40, -14, 8, k, None, 0, 19)+c(-35, -22, 4.6, W)
    s += p("M-10 6H10L0 17Z", O, O, 4, halo)+g(pencil(196, Y, k if k != K else K), 0, 29, 1, -5)
    s += p("M-12 20C-12 31 -2 31 0 21C2 31 12 31 12 20L8 42H-8Z", k)+p("M0 17V23M0 23C-3 33 -19 33 -23 24M0 23C3 33 19 33 23 24", "none", edge, 4, ' stroke-linecap="round"')
    s += p("M-64 8L-128 -2M-64 17L-126 22M64 8L128 -2M64 17L126 22", "none", line, 3.4, ' stroke-linecap="round"')
    s += p("M-64 8L-82 5.2M-64 17L-80 18.3M64 8L82 5.2M64 17L80 18.3", "none", edge, 3.4, ' stroke-linecap="round"')
    return s+g(board(hat, O if hat != O else Y, edge), 0, -90, .98, -6)
def pigeon(body=B, dark=N, edge=W, foot=O):
    """New York pigeon in profile, looking left."""
    s = p("M34 92L30 142M30 142L2 150M30 142L24 154M30 142L54 150M66 84L66 138M66 138L40 148M66 138L62 152M66 138L92 146", "none", foot, 9, ' stroke-linecap="round"')
    s += p("M96 20L196 66L190 82L160 80L154 94L84 78Z", dark)
    s += p("M-58 -66C-54 -36 -72 -12 -74 20C-76 68 -26 100 32 98C90 96 128 66 148 48C118 30 92 -20 52 -36C34 -44 28 -62 26 -86C22 -126 -46 -130 -58 -84Z", body)
    s += clip("M-58 -66C-54 -36 -72 -12 -74 20C-76 68 -26 100 32 98C90 96 128 66 148 48C118 30 92 -20 52 -36C34 -44 28 -62 26 -86C22 -126 -46 -130 -58 -84Z",
              p("M-80 -40C-40 -20 0 -20 44 -48V-32C0 -4 -44 -4 -84 -22Z", dark)+p("M-90 -8C-44 12 4 12 56 -18V-8C6 24 -44 26 -94 8Z", edge))
    s += p("M10 4C44 -22 86 -2 108 26C124 44 146 56 172 60C134 86 62 92 26 64C4 48 -6 20 10 4Z", dark, edge, 5)
    s += p("M40 74C56 62 62 46 60 26M76 79C90 66 94 52 90 34", "none", edge, 9)
    s += p("M-56 -82L-98 -70C-100 -62 -92 -58 -84 -58L-54 -62Z", foot)+p("M-96 -68L-60 -70", "none", dark, 4)+c(-58, -84, 11, edge, None, 0, 8)
    s += c(-22, -86, 17, foot)+c(-22, -86, 10.5, dark)+c(-25.5, -90, 3.6, W)
    return s
def glass(liq=B, line=W):
    return p("M-27 -60H27L0 -26Z", liq)+p("M-34 -68H34L0 -25V8M-20 8H20", "none", line, 5.5, ' stroke-linecap="round" stroke-linejoin="round"')+c(13, -74, 9, Y)
def lobster(body=O, line=K, lit=Y, glassline=W, liq=B):
    """Boston lobster from above, a glass in each claw."""
    leg = "".join(p(f"M30 {a}C58 {a-8} 74 {a+2} {86+i*3} {a+24-i*2}", "none", body, 8.5, ' stroke-linecap="round"') for i, a in enumerate((6, 28, 50)))
    arm = p("M30 -22C62 -18 86 -34 84 -66", "none", body, 17, ' stroke-linecap="round"')+p("M69 -46L93 -40M58 -34L68 -14", "none", line, 4)
    claw = p("M84 -62C58 -74 52 -112 72 -144C78 -154 88 -154 90 -142C92 -130 92 -122 98 -114C104 -126 110 -136 120 -138C130 -138 134 -124 130 -106C124 -80 108 -62 84 -62Z", body)+p("M72 -106C72 -118 75 -126 80 -134", "none", lit, 5, ' stroke-linecap="round"')+c(90, -82, 4.5, lit)+c(106, -90, 4.5, lit)+c(80, -95, 3.4, lit)
    feel = p("M10 -62C18 -110 30 -138 20 -172", "none", body, 4.5, ' stroke-linecap="round"')
    fan = p("M10 126C34 122 60 138 64 164C44 172 20 164 8 144Z", body, line, 4)
    s = mirror(leg+feel+arm+claw+fan)+p("M-15 126H15L20 168C8 176 -8 176 -20 168Z", body, line, 4)
    for i, (a, w) in enumerate(((62, 33), (78, 31), (94, 28), (110, 24))): s += p(f"M{-w} {a}C{-w-5} {a+10} {-w} {a+20} {-w+5} {a+21}H{w-5}C{w} {a+20} {w+5} {a+10} {w} {a}Z", body, line, 4)
    s += p("M0 -76C24 -72 40 -34 40 6C40 40 28 66 0 66C-28 66 -40 40 -40 6C-40 -34 -24 -72 0 -76Z", body, line, 4)
    s += p("M0 20V64M-38 14C-18 28 18 28 38 14", "none", line, 4)+mirror(c(17, -50, 10, W, line, 4)+c(17, -51, 4, line))+p("M-13 -22C-8 -12 8 -12 13 -22", "none", line, 4.5, ' stroke-linecap="round"')
    s += mirror(c(22, -26, 4.5, lit))
    return mirror(g(glass(liq, glassline), 97, -134, .95, 8))+s
def lion(body=K, lit=W, ball=O, hat=Y):
    """San Francisco sea lion in a party hat, a ball on its nose."""
    d = "M-128 150C-120 128 -92 118 -70 112C-50 104 -40 84 -40 52C-40 22 -50 -4 -44 -36C-40 -60 -20 -76 6 -80C30 -84 52 -96 70 -112C78 -119 90 -113 88 -101C84 -72 66 -48 50 -32C76 4 104 66 104 118C104 134 100 144 92 150Z"
    s = p("M84 108C112 112 142 128 152 150H84Z", body)+p("M-96 132C-128 122 -148 126 -162 112C-160 134 -150 146 -132 150H-80Z", body)+p(d, body)
    s += p("M22 62C34 92 30 124 4 150H60C72 128 66 92 52 66Z", body, lit, 5)+p("M24 150C34 138 40 126 43 112", "none", lit, 4, ' stroke-linecap="round"')
    s += p("M-8 -26C0 -12 22 -18 44 -38", "none", lit, 4.5, ' stroke-linecap="round"')
    s += c(14, -58, 11, lit)+c(16.5, -60, 6, body)+p("M52 -70L14 -30M58 -66L32 -22M62 -62L48 -18", "none", lit, 3, ' stroke-linecap="round"')
    cone = "M-50 -44L-60 -142L10 -82Z"; s += clip(cone, p(cone, hat)+p("M-80 -80L-10 -140M-70 -56L10 -124", "none", ball, 11))+p(cone, "none", body, 5, ' stroke-linejoin="round"')+burst(-61, -143, 17, 9, 8, ball)
    s += c(94, -152, 38, ball)+clip("M56 -152a38 38 0 1 0 76 0a38 38 0 1 0 -76 0z", p("M50 -166C80 -150 110 -150 140 -170M50 -138C80 -122 110 -122 140 -142", "none", lit, 8))
    return s
def rocket(body=O, line=N, lit=W, fire=Y, fin=B):
    """A pencil that flies: upright, its point up."""
    s = p("M-30 112C-40 136 -26 150 -30 176C-14 166 -10 158 0 190C10 158 14 166 30 176C26 150 40 136 30 112Z", fire, line, 5, ' stroke-linejoin="round"')+p("M-14 112C-18 130 -8 136 0 156C8 136 18 130 14 112Z", body)
    s += p("M-38 20C-72 40 -84 74 -80 118L-38 94ZM38 20C72 40 84 74 80 118L38 94Z", fin, line, 5, ' stroke-linejoin="round"')
    s += p("M-38 -84H38V74H-38Z", body)+p("M-38 -84C-31 -98 -20 -98 -13 -84C-7 -98 7 -98 13 -84C20 -98 31 -98 38 -84L0 -182Z", lit)+p("M-12.6 -149.500L0 -182L12.600 -149.500C5 -142 -5 -142 -12.600 -149.500Z", line)
    s += p("M-38 -84C-31 -98 -20 -98 -13 -84C-7 -98 7 -98 13 -84C20 -98 31 -98 38 -84M-38 74V-84L0 -182L38 -84V74", "none", line, 5, ' stroke-linejoin="round"')+p("M-13 -84V74M13 -84V74", "none", line, 4)
    s += p("M-38 74H38V98H-38Z", lit, line, 5)+p("M-38 86H38", "none", line, 4)+p("M-34 98H34V106C34 116 26 118 20 118H-20C-26 118 -34 116 -34 106Z", fin, line, 5)
    s += c(0, -22, 31, lit, line, 5)+c(-10, -28, 4.500, line, None, 0, 7)+c(10, -28, 4.5, line, None, 0, 7)+p("M-15 -13C-9 1 9 1 15 -13Z", line)
    return s

# ---------- six stickers: each (width, height, outline, drawing) ----------
def roundel():
    """Campus cat in a ring of the pattern's bars."""
    R = 300; ring = ""; cols = (Y, W, O, B); r = random.Random(5)
    for i in range(36):
        a = math.radians(i*10); t = a+math.radians((20, 75, -40, 100, -10, 48)[i % 6]); m = (11, 7, 12, 9)[i % 4]; x, z = 262*math.cos(a), 262*math.sin(a)
        ring += f'<path stroke="{cols[i % 4]}" stroke-width="7" d="M{f(x-m*math.cos(t))} {f(z-m*math.sin(t))}L{f(x+m*math.cos(t))} {f(z+m*math.sin(t))}"/>'
    s = c(0, 0, R, W)+c(0, 0, 297, "none", N, 5)+c(0, 0, 262, "none", N, 46)+ring+c(0, 0, 231, "none", N, 3)+c(0, 0, 225, "none", N, 3)
    s += arc("YOUNG ALUMNI", 171, 41, O, 50, 6)+arc("PRATT INSTITUTE", 212, 27, O, 40, 24, True)+g(cat(), -4, -4, .98)
    return 600, 600, "M0 300a300 300 0 1 0 600 0a300 300 0 1 0 -600 0z", g(s, 300, 300)
def launch():
    """The next big thing is here."""
    w = 440; out = "M50 0H390V104H440V640H0V104H50Z"
    s = box(0, 104, w, 536, Y)+box(50, 0, 340, 104, N)+word("THE NEXT", 220, 80, 50, W, 60, .5, fit=284)
    s += c(220, 290, 174, W)+"".join(box(0, 470+i*10, w, 5, N) for i in range(5))+box(0, 520, w, 120, N)
    s += "".join(burst(a, b, r, r*.34, 4, k) for a, b, r, k in ((104, 236, 20, O), (330, 222, 15, B), (88, 316, 13, B), (344, 356, 20, O)))
    s += box(112, 465, 216, 55, Y)+g(rocket(), 222, 296, .98, 14)
    s += word("BIG THING", 220, 586, 50, Y, 60, .5, fit=376)+small("is here.", 220, 621, 30, "wht", align=.5)
    return w, 640, out, s
def newyork():
    w, h = 720, 330; out = f"M0 30H96V0H624V30H720V300H624V330H96V300H0Z"
    s = box(0, 30, 48, 270, N)+box(672, 30, 48, 270, N)+box(48, 30, 48, 270, O)+box(624, 30, 48, 270, O)+box(96, 0, 528, 330, O)+box(96, 30, 528, 270, W)+box(96, 124, 528, 84, N)
    up = lambda t, x, k, r: g(word(t, 0, 0, 20, k, 44, .5, 40), x, 165, 1, r)
    s += up("MEETUP SERIES", 62, W, 90)+up("MEETUP SERIES", 658, W, -90)+up("YOUNG ALUMNI", 14, Y, 90)+up("YOUNG ALUMNI", 706, Y, -90)
    s += word("NEW YORK", 118, 101, 52, N, 54, fit=236)+word("CITY", 118, 189, 46, W, 54)+small("October 24", 117, 242, 30, "nav")+small("One World Observatory", 117, 277, 25, "nav")
    s += g(pigeon(), 448, 158, .9)
    return w, h, out, s
def boston():
    w, h = 440, 640; out = "M0 0H440V640H0Z"
    s = box(0, 0, w, h, Y)+box(16, 16, w-32, h-32, K)+box(28, 28, w-56, h-56, "none", Y, 4)
    s += word("BOSTON", 220, 106, 62, Y, 62, .5, fit=328)+g(lobster(), 220, 340, 1.05)
    s += box(16, 548, w-32, 76, O)+word("NETWORK MIXER", 220, 599, 30, K, 56, .5, 8, fit=352)
    return w, h, out, s
def bay():
    """An arch: bridge, sun and sea lion."""
    w, h = 480, 640; A_ = "M0 640V240C0 107 107 0 240 0C373 0 480 107 480 240V640Z"; I_ = "M18 500V240C18 117 117 18 240 18C363 18 462 117 462 240V500Z"
    cable = lambda a, b, d: p(f"M{a} 236Q{(a+b)/2} {d} {b} 236", "none", O, 7)
    def tower(x): return box(x-17, 190, 9, 250, O)+box(x+8, 190, 9, 250, O)+"".join(box(x-17, q, 34, 9, O) for q in (196, 236, 282, 334))
    hang = lambda a, b, d: "".join(f'<path stroke="{O}" stroke-width="3" d="M{f(a+(b-a)*t)} {f((1-t)**2*236+2*t*(1-t)*d+t*t*236)}V392"/>' for t in [i/12 for i in range(1, 12)])
    sea = "".join(p("M0 %d"%q+"q15 -13 30 0t30 0"*8, "none", W, 5) for q in (432, 460))
    art = box(0, 0, w, 520, B)+c(240, 236, 128, Y)+hang(100, 380, 500)+cable(100, 380, 500)+cable(-180, 100, 500)+hang(-180, 100, 500)+cable(380, 660, 500)+hang(380, 660, 500)+tower(100)+tower(380)+box(0, 388, w, 12, O)+box(0, 414, w, 120, N)+sea
    s = p(A_, N)+clip(I_, art+g(lion(), 246, 334, 1.12))
    s += word("BAY AREA", 240, 578, 40, W, 56, .5, fit=404)+word("NETWORK", 39, 619, 22, Y, 50, 0, 8)+small("Holiday Party", 443, 619, 28, "wht", align=1)
    return w, h, A_, s
def wrapper():
    """Alumni Day, set like the wrapper of a sweet."""
    w, h = 720, 330; out = f"M0 0H{w}V{h}H0Z"
    s = box(0, 0, w, h, B)+box(20, 20, w-40, h-40, W)+box(48, 54, w-96, 38, K)+box(48, h-92, w-96, 38, K)
    z = "M-70 -40L34 0L22 17L96 50L-16 22L-2 5Z"
    for a, b, q, v in ((106, 72, 1, 1), (w-106, 72, -1, 1), (106, h-72, 1, -1), (w-106, h-72, -1, -1)): s += f'<g transform="translate({a} {b}) scale({q} {v})">{p(z, Y, K, 5)}</g>'
    line = "PRATT YOUNG ALUMNI"; s += word(line, 360, h-63, 20, W, 50, .5, 30)+g(word(line, 0, 10, 20, W, 50, .5, 30), 360, 73, 1, 180)
    s += word("ALUMNI DAY", 406, 183, 60, O, 70, .5, fit=384)+small("September 2018", 406, 218, 26, "blk", align=.5)
    s += g(burst(0, 0, 76, 50, 14, K)+burst(0, 0, 65, 44, 14, O)+word("29", 0, 21, 42, W, 60, .5), 124, 165, 1.02, -10)
    return w, h, out, s
SET = {"cat": roundel, "rocket": launch, "newyork": newyork, "boston": boston, "bay": bay, "day": wrapper}

def stuck(n, x, y_, k, r, edge=11):
    """A sticker on cloth, its middle at x, y, with the white it was cut with."""
    w, h, out, s = SET[n](); return f'<g transform="translate({f(x)} {f(y_)}) rotate({r}) scale({k}) translate({-w/2} {-h/2})"><path fill="#fff" stroke="#fff" stroke-width="{f(edge*2)}" stroke-linejoin="round" d="{out}"/>{s}</g>'

def scarf():
    """A knitted supporters' scarf, 150 x 22 cm, laid flat: a character at each step, the name in the middle."""
    L, H = 1700, 262; s = ""; cells = ((0, 190, Y), (190, 212, O), (1298, 178, B), (1476, 224, Y))
    for side_ in (0, 1):
        for i in range(22):
            yy = 6+i*(H-12)/21; x = 0 if not side_ else L; d = -1 if not side_ else 1; bend = (3, -2, 2, -3, 1)[i % 5]
            s += p(f"M{x} {f(yy)}C{x+d*22} {f(yy+bend)} {x+d*40} {f(yy-bend)} {x+d*(62+bend)} {f(yy+bend)}", "none", (K, N, O, B)[i % 4], 7, ' stroke-linecap="round"')
    s += box(0, 0, L, H, K)
    for x, w, k in cells: s += box(x, 0, w, H, k)
    for x in (402, 1274): s += box(x, 0, 8, H, W)+box(x+16, 0, 8, H, Y)
    s += g(cat(), 90, 136, .68)+g(pigeon(B, N, W, Y), 268, 126, .66)+g(lobster(O, K, Y, W, Y), 1387, 140, .6)+g(lion(K, W, O, B), 1596, 144, .66)
    name = ""
    drop = (4, -8, 9, -5, 6, 0, -6, 8, -9, 6, -3, 7); turn = (-4, 0, 9, 0, -6, 0, 4, 0, -7, 11, 0, 6); cols = (B, W, O, Y, B, W, Y, O, W, B, Y, O); t = "YOUNG ALUMNI"
    h = 132; PX, w = adv(t, h, 40, 26); k = 730/w; h *= k; PX = [v*k for v in PX]
    for ch, a, d, r, k_ in zip(t, PX, drop, turn, cols):
        if ch != " ": name += glyph(ch, 485+a, H/2+h/2+d*1.9, h, k_, 40, r)
    s += name; r = random.Random(2); note("scarf", L+140, H+12)
    return flat("ya-scarf.svg", (-70, -6, L+140, H+12), s)

def make():
    for n, fn in SET.items():
        n_[0] = 0; w, h, out, s = fn(); note("sticker-"+n, w, h); flat(f"ya-sticker-{n}.svg", (0, 0, w, h), s)
    n_[0] = 0; ax.shirt("tee", stuck("cat", 0, 270, .5, -4, 0), "yel", "#111")
    n_[0] = 0; ax.tote("bag", "".join(stuck(*a) for a in (("bay", 129, 112, .245, 6), ("newyork", -84, 82, .285, -5), ("boston", -135, 205, .215, -6), ("day", -52, 331, .27, -3), ("cat", -7, 204, .222, 6), ("rocket", 122, 283, .235, -6))))
    n_[0] = 0; scarf()

def html(r, ver):
    import json; N_ = json.load(open(ax.OUT+"ya.json"))
    alt = {"cat": "Round sticker: a black cat in a mortarboard with a pencil in its teeth, Young Alumni, Pratt Institute", "rocket": "Sticker: a pencil flying like a rocket, The next big thing is here.",
           "boston": "Sticker: a lobster holding up two glasses, Boston Network Mixer", "bay": "Arched sticker: a sea lion in a party hat before the Golden Gate Bridge, Bay Area Network Holiday Party",
           "newyork": "Sticker: a pigeon, New York City, Young Alumni Meetup Series, October 24, One World Observatory", "day": "Sticker like a sweet wrapper: Alumni Day, September 29, 2018, Pratt Young Alumni"}
    img = lambda n: (lambda w, h: f'<img src="{r}{ax.OUT}ya-sticker-{n}.svg?v={ver}" width="{w}" height="{h}" style="flex:{w/h:.4f} 1 0" alt="{alt[n]}" loading="lazy" decoding="async">')(N_["sticker-"+n]["w"], N_["sticker-"+n]["h"])
    return '<div class="ya-stickers"><div>'+"".join(map(img, ("cat", "rocket", "boston", "bay")))+"</div><div>"+"".join(map(img, ("newyork", "day")))+"</div></div>"

if __name__ == "__main__": make()
