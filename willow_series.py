"""Willow and Wu, the poster series and its cards.

After Silvia Dore's posters for "Le Bord Cadre du Hors-Champ" (grillitype.com/in-use): a picture on top, a band with the names, the title
across the whole lower half, one ink on one colour. Everything in them comes from the film poster: the stills (two on the poster, two from its rounds), the title from its
vector (identity_shapes.json), the credits in the poster's own typeface, PP Editorial Old. The inks are taken from the stills: the navy
of the striped shirt, the green of the curtains, the red brown of the desk; the grounds are the wall, the brass lamp and the jade bracelet, lighter.

    python3 willow_series.py       writes assets/willow-and-wu/series-*.webp (A series) and card-*.webp (6 by 4)
"""
import json, os
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "assets/willow-and-wu")
SERIF = os.path.expanduser("~/Library/Fonts/PPEditorialOld-Regular.ttf")
NAVY, GREEN, BROWN = "#26305A", "#0C3F36", "#5E1D18"
PEACH, BRASS, JADE = "#F8C6AE", "#F3BE45", "#A5DBB9"
rgb = lambda h: tuple(int(h[i:i+2], 16) for i in (1, 3, 5))

# ---------------------------------------------------------------- the stills and what is cut out of them
SRC = Image.open(os.path.join(HERE, "_source-portfolio/source/willow-and-wu/poster.png")).convert("RGB")
A, B = (np.array(SRC.crop(c)) for c in ((284, 307, 2195, 965), (284, 2169, 2195, 2856)))
def fill(shape, *polys):
    m = np.zeros(shape[:2], np.uint8)
    for p in polys: cv2.fillPoly(m, [np.array(p, np.int32)], 255)
    return m
def cut(im, outline, holes=(), k=(13, 23)):
    """The outline drawn by hand, then settled on the real edge between a loose and a tight copy of it (grabCut)."""
    o = fill(im.shape, outline); m = np.full(o.shape, cv2.GC_BGD, np.uint8)
    m[cv2.dilate(o, np.ones((k[0],)*2)) > 0] = cv2.GC_PR_FGD; m[cv2.erode(o, np.ones((k[1],)*2), borderValue=255) > 0] = cv2.GC_FGD
    cv2.grabCut(im[..., ::-1].copy(), m, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK)
    r = np.isin(m, (1, 3)).astype(np.uint8)*255; _, l, s, _ = cv2.connectedComponentsWithStats(r); r = (l == 1+np.argmax(s[1:, 4])).astype(np.uint8)*255
    n, l, s, _ = cv2.connectedComponentsWithStats(255-r)
    for i in range(1, n):
        if s[i, 4] < 160: r[l == i] = 255
    r[fill(im.shape, *holes) > 0] = 0
    return r
def girl():
    return cut(A, [(184,658),(192,500),(206,400),(232,312),(300,262),(360,232),(443,219),(452,140),(470,70),(498,0),(848,0),(868,60),(884,150),(905,162),(950,174),(1000,178),(1060,198),(1104,228),(1116,262),(1104,286),(1070,294),(1008,284),(1014,330),(1030,338),(1112,338),(1135,362),(1156,402),(1168,418),(1178,448),(1172,458),(1140,462),(1148,500),(1138,556),(1106,606),(1066,640),(1066,658)],
               [[(1032,362),(1112,363),(1122,358),(1138,384),(1150,404),(1154,428),(1136,436),(1112,408),(1080,388),(1032,376)]])
def man():
    m = cut(B, [(632,612),(640,560),(676,490),(700,420),(722,310),(750,290),(880,252),(868,215),(845,180),(834,140),(828,70),(850,30),(900,6),(945,6),(985,26),(1005,70),(1008,112),(1022,120),(1016,170),(1003,190),(1008,236),(1090,258),(1168,284),(1190,340),(1200,420),(1230,500),(1252,560),(1250,596),(1215,622),(1146,626),(1120,650),(1060,668),(1000,672),(820,672),(770,660),(700,628),(690,640),(640,630)], k=(11, 21))
    return m | fill(B.shape, [(440,687),(440,638),(478,600),(540,599),(570,603),(574,594),(588,594),(592,603),(655,616),(660,640),(1140,640),(1146,612),(1296,612),(1292,601),(1380,601),(1398,614),(1520,614),(1520,687)], [(645,436),(651,438),(560,655),(540,668)])   # and the desk in front of him
STILL = lambda n: np.array(Image.open(os.path.join(HERE, "_source-portfolio/source/willow-and-wu", n + ".png")).convert("RGB"))
C, T = STILL("still-desk"), STILL("still-tunnel")                       # from Polina's poster rounds 26 and 27: the two at the desk, the two in the tunnel
def desk():
    """Willow reading, Wu listening, and the desk between them."""
    willow = [(148,14),(143,50),(141,85),(147,100),(138,110),(120,106),(107,125),(80,133),(62,142),(48,165),(46,190),(38,230),(30,280),(26,310),(34,333),(56,345),(60,370),(62,392),(73,420),(72,440),(73,490),(78,560),(79,600),(78,667),(238,667),(243,520),(245,440),(240,405),(237,378),(247,365),(248,340),(268,332),(283,325),(300,327),(312,322),(316,308),(320,298),(317,290),(325,275),(350,248),(366,238),(370,230),(350,242),(325,230),(307,219),(285,238),(255,265),(247,272),(247,190),(243,175),(232,160),(218,148),(203,130),(208,129),(220,120),(243,126),(250,115),(253,90),(262,60),(262,45),(255,14)]
    wu = [(729,241),(748,222),(770,214),(795,214),(812,222),(828,240),(836,265),(836,290),(829,315),(826,330),(828,347),(850,358),(880,370),(905,388),(920,415),(930,450),(935,500),(935,560),(932,605),(930,625),(700,560),(675,541),(690,530),(698,517),(703,480),(708,440),(715,410),(728,392),(750,377),(757,372),(752,360),(735,350),(729,343),(732,332),(727,325),(728,314),(718,308),(718,302),(726,290),(728,280),(724,271),(731,258)]
    top = [(246,517),(330,508),(380,505),(480,504),(495,498),(530,497),(604,517),(700,546),(790,566),(890,598),(965,625),(965,667),(262,667),(260,590),(250,540)]
    horse = [(264,470),(266,452),(277,444),(286,412),(292,406),(302,410),(304,430),(318,455),(321,480),(314,505),(317,533),(309,533),(300,500),(296,492),(289,494),(284,515),(282,535),(275,533),(270,500)]
    pens = [(390,427),(394,428),(384,505),(380,530),(376,528),(385,470)], [(408,433),(412,434),(404,505),(400,540),(396,540),(403,480)], [(412,530),(417,510),(435,508),(438,501),(446,501),(448,508),(462,512),(474,530)]
    return cut(C, [willow], k=(7, 9)) | cut(C, [wu], k=(7, 9)) | fill(C.shape, top, horse, *pens)

# ---------------------------------------------------------------- drawing
S = 2                                                                    # drawn at twice the size, then reduced
class Sheet:
    def __init__(s, w, h, ground): s.w, s.h = w, h; s.im = Image.new("RGB", (w*S, h*S), rgb(ground)); s.d = ImageDraw.Draw(s.im)
    def title(s, x, y, w, ink):
        from fontTools.svgLib.path import parse_path
        from fontTools.pens.recordingPen import RecordingPen
        T = json.load(open(os.path.join(HERE, "identity_shapes.json")))["willow"]["p"]; x0, y0 = min(q["x"] for q in T), min(q["y"] for q in T); z = w/(max(q["x"]+q["w"] for q in T)-x0)
        m = np.zeros((s.h*S, s.w*S), np.uint8)
        for q in T:
            pen, cs, at = RecordingPen(), [], None; parse_path(q["d"], pen)
            for op, a in pen.value:
                if op == "moveTo": cs.append([a[0]]); at = a[0]
                elif op == "lineTo": cs[-1].append(a[0]); at = a[0]
                elif op in ("curveTo", "qCurveTo"):
                    P = np.array((at,)+a, float); t = np.linspace(0, 1, 40)[1:, None]
                    c = (1-t)**3*P[0]+3*(1-t)**2*t*P[1]+3*(1-t)*t*t*P[2]+t**3*P[3] if len(P) == 4 else (1-t)**2*P[0]+2*(1-t)*t*P[1]+t*t*P[2]
                    cs[-1] += [tuple(v) for v in c]; at = a[-1]
            cv2.fillPoly(m, [np.round((np.array(c)+(q["x"]-x0, q["y"]-y0))*z*S*256+np.array((x, y))*S*256).astype(np.int32) for c in cs], 255, cv2.LINE_AA, 8)
        s.im.paste(Image.new("RGB", s.im.size, rgb(ink)), (0, 0), Image.fromarray(m))
    def text(s, x, base, t, size, ink):
        """One line on its baseline; returns where it ends. A little open, as on the film poster."""
        f = ImageFont.truetype(SERIF, size*S); x *= S
        for i, c in enumerate(t):
            s.d.text((x, base*S), c, font=f, fill=rgb(ink), anchor="ls"); n = t[i:i+2]; x += f.getlength(n)-f.getlength(n[1:])+size*S*.016
        return x/S
    def width(s, t, size): f = ImageFont.truetype(SERIF, size*S); return f.getlength(t)/S+len(t)*size*.016
    def band(s, y, h, ground, ink, m, small, big):
        """The names in three columns, every column flush left: cast, direction and writing, production."""
        s.d.rectangle((0, y*S, s.w*S, (y+h)*S), fill=rgb(ground)); cap = .68; ls = small*1.06; top = y+(h-(5*ls+cap*small))/2+cap*small
        R = [("PRODUCED BY", 0), ("Sam Stulin,", 1), ("Jenna You", 2), ("EXECUTIVE", 3), ("PRODUCER:", 4), ("Nic Murphy", 5)]
        L = ["CAST:", "Aolan Guo,", "Yves Yan,", "Waley Wang,", "Rachel Lu,", "Moon Eldridge"]
        for i, t in enumerate(L): s.text(m, top+i*ls, t, small, ink)
        xr = s.w-m-max(s.width(t, small) for t, _ in R)
        for t, i in R: s.text(xr, top+i*ls, t, small, ink)
        rows = [("DIRECTED BY", "Kathy Meng"), ("WRITTEN BY", "Harry Bacon"), ("and", "Kathy Meng")]; lab = max(s.width(a, small) for a, _ in rows)+small*.35
        xl = m+max(s.width(t, small) for t in L); W = lab+max(s.width(b, big) for _, b in rows); x = xl+(xr-xl-W)/2; bot = top+5*ls; lb = (bot-(top-cap*small)-cap*big)/2
        for i, (a, b) in enumerate(rows): yb = bot-(2-i)*lb; s.text(x+lab-small*.35-s.width(a, small), yb, a, small, ink); s.text(x+lab, yb, b, big, ink)
    def halftone(s, im, mask, x, y, z, clip, ink, pitch, gamma=.8):
        """A dot screen at 45 degrees in one ink: the still's shadows opened first, so cloth and lens keep their drawing."""
        g = cv2.cvtColor(im, cv2.COLOR_RGB2GRAY); on = mask > 128; g = cv2.createCLAHE(2.2, (6, 4)).apply(g).astype(np.float32)
        lo, hi = np.percentile(g[on], (2, 98)); v = np.clip((g-lo)/(hi-lo), 0, 1)**gamma
        M = np.float32([[z*S, 0, x*S], [0, z*S, y*S]]); size = (s.w*S, s.h*S)
        v = cv2.warpAffine(v.astype(np.float32), M, size, flags=cv2.INTER_CUBIC); k = cv2.warpAffine(cv2.GaussianBlur(mask, (0, 0), 1.2).astype(np.float32)/255, M, size, flags=cv2.INTER_CUBIC)
        k = np.clip((k-.5)*z*S*.9+.5, 0, 1)                             # a crisp edge at the printed size
        yy, xx = np.mgrid[0:size[1], 0:size[0]].astype(np.float32); p = pitch*S; u, w = (xx+yy)*np.pi*2/p*.7071, (xx-yy)*np.pi*2/p*.7071
        th = .5+.25*(np.cos(u)+np.cos(w)); th = .04+.92*(np.arcsin(2*th-1)/np.pi+.5)
        a = np.clip((th-(v*.93+.03))*pitch*S*.35+.5, 0, 1)*k; a[int(clip*S):] = 0
        s.im.paste(Image.new("RGB", s.im.size, rgb(ink)), (0, 0), Image.fromarray((a*255).astype(np.uint8)))
    def photo(s, im, x0, h):
        """A piece of the still across the whole width, h high, from x0 of the still."""
        H = im.shape[0]; w = H*s.w/h; s.im.paste(Image.fromarray(im).resize((s.w*S, h*S), Image.LANCZOS, box=(x0, 0, x0+w, H)), (0, 0))
    def save(s, name, sizes):
        im = s.im.resize((s.w, s.h), Image.LANCZOS)
        for w in sizes: im.resize((w, round(s.h*w/s.w)), Image.LANCZOS).save(os.path.join(D, f"{name}-{w}.webp"), quality=88, method=6)

W, H, M, GAP = 2480, 3508, 112, 180                                                # the sheet of the film poster, one margin all round
def poster(name, ground, ink, pic):
    s = Sheet(W, H, ground); tw = W-2*M; th = tw*556.8/884.9; yt = H-GAP-th; bh = 410; yb = round(yt-GAP-bh)
    pic(s, yb, ink); s.band(yb, bh, ink, ground, M, 52, 106); s.save("series-"+name+"-open", (600, 1200, 1600, 2400)); s.title(M, yt, tw, ink); s.save("series-"+name, (600, 1200))   # -open: without the title, which the page sets letter by letter
CW, CH, CM = 2400, 1600, 104
def card_title(name, ground, ink):
    s = Sheet(CW, CH, ground); tw = CW-2*CM; s.title(CM, (CH-tw*556.8/884.9)/2, tw, ink); s.save("card-"+name, (600, 1200, 1600))
def card_pic(name, ground, ink, pic):
    s = Sheet(CW, CH, ground); bh = 390; pic(s, CH-bh, ink); s.band(CH-bh, bh, ink, ground, CM, 50, 102); s.save("card-"+name, (600, 1200, 1600))

def p_girl(s, y, ink): z = y/657; s.halftone(A, girl(), s.w*.47-681*z, 0, z, y, ink, 12, 1.0)
def p_man(s, y, ink): z = y/686; s.halftone(B, man(), s.w/2-960*z, 0, z, y, ink, 12, 1.45)
def p_desk(s, y, ink): z = 2.5; s.halftone(C, desk(), s.w-965*z, -14*z, z, y, ink, 12, 1.6)   # the desk runs off the right edge
def p_tunnel(s, y, ink): z = s.w/T.shape[1]; s.halftone(T, np.full(T.shape[:2], 255, np.uint8), 0, y-T.shape[0]*z*.985, z, y, ink, 12, 1.0)
JOBS = {"girl": lambda: poster("girl", PEACH, NAVY, p_girl), "desk": lambda: poster("desk", BRASS, GREEN, p_desk), "man": lambda: poster("man", JADE, BROWN, p_man),
        "t1": lambda: card_title("title-peach", PEACH, NAVY), "t2": lambda: card_title("title-brass", BRASS, GREEN), "t3": lambda: card_title("title-jade", JADE, BROWN),
        "c1": lambda: card_pic("still-a", PEACH, NAVY, lambda s, y, i: s.photo(A, 60, y)), "c2": lambda: card_pic("still-b", JADE, BROWN, lambda s, y, i: s.photo(B, 455, y)), "c3": lambda: card_pic("tunnel", BRASS, GREEN, p_tunnel)}
def run(k): JOBS[k](); return k
if __name__ == "__main__":
    from multiprocessing import get_context
    with get_context("fork").Pool(3) as p: print(*p.imap_unordered(run, JOBS))
