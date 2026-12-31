"""See you later, Sasha Sedelnikov's photobook, as a book to leaf through: the real copy's cover and scanned spreads
(sedelnikov_scans.py), shown the way Joris Kritis shows books on joriskritis.com: flat, straight from above, the closed
book first, then "See inside" with First, Last and a count. css/sedelnikov-book.css, js/sedelnikov-book.js.
The facts (title, year, 180 pages, 15 copies, designer) are those of the Garage Library record."""
import os, re

RECORD = "https://garagemca.org/en/programs/library/catalogue/L45116"
BOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "sasha-sedelnikov", "book")
# what each spread shows, for screen readers only
ALT = ["A girl asleep on a sofa; a porcelain teapot", "A camp under a wide sky, printed on its side; a woman with wind in her hair",
       "Reeds, printed on their side; two factory chimneys over water", "A man at the water's edge, printed on its side; a woman behind a fan",
       "A figure in a dark kitchen; pots on the stove", "A forked pine; white goats in a field",
       "A house in smoke, printed on its side; two women by a window", "A wrecked car at a petrol station",
       "Glasses and a bottle on a table; dry ground, printed on their side", "Dead birches at a lake, printed on its side; a girl by a wire fence",
       "Sun on water; a figure seen from behind", "A tree in a park; a woman in a fitting room",
       "A woman by a New Year tree; blue sky, printed on its side", "A man looking out of a cellar; a singer's poster over a well"]

def html(r, ver):
    a = f"{r}assets/sasha-sedelnikov/book"
    n = len([f for f in os.listdir(BOOK) if re.fullmatch(r"\d\d-left-1100\.webp", f)])
    assert n == len(ALT)
    size = "(max-width: 900px) 48vw, 46svh"
    pages = "".join(
        f'<div class="sb-spread" data-spread="{i}" role="group" aria-label="Spread {i} of {n}: {ALT[i - 1]}" hidden>' + "".join(
            f'<img class="sb-{s}" data-src="{a}/{i:02d}-{s}-1100.webp?v={ver}" data-srcset="{a}/{i:02d}-{s}-550.webp?v={ver} 550w, {a}/{i:02d}-{s}-1100.webp?v={ver} 1100w" '
            f'sizes="{size}" width="1100" height="1800" alt="" decoding="async">' for s in ("left", "right")) + '</div>' for i in range(1, n + 1))
    return f"""<link rel="stylesheet" href="{r}css/sedelnikov-book.css?v={ver}">
<section class="sec sb" aria-label="See you later, the photobook">
<h2 class="sec-h sb-h">See you later</h2>
<p class="sec-note sb-note">Photobook, 2015. 180 pages, edition of&nbsp;15. In&nbsp;the <a href="{RECORD}" rel="noopener">library of the Garage Museum of Contemporary Art, Moscow&nbsp;↗</a></p>
<div class="sb-book is-closed" data-count="{n}" style="--edge-l:url({a}/edge-left-60.webp?v={ver});--edge-r:url({a}/edge-right-60.webp?v={ver})">
<div class="sb-body">
<i class="sb-edge sb-edge-l"></i><i class="sb-edge sb-edge-r"></i>
<img class="sb-cover" src="{a}/cover-1100.webp?v={ver}" srcset="{a}/cover-550.webp?v={ver} 550w, {a}/cover-1100.webp?v={ver} 1100w" sizes="{size}" width="1100" height="1800" alt="Cover of See you later: До скорой встречи! handwritten over green water, a swimmer in red below" loading="lazy" decoding="async">
{pages}
<div class="sb-leaf" aria-hidden="true"></div>
<button class="sb-turn sb-prev" type="button" aria-label="Previous spread"></button><button class="sb-turn sb-next" type="button" aria-label="See inside"></button>
</div>
<div class="sb-bar"><p>Sasha Sedelnikov, See you later</p><p class="sb-ctl"><button type="button" class="sb-in">See inside</button><button type="button" class="sb-first">First</button><button type="button" class="sb-last">Last</button><span class="sb-n" aria-live="polite"></span></p></div>
</div>
</section>
<script src="{r}js/sedelnikov-book.js?v={ver}" defer></script>"""
