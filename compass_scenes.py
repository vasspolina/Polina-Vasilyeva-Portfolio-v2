"""The Compass billboards on their building and the bus with the ad along its side: each a section or elevation and, under it at the same scale, its plan.

Drawn after Polina's reference, the drawings of OFFICE Kersten Geers David Van Severen: seen straight on, solid where something is cut, thin
where it is seen, faint where it is far. Every ad is the black version, the exact vector of the 2018 style guide.

The building follows the photograph (assets/compass/guide/billboards-2000.webp): two square boards, the gap between them .30 of a board, posts,
a beam and crossed cables in the gaps, behind it a tower of white and dark bands, in each dark band a window and a panel twice as wide. A board
is taken as 14 m; the photograph gives no scale. The shops, the garage, the roof and the trees are not in the photograph.
The bus is a 40 foot low-floor New Flyer in inches: length, width, height, wheelbase and tyre are its usual figures; windows, lamps and the ad
are placed after assets/compass/guide/bus-1080.webp. The seats and the street are not in the photograph.

    python3 compass_scenes.py      writes assets/compass/guide/axo-billboard.svg, axo-billboard-plan.svg, axo-bus.svg, axo-bus-plan.svg, axo.json
"""
import json, os, re
from compass_draft import *
import compass_print
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "assets/compass/guide")
def advert(key, to, x0, y1, x1):
    """The black ad with its top left corner at x0, y1, as wide as x1."""
    s = compass_print.original(key, True, ground=False); w, h = (float(re.search(f'{k}="([\\d.]+)"', s)[1]) for k in ("width", "height"))
    (a, b), (c, _) = to((x0, y1)), to((x1, y1)); k = (c-a)/w
    return f'<g transform="translate({a:.2f} {b:.2f}) scale({k:.5f})"><rect width="{w}" height="{h}" fill="#000"/>{re.sub("</?svg[^>]*>", "", s)}</g>', h/w
def keep(name, size):
    p = D+"/axo.json"; n = json.load(open(p)); n[name] = {"w": size[0], "h": size[1]}; json.dump(n, open(p, "w"), indent=1); print(name, *size, os.path.getsize(f"{D}/axo-{name}.svg")//1024, "KB")

# ---------- the building ----------
K = 22.5; M = lambda p: (p[0]*K, -p[1]*K)
A, G = 14, 4.2; X1 = 2*A+3*G; BAY = X1/10; LOW, TOP, FLOOR = 6.3, 20.3, 4.3        # board, gap; the boards' foot and head; the shops
LEFT, RIGHT = -14, X1+20.5; BOARDS = (G, 2*G+A); DEPTH = 15
def tower(S):
    """White bands and dark bands of one height; in the dark ones a window, then a panel twice as wide."""
    x0, x1, h, o = 17, 48.5, 1.75, .5; top = 31.5; S.box(x0, 0, x1, top, FINE, o); w = (x1-x0)/12
    for i in range(1, 9):
        y = top-i*2*h+h; S.line([(x0, y), (x1, y)], [(x0, y-h), (x1, y-h)], w=HAIR, o=o)
        for j in range(12):
            x = x0+j*w; a = x+w/3; S.line([(x, y-h), (x, y)], [(a, y-h), (a, y)], w=HAIR, o=o)
            S.line([(x+.12, y-h+.12), (x+.12, y-.12), (a-.12, y-.12), (a-.12, y-h+.12), (x+.12, y-h+.12)], w=HAIR, o=o*.8)
            r = random.Random(i*40+j).choice((0, .3, .55)); e = a-.12-(w/3-.24)*r
            if r: S.line(*[[(e+(a-.12-e)*t/4, y-h+.12), (e+(a-.12-e)*t/4, y-.12)] for t in range(4)], w=.45, o=o*.8)     # curtains
            S.line([(x+w*2/3, y), (x+w*2/3, y+h)] if j % 2 else [(x, y), (x, y+h)], w=.45, o=o*.8)                          # joints of the white bands
    S.box(x0-.15, top, x1+.15, top+.35, HAIR, o); S.box(38, top+.35, 44, top+2.6, HAIR, o); S.line(*[[(38, top+.35+.25*i), (44, top+.35+.25*i)] for i in range(1, 9)], w=.45, o=o*.7)
def roof(S):
    y = TOP+1.1
    # a water tank on its legs, the head of the stair, cooling units, a duct, a solar panel
    x = 3.2; S.line(*[[(x+a, y), (x+b, y+2.2)] for a, b in ((0, .15), (2.6, 2.45), (.9, .9), (1.7, 1.7))], [(x+.05, y+.7), (x+2.4, y+2.2)], [(x+2.55, y+.7), (x+.2, y+2.2)], [(x+.05, y+.7), (x+2.55, y+.7)], w=HAIR)
    S.box(x-.05, y+2.2, x+2.65, y+2.38, FINE); S.box(x+.1, y+2.38, x+2.5, y+4.9, FINE); S.line(*[[(x+1.3-1.2*math.cos(pi*i/12), y+2.38), (x+1.3-1.2*math.cos(pi*i/12), y+4.9)] for i in range(1, 12)], *[[(x+.1, y+2.7+i*.5), (x+2.5, y+2.7+i*.5)] for i in range(5)], w=.45, o=.8)
    S.shape([(x-.02, y+4.9), (x+2.62, y+4.9), (x+1.3, y+5.75)], FINE)
    S.box(9, y, 12.6, y+2.7, FINE); S.cut(8.8, y+2.7, 12.8, y+2.9); S.box(9.5, y, 10.4, y+2.1, HAIR); S.ring(10.28, y+1, .05, HAIR); S.line(*[[(11, y+1.2+i*.14), (12.2, y+1.2+i*.14)] for i in range(7)], w=.45)
    for a in (27.5, 30.1, 32.7):
        S.box(a, y+.25, a+2.1, y+1.75, FINE); S.line([(a+.2, y), (a+.2, y+.25)], [(a+1.9, y), (a+1.9, y+.25)], *[[(a+.12, y+.4+i*.12), (a+1.98, y+.4+i*.12)] for i in range(9)], w=.45); S.box(a+.5, y+1.75, a+1.6, y+1.95, HAIR)
    S.line([(35.2, y), (35.2, y+1.1), (36, y+1.1)], [(35.6, y), (35.6, y+.75), (36, y+.75)], w=HAIR)
    for a in (20, 22.2): S.shape([(a, y+.25), (a+.07, y+.17), (a+1.85, y+1.25), (a+1.78, y+1.33)], FINE); S.line([(a+.3, y+.35), (a+.3, y)], [(a+1.6, y+1.1), (a+1.6, y)], [(a+.3, y), (a+1.6, y+1.1)], w=HAIR)
    S.line([(.15, y+.0), (.15, y+.95), (2.2, y+.95)], [(.15, y+.5), (2.2, y+.5)], *[[(a, y), (a, y+.95)] for a in (.8, 1.5, 2.2)], w=HAIR)
def frame(S):
    """The wall and the steel that carries the boards: posts, a beam at half height, crossed cables, a walk with its rail."""
    S.box(0, FLOOR, X1, TOP+.6, OUT); mid = (LOW+TOP)/2
    for i, x in enumerate((0, G+A, 2*(G+A))):
        a, b = x+.35, x+G-.35
        for p in (a, b): S.line([(p-.1, FLOOR+.45), (p-.1, TOP+.6)], [(p+.1, FLOOR+.45), (p+.1, TOP+.6)], w=HAIR)
        for y in (mid, TOP-.1): S.box(a-.35 if x else x, y-.18, b+.35, y+.18, HAIR); S.line([(x, y-.09), (x+G, y-.09)], [(x, y+.09), (x+G, y+.09)], w=.45)
        for lo, hi in ((LOW-.1, mid-.18), (mid+.18, TOP-.28)):
            S.line([(a+.1, lo), (b-.1, hi)], [(a+.1, hi), (b-.1, lo)], w=HAIR); S.ring((a+b)/2, (lo+hi)/2, .13, HAIR, 1, BG)
            S.line(*[[(x+(0 if s < 0 else G), y), (x+(.25 if s < 0 else G-.25), y)] for s in (-1, 1) for y in (lo+1.2, hi-1.2)], w=FINE)
    y = LOW-.75; S.box(-.35, y-.14, X1+.35, y, FINE)
    S.line(*[[(-.35, y+t), (X1+.35, y+t)] for t in (.34, .62)], *[[(a*1.16-.3, y), (a*1.16-.3, y+.62)] for a in range(36)], *[[(a*.29-.3, y-.14), (a*.29-.3, y)] for a in range(142)], w=.45)
    S.box(-.12, TOP+.6, X1+.12, TOP+.78, FINE); S.cut(-.12, TOP+.98, X1+.12, TOP+1.1); S.line([(0, TOP+.78), (0, TOP+1)], [(X1, TOP+.78), (X1, TOP+1)], w=FINE)
def boards(S):
    for x in BOARDS:
        S.box(x-.16, LOW-.16, x+A+.16, TOP+.16, OUT); S.raw(advert("billboards", M, x, TOP, x+A)[0])
        for i in range(6):                                            # lamps on arms from the walk
            a = x+A*(i+.5)/6; S.line([(a, LOW-.89), (a, LOW-1.25)], w=HAIR); S.shape([(a-.34, LOW-1.25), (a+.34, LOW-1.25), (a+.26, LOW-1.45), (a-.26, LOW-1.45)], HAIR)
def shelves(S, x0, x1, y0, n, seed, h=.42):
    R = random.Random(seed); S.box(x0, y0, x1, y0+n*h+.05, HAIR)
    for i in range(n):
        y = y0+i*h+.05; S.line([(x0, y), (x1, y)], w=HAIR); x = x0+.05
        while x < x1-.14:
            w = R.uniform(.04, .13); t = R.uniform(.55, .88)*h
            if R.random() < .82: S.box(x, y, x+w, y+t, .3, .8)
            x += w+(.01 if R.random() < .8 else .12)
def shops(S):
    """The ground floor in section: slabs and columns solid, the rooms behind them in thin lines."""
    S.box(0, 0, X1, FLOOR, FINE); c = FLOOR-.25
    S.line([(.2, 3.1), (X1-.2, 3.1)], w=.45, o=.6)
    b = [i*BAY for i in range(11)]
    def lamp(x, y=2.35, r=.22): S.line([(x, c), (x, y+.16)], w=HAIR); S.shape(arc(x, y, r, 0, 180), HAIR)
    # 1, 2: a room with desks; 3: the door and a stair; 4, 5: books; 6, 7: tables; 8: a door; 9: a bar; 10: bicycles
    for x in (b[0]+.5, b[0]+2.35, b[1]+1.2): table(S, x, x+1.5); chair(S, x+.25, face=1); chair(S, x+1.3, face=-1); S.box(x+.55, .78, x+1.0, 1.08, HAIR); S.line([(x+.77, .74), (x+.77, .78)], w=HAIR); lamp(x+.75, 2.2)
    x = b[1]+3; S.box(x, 0, x+.8, 1.3, HAIR); S.line([(x, .43), (x+.8, .43)], [(x, .86), (x+.8, .86)], w=HAIR); tree(S, x+.4, 1.3, .9, 5, .07, 1.3, bare=.2)
    x = b[2]+.35; n = 17; st = []                                                                          # the stair to the floor above
    for i in range(n): st += [(x+i*.19, i*c/n), (x+i*.19, (i+1)*c/n)]
    S.line(st+[(x+n*.19, c)], [(x+.2, 0), (x+n*.19, c-.3)], [(x, .95), (x+n*.19-.55, c-.02)], *[[(x+i*.19+.1, (i+1)*c/n), (x+i*.19+.1, (i+1)*c/n+.84)] for i in range(0, 14)], w=HAIR)
    for i, x in enumerate((b[3]+.35, b[3]+1.55, b[3]+2.75, b[4]+.35)): shelves(S, x, x+1.1, 0, 7, 11+i)
    x = b[4]+1.9; S.line([(x, 3), (x+.5, 0)], [(x+.1, 3), (x+.6, 0)], *[[(x+.05+i*.05, 2.7-i*.3), (x+.15+i*.05, 2.7-i*.3)] for i in range(9)], w=HAIR); table(S, x+.75, x+1.9, 0, .8); [S.box(x+.85+i*.33, .8+.0, x+1.1+i*.33, .8+t, .35) for i, t in enumerate((.16, .22, .1))]
    for i, x in enumerate((b[5]+.75, b[5]+2.6, b[6]+.6, b[6]+2.45)): table(S, x, x+.8); chair(S, x-.32); chair(S, x+1.12, face=-1); lamp(x+.4, 1.95, .2); S.line([(x+.36, .74), (x+.37, .9), (x+.43, .9), (x+.44, .74)], w=.45)
    x = b[8]+.5; S.box(x, 0, x+3, 1.08, HAIR); S.box(x-.08, 1.08, x+3.08, 1.14, HAIR); S.line(*[[(x+i*.25, 0), (x+i*.25, 1.08)] for i in range(1, 12)], w=.45)
    for y in (1.7, 2.1, 2.5): S.line([(x+.2, y), (x+2.8, y)], w=HAIR); [S.line([(a, y), (a, y+.15), (a+.025, y+.18), (a+.025, y+.27), (a+.055, y+.27), (a+.055, y+.18), (a+.08, y+.15), (a+.08, y)], w=.45) for a in [x+.3+.125*i for i in range(20)] if (round(a*40)+int(y*10)) % 7]
    for i in range(4): a = x+.35+i*.75; S.ring(a, .78, .16, HAIR, 1, BG); S.line([(a, .62), (a, .05)], [(a-.18, .03), (a+.18, .03)], [(a-.11, .3), (a+.11, .3)], w=HAIR); lamp(a+.1, 2.95, .13)
    bike(S, b[9]+.35, 0); bike(S, b[9]+2.0, 0, -1); bike(S, b[9]+1.2, 1.75); S.line([(b[9]+.3, 1.72), (b[9]+3.7, 1.72)], w=HAIR); S.box(b[9]+3.0, 2, b[9]+3.7, 2.9, HAIR)
    for i in range(10):                                                  # glass fronts: one bar over the doors, a mullion; two doors
        x0, x1 = b[i]+.2, b[i+1]-.2; m = (x0+x1)/2
        S.line([(x0, 2.55), (x1, 2.55)], [(x0, 2.61), (x1, 2.61)], w=HAIR)
        if i in (2, 7): S.line([(m, 0), (m, 2.55)], *[[(m+s*.95, 0), (m+s*.95, 2.55)] for s in (-1, 1)], *[[(m+s*.1, .9), (m+s*.1, 1.5)] for s in (-1, 1)], w=FINE)
        else: S.line([(m, .0), (m, c)], w=FINE)
    for x in b: S.cut(max(0, x-.14), 0, min(X1, x+.14), c)
    S.cut(0, c, X1, FLOOR+.1); S.cut(-1.6, FLOOR-.5, 0, FLOOR-.36); S.cut(X1, FLOOR-.5, X1+1.6, FLOOR-.36)
def garage(S):
    """One floor under the shops, its ramp at the right; the ground is cut with it."""
    d = -3.5; end = X1+15.5; S.box(0, d, X1, -.3, .3)
    S.shape([(X1, d), (X1+.9, d), (end, 0), (X1, 0)], .3); S.line(*[[(X1+.9+i*1.4, d+(i*1.4)/(end-X1-.9)*-d+.9), (X1+.9+i*1.4, d+(i*1.4)/(end-X1-.9)*-d)] for i in range(1, 9)], [(X1+.9, d+.9), (end-1.5, .55)], w=HAIR, o=.7)
    car(S, 1.0, d, 1); car(S, b_(1)+2.1, d, -1)
    for x in (3.5, 4.5, 5.5): car_front(S, x*BAY, d) if x != 4.5 else None
    car(S, b_(6)+.5, d, -1); car_front(S, 8.5*BAY, d)
    S.line([(.3, -.75), (X1, -.75)], [(.3, -.9), (X1, -.9)], *[[(a*1.0+.5, -.9), (a*1.0+.5, -.75)] for a in range(40)], w=.45)
    S.box(9.35*BAY-.7, d, 9.35*BAY+.5, d+2.1, HAIR); S.line([(9.35*BAY-.1, d), (9.35*BAY-.1, d+2.1)], w=HAIR)
    S.cut(0, -.38, X1, 0); S.cut(-.35, d-.4, 0, 0)
    S.solid([(0, d), (X1+.9, d), (end, 0), (end+1.1, 0), (X1+1.0, d-.4), (0, d-.4)])
    for i in range(1, 10):
        if i in (3, 6, 8): S.cut(i*BAY-.16, d, i*BAY+.16, -.3); S.solid([(i*BAY-.75, d-.4), (i*BAY+.75, d-.4), (i*BAY+.75, d-.85), (i*BAY-.75, d-.85)])
    for x in (0, X1): S.solid([(x-.75, d-.4), (x+.75, d-.4), (x+.75, d-.85), (x-.75, d-.85)])
    return end
b_ = lambda i: i*BAY
def lamp_post(S, x, h=8.5, face=1, o=1):
    S.shape([(x-.09, 0), (x-.05, h*.96), (x+.05, h*.96), (x+.09, 0)], HAIR, o); S.box(x-.16, 0, x+.16, .7, HAIR, o)
    S.line(smooth([(x, h*.96), (x+face*.3, h), (x+face*1.5, h+.12)]), smooth([(x+face*.05, h*.93), (x+face*.35, h-.07), (x+face*1.5, h+.05)]), w=HAIR, o=o); S.shape([(x+face*1.45, h+.16), (x+face*2.15, h+.1), (x+face*2.1, h), (x+face*1.5, h)], HAIR, o)
TREES = ((-10.3, 8.6, 6.2, 3), (-4.4, 10.6, 6.8, 21), (X1+17.2, 8.8, 5.6, 8), (X1+4.9, 11.2, 7.4, 14))
GAPS = ((G/2, 10.4, 3.5, 31), (G*1.5+A, 11.6, 3.6, 42), (G*2.5+2*A, 9.6, 3.4, 55))
def billboard():
    S = Sheet(); tower(S); roof(S); frame(S); shops(S); boards(S); end = garage(S)
    for x, h, w, s in GAPS: tree(S, x, h, w, s, .26, .06, bare=.42, w=.7); S.box(x-.55, 0, x+.55, .12, HAIR)
    for i, (x, h, w, s) in enumerate(TREES): tree(S, x, h, w, s, .29, 0, bare=.28, w=.7)
    lamp_post(S, -8.0, 8.2, 1); lamp_post(S, X1+10.6, 8.2, -1)
    car(S, -7.1, 0, -1); bike(S, X1+1.9, 0, 1)
    shrub(S, -13.3, -11.2, 1.1, 4); shrub(S, end+.9, RIGHT, 1.0, 9)
    S.solid([(LEFT, 0), (-.35, 0), (-.35, -.16), (LEFT, -.16)]); S.solid([(end, 0), (RIGHT, 0), (RIGHT, -.16), (end+.6, -.16)]); S.line([(X1, .0), (X1, 1.0), (end-3.5, 1.0), (end-3.5, 0)], [(X1, .5), (end-3.5, .5)], *[[(X1+.9*i, 0), (X1+.9*i, 1.0)] for i in range(1, 13)], w=HAIR)
    keep("billboard", save(D+"/axo-billboard.svg", S, M, LEFT-.1, -4.5, RIGHT+.1, 34.4))

def billboard_plan():
    """Cut a metre above the floor of the shops. Up the page is away from the street."""
    S = Sheet(); Y0, Y1 = 0, DEPTH; t = .3; b = [b_(i) for i in range(11)]; street = -5.2
    L0, R0 = LEFT, RIGHT
    # the tower behind, its columns; the street with its lanes
    S.line([(17, 24), (17, 18.6), (48.5, 18.6), (48.5, 24)], [(17.35, 24), (17.35, 18.95), (48.15, 18.95), (48.15, 24)], w=FINE, o=.6)
    for i in range(7):
        for y in (20.2, 23.4): S.box(18.2+i*4.85-.25, y-.25, 18.2+i*4.85+.25, y+.25, HAIR, .6)
    S.line([(L0, street), (R0, street)], [(L0, street-.18), (R0, street-.18)], w=FINE); S.line(*[[(L0+i*3.4, street-6.2), (L0+i*3.4+1.7, street-6.2)] for i in range(22)], w=FINE)
    S.line(*[[(x, -2.7), (x, street)] for x in [L0+i*1.8 for i in range(41)]], [(L0, -2.7), (R0, -2.7)], w=.45, o=.5)
    for x in range(-8, 50, 6): S.line([(x, street-.18), (x, street-2.5)], w=HAIR)
    S.box(-t, Y0, X1+t, Y1, FINE)
    # walls: solid
    S.cut(-t, Y0, 0, Y1); S.cut(X1, Y0, X1+t, Y1); S.cut(-t, Y1, X1+t, Y1+t)
    for i, at in ((2, Y1), (3, Y1), (5, Y1), (7, Y1), (8, Y1), (9, Y1)):
        S.cut(b[i]-.1, 1.6 if i in (3, 8) else .3, b[i]+.1, at)
    S.cut(0, 10.4, b[2]-.1, 10.6); S.cut(b[3], 11.2, b[5], 11.4); S.cut(b[5], 9.6, b[7]-1.4, 9.8); S.cut(b[8], 10.8, b[10], 11.0)
    for x in b:
        for y in (0, 5.2, 10.5): S.cut(x-.2, y-.0, x+.2, y+.4)
    for i in range(10):                                                         # glass: three lines; the doors with their arcs
        m = (b[i]+b[i+1])/2
        if i in (2, 7):
            S.box(m-.95, .08, m+.95, .3, .1, 0); S.line([(b[i]+.2, .1), (m-.95, .1)], [(b[i]+.2, .26), (m-.95, .26)], [(m+.95, .1), (b[i+1]-.2, .1)], [(m+.95, .26), (b[i+1]-.2, .26)], [(m-.95, .18), (m-.95, 1.13)], [(m+.95, .18), (m+.95, 1.13)], arc(m-.95, .18, .95, 0, 90), arc(m+.95, .18, .95, 90, 180), w=HAIR)
        else: S.line(*[[(b[i]+.2, y), (b[i+1]-.2, y)] for y in (.1, .18, .26)], w=HAIR); S.box(m-.05, .05, m+.05, .31, HAIR)
    for x in (4.2*BAY, 5.9*BAY): S.box(x-.45, 9.5 if x > 20 else 11.1, x+.45, 11.5 if x < 20 else 9.9, .1, 0); S.line([(x-.45, 11.3 if x < 20 else 9.7), (x-.45, 12.2 if x < 20 else 10.6)], arc(x-.45, 11.3 if x < 20 else 9.7, .9, 0, 90), w=HAIR)
    def seat(x, y, a): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); f = lambda P: [(x+p*c-q*s, y+p*s+q*c) for p, q in P]; S.shape(f(rr(-.21, -.21, .21, .21, .06)), HAIR); S.line(f([(-.21, .24), (.21, .24)]), w=FINE)
    for x in (b[0]+.5, b[0]+2.6, b[0]+4.7):
        for y in (1.7, 4.3, 7.3): S.box(x, y, x+1.5, y+.75, HAIR); S.box(x, y+.75, x+1.5, y+1.5, HAIR); S.line([(x+.5, y+.5), (x+1, y+.5)], [(x+.5, y+1), (x+1, y+1)], w=FINE); seat(x+.75, y-.3, 180); seat(x+.75, y+1.8, 0)
    S.box(.5, 11.6, 4.6, 13.8, HAIR, 1); S.shape(rr(.9, 12.1, 4.2, 13.3, .6), HAIR); [seat(1.3+i*.75, 11.75, 180) for i in range(4)]; [seat(1.3+i*.75, 13.65, 0) for i in range(4)]
    x = b[2]+.35; S.box(x, 7.2, x+17*.19, 8.5, FINE); S.line(*[[(x+i*.19, 7.2), (x+i*.19, 8.5)] for i in range(1, 17)], w=HAIR); S.line([(x+.1, 7.85), (x+3, 7.85), (x+2.75, 8.02)], [(x+3, 7.85), (x+2.75, 7.68)], w=FINE)
    for a in (b[2]+.35, b[2]+2.1): S.box(a, 12.4, a+1.55, 14.5, HAIR); S.line([(a, 12.4), (a+1.55, 14.5)], [(a, 14.5), (a+1.55, 12.4)], w=.45)
    for y in (2.6, 4.2, 5.8, 7.4, 9.0): S.box(b[3]+.9, y, b[5]-.9, y+.6, HAIR); S.line([(b[3]+.9, y+.3), (b[5]-.9, y+.3)], *[[(b[3]+.9+1.05*i, y), (b[3]+.9+1.05*i, y+.6)] for i in range(1, 6)], w=.45)
    for i in range(4):
        for j in range(3): x, y = b[5]+1.15+i*1.95, 1.7+j*2.5; S.ring(x, y, .42, HAIR); [seat(x+.68*math.cos(math.radians(q)), y+.68*math.sin(math.radians(q)), q-90) for q in ((0, 180) if (i+j) % 2 else (45, 225, 135))]
    S.box(b[5]+.3, 11.2, b[7]-.4, 12.0, HAIR); S.box(b[5]+.3, 13.9, b[7]-.4, 14.7, HAIR); [S.ring(b[5]+1+i*.55, 14.3, .17, HAIR) for i in range(5)]; S.box(b[6]+.6, 14.05, b[6]+1.7, 14.55, HAIR); [S.box(b[5]+4.9, 11.35, b[5]+5.5, 11.85, HAIR) for i in (0,)]
    S.box(b[8]+.9, 3.4, b[8]+1.6, 9.6, HAIR); [S.ring(b[8]+2.05, 3.8+i*.78, .17, HAIR) for i in range(8)]; S.box(b[8]+.1, 3.4, b[8]+.45, 9.6, HAIR); S.line(*[[(b[8]+.1, 3.4+i*.6), (b[8]+.45, 3.4+i*.6)] for i in range(1, 10)], w=.45)
    for i in range(7): y = 2+i*1.15; x = b[9]+.9; S.box(x, y-.03, x+1.72, y+.03, HAIR); S.line([(x+.12, y-.28), (x+.12, y+.28)], [(x+1.05, y), (x+1.25, y)], w=FINE)
    for i in range(3): S.box(b[8]+.4+i*2.6, 11.5, b[8]+2.4+i*2.6, 14.5, HAIR); S.ring(b[8]+.9+i*2.6, 13.9, .25, HAIR); S.box(b[8]+1.5+i*2.6, 13.7, b[8]+2.1+i*2.6, 14.4, HAIR)
    # the boards over the pavement, black as they are; the walk behind them
    S.line([(-.35, -.5), (X1+.35, -.5)], w=HAIR); S.line(*[[(a*.58-.3, -.5), (a*.58-.3, 0)] for a in range(71)], w=.45)
    for x in BOARDS: S.box(x-.16, -1.15, x+A+.16, -.5, OUT, 1, "#000"); S.line([(x, -1.02), (x+A, -1.02)], w=FINE)
    # the ramp, with its arrow lines, and a wall on each side
    r0, r1 = X1+t, X1+15.5; S.box(r0, 3, r1, 7, HAIR); S.line(*[[(r0+.9*i, 3), (r0+.9*i, 7)] for i in range(1, 17)], w=.45, o=.7); S.cut(r0, 2.8, r1, 3.0); S.cut(r0, 7.0, r1, 7.2); S.line([(r1-1, 5), (r0+1, 5), (r0+1.6, 5.35)], [(r0+1, 5), (r0+1.6, 4.65)], w=FINE)
    for x, y, a in ((-5, street-1.3, 0), (1, street-1.3, 0), (13, street-1.35, 0), (31, street-1.3, 0), (43, street-1.3, 0), (20, street-4.4, 0), (52.5, street-4.5, 0), (7, street-8.2, 180), (38, street-8.1, 180)): car_plan(S, x, y, a)
    for x, h, w, s in GAPS: S.box(x-.6, -4.1, x+.6, -2.9, HAIR); tree_plan(S, x, -3.5, w*.52, s+1, .26, w=.7)
    for x, h, w, s in TREES: tree_plan(S, x, -3.4 if x > X1+15 or x < -8 else 11, w/2, s+2, .29, w=.7)
    tree_plan(S, -7.3, 4.4, 2.6, 71, .29, w=.7); tree_plan(S, X1+10.5, 13, 3.3, 72, .29, w=.7); tree_plan(S, X1+14.4, 20, 2.7, 75, .29, w=.7); tree_plan(S, -9.5, 20, 3.2, 73, .29, w=.7); tree_plan(S, 6.5, 20.6, 2.6, 76, .29, w=.7)
    S.line([(L0, 17.2), (16, 17.2)], [(L0, 17.4), (16, 17.4)], w=HAIR)
    keep("billboard-plan", save(D+"/axo-billboard-plan.svg", S, M, LEFT-.1, street-9.8, RIGHT+.1, 24))

# ---------- the bus, in inches ----------
Q = 2.3; N = lambda p: (p[0]*Q, -p[1]*Q)
LONG, WIDE, HIGH, LOWF, TYRE, ARCH, AXLES, AD = 489, 102, 121, 13, 19.5, 25.5, (86, 379), (113.5, 311.5)
NOSE = [(3, LOWF), (-.5, 22), (0, 34), (3, 50), (9.5, 78), (16, 98), (25, 108.5), (38, 115), (56, 119), (80, 120.6), (110, HIGH)]
WL, WR = -66, 556
def street_tree(S, x, h, w, s, o=1): tree(S, x, h, w, s, 2.9, 6, o, .36, w=.7)
CURB = ((8, 232, 134, 5), (160, 258, 150, 12), (322, 246, 146, 27), (480, 236, 136, 33))
def bus():
    S = Sheet(); L = lambda *q, w=FINE, o=1: S.line(*q, w=w, o=o)
    # behind: the trees on the kerb
    for t in CURB: street_tree(S, *t, o=.7)
    S.box(WL, 0, WR, 6, HAIR)
    nose = smooth(NOSE, n=8); low = math.degrees(math.asin((TYRE-LOWF)/ARCH))
    under = []
    for x in AXLES[::-1]: under += arc(x, TYRE, ARCH, -low, 180+low, 40)
    S.shape(nose+[(LONG-7, HIGH), (LONG-2, 118), (LONG, 112), (LONG, LOWF)]+under, OUT)
    # wheels inside their arches
    for x in AXLES:
        S.shape(arc(x, TYRE, ARCH, -low, 180+low, 40), FINE); S.ring(x, TYRE, TYRE, OUT, 1, BG); [S.ring(x, TYRE, r, w) for r, w in ((18.2, .35), (14.6, HAIR), (12.6, FINE), (11.7, .35), (6, FINE), (3.4, HAIR))]
        for i in range(10):
            t = 2*pi*i/10; S.ring(x+4.9*math.cos(t), TYRE+4.9*math.sin(t), .55, .35); t += pi/10; S.shape(arc(x+9*math.cos(t), TYRE+9*math.sin(t), 1.3)[:-1], HAIR)
        L(*[[(x+r*math.cos(2*pi*i/60), TYRE+r*math.sin(2*pi*i/60)) for r in (18.3, 19.4)] for i in range(60)], w=.45)
    # roof: the long fairing over the batteries, hatches, an aerial
    S.shape([(118, HIGH), (124, 130), (132, 132), (300, 132), (308, 130), (314, HIGH)], FINE); L(*[[(x, HIGH), (x, 132)] for x in (180, 246)], [(121, 126), (311, 126)], w=HAIR); L(*[[(x, 127.5), (x+8, 127.5)] for x in range(188, 236, 11)], w=.45)
    S.shape([(352, HIGH), (355, 127), (420, 127), (424, HIGH)], FINE); L(*[[(360+i*4, 122.5), (360+i*4, 125.5)] for i in range(14)], w=HAIR); L([(70, 120.2), (66, 138)], w=HAIR); S.shape(rr(84, HIGH-.3, 104, 124, 1), HAIR)
    a, b = AD
    # the side: seams, the gutter, skirt panels
    L([(46, 115.6), (LONG-2, 116.4)], [(60, 114.4), (LONG-1, 115.2)], w=HAIR); L(*[[(x, 116), (x, HIGH)] for x in (170, 232, 294, 356, 418)], w=.45); L([(4, 47), (a, 47)], [(4.2, 45.8), (a, 45.8)], [(b, 47), (LONG, 47)], [(b, 45.8), (LONG, 45.8)], w=HAIR)
    L([(1.6, 18), (AXLES[0]-25.3, 18)], [(b, 18), (AXLES[1]-25.3, 18)], [(AXLES[1]+25.3, 18), (LONG, 18)], w=.45)
    L([(33, LOWF), (33, 45.8)], [(57, LOWF+8), (57, 45.8)], [(b+20, LOWF), (b+20, 45.8)], [(AXLES[1]+32, LOWF), (AXLES[1]+32, 45.8)], w=HAIR)
    for x in (37, 102, b+6, b+24, 412, 474): S.shape(rr(x, 39, x+6, 42, .8), HAIR); S.ring(x+1.6, 40.5, .7, .35); S.ring(x+4.4, 40.5, .7, .35)
    for x0, x1 in ((6, 30), (36, 54), (AXLES[1]+35, AXLES[1]+52)): L([(x0, 20.5), (x1, 20.5), (x1, 36.5), (x0, 36.5), (x0, 20.5)], w=.45); S.ring(x1-2, 28, .8, .35)
    # windows, and what is seen through them
    def window(P, inside=()):
        S.shape(P, FINE)
        for q in inside: L(q, w=.4, o=.75)
    def seat(x, y=50): return [smooth([(x+1, y), (x, y+4), (x+2.5, y+20), (x+5, y+22.5), (x+7.5, y+20), (x+6.5, y)], n=4), [(x+2, y+20.5), (x+2.5, y+24), (x+7, y+24), (x+7, y+20.5)], [(x-9, y+.5), (x+1, y+2)]]
    drv = [smooth([(58, 49.5), (56, 53), (60, 76), (64, 79), (68, 76), (66, 50)], n=4), smooth([(60.5, 79), (60, 84), (63.5, 86), (67, 84), (66.5, 79)], n=4), [(33, 49.5), (38, 63)], [(31, 57.5), (45, 68.5)], [(31.8, 56.6), (45.8, 67.6)], smooth([(14, 51), (22, 58), (33, 58.5), (36, 49.5)], n=4), [(78, 49.5), (78, 91)]]
    window([(8.6, 49.5)]+smooth([(9.2, 50), (12.6, 68), (17.6, 90.5)], n=5)+[(a-5, 90.5), (a-5, 49.5)], drv)
    L([(47, 49.5), (47, 90.5)], [(49, 49.5), (49, 90.5)], w=HAIR); S.shape(rr(51.5, 52, a-7.5, 88, 2.5), HAIR, fill="none"); L([(51.5, 70), (a-7.5, 70)], [(51.5, 71.2), (a-7.5, 71.2)], w=HAIR); L([(9.6, 92.6), (a-5, 92.6)], w=.45)
    w0, w1 = b+5, LONG-32; n = 3; pw = (w1-w0)/n
    for i in range(n):
        x = w0+i*pw; ins = [q for k in range(2) for q in seat(x+13+k*23, 49.8)]+[[(x, 84), (x+pw-1.5, 84)]]+([[(x+34, 84), (x+34, 49.8)]] if i != 1 else [])
        window(rr(x, 49.5, x+pw-1.5, 91, 2.5), ins); S.shape(rr(x+1.3, 50.8, x+pw-2.8, 89.7, 1.8), .35, fill="none"); L([(x+1.3, 78.5), (x+pw-2.8, 78.5)], [(x+1.3, 77.4), (x+pw-2.8, 77.4)], w=HAIR)
    S.shape(rr(LONG-27, 50, LONG-7, 91, 1.5), HAIR); L(*[[(LONG-25, 53+i*2.4), (LONG-9, 53+i*2.4)] for i in range(16)], w=.45)
    S.shape(rr(LONG-69, 21, LONG-11, 43.5, 1), FINE); L(*[[(LONG-67.5, 23+i*1.9), (LONG-12.5, 23+i*1.9)] for i in range(11)], w=.4); L([(LONG-40, 21), (LONG-40, 43.5)], w=HAIR)
    # the front seen from the side: bumper, lamp, sign, wipers, mirror
    S.shape(smooth([(8, 13), (-4, 13.4), (-6.5, 17), (-6, 26), (-3, 28), (8, 28)], n=5), FINE); L([(-6.3, 21), (8, 21)], w=.45); S.shape(smooth([(1.2, 33), (7, 32), (11, 36), (9, 42), (2.8, 43)], True, 5), HAIR); S.ring(6.2, 37.2, 2.4, .35)
    S.shape([(20.5, 99.5), (30, 108), (46, 108), (46, 97), (20, 97)], HAIR, fill="none"); S.shape(rr(66, 98, 92, 107, 1), HAIR); S.ring(56, 102.5, 3, HAIR)
    L(smooth([(19, 101), (6, 104), (-9, 99), (-11, 88)], n=6), smooth([(18, 99.5), (6, 102.4), (-7.6, 97.6), (-9.6, 88)], n=6), w=HAIR); S.shape(rr(-14.5, 64, -7, 88, 2.5), FINE); L([(-14.5, 73), (-7, 73)], w=HAIR)
    L([(4.6, 52), (13, 82)], [(3.4, 51), (4.6, 52)], w=HAIR); L([(LONG, 30), (LONG+4, 30), (LONG+4, 19), (LONG, 19)], w=FINE)
    for y in (52, 60, 68): S.shape(rr(LONG-.6, y, LONG+1.4, y+6, .6), HAIR)
    g, r = advert("bus", N, a, 0, b); top = LOWF+(b-a)*r; S.raw(advert("bus", N, a, top, b)[0]); S.shape([(a, LOWF), (b, LOWF), (b, top), (a, top)], FINE, fill="none")
    S.solid([(WL, 0), (WR, 0), (WR, -4), (WL, -4)])
    keep("bus", save(D+"/axo-bus.svg", S, N, WL-1, -5, WR+1, 272))
def bus_plan():
    """Cut under the ceiling, its nose to the left as above; the doors and the kerb are at the top."""
    S = Sheet(); L = lambda *q, w=FINE, o=1: S.line(*q, w=w, o=o); k = WIDE+14
    L([(WL, k), (WR, k)], [(WL, k+6), (WR, k+6)]); L(*[[(x, k+6), (x, k+78)] for x in range(WL+20, WR, 60)], [(WL, k+78), (WR, k+78)], w=.45, o=.6)
    for x in range(WL+6, WR-30, 118): L([(x, -26), (x+62, -26), (x+62, -30), (x, -30), (x, -26)], w=HAIR)
    for x, h, w, s in CURB: S.box(x-18, k+16, x+18, k+52, HAIR); tree_plan(S, x, k+34, w*.4, s+3, 2.9, w=.7)
    half = [(-6.5, WIDE/2), (-5.5, 22), (-2, 9), (4, 2.5), (12, 0)]; f = smooth(half, n=6); out = f+[(LONG-5, 0), (LONG, 5)]; S.shape(out+[(x, WIDE-y) for x, y in out[::-1]], OUT)
    # the walls: cut, so solid
    t = 3; inn = smooth([(-2.5, WIDE/2), (-1.5, 24), (1.5, 12), (6.5, 6), (13, t)], n=6)+[(LONG-7, t), (LONG-t, 7)]; ring = inn+[(x, WIDE-y) for x, y in inn[::-1]]
    S.shape(out+[(x, WIDE-y) for x, y in out[::-1]], OUT, 1, INK); S.shape(ring, .3)
    a, b = AD
    def glass(x0, x1, y0, y1): S.box(x0, y0, x1, y1, HAIR); L([(x0, (y0+y1)/2), (x1, (y0+y1)/2)], w=.45)
    for x0, x1 in ((14, 46), (52, a-8)): glass(x0, x1, 0, t)
    pw = (LONG-32-b-5)/3
    for i in range(3): glass(b+6+i*pw, b+3+(i+1)*pw, 0, t)
    for x0, x1 in ((66, 128), (134, 196), (256, 318), (322, 384), (388, 440)): glass(x0, x1, WIDE-t, WIDE)
    S.shape([(-6.5, 20), (-5.5, 82), (-1, 82), (-2, 20)], .1, 0); L(*[smooth([(x+1.6, 17), (x, 36), (x-.4, 51), (x, 66), (x+1.6, 85)], n=6) for x in (-5.9, -4.2, -2.4)], w=HAIR)
    for x0, x1 in ((18, 54), (204, 248)):                                                                     # the doors, two leaves folded in
        S.box(x0, WIDE-t-.4, x1, WIDE+.6, .1, 0); m = (x0+x1)/2
        for h, s in ((x0, 1), (x1, -1)): S.shape([(h, WIDE), (h+s*1.4, WIDE), (h+s*3.4, WIDE-16), (h+s*2, WIDE-16)], HAIR); L(arc(h, WIDE-1, (x1-x0)/2, 0 if s > 0 else 180, -72 if s > 0 else 252), w=.45)
    # driver, farebox, wheel housings, seats, poles, engine
    def seat(x, y, a=0, w=17.5, d=17):                                                                            # faces left at 0
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); q = lambda P: [(x+p*c-r*s, y+p*s+r*c) for p, r in P]
        S.shape(q(rr(-d/2, -w/2+.5, d/2-3, w/2-.5, 3)), HAIR); S.shape(q(rr(d/2-4, -w/2+.5, d/2, w/2-.5, 1.8)), FINE)
    seat(48, 20, 0, 20, 21); S.ring(28, 20, 9.5, FINE).ring(28, 20, 8.3, .35).ring(28, 20, 2, HAIR); L([(28, 22), (28, 28.2)], [(26.3, 19), (21, 15.5)], [(29.7, 19), (35, 15.5)], w=HAIR); S.shape(smooth([(3, 8), (2, 24), (2, 40), (14, 40), (18, 30), (17, 8)], n=5), HAIR); S.box(20, 42, 31, 53, FINE); S.box(22, 44, 29, 51, .35); S.box(60, 3, 62, 40, HAIR, 1, INK)
    for x in AXLES:
        for y0, y1 in ((t, 24), (WIDE-24, WIDE-t)): S.shape(rr(x-26, y0, x+26, y1, 2), FINE); [S.box(x-19.5, c-5.2, x+19.5, c+5.2, HAIR, .8, "none") for c in ((y0+y1)/2,)]; L([(x-26, y0), (x+26, y1)], [(x-26, y1), (x+26, y0)], w=.45, o=.7)
    for x in (124, 153, 182, 211, 240, 269, 298, 327):
        for y in (12.2, 30.2): seat(x, y)
    for x in (124, 153, 182, 266, 295, 324): 
        for y in (WIDE-12.2, WIDE-30.2): seat(x, y)
    for x in (418, 446):
        for y in (12.2, 30.2, WIDE-12.2, WIDE-30.2): seat(x, y)
    for i in range(5): seat(470, 15+i*18, 0, 17.5, 15)
    for x, y in ((72, 44), (115, 41), (197, 41), (197, 62), (254, 62), (284, 41), (340, 41), (340, 62), (404, 41), (404, 62)): S.ring(x, y, 1.1, FINE, 1, INK)
    L([(115, 44), (455, 44)], [(115, 58), (455, 58)], w=.45, o=.8); L([(110, 3), (110, 40)], [(405, 3), (405, 40)], [(405, 62), (405, 99)], w=HAIR)
    S.shape(rr(LONG-.5, 10, LONG+5, WIDE-10, 2), FINE); S.shape(smooth([(-6.5, WIDE/2-44), (-10.5, WIDE/2-30), (-12, WIDE/2), (-10.5, WIDE/2+30), (-6.5, WIDE/2+44)], n=6), FINE, fill="none")
    for s, y in ((-1, -12), (1, WIDE+4)): S.shape(rr(-15, y, -7, y+9, 2), FINE); L([(-9, y+(9 if s < 0 else 0)), (6, 3 if s < 0 else WIDE-3)], w=HAIR)
    S.box(a, -4, b, 0, FINE, 1, "#000")                                                                       # the ad on the side
    keep("bus-plan", save(D+"/axo-bus-plan.svg", S, N, WL-1, -42, WR+1, k+100))
if __name__ == "__main__": billboard(); billboard_plan(); bus(); bus_plan()
