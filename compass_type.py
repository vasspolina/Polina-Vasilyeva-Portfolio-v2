"""The letters of the Compass typefaces as outlines, for the Typography section of the guide (compass_guide.py). Needs the fonts installed.

    python3 compass_type.py      writes compass_type.json
"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
FACES = {"t": "TiemposHeadline-Regular.otf", "h": "HarmoniaSansPro-Regular.ttf", "k": "HarmoniaSansPro-SemiBd.ttf", "g": "GT-Pressura-Mono-Light.otf"}
SET = ["ABCDEFGHIJKLM", "NOPQRSTUVWXYZ", "abcdefghijklm", "nopqrstuvwxyz", "0123456789", "$%&#@.,:;’“”?!()+°"]
def main():
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen
    from fontTools.ttLib import TTFont
    out = {}
    for k, f in FACES.items():
        t = TTFont(next(p for d in ("/Library/Fonts", os.path.expanduser("~/Library/Fonts")) for p in [os.path.join(d, f)] if os.path.exists(p)))
        gs, cm, s = t.getGlyphSet(), t.getBestCmap(), 1000 / t["head"].unitsPerEm; out[k] = {}
        for c in "".join(SET):
            if ord(c) not in cm: print(f, "has no", c); continue
            p = SVGPathPen(gs, lambda v: str(round(v))); gs[cm[ord(c)]].draw(TransformPen(p, (s, 0, 0, -s, 0, 0))); out[k][c] = [round(gs[cm[ord(c)]].width * s), p.getCommands()]
    json.dump(out, open(os.path.join(HERE, "compass_type.json"), "w"), ensure_ascii=False)
if __name__ == "__main__": main()
