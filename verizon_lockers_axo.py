"""Verizon Express Pickup Lockers, line drawings: in the store, at the entrance, outside. One scale, in the order of the photographs.

Sizes in inches, measured on the three straight-on photographs (assets/verizon/print). The scale is set by the phone cases beside
the store locker: four doors come to about 47 in. Depth cannot be read from them and is estimated, so the page shows no ruler.
All words are the lockers' own, outlined from Verizon NHG. The accessibility sign and the screen copy are left out.

    python3 verizon_lockers_axo.py              # writes assets/verizon/print/axo-*.svg and axo.json
    import verizon_lockers_axo; verizon_lockers_axo.html("../", VER)
"""
import os, tempfile
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen
from axo import *
HERE = os.path.dirname(os.path.abspath(__file__)); S = Sheet(os.path.join(HERE, "assets/verizon/print"), "axo")
TMP = tempfile.mkdtemp(); F = {b: TTFont(f"{HERE}/fonts/VerizonNHGDS-{'Bold' if b else 'Regular'}.woff2") for b in (0, 1)}
RED = style("red", "#e00"); D, FR = 20, 20.8         # depth of the body, and of the frame around the doors
Z = (0, 0, 1)

def words(o, text, bold, first, x, y, lead, z=FR, up=False):
    """Lines of type on the front. first: the printed width of line one; x, y: its left edge and baseline; lead: baseline to baseline."""
    f = F[bold]; gs, cm, hm = f.getGlyphSet(), f.getBestCmap(), f["hmtx"]
    def run(t, y0, pen):
        a = 0
        for c in t: g = cm[ord(c)]; gs[g].draw(TransformPen(pen, (1, 0, 0, -1, a, y0))); a += hm[g][0] - f["head"].unitsPerEm*.012
    L = text.split("|"); b = BoundsPen(gs); run(L[0], 0, b); u = first/(b.bounds[2]-b.bounds[0]); x0 = b.bounds[0]
    p, q = SVGPathPen(gs), BoundsPen(gs)
    for i, t in enumerate(L): run(t, i*lead/u, p); run(t, i*lead/u, q)
    l, t, r, m = q.bounds; n = f"{TMP}/{len(os.listdir(TMP))}.svg"
    open(n, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{l} {t} {r-l} {m-t}"><path d="{p.getCommands()}"/></svg>')
    if up: return o.logo(n, (x+t*u, y+(l-x0)*u, z), (0, (r-l)*u, 0), (1, 0, 0), Z, INK)
    return o.logo(n, (x+(l-x0)*u, y-t*u, z), ((r-l)*u, 0, 0), (0, -1, 0), Z, INK)

def locker(m, body, doors, rows, top, term, open_=None):
    """m: photograph to inches. body, doors: x0, y0, x1, y1 on the photograph; term: first column and row of the terminal, two doors wide."""
    X, Y = m; (bx0, by1, bx1, by0), (x0, y1, x1, y0) = [(X(a), Y(b), X(c), Y(d)) for a, b, c, d in (body, doors)]
    cw, rh = (x1-x0)/4, (y1-y0)/rows; cell = lambda c, r: (x0+c*cw, y1-(r+1)*rh, x0+(c+1)*cw, y1-r*rh)
    sq = lambda a, b, c, d: [(a, b), (c, b), (c, d), (a, d)]
    H, items = [], []
    if open_: a, b, c, d = cell(*open_[:2]); H = [sq(a+.35, b+.35, c-.35, d-.35)]; items.append(box(bx0, by0, 0, bx1, by1, 1, name="back"))
    if open_:           # the body, then the parcel in its cell, then the front that covers the parcel's edges
        items.append(extrude(sq(bx0, by0, bx1, by1), 1, D-.04, name="body", holes=H))
        w, h = 6.7, 8.6; mid = (a+c)/2; items.append(box(mid-w/2, b+.35, D-9, mid+w/2, b+.35+h, D-3, RED, "parcel"))
    o = extrude(sq(bx0, by0, bx1, by1), D-.04 if open_ else 0, D, name="front", holes=H); items.append(o)
    # the joints: one line round every door, once
    for i in range(1, 4):
        g = [(y1, y1-term[1]*rh), (y1-(term[1]+1)*rh, y0)] if i == term[0]+1 else [(y1, y0)]
        o.line(*[[(x0+i*cw, p, D), (x0+i*cw, q, D)] for p, q in g], n=Z)
    for j in range(1, rows): o.line([(x0, y1-j*rh, D), (x1, y1-j*rh, D)], n=Z)
    f = extrude(sq(bx0, by0, bx1, by1), D, FR, name="frame", holes=[sq(x0, y0, x1, y1)]); items.append(f)
    if open_:
        s = 1 if open_[2] == "left" else -1; e = a if s > 0 else c
        items.append(box(min(e, e+s*.7), b+.1, FR, max(e, e+s*.7), d-.1, FR+cw, name="door"))
    return items, o, f, X, Y

def rect(o, m, a, b, c, d, z=D, r=0, w=FINE, fill=None):
    X, Y = m; x0, y1, x1, y0 = X(a), Y(b), X(c), Y(d); P = [(p, q, z) for p, q in rrect(x1-x0, y1-y0, r, x=(x0+x1)/2, y=(y0+y1)/2)]
    if fill: o.patch(P, Z, fill)
    else: o.line(P+P[:1], n=Z, w=w)
def lines(o, m, *segs, z=FR): X, Y = m; o.line(*[[(X(a), Y(b), z), (X(c), Y(d), z)] for a, b, c, d in segs], n=Z)

def store():
    u = 47/734; m = (lambda x: (x-524)*u, lambda y: 20+(1320-y)*u); X, Y = m
    I, o, f, *_ = locker(m, (134, 34, 916, 1632), (157, 308, 891, 1320), 4, 0, (2, 2))
    rect(f, m, 143, 62, 906, 285)                                                           # the header
    lines(f, m, (134, 1340, 916, 1340), (134, 1365, 916, 1365), (527, 1365, 527, 1600), (134, 1600, 916, 1600))
    words(f, "Express Pickup Lockers|for online orders.", 1, 647*u, X(188), Y(168), 63*u)
    words(o, "Order|online.", 0, 117*u, X(186), Y(376), 47*u, D); words(o, "Pick up|here.", 0, 144*u, X(190), Y(633), 48*u, D)
    rect(o, m, 562, 848, 671, 1030, r=.6); rect(o, m, 571, 856, 662, 1021); rect(o, m, 735, 850, 852, 1026, r=.5); rect(o, m, 766, 984, 822, 1018)
    c, y, r = X(799), Y(935), 21*u; P = [(c-r, y, D), (c, y-r, D), (c+r, y, D), (c, y+r, D)]; o.line(P+P[:1], n=Z)
    return I
def entrance():
    u = 47/394; m = (lambda x: (x-399)*u, lambda y: (918-y)*u); X, Y = m
    I, o, f, *_ = locker(m, (186, 73, 608, 888), (202, 227, 596, 733), 4, 0, (2, 2), (0, 1, "left"))
    I.append(box(X(192), 0, 0, X(602), Y(888), D-1, name="plinth"))
    rect(f, m, 205, 117, 595, 226); lines(f, m, (186, 101, 608, 101), (186, 742, 608, 742), (400, 742, 400, 871), (186, 871, 608, 871))
    words(f, "Ready when|you are.", 0, 147*u, X(235), Y(166), 27*u)
    rect(o, m, 449, 514, 453, 518); rect(o, m, 437, 555, 465, 585); rect(o, m, 503, 508, 522, 533); rect(o, m, 529, 508, 574, 585)
    words(o, "Express|Pickup", 1, 33*u, X(534), Y(547), 8.5*u, D)
    return I
def outside():
    u = 47/365; m = (lambda x: (x-414.5)*u, lambda y: (900-y)*u); X, Y = m
    I, o, f, *_ = locker(m, (163, 78, 655, 865), (232, 257, 597, 724), 4, 0, (0, 2), (3, 1, "right"))
    I.append(box(X(163), 0, 0, X(655), Y(865), FR+.8, name="plinth"))
    I.append(box(X(207), Y(127), FR, X(620), Y(85), FR+4, name="hood"))
    lines(f, m, (227, 127, 227, 865), (602, 127, 602, 865), (227, 250, 602, 250), (227, 731, 602, 731))
    words(f, "Ready when|you are.", 0, 149*u, X(256), Y(192), 27*u); words(f, "Express Pickup", 1, 203*u, X(203), Y(373), 1, up=True)
    rect(o, m, 250, 511, 298, 588); rect(o, m, 301, 513, 317, 536); rect(o, m, 364, 519, 368, 523); rect(o, m, 353, 558, 379, 586)
    words(o, "1|2|3", 1, 5*u, X(255), Y(526), 17*u, D)
    return I

SHEETS = (("store", store, "left", "Axonometric line drawing of the store locker from the front left: Express Pickup Lockers for online orders over fourteen doors and a terminal"),
          ("entrance", entrance, "right", "The entrance locker from the front right, headed Ready when you are, one door open on a red parcel"),
          ("outside", outside, "left", "The outside locker from the front left, a light over the headline, Express Pickup running up the frame, one door open on a red parcel"))
def html(r, ver):
    ratio = sum(S.N[n]["w"] for n, *_ in SHEETS)/max(S.N[n]["h"] for n, *_ in SHEETS)
    return (f'<link rel="stylesheet" href="{r}css/axo.css?v={ver}"><div class="vp-axo" tabindex="0" role="group" aria-label="The three lockers, line drawings"><div class="axo-row" style="--ratio:{ratio*1.12:.3f}">'
            + "".join(S.figure(n, alt=a, src=r+"assets/verizon/print/", ver=ver) for n, _, _, a in SHEETS) + "</div></div>")

if __name__ == "__main__":
    for n, f, s, _ in SHEETS: S.save(n, iso(5, s), f(), margin=1)
