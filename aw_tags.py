"""Alexander Wang bodywear: the clothing tags, set like luggage labels. Six tags hang on strings from the top of a blue field.

Every word is already on the packs, the neck label or the care label; the face is the brand's own. Type is outlined.

    python3 aw_tags.py        # writes assets/alexander-wang/tags/*.svg (needs the desktop fonts)
    import aw_tags; aw_tags.html("../", VER)
"""
import os, re
import aw_stickers as s, aw_labels as L
A, R, B, W = s.A, s.R, s.B, s.W
rect, circ, P, at = s.rect, s.circ, s.P, s.at
OUT = "assets/alexander-wang/tags/"; TW, M = 480, 30; CAP = .701; T = {}

def wide(t, y, c, x0=M, x1=TW - M, w="Bold", most=999):
    """A line whose ink runs from x0 to x1, its capitals hanging from y. Returns art and the next y."""
    _, lo, hi = A._run(t, w, 100, 0); z = min(100 * (x1 - x0) / (hi - lo), most); return A.text(t, x0, y + z * CAP, z, w, c, "s", 0), y + z * CAP
def put(t, x, y, z, c, w="Bold", a="s"): return A.text(t, x, y, z, w, c, a)
def hole(y, ring, hub): return circ(TW / 2, y, 56, "none", ring, 4) + circ(TW / 2, y, 21, hub)
def shape(h, kind, c):
    d = {"cut": f"M44 0H{TW - 44}L{TW} 44V{h}H0V44z", "round": f"M26 0H{TW - 26}Q{TW} 0 {TW} 26V{h - 26}Q{TW} {h} {TW - 26} {h}H26Q0 {h} 0 {h - 26}V26Q0 0 26 0z", "square": f"M0 0H{TW}V{h}H0z"}[kind]
    return f'<path fill="{c}" d="{d}"/>', d
def tag(n, h, kind, c, body, alt, eye=78):
    a, d = shape(h, kind, c); T[n] = (h, eye, alt, f'<clipPath id="c"><path d="{d}"/></clipPath><g clip-path="url(#c)">{a}{body}</g>')
bars = lambda x, y, w, h, c=B: A.barcode(x, y, w, h).replace(B, c)

# 1  the size, as large as the tag
_, lo, hi = A._run("M", "Bold", 100, 0); z = 100 * 420 / (hi - lo); mh = z * CAP
y = 156 + 30 + mh + 30
tag("size", 1040, "cut", R, hole(74, W, W) + A.wordmark(96, 136, 148, W) + A.bodywear(TW - 76, 136, 108, W) + rect(0, 156, TW, mh + 60, W) + A.text("M", M, 186 + mh, z, "Bold", B, "s", 0)
    + rect(0, y, TW, 1040 - y, R) + wide("CLASSIC", y + 40, W)[0] + wide("BRIEFS", y + 148, W)[0] + L.garment("briefs", "g", TW / 2, y + 382, 290), "Tag: a large blue M, classic briefs, the garment drawn below")

# 2  the airline tag: rows between red rules
rule = lambda y: rect(0, y, TW, 5, R)
b = hole(96, R, B) + A.lockup(TW / 2, 188, TW - 2 * M)
b += rule(308)
b += put("SIZE", M, 360, 27, B) + wide("SMALL", 380, B)[0] + rule(494)
b += put("COLOR", M, 536, 27, B) + wide("WHITE", 556, B)[0] + rule(680)
for i, f in enumerate(A.FACTS[:4]): b += put(f, M, 726 + i * 44, 29, B, "Medium") + put("100%", TW - M, 726 + i * 44, 29, B, "Bold", "e")
b += rule(884) + bars(M, 916, TW - 2 * M, 96)
tag("style", 1042, "round", W, b, "Tag: size small, color white, pre-shrunk, comfort, fit and quality 100%, a barcode", 96)

# 3  the letter in its frame
b = circ(TW / 2, 62, 21, W) + P(f"M{M + 5} 120H{TW - M - 5}V536H{M + 5}z", "none", W, 10) + A.amark(TW / 2, 168, 300, W, W) + wide("whenever.", 580, W)[0] + wide("wherever.", 668, W)[0]
tag("letter", 800, "square", R, b, "Tag: white letter a over bodywear in a white frame, whenever. wherever. below", 62)

# 4  the facts as a printed form
cell = lambda x, y, w, h, a, v: P(f"M{x} {y}h{w}v{h}h{-w}z", W, B, 5) + put(a, x + 18, y + 36, 22, B, "Medium") + put(v, x + 18, y + h - 20, 44, B)
b = circ(TW / 2, 56, 21, B) + wide("BODYWEAR FACTS", 108, B)[0]
for i, f in enumerate(("serving size", "pre-shrunk", "comfort", "fit", "quality", "durability")): b += cell(M + (i % 2) * 210, 172 + i // 2 * 124, 210, 124, f, "1" if not i else "100%")
b += rect(0, 576, TW, 324, R) + wide("MICRO", 610, W)[0] + wide("RIBBED", 736, W)[0]
tag("facts", 866, "square", W, b, "Tag: bodywear facts in six boxes, micro ribbed in white on red", 56)

# 5  what it is made of, in three languages, from the care label
b = hole(84, B, R) + wide("100%", 176, B)[0]
y = 340
for t in ("cotton", "coton"): a, y = wide(t, y, R); b += a; y += 24
b += A.text("棉", M - 4, y + 148, 158, "Han", R, "s", 0) + A.text("中国制造", TW - M, y + 66, 51, "Han", B, "e", 0) + put("made in china", TW - M, y + 112, 27, B, "Medium", "e") + put("fabriqué en chine", TW - M, y + 148, 21.5, B, "Medium", "e")
h5 = y + 196; b += rect(0, h5, TW, 15, R) + rect(0, h5 + 23, TW, 15, B) + wide("alexanderwang", h5 + 66, R)[0]
tag("cotton", round(h5 + 160), "round", W, b, "Tag: 100% cotton, coton, 棉, made in china", 84)

# 6  the bralette
b = hole(78, W, W) + rect(0, 156, TW, 360, W) + L.garment("v-neck bralettes", "g", TW / 2, 336, None, 290) + wide("V-NECK", 556, W)[0] + wide("BRALETTES", 658, W)[0] + s.slog("Treat Your Body Right!", TW / 2, 768, 420)
tag("bralettes", 830, "cut", R, b, "Tag: v-neck bralettes drawn on white, Treat Your Body Right! below")
ORDER = ("size", "style", "letter", "facts", "cotton", "bralettes")

def write():
    d = os.path.join(A.HERE, OUT); os.makedirs(d, exist_ok=True)
    for n, (h, _, _, b) in T.items():
        b = re.sub(r"-?\d+\.\d\d\d+", lambda m: f"{float(m.group()):.2f}", b); open(f"{d}{n}.svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {TW} {h}" width="{TW}" height="{h}">{b}</svg>')
def html(r, ver):
    """Each tag hangs on its string and swings about the top of it. --s: length of the string, --e: where its hole is, both as parts of the tag's width."""
    drop = (.34, .12, .62, .46, .08, .5)
    return '<div class="aw-hang" tabindex="0" role="group" aria-label="Clothing tags, scroll sideways">' + "".join(f'<div style="--s:{q};--e:{T[n][1] / TW:.4f};--d:{i}"><img src="{r}{OUT}{n}.svg?v={ver}" width="{TW}" height="{T[n][0]}" alt="{T[n][2]}" loading="lazy" decoding="async"></div>' for i, (n, q) in enumerate(zip(ORDER, drop))) + "</div>"
if __name__ == "__main__": write(); print({n: v[0] for n, v in T.items()})
