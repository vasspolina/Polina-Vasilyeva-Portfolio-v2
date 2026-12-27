"""Verizon packaging, line drawings: the family on a ruled floor, and the iPhone 12 Pro pack taken apart.

Sizes in inches. No pack size is written down anywhere: faces keep the proportions measured in verizon_packs.py, the scale comes
from the devices inside (iPhone 12 Pro, Galaxy Tab S7), the depths from the shelf photograph. So the page shows no ruler.
The logo and the mark are the vectors of the design guidelines (logo_vectors.py, verizon_guide.py).

    python3 verizon_axo.py                      # writes assets/verizon/guide/axo-*.svg and axo.json
    import verizon_axo; verizon_axo.html("../", VER)
"""
import json, math, os
from axo import *
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "assets/verizon/guide")
S = Sheet(D, "axo")
NAMES = {1: "Case and Screen Protector", 2: "Phone Case", 3: "Screen Protector", 4: "Wall Charger, USB-C Fast Charge", 5: "Apple Watch",
         6: "Wall Charger, Dual USB Ports", 7: "Charging Pads", 8: "iPhone 12 Pro"}      # as printed on the packs

def art():
    """The brand's own vectors as two small files, for the faces."""
    from verizon_guide import LCK, NEW
    o = json.load(open(os.path.join(HERE, "verizon_outlines.json")))["logo"]; w, h = o["cx"]+292, o["h"]+49.8
    open(D+"/check.svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 484 567"><path fill="#e00" d="{NEW}"/></svg>')
    open(D+"/logo.svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:g} {h:g}"><path fill="#000" fill-rule="evenodd" transform="translate(0 49.8)" d="{o["d"]}"/><path fill="#e00" transform="translate({o["cx"]} 0) scale({292/484:.4f})" d="{LCK}"/></svg>')

def hang(w, h, x, y0, d0, d1, plane, name):
    """The tab a pack hangs by, with its triangular opening. Drawn upright from (x, y0)."""
    r = .12; q = lambda cx, cy, t: [(cx+r*math.cos(t+i*PI/8), cy+r*math.sin(t+i*PI/8)) for i in range(5)]
    P = [(-w/2, 0), (w/2, 0)]+q(w/2-r, h-r, 0)+q(-w/2+r, h-r, PI/2)
    H = [(-w*.3, h*.3), (w*.3, h*.3), (w*.3, h*.38), (w*.05, h*.72), (-w*.05, h*.72), (-w*.3, h*.38)]
    f = (lambda p: (x+p[0], y0+p[1])) if plane == "xy" else (lambda p: (y0+p[1], x+p[0]))
    return extrude([f(p) for p in P], d0, d1, plane, name=name, holes=[[f(p) for p in H]])

u = 146.7/25.4/750                 # the phone is printed life size on its pack: 750 units are the 146.7 mm of an iPhone 12 Pro
L, B, H = 900*u, 510*u, 1.32       # length, breadth, depth
def standing():
    o = box(-B/2, 0, -H/2, B/2, L, H/2, name="phone").logo(D+"/logo.svg", (-B/2+314*u, L-36*u, H/2), (184*u, 0, 0), (0, -1, 0), (0, 0, 1))
    return [o, hang(1.5, .9, 0, L, H*.3-.02, H*.3+.02, "xy", "phone tab")]

# ---------- the family ----------
s = 11.2/490                       # inches to a unit of the photograph: a Galaxy Tab S7 in its folio just fits its pack
SMALL, T65 = 188*s, math.tan(65*PI/180)
PACKS = {                          # height, width / height, depth, hangs?, mark: x, y, height in 900ths of the pack
    "case": (349*s, 471/900, .5, 1, (18, 22, 71)), "sp": (330*s, 396/900, .5, 1, (14, 22, 66)), "tab": (490*s, 541/900, .9, 0, (12, 14, 66)),
    "usbc": (SMALL, 895/900, 1.85, 0, (33, 42, 98)), "pads": (SMALL, 895/900, 1.5, 1, (33, 42, 98)), "dual": (SMALL, 481/900, 1.9, 1, (35, 43, 98)), "watch": (SMALL, 481/900, 1.9, 0, (33, 45, 98))}
def pack(k):
    h, w, d, tab, (mx, my, mh) = PACKS[k]; w *= h; u = h/900; b = box(-w/2, 0, -d/2, w/2, h, d/2, name=k)
    b.logo(D+"/check.svg", (-w/2+mx*u, h-my*u, d/2), (mh*u*484/567, 0, 0), (0, -1, 0), (0, 0, 1))
    c = min(d*.47, .85); b.line([(-w/2, c*T65, -d/2), (-w/2, 0, -d/2+c)], n=(-1, 0, 0))           # the corner cut at 65 degrees
    if not tab: b.line([(-w*.3, h, 0), (w*.3, h, 0)], n=(0, 1, 0)); return [b]                     # the slot the tab folds into
    return [b, hang(1.7 if w > 2 else 1.5, .85, 0, h, -.02, .02, "xy", k+" tab")]
AT = {"tab": (7, 4, 24), "case": (16.5, 3, 32), "sp": (25, 2, -20), "usbc": (33, 0, 28), "watch": (3.5, 12, 30), "dual": (13, 11.5, 18), "pads": (22, 12, -26), "phone": (32.5, 13, -20)}
NUM = {"tab": (11, 5), "case": (19, 3), "sp": (23, 3), "usbc": (35, 1), "watch": (5, 15), "dual": (15, 15), "pads": (25, 15), "phone": (35, 15)}      # the middle of a square
def family():
    V = plan_up(27); F = [i for k, (x, z, t) in AT.items() for i in group(standing() if k == "phone" else pack(k), dx=x, dz=z, turn=t)]
    S.save("family", V, F, under=grid(V, 0, 38, -10, 16, 2), marks=[(n+1, (NUM[k][0], 0, NUM[k][1]), (0, 0)) for n, k in enumerate(AT)], margin=1)

# ---------- the phone pack ----------
t = .06; l, b = L-.04, B-.04       # the tray slips inside
def lie(r, w, d, y0, y1, name): return extrude([(y, x) for x, y in rrect(w, d, r)], y0, y1, "xz", name=name)
def base(y):          # one folded piece, so no joints
    r = lambda q: [(-l/2+q, -b/2+q), (l/2-q, -b/2+q), (l/2-q, b/2-q), (-l/2+q, b/2-q)]
    return [tray(r(0), r(t), y, y+H-t, t, name="tray")]
def phone(y):
    p = lie(.42, 71.5/25.4, 146.7/25.4, y, y+7.4/25.4, "phone"); T = y+7.4/25.4; m = .1
    scr = [(a, T, c) for c, a in rrect(71.5/25.4-2*m, 146.7/25.4-2*m, .34)]; e = 146.7/50.8-m
    return [p.line(scr+scr[:1], [(e, T, -.7), (e-.2, T, -.62), (e-.2, T, .62), (e, T, .7)], n=(0, 1, 0))]
def panel(y):
    a, c = l/2-t-.01, b/2-t-.01; r = 40*u; x0 = -l/2+(912-798)*u
    P = [(-a, -c), (a, -c), (a, c)]+[(x0+r*math.cos(i*PI/12), c-r*math.sin(i*PI/12)) for i in range(13)]+[(-a, c)]
    return [extrude(P, y, y+.04, "xz", name="panel", holes=[[(a-26*u, -97*u), (a-13*u, -97*u), (a-13*u, 97*u), (a-26*u, 97*u)]])]
def card(y):
    w, h = 430*u, 704*u; o = box(-h/2, y, -w/2, h/2, y+.02, w/2, name="card")
    return [o.logo(D+"/check.svg", (h/2-34*u, y+.02, -w/2+352*u), (0, 0, 52*u*484/567), (-1, 0, 0), (0, 1, 0))]
def shell(y):
    o = box(-L/2, y, -B/2, L/2, y+H, B/2, name="pack")
    o.logo(D+"/logo.svg", (L/2-36*u, y+H, -B/2+314*u), (0, 0, 184*u), (-1, 0, 0), (0, 1, 0))
    return [o, hang(1.5, .9, 0, L/2, y+H*.8, y+H*.8+.04, "xz", "tab")]
def exploded():
    V = iso(46); Y = dict(tray=0, phone=3.2, card=5.9, panel=8.1, shell=11)
    E_ = base(0)+phone(Y["phone"])+card(Y["card"])+panel(Y["panel"])+shell(Y["shell"])
    S.save("exploded", V, E_, under=dashes(V, *[[(x, H-t, z), (x, Y["shell"], z)] for x, z in ((-l/2, -b/2), (l/2, -b/2), (l/2, b/2))]),
           over=dashes(V, [(-l/2, H-t, b/2), (-l/2, Y["phone"]+.25*(l-146.7/25.4+b-71.5/25.4)+.12, b/2)]))

def html(r, ver):
    f = lambda n, alt: S.figure(n, alt=alt, src=r+"assets/verizon/guide/", ver=ver)
    return (f'<link rel="stylesheet" href="{r}css/axo.css?v={ver}"><div class="vg-axo-all"><div class="axo-row vg-axo"><div class="vg-axo-map" tabindex="0" role="group" aria-label="Packs on a ruled floor, scroll sideways">'
            + f("family", "Axonometric line drawing of eight Verizon packs standing on a ruled floor, each with its red checkmark or logo")
            + '</div>' + f("exploded", "The iPhone 12 Pro pack taken apart, from the top: pack, inner panel, card, phone and tray") + '</div>' + key(NAMES) + '</div>')

if __name__ == "__main__": art(); family(); exploded()
