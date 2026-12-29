"""Toward a Pratt Museum of Design, the exhibition brochure, set again in its own typefaces: Lyon Text and Apercu.

    python3 museum_brochure.py SCANS APERCU     # SCANS holds the 1460 px scans, o0.webp and i0.webp (git: 8424428, museum-1-1460 and museum-2-1460); writes assets/pratt/museum-{outside,inside}.svg

Words, line ends, places and angles are those of the printed brochure; only the photographs come from the scan. One margin M on every side, for the
logo too. Lyon is Regular No. 2, set almost at its own spacing. Apercu Italic is not on this machine: its words are the Regular, slanted.
Units are those of the scan at twice its size: a panel is 730 wide.
"""
import base64, io, os, re, sys
import cv2, numpy as np
from PIL import Image
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
import young_alumni_print as y
HERE = os.path.dirname(os.path.abspath(__file__)); L_ = os.path.expanduser("~/Library/Fonts/Lyon Text-Regular No. 2"); f_ = y.f_
W, H, P, M = 2920, 1080, 730, 45; INK = "#1b1a17"

class Face:
    def __init__(s, key, file, slant=0):
        s.key, s.slant, s.F = key, slant, TTFont(file); s.cm, s.gs = s.F.getBestCmap(), s.F.getGlyphSet(); s.used = {}; s.K = []
        g = s.F["GPOS"].table; ids = sorted({i for r in g.FeatureList.FeatureRecord if r.FeatureTag == "kern" for i in r.Feature.LookupListIndex})
        for i in ids:
            for st in g.LookupList.Lookup[i].SubTable:
                st = getattr(st, "ExtSubTable", st)
                if st.LookupType == 2: s.K.append((st, {a: n for n, a in enumerate(st.Coverage.glyphs)}))
    def kern(s, a, b):
        for st, cov in s.K:
            if a not in cov: continue
            if st.Format == 1:
                for r in st.PairSet[cov[a]].PairValueRecord:
                    if r.SecondGlyph == b: return getattr(r.Value1, "XAdvance", 0) or 0
            else:
                v = st.Class1Record[st.ClassDef1.classDefs.get(a, 0)].Class2Record[st.ClassDef2.classDefs.get(b, 0)].Value1; return getattr(v, "XAdvance", 0) or 0
        return 0
    def names(s, t):
        o = []; i = 0
        while i < len(t):
            for l in ("ffi", "ffl", "ff", "fi", "fl"):
                if t.startswith(l, i) and "_".join(l) in s.gs: o.append("_".join(l)); i += len(l); break
            else:
                if t[i] == "^": o.append(s.cm[ord(t[i+1])]+".sup"); i += 2
                else: o.append(s.cm[ord(t[i])]); i += 1
        return o
    def run(s, t, size, track):
        """Glyphs with their places, and the width; track in thousandths."""
        N = s.names(t); x = 0; o = []
        for n, g in enumerate(N):
            o.append((g, x)); x += (s.gs[g].width+track+(s.kern(g, N[n+1]) if n < len(N)-1 else 0))*size/1000
            if g not in s.used: p = SVGPathPen(s.gs, lambda v: f"{round(v):g}"); s.gs[g].draw(p); s.used[g] = p.getCommands()
        return o, x
    def defs(s): return "".join(f'<path id="{s.key}{n}" d="{d}"/>' for n, d in s.used.items() if d)
    def put(s, x, by, t, size, track=0):
        o, w = s.run(t, size, track); k = size/1000; ids = list(s.used)
        sk = f" skewX({s.slant})" if s.slant else ""
        return "".join(f'<use href="#{s.key}{g}" transform="translate({x+dx:.2f} {by:.2f}) scale({k:.5f} {-k:.5f}){sk}"/>' for g, dx in o if s.used[g]), w

def rich(x, by, t, size, up, it, track=0):
    """*slanted* parts in the second face."""
    o = ""
    for n, part in enumerate(t.split("*")):
        if part: a, w = (it if n % 2 else up).put(x, by, part, size, track); o += a; x += w
    return o, x
class Sheet:
    def __init__(s, scans, apercu, scan):
        s.R, s.I = Face("r", L_+".otf"), Face("i", L_+" Italic.otf"); s.A, s.O = Face("a", apercu), Face("o", apercu, 10)
        a = cv2.imread(os.path.join(scans, scan)).astype(np.float32); s.im = a; s.o = []; s.off = (a.shape[0]*2-H)/2
    BIG, SMALL, NOTE = (26.4, 32.65), (19.3, 26.45), (15.2, 18.9)
    def block(s, x, by, lines, size, foot=False, indent=40):
        """Lyon; a line that starts with > is indented. by is the first baseline, or with foot the last."""
        z, ld = size
        if foot: by -= (len(lines)-1)*ld
        for n, t in enumerate(lines): s.o.append(s.R.put(x+(indent if t[0] == ">" else 0), by+n*ld, t.lstrip(">"), z, -12)[0])
    def note(s, x, by, lines):
        for t in lines:
            if t: s.o.append(rich(x, by, t, s.NOTE[0], s.A, s.O, 14)[0]); by += s.NOTE[1]
            else: by += 9.4
        return by
    def turned(s, x, by, angle, lines, size=16.6, lead=20, track=12): s.o.append(f'<g transform="translate({x} {by}) rotate({angle})">'+"".join(rich(0, n*lead, t, size, s.A, s.O, track)[0] for n, t in enumerate(lines))+"</g>")
    def photo(s, poly, dx=0, dy=0, cut=True):
        """A photograph from the scan. cut: an object on the paper, whose paper becomes exactly the ground; else a rectangle with clean edges."""
        Q = np.array(poly, float); q = 14; x0, y0 = np.floor(Q.min(0)-q).astype(int); x1, y1 = np.ceil(Q.max(0)+q).astype(int); x0, y0 = max(x0, 0)//2*2, max(y0, 0)//2*2; x1, y1 = min(x1, s.im.shape[1]*2)//2*2, min(y1, s.im.shape[0]*2)//2*2
        a = s.im[y0//2:y1//2, x0//2:x1//2]; k = 3; b = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_LANCZOS4); b = np.clip(b+.55*(b-cv2.GaussianBlur(b, (0, 0), 2.6)), 0, 255); z = k/2
        V = ((Q-(x0, y0))*z).astype(np.float32); m = np.zeros(b.shape[:2], np.uint8); cv2.fillPoly(m, [V.round().astype(np.int32)], 255); X = f'x="{x0+dx}" y="{f_(y0+dy-s.off)}" width="{x1-x0}" height="{y1-y0}"'
        if cut:
            lum = b.sum(2); e = cv2.dilate((lum < np.percentile(lum[m > 0], 90)*.955).astype(np.uint8), np.ones((9, 9))); yy, xx = np.nonzero((m > 0) & (e == 0)); B = np.c_[xx, yy, np.ones(len(xx))]; g = np.mgrid[:b.shape[0], :b.shape[1]]
            for c in range(3): u = np.linalg.lstsq(B, b[yy, xx, c], rcond=None)[0]; b[..., c] /= u[0]*g[1]+u[1]*g[0]+u[2]
            t = np.clip((cv2.GaussianBlur(b.min(2), (0, 0), 1)[..., None]-.92)/.05, 0, 1); b = np.clip(b, 0, 1)*(1-t)+t; b = b*np.array(GROUND[::-1], np.float32)
            al = (cv2.GaussianBlur(cv2.erode(m, np.ones((9, 9))), (0, 0), 3)*(1-t[..., 0])).astype(np.uint8)   # bare paper is not there at all
        else: al = np.full(m.shape, 255, np.uint8)
        r = io.BytesIO(); im = np.dstack([b.clip(0, 255).astype(np.uint8)[..., ::-1], al]) if cut else b.astype(np.uint8)[..., ::-1]; Image.fromarray(im).save(r, "WEBP", quality=93, method=6)
        n = len(s.o); clip = "" if cut else f'<clipPath id="c{n}"><path d="M{"L".join(f"{f_(u+dx)} {f_(v+dy-s.off)}" for u, v in poly)}Z"/></clipPath>'
        s.o.append(clip+f'<image {X} href="data:image/webp;base64,{base64.b64encode(r.getvalue()).decode()}"'+("/>" if cut else f' clip-path="url(#c{n})"/>'))
    def save(s, name):
        body = "".join(s.o); d = "".join(F.defs() for F in (s.R, s.I, s.A, s.O))
        open(os.path.join(HERE, f"assets/pratt/museum-{name}.svg"), "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><defs>{d}</defs><path fill="{HEX}" d="M0 0H{W}V{H}H0Z"/><g fill="{INK}">{body}</g></svg>\n')
GROUND = (241, 240, 198); HEX = "#%02x%02x%02x" % GROUND
TOP, FOOT = M+19.3*.664, H-M                      # capitals hang from the margin, last lines stand on it
X = [M, P+M, 2*P+M, 3*P+M]

def outside(D, F):
    s = Sheet(D, F, "o0.webp"); s.photo([(190, 520), (225, 420), (290, 345), (395, 322), (520, 340), (612, 415), (645, 540), (605, 645), (535, 738), (412, 768), (300, 740), (222, 665)], dx=10); s.photo([(1550, 175), (2150, 175), (2150, 1060), (1550, 1060)]); s.photo([(2312, 280), (2812, 280), (2812, 908), (2420, 908), (2312, 850)])
    s.block(X[0], TOP, [">Another area where the Bauhaus’ program provided no precedent", "for Pratt’s educational system was in their differing approaches to form", "development. Although the Bauhaus encouraged experimentation, they", "did so primarily in inflexible mediums such as wood and metal, thereby", "minimizing their students’ full sculptural exploration in regard to product", "design. Pratt, in comparison, prioritized the use of Plasticine (modeling", "clay) in their product development, believing that 3-dimensional objects", "should be developed in a 3-dimensional medium as opposed to working", "out a design on paper and merely transferring it into a 3-dimensional", "format after the fact, which was a common industry practice at the time.^6"], s.SMALL)
    s.turned(66, 552, 45, ["Lucia DeRespinis, *alumna and faculty*", "Model 2240 Turbine Clock, Nelson Associates, 1957"])
    s.block(X[0], FOOT, [">Other points could be discussed as well, but unfortunately for Pratt,", "its history—and legacy—have only begun to be touched on by design", "education historians. At present, there is no Pratt industrial design", "archive, leaving the school’s alumni with few options for saving their", "life’s work. As a result, valuable historical materials vital for historians to"], s.SMALL, foot=True)
    s.block(X[1], TOP, ["understand Pratt’s contribution in its full historical context have already", "been lost to landfills, and without the implementation of an enduring", "repository will continue to find their way there.", ">It is with this sentiment and appreciation of the Pratt tradition, while", "working in a more diverse and inclusive way in the development of the", "school’s future generations of designers, that Constantin Boym, Chair of", "the Department of Industrial Design at Pratt, has initiated this exhibition.", "The works displayed here are by alumni, teachers, and other members", "of the Pratt community. The works by such notable designers as Charles", "Pollock, Bruce Hannah, Eva Zeisel, Gerald Gulotta, Morison Cousins,", "Tucker Viemeister, Karim Rashid, Harry Allen, and many others are but a", "small sampling of the extensive portfolio that Pratt’s numerous successful", "alumni and educators have bestowed upon the world. It is a reminder", "of the vast reach the school’s Industrial Design Department has had on", "society, and that its graduates’ contributions—past, present, and future—", "are worthy of remembrance."], s.SMALL)
    N = ["1   For the latest scholarship on the myths and realities of the Bauhaus, see Barry", "Bergdoll and Leah Dickerman, *Bauhaus 1919–1933: Workshops for Modernity* (New York:", "Museum of Modern Art, 2009).", "", "2   Donald R. Dohner, “Designing for Mass Acceptance,” *Industrial Arts* (UK), Winter", "1936, 253–256; “Pratt’s Art School Goes Ultra-Modern,” *Brooklyn Daily Eagle*, Oct.", "2, 1930, 9; John J. O’Neill, “Efficiency Enhances Mechanical Beauty,” *Brooklyn Daily*", "*Eagle*, Oct. 27, 1930, 19.", "", "3   Rowena Reed credited Dohner’s Micarta work, which dates to 1932, for inspiring", "Alexander Kostellow’s interest in industrial design. See both Bruce Hannah and", "Jonathan Yarus, *Rowena Reed Kostellow: 50 Years of Design* (1938–1988), filmed Oct.", "1986 at Pratt Institute, Brooklyn, NY, video, 10:17–14:55, http://rowenafund.org/", "resources/resources-intro.html (accessed Aug. 30, 2017), and “More ‘Art in Industry’", "at Carnegie Tech,” *Pittsburgh Post-Gazette*, April 4, 1932, 12; For the notice of Dohner", "& Kostellow’s opening, see *Blast Furnace & Steel Plant*, May, 1934, 289.", "", "4   In Alexander Kostellow’s article, “Design and Structure Program of the Pratt", "Institute Art School,” in *Design*, May 1940, he credits James Boudreau for bringing", "him and Rowena Reed to the school, although Rowena Reed later credited Dohner—", "the latter supported by the fact that Boudreau left Pittsburgh before the Kostellows", "moved to the city, negating the likelihood that they knew each other.", "", "5   Dohner, “Mass Acceptance.”", "", "6   Laszlo Moholy-Nagy, *the new vision: Fundamentals of design, painting, sculpture,*", "*architecture* (New York: W. W. Norton, 1938); Donald R. Dohner, “Donald R. Dohner,”", "*PM*, Aug–Sept. 1938, not paginated.", "", "For more information about the Industrial Design Department, visit our website", "www.pratt.edu or contact us at id@pratt.edu."]
    s.note(X[1], FOOT-sum(s.NOTE[1] if t else 9.4 for t in N)+s.NOTE[1], N)
    s.turned(1608, 64, 7.4, ["Todd Bracher, *alumnus*", "Alodia Bar Stool, Capellini, 2010", "Photo courtesy of Capellini"])
    for x, by, a, t in ((2263, 91, 6.6, "TOWARD"), (2275, 234, -10, "A PRATT MUSEUM"), (2589, 257, 0, "OF DESIGN")): s.turned(x, by, a, [t], 53, 0, 62)
    s.turned(2308, 978, -9.7, ["Karim Rashid, *faculty*", "Garbo Waistbasket, Umbra, 1996", "Photo courtesy of Karim Rashid Design"])
    s.o.append(LOGOAT(W-M, FOOT, 124)); s.save("outside")

def inside(D, F):
    s = Sheet(D, F, "i0.webp"); s.photo([(30, 590), (180, 588), (290, 660), (420, 684), (560, 762), (650, 780), (724, 850), (724, 1022), (640, 1022), (520, 958), (400, 902), (250, 858), (120, 800), (30, 725)]); s.photo([(820, 58), (1238, 28), (1260, 270), (842, 308)])
    s.photo([(1649, 374), (2003, 309), (2069, 673), (1718, 740)], dx=-36, cut=False); s.photo([(2603, 210), (2866, 285), (2768, 651), (2503, 577)], dx=-34, cut=False)
    t = "Introduction by Hampton C. Wayt"; z = 18.6; w = s.I.run(t, z, 0)[1]; s.o.append(s.I.put(P/2-w/2, M+z*.664, t, z)[0])
    s.block(X[0], 88, ["Pratt Institute’s industrial design program is arguably the", "most influential of its kind in the United States. Yet its", "historical role in establishing industrial design education", "in America is almost completely absent from the annals", "of design history. The history of American industrial design", "education as it is presently written primarily credits", "the teachings and practices of the Bauhaus as the greatest", "influence on the field. This accreditation, however,", "contradicts Bauhaus historians’ acknowledgement in", "recent decades that, although the European institution was", "highly influential in the realms of crafts, architecture and", "with significant contributions to photography, despite its", "best intentions its pedagogy on the whole failed to produce", "designers capable of creating advanced products for", "mass manufacture—the ultimate goal of industrial design", "education and the stated purposes of the school.^1"], s.BIG)
    s.turned(120, 943, 7.6, ["Donald R. Dohner, *faculty*", "GG1 Class Locomotive Study, Pennsylvania RR, 1934", "Photo courtesy of Hampton C. Wayt"])
    s.turned(982, 365, -10.2, ["Read Viemeister, Budd Steinhilber, Tucker Madawick, *alumni*", "J. Gordon Lippincott, *faculty*", "Tucker ’48 Automobile Tucker Corp., 1947"])
    s.block(X[1], FOOT, [">The origins of Pratt’s Industrial Design Department,", "which was established in 1930—a full seven years before", "several prominent Bauhaus educators (including Walter", "Gropius and Laszlo Moholy-Nagy) first brought the famed", "school’s doctrines to America’s shores in person—can be", "traced to the pioneering vision of one man: Donald Roscoe", "Dohner. Dohner, who became interested in merging “art", "and industry” in the late 1910s, fifteen years before", "industrial design was first publically acknowledged as a", "profession, was arguably America’s preeminent industrial", "designer at the time as the art director for the expansive", "Westinghouse Electric and Manufacturing Company. It", "was he who inspired his personal friend and director of", "Pratt’s School of Fine and Applied Arts, James C. Boudreau,", "to establish Pratt’s new program. Boudreau had Dohner", "make numerous trips to Brooklyn in the first years of the", "program to lecture on his real-world factory experiences", "and innovations to the school’s students.^2"], s.BIG, foot=True)
    s.block(X[2], TOP, [">Two years later, in 1932, Dohner gained an important design ally", "in Alexander Kostellow, a painting professor who became an industrial", "design convert upon seeing an exhibition of Dohner’s Westinghouse", "work featuring murals and household products made from normally", "blasé industrial Micarta laminate. The pair even started an industrial", "design and “sales research” firm called Dohner & Kostellow in downtown", "Pittsburgh shortly after the former left Westinghouse in 1934. Their", "business venture was short-lived, however, for by 1936 Boudreau", "lured Dohner to New York to become the head of Pratt’s Industrial", "Design Department.^3"], s.SMALL)
    s.turned(1534, 762, 15, ["Wesley Junker, *alumnus*, with Egmont Arens", "KitchenAid Mixer Model 3B, Hobart Corp., ca. 1940"])
    s.block(X[2], FOOT, [">By 1939, Dohner had recruited both his former business partner,", "as well as Kostellow’s sculptor wife, Rowena Reed—the latter’s name", "forever linked with the school’s legacy—from Pittsburgh to create a new", "supplementary design curriculum and foundation-year program called"], s.SMALL, foot=True)
    s.block(X[3], TOP, ["Design and Structure. Combined, Dohner, the Kostellows, and many", "other fine Pratt educators not named here, secured Pratt’s reputation", "by producing dozens of successful industrial designers and design", "educators from 1930 onward.^4"], s.SMALL)
    s.turned(2243, 300, -21, ["Constantin Boym, *faculty*, and Laurene Leon, *alumna*", "Use It Containers, Authentics, 1995", "Photo courtesy of Antoine Bootz"])
    s.block(X[3], FOOT, [">The failure of the Bauhaus to do likewise, first in Europe and later in", "America at Moholy-Nagy’s New Bauhaus (later the Institute of Design)", "established in 1937, seems to stem from the fact that its educators lacked", "any real mass manufacturing experience. This factor, combined with an", "emphasis on handicraft and theory resulted in the creation of numerous", "unique crafts artists and architects, but few industrial designers. Pratt,", "on the other hand, had Dohner, whose vast experience was parlayed into", "a curriculum where students learned to combine tangible and intangible", "factors such as environment, function, materials, tools and processes,", "economics, appearance, and psychology to create products that would", "appeal to the widest possible audience. Dohner termed this approach", "“designing for mass acceptance.”^5"], s.SMALL, foot=True)
    s.save("inside")
def LOGOAT(right, foot, w): h = w*y.LOGO["h"]/y.LOGO["w"]; return y.logo(right-w, foot-h, h)
if __name__ == "__main__":
    outside(*sys.argv[1:3]); inside(*sys.argv[1:3])
