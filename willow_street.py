"""Willow and Wu outdoors: a bus stop and three poster stands, seen straight from the front. White lines on the black page.

Each one is traced from the front view photograph of a real display and keeps its proportions (Yellow Images mockups: bus stop 71597,
two post stand 42775, tube stand 42621, stand on one pole 17478). Only the frames are fitted to the posters' own format, the A series.
Few lines on purpose: no street, no people, no signs, no texture, and no words beside them.

    python3 willow_street.py       writes willow_street.json, which identity_guides.py reads
"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); K = 3508/2480        # the sheet, height to width
f = lambda v: f"{v:.2f}".rstrip("0").rstrip(".")
def poly(*p): return '<path class="wf" d="M' + "L".join(f"{f(x)} {f(y)}" for x, y in p) + 'Z"/>'
def box(x0, y0, x1, y1): return poly((x0, y0), (x1, y0), (x1, y1), (x0, y1))
def tube(x0, y0, x1, y1, r): return f'<rect class="wf" x="{f(x0)}" y="{f(y0)}" width="{f(x1-x0)}" height="{f(y1-y0)}" rx="{r}"/>'
def foot(cx, cy, rx, ry): return f'<ellipse class="wf" cx="{f(cx)}" cy="{f(cy)}" rx="{f(rx)}" ry="{f(ry)}"/>'
def line(x0, y0, x1, y1): return f'<path d="M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}"/>'
def sheet(name, x, y, w): return f'<image href="{{r}}assets/willow-and-wu/{name}-1200.webp" x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(w*K)}" preserveAspectRatio="none"/>'
def panel(name, x, y, w, m): return box(x-m, y-m, x+w+m, y+w*K+m) + sheet(name, x, y, w)
def svg(w, h, label, *parts): return {"w": w, "h": h, "svg": f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{label}" fill="none" stroke="currentColor" stroke-linejoin="round" stroke-linecap="round">{"".join(parts)}</svg>'}

def stop():
    """Glass roof tipped to the front, three posts, a lit poster between the first two, a second one on the glass, a bench."""
    G = 1232; back = [line(815, 900, 1765, 900), line(815, 920, 1765, 920), line(815, 1160, 1765, 1160), line(815, 1180, 1765, 1180)]
    return svg(1950, 1290, "Bus stop seen from the front with two Willow and Wu posters, line drawing",
        line(0, G, 1950, G), *back,
        poly((127, 315), (170, 318), (178, 1190), (135, 1215)), poly((1823, 315), (1780, 318), (1772, 1190), (1815, 1215)),
        panel("series-desk", 860, 352, 351, 10), line(880, 296, 880, 342), line(1191, 296, 1191, 342),
        box(1250, 1058, 1765, 1092), line(1250, 920, 1250, 1058),
        *[box(x, 296, x+35, G) for x in (160, 781, 1755)],
        panel("poster", 240, 376, 496, 28), box(212, 376+496*K+28, 764, 1160),
        poly((55, 112), (1895, 112), (1812, 270), (138, 270)), box(138, 270, 1812, 296))

GW, GH, GY = 340, 480, 462                                             # the three stands: one scale, one ground
def posts():
    o = 5; y = GY-414; w = 193; x = (330-w)/2
    P = [poly((30+o, y+35), (49+o, y+25), (49+o, GY), (30+o, GY)), poly((300+o, y+35), (281+o, y+25), (281+o, GY), (300+o, GY))]
    bars = [box(a+o, y+b, c+o, y+b+18) for b in (50, 290) for a, c in ((49, x-12), (x+w+12, 281))]
    return svg(GW, GH, "Poster stand on two posts with the Willow and Wu poster of the woman and her camera, line drawing",
        line(0, GY, GW, GY), *[foot(c+o, GY, 25, 5) for c in (39.5, 290.5)], *P, *bars, panel("series-girl", x+o, y+37, w, 12))
def frame():
    o = -45; y = GY-470
    return svg(GW, GH, "Poster stand of one bent tube with the Willow and Wu poster of the two at the desk, line drawing",
        line(0, GY, GW, GY), tube(100+o, y+67, 330+o, GY, 30), tube(110+o, y+77, 320+o, GY-10, 21), box(108+o, y+397, 322+o, y+430), panel("series-desk", 120.5+o, y+122, 189, 12.5))
def pole():
    o = -33; y = GY-470; w = 189; x = 139
    return svg(GW, GH, "Poster sign on one pole with the Willow and Wu poster of the man at his desk, line drawing",
        line(0, GY, GW, GY), foot(111.5+o, GY, 19, 5), box(103+o, y+60, 120+o, GY), box(99+o, y+56, 124+o, y+60),
        *[box(120+o, y+b, 127+o, y+b+8) for b in (92, 320)], poly((120+o, y+80+w*K+12), (x+w+8+o, y+80+w*K+12), (x+w+8+o, y+367), (120+o, y+378)), panel("series-man", x+o, y+80, w, 12))

if __name__ == "__main__":
    json.dump({k.__name__: k() for k in (stop, posts, frame, pole)}, open(os.path.join(HERE, "willow_street.json"), "w"))
