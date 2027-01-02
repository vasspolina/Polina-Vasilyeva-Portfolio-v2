"""Willow and Wu, the credits as outlines: letters and spacing exactly as set in the film's poster PDF (PP Editorial Old).

    python3 willow_credits.py "…/Willow and wu_round 1.pdf"       writes willow_credits.json, which identity_guides.py reads and js/willow.js animates
"""
import io, json, os, sys
import fitz
from fontTools.cffLib import CFFFontSet
from fontTools.pens.svgPathPen import SVGPathPen
HERE = os.path.dirname(os.path.abspath(__file__))
ROLES = [("DIRECTED BY", ["Kathy Meng"]), ("WRITTEN BY", ["Harry Bacon and Kathy Meng"]), ("CAST:", ["Aolan Guo", "Yves Yan", "Waley Wang", "Rachel Lu", "Moon Eldridge"]),
         ("PRODUCED BY", ["Sam Stulin, Jenna You"]), ("EXECUTIVE PRODUCER:", ["Nic Murphy"])]

def main(pdf):
    doc = fitz.open(pdf); page = doc[0]
    xref = next(f[0] for f in page.get_fonts() if "EditorialOld" in f[3])
    cff = CFFFontSet(); cff.decompile(io.BytesIO(doc.extract_font(xref)[3]), None); cs = cff[0].CharStrings
    chars = [(c["c"], c["origin"][0]/s["size"]*1000, c["origin"][1]) for b in page.get_text("rawdict")["blocks"] for l in b.get("lines", []) for s in l["spans"] if "EditorialOld" in s["font"] for c in s["chars"]]
    text = "".join(c[0] for c in chars).replace("\xa0", " ")
    space = next(chars[i+1][1]-chars[i][1] for i in range(len(text)-2) if text[i:i+3] == " BY"[:3])          # the width of a word space
    adv = lambda i: chars[i+1][1]-chars[i][1]
    def word(w, used=[0]):
        i = text.index(w, 0) if w not in ("Meng",) else text.index(w); return [(c, chars[i+k][1]-chars[i][1]) for k, c in enumerate(w)], i
    name = {" ": "space", ":": "colon", ",": "comma"}; G, W = {}, {}
    def width(c): cs[name.get(c, c)].draw(SVGPathPen(None)); return cs[name.get(c, c)].width
    def line(s):
        x, out = 0, []
        for w in s.split(" "):
            ls, i = word(w)
            for c, dx in ls:
                if c not in G:
                    p = SVGPathPen(None, ntos=lambda v: str(round(v))); cs[name.get(c, c)].draw(p); G[c] = p.getCommands()
                out.append([c, round(x+dx)])
            x += ls[-1][1]+width(w[-1])+space
        return [round(x-space), out]
    C = [[line(r), [line(n) for n in ns]] for r, ns in ROLES]
    json.dump({"g": G, "c": C}, open(os.path.join(HERE, "willow_credits.json"), "w"), separators=(",", ":"))
    print("space", round(space), "glyphs", len(G), [(r, c[0][0], [n[0] for n in c[1]]) for (r, _), c in zip(ROLES, C)])
if __name__ == "__main__": main(sys.argv[1])
