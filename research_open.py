"""The Open Studios clips: whole frames, every movement once, and one grade for all of them.

Each shot is cleaned over time, balanced to neutral, and lit again: the room goes down a little and a soft pool of light
falls on the artist, windows roll off instead of clipping, cloth and skin get their detail back. The film was shot at
30 frames a second and plays here at 24, as cinema does, so every gesture is a fifth slower.

    python3 research_open.py <artists film, 1920x1080> <ffmpeg> [one clip | stills folder]
"""
import os, subprocess, sys
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "assets/research/")
W, H = 1920, 1080
# start, end, width; light: x, y, rx, ry, strength of the pool; crisp: less on faces near the camera; room: level outside it; bal: b, g, r; lift: shadows; sat
SHOTS = {
    "open-1": dict(t=(23.5, 30.45), w=1440, light=(1010, 330, 620, 620, .80), room=.40, bal=(.985, 1, 1.02), lift=.10, sat=1.14),
    "open-2": dict(crisp=.5, t=(3.3, 6.25), w=1440, light=(960, 520, 520, 620, .48), room=.42, bal=(1.05, 1.005, .975), lift=.10, sat=1.08),
    "open-3": dict(t=(79.05, 87.1), w=1920, light=(930, 520, 430, 640, .85), room=.62, bal=(.97, 1, 1.02), lift=.16, sat=1.08),
    "open-4": dict(t=(101.95, 104.6), w=1440, light=(1000, 560, 330, 620, .75), room=.62, bal=(1.05, 1, .98), lift=.12, sat=1.06),
    "open-8": dict(t=(48.25, 50.15), w=1440, light=(950, 480, 420, 680, 1.35), room=.66, bal=(.97, 1, 1.02), lift=.22, sat=1.10),
    "open-6": dict(t=(69.6, 76.6), w=1920, light=(990, 440, 520, 640, .75), room=.40, bal=(1.03, 1, .985), lift=.12, sat=1.10),
    "open-7": dict(crisp=.5, t=(89.25, 91.8), w=1440, light=(980, 420, 520, 660, .30), room=.46, bal=(.985, 1, 1.01), lift=.12, sat=1.04),
    "open-10": dict(crisp=.5, t=(92.0, 96.9), w=1440, light=(960, 520, 520, 620, .95), room=.42, bal=(1.05, 1.005, .975), lift=.12, sat=1.08),
    "open-11": dict(crisp=.5, t=(109.35, 117.75), w=1920, crop="1760:990:80:0", light=(980, 520, 560, 680, .30), room=.46, bal=(.985, 1, 1.01), lift=.12, sat=1.04),   # the credits run along the foot
}
LUM = np.array([.0722, .7152, .2126], "float32")
LIN = (np.arange(256) / 255.0).astype("float32") ** 2.2
GRAIN = [cv2.GaussianBlur(np.random.default_rng(k).normal(0, 2.0, (H, W)).astype("float32"), (0, 0), .7)[..., None] for k in range(6)]

def setup(s):
    x0, y0, rx, ry, a = s["light"]; y, x = np.mgrid[0:H, 0:W].astype("float32")
    d = ((x - x0) / rx) ** 2 + ((y - y0) / ry) ** 2
    return (s["room"] + (1 + a - s["room"]) * np.exp(-d * .75))[..., None].astype("float32") * np.array(s["bal"], "float32")
def blur(y, r, k=4):
    s = cv2.resize(y, (W // k, H // k), interpolation=cv2.INTER_AREA); return cv2.resize(cv2.GaussianBlur(s, (0, 0), r / k), (W, H), interpolation=cv2.INTER_LINEAR)
def edge_blur(y, r=12, eps=.006, k=4):
    """Guided filter: the big shapes of light, without halos at their edges."""
    s = cv2.resize(y, (W // k, H // k), interpolation=cv2.INTER_AREA); b = lambda v: cv2.boxFilter(v, -1, (2 * r + 1,) * 2)
    m = b(s); v = b(s * s) - m * m; a = v / (v + eps); c = m - a * m
    up = lambda v: cv2.resize(b(v), (W, H), interpolation=cv2.INTER_LINEAR); return up(a) * y + up(c)

def grade(f, s, L, n=0):
    lin = LIN[f] * L; lin = lin + .05 * cv2.merge([blur(np.clip(c - .8, 0, 1), 46, 8) for c in cv2.split(lin)])            # a little bloom off the windows
    y = np.maximum(lin @ LUM, 1e-5); p = y ** (1 / 2.2)                                                                     # brightness as the eye sees it
    base = edge_blur(p); det = p - base
    b = base + s["lift"] * base * np.exp(-base * 5.5) * 1.6                                                                  # shadows open
    b = np.clip(b, 0, 1.6); b = b + .34 * (b - .42) * np.exp(-((b - .42) / .30) ** 2)                                       # contrast in the middle
    b = np.where(b < .78, b, .78 + .27 * (1 - np.exp(-(b - .78) / .20)))                                                     # shoulder: whites keep their folds
    fine = p - cv2.GaussianBlur(p, (0, 0), 1.3); fine = np.sign(fine) * np.maximum(np.abs(fine) - .004, 0)                  # grain is left alone
    q = np.clip(b + (1 + .22 * s.get("crisp", 1)) * det + .7 * s.get("crisp", 1) * np.clip(fine, -.05, .035), 0, 1.02); q = np.clip((q - .018) / .982, 0, None)
    o = (lin / y[..., None]) ** (1 / 2.2)                                                                                    # colour apart from brightness
    o = o * q[..., None]; g = (o @ LUM)[..., None]
    sat = 1 + (s["sat"] - 1) * np.clip(1 - np.abs(g - .45) / .45, 0, 1); sat = sat * (1 - .7 * np.clip((g - .84) / .14, 0, 1)); o = g + (o - g) * sat
    o += np.array([.008, 0, -.006], "float32") * (1 - np.clip(g / .35, 0, 1)) + np.array([-.008, 0, .008], "float32") * np.clip((g - .4) / .4, 0, 1) * np.clip((1 - g) / .2, 0, 1)   # cool shadows, warm light
    return np.clip(o * 255 + GRAIN[n % 6] * (1 - .6 * g), 0, 255).astype("uint8")

def frames(film, ff, s, a, n=None):
    v = (f'crop={s["crop"]},scale={W}:{H}:flags=lanczos,' if "crop" in s else "") + "hqdn3d=2:1.5:5:4"
    c = [ff, "-v", "error", "-nostdin", "-ss", f"{a}", "-i", film, "-an", "-vf", v, "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"]
    p = subprocess.Popen(c, stdout=subprocess.PIPE)
    while len(b := p.stdout.read(W * H * 3)) == W * H * 3: yield np.frombuffer(b, "uint8").reshape(H, W, 3)
    p.wait()

def render(film, ff, name):
    from PIL import Image
    cv2.setNumThreads(2); s = SHOTS[name]; L = setup(s); a, b = s["t"]; w = s["w"]; h = w * 9 // 16
    p = subprocess.Popen([ff, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "24000/1001", "-i", "-", "-vf", f"scale={w}:{h}:flags=lanczos:out_color_matrix=bt709,format=yuv420p", "-c:v", "libx264", "-preset", "slow",
                          "-crf", "22", "-threads", "3", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", OUT + name + ".mp4"], stdin=subprocess.PIPE)
    for n, f in enumerate(frames(film, ff, s, a, int((b - a) * 29.97))):
        g = grade(f, s, L, n)
        if n == 0: Image.fromarray(g[:, :, ::-1]).resize((w, h), Image.LANCZOS).save(OUT + name + ".webp", quality=84, method=6)
        p.stdin.write(g.tobytes())
    p.stdin.close(); p.wait(); return name, n + 1

if __name__ == "__main__":
    film, ff = sys.argv[1:3]; what = sys.argv[3] if len(sys.argv) > 3 else ""
    if what in SHOTS: print(*render(film, ff, what))
    elif what:
        for k, s in SHOTS.items():
            f = list(frames(film, ff, s, s["t"][0] + (s["t"][1] - s["t"][0]) * .62, 3))[-1]; cv2.imwrite(os.path.join(what, k + ".png"), np.hstack([f, grade(f, s, setup(s))]))
    else:
        from concurrent.futures import ThreadPoolExecutor      # one process a clip, the longest first
        with ThreadPoolExecutor(4) as ex: list(ex.map(lambda k: subprocess.run([sys.executable, __file__, film, ff, k], check=True), sorted(SHOTS, key=lambda k: SHOTS[k]["t"][0] - SHOTS[k]["t"][1])))
