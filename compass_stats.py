"""The stats sheet of the Compass guide, set in Compass Sans (compass_sans.json): the weights are those of the guide, Medium for the figures,
Bold for heads and numbers, Regular for the text. Three columns on one page. The label stands alone at the left; the numbers of the list hang
in a column of their own; under each figure the head is flush and its text indented. Three sizes: 17, 26 and 136.

    python3 compass_stats.py      writes assets/compass/print/stats-list.svg
"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); C = json.load(open(os.path.join(HERE, "compass_sans.json")))
LOGO = json.load(open(os.path.join(HERE, "compass_outlines.json")))["pieces"]["logo"]
W, H, M, RULE = 1224, 792, 40, "#8c8c8c"
TRACK = {17: 8, 26: 2, 136: 12}     # thousandths of an em: small type on black a little more open
SPACE = {17: 262, 26: 245, 136: 0}  # the word space, narrower than the 300 of the font
def bounds(d):
    from fontTools.pens.boundsPen import BoundsPen
    from fontTools.svgLib.path import parse_path
    b = BoundsPen(None); parse_path(d, b); return b.bounds
def text(x, y, size, f, t, ink=False):
    """One line with its baseline at y; ink sets the first letter itself on x, not the space it carries."""
    k, p, o = size / 1000, 0, ""
    if ink: p = -bounds(C[f][t[0]][1])[0]
    for i, c in enumerate(t):
        if c == " ": p += SPACE[size] + TRACK[size]; continue
        w, d = C[f][c]; o += f'<path transform="translate({x + p * k:.2f} {y:.2f}) scale({k})" d="{d}"/>'
        p += w + TRACK[size] + (C["kern"].get(f + t[i:i + 2], 0) if i + 1 < len(t) else 0)
    text.end = x + p * k; return o
REACH = [("3", ["Compass offices in Back Bay,", "Cambridge, and Chestnut Hill"]), ("30", ["Compass locations nationwide"]), ("90", ["Top-producing local agents"]),
         ("1,400+", ["Compass agents coast to coast"]), ("$900M+", ["Total yearly sales volume", "in Greater Boston"]), ("$4.5B", ["Value of Compass exclusives", "nationwide as of Q4 2016"])]
GROWTH = ("$7B", "Our Growth", ["Our national sales volume in 2016,", "representing a 251% spike —", "Southern California accounted", "for $1.3B of that increase."])
HOMES = ("58K", "Our Homes", ["Compass transactions that took", "place nationwide in 2016 — our", "SoCal team experienced a 155% rise", "year-over-year in total transactions."])
def stat(x, y, s):
    """y: the baseline of the figure."""
    o = text(x, y, 136, "m", s[0], True) + text(x, y + 44, 17, "b", s[1], True)
    return o + "".join(text(x + 17, y + 66 + 22 * i, 17, "r", l) for i, l in enumerate(s[2]))
def sheet():
    A, B, D = M, 296, 822; top, foot = M, H - M; o = ""; cap = .7
    o += text(A, top + 17 * cap, 17, "b", "Local Expertise with", True) + text(A, top + 17 * cap + 22, 17, "b", "National Reach", True)
    y = top + 26 * cap
    for n, ls in REACH:
        o += text(B, y, 26, "b", n, True)
        for l in ls: o += text(B + 124, y, 26, "r", l, True); y += 32; assert text.end < D - 40, (l, text.end)
    o += stat(D, top + 136 * cap, GROWTH) + stat(D, foot - 66 - 22 * 3, HOMES)
    x0, y0, x1, y1 = LOGO["o"]; k = 150 / (x1 - x0)
    o += f'<path transform="translate({A} {foot - (y1 - y0) * k:.2f}) scale({k:.5f}) translate({-x0} {-y0})" d="{LOGO["d"]}" fill-rule="evenodd"/>'
    r = "".join(f'<rect x="{x - 16}" y="{top}" width=".75" height="{foot - top}"/>' for x in (B, D))
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}"/><g fill="#fff">{o}</g><g fill="{RULE}">{r}</g></svg>'
if __name__ == "__main__": open(os.path.join(HERE, "assets/compass/print/stats-list.svg"), "w").write(sheet())
