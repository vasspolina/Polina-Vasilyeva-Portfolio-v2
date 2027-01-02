"""Pratt Young Alumni: the characters of the stickers built only from circles, half circles, quarter circles, triangles and bars.

Each page is 600 x 800, for the wire-bound spreads (young_alumni_books.py); heads() are the three discs of the falling name
(young_alumni_tumble.py). Same animals, same attributes, same six colours as the drawn set in young_alumni_stickers.py.
"""
import math
import young_alumni_stickers as s
from young_alumni_axo import COL
Y, O, B, N, W, K = (COL[k] for k in ("yel", "org", "blu", "nav", "wht", "blk"))
f = s.f

def c(x, y, r, k): return s.c(x, y, r, k)
def tri(k, *P): return s.p("M"+"L".join(f"{f(x)} {f(y)}" for x, y in P)+"Z", k)
def half(x, y, r, k, t=0):
    """Half a disc round x, y, its flat side below; turned t degrees."""
    return s.p(f"M{-r} 0A{r} {r} 0 0 1 {r} 0Z", k, more=f' transform="translate({f(x)} {f(y)}) rotate({f(t)})"')
def quarter(x, y, r, k, t=0): return s.p(f"M0 0V{-r}A{r} {r} 0 0 1 {r} 0Z", k, more=f' transform="translate({f(x)} {f(y)}) rotate({f(t)})"')
def bar(x0, y0, x1, y1, w, k): return f'<path fill="none" stroke="{k}" stroke-width="{w}" d="M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}"/>'
def arc(x, y, r, w, k, a, b):
    P = [(x+r*math.cos(math.radians(t)), y+r*math.sin(math.radians(t))) for t in (a, b)]
    return f'<path fill="none" stroke="{k}" stroke-width="{w}" d="M{f(P[0][0])} {f(P[0][1])}A{r} {r} 0 {int(b-a > 180)} 1 {f(P[1][0])} {f(P[1][1])}"/>'
def board(x, y, w, k, tassel, cap=True):
    """Mortarboard: a flat rhombus, half a disc under it, a bar and a triangle."""
    h = w*.3; o = half(x, y+h*.25, w*.27, k, 180) if cap else ""
    return (o+tri(W, (x-w/2-9, y), (x, y-h/2-6), (x+w/2+9, y), (x, y+h/2+6))+tri(k, (x-w/2, y), (x, y-h/2), (x+w/2, y), (x, y+h/2))+bar(x, y, x+w*.4, y, 8, tassel)+bar(x+w*.4-4, y, x+w*.4-4, y+w*.24, 8, tassel)
            +tri(tassel, (x+w*.4-4, y+w*.2), (x+w*.4+18, y+w*.36), (x+w*.4-26, y+w*.36))+c(x, y, 10, tassel))
def pencil(x, y, l, w, r, end=O):
    a = l/2; return s.g(s.box(-a, -w/2, w*.8, w, end)+s.box(-a+w*.8, -w/2, l-w*2.3, w, Y)+s.box(-a+w*.8, -w/6, l-w*2.3, w/3, K)+tri(W, (a-w*1.5, -w/2), (a, 0), (a-w*1.5, w/2))+tri(K, (a-w*.6, -w*.2), (a, 0), (a-w*.6, w*.2)), x, y, 1, r)
def ball(x, y, r, k, t=0): return c(x, y, r, k)+s.g(s.box(-r*.97, -r*.24, r*1.94, r*.48, W), x, y, 1, t)

def pigeon():
    o = bar(262, 560, 262, 690, 16, O)+bar(338, 560, 338, 690, 16, O)+tri(O, (262, 660), (262, 698), (196, 698))+tri(O, (338, 660), (338, 698), (272, 698))
    o += tri(N, (420, 330), (552, 330), (552, 462))                                                    # tail
    o += half(300, 380, 210, B, 180)+s.box(90, 232, 190, 149, B)+half(185, 234, 95, B)                  # breast, neck, head
    o += s.box(90, 292, 190, 30, N)+s.box(90, 322, 190, 30, W)+half(370, 380, 130, N, 180)               # collar, wing
    o += half(370, 380, 82, W, 180)+half(370, 380, 52, N, 180)
    return o+tri(O, (92, 196), (92, 250), (28, 223))+c(190, 220, 38, O)+c(190, 220, 20, N)+c(183, 213, 7, W)
def lobster():
    side = ""
    for i, y in enumerate((392, 440, 488)): side += bar(0, y, 150-i*14, y+42, 15, O)
    side += bar(50, 360, 168, 318, 26, O)+bar(160, 330, 160, 250, 26, O)
    side += c(160, 226, 66, O)+tri(N, (160, 226), (118, 140), (202, 140))+c(160, 262, 9, Y)+c(128, 236, 9, Y)+c(192, 236, 9, Y)
    side += bar(160, 210, 160, 130, 8, W)+tri(W, (104, 72), (216, 72), (160, 142))+tri(B, (122, 84), (198, 84), (160, 131))+c(192, 62, 15, Y)
    side += bar(28, 300, 52, 190, 9, O)+quarter(6, 668, 84, O, 90)
    o = s.g(side+f'<g transform="scale(-1 1)">{side}</g>', 300, 18)
    o += s.box(212, 372, 176, 160, O)+half(300, 373, 88, O)
    for i, r in enumerate((88, 76, 64)): o += half(300, 540+i*48, r, O, 180)+s.box(300-r, 532+i*48, 2*r, 8, N)
    return o+s.box(212, 440, 176, 8, N)+"".join(c(x, 350, 25, W)+c(x, 350, 11, K)+c(x+q, 398, 13, Y) for x, q in ((262, -14), (338, 14)))+half(300, 392, 22, N, 180)
def rocket():
    o = tri(Y, (225, 590), (375, 590), (300, 742))+tri(O, (262, 590), (338, 590), (300, 672))
    o += quarter(210, 560, 130, B, -90)+quarter(390, 560, 130, B)
    o += s.box(210, 270, 180, 290, O)+s.box(266, 270, 10, 290, N)+s.box(324, 270, 10, 290, N)+tri(Y, (210, 270), (390, 270), (300, 70))+tri(N, (269, 139), (331, 139), (300, 70))
    o += half(240, 270, 30, Y, 180)+half(300, 270, 30, Y, 180)+half(360, 270, 30, Y, 180)+s.box(210, 536, 180, 22, W)+s.box(210, 558, 180, 34, N)
    return s.g(o+c(300, 400, 62, W)+c(278, 388, 9, N)+c(322, 388, 9, N)+half(300, 406, 28, N, 180), 0, 0, 1)
def lion():
    o = quarter(440, 700, 150, K)+tri(K, (150, 700), (20, 700), (20, 600))
    o += s.box(150, 330, 290, 370, K)+half(295, 331, 145, K)+tri(K, (330, 200), (330, 346), (520, 236))+c(497, 246, 21, K)
    o += tri(W, (300, 700), (372, 480), (444, 700))+tri(K, (318, 700), (372, 535), (426, 700))
    o += tri(O, (164, 262), (110, 60), (306, 188))+tri(Y, (152, 214), (138, 164), (238, 144), (272, 166))+c(110, 62, 24, O)
    o += c(318, 272, 27, W)+c(325, 267, 13, K)+"".join(bar(418, 282, x, y, 6, W) for x, y in ((336, 330), (352, 356), (378, 372)))
    return o+ball(502, 150, 74, O, -14)
def cat():
    o = arc(420, 560, 92, 40, K, -130, 90)+half(290, 706, 180, K)+s.box(110, 690, 360, 36, K)
    o += s.box(232, 640, 7, 86, W)+s.box(340, 640, 7, 86, W)+half(290, 590, 40, W, 180)
    o += tri(K, (130, 210), (130, 400), (290, 300))+tri(K, (450, 210), (450, 400), (290, 300))+tri(O, (146, 248), (146, 340), (214, 300))+tri(O, (434, 248), (434, 340), (366, 300))
    o += c(290, 400, 160, K)+"".join(c(x, 376, 46, Y)+s.p(f"M{x} 334L{x+15} 376L{x} 418L{x-15} 376Z", K)+c(x+17, 358, 8, W) for x in (222, 358))
    o += tri(O, (266, 424), (314, 424), (290, 450))+"".join(bar(290+q*84, 452+i*16, 290+q*196, 438+i*34, 6, W) for q in (1, -1) for i in (0, 1))
    return o+pencil(290, 480, 330, 34, -5)+half(268, 462, 22, W, 180)+half(312, 462, 22, W, 180)+board(290, 236, 330, N, O)
def mortar():
    return half(300, 372, 132, N, 180)+tri(W, (34, 320), (300, 180), (566, 320), (300, 460))+tri(N, (54, 320), (300, 190), (546, 320), (300, 450))+bar(300, 320, 478, 320, 12, Y)+bar(472, 320, 472, 470, 12, Y)+tri(Y, (472, 440), (508, 548), (436, 548))+c(300, 320, 18, Y)+pencil(300, 640, 440, 56, 0, B)
PAGES = {"newyork": pigeon, "boston": lobster, "next": rocket, "bay": lion, "day": cat, "mentor": mortar}

def heads():
    """Cat and pigeon as whole discs, the sea lion as half a one; radius 100, to be scaled."""
    ear = tri(K, (-72, -66), (-72, 20), (-6, -22))+tri(O, (-62, -44), (-62, -6), (-34, -24))
    cat_ = c(0, 0, 100, Y)+ear+f'<g transform="scale(-1 1)">{ear}</g>'+c(0, 40, 73, K)+"".join(c(x, 26, 17, W)+c(x, 26, 8, K) for x in (-30, 30))+tri(O, (-10, 46), (10, 46), (0, 58))
    cat_ += half(-10, 62, 10, W, 180)+half(10, 62, 10, W, 180)+"".join(bar(q*34, 54+i*9, q*88, 47+i*16, 4, O) for q in (1, -1) for i in (0, 1))
    pig = c(0, 0, 100, B)+s.box(-100, 42, 200, 18, W)+s.box(-100, 60, 200, 40, N)+c(14, -18, 32, O)+c(14, -18, 17, N)+c(8, -24, 6, W)+tri(O, (-24, -4), (-24, 34), (-82, 15))
    sea = half(0, 0, 100, W)+half(-6, 0, 68, K)+tri(K, (20, -62), (20, -4), (84, -30))+tri(O, (-58, -36), (-46, -84), (4, -66))+c(8, -36, 11, W)+c(11, -38, 5, K)+bar(52, -22, 24, -6, 3, W)+bar(56, -18, 34, -2, 3, W)
    return {"cat": cat_, "pigeon": pig, "lion": sea}
def button():
    """The two marks of the switch: the sticker's cat and the geometric one, each in a disc."""
    g = heads()["cat"]; return (s.c(0, 0, 100, Y)+s.g(s.cat(), 0, 24, .7), g)
