"""The Compass billboard on its building and the glossy magazine lying open, line drawings.

Parallel projection from below and from the left, the angle of the photograph (assets/compass/guide/billboards-2000.webp). The artwork is
the vector of the 2018 style guide. Everything is measured in the units of that artwork (1556 to a side) after the photograph was squared
up on it: the gap between the boards, the bands and windows behind and the turn of the building are read there; the depth of
the boards is an estimate, and the mesh is opened to the pitch of the dashes, about four times its own. The second board is cut off
by the photograph and is drawn whole. The boards are black in the photograph, white here (the guide has both).

The magazine lies open and flat, seen from the side its photograph was taken from (guide/double-2000.webp). It is 10 7/8 inches high,
the usual trim of a glossy magazine; the width of a page follows from each ad, and its thickness is an estimate.

    python3 compass_axo.py       writes assets/compass/guide/axo-billboard.svg, axo-double.svg, axo-single.svg and axo.json
"""
import math, os
from axo import *
import compass_print
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "assets/compass/guide")
S = Sheet(D, "axo")
AZ, EL = math.radians(33), math.radians(20)
def below(k):
    s, c, q, e = math.sin(AZ), math.cos(AZ), math.sin(EL), math.cos(EL)
    v = View((c, s*q), (0, -e), (s, -c*q), k); v.v = (-s*e, -q, c*e); return v

A, GAP, DEEP, RIM = 1556, 464, 120, 14          # board, space between two, depth, frame around the artwork
P = 48.5                                        # from dash to dash
B = A+2*RIM; TOP, X1 = B+26, 3*GAP+2*B-4*RIM    # the screen ends a little above the boards
def board(x):
    b = box(x, 0, 0, x+B, B, DEEP, name="board")
    b.line([(x+RIM, RIM, DEEP), (x+B-RIM, RIM, DEEP), (x+B-RIM, B-RIM, DEEP), (x+RIM, B-RIM, DEEP), (x+RIM, RIM, DEEP)], n=(0, 0, 1))
    b.line(*[[(x, i*P, 0), (x, i*P, DEEP)] for i in range(1, int(B/P)+1)], n=(-1, 0, 0))          # its side is of the same mesh
    return b.logo(D+"/billboard-lines.svg", (x+RIM, B-RIM, DEEP), (A, 0, 0), (0, -1, 0), (0, 0, 1))
def screen(t=40):
    o = box(0, 0, -t, X1, TOP, 0, name="screen"); n = (0, 0, 1)
    o.line(*[[(0, TOP-i*P, 0), (X1, TOP-i*P, 0)] for i in range(1, int(TOP/P)+1)], *[[(i*P, 0, 0), (i*P, TOP, 0)] for i in range(1, int(X1/P)+1)], n=n)
    return o
def building():
    """White bands and dark bands of one height; in the dark ones a window, then a panel twice as wide. It starts where the screen hides it."""
    F, w, L, Z, lo, hi = 240, 147, 6*441, 620, 6, 12; o = box(-L, lo*F, -Z, 0, hi*F, 0, name="building"); f, e = (0, 0, 1), (1, 0, 0)
    for i in range(lo, hi):
        for y in (i*F, (i+.5)*F):
            if y > lo*F: o.line([(-L, y, 0), (0, y, 0)], n=f); o.line([(0, y, 0), (0, y, -Z)], n=e)
        for j in range(6): x = j*441-L; o.line(*[[(a, i*F, 0), (a, (i+.5)*F, 0)] for a in (x, x+w) if a > -L], n=f)
    return o.moved(dx=3270, dz=-220, turn=-63)
def billboard():
    open(D+"/billboard-lines.svg", "w").write(compass_print.original("billboards", False, ground=False))
    b = [board(GAP-RIM), board(2*GAP+B-3*RIM)]
    S.save("billboard", below(.36), [building(), screen()]+b)
    os.remove(D+"/billboard-lines.svg")
H, THICK = 10.875, .34
def magazine(name, key, spread):
    """Two blocks of pages meeting at the spine. The ad runs over both, or stands on the right page with the left one empty."""
    a = compass_print.json.load(open(os.path.join(HERE, "compass_outlines.json")))["ads"][key]; w = a["w"]/a["h"]*H/(2 if spread else 1)
    tmp = f"{D}/{name}-lines.svg"; open(tmp, "w").write(compass_print.original(key, False, ground=False))
    o = box(-w, 0, 0, w, THICK, H, name="magazine"); up, near, left = (0, 1, 0), (0, 0, 1), (-1, 0, 0)
    o.line([(0, THICK, 0), (0, THICK, H)], n=up, w=HAIR); o.line([(0, 0, H), (0, THICK, H)], n=near, w=HAIR)
    for i in range(1, 5): y = THICK*i/5; o.line([(-w, y, H), (w, y, H)], n=near); o.line([(-w, y, 0), (-w, y, H)], n=left)
    o.logo(tmp, (-w if spread else 0, THICK, 0), ((2 if spread else 1)*w, 0, 0), (0, 0, 1), up)
    S.save(name, iso(50), [o]); os.remove(tmp)
if __name__ == "__main__": billboard(); magazine("double", "double", True); magazine("single", "print", False)
