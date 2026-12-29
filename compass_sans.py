"""Compass Sans as it is embedded in the 2018 Campaign Style Guide: outlines, widths, and the kerning measured from the lines of the guide.

The file holds only the letters the guide uses. That covers every word of the guide itself, so its copy is set in the real typeface.

    python3 compass_sans.py "path/to/Compass 2018 Campaign Style Guide_JPS_R01.pdf"      writes compass_sans.json
"""
import io, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "compass_sans.json")
WEIGHT = {"Regular": "r", "Medium": "m", "Bold": "b"}
def letters(pdf):
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen
    from fontTools.ttLib import TTFont
    from pypdf import PdfReader
    out, seen = {}, set()
    for page in PdfReader(pdf).pages:
        for f in (page["/Resources"].get("/Font") or {}).values():
            f = f.get_object(); name = str(f["/BaseFont"]); d = f.get("/FontDescriptor")
            if name in seen or "CompassSans" not in name or not d or f["/Subtype"] == "/Type0": continue
            seen.add(name); t = TTFont(io.BytesIO(d["/FontFile2"].get_data())); gs, s = t.getGlyphSet(), 1000 / t["head"].unitsPerEm; k = WEIGHT[name.rsplit("-", 1)[1]]; out[k] = {}
            order = {n: i for i, n in enumerate(t.getGlyphOrder())}
            for c, g in t.getBestCmap().items():
                if c < 33 or (not getattr(t["glyf"][g], "numberOfContours", 0)): continue
                p = SVGPathPen(gs, lambda v: f"{v:.0f}"); gs[g].draw(TransformPen(p, (s, 0, 0, -s, 0, 0))); out[k][chr(c)] = [round(gs[g].width * s), p.getCommands()]
            out[k][" "] = [round(gs[t.getBestCmap()[32]].width * s) if 32 in t.getBestCmap() else 250, ""]
    return out
def rest(L):
    """Letters the guide keeps in a second, unnamed part of the font: the outline from compass_outlines.json, the width from the distance to what follows."""
    J = json.load(open(os.path.join(HERE, "compass_outlines.json"))); d = {}
    for p in J["pages"].values():
        for l in p["text"]:
            for (a, x), (_, y) in zip(l["g"], l["g"][1:]): d.setdefault(a, []).append(y - x)
    for k, p in J["glyphs"].items():
        c = chr(int(k[1:], 16))
        if k[0] in L and c not in L[k[0]] and k in d: L[k[0]][c] = [round(sorted(d[k])[len(d[k]) // 2]), p]
def kerning(L):
    """What the guide adds or takes away between two letters, against their widths; lines set with one tracking agree, so the middle value holds."""
    pairs = {}
    for p in json.load(open(os.path.join(HERE, "compass_outlines.json")))["pages"].values():
        for l in p["text"]:
            t, g = l["t"], l["g"]; i = [n for n, c in enumerate(t) if c != " "]
            if len(i) != len(g): continue
            for (a, x), (b, y), m, n in zip(g, g[1:], i, i[1:]):
                w = a[0]
                if n == m + 1 and w in L and t[m] in L[w]: pairs.setdefault(w + t[m] + t[n], []).append(y - x - L[w][t[m]][0])
    return {k: round(sorted(v)[len(v) // 2]) for k, v in pairs.items()}
if __name__ == "__main__":
    L = letters(sys.argv[1]); rest(L); L["kern"] = {k: v for k, v in kerning(L).items() if v}; json.dump(L, open(OUT, "w"), ensure_ascii=False)
    print({k: len(v) for k, v in L.items()})
