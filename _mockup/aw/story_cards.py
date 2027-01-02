"""Basement Prep, the story card scratched into paint, written again by hand (js/aw-cards.js). The two drawn with a finger,
Velour Couture and Night Swim, are in finger.py.

Two pictures beside the original: a plate without its title (the paint whole) and a map that says when each part of the
title comes back, in writing order (16 bits, in red and green). Run from the site folder: python3 _mockup/aw/story_cards.py
"""
import cv2, numpy as np
A = "assets/alexander-wang/"

def save(n, plate, t, mask):
    H, W = plate.shape[:2]; k = 1200 / W
    cv2.imwrite(f"{A}{n}-plate.webp", cv2.resize(plate, (1200, round(H * k)), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_WEBP_QUALITY, 86])
    v = np.clip(64 + cv2.resize(t, (900, round(H * k * .75)), interpolation=cv2.INTER_NEAREST) * 65471, 64, 65535).astype(np.uint16)
    cv2.imwrite(f"{A}{n}-order.png", np.dstack([np.zeros_like(v), v & 255, v >> 8]).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 9])
    print(n, plate.shape, f"title {mask.mean():.1%}")

# Basement Prep: scratched into paint. Whole again: the scratches filled from the paint beside them. Each letter comes back whole, in its line.
b = cv2.imread(A + "drop14-1440.webp"); H, W = b.shape[:2]
d = b[..., 1].astype(int) - cv2.medianBlur(b, 31)[..., 1].astype(int); yy, xx = np.mgrid[0:H, 0:W]
m = ((np.abs(d) > 9) & (yy > 560 - .2 * xx)).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)); MASK = cv2.dilate(m, np.ones((9, 9), np.uint8)) > 0
LETTERS = [  # each letter by its own scratches, in reading order: letters of two lines touch, so their shapes alone cannot tell them apart
    "85,880 125,1225;60,900 190,950 100,1030 225,1090 145,1230", "255,845 232,1200;255,845 390,1160;235,1110 345,1030", "412,760 360,900;330,895 490,975 420,1170",                 # BAS
    "495,710 550,990;525,730 620,670;540,865 675,775;520,1005 660,910", "685,900 720,650 815,850 825,630 905,905", "870,635 968,925;870,625 963,522;935,765 1018,665;970,925 1070,808",   # EME
    "1100,830 1045,490;1020,460 1210,750;1160,447 1200,710", "1185,455 1405,385;1295,410 1325,655",                                                                               # NT
    "510,1090 530,1500;480,1125 632,1145 520,1300;492,1215 505,1450", "665,1055 680,1385;632,1092 805,1108 670,1240 838,1295", "845,1015 885,1285;825,1070 963,942;855,1160 1010,1060;875,1290 1018,1155",   # PRE
    "1025,905 1090,1245;1003,928 1200,902 1020,1070",                                                                                                                          # P
    "485,1615 515,1750;475,1625 600,1715;495,1715 560,1665", "548,1588 610,1690 636,1690 618,1562", "700,1497 648,1550 685,1670 735,1630 728,1580 695,1610",                       # AUG
    "735,1495 768,1635 790,1497", "848,1425 808,1500 868,1533 830,1618", "868,1437 945,1402;912,1398 910,1560",                                                                   # UST
    "1015,1360 1045,1290 1065,1430 1040,1475 1095,1440", "1075,1310 1115,1430 1148,1400 1128,1280 1075,1310", "1150,1322 1192,1220 1206,1325 1175,1390 1230,1357", "1228,1262 1242,1182 1270,1340"]   # 2021
who = np.zeros((H, W), np.uint8)
for i, l in enumerate(LETTERS, 1):
    for q in l.split(";"): cv2.polylines(who, [np.array([v.split(",") for v in q.split()], float).astype(np.int32)], False, i, 3)
far, near = cv2.distanceTransformWithLabels((who == 0).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
seeds = np.zeros(near.max() + 1, np.float32); seeds[near[who > 0]] = who[who > 0]; letter = seeds[near] - 1
MASK &= far < 48                                                                                   # the car's own edge stays
plate = cv2.inpaint(b, MASK.astype(np.uint8) * 255, 12, cv2.INPAINT_TELEA)
full = np.zeros((H, W), np.float32)
for i in range(len(LETTERS)):                                                                      # inside a letter, from its top down
    on = letter == i; a, z = np.percentile(yy[on & MASK], [1, 99]); full[on] = (i + .9 * np.clip((yy[on] - a) / (z - a), 0, 1)) / len(LETTERS)
save("drop14", plate, full, MASK)
