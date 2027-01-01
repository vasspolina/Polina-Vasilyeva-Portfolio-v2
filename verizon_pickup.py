"""Verizon, the two Express Pickup lockers, sharp: panels, seams, screens and all lettering drawn over the photographs as vectors.

The photographs exist only at 775 and 846 x 966. They are enlarged twice, cleaned, their lettering taken out, and everything with an edge
is drawn at the place measured on it. The wood keeps the picture's own tone with a finer grain; street, glass and shop stay the picture.
The helmet of the sliced corners is taken again from the guidelines PDF (page 44), without the grid lines printed across the sky.

    python3 verizon_pickup.py [guidelines.pdf]     # writes pickup-day-2x.webp, pickup-night-2x.webp and, with the PDF, helmet.webp
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "assets/verizon")

def big(im, k):
    import cv2, numpy as np
    a = cv2.bilateralFilter(im, 5, 10, 2)
    a = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
    s = a + .9 * (a - cv2.GaussianBlur(a, (0, 0), 2.4)) + .5 * (a - cv2.GaussianBlur(a, (0, 0), 1.1))
    K = np.ones((5, 5), np.uint8)                                                                 # no halos: stay inside what surrounds each point
    return np.clip(s, cv2.erode(a, K), cv2.dilate(a, K))

def save(a, path):
    import numpy as np
    from PIL import Image
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)[:, :, ::-1]).save(path, quality=90, method=6)

def make(pdf=None):
    import cv2, numpy as np
    rnd = np.random.default_rng(4)
    def wipe(a, x0, x1, y0, y1):
        """Take lettering out: each row runs from what is left of it to what is right of it."""
        l = cv2.GaussianBlur(a[y0:y1, x0-6:x0].mean(1, keepdims=True), (1, 9), 0).reshape(-1, 1, 3); r = cv2.GaussianBlur(a[y0:y1, x1:x1+6].mean(1, keepdims=True), (1, 9), 0).reshape(-1, 1, 3)
        t = np.linspace(0, 1, x1 - x0)[None, :, None]; a[y0:y1, x0:x1] = l * (1 - t) + r * t + rnd.normal(0, .8, (y1 - y0, x1 - x0, 1))
    day = big(cv2.imread(f"{D}/print/pickup-day.webp"), 2); wipe(day, 124, 196, 280, 692)
    g = cv2.GaussianBlur(rnd.normal(0, 1, (1010, 790)).astype(np.float32), (0, 0), sigmaX=26, sigmaY=.62); g /= g.std()
    g[255:530, :31] = 0; g[:, :3] = 0                                                             # not on the open door
    day[456:1466, 402:1192] += (g * 5)[:, :, None] * np.array([1.15, 1, .85])
    save(day, f"{D}/print/pickup-day-2x.webp")
    night = big(cv2.imread(f"{D}/print/pickup-night.webp"), 2); wipe(night, 350, 422, 332, 754); wipe(night, 500, 824, 334, 458)
    save(night, f"{D}/print/pickup-night-2x.webp")
    if pdf:
        import fitz
        x = fitz.open(pdf).extract_image(294)["image"]; im = cv2.imdecode(np.frombuffer(x, np.uint8), 1)
        m = np.zeros(im.shape[:2], np.uint8)
        for k in range(-9, 18):
            cv2.line(m, (0, round(51 + 113.1 * k)), (922, round(51 + 113.1 * k)), 255, 4)
            for s in (1, -1): cv2.line(m, (round(95 + 105.4 * k - s * 51 * .466), 0), (round(95 + 105.4 * k + s * 737 * .466), 788), 255, 4)
        b, _, r = cv2.split(cv2.GaussianBlur(im, (0, 0), 1.5).astype(int))
        sky = cv2.erode(((b - r) > 12).astype(np.uint8) * 255, np.ones((19, 19), np.uint8))
        cut = np.zeros_like(m); cv2.fillPoly(cut, [np.array([(840, 480), (840, 625), (772, 625)])], 255)   # the slice printed on the slide: its corner is filled with the sky beside it
        im = cv2.inpaint(im, cv2.bitwise_and(m, sky), 3, cv2.INPAINT_TELEA)
        fill = im.copy()
        c = cv2.GaussianBlur(cv2.dilate(cut, np.ones((3, 3), np.uint8)), (0, 0), 1)[:, :, None] / 255
        e = im[470:617].astype(np.float32); edge = np.array([e[i, min(768 + int((146 - i) * .466), 828) - 14:min(768 + int((146 - i) * .466), 828) - 6].mean(0) for i in range(147)]); edge = cv2.GaussianBlur(edge[:, None], (1, 11), 0)
        fill[470:617, 765:] = edge
        im = (im * (1 - c) + fill * c).astype(np.uint8)[166:616, 122:831]
        a = big(im, 2); a += cv2.GaussianBlur(rnd.normal(0, 1, a.shape[:2]).astype(np.float32), (0, 0), .7)[:, :, None] * 3.2
        save(a, f"{D}/guide/helmet.webp"); print("helmet", a.shape)

R = lambda x0, y0, x1, y1, fill: f'<path fill="{fill}" d="M{x0} {y0}H{x1}V{y1}H{x0}Z"/>'
S = lambda d, c, w: f'<path d="{d}" stroke="{c}" stroke-width="{w}" fill="none"/>'
def grad(i, stops, across=False): return f'<linearGradient id="{i}" x2="{int(across)}" y2="{int(not across)}">' + "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops) + '</linearGradient>'
def wrap(r, n, x, w, label, defs, o): return f'<svg class="vp-pick" viewBox="{x} 0 1449 1932" role="img" aria-label="{label}"><defs>{defs}</defs><image href="{r}assets/verizon/print/pickup-{n}-2x.webp" width="{w}" height="1932"/>{o}</svg>'

def day(r, T, fit):
    d = grad("pd-k", ((0, "#2b2620"), (1, "#231f1a"))) + grad("pd-t", ((0, "#c9bdab"), (.5, "#d2c5b4"), (1, "#c8bcab")), True) + grad("pd-b", ((0, "#c0b3a3"), (1, "#b1a393"))) + grad("pd-n", ((0, "#d6d8da"), (.45, "#bfc1c4"), (1, "#8f9196"))) + grad("pd-p", ((0, "#403a2f"), (1, "#43392f")))
    o = R(372, 145, 1216, 203, "url(#pd-t)") + R(376, 203, 1212, 206, "#5d5144") + R(384, 206, 1204, 235, "url(#pd-t)") + S("M372 145.5H1216", "#e0d5c6", 1.5)
    o += R(410, 235, 1191, 455, "url(#pd-k)") + T(471, 334, fit("Ready when", 292), "Ready when", fill="#fff") + T(471, 386, fit("Ready when", 292), "you are.", fill="#fff")
    seam = "M600 455V721M600 970V1465M800 455V971M800 1217V1465M997 455V970M997 1217V1465M600 721H1190M406 721H433M600 969.5H1190M408 1217.5H1190"
    o += S(seam, "#4a2f12", 3.4) + S("M602.6 455V719.6M602.6 971.6V1216M602.6 1219.6V1465M802.6 455V719.6M802.6 1219.6V1465M999.6 455V719.6M999.6 723V968M999.600 1219.6V1465M602 723.5H1190M602 1220H1190", "#e2b56c", 1.2)
    # the open door and the box in it
    o += R(433, 722, 600, 971, "url(#pd-n)") + f'<path fill="#c4c6ca" d="M433 722L449 734V954L433 971Z"/><path fill="#b0b2b7" d="M600 722L584 734V954L600 971Z"/><path fill="#f4f5f6" d="M433 722H600L584 734H449Z"/><path fill="#fbfbfb" d="M433 971H600L584 956H449Z"/>' + R(465, 820, 568, 961, "#f7f4f1") + f'<path fill="#dcd9d6" d="M568 820L575 823V958L568 961Z"/>' + S("M433.5 722V971M599.5 722V971", "#6b6258", 1.4)
    # the terminal
    o += R(801, 971, 1190, 1217, "url(#pd-p)") + '<circle cx="902" cy="1032" r="4.600" fill="#0d0b09"/>' + R(1007, 1017, 1044, 1066, "#a09380") + R(875, 1110, 930, 1170, "#0c0a08") + R(879, 1113, 926, 1124, "#1d1814") + R(1059, 1017, 1148, 1170, "#fdfdfd")
    s = fit("Express", 66); o += T(1069, 1092, s, "Express", fill="#2b2723") + T(1075, 1109.500, s, "Pickup", fill="#2b2723")
    # the base
    o += R(375, 1466, 1214, 1474, "#a99f92") + R(375, 1474, 1214, 1476.5, "#3b3128") + R(375, 1476.5, 1214, 1485, "#cfc4b5") + R(373, 1485, 1215, 1490.5, "#3b3128") + R(392, 1490.5, 799, 1741, "url(#pd-b)") + R(801.5, 1490.5, 1210, 1741, "url(#pd-b)") + R(799, 1476, 801.500, 1741, "#43382d") + R(392, 1740, 1210, 1743, "#6a5d4e") + R(371, 1743, 1216, 1775.5, "#b9ac9b") + S("M371 1744H1216", "#d3c8b9", 1.5)
    o += S("M371.500 180V1743M1216.5 180V1743", "#77695a", 1.6)
    s = fit("Express Pickup", 389, True); o += f'<g transform="translate(177 680) rotate(-90)">{T(0, 0, s, "Express Pickup", True, fill="#0b0a09")}</g>'
    return wrap(r, "day", 50, 1550, "Wood and white pickup lockers at the store entrance", d, o)

def night(r, T, fit):
    d = grad("pn-c", ((0, "#2a2c2e"), (1, "#1f2022"))) + grad("pn-x", ((0, "#ff1a2e"), (.16, "#f20d24"), (.45, "#8b1c28"), (.68, "#4d2a32"), (1, "#353337"))) + grad("pn-r", ((0, "#3a0003"), (.55, "#200002"), (1, "#0a0001"))) + grad("pn-d", ((0, "#2b2e30"), (.55, "#202224"), (1, "#101112")), True)
    o = R(414, 173, 1240, 243, "url(#pn-c)") + '<path fill="#050505" d="M414 243H1240L1228 254H428Z"/><path fill="#fff" d="M427 247.500H1227L1222 251.500H432Z"/>' + S("M414 173.5H1240", "#3b3f41", 1.4)
    seam = "M452 268V1731M1204 268V1731M326.500 160V1731M1310 160V1731M452 502H1204M452 1462.500H1204M465 515H1191V1449H465ZM646 515V983M646 1216V1449M828 515V1449M1008.500 515V1449M465 749.500H1191M465 983H1191M465 1216H1191"
    o += S(seam, "#060607", 3) + S("M467 517.200H1189M467 751.700H1008M467 985.200H1191M467 1218.200H1191M454 1464.700H1202M454 504.200H1202", "#46494b", 1.1) + S("M648 517V748M648 752V981M830 517V981M830 986V1447M1010.500 517V748M1010.500 986V1447M648 1218V1447", "#3b3e40", 1)
    o += R(1010, 751, 1166, 981, "url(#pn-r)") + R(1010, 972, 1166, 981, "#2a0306") + R(1041, 827, 1137, 967, "url(#pn-x)") + '<path fill="#5e0a13" d="M1036 827H1041V967L1036 962Z"/>' + R(1010, 981, 1165, 984, "#77716f") + '<path fill="url(#pn-d)" d="M1165 759L1193 751V1004L1186 1002L1176 988H1165Z"/><path fill="#62676a" d="M1165 759L1193 751V754L1174 761Z"/>'
    o += R(501, 1022, 597, 1175, "#fcfcfc") + R(602, 1024, 635, 1073, "#6b6d6f") + "".join(f'<circle cx="{x}" cy="{y}" r="1.300" fill="#c9cbcc"/>' for x in (610, 618.5, 627) for y in (1031, 1042, 1053, 1064)) + '<circle cx="733" cy="1041" r="4.200" fill="#030303"/>' + R(706, 1115, 759, 1172, "#020202")
    s = fit("Enter your", 50, True)
    for n, y, a, b in ((1, 1051.500, "Enter your", "order"), (2, 1085, "Retrieve", "your items"), (3, 1118.500, "Shut the", "door")): o += T(508.500, y, 26, str(n), True, fill="#111") + T(535, y - 11.500, s, a, True, fill="#222") + T(535, y - .8, s, b, True, fill="#222")
    o += S("M535 1058.700H589M535 1092.500H589", "#bdbdbd", 1) + T(528, 1162.500, fit("Thank you.", 43, True), "Thank you.", True, fill="#222")
    s = fit("Ready when", 297); o += T(513, 384, s, "Ready when", fill="#fff") + T(513, 438, s, "you are.", fill="#fff")
    s = fit("Express Pickup", 404, True); o += f'<g transform="translate(404 745) rotate(-90)">{T(0, 0, s, "Express Pickup", True, fill="#fff")}</g>'
    return wrap(r, "night", 122, 1692, "Black pickup lockers outside the store at night", d, o)

if __name__ == "__main__": make(*sys.argv[1:2])
