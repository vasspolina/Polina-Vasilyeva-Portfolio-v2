"""Pratt Shows 2018, billboard: the photograph at three times its size, the banner drawn sharp.

    python3 pratt_billboard.py assets/pratt/billboard-1034.webp --write     # writes assets/pratt/billboard-2018-*.webp

The only copy is 1034 pixels wide and was sharpened until its edges glowed. The glow is taken back, the picture is enlarged along its own
lines so the louvres stay straight, and the banner's edges, outline, lettering and logo are set again from the real vectors, exactly where they sit in the
photograph. The picture on the banner is the photograph's own.
"""
import sys, json
import cv2, numpy as np
from fontTools.svgLib.path import parse_path
from fontTools.pens.basePen import BasePen
from PIL import Image
K = 3; W, H = 2400, 1000
SRC = np.float32([[525.6, 212.6], [838.4, 178], [839, 321.4], [525.6, 340]])   # the banner's corners in the photograph
S = json.load(open("identity_shapes.json"))["pratt"]
class Flat(BasePen):
    def __init__(s): super().__init__(None); s.c = []
    def _moveTo(s, p): s.c.append([p])
    def _lineTo(s, p): s.c[-1].append(p)
    def _curveToOne(s, a, b, c):
        p = s.c[-1][-1]; t = np.linspace(0, 1, 25)[1:, None]; P = [np.array(q, float) for q in (p, a, b, c)]
        s.c[-1] += [tuple(q) for q in (1-t)**3*P[0]+3*(1-t)**2*t*P[1]+3*(1-t)*t*t*P[2]+t**3*P[3]]
def outline(d):
    p = Flat(); parse_path(d, p); return [np.array(c) for c in p.c]
def fill(cs, w=W, h=H, edge=0, k=1):
    """Coverage 0 to 1 of closed outlines, given in the banner's own flat pixels."""
    m = np.zeros((h*k, w*k), np.uint8); q = [np.round(c*k*16).astype(np.int32) for c in cs]; cv2.fillPoly(m, q, 255, cv2.LINE_AA, 4)
    if edge: cv2.polylines(m, q, True, 255, max(1, round(edge*k)), cv2.LINE_AA, 4)
    return m.astype(np.float32)/255
def line(t, x0, x1, y0, y1, track):
    """A line of the turned alphabet set upright: letters stretched to the cap height y0-y1, the whole running from x0 to x1."""
    out, x = [], 0
    for c in t:
        w, d, e = S["abc"][c][:3] if c != "." else (110, "M0 590H110V700H0Z", 0); out.append((outline(d), x, e)); x += w+track
    x -= track; sx, sy = (x1-x0)/x, (y1-y0)/700; return [([np.c_[x0+(c[:, 0]+o)*sx, y0+c[:, 1]*sy] for c in cs], e*(sx+sy)/2) for cs, o, e in out]

def enlarge(a):
    g = cv2.bilateralFilter(a.astype(np.float32), 5, 14, 1)                       # takes the glow and the grit off
    x = o = cv2.resize(g, None, fx=K, fy=K, interpolation=cv2.INTER_CUBIC)
    L = cv2.GaussianBlur(cv2.cvtColor(x, cv2.COLOR_BGR2GRAY), (0, 0), 1.5); gx, gy = cv2.Sobel(L, 5, 1, 0), cv2.Sobel(L, 5, 0, 1)
    J = lambda s: [cv2.GaussianBlur(v, (0, 0), s) for v in (gx*gx, gy*gy, gx*gy)]; co = lambda j: np.sqrt((j[0]-j[1])**2+4*j[2]**2)/(j[0]+j[1]+60)
    n = J(4); th = .5*np.arctan2(2*n[2], n[0]-n[1])+np.pi/2; dx, dy = np.cos(th), np.sin(th); Y, X = np.mgrid[:L.shape[0], :L.shape[1]].astype(np.float32)
    c = (np.clip((co(n)-.6)/.3, 0, 1)*np.clip((co(J(12))-.35)/.3, 0, 1))[..., None]  # only where a line is long and straight, never in leaves or brushwork
    for _ in range(3): x = c*sum(w*cv2.remap(x, (X+dx*t).astype(np.float32), (Y+dy*t).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT) for t, w in ((-3, .12), (-1.5, .22), (0, .32), (1.5, .22), (3, .12)))+(1-c)*o
    d = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)); y = x+(.5+.7*c)*(x-cv2.GaussianBlur(x, (0, 0), 2)); y = np.clip(y, cv2.erode(x, d), cv2.dilate(x, d))   # sharper, never past its neighbours: no new glow
    r = np.random.default_rng(1).normal(0, 1, L.shape).astype(np.float32); return y+(cv2.GaussianBlur(r, (0, 0), .8)*4.5)[..., None]

def shape(flat):
    """The banner's outline from the photograph, eased; its two square corners stay square."""
    b, g, r = [flat[..., i].astype(np.float32) for i in range(3)]
    f = np.minimum((g-140)/60, np.minimum((g-r+14)/16, (b-120)/60)).clip(0, 1); m = (cv2.GaussianBlur(f, (0, 0), 3) < .5).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((25, 25)))
    m[:158, 331:] = 0; m[992:] = 0; m[:, :6] = 0; n, lab, st, _ = cv2.connectedComponentsWithStats(m); m = (lab == 1+np.argmax(st[1:, 4])).astype(np.uint8)
    e = max(cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=len)[:, 0].astype(np.float64)
    C = np.array([[330, 0], [330, 157], [36, 284]]); n = len(e); i = sorted(int(((e-c)**2).sum(1).argmin()) for c in C); out = []
    for p, q in zip(i, i[1:]+[i[0]+n]):
        t = e[np.arange(p, q+1) % n]; k = min(75, (len(t)-1)//2); u = np.r_[2*t[0]-t[k:0:-1], t, 2*t[-1]-t[-2:-k-2:-1]]; w = np.exp(-.5*(np.arange(-k, k+1)/(k/3))**2); w /= w.sum()
        out.append(np.c_[np.convolve(u[:, 0], w, "valid"), np.convolve(u[:, 1], w, "valid")])
    return np.concatenate(out)

def settle(t, dark, x0, x1, y0, y1, track):
    """The line letter by letter: each one slid to where it lies closest over its own in the photograph."""
    out = []
    for cs, e in line(t, x0, x1, y0, y1, track):
        P = np.concatenate(cs); l, r = int(P[:, 0].min())-26, int(P[:, 0].max())+27; u, d = y0-10, y1+11; R = []
        for dx in range(-32, 33, 2):
            m = cv2.GaussianBlur(fill([c-[l, u]+[dx, 0] for c in cs], r-l, d-u, e), (0, 0), 4); R.append((np.corrcoef(m.ravel(), dark[u:d, l:r].ravel())[0, 1], dx))
        v, dx = max(R); out.append(([c+[dx, 0] for c in cs], e, dx, round(float(v), 2)))
    print(t, "shifts", [o[2] for o in out], "match", min(o[3] for o in out)); return [o[:2] for o in out]

if __name__ == "__main__":
    a = cv2.imread(sys.argv[1])[..., :3]; M = cv2.getPerspectiveTransform(SRC, np.float32([[0, 0], [W, 0], [W, H], [0, H]]))
    flat = cv2.warpPerspective(a, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); Q = shape(flat); dark = 255-cv2.cvtColor(flat, cv2.COLOR_BGR2GRAY).astype(np.float32)
    T = settle("WWW.PRATTSHOWS.ORG", dark, 425, 1978, 31, 115, 200)+settle("2018", dark, 727, 991, 877, 961, 230)+[([np.c_[2113+c[:, 0]*253/3109, 878+c[:, 1]*84/1000] for c in outline(S["logo"]["d"])], 0)]
    big = enlarge(a); Z = np.array([[K, 0, (K-1)/2], [0, K, (K-1)/2], [0, 0, 1.]])@np.linalg.inv(M)   # flat to big, pixel centres kept
    X0, Y0, X1, Y1 = 1540, 480, 2560, 1060; Q8 = 8
    def up(cs, e=0):
        """Closed flat outlines laid into the big photograph, their edges eight times finer than its pixels."""
        P = [cv2.perspectiveTransform(c[None].astype(np.float64), Z)[0]-[X0-.5, Y0-.5] for c in cs]; m = fill(P, X1-X0, Y1-Y0, e*.39, Q8); f = np.zeros(big.shape[:2], np.float32); f[Y0:Y1, X0:X1] = cv2.resize(m, (X1-X0, Y1-Y0), interpolation=cv2.INTER_AREA); return f[..., None]
    rect = lambda l, t, r, b: [np.array([[l, t], [r, t], [r, b], [l, b]], float)]
    i, p, g = np.max([up(cs, e) for cs, e in T], axis=0), up([Q]), up(rect(0, 0, W, H))
    # the paper of the banner: the photograph's own, letters and picture taken out, so its light and faint panel lines stay
    old = np.max([up(rect(*v)) for v in ((400, 16, 2010, 130), (715, 862, 1010, 976), (2095, 862, 2385, 978))], axis=0)
    hole = (old[..., 0] > 0) | (cv2.dilate((p[..., 0] > .02).astype(np.uint8), np.ones((15, 15))) > 0); inner = cv2.erode((g[..., 0] > .99).astype(np.uint8), np.ones((9, 9))) > 0
    ok = inner & ~hole; w = ok.astype(np.float32)
    s = 26; paper = cv2.GaussianBlur(big*w[..., None], (0, 0), s)/np.maximum(cv2.GaussianBlur(w, (0, 0), s), 1e-3)[..., None]
    far = cv2.GaussianBlur(w, (0, 0), s) < .02; paper[far] = big[ok].mean(0); near = np.where(ok[..., None], big, paper)
    # the picture grown a little past its edge, so no pale rim is left inside the outline
    core = cv2.erode((p[..., 0] > .98).astype(np.uint8), np.ones((15, 15))); far, lab = cv2.distanceTransformWithLabels(1-core, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); yy, xx = np.nonzero(core); idx = np.zeros((lab.max()+1, 2), int); idx[lab[yy, xx]] = np.c_[yy, xx]
    band = (core == 0) & (p[..., 0] > 0); art = big.copy(); art[band] = big[idx[lab[band]][:, 0], idx[lab[band]][:, 1]]
    ban = near*(1-p)+art*p; ban = ban*(1-i)+np.array([28., 24, 24])*i; out = (big*(1-g)+ban*g).clip(0, 255).round().astype(np.uint8)
    im = Image.fromarray(out[..., ::-1]); print(im.size)
    if "--write" in sys.argv:
        for w_ in (3102, 2400, 1600, 1200, 600): im.resize((w_, round(im.height*w_/im.width)), Image.LANCZOS).save(f"assets/pratt/billboard-2018-{w_}.webp", quality=88, method=6)
    else: im.save("billboard-check.png")
