"""The Compass typefaces as outlines: every letter with its width, and the kerning of the font files. compass_guide.py and compass_stats.py set type from them.

The font files stay in _source-portfolio/fonts/compass, which is not in the repository, and are never served. GT Pressura Mono, the face
of the numerals in the guide, is read from the installed fonts.

    python3 compass_type.py      writes compass_type.json
"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); FONTS = os.path.join(HERE, "_source-portfolio/fonts/compass/")
FACES = {"r": "CompassSans-Regular.ttf", "m": "CompassSans-Medium.ttf", "b": "CompassSans-Bold.ttf", "s": "CompassSerif-Regular.ttf", "e": "CompassSerif-SemiBold.ttf", "g": "GT-Pressura-Mono-Light.otf"}
SET = ["ABCDEFGHIJKLM", "NOPQRSTUVWXYZ", "abcdefghijklm", "nopqrstuvwxyz", "0123456789", "$%&#@.,:;’“”?!()+°"]
MORE = "/-–—"
def kerner(ft):
    """The kerning between two glyphs, from the font's own table."""
    G = ft["GPOS"].table if "GPOS" in ft else None
    look = [G.LookupList.Lookup[n] for n in sorted({n for r in G.FeatureList.FeatureRecord if r.FeatureTag == "kern" for n in r.Feature.LookupListIndex})] if G else []
    subs = [[(t, {g: i for i, g in enumerate(t.Coverage.glyphs)}) for t in (getattr(t, "ExtSubTable", t) for t in L.SubTable) if t.LookupType == 2] for L in look]
    def kern(a, b):
        for L in subs:
            for t, cov in L:
                if a not in cov: continue
                if t.Format == 1:
                    v = [r.Value1 for r in t.PairSet[cov[a]].PairValueRecord if r.SecondGlyph == b]
                    if v: return getattr(v[0], "XAdvance", 0) or 0
                else: return getattr(t.Class1Record[t.ClassDef1.classDefs.get(a, 0)].Class2Record[t.ClassDef2.classDefs.get(b, 0)].Value1, "XAdvance", 0) or 0
        return 0
    return kern
def main():
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen
    from fontTools.ttLib import TTFont
    out = {"kern": {}}; chars = "".join(SET) + MORE
    for k, f in FACES.items():
        t = TTFont(next(p for d in (FONTS, "/Library/Fonts", os.path.expanduser("~/Library/Fonts")) for p in [os.path.join(d, f)] if os.path.exists(p)))
        gs, cm, s = t.getGlyphSet(), t.getBestCmap(), 1000 / t["head"].unitsPerEm; out[k] = {}
        for c in chars:
            if ord(c) not in cm: print(f, "has no", c); continue
            p = SVGPathPen(gs, lambda v: str(round(v))); gs[cm[ord(c)]].draw(TransformPen(p, (s, 0, 0, -s, 0, 0))); out[k][c] = [round(gs[cm[ord(c)]].width * s), p.getCommands()]
        kern = kerner(t)
        if k != "g": out["kern"].update({k + a + b: round(v * s) for a in out[k] for b in out[k] if (v := kern(cm[ord(a)], cm[ord(b)]))})
    json.dump(out, open(os.path.join(HERE, "compass_type.json"), "w"), ensure_ascii=False, separators=(",", ":")); print({k: len(v) for k, v in out.items()})
if __name__ == "__main__": main()
