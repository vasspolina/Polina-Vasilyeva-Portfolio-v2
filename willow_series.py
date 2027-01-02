"""Willow and Wu, the poster series and its cards: the main poster's own sheet, with one still from the film on each.

No colour is added to the identity: white paper, black type, and the stills as they were shot. Picture, title and credits keep the
margins of the main poster (_source-portfolio/source/willow-and-wu/poster.png): the picture stands in the sheet's margin, the title
in its own wider one, the credits where they are, taken from the print file. The title is the vector (identity_shapes.json).

    python3 willow_series.py       writes assets/willow-and-wu/series-*.webp (A series) and card-*.webp (6 by 4)
"""
import json, os
import cv2, numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "assets/willow-and-wu"); SRC = os.path.join(HERE, "_source-portfolio/source/willow-and-wu")
open_ = lambda n: Image.open(os.path.join(SRC, n + ".png")).convert("RGB")
MAIN = open_("poster"); W, H = MAIN.size                                # 2480 by 3508
GIRL, MAN = MAIN.crop((284, 307, 2195, 965)), MAIN.crop((284, 2169, 2195, 2856))
DESK, TUNNEL = open_("still-desk").crop((8, 15, 963, 667)), open_("still-tunnel")   # from Polina's poster rounds 26 and 27
CREDITS = (268, 2910, 2160, 3222)                                       # the block on the main poster
PX, PY, PW = 284, 307, 1911                                             # its picture: left, top, width
TX, TW = 554, 1339; TH = TW*556.8/884.9                                 # its title: left, width
GAP = 220                                                               # picture to title, as on the main poster
TY = 2918-GAP-TH; PH = round(TY-GAP-PY)

def title(im, x, y, w, ink=(0, 0, 0)):
    from fontTools.svgLib.path import parse_path
    from fontTools.pens.recordingPen import RecordingPen
    T = json.load(open(os.path.join(HERE, "identity_shapes.json")))["willow"]["p"]; x0, y0 = min(q["x"] for q in T), min(q["y"] for q in T); z = w/(max(q["x"]+q["w"] for q in T)-x0)
    S = 2; m = np.zeros((im.height*S, im.width*S), np.uint8)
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
    im.paste(ink, (0, 0), Image.fromarray(m).resize(im.size, Image.LANCZOS))
def still(im, pic, x, y, w, h, cx, top=0., k=1.):
    """The still fills its frame: cx is the middle of the piece, top where it starts (0 to 1 of what is left over), k how much of the height."""
    ph = pic.height*k; pw = ph*w/h
    if pw > pic.width: pw = pic.width; ph = pw*h/w
    l = min(max(cx*pic.width-pw/2, 0), pic.width-pw); t = (pic.height-ph)*top
    im.paste(pic.resize((w, h), Image.LANCZOS, box=(l, t, l+pw, t+ph)), (x, y))
def save(im, name, sizes):
    for w in sizes: im.resize((w, round(im.height*w/im.width)), Image.LANCZOS).save(os.path.join(D, f"{name}-{w}.webp"), quality=88, method=6)

def poster(name, pic, cx):
    im = Image.new("RGB", (W, H), "white"); still(im, pic, PX, PY, PW, PH, cx); im.paste(MAIN.crop(CREDITS), CREDITS[:2])
    save(im, "series-"+name+"-open", (600, 1200, 1600)); title(im, TX, TY, TW); save(im, "series-"+name, (600, 1200))   # -open: without the title, which the page sets letter by letter
def poster_black():
    """The main poster, black with white type: the same margin on all four sides, the title in the middle between the pictures."""
    M = PX; w = W-2*M; im = Image.new("RGB", (W, H), "black"); c = 255-np.array(MAIN.crop(CREDITS).convert("L")); ys, xs = np.where(c > 128)
    c = Image.fromarray(c).crop((int(xs.min()), int(ys.min()), int(xs.max())+1, int(ys.max())+1)); im.paste((255, 255, 255), (M, H-M-c.height), c)
    a, b = (round(w*q.height/q.width) for q in (GIRL, MAN)); y2 = H-M-c.height-62-b
    im.paste(GIRL.resize((w, a), Image.LANCZOS), (M, M)); im.paste(MAN.resize((w, b), Image.LANCZOS), (M, y2))
    title(im, (W-TW)/2, (M+a+y2-TH)/2, TW, (255, 255, 255)); save(im, "poster-black", (600, 1200, 1600, 2480)); print("credits", c.size, "gaps", y2-M-a-TH)
CW, CH = 2400, 1600; CM = round(CW*PX/W*.68)                            # the card: the same margin, measured on its short side
def card_title():
    im = Image.new("RGB", (CW, CH), "white"); w = CW*TW/W; title(im, (CW-w)/2, (CH-w*556.8/884.9)/2, w); save(im, "card-title", (600, 1200, 1600))
def wide(im, pic, x, y, w, top=0.):
    """A still in the shape of the main poster's pictures, 1911 by 658, always."""
    h = round(w*658/1911); still(im, pic, x, y, w, h, .5, top, min(1, pic.width*658/1911/pic.height)); return h
def poster_two():
    """The main poster with the other two stills: same sheet, same shapes, same places."""
    im = MAIN.copy(); im.paste((255, 255, 255), (PX-4, PY-4, PX+PW+4, PY+662)); im.paste((255, 255, 255), (PX-4, 2165, PX+PW+4, 2860))
    wide(im, DESK, PX, PY, PW, .07); wide(im, TUNNEL, PX, 2198, PW, 1); save(im, "poster-two", (600, 1200, 1600))
def card_pic(name, pic, top=0.):
    im = Image.new("RGB", (CW, CH), "white"); w = CW-2*CM; z = w/PW; c = MAIN.crop(CREDITS); c = c.resize((round(c.width*z), round(c.height*z)), Image.LANCZOS)
    y = CH-CM-round(297*z)-round(8*z); im.paste(c, (CM-round((PX-CREDITS[0])*z), y)); wide(im, pic, CM, CM, w, top); save(im, "card-wide-"+name, (600, 1200, 1600))

if __name__ == "__main__":
    poster("girl", GIRL, .35); poster("desk", DESK, .5); poster("man", MAN, .53)
    card_title(); card_pic("girl", GIRL); card_pic("man", MAN, 1); card_pic("tunnel", TUNNEL, 1); poster_two(); poster_black()
    c = MAIN.crop((PX-16, 2918, PX-16+1882, 2918+297)); c.save(os.path.join(D, "credits-k.webp"), quality=90, method=6)
    print("title on the sheet, per cent:", [round(v, 3) for v in (TX/W*100, TY/H*100, TW/W*100)], "picture", PW, PH)
