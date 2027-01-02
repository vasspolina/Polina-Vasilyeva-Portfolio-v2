"""The two-ink packs set on the shelves in the store photographs, and one clean, light grade for the set.

Each face is a flat panel (assets/alexander-wang/flats/packs.json, drawn by aw_flats.py) put in perspective on a pack that is
already in the picture, and lit by that pack: its own light and shadow with the old print taken out. Corners are in pixels
of the trimmed photograph, clockwise from top left.

    python3 aw_gallery.py     writes the photographs through grade() and stock()
"""
import json, os, subprocess, tempfile
import numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__))
PANELS = json.load(open(os.path.join(HERE, "assets/alexander-wang/flats/packs.json")))["panels"]
CACHE = os.path.join(HERE, "assets/alexander-wang/flats/panels")      # the panels as pictures, so this runs without a renderer

def art(n): return cv2.imread(f"{CACHE}/{n}.webp")[:, :, ::-1].astype(np.float32) / 255
lin = lambda v: np.power(np.clip(v, 0, 1), 2.2)
enc = lambda v: np.power(np.clip(v, 0, 1), 1 / 2.2)

def grade(im, gamma=1.2, white=.97, cast=.2, reach=16, sat=1.1, black=.0):
    """Lighter middle, whites without a tint, colors a little fuller. im: RGB uint8."""
    lab = cv2.cvtColor(im.astype(np.float32) / 255, cv2.COLOR_RGB2Lab); L, a, b = [lab[:, :, i] for i in range(3)]
    l = np.clip(L / 100 / white, 0, 1); l = 1 - (1 - l) ** gamma if gamma >= 1 else l
    l = np.clip((l - black) / (1 - black), 0, 1)
    c = np.hypot(a, b); t = np.clip((c - reach * .5) / (reach * .8), 0, 1); t = t * t * (3 - 2 * t)
    light = np.clip((L - 35) / 30, 0, 1); k = (cast * light + (1 - light)) * (1 - t) + sat * t
    out = cv2.cvtColor(np.dstack([l * 100, a * k, b * k]).astype(np.float32), cv2.COLOR_Lab2RGB)
    return (np.clip(out, 0, 1) * 255 + .5).astype(np.uint8)

def face(im, src, n, quad, keep=(), glare=.012, lift=1.0, over=(), blur=.8, size=None):
    """One panel on one face. keep: wires in front, as (points, width); over: polygons of things standing in front."""
    A = art(n); w, h = size or (A.shape[1], A.shape[0]); H, Wd = im.shape[:2]; q = np.float32(quad); S = 4
    x0, y0 = np.maximum(np.floor(q.min(0)).astype(int) - 24, 0); x1, y1 = np.minimum(np.ceil(q.max(0)).astype(int) + 24, (Wd, H)); o = np.float32((x0, y0))
    M = cv2.getPerspectiveTransform(np.float32([(0, 0), (A.shape[1], 0), (A.shape[1], A.shape[0]), (0, A.shape[0])]), (q - o) * S)
    bw, bh = int(x1 - x0), int(y1 - y0)
    warp = cv2.warpPerspective(lin(A), M, (bw * S, bh * S), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
    warp = cv2.GaussianBlur(cv2.resize(warp, (bw, bh), interpolation=cv2.INTER_AREA), (0, 0), blur)
    m = np.zeros((bh * S, bw * S), np.uint8); cv2.fillPoly(m, [np.int32((q - o) * S)], 255)
    for p in over: cv2.fillPoly(m, [np.int32((np.float32(p) - o) * S)], 0)
    m = cv2.GaussianBlur(cv2.resize(m, (bw, bh), interpolation=cv2.INTER_AREA).astype(np.float32) / 255, (0, 0), .6)
    # the light on the face: brightness with the print closed over, measured inside the face only
    old = src[y0:y1, x0:x1].astype(np.float32) / 255; lum = lin(old) @ np.float32((.2126, .7152, .0722))
    ins = np.zeros((bh, bw), np.uint8); cv2.fillPoly(ins, [np.int32(q - o)], 1); ins = cv2.erode(ins, np.ones((5, 5), np.uint8)).astype(np.float32)
    side = max(7, int(min(bw, bh) * .2)) | 1
    v = lum * ins; v = cv2.dilate(v, np.ones((side, side))); v = np.where(v > 0, v, 1); v = cv2.erode(v, np.ones((side, side)))
    wt = cv2.GaussianBlur(ins, (0, 0), side * .8) + 1e-4; shade = cv2.GaussianBlur(np.where(ins > 0, v, 0), (0, 0), side * .8) / wt
    grain = 1 + np.random.default_rng(len(n) + bw).normal(0, .012, (bh, bw, 1)).astype(np.float32)
    light = (shade * lift)[:, :, None]; lit = (warp * (1 - glare) + glare) * light * grain
    for pts, wd in keep:
        k = np.zeros((bh * S, bw * S), np.uint8); cv2.polylines(k, [np.int32((np.float32(pts) - o) * S)], False, 255, int(wd * S), cv2.LINE_AA)
        m *= 1 - cv2.GaussianBlur(cv2.resize(k, (bw, bh), interpolation=cv2.INTER_AREA).astype(np.float32) / 255, (0, 0), .5)
    now = lin(im[y0:y1, x0:x1].astype(np.float32) / 255)
    im[y0:y1, x0:x1] = (enc(now * (1 - m[:, :, None]) + lit * m[:, :, None]) * 255 + .5).astype(np.uint8)

lerp = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
# photograph: how it is graded, then the faces in the order they are laid
SHELF = [
 ("v-side", [(438.7, 25), (522, 30), (522, 388), (449, 388)], {}), ("v-front", [(143, 30), (438.7, 25), (449, 388), (150, 388)], {}),
 ("t-right", [(1189.3, 28.7), (1262, 36), (1262, 388), (1191.3, 388)], {}), ("t-front", [(893, 27.5), (1189.3, 28.5), (1191.3, 388), (893, 388)], {}),
 ("b-front", [(1575, -14), (1778, -14), (1779, 386), (1575.5, 386)], {}), ("b-front", [(1996, -12), (2200, -12), (2202, 387), (1998, 387)], {}),
 ("k-front", [(360, 550), (800, 550), (743, 1087.5), (306, 1086)], dict(keep=[([(450, 1090), (449.5, 1004), (458, 996), (589, 996), (599, 1004), (597, 1092)], 7)])),
 ("b-fin", [(1397.5, 568.5), (1592.500, 568.5), (1601, 610), (1406.500, 610)], {}), ("b-roof", [(1406.500, 610), (1601, 610), (1572.5, 705), (1370, 703)], {}), ("b-front", [(1370, 704), (1572.5, 706), (1572.5, 1106), (1369, 1106)], {}),
 ("b-fin", [(1810, 557.5), (2006, 557.5), (2010, 606), (1812.5, 606)], {}), ("b-roof", [(1812.5, 606), (2010, 606), (1991.5, 707), (1786.5, 705)], {}), ("b-front", [(1786, 706), (1991, 708), (1991, 1107), (1787, 1107)], {}),
 ("l-wall", [(779, 1207), (1202, 1211), (1034, 1328.5), (565.5, 1329)], dict(glare=.04)), ("l-front", [(565.5, 1329), (1033, 1328), (1023, 1727), (556, 1727)], {}),
 ("r-top", [(1615, 1217), (2038, 1211), (1961, 1338), (1494.500, 1338)], dict(glare=.04)), ("r-front", [(1494.5, 1338), (1961, 1338), (1961, 1889), (1494.5, 1889)], {}),
]
CASE = [
 ("v-side", [(220.4, 745), (246.4, 740), (241.600, 881), (221, 881)], {}), ("v-front", [(246.4, 738.3), (352, 744.8), (353.2, 882), (241.6, 881)], {}),
 ("t-right", [(354, 749), (383.2, 746.8), (378.8, 882.4), (354, 881.6)], {}), ("t-front", [(383.2, 745.5), (478.8, 751.8), (478.8, 883.2), (378.8, 882.4)], {}),
 ("k-front", [(321, 951), (465, 951), (478.8, 1144), (327.5, 1156)], dict(keep=[([(387.6, 1156), (387.6, 1117), (391, 1114), (435, 1110.8), (438.4, 1114), (438.8, 1150)], 3.5)])),
 ("b-fin", [(513, 949), (573, 946.5), (574, 964), (512, 966.5)], {}), ("b-roof", [(512, 966.5), (574, 964), (589.6, 996), (530, 998.5)], {}), ("b-front", [(530, 998.5), (589.6, 996), (591, 1136.8), (529.2, 1141.6)], {}),
 ("b-fin", [(632, 946.5), (688, 946.5), (692.8, 961.6), (634, 964.5)], {}), ("b-roof", [(634, 964.5), (692.8, 961.6), (707, 992), (650, 994.500)], {}), ("b-front", [(650, 994.5), (707, 992), (705, 1127), (648.4, 1132)], {}),
 ("b-fin", [(746.8, 946.5), (789, 945.6), (794.8, 960), (746.8, 961.6)], {}), ("b-roof", [(746.8, 961.6), (794.8, 960), (812.4, 988.8), (764.4, 991.2)], {}), ("b-front", [(764.4, 991.2), (812.4, 988.8), (812.4, 1116.8), (762.8, 1121.6)], {}),
 ("r-top", [(307, 1199), (430, 1185.5), (474.4, 1219.2), (321.6, 1238.8)], dict(glare=.04)), ("r-front", [(321.6, 1238.8), (474.4, 1219.2), (475, 1387.6), (321.5, 1414.8)], {}),
 ("s-top", [(548, 1173.5), (655, 1163.7), (744, 1188.8), (618, 1202.4)], dict(glare=.04)), ("s-front", [(618, 1202.4), (743.5, 1188.8), (742.5, 1338), (618, 1362)], {}),
]
def carton(ft, rt, fr):
    """A milk carton: fin top (two corners), fin foot, front (four corners)."""
    return [("b-fin", [*ft, rt[1], rt[0]], {}), ("b-roof", [*rt, fr[1], fr[0]], {}), ("b-front", fr, {})]
UNITS = [
 ("v-side", [(284.3, 463), (304.7, 464.5), (304.7, 551), (286.7, 551.7)], {}), ("v-front", [(212, 463.5), (284.3, 462.5), (286.7, 551.7), (214, 551.3)], {}),
 ("t-right", [(467.3, 463.5), (484.7, 466.5), (486, 551.7), (468, 551.7)], {}), ("t-front", [(395, 463.3), (467.3, 463.3), (468, 551.7), (395, 551.5)], {}),
 ("k-front", [(265.3, 591), (372.3, 592), (358.3, 723.3), (252.3, 722.7)], dict(keep=[([(287.3, 725), (286.7, 703), (288.7, 700), (321.7, 700), (324, 702.7), (323.3, 725)], 3)])),
 *carton([(518.7, 595), (566, 594)], [(521.3, 605.3), (569.3, 605)], [(512, 629.3), (561, 629.3), (561, 727.3), (512.3, 727.3)]),
 *carton([(619, 593.3), (667.7, 593.3)], [(619.7, 605), (669.3, 605)], [(613.7, 629.3), (663.3, 629), (663.3, 727.3), (614, 727.3)]),
 ("r-top", [(362.7, 751.7), (477.7, 751.7), (429.3, 781.7), (314, 782)], dict(glare=.04)), ("r-front", [(314, 781.7), (429.3, 781.5), (426.7, 899.7), (312, 899.7)], {}),
 ("s-top", [(575, 753.3), (676.7, 753.3), (656.7, 784), (542.3, 784)], dict(glare=.04)), ("s-front", [(542.3, 783.7), (656.7, 783.7), (656, 899.7), (541.7, 899.7)], {}),
 ("v-front", [(956.5, 463.3), (1028.7, 463.3), (1029.7, 551.3), (956.7, 551)], {}),
 ("k-front", [(989, 595.7), (1090, 593.3), (1107.3, 726.7), (1000, 724.7)], dict(keep=[([(1036, 726), (1036, 706.7), (1038, 701.7), (1072.7, 701.7), (1075, 705), (1074.7, 727)], 3)])),
 *carton([(1177.3, 594), (1228, 594)], [(1179.3, 605), (1230, 605)], [(1189.7, 629.3), (1241.3, 629.3), (1241.7, 727.3), (1190, 727.3)]),
 *carton([(1281.3, 594.7), (1331.3, 594.7)], [(1282.7, 605), (1334, 605.7)], [(1293.7, 629.3), (1345.7, 630), (1345.7, 728.3), (1293.7, 727.3)]),
 ("s-top", [(868, 751), (957.3, 751), (979.3, 785.3), (863.3, 784.7)], dict(glare=.04)), ("s-front", [(863.3, 784.5), (979.3, 785), (979.3, 899.7), (862, 899)], {}),
 ("r-top", [(1057.3, 751.7), (1161.7, 751.7), (1215.7, 786), (1098.7, 786.7)], dict(glare=.04)), ("r-front", [(1098.7, 786.4), (1215.7, 785.7), (1217, 899.7), (1099.7, 899)], {}),
]
BRICK = [(718.3, 1397), (805, 1378.3), (986.3, 1431.7), (988.3, 1745), (950.800, 1758.3), (718.3, 1655.4)]      # stands before the racer tanks box
RIM = [(700, 1647), (950.8, 1758.3), (960, 1800), (700, 1800)]                                                  # the tray, before the brick
TRAYS = [
 ("t-right", [(370.5, 639.5), (424, 636), (425, 777), (370.5, 778.5)], {}), ("t-front", [(284.5, 639), (370.5, 639.500), (370.5, 778.5), (285, 773.5)], {}),
 *carton([(955, 551), (1050, 547)], [(962.5, 573.5), (1050, 572.5)], [(929, 618.5), (1022.5, 617.5), (1022.5, 807.5), (929, 806)]),
 *carton([(526.7, 1129.3), (613.3, 1144.5)], [(538.3, 1152), (621.7, 1171)], [(494, 1211.7), (577.3, 1230.7), (578.7, 1472.7), (495.7, 1441.7)]),
 ("r-top", [(848.8, 1193.8), (1090, 1249), (1032.9, 1274.2), (774.6, 1214.2)], dict(glare=.03)), ("r-side", [(1032.9, 1274.2), (1103.8, 1259.6), (1103.8, 1626), (1033.3, 1645)], {}),
 ("r-front", [(774.3, 1213.5), (1032.9, 1273.8), (1033.3, 1645), (774.3, 1547)], dict(over=[BRICK])),
 ("v-top", [(805, 1378.3), (986.3, 1431.7), (899.2, 1450), (718.3, 1397)], dict(glare=.03)), ("v-side", [(899.2, 1450), (986.3, 1431.7), (988.3, 1745), (898.8, 1776.7)], dict(over=[RIM])),
 ("v-front", [(718, 1396.3), (899.2, 1449.5), (898.8, 1776.7), (718, 1684.6)], dict(over=[RIM])),
 *carton([(1165.4, 1270), (1311, 1304)], [(1150, 1300), (1294.6, 1336.7)], [(1103.800, 1383.8), (1247, 1422), (1247, 1733.3), (1104, 1682.5)]),
]
# grade, faces, and how soft the picture is where it is not .8; the red carpet throws pink on everything in store, so its tint is taken out further up
PHOTOS = {"cases": (dict(gamma=1.25), ()), "case": (dict(gamma=1.2), CASE), "store": (dict(gamma=1.3, reach=26), ()), "units": (dict(gamma=1.2, reach=20), UNITS, .4),
          "platform": (dict(gamma=1.25), ()), "tiers": (dict(gamma=1.2), ()), "trays": (dict(gamma=1.1), TRAYS), "shelf": (dict(gamma=1.25), SHELF)}
def stock(n, rgb):
    """The trimmed photograph, graded and stocked."""
    g, faces, *soft = PHOTOS[n]; im = grade(rgb, **g); src = im.copy()
    for p, q, kw in faces: face(im, src, p, q, blur=soft[0] if soft else .8, **kw)
    return im

def panels(png):
    """Writes the panels from PNG renders of packs.json, png/p-NAME.png."""
    os.makedirs(CACHE, exist_ok=True)
    for n in sorted({f[0] for v in PHOTOS.values() for f in v[1]}): cv2.imwrite(f"{CACHE}/{n}.webp", cv2.imread(f"{png}/p-{n}.png"), [cv2.IMWRITE_WEBP_QUALITY, 92])
