"""Verizon, the gaming bay of the Home wall, as a line drawing in place of a 760 px render that was blurred at any size.

Seen from the front, with one vanishing point at eye height. Every position is measured on the render, at twice its pixels (1520 x 1626);
only the depths are estimated. The lettering is live, in the brand's own face. Things that are black in the shop are drawn white.
"""
import math
VX, VY, DEEP = 540, 640, .075                      # vanishing point; how much smaller the back wall is
k = lambda z: 1/(1 + DEEP*z)
P = lambda x, y, z: (VX + (x - VX)*k(z), VY + (y - VY)*k(z))
n = lambda v: f"{v:.1f}".rstrip("0").rstrip(".")
def poly(*pts, c=""): return f'<path{f" class={chr(34)}{c}{chr(34)}" if c else ""} d="M' + "L".join(f"{n(x)} {n(y)}" for x, y in pts) + 'Z"/>'
def line(*pts, c="f"): return f'<path class="{c}" d="M' + "L".join(f"{n(x)} {n(y)}" for x, y in pts) + '"/>'
def rect(x0, y0, x1, y1, r=0, c=""): return f'<rect{f" class={chr(34)}{c}{chr(34)}" if c else ""} x="{n(x0)}" y="{n(y0)}" width="{n(x1-x0)}" height="{n(y1-y0)}"{f" rx={chr(34)}{r}{chr(34)}" if r else ""}/>'
def disc(x, y, r, c="", ry=None): return f'<ellipse{f" class={chr(34)}{c}{chr(34)}" if c else ""} cx="{n(x)}" cy="{n(y)}" rx="{n(r)}" ry="{n(ry or r)}"/>'
def at(z, s): return f'<g transform="translate({n(VX*(1-k(z)))} {n(VY*(1-k(z)))}) scale({k(z):.4f})">{s}</g>'
def box(x0, y0, x1, y1, z0, z1, more=""):
    """A box standing on the shelf: its front, and whichever of its sides and top the eye sees."""
    o = ""
    if y0 > VY: o += poly(P(x0, y0, z0), P(x1, y0, z0), P(x1, y0, z1), P(x0, y0, z1))
    if x1 < VX: o += poly(P(x1, y0, z0), P(x1, y1, z0), P(x1, y1, z1), P(x1, y0, z1))
    if x0 > VX: o += poly(P(x0, y0, z0), P(x0, y1, z0), P(x0, y1, z1), P(x0, y0, z1))
    return o + at(z0, rect(x0, y0, x1, y1) + more)
def dots(c, a, b, m=9):
    """The holes of a round grille: a grid inside the circle that a and b span."""
    d = "".join(f"M{n(c[0]+(i*a[0]+j*b[0])/m)} {n(c[1]+(i*a[1]+j*b[1])/m)}h0" for i in range(-m, m+1) for j in range(-m, m+1) if math.hypot(i, j) < m - .6)
    return f'<path class="d" d="{d}"/>'
def place(x, y, s, deg=0, body=""): return f'<g transform="translate({x} {y}) rotate({deg}) scale({s})">{body}</g>'

def pad():
    """The controller from the front, 128 wide."""
    half = lambda m: (f"C{-20*m} -40 {-26*m} -45 {-37*m} -43C{-46*m} -41 {-50*m} -35 {-53*m} -25C{-60*m} -4 {-66*m} 20 {-64*m} 36C{-62*m} 49 {-50*m} 50 {-43*m} 41C{-37*m} 33 {-33*m} 23 {-22*m} 22")
    left = "M0 -40L-14 -40" + half(1) + "L0 22"
    o = f'<path d="{left}L22 22C33 23 37 33 43 41C50 50 62 49 64 36C66 20 60 -4 53 -25C50 -35 46 -41 37 -43C26 -45 20 -40 14 -40Z"/>'
    o += '<path class="f" d="M-49 -33C-42 -38 -28 -36 -16 -34H16C28 -36 42 -38 49 -33"/>'
    for x, y in ((-33, -14), (16, 6)): o += disc(x, y, 10.5) + disc(x, y, 7, "f")
    o += disc(-15, 6, 9.5, "f") + '<path class="f" d="M-17.500 -1h5v4.500h4.500v5h-4.500v4.500h-5v-4.500h-4.500v-5h4.500z"/>'
    for x, y in ((0, -8), (0, 8), (-8, 0), (8, 0)): o += disc(33 + x, -14 + y, 3.7, "f")
    return o + disc(0, -25, 5, "f") + disc(-9, -12, 2.4, "f") + disc(9, -12, 2.4, "f")

def headset():
    o = rect(730, 553, 762, 727) + box(693, 727, 803, 745, 0, .3)
    o += '<path d="M674 640V612A73 73 0 0 1 820 612V640H811V612A64 64 0 0 0 683 612V640Z"/>'
    o += '<path class="f" d="M674 606H683M811 606H820"/>'
    for s, x in ((1, 712), (-1, 782)):
        o += f'<g transform="translate({x} 664) scale({s} 1) rotate(9)">' + rect(-12, -44, 27, 44, 19) + rect(-32, -47, 10, 47, 21) + rect(-25, -36, 3, 36, 14, "f") + '</g>'
    return o + '<path d="M806 694C822 670 829 632 832 598L829 597C826 630 818 664 803 688Z"/>' + '<rect x="826" y="570" width="13" height="28" rx="6.500" transform="rotate(12 832 584)"/>'

def shelf(y, h):
    """The board: its top between the walls, and its edge."""
    return poly(P(64, y, 0), P(1010, y, 0), P(1010, y, 1), P(64, y, 1)) + rect(64, y, 1010, y + h)

def poster():
    """The red panel: remote, streaming stick, console and controller, cut by its edges as on the wall."""
    o = place(1246, 277, 1, 32, rect(-36, -106, 42, 114, 39) + rect(-39, -110, 39, 110, 39) + disc(0, -70, 25, "f") + disc(0, -70, 10, "f")
              + "".join(disc(x, y, 8.5, "f") for y in (-24, 2, 28) for x in (-17, 17)) + rect(-24, 50, -10, 64, 7, "f") + rect(10, 50, 24, 64, 7, "f"))
    o += '<path d="M1376 356L1424 281L1434 287L1388 363Z"/>' + place(1431, 266, 1, 32, rect(-13, -24, 13, 20, 3) + rect(-9, -44, 9, -24, 1))
    o += place(1340, 405, 1, -14, disc(2, 7, 70, ry=60) + disc(0, 0, 70, ry=60) + disc(0, 0, 63, "f", ry=53))
    B, S, L, D = (1380, 682), (-142, 202), (-470, -225), (-3, 66)
    add = lambda p, *q: tuple(p[i] + sum(m*v[i] for m, v in q) for i in (0, 1))
    C = add(B, (1, S)); far = add(C, (1, L))
    o += poly(B, C, add(C, (1, D)), add(B, (.8, D))) + poly(C, far, add(far, (1, D)), add(C, (1, D))) + poly(B, C, far, add(B, (1, L)))
    c = add(B, (.5, S), (.273, L)); a, b = [v*.43 for v in S], [v*.43*151/275 for v in L]
    ring = "M" + "L".join(f"{n(c[0]+a[0]*math.cos(t)+b[0]*math.sin(t))} {n(c[1]+a[1]*math.cos(t)+b[1]*math.sin(t))}" for t in (i*math.pi/48 for i in range(96))) + "Z"
    o += f'<path d="{ring}"/>' + dots(c, a, b, 13) + f'<ellipse class="f" cx="1196" cy="902" rx="11" ry="8" transform="rotate(26 1196 902)"/>'
    return o + place(1235, 1222, 2.25, 27, pad())

def svg(T, fit):
    b = lambda x, y, w, first, lines, lead: T(x, y, fit(first, w, True), lines, True, lead)
    o = rect(4, 4, 1511, 1622) + line((4, 45), (1511, 45), c="") + line((4, 14), (1511, 14))                          # the wall and its beam
    # the bay: back wall, sides, top
    A, Z = (64, 284, 1010, 1510), lambda x, y: P(x, y, 1)
    o += poly((A[0], A[1]), Z(A[0], A[1]), Z(A[0], A[3]), (A[0], A[3])) + poly((A[2], A[1]), Z(A[2], A[1]), Z(A[2], A[3]), (A[2], A[3])) + poly((A[0], A[1]), (A[2], A[1]), Z(A[2], A[1]), Z(A[0], A[1]))
    o += poly(Z(A[0], A[1]), Z(A[2], A[1]), Z(A[2], A[3]), Z(A[0], A[3]))
    o += rect(64, 45, 1010, 284) + b(124, 139, 788, "Gaming. On the network", "Gaming. On the network|built for gamers.", .985)
    o += b(122, 398, 235, "consoles and gear.", "Level up with|the best gaming|consoles and gear.", 1.05)
    o += b(127, 862, 270, "for your smart home.", "Everything you need|for your smart home.|And more.", 1.05)
    # consoles and gear
    o += shelf(745, 40)
    o += box(183, 588, 305, 745, .75, .8) + box(364, 516, 487, 745, .6, .95, disc(425.500, 590, 57) + dots((425.5, 590), (57, 0), (0, 57), 12))
    o += box(490, 509, 613, 745, .6, .95, disc(509, 526, 6.500, "f") + rect(503, 626, 508, 716, 2.500, "f"))
    o += at(.35, place(340, 701, .97, 0, pad()) + place(616, 701, .97, 0, pad()) + headset())
    # the smart home
    o += shelf(1255, 42)
    o += at(.45, '<path d="M112 1240L104 1255H242L234 1240Z"/>' + rect(78, 1130, 268, 1243, 13) + rect(92, 1143, 254, 1230, 3, "f"))
    o += box(272, 1231, 376, 1255, .35, .75) + at(.5, rect(275, 1090, 372, 1230, 36) + "".join(disc(x, 1161, 1.8, "f") for x in (312, 320, 328, 336)))
    o += box(382, 1231, 486, 1255, .35, .75) + at(.5, '<path d="M393 1219C393 1203 412 1197 434 1197S475 1203 475 1219S458 1231 434 1231S393 1232 393 1219Z"/><path class="f" d="M394 1216C402 1226 418 1228 434 1228S466 1226 474 1216"/>')
    o += box(500, 1241, 692, 1255, .35, .75) + at(.5, rect(502, 1131, 690, 1241, 5) + rect(509, 1138, 683, 1234, 1, "f")
              + f'<g text-anchor="middle">{b(596, 1170, 124, "All your entertainment.", "All your entertainment.|All in one place.", 1.08)}</g>' + "".join(rect(514 + i*42, 1207, 552 + i*42, 1229, 0, "f") for i in range(4)))
    o += box(717, 1091, 840, 1255, .75, .8)
    o += box(866, 1213, 910, 1255, .4, .6) + at(.4, rect(836, 1164, 940, 1212, 4) + "".join(f'<path class="f" d="M{888+s*d} 1174L{888+s*(d+13)} 1188L{888+s*d} 1202"/>' for s in (-1, 1) for d in (14, 23, 32))
              + "".join(f'<g transform="translate({x} 0) scale({s} 1)"><path d="M0 1161H-26C-42 1161 -47 1172 -47 1190V1212C-47 1224 -38 1228 -30 1224L-14 1215H0Z"/>' + disc(-22, 1178, 8, "f") + disc(-22, 1178, 4.5, "f") + disc(-22, 1201, 6, "f") + '</g>' for s, x in ((1, 840), (-1, 936))))
    # doorbell, camera, thermostat; the cabinets
    o += poly(P(64, 1510, 0), P(1010, 1510, 0), P(1010, 1510, 1), P(64, 1510, 1))
    o += box(253, 1343, 376, 1510, .75, .8) + "".join(box(x, 1484, x + 106, 1510, .35, .75) for x in (384, 494, 604))
    o += at(.5, rect(418, 1392, 456, 1484, 19) + disc(437, 1411, 11, "f") + disc(437, 1411, 5, "f") + rect(427, 1452, 447, 1472, 10, "f"))
    o += at(.5, '<path d="M526 1484C526 1473 536 1468 548 1468S570 1473 570 1484Z"/>' + disc(548, 1440, 29) + disc(548, 1440, 25, "f") + disc(548, 1440, 6, "f"))
    o += at(.5, '<path d="M642 1484L647 1466H667L672 1484Z"/>' + disc(657, 1442, 33) + disc(657, 1442, 26, "f") + "".join(line((657 + 20*math.cos(q), 1442 + 20*math.sin(q)), (657 + 24*math.cos(q), 1442 + 24*math.sin(q))) for q in (math.radians(135 + i*18) for i in range(16))))
    o += rect(4, 1510, 1072, 1530) + line((530, 1530), (530, 1622), c="")
    o += rect(4, 45, 64, 1510) + rect(1010, 45, 1072, 1622) + line((64, 1530), (64, 1622), c="")
    o += rect(1072, 45, 1511, 1510) + rect(1072, 1510, 1511, 1530)
    o += f'<rect x="1143" y="112" width="297" height="1330" style="fill:#e00;stroke:none"/><g clip-path="url(#vp-bay)">{poster()}</g>'
    alt = "Line drawing of the gaming bay on the store wall, seen from the front. Gaming. On the network built for gamers. Consoles, controllers and a headset on the first shelf, smart home devices on the two below, and a red panel with a remote, a console and a controller beside them."
    return f'<svg class="vp-bay" viewBox="0 0 1515 1626" role="img" aria-label="{alt}"><clipPath id="vp-bay"><path d="M1143 112H1440V1442H1143Z"/></clipPath>{o}</svg>'
