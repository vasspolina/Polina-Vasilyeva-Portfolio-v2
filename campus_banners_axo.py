"""The seal banners high on the street poles around Pratt, Clinton Hill: one axonometric line drawing.

    python3 campus_banners_axo.py        # writes assets/pratt/seal-street-poles.svg

Inches. The banners are 30 by 84, the proportion of the PDF's trim; poles, arms, signals and heights are typical New York ones, estimated, so no ruler.
The banners are the artwork itself, cut from the PDF by campus_banners.py; the rest is line.
"""
import base64, io
from PIL import Image
from axo import *
V = View((.93, -.2), (0, -1), (.52, .36), 1.5)                    # seen from the front left, the banners nearly face on
S = Sheet("assets/pratt/", "seal-street")
STEP, FOOT, HEAD = 236, 172, 256                                  # between poles; foot and head of the banners
PAIRS = [(3, 10), (4, 6), (7, 8), (11, 5)]                        # left and right on each pole
SIGNAL = (1, 3)                                                   # the poles that carry a traffic light
Z = -20                                                           # the poles stand behind the curb

def pole(x, tall):
    r = lambda y: 4.2-1.9*y/tall
    cuts = [44, FOOT-1.5, HEAD+1.5]
    return [box(x-9, 6, Z-9, x+9, 11, Z+9), rod((x, 11, Z), (x, 38, Z), 6.6), rod((x, 38, Z), (x, 44, Z), 6.6, r(44)), rod((x, 44, Z), (x, tall, Z), r(44), r(tall))]
def lamp(x):
    T = 336; A = [(x, T-4+26*math.sin(t*PI/2), Z+92*t) for t in [i/14 for i in range(15)]]
    head = extrude([(x+4.6*math.sin(PI*min(1, max(0, i/20)))**.6*s, Z+90+34*i/20) for s, R in ((1, range(21)), (-1, range(19, 0, -1))) for i in R], T+20, T+25, "xz")
    return pole(x, T)+[pipe(A, 1.5), head]
def light(x, y, z):
    b = box(x-6, y-40, z-5, x+6, y, z+5)
    for i in (0, 1, 2): c = [(x+px, y-7-13*i+py, z+5) for px, py in circle(4.3)]; b.line(c+c[:1], n=(0, 0, 1))
    return b
def signal(x):
    T = 330; e = Z+140; y = 292
    return pole(x, T)+[pipe([(x, y, Z+3), (x, y+7, e)], 1.7), pipe([(x, T-3, Z+3), (x, y+6, e-34)], .5), light(x, y+4, e-6), box(x-7, 104, Z+6, x+7, 120, Z+15).line([(x-4.5, 107, Z+15), (x+4.5, 107, Z+15), (x+4.5, 117, Z+15), (x-4.5, 117, Z+15), (x-4.5, 107, Z+15)], n=(0, 0, 1))]
def banner(x, side):
    a, b = sorted((x+side*5.5, x+side*35.5)); u, v = sorted((x+side*2.6, x+side*38))
    return [box(a, FOOT, Z-.3, b, HEAD, Z+.3)]+[rod((u, y, Z), (v, y, Z), .9) for y in (FOOT-1, HEAD+1)]
def art(n, x, side):
    im = Image.open(f"assets/pratt/seal-banner-{n}-640.webp").convert("RGB"); im = im.resize((480, 1344), Image.LANCZOS); f = io.BytesIO(); im.save(f, "webp", quality=88, method=6)
    a, b = sorted((x+side*5.5, x+side*35.5)); o, r, d = V((a, HEAD, Z+.3)), V((b, HEAD, Z+.3)), V((a, FOOT, Z+.3))
    m = [(r[0]-o[0])/480, (r[1]-o[1])/480, (d[0]-o[0])/1344, (d[1]-o[1])/1344, *o]
    edge = path([o, r, V((b, FOOT, Z+.3)), d])
    return f'<image width="480" height="1344" preserveAspectRatio="none" transform="matrix({" ".join(f"{t:.5f}" for t in m)})" href="data:image/webp;base64,{base64.b64encode(f.getvalue()).decode()}"/><path d="{edge}" fill="none" stroke="{INK}" stroke-width="{HAIR}"/>'

def main():
    X = [i*STEP for i in range(4)]; L, R = -80, X[-1]+110
    walk = box(L, 0, -96, R, 6, -7); curb = box(L, 0, -7, R, 6, 0)
    walk.line(*[[(x, 6, -96), (x, 6, -7)] for x in range(L+60, R, 60)], [(L, 6, -51), (R, 6, -51)], n=(0, 1, 0))
    items = [walk, curb]; over = ""
    for i, (x, (l, r)) in enumerate(zip(X, PAIRS)):
        items += (signal if i in SIGNAL else lamp)(x)+banner(x, -1)+banner(x, 1); over += art(l, x, -1)+art(r, x, 1)
    # the crossing in front of the second pole
    zebra = "".join(f'<path d="{path([V((X[1]-60, 0, z)), V((X[1]+50, 0, z)), V((X[1]+50, 0, z+13)), V((X[1]-60, 0, z+13))])}" fill="none" stroke="{INK}" stroke-width="{FINE}"/>' for z in range(22, 140, 27))
    S.save("poles", V, items, under=zebra, over=over)

if __name__ == "__main__": main()
