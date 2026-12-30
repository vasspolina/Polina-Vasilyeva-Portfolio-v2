"""Verizon, the storefront with the pickup locker, sharp: the front of the shop is redrawn over the render as vectors.

The render exists only as an enlargement (assets/verizon/store/ng-front.webp, 2400 x 1151), so its lettering and edges were soft at any size.
Panels, canopy, columns, window frames, doors, locker, sign, screens and all lettering are drawn here at the places measured on it, in the
colours sampled from it; the logo is the brand's own. The shop behind the glass, the brick and the pavement stay the picture, sharpened a little.

    python3 verizon_front.py        # writes ng-front-clear.webp and verizon_front.json, the sampled colours
"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "assets/verizon/store")
W, H = 2400, 1151
# name: x range and y range to sample, where the plane runs from and to
PLANES = {"fascia": ((600, 900), (106, 326), 8), "lip": ((600, 1800), (335, 353), 2), "soffit": ((600, 1800), (360, 412), 4), "left": ((180, 236), (398, 980), 10), "leftin": ((262, 290), (425, 960), 10),
          "right": ((2180, 2300), (398, 980), 10), "rightin": ((2148, 2160), (425, 960), 10), "top": ((1870, 2080), (426, 555), 4), "locker": ((2074, 2094), (576, 945), 8), "frame": ((1590, 1596), (440, 940), 8)}

def make():
    import cv2, numpy as np
    im = cv2.imread(os.path.join(D, "ng-front.webp")); out = {}
    for n, ((x0, x1), (y0, y1), k) in PLANES.items():
        e = np.linspace(y0, y1, k + 1).astype(int)
        out[n] = [[int((a + b) / 2), "#%02x%02x%02x" % tuple(int(v) for v in np.median(im[a:b, x0:x1].reshape(-1, 3), axis=0)[::-1])] for a, b in zip(e, e[1:])]
    json.dump(out, open(os.path.join(HERE, "verizon_front.json"), "w"))
    a = cv2.bilateralFilter(im, 5, 14, 3).astype(np.float32)                                      # the block noise first, then the edges
    a = a + .9 * (a - cv2.GaussianBlur(a, (0, 0), 2.2)) + .35 * (a - cv2.GaussianBlur(a, (0, 0), .9))
    a = np.clip(a, 0, 255).astype(np.uint8)
    from PIL import Image
    p = Image.fromarray(a[:, :, ::-1]); p.save(os.path.join(D, "ng-front-clear.webp"), quality=88, method=6)

def svg(r, T, fit, vg):
    C = json.load(open(os.path.join(HERE, "verizon_front.json"))); ys = {n: (v[0][0], v[-1][0]) for n, v in C.items()}
    defs = "".join(f'<linearGradient id="vf-{n}" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="{ys[n][0]}" y2="{ys[n][1]}">' + "".join(f'<stop offset="{(y - ys[n][0]) / (ys[n][1] - ys[n][0]):.3f}" stop-color="{c}"/>' for y, c in v) + '</linearGradient>' for n, v in C.items())
    defs += '<linearGradient id="vf-w" x2="0" y2="1"><stop stop-color="#fefefe"/><stop offset="1" stop-color="#fefefe"/></linearGradient>'
    P = lambda pts, fill, more="": f'<path fill="{fill}" d="M{"L".join(f"{x} {y}" for x, y in pts)}Z" {more}/>'
    R = lambda x0, y0, x1, y1, fill: f'<path fill="{fill}" d="M{x0} {y0}H{x1}V{y1}H{x0}Z"/>'
    g = lambda n: f"url(#vf-{n})"
    LINE, EDGE = "#2a2726", "#1b1b1d"
    o = R(97, 101, 2312, 332, g("fascia")) + "".join(R(x - 1.6, 101, x + 1.6, 331, LINE) for x in (481, 960.5, 1437, 1904.5))
    o += R(97, 331, 2312, 416, g("soffit")) + P([(101, 331), (2307, 331), (2296, 357), (120, 357), (110, 351)], g("lip")) + P([(198, 378), (2208, 378), (2195, 383.5), (209, 383.5)], "#fff")
    o += P([(97, 392), (244, 392), (244, 986), (97, 986)], g("left")) + P([(244, 394), (303, 415), (303, 969), (244, 986)], g("leftin")) + P([(2101, 415), (2163, 394), (2163, 986), (2101, 969)], g("rightin")) + R(2163, 392, 2312, 986, g("right"))
    o += "".join(f'<path d="{d}" stroke="{LINE}" stroke-width="1.6" fill="none"/>' for d in ("M97 392H244L303 415M97 691H244", "M2312 392H2163L2101 415M2163 691H2312"))
    # the frame: verticals, transom, head and sill, then the doors
    def bar(x0, y0, x1, y1):
        up = y1 - y0 > x1 - x0; e = 2.2
        return R(x0, y0, x1, y1, g("frame") if up else "#45464a") + (R(x0, y0, x0 + e, y1, EDGE) + R(x1 - e, y0, x1, y1, EDGE) if up else R(x0, y0, x1, y0 + e, EDGE) + R(x0, y1 - e, x1, y1, EDGE))
    o += R(1851, 424, 2101, 562, g("top")) + R(1851, 568, 2101, 954, g("locker"))
    o += "".join(bar(*b) for b in ((303, 415, 325, 969), (556, 415, 571, 969), (809, 415, 820.5, 969), (1059, 415, 1067.5, 566), (1340, 415, 1348, 566), (1587, 415, 1599, 969), (1838, 415, 1852, 969), (1060, 566, 1078, 969), (1195, 566, 1218, 969), (1335, 566, 1348, 969)))
    o += bar(303, 561, 2101, 570) + R(1060, 566, 1348, 579, "#45464a") + R(1078, 577, 1195, 579, EDGE) + R(1218, 577, 1335, 579, EDGE) + R(303, 413, 2103, 425, "#242426") + R(303, 950, 2103, 970, "#242426") + R(2098, 413, 2103, 970, EDGE)
    # the locker
    o += '<g fill="none" stroke="#34322f" stroke-width="1.300"><path d="M1887 570V950M2068 570V950M1935 665V777M1978 665V888M2021 665V888M1935 831V888M1890 722H2021M1978 776H2021M1890 831H2021"/><path d="M1889 664H2067V888H1889Z" stroke="#77736d"/></g>'
    o += R(1891, 777, 1978, 831, "#1f1d1c") + R(1902, 787, 1921.5, 821.5, "#f3f3f5") + R(1924, 788, 1932.5, 798.5, "#dcdcde") + R(1950, 809, 1961, 811, "#4b4846") + "".join(R(1904.5, y, 1904.5 + w, y + 1, "#9a9a9e") for y, w in ((790, 13), (793, 10), (798, 14), (801, 9), (806, 12), (809, 14), (817, 9)))
    o += T(1891, 650, fit("Express Pickup Locker", 173.500, True), "Express Pickup Locker", True, fill="#fff") + T(1896, 678, 10.4, "Order|online.", True, .97, fill="#eceae7") + T(1896, 734, 10.4, "Pick up|here.", True, .97, fill="#eceae7")
    s = fit("Pickup", 189, True)
    o += f'<g transform="translate(2141 825) rotate(-90) scale(1 {28 / (.716 * s):.3f})">{T(0, 0, s, "Pickup", True, fill="#dbd9d4")}</g>'
    # the blade sign
    o += P([(97, 406), (157, 423), (157, 520), (97, 512)], "#56534c") + R(157, 424, 163, 521, "#454347") + R(90, 406, 97, 511, "#908f9b") + R(163, 426, 169, 523.5, "#8f9797") + f'<path transform="translate(114 443) scale(.0604 .0838)" fill="#e00" d="{vg.LCK}"/>'
    # behind the glass: screens, kiosk, and the two lines over the bays
    o = R(948, 703, 1010.5, 738.500, "#000") + R(1103, 667, 1302, 778.500, "#000") + R(1395, 703, 1458, 738.500, "#000") + R(424, 646, 518.500, 812.5, "#fff") + R(424, 812.5, 520, 846, "#262626") + "".join(R(x, 643, x + 7, 950, "#77787a") for x in (419, 519)) + R(419, 642, 526, 646, "#77787a") + o
    o = R(938, 664, 1022, 684, "url(#vf-w)") + T(940, 671.5, fit("Gaming. On the network", 78, True), "Gaming. On the network|built for gamers.", True, .95, fill="#222") + R(1312, 664, 1392, 684, "url(#vf-w)") + T(1314, 671.5, fit("All your entertainment.", 73, True), "All your entertainment.|All in one place.", True, .95, fill="#222") + o
    o += f'<g transform="translate(1002.3 232.7) scale(.1908)"><path fill="#fff" fill-rule="evenodd" d="{vg.OL["logo"]["d"]}"/><path transform="translate({vg.OL["logo"]["w"] - 1.7:.1f} -49.8) scale({292/484:.4f})" fill="#e00" d="{vg.LCK}"/></g>'
    return f'<svg class="vp-front" viewBox="0 0 {W} {H}" role="img" aria-label="The storefront, a pickup locker at its right end"><defs>{defs}</defs><image href="{r}assets/verizon/store/ng-front-clear.webp" width="{W}" height="{H}"/>{o}</svg>'

if __name__ == "__main__": make()
