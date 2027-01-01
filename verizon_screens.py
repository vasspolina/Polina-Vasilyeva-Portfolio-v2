"""The store screens that play inside four photographs on the Verizon page (Ultra counter unit, Spanish plans wall, light box, Ultra table).

Nothing is redrawn: the lettering is lifted out of the photograph itself, and the screen behind it is filled in from the
glass around each letter. At rest the pieces sit exactly where they were, so the picture equals the photograph.

    python3 verizon_screens.py [c004-1 ...]   cuts the pieces into assets/verizon/screens, positions in verizon_screens.json
    verizon_screens.play(r, ver, html)   lays them over the photographs
"""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
D, MAP = "assets/verizon/screens/", os.path.join(HERE, "verizon_screens.json")

# In the photograph's own pixels. plate: the piece of screen to clear. line: the window the words rise through.
# parts: name, kind (w word, m mark), order, left, right.
SETS = {
    "c003-1-1722": [
        dict(id="tv", plate=(530, 355, 1196, 566), line=(530, 400, 978, 566), delay=0,
             parts=[("word", "w", 0, 530, 975), ("m1", "m", 0), ("m2", "m", 1), ("m3", "m", 2), ("m4", "m", 3)], marks=(980, 1192)),
        dict(id="tab", plate=(82, 246, 194, 288), line=(82, 250, 155, 288), delay=.5,
             parts=[("word", "w", 0, 82, 155), ("m1", "m", 0), ("m2", "m", 1), ("m3", "m", 2), ("m4", "m", 3)], marks=(155.3, 190))],
    "c003-2-2292": [
        dict(id="a", plate=(56, 518, 920, 604), line=(56, 520, 920, 602), delay=0, parts=[("w1", "w", 0, 56, 383), ("w2", "w", 1, 383, 670), ("w3", "w", 2, 670, 920)]),
        dict(id="b", plate=(1006, 518, 1820, 604), line=(1006, 520, 1820, 602), delay=.45, parts=[("w1", "w", 0, 1006, 1310), ("w2", "w", 1, 1310, 1577), ("w3", "w", 2, 1577, 1820)]),
        dict(id="c", plate=(1896, 514, 2292, 596), line=(1896, 516, 2292, 594), delay=.9, parts=[("w1", "w", 0, 1896, 2196), ("w2", "w", 1, 2196, 2292)])],
    # the light box runs away from the camera, so its windows are slanted: band is the strip of glass the words sit on
    "c004-1-1384": [
        dict(id="a", plate=(400, 170, 980, 385), band=((412, 182), (966, 313), (966, 374), (760, 343), (412, 290)), up=118, k=41, t=34, delay=0,
             parts=[("w1", "w", 0, 412, 583), ("w2", "w", 1, 583, 731), ("w3", "w", 2, 731, 864.5), ("w4", "w", 3, 864.5, 966)]),
        dict(id="b", plate=(1068, 326, 1222, 410), band=((1073, 333), (1203, 367), (1203, 398), (1168, 401.5), (1158, 393), (1073, 384)), up=58, k=17, t=9, all=1, delay=.45,
             parts=[("w1", "w", 0, 1073, 1116.5), ("w2", "w", 1, 1116.5, 1164), ("w3", "w", 2, 1164, 1203)]),
        dict(id="c", plate=(1284, 376, 1360, 422), band=((1288, 382), (1352, 400), (1352, 415), (1322, 418), (1288, 411)), up=36, k=11, t=7, all=1, delay=.9,
             parts=[("w1", "w", 0, 1288, 1309), ("w2", "w", 1, 1309, 1330), ("w3", "w", 2, 1330, 1352)])],
    # printed boards: the word stands on their lower edge, so it sinks behind it and comes back up
    "c004-2-2292": [
        dict(id="ult", plate=(430, 862, 850, 1126), board=((457, 865), (845.5, 873), (836.5, 1121.5), (434.5, 1121.5)), skip=(438, 1110, 468, 1120), up=262, dx=-21, delay=0, parts=[("w1", "w", 0, 430, 850)]),
        dict(id="ra", plate=(868, 780, 1456, 1076), board=((873, 672), (1453, 688), (1426, 1072.5), (870.5, 1067.5)), up=160, dx=-2, delay=.1,
             parts=[("w1", "w", 0, 868, 1143), ("m1", "m", 0), ("m2", "m", 1), ("m3", "m", 2), ("m4", "m", 3)], marks=(1145, 1456))],
}

KIND = {"c003-1": "vx-ultra", "c003-2": "vx-wall", "c004-1": "vx-wall", "c004-2": "vx-ultra vx-table"}

def cut(only=()):
    import cv2, numpy as np
    from PIL import Image
    os.makedirs(os.path.join(HERE, D), exist_ok=True); out = json.load(open(MAP)) if only else {}
    for name, sets in SETS.items():
        if only and name[:6] not in only: continue
        im = np.asarray(Image.open(os.path.join(HERE, f"assets/verizon/{name}.webp")).convert("RGB")).astype(np.float32)
        H, W = im.shape[:2]; out[name] = dict(w=W, h=H, sets=[])
        for s in sets:
            x0, y0, x1, y1 = s["plate"]; a = im[y0:y1, x0:x1]; r, g, b = a[..., 0], a[..., 1], a[..., 2]
            small = s["id"] == "tab"
            core = ((b > 120) & (b - r > 32)) | ((a.max(2) > 105) & (a.max(2) - a.min(2) > 70))
            if "marks" not in s: core = (b > 120) & (b - r > 32)
            core |= (b > 212) & (b >= r - 4)   # letters washed out by a reflection
            if small: core[:, 155 - x0:191 - x0] |= (a.max(2) > 112)[:, 155 - x0:191 - x0]   # the pale marks on the tablet
            glass = np.ones(a.shape[:2], np.float32); poly = s.get("band") or s.get("board")
            if poly:
                area = np.zeros(a.shape[:2], np.uint8); cv2.fillPoly(area, [np.round((np.array(poly) - (x0, y0)) * 16).astype(np.int32)], 1, shift=4)
            if "band" in s:   # brighter than the glass right around it
                e = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (s["k"], s["k"]))
                core = (np.dstack([a[..., c] - cv2.GaussianBlur(cv2.morphologyEx(a[..., c], cv2.MORPH_OPEN, e), (0, 0), 3) for c in range(3)]).max(2) > s["t"]) & (area > 0)
            if "board" in s:
                core = (a.max(2) > 90) & (area > 0); glass = area.astype(np.float32)
                if "skip" in s: sx0, sy0, sx1, sy1 = s["skip"]; q = core[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0]; q &= a.min(2)[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0] > 205
            z = 15 if "board" in s else max(5, s["k"] // 3 | 1) if "band" in s else 7 if small else 23 if "marks" in s else 13
            k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (z, z))
            hole = (cv2.dilate(core.astype(np.uint8), k) > 0) & (glass > 0)
            if s.get("all"): hole = area > 0   # letters fade into a reflection: clear the whole strip
            # fill the hole from its rim: relax towards the average of the neighbours, coarse to fine
            fill = a.copy(); fill[hole] = np.median(a[~hole & (glass > 0)], 0)
            for sz in (41, 21, 11, 5, 3):
                den = np.maximum(cv2.blur(glass, (sz, sz), borderType=cv2.BORDER_REPLICATE), 1e-4)[..., None]
                for _ in range(120):
                    fill[hole] = (cv2.blur(fill * glass[..., None], (sz, sz), borderType=cv2.BORDER_REPLICATE) / den)[hole]
            rng = np.random.default_rng(4); fill[hole] += rng.normal(0, 1.1, (int(hole.sum()), 1))
            lum = (a - fill).max(2)
            full = cv2.dilate(cv2.morphologyEx(np.where(core, lum, 0), cv2.MORPH_CLOSE, k), k); full = np.maximum(full, 60)
            al = np.clip((lum - 3) / (full * .8), 0, 1) * hole
            al[cv2.erode(core.astype(np.uint8), np.ones((3, 3))) > 0] = 1
            col = np.clip((a - (1 - al[..., None]) * fill) / np.maximum(al[..., None], .02), 0, 255)
            Image.fromarray(np.clip(fill, 0, 255).astype(np.uint8)).save(os.path.join(HERE, D, f"{name[:6]}-{s['id']}.webp"), quality=94, method=6)
            yy, xx = np.mgrid[y0:y1, x0:x1]
            own = {}
            if "marks" in s:
                m0, m1 = s["marks"]; zone = (core & (xx >= m0)).astype(np.uint8)
                if "board" in s: zone = cv2.morphologyEx(zone, cv2.MORPH_OPEN, np.ones((7, 7)))   # not the board's lit edge
                n, lab, st, cen = cv2.connectedComponentsWithStats(zone)
                if small: cutx = [163.4, 171.0, 178.8]; idx = sum((xx >= c).astype(int) for c in cutx)
                else:
                    big = [i for i in range(1, n) if st[i][4] > 200]; big.sort(key=lambda i: cen[i][1])
                    tops = sorted(big, key=lambda i: -st[i][3])[:4]; dots = [i for i in big if i not in tops]
                    assert len(dots) == 4, (len(big), st)
                    idx = np.zeros(zone.shape, int); best = np.full(zone.shape, 1e9)
                    for grp in (tops, dots):
                        for j, i in enumerate(sorted(grp, key=lambda i: cen[i][0])):
                            d = cv2.distanceTransform((lab != i).astype(np.uint8), cv2.DIST_L2, 5); idx[d < best] = j; best = np.minimum(d, best)
                for j in range(4): own[f"m{j+1}"] = (xx >= m0) & (idx == j)
            rec = dict(id=s["id"], plate=s["plate"], line=s.get("line"), poly=s.get("band") or s.get("board"), up=s.get("up"), dx=s.get("dx", 0), delay=s["delay"], parts=[])
            for p in s["parts"]:
                zone = own[p[0]] if p[1] == "m" else (xx >= p[3]) & (xx < p[4])
                m = al * zone; ys, xs = np.where(m > .02)
                X0, X1, Y0, Y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
                Image.fromarray(np.dstack([col, m * 255])[Y0:Y1, X0:X1].round().astype(np.uint8)).save(os.path.join(HERE, D, f"{name[:6]}-{s['id']}-{p[0]}.webp"), quality=94, method=6, exact=False)
                rec["parts"].append([p[0], p[1], p[2], int(x0 + X0), int(y0 + Y0), int(X1 - X0), int(Y1 - Y0)])
            out[name]["sets"].append(rec)
    json.dump(out, open(MAP, "w"), indent=1)

def play(r, ver, html):
    """Wrap each photograph in the figures html and lay its screens over it."""
    def over(name, o):
        n = name[:6]; inner = ""
        im = lambda f, x, y, w, h, a="": f'<image href="{r}{D}{f}.webp?v={ver}" x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="none"{a}/>'
        for s in o["sets"]:
            x0, y0, x1, y1 = s["plate"]; lx, ly, lx1, ly1 = s["line"] or (0, 0, 0, 0); up = s.get("up") or ly1 - ly; i = f"vx-{n}-{s['id']}"
            win = "M" + "L".join(f"{x} {y}" for x, y in s["poly"]) + "Z" if s.get("poly") else f"M{lx} {ly}H{lx1}V{ly1}H{lx}Z"
            words = "".join(im(f"{n}-{s['id']}-{p}", *b, a=f' class="vx-w" style="--i:{k};--up:{up}px;--dx:{s.get("dx", 0)}px"') for p, t, k, *b in s["parts"] if t == "w")
            marks = "".join(im(f"{n}-{s['id']}-{p}", *b, a=f' class="vx-m vx-m{k}"') for p, t, k, *b in s["parts"] if t == "m")
            inner += (f'<g style="--d:{s["delay"]}s"><clipPath id="{i}"><path d="{win}"/></clipPath>'
                      + im(f"{n}-{s['id']}", x0, y0, x1 - x0, y1 - y0) + f'<g clip-path="url(#{i})">{words}</g>{marks}</g>')
        return f'<svg class="vx {KIND[n]}" viewBox="0 0 {o["w"]} {o["h"]}" preserveAspectRatio="xMidYMid slice" aria-hidden="true">{inner}</svg>'
    for name, o in json.load(open(MAP)).items():
        html, k = re.subn(rf'<img [^>]*{name[:6]}-[^>]*>', lambda m: f'<div class="vx-box">{m[0]}{over(name, o)}</div>', html, count=1)
        assert k == 1, name
    return html

if __name__ == "__main__":
    import sys; cut(sys.argv[1:])
