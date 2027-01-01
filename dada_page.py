"""The Dada page: a type specimen, then the neon, the posters and the wallpapers made for Everything Is Dada."""
import base64, json, os
from html import escape as esc
from fontTools.ttLib import TTFont
HERE = os.path.dirname(os.path.abspath(__file__))
INFECTED = set("ACIMOPQRXY8.,:;!?")
SETS = [("Capitals", "ABCDEFGHIJKLMNOPQRSTUVWXYZ"), ("Figures", "0123456789"), ("Punctuation", ".,:;…!?¡¿&@#$€£%()[]/–-“”‘’«»*+="),
        ("Accents", "ÀÁÂÃÄÅÆÇÈÉÊËÌÍÎÏÐÑÒÓÔÕÖØÙÚÛÜÝÞŸẞĄĆČĎĐĘĚĞİŁŃŇŐŒŘŚŠŞȘŤȚŮŰŹŻŽ")]
TITLES = [("Everything Is Dada", "xl"), ("Dada is political", "l"), ("Dada conquers", "l"), ("Art is dead!", "xl"), ("Dada Lounge", "l"), ("Dada Ball", "l"),
          ("Jean Arp, Marcel Duchamp, Suzanne Duchamp, Max Ernst, George Grosz, Francis Picabia, Man Ray, Kurt Schwitters, Sophie Taeuber-Arp, Beatrice Wood", "s")]
POSTERS = [("poster-everything", "roll", "Everything Is Dada, Yale University Art Gallery"), ("poster-conquers", "echo", "Dada conquers, Yale University Art Gallery"), ("poster-dead", "smear", "Art is dead, Yale University Art Gallery")]
BALL = [("ball-6", "bite", "To go to... Where was I going?, with a mask"), ("ball-8", "swirl", "I... I... I... Who am I?"), ("ball-9", "boil", "That's atrocious! with red creatures"),
        ("ball-1", "strips", "There's no telling what's going on"), ("ball-2", "columns", "So why aren't you going?"), ("ball-3", "belts", "To go to... Where was I going?"),
        ("ball-4", "liquid", "I... I... I... Who am I?, hand lettered"), ("ball-5", "boil", "That's atrocious! hand lettered"), ("ball-7", "tiles", "To go to... Where was I going?, in short lines")]
WALLS = [("wall-arp-1500", "arp", 1500, 550, "Wallpaper: a wooden sculpture coming into focus in four steps on blue"), ("wall-collage-1500", "collage", 1500, 600, "Wallpaper: collage of works from the collection, cut and stretched"),
         ("can-cut", "can", 1500, 600, "Wallpaper: a soda can wrapped in a black and white photogram, repeated")]

def sheets():
    """js/dada-sheets.js: the moving pictures written into a script, read only when the page is opened from the disk (js/dada.js)."""
    names = [f"{f}-1200.webp" for f, *_ in POSTERS + BALL] + [f"{f}.webp" for f, *_ in WALLS]
    data = {n: "data:image/webp;base64," + base64.b64encode(open(os.path.join(HERE, "assets/dada", n), "rb").read()).decode() for n in names}
    open(os.path.join(HERE, "js/dada-sheets.js"), "w").write("window.DADA_SHEETS = " + json.dumps(data) + ";\n")

def html(r, ver, p):
    sheets()
    tt = TTFont(os.path.join(HERE, "fonts/Dada-Regular.woff2")); n = len(tt.getGlyphOrder()); cm = tt.getBestCmap()
    N = json.load(open(os.path.join(HERE, "dada_neon.json"))); w, h = N["w"], N["h"]
    word = lambda t: "".join(f'<i{" class=x" if c in INFECTED else ""}>{c}</i>' for c in t)
    cover = "".join(f'<span class="dd-w">{word(x)}</span>' for x in ("EVERYTHING", "IS DADA"))
    grid = "".join(f'<h3 class="dd-sub">{esc(t)}</h3><div class="dd-grid">' + "".join(f'<button type="button" class="dd-g{" is-x" if c in INFECTED else ""}">{esc(c)}</button>' for c in s if ord(c) in cm) + "</div>" for t, s in SETS)
    titles = "".join(f'<p class="dd-t dd-{z}">{esc(t)}</p>' for t, z in TITLES)
    post = lambda L: "".join(f'<figure class="dd-poster"><img src="{r}assets/dada/{f}-1200.webp" width="1200" height="1800" loading="lazy" decoding="async" alt="Poster: {esc(a)}"><canvas data-fx="{k}" aria-hidden="true"></canvas></figure>' for f, k, a in L)
    walls = "".join(f'<figure class="dd-wall dd-wall-{k}" style="aspect-ratio:{W}/{H}"><img src="{r}assets/dada/{f}.webp" loading="lazy" decoding="async" alt="{esc(a)}"><canvas data-fx="{k}" aria-hidden="true"></canvas></figure>' for f, k, W, H, a in WALLS)
    zipf = f'{r}fonts/download/Dada-Regular.zip'
    dl = f'<a class="dd-btn is-solid" href="{zipf}" download>Download</a>'
    return f"""<link rel="stylesheet" href="{r}css/dada.css?v={ver}"><link rel="stylesheet" href="{r}css/axo.css?v={ver}">
<style>@font-face {{ font-family: "Dada"; src: url("{r}fonts/Dada-Regular.woff2?v={ver}") format("woff2"); font-display: block; }}</style>
<section class="dd dd-cover" aria-label="Everything Is Dada">
  <nav class="dd-nav" aria-label="Dada"><a class="dd-btn" href="#titles">Titles</a><a class="dd-btn" href="#features">Features</a><a class="dd-btn" href="#glyphs">Glyphs</a><a class="dd-btn" href="#neon">Neon</a><a class="dd-btn" href="#posters">Posters</a><a class="dd-btn" href="#wallpapers">Wallpapers</a>{dl}</nav>
  <div class="dd-big" aria-hidden="true">{cover}</div>
  <p class="dd-line">Dada Regular, {n} glyphs<br>Capitals and figures only</p>
</section>
<section class="dd sec" id="titles" data-tone="rgb(0, 0, 255)" data-ink="#fff">
  <h2 class="dd-h">Titles</h2>
  <div class="dd-frame dd-titles">{titles}</div>
</section>
<section class="dd sec" id="features">
  <h2 class="dd-h">Features</h2>
  <div class="dd-tiles">
    <div class="dd-tile is-wide"><div class="dd-bar"><span>Neutral (SS01)</span><button type="button" class="dd-sw" role="switch" aria-checked="false" aria-label="Neutral letters"><b></b></button></div><p class="dd-word" data-ss>QUARTZ</p></div>
    <div class="dd-tile"><div class="dd-bar"><span>Capitals only</span></div><p class="dd-word dd-case"><span class="dd-in">dada</span><span>dada</span></p></div>
    <div class="dd-tile is-full"><div class="dd-bar"><span>Type to try it</span></div><p class="dd-word dd-try" contenteditable spellcheck="false" role="textbox" aria-label="Type to try Dada">A cry against reason</p></div>
  </div>
</section>
<section class="dd sec" id="glyphs">
  <h2 class="dd-h">Glyphs</h2>
  <div class="dd-glyphs"><div class="dd-detail"><div class="dd-one" aria-live="polite"><span>A</span></div></div><div>{grid}</div></div>
</section>
<section class="dd sec" id="info">
  <h2 class="dd-h">Info</h2>
  <div class="dd-info">
    <div class="dd-col"><div class="dd-card is-blue"><h3>Design</h3><p>{esc(p["_by"]) if "_by" in p else "Polina Vasilyeva"}</p></div><div class="dd-card is-black"><h3>Neutral letters</h3><p>Archivo, <span style="white-space:nowrap">Omnibus-Type</span></p></div></div>
    <div class="dd-card"><h3>Styles</h3><p class="is-big">Regular</p></div>
    <div class="dd-card"><h3>Year</h3><p class="is-big">{esc(p["year"])}</p></div>
    <div class="dd-card"><h3>Formats</h3><p class="is-mid">OTF, TTF, WOFF2</p><h3>License</h3><p class="is-small">SIL Open Font License</p><a class="dd-btn is-solid is-large" href="{zipf}" download>Download Dada</a></div>
  </div>
</section>
<section class="dd sec" id="neon">
  <h2 class="dd-h">Neon</h2>
  <div class="dd-neon">
    <div class="dd-lit" role="img" aria-label="The neon, lit: a jellyfish after Jean Arp, one line of white light"><svg viewBox="{-w/2-70:.0f} {-h-210:.0f} {w+140:.0f} {h+140:.0f}" aria-hidden="true"><defs><filter id="dd-glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="22"/></filter><filter id="dd-near" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="6"/></filter></defs><g class="dd-tube"><path class="g0" filter="url(#dd-glow)" d="{N['d']}"/><path class="g1" filter="url(#dd-near)" d="{N['d']}"/><path class="g2" d="{N['d']}"/></g></svg></div>
    <div class="dd-axo"><img src="{r}assets/dada/axo-neon.svg?v={ver}" alt="Axonometric line drawing of the neon seen from the left: one bent glass tube clipped to seven stand-offs on the wall, its two ends turned back inside the cap, two leads hanging from them" loading="lazy"></div>
  </div>
  <figure class="dd-photo"><img src="{r}assets/dada/lounge-2070.webp?v={ver}" srcset="{r}assets/dada/lounge-1035.webp?v={ver} 1035w, {r}assets/dada/lounge-2070.webp?v={ver} 2070w" sizes="100vw" width="2070" height="1380" loading="lazy" alt="The Dada Lounge at the Yale University Art Gallery: the jellyfish neon glows on the right wall, the DADA neon at the far end"><img class="dd-off" src="{r}assets/dada/lounge-off.webp?v={ver}" alt="" aria-hidden="true" loading="lazy"></figure>
</section>
<section class="dd sec" id="posters">
  <h2 class="dd-h">Posters</h2>
  <div class="dd-posters">{post(POSTERS)}</div>
  <h3 class="dd-sub">Dada Ball</h3>
  <div class="dd-posters">{post(BALL)}</div>
</section>
<section class="dd sec" id="wallpapers">
  <h2 class="dd-h">Wallpapers</h2>
  <div class="dd-walls">{walls}</div>
</section>
<script src="{r}js/dada.js?v={ver}" defer></script>"""
