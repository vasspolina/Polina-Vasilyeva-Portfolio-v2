"""The SALE email's picture as a sign on the store front: lit tubes, the light of the gradient installation running down them, SALE in white clock segments.

The colors are the flagship's own (flagship_guide.py). It moves slowly by itself and stands still with reduced motion.

    python3 aw_sale.py      # writes assets/alexander-wang/mail-sale.svg
"""
import os
W, H, N = 1500, 1866, 15
LIGHT = ("#2C60F0", "#5166F1", "#8575F4", "#B374F6", "#FF5FC0", "#B374F6", "#8575F4", "#5166F1", "#2C60F0")
LW, LH, T, G, GAP = 236, 430, 50, 5, 62      # a letter, its strokes, the hair between segments, the space between letters
SEG = {"S": "afgcd", "A": "abcefg", "L": "fed", "E": "afged"}
def segs(x, y):
    """The seven strokes of a clock figure, mitred where they meet."""
    q, m, r, b = T / 2, y + LH / 2, x + LW, y + LH; g = G
    return {"a": [(x + g, y), (r - g, y), (r - T - g, y + T), (x + T + g, y + T)], "d": [(x + T + g, b - T), (r - T - g, b - T), (r - g, b), (x + g, b)],
            "f": [(x, y + g), (x + T, y + T + g), (x + T, m - q - g), (x + q, m - g), (x, m - q - g)], "e": [(x, m + q + g), (x + q, m + g), (x + T, m + q + g), (x + T, b - T - g), (x, b - g)],
            "b": [(r, y + g), (r - T, y + T + g), (r - T, m - q - g), (r - q, m - g), (r, m - q - g)], "c": [(r, m + q + g), (r - q, m + g), (r - T, m + q + g), (r - T, b - T - g), (r, b - g)],
            "g": [(x + q + g, m), (x + T + g, m - q), (r - T - g, m - q), (r - q - g, m), (r - T - g, m + q), (x + T + g, m + q)]}
def art():
    full = 4 * LW + 3 * GAP; x0, y0 = (W - full) / 2, (H - LH) / 2; h = H / N
    d = "".join("M" + "L".join(f"{u:.1f} {v:.1f}" for u, v in segs(x0 + i * (LW + GAP), y0)[k]) + "z" for i, ch in enumerate("SALE") for k in SEG[ch])
    st = lambda *s: "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in s)
    light = "".join(f'<stop offset="{i / 8:.3f}" stop-color="{c}"/>' for i, c in enumerate(LIGHT))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><style>.l{{animation:l 24s linear infinite}}@keyframes l{{to{{transform:translateY({H}px)}}}}@media (prefers-reduced-motion:reduce){{.l{{animation:none}}}}</style>
<defs><linearGradient id="l" x2="0" y2="1">{light}</linearGradient>
<linearGradient id="t" x2="0" y2="1">{st((0, "#000", 1), (.12, "#000", .9), (.26, "#000", .42), (.4, "#000", 0))}{st((.38, "#fff", 0), (.46, "#fff", .5), (.5, "#fff", .95), (.54, "#fff", .5), (.62, "#fff", 0))}{st((.6, "#000", 0), (.74, "#000", .42), (.88, "#000", .9), (1, "#000", 1))}</linearGradient>
<pattern id="p" width="{W}" height="{h:.4f}" patternUnits="userSpaceOnUse"><rect width="{W}" height="{h + .5:.2f}" fill="url(#t)"/></pattern>
<linearGradient id="v">{st((0, "#000", .92), (.16, "#000", .12), (.5, "#000", 0), (.84, "#000", .12), (1, "#000", .92))}</linearGradient>
<filter id="s" x="-20%" y="-30%" width="140%" height="160%"><feGaussianBlur stdDeviation="26"/></filter><filter id="g" x="-20%" y="-30%" width="140%" height="160%"><feGaussianBlur stdDeviation="11"/></filter></defs>
<rect width="{W}" height="{H}" fill="#000"/><g class="l"><rect y="{-H}" width="{W}" height="{H + 1}" fill="url(#l)"/><rect width="{W}" height="{H}" fill="url(#l)"/></g>
<rect width="{W}" height="{H}" fill="url(#p)"/><rect width="{W}" height="{H}" fill="url(#v)"/>
<path d="{d}" fill="#000" stroke="#000" stroke-width="40" filter="url(#s)" opacity=".9"/><path d="{d}" transform="translate(0 12)" fill="#000" stroke="#000" stroke-width="10" stroke-linejoin="round"/>
<path d="{d}" fill="#fff" filter="url(#g)" opacity=".75"/><path d="{d}" fill="#fff"/></svg>'''
if __name__ == "__main__": open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets/alexander-wang/mail-sale.svg"), "w").write(art())
