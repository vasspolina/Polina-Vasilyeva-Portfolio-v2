"""The light and colour of the font film: one grade for the stills and for the whole film.

The camera never moves, so the noise is taken out over time; the brown wall is balanced to a neutral grey that matches
Ouliana's side, and a soft pool of light falls where each of them works, as if the room had been lit for the shoot.

    python3 research_grade.py <font film, 2000x878> <ffmpeg> stills | film <1..16>
    python3 research_grade.py <folder with the first cuts> <ffmpeg> again letter-<1..15> | font-7
"""
import os, subprocess, sys
import cv2, numpy as np
cv2.setNumThreads(1)
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "assets/research/")
W, H, FPS = 1988, 736, 25          # both halves, inside the film's black border
HALF = 1000                        # Ouliana's half starts here

def pool(cx, cy, rx, ry, w, h):
    y, x = np.mgrid[0:h, 0:w].astype("float32"); return np.exp(-(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2))
def curve(lift, gamma, knee):
    """Levels, then a shoulder so that faces and paper keep their detail."""
    x = np.arange(0, 1024) / 1023 * 4; y = np.clip((x - lift) / (1 - lift), 0, None) ** gamma
    return np.where(y < knee, y, knee + (1 - knee) * (1 - np.exp(-(y - knee) / (1 - knee)))).astype("float32")
def light():
    w, h = HALF, H; L = .78 + 1.6 * pool(530, 320, 440, 380, w, h) + .7 * pool(530, 680, 520, 100, w, h)
    y, x = np.mgrid[0:h, 0:w].astype("float32"); box = lambda x0, x1, y1: np.clip((x - x0 + 9) / 9, 0, 1) * np.clip((x1 + 9 - x) / 9, 0, 1) * np.clip((y1 + 9 - y) / 9, 0, 1)
    L *= (1 - .965 * box(188, 280, 54)) * (1 - .9 * box(676, 780, 26))                   # the two ceiling lamps go down
    w = W - HALF; R = .74 + .34 * pool(470, 330, 560, 420, w, h) + .2 * pool(470, 660, 560, 110, w, h)
    return np.hstack([L, R]).astype("float32")[..., None]
LIGHT = light()
BAL = np.ones((1, W, 3), "float32"); BAL[:, :HALF] = (1.13, 1.06, .95); BAL[:, HALF:] = (.99, 1.0, 1.02)   # b, g, r
CL, CR = curve(.066, .74, .74), curve(.03, .86, .80)
GRAIN = np.random.default_rng(7).normal(0, .9, (8, H, W, 1)).astype("float32")

# the sheet on Ouliana's wall, corner by corner, a little inside its edge
SHEET = np.zeros((H, W), "float32"); cv2.fillPoly(SHEET, [np.array([[HALF + 2, 60], [W, 91], [W, 372], [HALF + 2, 357]], "int32")], 1); SHEET = cv2.GaussianBlur(SHEET, (0, 0), 1.2)
def skin(f):
    """Face and hands under the new light: bright parts roll off as a whole, so skin keeps its colour instead of bleaching."""
    y = f[:, :HALF] @ np.array([.114, .587, .299], "float32"); k = np.where(y > .34, .34 + .30 * (1 - np.exp(-(y - .34) / .30)), y) / np.maximum(y, 1e-4)
    f[:, :HALF] *= cv2.GaussianBlur(k.astype("float32"), (0, 0), .8)[..., None]; return f
def paper(o):
    """The sheet is white to its corners; paint, hair, cloth, skin (warm, where paper is not) and the soft shadow of the arm stay as they are."""
    m = o.mean(2); c = np.maximum(o[..., 2] - o[..., 0], 0); a = np.clip((m - .50) / .22, 0, 1); a = a * a * (3 - 2 * a) * np.clip(1 - (cv2.GaussianBlur(c, (0, 0), 1.5) - .030) / .040, 0, 1) * SHEET
    w = np.clip(m * 1.20, 0, .985); return o + (w[..., None] - o) * a[..., None]

def grade(f, n=0, sharp=.55):
    """f: one frame, 8 bit or float, W x H."""
    f = skin(f.astype("float32") / 255 * BAL * LIGHT); i = np.clip(f * 1023 / 4, 0, 1023).astype("int32")
    o = np.hstack([CL[i[:, :HALF]], CR[i[:, HALF:]]]); g = o.mean(2, keepdims=True); o = g + (o - g) * np.where(np.arange(W) < HALF, .92, .96)[None, :, None].astype("float32")
    r = o[:, HALF:]; m = r.mean(2, keepdims=True); c = np.abs(r - m).max(2, keepdims=True)                      # the paper is white, not yellow and violet
    o[:, HALF:] = m + (r - m) * (.3 + .7 * np.clip((c - .05) / .06, 0, 1))
    l = o[:, :HALF]; m = l.mean(2, keepdims=True); c = np.abs(l - m).max(2, keepdims=True) / (m + .08)           # nor is the wall brown
    o[:, :HALF] = m + (l - m) * (.22 + .78 * np.clip((c - .10) / .13, 0, 1) * np.clip((m - .10) / .12, 0, 1))     # no red rim where skin meets the dark
    o = paper(o)
    if sharp: o = o + sharp * (o - cv2.GaussianBlur(o, (0, 0), 1.6))
    o[:, HALF - 3:HALF + 3] = 0
    return np.clip(o * 255 + GRAIN[n % 8], 0, 255).astype("uint8")

def frames(film, ff, t0, n, denoise="hqdn3d=2.5:2:7:6"):
    p = subprocess.Popen([ff, "-v", "error", "-ss", f"{t0}", "-i", film, "-an", "-vf", f"crop={W}:{H}:4:74,{denoise}", "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        yield np.frombuffer(b, "uint8").reshape(H, W, 3)
    p.wait()

def still(film, ff, t):
    """One clean frame: the middle of nine, each pixel averaged only with the moments when it did not move."""
    F = np.stack(list(frames(film, ff, t - .16, 9, "null"))).astype("float32"); m = F[4]
    b = cv2.GaussianBlur(m, (0, 0), 1.2); w = np.stack([np.exp(-(np.abs(cv2.GaussianBlur(x, (0, 0), 1.2) - b).max(2, keepdims=True) / 5) ** 2) for x in F])
    return (F * w).sum(0) / w.sum(0)

# the film, letter by letter, in seconds; the last piece runs to the two of them walking out
LETTERS = [(0, 14.5), (16, 31), (33.5, 53.5), (55.5, 86.5), (89.5, 107), (113.5, 129), (131.5, 143), (143, 152), (152, 164.5), (165, 176), (176.5, 192), (205, 227), (227, 239), (243, 259.5), (261, 299.6)]
SHOTS = [17.2, 43, 127.1]; LAST = 296.9      # the snapshots: the same moment on both sides; the last one whole
# the pose of each letter: frame of its piece, left edge of the picture in the 1400 wide clip
POSE = [(113, 69), (140, 194), (270, 284), (419, 310), (316, 24), (348, 115), (63, 197), (103, 235), (195, 306), (57, 310), (274, 310), (225, 88), (87, 211), (292, 270), (332, 310)]

def room(F):
    """The room as it stands through a piece: the mean of the moments when nothing moves there, finer than 8 bits."""
    F = np.stack(F).astype("float32"); md = np.median(F, 0); w = (np.abs(F - md).max(3, keepdims=True) < 7).astype("float32"); return (F * w).sum(0) / np.maximum(w.sum(0), 1) * (w.sum(0) > 0) + md * (w.sum(0) == 0)
def settle(f, bg):
    """Polina's half: the empty wall comes from the room, without noise or compression blocks. Her clothes are two or three
    levels off the wall, so the test is the smoothed difference, sign and all, and it errs on the side of what was filmed."""
    f = f.astype("float32"); l = f[:, :HALF]; d = np.maximum(np.abs(cv2.GaussianBlur(l - bg, (0, 0), 3)).max(2), np.abs(cv2.GaussianBlur(l - bg, (0, 0), 7)).max(2) * 1.3)
    a = np.clip((d - .9) / 1.1, 0, 1); a = cv2.GaussianBlur(cv2.dilate(a, np.ones((9, 9), "uint8")), (0, 0), 4)[..., None]; f[:, :HALF] = bg + (l - bg) * a; return f
def empty(folder, ff):
    """Polina's wall with nobody in front of it, from every piece at once: she stands somewhere else in each."""
    at = os.path.join(folder, "room.npy")
    if not os.path.exists(at): np.save(at, room([f[:, :HALF].copy() for i in range(1, 16) for n, f in enumerate(pieces(os.path.join(folder, f"letter-{i}.mp4"), ff)) if n % 75 == 20]))
    return np.load(at)

def pieces(src, ff):
    """A piece again from its first cut (git show 7bdfd97:assets/research/letter-1.mp4), when the whole film is not at hand."""
    p = subprocess.Popen([ff, "-v", "error", "-i", src, "-an", "-vf", f"deblock=filter=weak:block=8,hqdn3d=1.5:1.5:2.5:2.5,scale={W}:{H}:flags=lanczos", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    while len(b := p.stdout.read(W * H * 3)) == W * H * 3: yield np.frombuffer(b, "uint8").reshape(H, W, 3)
    p.wait()
def reclip(folder, ff, name):
    src = os.path.join(folder, name + ".mp4"); bg = empty(folder, ff)
    tmp = os.path.join(folder, name + ".new.mp4")
    p = subprocess.Popen([ff, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-vf", "format=yuv420p", "-threads", "2", "-c:v", "libx264", "-preset", "slow", "-crf", "22", "-movflags", "+faststart", tmp], stdin=subprocess.PIPE)
    for n, f in enumerate(pieces(src, ff)):
        g = grade(settle(f, bg), n)
        if n == 0: first = g
        p.stdin.write(g.tobytes())
    p.stdin.close(); assert p.wait() == 0
    import shutil; shutil.move(tmp, OUT + name + ".mp4"); save(first, name, None, 84)      # only a whole piece replaces the old one

def save(im, name, w=None, q=86):
    from PIL import Image
    if w: im = cv2.resize(im, (w, round(im.shape[0] * w / im.shape[1])), interpolation=cv2.INTER_LANCZOS4)
    Image.fromarray(im[:, :, ::-1]).save(OUT + name + ".webp", quality=q, method=6)

def stills(film, ff):
    for i, t in enumerate(SHOTS, 1):
        g = grade(still(film, ff, t)); save(g[:, :HALF - 4], f"shot-{i}a", 1400); save(g[:, HALF + 4:], f"shot-{i}b", 1400)
    save(grade(still(film, ff, LAST)), "shot-4", 2000)
    for i, ((f, x), (t0, _)) in enumerate(zip(POSE, LETTERS), 1):
        g = grade(still(film, ff, t0 + f / FPS)); k = W / 1400; x = int(x * k); w = round(390 * k); save(g[:, x:x + w], f"pose-{i}", 780, 84)

def clip(film, ff, name, a, b):
    o = OUT + name; p = subprocess.Popen([ff, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-vf", "scale=1600:592:flags=lanczos,format=yuv420p",
                                          "-threads", "2", "-c:v", "libx264", "-preset", "slow", "-crf", "24", "-movflags", "+faststart", o + ".mp4"], stdin=subprocess.PIPE)
    for n, f in enumerate(frames(film, ff, a, int((b - a) * FPS))):
        g = grade(f, n)
        if n == 0: save(g, name, 1600, 82)
        p.stdin.write(g.tobytes())
    p.stdin.close(); p.wait()

if __name__ == "__main__":
    film, ff, what = sys.argv[1:4]
    if what == "stills": stills(film, ff)
    if what == "again": reclip(film, ff, sys.argv[4])         # <folder with the first cuts> <ffmpeg> again letter-3
    if what == "film":       # one piece per run, so that several can run side by side: film 1 .. film 16
        i = int(sys.argv[4]); clip(film, ff, *((f"letter-{i}", *LETTERS[i - 1]) if i < 16 else ("font-7", 286, 298)))
