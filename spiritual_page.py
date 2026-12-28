"""The Spiritual Labour page: the typeface from 300 px down to 24, every character on one grid, then the facts and the file.
build.py calls html(). On its own, python3 spiritual_page.py rewrites just this page in place."""
import html as H, json, os, re, time
from fontTools.ttLib import TTFont
HERE = os.path.dirname(os.path.abspath(__file__)); esc = lambda s: H.escape(str(s))
# size, spacing in em (tight when large, open when small), words
LINES = [(300, -.022, "Spiritual"), (300, -.022, "Labour"), (200, -.014, "Bowls swell"), (140, -.006, "and close"), (96, .004, "Terminals turn back"),
         (64, .014, "Capitals and figures"), (40, .028, "0123456789"), (24, .05, "I cut the letters on a curve rather than a stem.")]
SETS = ["ABCDEFGHIJKLMNOPQRSTUVWXYZ", "0123456789", ".,:;…!¡?¿·•*'\"‘’“”‚„‹›«»-–—_()[]{}/\\|¦", "&@©#%‰$¢€£¥+−×÷=<>~^°⁄"]
def font(): return TTFont(os.path.join(HERE, "fonts/SpiritualLabour-Regular.woff2"))
def html(r, ver, p, prv, nxt):
    f = font(); cm = f.getBestCmap(); n = len(f.getGlyphOrder()) - 1             # the empty box is not counted
    first = "".join(SETS); shown = {cm[ord(c)] for c in first}
    rest = "".join(chr(c) for c in sorted(cm) if c > 0xBF and chr(c).isupper() and cm[c] not in shown and c != 0xD0)   # eth and the crossed D look the same
    left = lambda ch: f"--l:{-f['hmtx'][cm[ord(ch)]][1] / 1000}em"                 # the ink of every first letter stands on the margin
    line = lambda i, s, sp, w: f'<span class="sl-line" style="--s:{s};--t:{sp}em;--i:{i};{left(w[0])}"><span contenteditable spellcheck="false">{esc(w)}</span></span>'
    rows = [line(i, *l) for i, l in enumerate(LINES)]
    rows = f'<h1>{rows[0]} {rows[1]}</h1>' + "".join(f"<p>{x}</p>" for x in rows[2:])
    cells = "".join(f'<button type="button" style="{left(c)}">{esc(c)}</button>' for c in first + rest)
    facts = [("Year", p["year"]), ("Role", "Typeface"), ("Styles", "Regular"), ("Glyphs", n), ("Formats", "OTF, WOFF2"), ("Design", "Polina Vasilyeva")]
    return f"""<main id="main" class="page project sl">
<link rel="preload" href="{r}fonts/SpiritualLabour-Regular.woff2?v={ver}" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{r}css/spiritual.css?v={ver}">
<style>@font-face {{ font-family: "Spiritual Labour"; src: url("{r}fonts/SpiritualLabour-Regular.woff2?v={ver}") format("woff2"); font-display: block; }}</style>
<section class="sl-open">{rows}</section>
<section class="sl-set" aria-label="Glyphs">
  <div class="sl-one" aria-live="off"><span style="{left("A")}">A</span></div>
  <div class="sl-all">{cells}</div>
</section>
<section class="sl-info">
  <h2>{esc(p["name"])},<br><span>{esc(p["meta"].split(", ")[-1])}</span></h2>
  <div>
    <div class="sl-text">{"".join(f"<p>{esc(x)}</p>" for x in p["desc"])}</div>
    <dl>{"".join(f"<div><dt>{k}</dt><dd>{esc(v)}</dd></div>" for k, v in facts)}</dl>
    <a class="pill-btn sl-get" href="{r}fonts/download/SpiritualLabour-Regular.zip?v={ver}" download>Download Spiritual Labour, OTF and WOFF2</a>
  </div>
</section>
<script src="{r}js/spiritual.js?v={ver}" defer></script>

<nav class="case-pn" aria-label="More projects">
  <a class="case-prev" href="{r}projects/{prv['slug']}.html"><span>Prev:</span>{esc(prv['name'])}</a>
  <a class="case-next" href="{r}projects/{nxt['slug']}.html"><span>Next:</span>{esc(nxt['name'])}</a>
</nav>
</main>
"""
if __name__ == "__main__":
    f = os.path.join(HERE, "projects/spiritual-labour.html"); s = open(f).read()
    P = json.load(open(os.path.join(HERE, "content.json"))); P = P if isinstance(P, list) else P["projects"]
    p = next(x for x in P if x["slug"] == "spiritual-labour")
    pn = [dict(slug=a, name=H.unescape(b)) for a, b in re.findall(r'class="case-(?:prev|next)" href="\.\./projects/([\w-]+)\.html"><span>\w+:</span>([^<]+)', s)]
    m = html("../", int(time.time()), p, *pn); open(f, "w").write(re.sub(r'<main.*</main>\n', lambda _: m, s, flags=re.S)); print("page written")
