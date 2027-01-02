"""The font film for the page: Polina and Ouliana, cut upright from the master, letter by letter.

The master (Polina_ouliana_fin-034.mov, 1920 x 1142, on the hard drive) is far sharper than the file on Vimeo, but there the
two pictures overlap: Ouliana's legs are behind Polina on the first letters. The Vimeo film is laid exactly under the master
(research_film.json) and only shows where the master has nothing. Noise goes by following the movement through five
frames and averaging along it, so that hair, face and cloth stay as filmed.

    python3 research_film.py <master> <vimeo film> plates | look <out.png> <t> <x Polina> <x Ouliana> | clip <1..15> | squares [n ...] | poses [n ...]
Encodes with the x264 of VLC.
"""
import json, os, subprocess, sys, tempfile
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "assets/research/")
J = json.load(open(os.path.join(HERE, "research_film.json")))
FPS, LATE = 30000 / 1001, J["late"]                       # the two halves of the Vimeo film run this much ahead of the master, each by its own
H736, S = 736, 1.5                                        # the room in the pixels of the Vimeo film, and how much larger it is rendered
SIDE = {"P": dict(x=4, w=1000, H=np.array(J["polina"]), box=(42, 406, 1163, 1046)), "O": dict(x=1008, w=984, H=np.array(J["ouliana"]), box=(756, 4, 1882, 668))}
W34, TOP, TALL = 502, 34, 670                                                 # an upright crop, 3 to 4, head to floor with room for a raised hand
CACHE = os.path.join(os.environ.get("TMPDIR", tempfile.gettempdir()), "research_plates.npz")
LUM = np.array([.114, .587, .299], "float32")

def top(a): b, g, r = cv2.split(a); return cv2.max(cv2.max(b, g), r)      # the brightest channel

def calm(w):
    """The averaged wall without the grain that the codec left in it: levels a grey or two apart run together, edges stay."""
    w = w.astype("float32"); f = np.clip((np.arange(w.shape[0]) - 925) / 25, 0, 1)[:, None, None]      # the floor keeps its texture
    b = w
    for _ in range(3): b = cv2.bilateralFilter(b, 15, 5, 5)
    return b * (1 - f) + cv2.bilateralFilter(w, 7, 5, 2) * f

def frames(cap, t, n):
    cap.set(cv2.CAP_PROP_POS_MSEC, max(0, t) * 1000)
    for _ in range(n):
        ok, f = cap.read()
        if not ok: return
        yield f

class View:
    """One side of the film through an upright window, x from its left edge."""
    def __init__(s, side, x, w=W34, y=TOP, h=TALL, k=S):
        d = SIDE[side]; s.side, s.k = side, k; s.w, s.h = round(w * k / 2) * 2, round(h * k / 2) * 2
        u, v = np.meshgrid((np.arange(s.w) + .5) / k - .5 + x + d["x"], (np.arange(s.h) + .5) / k - .5 + y + 74); s.u, s.v = u.astype("float32"), v.astype("float32")
        p = cv2.perspectiveTransform(np.dstack([u, v]).astype("float64").reshape(1, -1, 2), d["H"]).reshape(s.h, s.w, 2).astype("float32"); s.p = p
        x0, y0, x1, y1 = d["box"]; e = np.minimum.reduce([p[..., 0] - x0, x1 - p[..., 0], p[..., 1] - y0, y1 - p[..., 1]])
        if side == "O": e = np.minimum(e, np.maximum((p[..., 0] - 1172) / 3, 398 - p[..., 1]))        # Polina's picture lies over the lower left
        s.m = np.clip(e / (26 if side == "P" else 9), 0, 1)[..., None]
        s.a = [int(max(0, np.floor(p[..., 0].min()) - 6)), int(max(0, np.floor(p[..., 1].min()) - 6)), int(min(1920, p[..., 0].max() + 7)), int(min(1142, p[..., 1].max() + 7))]
        P = np.load(CACHE); s.fit = P["fit" + side]; s.wall = s.master(calm(P["wall"])) if side == "P" else None; s.paper = P["paper"]
        s.streak = cv2.blur(np.clip(s.master(P["wall"].astype("float32")) - s.wall, -4, 4), (1, 121)) if side == "P" else None      # the columns of the sensor, the same in every frame
        s.grade = s.polina if side == "P" else s.ouliana
        s.u = np.clip(s.u, d["x"] + 3, d["x"] + d["w"] - 8).astype("float32")
        s.X, s.Y = (u - d["x"]).astype("float32"), (v - 74).astype("float32"); s.fill_all = s.m.min() >= 1; s.rng = np.random.default_rng(3)
    def master(s, f): return cv2.remap(f, s.p[..., 0], s.p[..., 1], cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
    def under(s, g):
        if s.side == "P":                                 # the two ceiling lamps go out, and the dark is smooth
            g = g.copy()
            for x0, x1, y1 in ((176, 292, 66), (664, 794, 40)): g[74:74 + y1, 4 + x0:4 + x1] = cv2.GaussianBlur(g[74 + y1:74 + y1 + 24, 4 + x0:4 + x1], (0, 0), 5).mean(0)
            b = cv2.GaussianBlur(g[60:300], (0, 0), 2.5); d = cv2.GaussianBlur(g[60:300].max(2), (0, 0), 2)[..., None]; a = np.clip((d.astype("float32") - 48) / 20, 0, 1); g[60:300] = b + (g[60:300].astype("float32") - b) * a
        return np.stack([v * float(c[0]) + float(c[1]) for c, v in zip(s.fit, cv2.split(cv2.remap(g, s.u, s.v, cv2.INTER_CUBIC).astype("float32")))], 2).clip(0, 255).astype("float32")
    def compose(s, f, g):
        o = s.master(f)
        if s.fill_all or g is None: return o
        b = s.under(g)
        if s.side == "P": b = cv2.bilateralFilter(b, 11, 12, 5)
        return b + (o - b) * s.m
    # light and colour, 0 to 1
    def polina(s, o):
        o = np.clip(o, 0, 255) / 255; o = o * (1 + (np.array(J["balP"], "float32") - 1) * np.exp(-(o @ LUM) / .10)[..., None]); 
        if not hasattr(s, "_light"): g = lambda a, b, rx, ry: np.exp(-(((s.X - a) / rx) ** 2 + ((s.Y - b) / ry) ** 2)); s._light = (1.0 + .28 * g(500, 330, 560, 420) + .35 * g(520, 700, 700, 110))[..., None].astype("float32")
        o = o * s._light; y = np.maximum(o @ LUM, 1e-4)
        q = np.clip(y - .030, 0, None) ** .80 * 1.34; q = np.where(q < .46, q, .46 + .42 * (1 - np.exp(-(q - .46) / .42)))      # shadows open, skin rolls off
        r = o / y[..., None]; n = np.clip((top(np.abs(r - 1)) - .16) / .22, 0, 1) * np.clip((y - .05) / .05, 0, 1)          # the wall is neutral; skin, hair and shoes keep their colour
        c = 1 + (r - 1) * (.18 + .52 * n)[..., None]; return q[..., None] * c
    def ouliana(s, o):
        o = np.clip(o, 0, 255) / 255; pp = cv2.remap(s.paper, s.p[..., 0], s.p[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        on = s.sheet(); o = o * (on[..., None] * (.985 / np.maximum(pp, .3)) + (1 - on[..., None]) * np.array(J["balO"], "float32") * 1.12)
        y = (o @ LUM)[..., None]; c = top(np.abs(o - y))[..., None] / (y + .05); o = y + (o - y) * (.25 + .75 * np.clip((c - .07) / .10, 0, 1))
        y = np.maximum(y, 1e-4); q = np.clip((y - .035) / .965, 0, None) ** .97; q = np.where(q < .9, q, .9 + .1 * np.tanh((q - .9) / .1)); return o / y * q
    def sheet(s):
        if not hasattr(s, "_on"):
            m = np.zeros((1142, 1920), "float32"); cv2.fillPoly(m, [np.array(J["sheet"], "int32")], 1); s._on = cv2.remap(cv2.GaussianBlur(m, (0, 0), 1), s.p[..., 0], s.p[..., 1], cv2.INTER_LINEAR)
        return s._on
    def settle(s, o):
        """The empty wall comes from the room itself, averaged over the whole film, with no noise at all."""
        if s.wall is None: return o
        o = o - s.streak * np.clip(1.6 - cv2.GaussianBlur(top(o), (0, 0), 2) / 50, 0, 1)[..., None]
        d = cv2.bilateralFilter((o - s.wall).astype("float32"), 7, 4.5, 2.5); a = np.maximum(top(np.abs(cv2.GaussianBlur(d, (0, 0), 3))), top(np.abs(cv2.resize(cv2.GaussianBlur(cv2.resize(d, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA), (0, 0), 2), (s.w, s.h)))) * 1.4)
        a = cv2.GaussianBlur(cv2.dilate(np.clip((a - 1.1) / 1.3, 0, 1), np.ones((13, 13), "uint8")), (0, 0), 5)[..., None]; return s.wall + d * np.where(s.m > .99, a, 1)
    def finish(s, f, g, sharp=.38):
        o = s.grade(s.settle(s.compose(f, g))); b = cv2.GaussianBlur(o, (0, 0), 1.5); d = o - b; o = o + sharp * np.sign(d) * np.maximum(np.abs(d) - .009, 0)
        o = o * 255 + s.rng.normal(0, .8, o.shape[:2])[..., None]; return np.clip(o, 0, 255).astype("uint8")

LIFT = ((np.arange(256) / 255) ** .55 * 255).astype("uint8")
class Clean:
    """Frames of the master, each averaged with its neighbours along the movement."""
    def __init__(s, r=3): s.r = r; s.full = np.load(CACHE)["wall"].astype("float32"); s.room = cv2.resize(cv2.cvtColor(np.load(CACHE)["wall"].astype("float32"), cv2.COLOR_BGR2GRAY), None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA); s.dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST); s.dis.setFinestScale(1)
    def key(s, f): return cv2.LUT(cv2.resize(cv2.GaussianBlur(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (0, 0), 1.6), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), LIFT)      # movement is read at half size
    def near(s, f, box):
        """The part of the box where somebody is: the empty wall comes from elsewhere (settle)."""
        x0, y0, x1, y1 = [v // 4 for v in box]; d = np.abs(cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA).astype("float32") - s.room)[y0:y1, x0:x1]; d = cv2.GaussianBlur(d, (0, 0), 1.5) > 2.2
        ys, xs = np.where(d.any(1))[0], np.where(d.any(0))[0]
        if not len(ys): return box
        return [max(box[0], (x0 + xs[0]) * 4 - 24) // 2 * 2, max(box[1], (y0 + ys[0]) * 4 - 24) // 2 * 2, min(box[2], (x0 + xs[-1]) * 4 + 28), min(box[3], (y0 + ys[-1]) * 4 + 28)]
    def __call__(s, F, K, i, box, r=None, near=False):
        if near: box = s.near(F[i], box)
        r = s.r if r is None else min(r, s.r)
        x0, y0, x1, y1 = box; c = F[i][y0:y1, x0:x1].astype("float32"); cb = cv2.GaussianBlur(c, (0, 0), 1.2); lim = 6 + .05 * top(cb); acc, W = c.copy(), np.ones(c.shape[:2] + (1,), "float32")
        gx, gy = np.meshgrid(np.arange(x1 - x0), np.arange(y1 - y0)); k = K[i][y0 // 2:y1 // 2, x0 // 2:x1 // 2].copy()
        for j in range(max(0, i - r), min(len(F), i + r + 1)):
            if j == i: continue
            w = cv2.resize(s.dis.calc(k, K[j][y0 // 2:y1 // 2, x0 // 2:x1 // 2].copy(), None), (x1 - x0, y1 - y0)) * 2; p = cv2.remap(F[j][y0:y1, x0:x1], gx.astype("float32") + w[..., 0], gy.astype("float32") + w[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype("float32")
            e = top(np.abs(cv2.GaussianBlur(p, (0, 0), 1.2) - cb)) / lim; m = np.exp(-e * e)[..., None]; acc += p * m; W += m
        o = F[i].astype("float32"); o[y0:y1, x0:x1] = acc / W
        if near: m = np.zeros(o.shape[:2], "float32"); m[y0 + 10:y1 - 10, x0 + 10:x1 - 10] = 1; m = cv2.blur(m, (19, 19))[..., None]; o = s.full + (o - s.full) * m      # past the person the wall itself, without the noise of the moment
        return o

def run(master, vimeo, t0, n, views, r=2):
    """Finished frames from t0, one list of views for each."""
    M = cv2.VideoCapture(master); C = Clean(r); i0 = round(t0 * FPS); pre = min(r, i0); F, K = [], []; src = frames(M, (i0 - pre + .01) / FPS, n + 2 * r); U = []
    for v in views:                                       # the film underneath, on the clock of this side
        if v.fill_all: U.append(None); continue
        v0 = round(max(0, t0 - LATE[v.side]) * 25); U.append(dict(src=frames(cv2.VideoCapture(vimeo), (v0 + .01) / 25, 10 ** 6), v0=v0, n=-1, g=None))
    for f in src:
        F.append(f); K.append(C.key(f))
        if len(F) > pre + r: break
    i = pre
    for k in range(n):
        if i >= len(F): return
        out = []
        for v, u in zip(views, U):
            while u and u["n"] < max(0, round((t0 + k / FPS - LATE[v.side]) * 25) - u["v0"]): u["g"] = next(u["src"], u["g"]); u["n"] += 1
            out.append(v.finish(C(F, K, i, v.a, 4 if v.side == "P" else 2, v.side == "P"), u and u["g"]))
        yield out
        f = next(src, None)
        if f is not None: F.append(f); K.append(C.key(f))
        i += 1
        if i > r: F.pop(0); K.pop(0); i -= 1

def faststart(p):
    """The index of the file goes to the front, so that it plays while it loads."""
    import struct
    d = open(p, "rb").read(); at, o = {}, 0
    while o < len(d):
        n, t = struct.unpack(">I4s", d[o:o + 8]); n = struct.unpack(">Q", d[o + 8:o + 16])[0] if n == 1 else n or len(d) - o; at.setdefault(t, (o, n)); o += n
    if at[b"moov"][0] < at[b"mdat"][0]: return
    a, n = at[b"moov"]; m = bytearray(d[a:a + n])
    def walk(i, e):
        while i < e:
            z, t = struct.unpack(">I4s", m[i:i + 8])
            if t in (b"trak", b"mdia", b"minf", b"stbl"): walk(i + 8, i + z)
            if t in (b"stco", b"co64"):
                w, c = (4, ">I") if t == b"stco" else (8, ">Q")
                for k in range(struct.unpack(">I", m[i + 12:i + 16])[0]): q = i + 16 + k * w; struct.pack_into(c, m, q, struct.unpack_from(c, m, q)[0] + n)
            i += z
    walk(8, n); h = at[b"ftyp"][1]; open(p, "wb").write(d[:h] + bytes(m) + d[h:a] + d[a + n:])

def encode(frs, name, w, h, crf=21):
    tmp = tempfile.mkdtemp(); y = os.path.join(tmp, "f.yuv"); last = one = None
    M = np.array([[.0722 * 219 / 255, .7152 * 219 / 255, .2126 * 219 / 255], [.5 * 224 / 255, -.3854 * 224 / 255, -.1146 * 224 / 255], [-.0458 * 224 / 255, -.4542 * 224 / 255, .5 * 224 / 255]], "float32")
    with open(y, "wb") as f:                              # a file, not a pipe: from a pipe VLC loses the first 64 KB and every frame is shifted
        for im in frs:
            one = im if one is None else one
            q = cv2.transform(im.astype("float32"), M); last = np.concatenate([(q[..., 0] + 16.5).astype("uint8").ravel()] + [(cv2.resize(q[..., c], (w // 2, h // 2), interpolation=cv2.INTER_AREA) + 128.5).astype("uint8").ravel() for c in (1, 2)]).tobytes(); f.write(last)
        f.write(last)
    o = os.path.join(tmp, "o.mp4"); x = f"x264{{preset=slow,crf={crf},profile=high,keyint=60,aq-mode=3,psy-rd=0.6:0.0,colorprim=bt709,transfer=bt709,colormatrix=bt709}}"
    subprocess.run(["/Applications/VLC.app/Contents/MacOS/VLC", "-I", "dummy", "--demux", "rawvid", "--rawvid-fps", "30000/1001", "--rawvid-width", str(w), "--rawvid-height", str(h), "--rawvid-chroma", "I420",
                    "--sout", f"#transcode{{vcodec=h264,venc={x},acodec=none}}:std{{access=file,mux=mp4,dst={o}}}", y, "vlc://quit"], env=dict(os.environ, HOME=tmp), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    os.remove(y); ok, im = cv2.VideoCapture(o).read(); ok = ok and np.abs(cv2.GaussianBlur(im, (0, 0), 6).astype("float32") - cv2.GaussianBlur(one, (0, 0), 6)).mean() < 4; assert ok, name + ": not the picture that went in"
    import shutil; faststart(o); shutil.move(o, name); shutil.rmtree(tmp)

def save(im, name, q=86):
    from PIL import Image
    Image.fromarray(im[:, :, ::-1]).save(OUT + name + ".webp", quality=q, method=6)

def plates(master, vimeo):
    """What stays still: Polina's wall, the light on the paper, and how the colours of the two films relate."""
    M, V = cv2.VideoCapture(master), cv2.VideoCapture(vimeo); ts = np.linspace(4, 290, 90); F = np.stack([next(frames(M, t, 1)) for t in ts]); med = np.median(F[::3], 0).astype("float32")
    w = (np.abs(F.astype("float32") - med).max(3, keepdims=True) < 9); wall = (F * w).sum(0) / np.maximum(w.sum(0), 1); wall = np.where(w.sum(0) > 8, wall, med).astype("float32")
    vm = np.median(np.stack([next(frames(V, t - LATE["P"], 1)) for t in ts[::3]]), 0).astype("float32"); fit = {}
    for k, d in SIDE.items():
        x = cv2.warpPerspective(vm, d["H"], (1920, 1142)); x0, y0, x1, y1 = d["box"]; m = np.zeros((1142, 1920), bool); m[y0 + 8:y1 - 8, x0 + 8:x1 - 8] = 1
        if k == "O": m[:420] = m[390:, :1180] = 0
        else: m[:, 990:] = 0
        m &= x.sum(2) > 8; fit[k] = np.stack([np.polyfit(cv2.GaussianBlur(x, (0, 0), 3)[..., c][m].astype(float), cv2.GaussianBlur(med, (0, 0), 3)[..., c][m].astype(float), 1) for c in range(3)])
    b = np.percentile(F[::2, 20:365].astype("float32"), 88, 0) / 255; b = np.stack([cv2.GaussianBlur(cv2.morphologyEx(b[..., c], cv2.MORPH_CLOSE, np.ones((31, 31))), (0, 0), 14) for c in range(3)], 2); p = np.zeros((1142, 1920, 3), "float32") + .8; p[20:365] = b
    # inside the sheet only, carried to its edges
    m = np.zeros((1142, 1920), "float32"); q = np.array(J["sheet"], "float32"); cv2.fillPoly(m, [(q + (q.mean(0) - q) * np.float32([.03, .12])).astype("int32")], 1); g = lambda v: cv2.GaussianBlur(v, (0, 0), 24)
    p = np.where(m[..., None] > 0, p, g(p * m[..., None]) / np.maximum(g(m), 1e-3)[..., None]); np.savez(CACHE, wall=wall, paper=p.astype("float32"), fitP=fit["P"], fitO=fit["O"]); print(fit)

if __name__ == "__main__":
    a, b, what, *r = sys.argv[1:]; cv2.setNumThreads(1)
    if what == "plates": plates(a, b)
    if what == "look":        # look <out.png> <t> <x of Polina> <x of Ouliana>
        v = [View("P", float(r[2])), View("O", float(r[3]))]; o = list(run(a, b, float(r[1]), 3, v))[-1]; cv2.imwrite(r[0], np.hstack(o))
    if what == "clip":
        i = int(r[0]) - 1; c = J["clips"][i]; n = round((c["t"][1] - c["t"][0]) * FPS); first = []; w = round(W34 * S / 2) * 2
        pan = c["p"] if isinstance(c["p"], list) else None; lo = min(pan) if pan else c["p"]; v = [View("P", lo, W34 + (max(pan) - lo if pan else 0)), View("O", c["o"])]
        def gen():
            for k, (p, q) in enumerate(run(a, b, c["t"][0], n, v)):
                x = round((np.interp(k / FPS, np.arange(len(pan)) / 4, pan) - lo) * S) if pan else 0; im = np.hstack([p[:, x:x + w], q])
                if not first: first.append(im)
                yield im
        encode(gen(), OUT + f"letter-{i + 1}.mp4", w * 2, v[0].h); save(first[0], f"letter-{i + 1}", 82)
    if what == "squares":     # the two of them in squares, side by side in one film; the strip between keeps one from showing at the edge of the other
        q, k = 670, 720 / 670
        for i, c in enumerate(J["clips"]):
            if r and str(i + 1) not in r: continue
            n = round((c["t"][1] - c["t"][0]) * FPS); px = np.mean([min(c["p"]), max(c["p"])]) if isinstance(c["p"], list) else c["p"]; first = []
            v = [View("P", min(max(px - 84, 4), 460), q, TOP, q, k), View("O", min(max(c["o"] - 84, -8), 338), q, TOP, q, k)]
            def gen():
                for p, o in run(a, b, c["t"][0], n, v, 4):
                    im = np.hstack([p, np.repeat(p[:, -1:], 8, 1), np.repeat(o[:, :1], 8, 1), o])
                    if not first: first.append(im)
                    yield im
            encode(gen(), OUT + f"square-{i + 1}.mp4", 1456, 720, 22); save(first[0], f"square-{i + 1}", 84); print(i + 1, flush=True)
    if what == "poses":       # the same crop and the same scale for all fifteen, Polina in the middle
        for i, c in enumerate(J["poses"]):
            if r and str(i + 1) not in r: continue
            k = round(c["t"] * FPS); im = [o[0] for o in run(a, b, k / FPS, 1, [View("P", c["x"], 500, 34, 667, 2)], 4)][0]; save(im, f"pose-{i + 1}", 88)
