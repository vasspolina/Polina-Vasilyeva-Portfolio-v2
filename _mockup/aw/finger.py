"""Two story cards drawn by a finger nobody sees (js/aw-cards.js): Velour Couture in foam, Night Swim on a fogged window.

The finger's path is written down stroke by stroke, in the order a hand would make it, on a picture 1200 wide. From it come
a plate (the same foam or fog, untouched: new texture quilted from the clean parts of the picture itself) and a map that says
at what moment the fingertip first touches each point (16 bits, in red and green). On the glass each letter lets its drops
run only after it is written. Run from the site folder: python3 _mockup/aw/finger.py   (add "check" to draw the paths too)
"""
import cv2, json, sys, numpy as np
A, W = "assets/alexander-wang/", 1200

FOAM = [  # r: half the width of the finger
 (15, "70,678 84,740 105,830 125,925 141,995 153,950 163,810 177,710 191,630 203,540 212,468"),                                     # V
 (16, "308,680 260,712 222,755 222,800 224,832"), (16, "310,748 275,798 236,846 236,900 246,942 282,934 336,862"),                   # E
 (16, "386,618 386,720 385,820 383,886 408,852 446,800"),                                                                           # L
 (16, "474,652 465,720 466,788 494,830 526,785 543,700 535,632 500,603 463,622 451,668 458,712"),                                    # O
 (17, "579,552 577,650 582,720 597,764 624,730 650,665 664,580 670,494 674,590 676,680 682,760"),                                    # U
 (18, "711,552 706,495 728,440 757,416 774,440 771,488 745,546 712,598"), (17, "736,580 758,615 785,662 814,724"), (17, "728,600 730,660 734,718"),   # R
 (18, "350,993 340,960 322,952 304,982 292,1070 290,1160 306,1214 330,1222 352,1192 372,1142 384,1096"),                            # C
 (17, "452,943 414,966 399,1030 400,1100 408,1158 428,1182 460,1156 480,1070 487,985 474,950 452,943"),                              # O
 (17, "546,888 536,970 530,1060 534,1120 548,1141 578,1100 606,1040"), (16, "645,864 636,950 626,1030 622,1094"),                    # U
 (17, "664,832 712,796 772,766"), (17, "706,808 696,880 692,970 692,1048"),                                                         # T
 (17, "757,808 754,890 750,980 755,1038 778,1012 800,962 820,908"), (17, "862,730 853,830 845,900 840,980"),                         # U
 (17, "908,702 898,780 890,870 887,962"), (18, "906,700 936,664 964,672 960,728 928,796 896,836"), (16, "914,850 958,900 1000,938 1014,954"),   # R
 (16, "1134,612 1078,624 1034,634 1020,680 1017,770 1017,796"), (16, "1128,710 1088,757 1036,800 1018,836 1024,890 1024,938 1076,912 1124,850 1162,786"),   # E
 (9, "550,1202 556,1255 550,1300 535,1302 521,1284"), (10, "575,1196 577,1262 583,1281 596,1262 610,1218"), (9, "616,1169 616,1215 624,1260"),          # JU
 (9, "653,1242 652,1190 652,1147 664,1185 677,1224 684,1180 690,1131"),                                                             # N
 (9, "735,1100 712,1128 706,1168"), (9, "736,1144 714,1174 711,1214 726,1200 748,1170"),                                             # E
 (9, "782,1106 800,1084 811,1090 804,1132 791,1180 806,1168 821,1142"), (10, "860,1064 846,1092 848,1134 859,1138 871,1108 870,1072 860,1064"),         # 20
 (9, "891,1049 906,1035 917,1047 904,1088 893,1122 914,1114 934,1092"), (9, "966,990 961,1035 959,1098")]                            # 21

GLASS = [
 (17, "132,505 134,630 137,778"), (16, "141,640 152,572 180,540 200,565 210,655 224,708 244,668 266,590 282,505 285,430 302,386"), (14, "284,530 286,690"),   # n i
 (17, "412,408 365,416 336,450 322,540 332,625 360,660 388,615 410,520 421,408 421,500 424,600 424,705 416,805 390,856 368,826 380,705 418,570 460,478 492,392 508,305 512,240"),   # g, and up into h
 (16, "512,245 500,390 494,490 486,592"), (16, "500,462 526,392 552,357 568,385 565,460 568,508 592,460 620,395 645,310 666,240 676,205"),                                  # h, and up into t
 (16, "672,215 652,320 646,410 652,480 660,512"), (15, "618,322 660,272 700,224 735,213 766,234"),                                                                       # t
 (16, "541,664 534,630 510,620 476,655 460,715 486,766 534,806 500,860 440,924"),                                                                                        # s
 (17, "588,618 590,730 607,818 626,740 648,640 662,592 666,640 676,715 692,770 706,740 720,630 734,545 756,520"),                                                         # w
 (18, "799,482 795,605 790,708"), (17, "810,366 781,394 786,438"),                                                                                                       # i
 (18, "852,442 852,580 850,676"), (17, "872,430 904,452 905,560 905,664"), (16, "908,520 925,436 950,386 974,378 992,412 993,500 996,598"),                               # n
 (16, "341,1068 340,1150 346,1238 340,1282 318,1293 290,1264"), (15, "322,1000 324,1002"),                                                                               # j
 (16, "392,1122 391,1190 405,1213 426,1168 434,1082 438,1130 441,1188"),                                                                                                 # u
 (17, "492,960 486,1050 482,1130 504,1166 526,1120 547,1022"), (15, "548,1030 550,1096 566,1108 582,1080 590,1027 606,1085 625,1150 633,1240 620,1308 600,1314 581,1275 585,1190 610,1138 640,1102"),   # l y
 (15, "655,965 661,930 690,917 708,942 702,1010 684,1052 720,1040 754,1024"), (16, "795,882 767,920 765,985 786,998 806,958 812,905 795,882"),                            # 20
 (15, "840,864 868,890 866,940 836,986 866,975 896,955"), (16, "914,832 920,885 936,942")]                                                                               # 21

DRIPS = [  # which stroke lets it go, how wide, where it runs
 (3, 9, "435,545 470,595 498,670 514,735 526,790"), (3, 9, "404,690 413,790"), (3, 9, "430,845 447,905"), (3, 10, "364,480 378,575"), (6, 9, "658,515 664,592"),
 (8, 11, "535,850 546,910 558,970 567,1040 574,1090 580,1160"), (9, 12, "690,765 705,820 712,880 722,945 742,1005 756,1095 776,1140 810,1228 834,1310 845,1362"),
 (9, 10, "733,738 746,785 764,832 790,872 812,960 828,1008 856,1095 886,1190 893,1260 899,1352"), (9, 8, "595,830 594,886"), (9, 7, "672,665 686,748"), (9, 11, "648,742 668,790"),
 (11, 8, "786,440 796,476"), (14, 13, "995,600 1006,690 1020,755 1034,815 1048,880 1066,985 1080,1090 1098,1180 1110,1250 1118,1328"),
 (17, 7, "432,1200 438,1300 445,1412"), (18, 12, "514,1168 524,1235 533,1310 541,1402"), (19, 10, "602,1190 606,1300"), (19, 10, "614,1318 624,1360 631,1392"),
 (22, 12, "888,930 902,1010 911,1085 922,1180 929,1270 938,1354")]

def curve(s):
    """A hand's line through the points: Catmull-Rom, a sample every pixel."""
    p = np.array([[float(v) for v in q.split(",")] for q in s.split()]); e = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); out = []
    for i in range(1, len(e) - 2):
        a, b, c, d = e[i - 1:i + 3]; u = np.linspace(0, 1, 60, endpoint=False)[:, None]
        out.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3))
    q = np.vstack(out + [p[-1:]]); l = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; n = max(2, int(l[-1]))
    return np.stack([np.interp(np.linspace(0, l[-1], n), l, q[:, k]) for k in (0, 1)], 1), l[-1]

def timing(strokes, drips, speed, lift):
    """When the fingertip is where. It starts and ends each stroke slower, slows in the turns, and takes time to cross to the next."""
    S, t, last, ends = [], 0, None, []
    for r, s in strokes:
        q, L = curve(s)
        if last is not None: t += lift + np.hypot(*(q[0] - last)) / (speed * 2.6)
        d = np.gradient(cv2.GaussianBlur(q.astype(np.float32), (1, 0), sigmaX=.1, sigmaY=6) if len(q) > 12 else q, axis=0); a = np.unwrap(np.arctan2(d[:, 1], d[:, 0]))
        turn = np.abs(np.gradient(a)) * 26; at = np.linspace(0, 1, len(q)); edge = np.minimum(1, .45 + 3.2 * np.minimum(at, 1 - at))
        v = speed * edge / (1 + .55 * np.minimum(turn, 2)) * (1 if r > 12 else .6); tt = t + np.r_[0, np.cumsum(1 / v[1:])]
        S += [(a, r, b) for a, b in zip(tt, q)]; t = tt[-1]; last = q[-1]; ends.append(t)
    write = t
    for k, r, s in drips:                                     # a drop gathers, then runs, faster and slower
        q, L = curve(s); x = np.linspace(0, 1, len(q)); v = (150 + 130 * np.sin(x * 9 + k) ** 2) * np.minimum(1, .25 + 3 * x)
        S += [(a, r, b) for a, b in zip(ends[k] + .55 + np.r_[0, np.cumsum(1 / v[1:])], q)]
    return S, write, max(s[0] for s in S)

def quilt(f, hole, ok, rough, size=44, lap=16, near=.00004, seed=3):
    """New texture over the hole, from patches of the same picture: each fits the ones beside it, cut along the least visible seam."""
    H, W = hole.shape; E = cv2.integral((f ** 2).mean(2).astype(np.float64)); rng = np.random.default_rng(seed); out = np.zeros_like(f); done = np.zeros((H, W), bool); step = size - lap
    bad = cv2.integral((~ok).astype(np.uint8)); ys, xs = np.mgrid[0:H - size:3, 0:W - size:3]; ys, xs = ys.ravel(), xs.ravel()
    free = (bad[ys + size, xs + size] - bad[ys, xs + size] - bad[ys + size, xs] + bad[ys, xs]) == 0; ys, xs = ys[free], xs[free]; en = np.sqrt((E[ys + size, xs + size] - E[ys, xs + size] - E[ys + size, xs] + E[ys, xs]) / size ** 2)   # how rough each one is
    def seam(e):                                              # the cheapest path down through the overlap
        c = e.copy()
        for i in range(1, len(c)): c[i] += np.minimum(np.minimum(np.r_[1e9, c[i - 1, :-1]], c[i - 1]), np.r_[c[i - 1, 1:], 1e9])
        j = int(np.argmin(c[-1])); path = [j]
        for i in range(len(c) - 2, -1, -1):
            a = max(0, j - 1); j = a + int(np.argmin(c[i, a:j + 2])); path.append(j)
        return np.arange(e.shape[1])[None] >= np.array(path[::-1])[:, None]
    for y in range(0, H - size + step, step):
        for x in range(0, W - size + step, step):
            y0, x0 = min(y, H - size), min(x, W - size)
            if not hole[y0:y0 + size, x0:x0 + size].any(): continue
            want = float(rough[y0 + size // 2, x0 + size // 2])
            p = 1 / (((ys - y0) ** 2 * 3 + (xs - x0) ** 2) * near + .3) * np.exp(-(np.log((en + .3) / (want + .3)) / .22) ** 2) + 1e-9; pick = rng.choice(len(ys), 260, p=p / p.sum())
            D = done[y0:y0 + size, x0:x0 + size]; O = out[y0:y0 + size, x0:x0 + size]; best = None
            for i in pick:
                P = f[ys[i]:ys[i] + size, xs[i]:xs[i] + size] * np.clip(want / (en[i] + .1), .7, 1.4); c = (((P - O) ** 2).sum(2) * D).sum() if D.any() else rng.random()
                if best is None or c < best[0]: best = (c, P)
            P = best[1]; e = ((P - O) ** 2).sum(2); m = np.ones((size, size), bool)
            if D[size // 2:, :lap].all(): m[:, :lap] &= seam(e[:, :lap])
            if D[:lap, size // 2:].all(): m[:lap] &= seam(e[:lap].T).T
            m |= ~D; s = cv2.GaussianBlur(m.astype(np.float32), (0, 0), .8)[..., None]; s[~D] = 1
            out[y0:y0 + size, x0:x0 + size] = P * s + O * (1 - s); done[y0:y0 + size, x0:x0 + size] = True
    return out

def card(n, src, strokes, drips, speed, lift, rim, sigma, clean):
    b = cv2.imread(A + src); H = round(b.shape[0] * W / b.shape[1]); b = cv2.resize(b, (W, H), interpolation=cv2.INTER_AREA); f = b.astype(np.float32)
    S, write, total = timing(strokes, drips, speed, lift); S.sort(key=lambda s: -s[0])
    T = np.full((H, W), -1, np.float32); M = np.zeros((H, W), np.uint8)
    for t, r, (x, y) in S:                                    # from the last moment back to the first: the earliest touch stays
        cv2.circle(T, (round(x * 16), round(y * 16)), round(r * 16), t, -1, cv2.LINE_8, 4); cv2.circle(M, (round(x), round(y)), round(r + rim), 1, -1)
    lab = cv2.distanceTransformWithLabels((T < 0).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)[1]
    seed = np.zeros(lab.max() + 1, np.float32); on = T >= 0; seed[lab[on]] = T[on]; T = np.where(on, T, seed[lab])
    ok, glass = clean(b, f, M > 0); hole = (M > 0) & glass; soft = cv2.GaussianBlur(hole.astype(np.float32), (0, 0), 2.5)[..., None] * glass[..., None]
    w = (ok & ~hole).astype(np.float32); low = lambda s: cv2.GaussianBlur(f * w[..., None], (0, 0), s) / (cv2.GaussianBlur(w, (0, 0), s)[..., None] + 1e-5)
    near = np.clip(cv2.GaussianBlur(w, (0, 0), sigma) * 6, 0, 1)[..., None]; base = low(sigma) * near + low(sigma * 3) * (1 - near)
    base = cv2.GaussianBlur(base, (0, 0), 8); hf = f - cv2.GaussianBlur(f, (0, 0), 14); q = (hf ** 2).mean(2) * w
    mean = lambda s: cv2.GaussianBlur(q, (0, 0), s) / (cv2.GaussianBlur(w, (0, 0), s) + 1e-5); k = near[..., 0]; rough = np.sqrt(mean(sigma) * k + mean(sigma * 3) * (1 - k))
    grain = quilt(hf, cv2.dilate(hole.astype(np.uint8), np.ones((15, 15))) > 0, ok & ~hole, rough)
    plate = np.clip(f * (1 - soft) + (base + grain) * soft, 0, 255).astype(np.uint8)
    cv2.imwrite(f"{A}{n}-plate.webp", plate, [cv2.IMWRITE_WEBP_QUALITY, 86])
    v = np.clip(64 + T / total * 65471, 64, 65535).astype(np.uint16); v[cv2.dilate(M, np.ones((9, 9))) == 0] = 0
    h = round(H * .75); v = cv2.resize(v, (900, h), interpolation=cv2.INTER_NEAREST)
    cv2.imwrite(f"{A}{n}-order.png", np.dstack([np.zeros_like(v), v & 255, v >> 8]).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 9])
    print(n, (W, H), f"written in {write:.2f} s, last drop {total:.2f} s")
    if "check" in sys.argv:
        o = sys.argv[sys.argv.index("check") + 1]; c = b.copy()
        for t, r, (x, y) in S: cv2.circle(c, (round(x), round(y)), 1, (255 * (1 - t / total), 60, 255 * t / total), -1)
        ed = cv2.Canny((T * 0 + on * 255).astype(np.uint8), 50, 100) > 0; c[ed] = (0, 140, 0); cv2.imwrite(f"{o}/{n}-path.png", c); cv2.imwrite(f"{o}/{n}-plate.png", plate)

def foam(b, f, M):
    yy = np.mgrid[0:b.shape[0], 0:W][0]; s = cv2.cvtColor(b, cv2.COLOR_BGR2HSV)[..., 1]; g = cv2.GaussianBlur((s > 30).astype(np.float32), (0, 0), 5)
    below = yy > 282; return below & (g < .22) & ~M, below

def window(b, f, M):
    yy, xx = np.mgrid[0:b.shape[0], 0:W]; top = np.interp(xx, [0, 200, 400, 600, 800, 1000, 1200], [232, 196, 152, 112, 84, 64, 46]); glass = (yy > top) & (yy < 1462 - .118 * xx)
    g = cv2.cvtColor(b, cv2.COLOR_BGR2GRAY).astype(np.float32); d = np.abs(cv2.GaussianBlur(g, (0, 0), 4) - cv2.GaussianBlur(g, (0, 0), 30)); hsv = cv2.cvtColor(b, cv2.COLOR_BGR2HSV)
    odd = (d > 11) | ((hsv[..., 1] > 75) & (hsv[..., 2] > 60)); return glass & ~(cv2.dilate(odd.astype(np.uint8), np.ones((7, 7))) > 0) & ~M, glass

def velour(): card("drop12", "drop12-1349.webp", FOAM, [], 1700, .04, 15, 22, foam)
def night(): card("drop13", "drop13-1440.webp", GLASS, DRIPS, 1560, .05, 9, 40, window)

if __name__ == "__main__":
    from multiprocessing import Process
    jobs = [Process(target=j) for j in (velour, night)]; [j.start() for j in jobs]; [j.join() for j in jobs]
