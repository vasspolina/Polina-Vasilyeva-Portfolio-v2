"""The Sasha Sedelnikov page: two stripes set like the Overview, the show with its posters and See you later with the
whole book in the plain slider (css/site.css, .show.is-plain). The spreads come from sedelnikov_pages.py, the cover
is a scan of the real copy. The facts (title, year, 180 pages, 15 copies) are those of the Garage Library record,
the place of printing is the book's own colophon."""
import glob, os

RECORD = "https://garagemca.org/en/programs/library/catalogue/L45116"
BOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "sasha-sedelnikov", "book")
ARROW = ('<svg viewBox="0 0 16 16" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.4" '
         'stroke-linecap="round" stroke-linejoin="round"><path d="{}"/></svg>')

def stripe(title, sub, text):
    return (f'<section class="sec overview stripe"><div class="overview-head"><h2 class="sec-h">{title}</h2>'
            f'<p class="overview-sub">{sub}</p></div><p class="stripe-body">{text}</p></section>')

def show(r, ver):
    return (f'<link rel="stylesheet" href="{r}css/sedelnikov-book.css?v={ver}">' + stripe(
        '<span lang="ru">Пучки серебряного света</span>', "Show Identity",
        "I&nbsp;designed the show identity for <span lang=\"ru\">Пучки серебряного света</span> (Bundles of Silver Light) at the Museum of the "
        "History of Yekaterinburg. The&nbsp;title runs vertically down the poster and each photograph takes the rest of the sheet. "
        "The&nbsp;posters take part in the exhibition themselves, out on the city streets: the citizens on them are the participants of the "
        "show, so the campaign works as a preview of the&nbsp;exhibition."))

def html(r, ver):
    a = f"{r}assets/sasha-sedelnikov/book"
    n = len(glob.glob(os.path.join(BOOK, "spread-*-2200.webp")))
    size = "(max-width: 900px) 100vw, 1099px"
    slides = (f'<figure class="show-slide sb-cover is-on" data-cap="Sasha Sedelnikov, See you later"><img src="{a}/cover-1100.webp?v={ver}" '
              'width="1100" height="1800" alt="Cover of See you later: До скорой встречи! handwritten over green water, a swimmer in red below" '
              'loading="lazy" decoding="async"></figure>')
    # one spread is fetched ahead of the reader at a time (js/site.js, data-src)
    slides += "".join(
        f'<figure class="show-slide" data-cap="Sasha Sedelnikov, See you later"><img data-src="{a}/spread-{i:02d}-2200.webp?v={ver}" '
        f'data-srcset="{a}/spread-{i:02d}-1100.webp?v={ver} 1100w, {a}/spread-{i:02d}-2200.webp?v={ver} 2200w" sizes="{size}" '
        f'width="2200" height="1806" alt="See you later, spread {i} of {n}" decoding="async"></figure>' for i in range(1, n + 1))
    return stripe("See you later",
        f'Photobook, 2015. 180 pages, edition of&nbsp;15.<br><a href="{RECORD}" rel="noopener">In the library of the Garage Museum of Contemporary Art, Moscow&nbsp;↗</a>',
        "I&nbsp;designed See you later, a photobook by Sasha Sedelnikov, printed at the Gerrit Rietveld Academie in Amsterdam. "
        "I&nbsp;paced the monochrome sequences against the colour ones and against the paper, so the images set their own&nbsp;rhythm.") + f"""
<section class="sec sb" aria-label="See you later, the photobook">
<div class="show is-plain" role="group" aria-label="See you later, page by page" aria-roledescription="carousel" style="--ar:2200/1806;--on:{1 / (n + 1):.4f}">
<div class="show-frame">{slides}
<button type="button" class="hit hit-prev" tabindex="-1" aria-hidden="true"></button><button type="button" class="hit hit-next" tabindex="-1" aria-hidden="true"></button></div>
<div class="show-line" aria-hidden="true"><i></i></div>
<div class="show-bar"><span class="show-cap">Sasha Sedelnikov, See you later</span><span class="show-pill"><button type="button" class="show-prev" aria-label="Previous spread">{ARROW.format("M13.5 8h-11M7 3.5 2.5 8 7 12.5")}</button><span class="show-n" aria-live="polite">1/{n + 1}</span><button type="button" class="show-next" aria-label="Next spread">{ARROW.format("M2.5 8h11M9 3.5 13.5 8 9 12.5")}</button></span></div>
</div>
</section>"""
