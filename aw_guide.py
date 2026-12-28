"""Alexander Wang bodywear guidelines: packaging, labels and art direction, live on the project page.

The artwork is vector (aw_art.py writes assets/alexander-wang/guide/*.svg from the brand's own typeface), the packs are
3D renders built to the sizes in the packaging brief (_mockup/aw), the campaign frames are the finished posters.
Interaction: js/aw-guide.js. The section is complete without it.

    import aw_guide; aw_guide.html("../", VER)
"""
import os, re
import aw_art, aw_axo, aw_expansion
HERE = os.path.dirname(os.path.abspath(__file__))
D = "assets/alexander-wang/"
COLORS = (("Waistband Red", "#E0271D"), ("Boxer Blue", "#0150B4"), ("Ribbed White", "#FFFFFF"))
# Names and sizes from the packaging brief.
FORMATS = [("carton", "1/2 Gallon Milk Carton", "Underwear Pack", "Crease to base 7 3/4 in, width all sides 3 3/4 in", "White milk carton printed Micro Ribbed Classic Briefs, with a red corner flash on the roof"),
           ("box", "Cereal Box", "Shirt Pack", "Crease to base 9 3/4 in, face 8 1/4 in, side 2 11/16 in", "White cereal box printed Micro Ribbed Short Sleeve Crewnecks"),
           ("pouch", "Polybag", "Single Pack", "Length 9 1/2 in, top to closure 1 in, width 8 in", "White polybag with the alexanderwang bodywear logo, held by a wire stand"),
           ("brick", "Bralettes", "Triangle, V-Neck", "3 servings per package", "White folded box printed Micro Ribbed Triangle Bralettes")]
PACKS = [("briefs", "Classic briefs", "carton"), ("thongs", "Classic thongs", "carton"), ("boxer briefs", "Classic boxer briefs", "carton"),
         ("v-neck bralettes", "V-neck bralettes", "brick"), ("triangle bralettes", "Triangle bralettes", "brick"),
         ("short sleeve crewnecks", "Short sleeve crewnecks", "box"), ("long sleeve crewnecks", "Long sleeve crewnecks", "box"),
         ("classic racer tanks", "Classic racer tanks", "box"), ("classic tanks", "Classic tanks", "box"), ("pouch", "Single pack", "pouch")]
# Lines from the campaign brief.
RULES = [("Don’t stay home", "Going outside only in bodywear: museum, supermarket, shopping, in front of tourist spots"),
         ("All about the packaging", "Similar to food commercial, uncanny. Large supermarket items or oversized packaging"),
         ("Workout in bodywear", "Funny workout postures, high heels, bright background, a little mean faces"),
         ("Colored hair", "Fluffy hair, very long hair, a lot of hair on the photo")]

# The illustrations (aw_art.py, flat-*.svg): file, name, in which color.
FLATS = [("v-neck-bralettes", "V-neck bralettes", "white"), ("briefs", "Classic briefs", "white"), ("briefs-black", "Classic briefs", "black"), ("v-neck-bralettes-black", "V-neck bralettes", "black"),
         ("triangle-bralettes", "Triangle bralettes", "white"), ("thongs", "Classic thongs", "white"), ("boxer-briefs", "Classic boxer briefs", "white"), ("boxer-briefs-black", "Classic boxer briefs", "black"),
         ("short-sleeve-crewnecks", "Short sleeve crewnecks", "white"), ("long-sleeve-crewnecks", "Long sleeve crewnecks", "white"), ("classic-racer-tanks", "Classic racer tanks", "white"), ("classic-tanks", "Classic tanks", "white")]

# The Whenever. Wherever. posters, shown here instead of in the campaigns below.
POSTERS = [("cookie", 2048, 2560, "Bodywear poster: a woman in a towel turban and white bodywear carries a tray with a cookie shaped like the letter a", "“Whenever. Wherever.”, SM and OOH campaign"),
           ("splits", 1600, 2000, "Bodywear poster: a woman in a white tee and briefs does the splits on a round rug with a red vacuum cleaner", ""),
           ("deckchair", 2048, 2560, "Bodywear poster: a woman in black bodywear lies on a striped deckchair holding a broken mirror", "Everyday activities, a cheeky twist"),
           ("workout", 2048, 2560, "Bodywear poster: a woman in white bodywear lies on the floor with one leg raised", ""),
           ("topiary", 980, 1225, "Bodywear poster: a man in black bodywear trims a hedge shaped like the letter a", ""),
           ("pink", 2400, 3000, "Bodywear poster: a woman in pink bodywear leans back on a clear block", ""),
           ("cooler", 2048, 2560, "Bodywear poster: a woman in a white tee and briefs drinks at a water cooler with goldfish in it", "“Whenever. Wherever.”, shot by Todd Oldham"),
           ("gamer", 2048, 2560, "Bodywear poster: a person with very long hair in white bodywear plays a video game in an armchair", ""),
           ("bubble", 1355, 1694, "Bodywear poster: a woman in black bodywear talks on the phone inside a clear bubble", "Art direction for SM and OOH")]

VER = ""
def span(s): return f"<span>{s}</span>"
def svg(r, n, alt="", cls="", lazy=True):
    return f'<img{f" class={chr(34)}{cls}{chr(34)}" if cls else ""} src="{r}{D}guide/{n}.svg?v={VER}" alt="{alt}"{" loading=lazy" if lazy else ""} decoding="async">'
def shot(r, n, w, h, alt, sizes, ver):
    b = f"{r}{D}guide/{n}"
    return f'<img src="{b}-1200.webp?v={ver}" srcset="{b}-700.webp?v={ver} 700w, {b}-1200.webp?v={ver} 1200w, {b}-{w}.webp?v={ver} {w}w" sizes="{sizes}" width="{w}" height="{h}" alt="{alt}" loading="lazy" decoding="async">'

UNITS = (("tiers", 2400, 1290, 58, "Tiered display unit: three white steps on a pipe scaffold base, bodywear packs on twelve red trays"),
         ("tray", 2400, 2400, 34, "Red display tray with a cereal box, a small box and a milk carton"),
         ("case", 2400, 2314, 58, "Two white bodywear coolers stocked with boxes, milk cartons and bags, wooden hangers on the rail"))
def html(r, ver, campaign=""):
    """campaign: figures of the campaign pictures, made by build.art_figs."""
    global VER; VER = ver
    full, half = "(max-width: 900px) 94vw, 92vw", "(max-width: 900px) 94vw, 46vw"
    logos = "".join(f'<div class="aw-cell is-{g}{" is-a" if n.startswith("amark") else " is-b" if n.startswith("bodywear") else ""}">{svg(r, n, a)}</div>' for g, n, a in (
        # white and color take turns like a chessboard: odd tiles white, even tiles red, blue or black
        ("white", "lockup", "alexanderwang bodywear logo, red over blue"), ("red", "amark-white", "The letter a over bodywear, white on red"), ("white", "bodywear", "The word bodywear on its own, red"),
        ("blue", "lockup-white", "alexanderwang bodywear logo, white on blue"), ("white", "amark", "The letter a over bodywear, red over blue"), ("black", "amark-white", "The letter a over bodywear, white on black"),
        ("white", "amark-red", "The letter a over bodywear, all red"), ("red", "lockup-white", "alexanderwang bodywear logo, white on red"), ("white", "amark-blue", "The letter a over bodywear, all blue"),
        ("black", "lockup-white", "alexanderwang bodywear logo, white on black"), ("white", "bodywear-blue", "The word bodywear on its own, blue"), ("blue", "amark-white", "The letter a over bodywear, white on blue"),
        ("white", "lockup-blue", "alexanderwang bodywear logo, all blue"), ("red", "bodywear-white", "The word bodywear on its own, white on red"), ("white", "lockup-red", "alexanderwang bodywear logo, all red")))
    cols = "".join(f'<button type="button" class="aw-c" style="--c:{h}" data-hex="{h}" aria-label="Copy {n}, {h}"><i></i><b>{n}</b><span>{h}</span></button>' for n, h in COLORS)
    weights = "".join(f'<button type="button" data-w="{w}" aria-pressed="{"true" if w == 700 else "false"}" style="font-weight:{w}">{n}</button>' for n, w in (("Light", 300), ("Regular", 400), ("Medium", 500), ("Bold", 700)))
    slog = "".join(svg(r, f"slogan-{i + 1}", t) for i, t in enumerate(aw_art.SLOGANS))
    # the same face upright, as the packs set it: product names stepping down, then the small print at its small sizes
    names = "".join(f"<p>{' '.join(aw_art.SPLIT[g])}</p>" for g in ("boxer briefs", "short sleeve crewnecks", "triangle bralettes", "classic racer tanks", "v-neck bralettes"))
    w = aw_art.WARN; cut = w.index("")
    small = "".join(f"<p>{re.sub(r'(?:HI-FIBER|VAL-U|pre-shrunk)', lambda m: f'<span style=white-space:nowrap>{m[0]}</span>', ' '.join(t))}</p>" for t in (aw_art.B1, aw_art.B2, w[:cut])) + f'<p lang="fr">{" ".join(w[cut + 1:])}</p>'
    forms = "".join(f'<figure>{shot(r, n, 1440, 1800, a, "(max-width: 900px) 78vw, 34vw", ver)}<figcaption><b>{t}</b>{u and span(u)}{s and span(s)}</figcaption></figure>' for n, t, u, s, a in FORMATS)
    picks = "".join(f'<button type="button" data-p="{n.replace(" ", "-")}" data-f="{f}" aria-pressed="{"true" if i == 0 else "false"}">{t}</button>' for i, (n, t, f) in enumerate(PACKS))
    stick = lambda k, l: "".join(f'<button type="button" data-{k}="{n}" aria-pressed="{"true" if i == 0 else "false"}">{svg(r, "st-" + n, "Sticker: " + n)}</button>' for i, n in enumerate(l))
    stickers = "".join(f'<div class="is-{c}">{svg(r, "sticker-" + n, a)}</div>' for n, c, a in (
        ("fresh", "round", "Round blue sticker: packed with 100% Fresh! good taste"), ("fresh-gray", "round", "Round gray sticker: packed with 100% Fresh! good taste"), ("m", "round", "Round size sticker: M inside a red and a blue ring"), ("boxed", "round", "Square sticker: the letter a over bodywear in a red box"),
        ("valu", "wide", "Blue arrow sticker: Val-u packed"), ("valu-red", "wide", "Red arrow sticker: Val-u packed"), ("product", "wide", "Product sticker: micro ribbed classic brief, x-small, black"), ("count", "wide", "Red label sticker: 3, white, size M")))
    tags = "".join(svg(r, n, a) for n, a in (("tag-front", "Hang tag front: bodywear logo, corner flash, micro ribbed"), ("tag-a", "Hang tag: white letter a over bodywear on red"), ("tag-back", "Hang tag back: Bodywear Facts and a barcode")))
    flats = "".join(f'<figure>{svg(r, "flat-" + n, f"Line drawing: {t.lower()} in {c}, a red and a blue stripe")}<figcaption>{t}<span>{c}</span></figcaption></figure>' for n, t, c in FLATS)
    rules = "".join(f"<li><b>{a}</b><span>{b}</span></li>" for a, b in RULES)
    posters = "".join(f'<figure><img src="{r}{D}guide/poster-{n}-{min(w, 1200)}.webp?v={VER}" srcset="' + ", ".join(f"{r}{D}guide/poster-{n}-{x}.webp?v={VER} {x}w" for x in sorted({700, min(w, 1200), w})) + f'" sizes="(max-width: 900px) 76vw, 29vw" width="{w}" height="{h}" alt="{a}" loading="lazy" decoding="async">{c and f"<figcaption>{c}</figcaption>"}</figure>' for n, w, h, a, c in POSTERS)
    units = lambda *names: "".join(f'<img class="is-{n}" src="{r}{D}guide/unit-{n}-1200.webp?v={ver}" srcset="' + ", ".join(f"{r}{D}guide/unit-{n}-{k}.webp?v={ver} {k}w" for k in (700, 1200, 2400)) + f'" sizes="(max-width: 900px) 94vw, {z}vw" width="{w}" height="{h}" alt="{a}" loading="lazy" decoding="async">' for n, w, h, z, a in UNITS if n in names and os.path.exists(os.path.join(HERE, D, f"guide/unit-{n}-2400.webp")))
    return f"""<section class="sec aw" aria-label="Alexander Wang bodywear guidelines"><link rel="stylesheet" href="{r}css/aw-guide.css?v={ver}">
<h2 class="sec-h">Identity and packaging</h2>
<div class="aw-book">
<div class="aw-hero">{svg(r, "lockup", "alexanderwang bodywear", "", False)}</div>
<div class="aw-ch"><h3>Logo</h3><div class="aw-logos">{logos}</div></div>
<div class="aw-ch"><h3>Color</h3><div class="aw-cols">{cols}</div><p class="aw-say" role="status">Select a color to copy it</p></div>
<div class="aw-ch"><h3>Type</h3><div class="aw-type"><div class="aw-w" role="group" aria-label="Weight">{weights}</div>
  <p class="aw-try" contenteditable="plaintext-only" spellcheck="false" role="textbox" aria-label="AW Chinatown Grotesque, type to try it">micro ribbed</p>
  <p><b>AW Chinatown Grotesque</b></p>
  <div class="aw-names">{names}</div>
  <div class="aw-small">{small}</div>
  <div class="aw-slog">{slog}</div>
  <p><b>Helvetica Neue Condensed Black, slanted</b></p></div></div>
<div class="aw-ch"><h3>Packaging</h3>{aw_axo.packs(r, ver)}
  <div class="aw-net">{svg(r, "net", "Milk carton dieline: four sides 3 3/4 inches wide and 7 3/4 inches tall, gable roof, half inch sealed edge")}</div>
  <div class="aw-wide">{shot(r, "cartons", 3000, 2000, "Three milk cartons: classic thongs, classic briefs and classic boxer briefs", full, ver)}</div></div>
{aw_expansion.html(r, ver)}
<div class="aw-ch"><h3>Clothing tags</h3><div class="aw-tags">{tags}</div>
  <div class="aw-labels">{shot(r, "label", 3000, 2000, "Neck label with the bodywear logo and a size M tab, sewn into a white ribbed tank", "(max-width: 900px) 94vw, 60vw", ver)}{shot(r, "care", 1680, 2100, "Care label sewn into a side seam: size, fiber content, wash symbols and care instructions", "(max-width: 900px) 94vw, 33vw", ver)}</div></div>
<div class="aw-ch"><h3>Display units</h3>{aw_axo.cases(r, ver)}<div class="aw-units">{units("case")}</div>{aw_axo.stands(r, ver)}<div class="aw-units">{units("tiers", "tray")}</div></div>
<div class="aw-ch"><h3>Products</h3><div class="aw-row aw-forms" tabindex="0" role="group" aria-label="Packaging formats, scroll sideways">{forms}</div>
  <div class="aw-make"><div class="aw-list" role="group" aria-label="Product">{picks}</div>
  <div class="aw-stage" data-f="carton"><div class="aw-pack">{svg(r, "pack-briefs", "Classic briefs, milk carton", "aw-front", False)}{svg(r, "st-x-small", "", "aw-s1")}{svg(r, "st-white", "", "aw-s2")}</div></div>
  <div class="aw-opts"><p>Size</p><div role="group" aria-label="Size">{stick("s", ("x-small", "small"))}</div><p>Color</p><div role="group" aria-label="Color">{stick("k", ("white", "black"))}</div>
  </div></div></div>
<div class="aw-ch"><h3>Stickers</h3><div class="aw-stickers">{stickers}</div></div>
<div class="aw-ch"><h3>Underwear</h3><div class="aw-two is-even">{shot(r, "underbrief", 2000, 1500, "White ribbed briefs, alexanderwang woven white on white into the waistband under a red and a blue line", half, ver)}{shot(r, "underboxer", 2000, 1500, "Black ribbed boxer briefs with a white alexanderwang waistband under a red and a blue line", half, ver)}</div></div>
<div class="aw-ch"><h3>Illustration</h3>
  <div class="aw-band"><div>{svg(r, "flat-waistband", "Line drawing of the waistband close up: a red stripe over a blue one, alexanderwang woven under them")}<span aria-hidden="true"><b>1</b><b>2</b></span></div>
    <ol><li><b>1</b><i style="background:{COLORS[0][1]}"></i>{COLORS[0][0]}</li><li><b>2</b><i style="background:{COLORS[1][1]}"></i>{COLORS[1][0]}</li></ol></div>
  <div class="aw-flats">{flats}</div></div>
<div class="aw-ch"><h3>Art direction</h3><ol class="aw-rules">{rules}</ol>
  <div class="aw-row aw-posters" tabindex="0" role="group" aria-label="Whenever. Wherever. posters">{posters}</div>
  <div class="aw-row aw-shots" tabindex="0" role="group" aria-label="Campaign pictures">{campaign}</div></div>
</div><script src="{r}js/aw-guide.js?v={ver}" defer></script></section>"""
