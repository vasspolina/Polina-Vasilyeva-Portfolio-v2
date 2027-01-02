"""Willow and Wu outside and in the hand: a stand on two posts, a phone, a stand on one pole. White lines on the black page.

The stands are built with the drawing engine (axo.py) in centimetres and turned a little towards the phone, in parallel projection;
the phone is flat, straight from the front. Proportions of the stands come from front view photographs of real ones (Yellow Images
mockups: two post stand 42775, stand on one pole 17478), set to an A0 poster; depths, plates and fixings are estimated. The phone is
71.5 by 149.6 mm. No street, no people, no words beside them.

    python3 willow_street.py       writes assets/willow-and-wu/phone-*.webp and willow_street.json, which identity_guides.py reads
"""
import json, math, os, re
from axo import *
from axo import _n
HERE = os.path.dirname(os.path.abspath(__file__)); A = "{r}assets/willow-and-wu/"
NIGHT = style("night", "#000", "#fff"); PW, PH = 84.1, 118.9             # A0

def turned_view(k, side, yaw=27, pitch=13):
    c, s, p, q = (f(math.radians(t)) for t in (yaw, pitch) for f in (math.cos, math.sin)); m = 1 if side == "left" else -1
    return View((c, -s*q*m), (0, -p), (s*m, c*q), k)
def rect(x0, y0, x1, y1, z): return [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), (x0, y0, z)]
def cabinet(x, y, d=11, m=6.2):
    """A flat case with a hinged door: body, door with its glass opening and mitred corners, hinges, lock. x: its middle, y: its underside."""
    w, h = PW/2+m, PH+2*m; f = (0, 0, 1); z = d/2; R = lambda r, a, b: extrude(rrect(2*(w-r), h-2*r, 1.6, 6, x, y+h/2), a, b, "xy", NIGHT)
    body = R(.5, -z, z-2.6); body.name = "body"
    door = R(0, z-2.4, z); door.name = "door"; o = m-1.5
    door.line(rect(x-w+o, y+o, x+w-o, y+h-o, z), n=f, w=HAIR)
    door.line(*[[(x+a*(w-.5), y+h/2+b*(h/2-.5), z), (x+a*(w-o), y+h/2+b*(h/2-o), z)] for a in (-1, 1) for b in (-1, 1)], n=f)
    lock = rod((x, y+o/2, z), (x, y+o/2, z+.5), .9, cls=NIGHT, name="lock", n=24)
    hinges = [rod((x+a-5, y+h+.75, z-2.5), (x+a+5, y+h+.75, z-2.5), .75, cls=NIGHT, name="hinge", n=20) for a in (-w*.62, w*.62)]
    return [body, door, lock]+hinges, (x-PW/2, y+m, z), h
def sheet(V, name, at, alt=""):
    """The poster on its plane: parallel projection keeps it exact with one matrix."""
    x, y, z = at; a, b, c = V((x, y+PH, z)), V((x+PW, y+PH, z)), V((x, y, z))
    return f'<image width="1000" height="{_n(1000*PH/PW)}" preserveAspectRatio="none" transform="matrix({" ".join(f"{t:.6f}" for t in ((b[0]-a[0])/1000, (b[1]-a[1])/1000, (c[0]-a[0])/(1000*PH/PW), (c[1]-a[1])/(1000*PH/PW), a[0], a[1]))})" href="{A}{name}-1200.webp"/>'
def nut(x, y, z): return [rod((x, y, z), (x, y+.9, z), 1.3, cls=NIGHT, name="nut", n=6), rod((x, y+.9, z), (x, y+1.9, z), .6, cls=NIGHT, name="bolt", n=16)]
def out(V, items, pic, label):
    P = [V(p) for it in items for p in it.V]; x0, y0 = min(p[0] for p in P)-3, min(p[1] for p in P)-3; w, h = max(p[0] for p in P)+3-x0, max(p[1] for p in P)+3-y0
    s = draw(V, items)+pic; s = s.replace('fill="#000"', 'class="wf"').replace('stroke="#fff"', 'stroke="currentColor"')
    return {"w": round(w), "h": round(h), "svg": f'<svg viewBox="{_n(x0)} {_n(y0)} {_n(w)} {_n(h)}" role="img" aria-label="{label}" fill="none" stroke-linejoin="round" stroke-linecap="round">{s}</svg>'}

K = 2.9
def posts():
    V = turned_view(K, "left"); case, at, h = cabinet(0, 42); w = PW/2+6.2; px = w+4.6+4; top = 42+h+7; I = list(case)
    for s in (-1, 1):
        x = s*px
        I += [box(x-10, 0, -10, x+10, 1.2, 10, NIGHT, "plate"), extrude(rrect(8, 8, 1.2, 5, x, 0), 1.2, top, "xz", NIGHT, "post"), extrude(rrect(9, 9, 1.5, 5, x, 0), top, top+1.2, "xz", NIGHT, "cap")]
        I += [n for a in (-7.4, 7.4) for b in (-7.4, 7.4) for n in nut(x+a, 1.2, b)]
        for y in (42+13, 42+h-21): I.append(box(min(s*(w-.5), s*(px-4)), y, -2, max(s*(w-.5), s*(px-4)), y+8, 1.5, NIGHT, "arm"))
    return out(V, I, sheet(V, "series-girl", at), "Poster stand on two posts with the Willow and Wu poster of the woman and her camera, line drawing")
def pole():
    V = turned_view(K, "right"); w = PW/2+6.2; case, at, h = cabinet(0, 52); x = -w-4.5-4.2; top = 52+h+9; I = list(case)
    I += turned([(13, 0), (13, 1.4)], NIGHT, "flange", x)+[rod((x, 1.4, 0), (x, top, 0), 4.2, cls=NIGHT, name="pole")]+turned([(4.9, top), (4.9, top+1.4)], NIGHT, "cap", x)
    I += [n for i in range(6) for n in nut(x+9.6*math.cos(i*PI/3+.3), 1.4, 9.6*math.sin(i*PI/3+.3))]
    I = [i for i in I if i.name != "pole"]; ys = (52+12, 52+h-20); cuts = [1.4, ys[0], ys[0]+8, ys[1], ys[1]+8, top]
    I += [rod((x, a, 0), (x, b, 0), 4.2, cls=NIGHT, name="pole") for a, b in zip(cuts[::2], cuts[1::2])]           # the pole runs on between its two clamps
    for y in ys: I += turned([(5.1, y), (5.1, y+8)], NIGHT, "clamp", x)+[box(x+5.1, y+1, -2, -w+.5, y+7, 1.5, NIGHT, "arm")]
    return out(V, I, sheet(V, "series-man", at), "Poster sign on one pole with the Willow and Wu poster of the man at his desk, line drawing")

SW, SH = 1206, 2622                                                      # the screen, in its own pixels
def screen():
    """The main poster's order on a phone: still, title, still, credits, with its margins."""
    import willow_series as S; from PIL import Image
    im = Image.new("RGB", (SW, SH), "white"); z = SW/S.W; m = round(S.PX*z); w = SW-2*m; g = 190; tw = S.TW*z*1.12; th = tw*556.8/884.9; c = S.MAIN.crop(S.CREDITS); q = w/S.PW; c = c.resize((round(c.width*q), round(c.height*q)), Image.LANCZOS)
    y = 300; h = round(w/1.439); S.still(im, S.DESK, m, y, w, h, .5); y += h+g; S.title(im, (SW-tw)/2, y, tw); y = round(y+th+g)
    b = SH-290-c.height; S.still(im, S.TUNNEL, m, y, w, b-round(34*q)-y, .5, .85); im.paste(c, (m-round(16*q), b))
    for v in (600, 1206): im.resize((v, round(SH*v/SW)), Image.LANCZOS).save(os.path.join(S.D, f"phone-{v}.webp"), quality=88, method=6)
def squircle(x, y, w, h, r, e=2.5, n=14):
    """Corners that start slowly, as on the real one."""
    P = []; r *= 1.18
    for cx, cy, t0 in ((x+w-r, y+r, -90), (x+w-r, y+h-r, 0), (x+r, y+h-r, 90), (x+r, y+r, 180)):
        for i in range(n+1):
            t = math.radians(t0+90*i/n); c, s = math.cos(t), math.sin(t); P.append((cx+r*math.copysign(abs(c)**(2/e), c), cy+r*math.copysign(abs(s)**(2/e), s)))
    return path(P)
def phone():
    k = 4.0; u = lambda v: v*k; w, h = 71.5, 149.6; L = lambda d, c="wl", sw=HAIR: f'<path class="{c}" stroke="currentColor" stroke-width="{sw}" d="{d}"/>'
    bar = lambda x, y, l: L(path([(u(x), u(y)), (u(x+.75), u(y)), (u(x+.75), u(y+l)), (u(x), u(y+l))]), "wb")
    b = 2.7; sw, sh = w-2*b, h-2*b
    s = "".join(bar(-.65, y, l) for y, l in ((31.5, 7.2), (44.5, 11), (58.5, 11)))+bar(w-.1, 50, 18)
    s += L(squircle(0, 0, u(w), u(h), u(11.6)), "wb")+L(squircle(u(.9), u(.9), u(w-1.8), u(h-1.8), u(10.8)), sw=FINE)
    s += f'<clipPath id="wi-scr"><path d="{squircle(u(b), u(b), u(sw), u(sh), u(9.1))}"/></clipPath><image x="{_n(u(b))}" y="{_n(u(b))}" width="{_n(u(sw))}" height="{_n(u(sh))}" preserveAspectRatio="xMidYMid slice" clip-path="url(#wi-scr)" href="{A}phone-1206.webp"/>'
    iw, ih = 20.5, 5.9; s += f'<rect x="{_n(u((w-iw)/2))}" y="{_n(u(b+2.3))}" width="{_n(u(iw))}" height="{_n(u(ih))}" rx="{_n(u(ih/2))}" fill="#000"/><rect x="{_n(u((w-23)/2))}" y="{_n(u(h-b-2.6))}" width="{_n(u(23))}" height="{_n(u(.85))}" rx="{_n(u(.42))}" fill="#000"/>'
    return {"w": round(u(w+2)), "h": round(u(h))+4, "svg": f'<svg viewBox="{_n(-u(1))} -2 {_n(u(w+2))} {_n(u(h)+4)}" role="img" aria-label="Phone from the front, on its screen the two at the desk, the title, the two in the tunnel and the credits" fill="none" stroke-linejoin="round" stroke-linecap="round">{s}</svg>'}

if __name__ == "__main__":
    screen(); J = {f.__name__: f() for f in (posts, phone, pole)}; print({k: (v["w"], v["h"], len(v["svg"])//1024) for k, v in J.items()})
    json.dump(J, open(os.path.join(HERE, "willow_street.json"), "w"))
