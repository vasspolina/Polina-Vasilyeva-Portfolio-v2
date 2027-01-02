"""The fifteen letters of the font and their bounds, from research_font.py (research_font.json)."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
G = json.load(open(os.path.join(HERE, "research_font.json"))); KEYS = list(G)

def bounds(d):
    from fontTools.svgLib.path import parse_path
    from fontTools.pens.boundsPen import BoundsPen
    b = BoundsPen(None); parse_path(d, b); return b.bounds
BOX = [bounds(G[k]["d"]) for k in KEYS]
