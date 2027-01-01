"""Pratt President Holiday Card, 2017: front and back with the spheres loose, the fold line taken out.

    python3 holiday_card.py     # writes assets/pratt/holiday-sphere-{front,back}.webp, holiday-text.webp and holiday_card.json

One whole sphere is cut from each side; every sphere of the card is that one again, its place and size fitted to the printed card.
js/holiday-card.js moves them; with no script or reduced motion they stay where they are printed.
"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
CAP = "Pratt President Holiday Card, 2017"
# centre x, centre y, width in thousandths of the card's width, from the back to the front
GUESS = {"front": [(727, 159, 325), (527, 334, 308), (275, 328, 248), (112, 187, 262), (409, 73, 422), (850, 214, 262), (785, 533, 237), (500, 775, 262)],
         "back": [(149, 144, 262), (533, 243, 312), (317, 349, 362), (850, 144, 262), (785, 464, 238), (499, 706, 264), (287, 1036, 424), (719, 1103, 322)]}
SRC = {"front": ("holiday-card-front-2175", 6), "back": ("holiday-card-back-1508", 6)}

def html(r, ver):
    d = json.load(open(os.path.join(HERE, "holiday_card.json"))); a = f"{r}assets/pratt/"; out = []
    for side in ("front", "back"):
        ar = d["ratio"][side]
        balls = "".join(f'<img class="hc-ball" src="{a}holiday-sphere-{side}.webp?v={ver}" alt="" style="left:{(x-w/2)/10:.2f}%;top:{(y-w*ar/2)/d["h"]*100:.2f}%;width:{w/10:.2f}%;aspect-ratio:1/{ar:.4f}" decoding="async">' for x, y, w in d[side])
        text = f'<img class="hc-text" src="{a}holiday-text.webp?v={ver}" alt="" decoding="async">' if side == "front" else ""
        alt = "Holiday card, front: mirrored spheres reflecting the Pratt campus in snow, Best wishes for a joyous year, Pratt" if side == "front" else "Holiday card, back: mirrored spheres reflecting the Pratt campus in snow"
        out.append(f'<figure class="stack-item"><div class="stack-frame hc" role="img" aria-label="{alt}" style="--h:{d["h"]}">{text}{balls}</div><figcaption>{CAP}</figcaption></figure>')
    return f'<div class="stack-row stack-pair hc-row">{"".join(out)}</div><script src="{r}js/holiday-card.js?v={ver}" defer></script>'

def cut():
    import cv2, numpy as np
    from PIL import Image
    res = {"ratio": {}, "h": 1413.8}
    for side, (name, i) in SRC.items():
        a = cv2.imread(f"assets/pratt/{name}.webp"); H, W = a.shape[:2]; k = W/1000; x, y, w = GUESS[side][i]; R = int(w*k*.56); cx, cy = int(x*k), int(y*k)
        c = a[cy-R:cy+R, cx-R:cx+R]; m = (c.min(2) < 246).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3)))
        n, lab, st, _ = cv2.connectedComponentsWithStats(m); m = (lab == 1+np.argmax(st[1:, 4])).astype(np.uint8)
        e = cv2.convexHull(max(cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=len))
        # the outline as radius by angle, eased, then drawn a pixel and a half inside
        hull = np.zeros(m.shape, np.uint8); cv2.fillPoly(hull, [e], 1); bx, by, bw, bh = cv2.boundingRect(e); ox, oy = bx+bw/2, by+bh/2
        t = np.linspace(0, 2*np.pi, 720, endpoint=False); rad = np.array([max(q for q in np.arange(R*.6, R*1.2, .5) if hull[min(2*R-1, max(0, int(oy+q*np.sin(s)))), min(2*R-1, max(0, int(ox+q*np.cos(s))))]) for s in t])
        g = np.exp(-.5*(np.arange(-40, 41)/14)**2); g /= g.sum(); rad = np.convolve(np.r_[rad[-40:], rad, rad[:40]], g, "valid")-1.8
        P = np.c_[ox+rad*np.cos(t), oy+rad*np.sin(t)]; al = np.zeros((4*2*R, 4*2*R), np.uint8); cv2.fillPoly(al, [np.round((P*4+1.5)*16).astype(np.int32)], 255, cv2.LINE_AA, 4); al = cv2.resize(al, (2*R, 2*R), interpolation=cv2.INTER_AREA)
        l, tp, r_, b = int(P[:, 0].min()), int(P[:, 1].min()), int(np.ceil(P[:, 0].max()))+1, int(np.ceil(P[:, 1].max()))+1
        ball = np.dstack([c, al])[tp:b, l:r_]; ar = ball.shape[0]/ball.shape[1]; res["ratio"][side] = round(ar, 4)
        Image.fromarray(cv2.cvtColor(ball, cv2.COLOR_BGRA2RGBA)).save(f"assets/pratt/holiday-sphere-{side}.webp", quality=92, method=6)
        # fit all of them to the print
        q = .4; card = cv2.resize(a, (400, round(H*400/W)), interpolation=cv2.INTER_AREA).astype(np.float32); hh = card.shape[0]; pad = 200; pre = ball.astype(np.float32); pre[..., :3] *= pre[..., 3:]/255
        use = np.ones((hh, 400), np.float32); use[270:296] = 0; use[int(925*q):] = 1 if side == "back" else 0
        def comp(ps):
            o = np.full((hh+2*pad, 400+2*pad, 3), 255, np.float32)
            for X, Y, w_ in ps:
                s = w_*q/pre.shape[1]; hs = s*pre.shape[1]/2; M = np.float32([[s, 0, X*q-w_*q/2+pad], [0, s, Y*q-w_*q*ar/2+pad]])
                f = cv2.warpAffine(cv2.GaussianBlur(pre, (0, 0), .35/s), M, (o.shape[1], hh+2*pad), flags=cv2.INTER_LINEAR); o = o*(1-f[..., 3:]/255)+f[..., :3]
            return o[pad:-pad, pad:-pad]
        err = lambda ps: float((np.abs(comp(ps)-card).mean(2)*use).mean())
        ps = [list(p) for p in GUESS[side]]; best = err(ps); start = best
        for step in (8, 4, 2, 1, .5):
            moved = True; rounds = 0
            while moved and rounds < 6:
                moved = False; rounds += 1
                for p in ps:
                    for j in range(3):
                        for d in (step, -step):
                            p[j] += d; v = err(ps)
                            if v < best-1e-4: best = v; moved = True; break
                            p[j] -= d
        print(side, ball.shape, "misfit", round(start, 2), "to", round(best, 2)); res[side] = [[round(v, 1) for v in p] for p in ps]
        cv2.imwrite(os.path.join(os.environ.get("CHECK", "."), f"hc-{side}.png"), np.hstack([card, comp(ps)])) if os.environ.get("CHECK") else None
        if side == "front":
            t_ = np.asarray(Image.open(f"assets/pratt/{name}.webp").convert("RGB")).copy(); t_[:int(930*k)] = 255; Image.fromarray(t_).save("assets/pratt/holiday-text.webp", quality=90, method=6)
    json.dump(res, open("holiday_card.json", "w"))

if __name__ == "__main__": cut()
