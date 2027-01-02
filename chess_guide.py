"""chess.irl: posters, animation and live brand guidelines on the project page.

The artwork is the delivered №4 pack. chess_shapes.json holds the title and the number as outlines taken from the final
square poster, and that poster's own lines of text; the pieces are the ones drawn for the series. The title's typeface is
a trial cut, so its font file is never shipped: only the outlines are. Instrument Serif is open (fonts/InstrumentSerif-OFL.txt).
Interaction: js/chess-guide.js. Everything stands complete without it.

    import chess_guide; chess_guide.PART["chposters"]("../", VER)
"""
import html as _h, json, os, re
import specimen
HERE = os.path.dirname(os.path.abspath(__file__))
A = json.load(open(os.path.join(HERE, "chess_shapes.json")))
BASE = "L300 330 L300 400 L-300 400 L-300 330 L-214 286 L-252 270 L-252 228 "
LOW = "L175 -170 L205 -150 L205 -108 L120 -94 L110 -78 Q128 100 200 208 L252 228 L252 270 L214 286 " + BASE + "L-200 208 Q-128 100 -110 -78 L-120 -94 L-205 -108 L-205 -150 L-175 -170 Z"
def dot(x, y, r): return f"M{x-r} {y}a{r} {r} 0 1 0 {2*r} 0a{r} {r} 0 1 0 {-2*r} 0Z"
# about 600 wide and 850 tall, base at y 400, drawn about their own centre
PIECES = {
    "queen": "M-240 -380 L-150 -240 L-120 -400 L-45 -250 L0 -425 L45 -250 L120 -400 L150 -240 L240 -380 " + LOW + dot(-240, -388, 30) + dot(-120, -410, 30) + dot(0, -440, 32) + dot(120, -410, 30) + dot(240, -388, 30),
    "king": "M-230 -300 Q0 -360 230 -300 " + LOW + "M-38 -520 H38 V-455 H105 V-385 H38 V-320 H-38 V-385 H-105 V-455 H-38 Z",
    "rook": "M-235 -420 H-140 V-345 H-50 V-420 H50 V-345 H140 V-420 H235 V-250 L165 -200 Q150 0 175 200 L252 228 L252 270 L214 286 " + BASE + "L-175 200 Q-150 0 -165 -200 L-235 -250 Z",
    "bishop": dot(0, -445, 34) + "M0 -410 C150 -335 185 -190 95 -120 L180 -105 L180 -70 L115 -60 Q128 100 200 208 L252 228 L252 270 L214 286 " + BASE + "L-200 208 Q-128 100 -115 -60 L-180 -70 L-180 -105 L-95 -120 C-185 -190 -150 -335 0 -410 Z",
    "knight": "M85 -470 L120 -350 Q250 -250 245 -40 Q240 110 205 210 L252 228 L252 270 L214 286 " + BASE + "L-195 210 Q-170 80 -60 -20 Q-20 -60 -40 -90 Q-110 -60 -180 -40 Q-260 -30 -285 -90 Q-300 -140 -250 -190 L-110 -330 Q-60 -380 0 -385 L40 -470 L60 -395 Z",
    "pawn": dot(0, -230, 130) + "M-170 -110 H170 V-70 L105 -55 Q115 110 200 208 L252 228 L252 270 L214 286 " + BASE + "L-200 208 Q-115 110 -105 -55 L-170 -70 Z",
}
# versions drawn live: paper, squares, letters on the squares, letters on the paper, piece edge, piece core, haze
VIOLET = ("#0b0a14", "#2e2380", "#dcd6ff", "#6a57f0", "#6a57f0", "#dcd6ff", "#2e2380")
BW = ("#ffffff", "#000000", "#ffffff", "#000000", "#8c8c8c", "#ffffff", "#ffffff")
GRAY = ("#f9f8f6", "#cfcfbc", "#ffffff", "#cfcfbc", "#b5b5a3", "#ffffff", "#ffffff")
BLUE = ("#f9f8f6", "#a8b0da", "#ffffff", "#a8b0da", "#b9bbc6", "#ffffff", "#ffffff")
NIGHT = ("none", "rgb(7 9 12 / .6)", "#9fb1f2", "rgb(7 9 12 / .6)", "#a3b4f4", "#f1f2ff", "#ffffff")
KEYS = ("paper", "sq", "on", "off", "edge", "core", "haze")

def board(x0, y0, cols, rows, s=125):
    """The dark squares as one path; the poster's own board has its first dark square at 125, 0."""
    return "".join(f"M{x0+c*s} {y0+r*s}h{s}v{s}h{-s}z" for r in range(rows) for c in range(cols) if (round((x0 + c*s)/s) + round((y0 + r*s)/s)) % 2)
def letters(cls, no=""):
    """Title and number; no moves the number, which the tall sheet sets a little to the right."""
    p = lambda L: "".join(f'<path d="{d}"/>' for d in L)
    return f'<g class="{cls}">{p(A["title"])}' + (f'<g transform="{no}">{p(A["no"])}</g>' if no else p(A["no"])) + "</g>"
def blur(i): return (f'<filter id="{i}-h" x="-50%" y="-50%" width="200%" height="200%" color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="40"/></filter>'
                     f'<filter id="{i}-f" x="-50%" y="-50%" width="200%" height="200%" color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="24"/></filter>'
                     f'<radialGradient id="{i}-r" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="560" gradientTransform="translate(0 70) scale(.78 1)"><stop offset=".12" class="st-core"/><stop offset=".78" class="st-edge"/></radialGradient>')
def piece(i, k): return f'<path class="hz" filter="url(#{i}-h)" transform="scale(1.09 1.05)" d="{PIECES[k]}"/><path filter="url(#{i}-f)" fill="url(#{i}-r)" d="{PIECES[k]}"/>'

def styles(r, ver):
    return (f'<link rel="stylesheet" href="{r}css/chess-guide.css?v={ver}">'
            f'<style>@font-face {{ font-family: "CH Serif"; src: url("{r}fonts/InstrumentSerif-Regular.woff2") format("woff2"); font-display: swap; }}'
            f'@font-face {{ font-family: "CH Serif"; font-style: italic; src: url("{r}fonts/InstrumentSerif-Italic.woff2") format("woff2"); font-display: swap; }}'
            f'@font-face {{ font-family: "CH Italic"; src: url("{r}fonts/InstrumentSerif-Italic.woff2") format("woff2"); font-display: swap; }}</style>')

# the posters on the page, in the order they turn into one another: name, colors, piece, page ground, page ink, letters of the information (on, off)
SHOW = (("pale blue, with a queen", BLUE, "queen", "#a8b0da", "#34437a", ()),
        ("night blue, with a glowing queen", NIGHT, "queen", "#34437a", "#f1f2ff", ("#c2ccf8", "rgb(7 9 12 / .9)")),
        ("pale blue, with a knight", BLUE, "knight", "#a8b0da", "#34437a", ()),
        ("beige, with a queen", GRAY, "queen", "#cfcfbc", "#3c3c30", ()))
# drawn and set aside, not on the page (Polina, 2027-01-02): add a line to SHOW to bring one back
ASIDE = (("black and white, with a queen", BW, "queen", "#ffffff", "#000000", ()),
         ("violet and black, with a rook", VIOLET, "rook", "#0b0a14", "#dcd6ff", ()))

def posters(r, ver):
    """One 900 x 1200 poster, drawn from the delivered outlines and lines of text, that turns into the next one: the board slides a square,
    the colors change and the pieces melt together (js/chess-guide.js). Each piece is a layer of its own, so its blur is drawn only once."""
    u, clip = 112.5, "cw-c"
    # a board longer than the sheet by two squares on every side
    bp = "".join(f"M{c*u:g} {r_*u-75:g}h{u}v{u}h-{u}z" for r_ in range(-2, 14) for c in range(-2, 10) if (r_ + c) % 2)
    # the clip stays on the board's own grid, so the letters are scaled inside it
    two = lambda t, f: f'<g transform="{t}">{f("off")}</g><g clip-path="url(#{clip})"><g transform="{t}">{f("on")}</g></g>'
    info = {"off": [], "on": []}
    for t in re.findall(r"<text.*?</text>", A["info"]): info["on" if 'class="on"' in t else "off"].append(t)
    box = 'viewBox="0 0 900 1200" aria-hidden="true"'
    looks = []
    for name, c, k, tone, ink, inf in SHOW:
        v = dict(zip(KEYS, c)); night = v["paper"] == "none"
        ion, ioff = inf or (v["on"], v["off"])
        looks.append({"name": name, "tone": tone, "ink": ink, "css": {"--paper": "rgb(249 248 246 / 0)" if night else v["paper"], "--sq": v["sq"], "--on": v["on"], "--off": v["off"], "--ion": ion, "--ioff": ioff, "--night": int(night)}})
    pcs = "".join(f'<svg class="ch-pc{"" if n else " is-on"}" {box} style="--edge:{c[4]};--core:{c[5]};--haze:{c[6]}"><defs>{blur(f"cw{n}")}</defs><g transform="translate(250.5 729) scale(.59)">{piece(f"cw{n}", k)}</g></svg>'
                  for n, (_, c, k, *_r) in enumerate(SHOW))
    first = looks[0]
    return (f'{styles(r, ver)}<section class="sec ch-posters" data-tone="{first["tone"]}" data-ink="{first["ink"]}" aria-label="Posters">'
            f'<button type="button" class="ch-live" data-u="{u}" data-looks="{_h.escape(json.dumps(looks))}" style="{";".join(f"{a}:{b}" for a, b in first["css"].items())}" aria-label="Poster for chess.irl №4, {first["name"]}. Next poster">'
            f'<img class="ch-night" src="{r}assets/chess-irl/night-ground.svg" alt="" width="900" height="1200" decoding="async">'
            f'<svg {box}><defs><clipPath id="{clip}"><path class="ch-sh" d="{bp}"/></clipPath><radialGradient id="cw-g"><stop offset="0" stop-color="#e8e4d8" stop-opacity=".34"/><stop offset=".5" stop-color="#e8e4d8" stop-opacity=".17"/><stop offset="1" stop-color="#e8e4d8" stop-opacity="0"/></radialGradient></defs>'
            f'<rect class="pp" width="900" height="1200"/><path class="sq ch-sh" d="{bp}"/><circle class="ch-night" cx="720" cy="850" r="400" fill="url(#cw-g)"/>'
            f'{two("translate(33.8 2) scale(.841)", lambda c: letters(c, "translate(11 0)"))}<g class="ch-info">{two("translate(0 292.6) scale(.9)", lambda c: "".join(info[c]))}</g></svg>{pcs}</button></section>')

def motion(r, ver):
    alts = ("blue and white", "white light on black", "pale blue on black")
    v = "".join(f'<video src="{r}assets/chess-irl/motion-{i}.mp4" poster="{r}assets/chess-irl/motion-{i}.webp" width="1080" height="1920" muted loop playsinline preload="none" '
                f'aria-label="Animated poster, {a}: hands playing chess seen from above"></video>' for i, a in enumerate(alts, 1))
    return f'<section class="sec ch-bleed ch-motion" data-tone="#000000" data-ink="#ffffff" aria-label="Animation"><div class="ch-films">{v}</div><p class="ch-by">Animation by Anya Tran</p></section>'

FACES = {"serif": ("Instrument Serif Regular", "'CH Serif'", "fonts/InstrumentSerif-Regular.woff2", 400),
         "italic": ("Instrument Serif Italic", "'CH Italic'", "fonts/InstrumentSerif-Italic.woff2", 400)}
TYPE = [{"kind": "fit", "face": "italic", "text": "A night of chess and deep listening"},
        [{"kind": "stack", "face": "serif", "text": ["Anya Tran", "Daren Ho"]}, {"kind": "stack", "face": "serif", "text": ["Iggy Nuclear", "Sofiya V"]}],
        {"kind": "fit", "face": "serif", "text": "Greenpoint, Brooklyn"}]

# each piece on a board of its own, in the colors of the posters: light squares, dark squares, piece edge, piece core, lit squares
SOLO = (("queen", "#34437a", "#171f38", "#a3b4f4", "#f1f2ff", "#7f95f0"), ("rook", "#f9f8f6", "#a8b0da", "#a9abb8", "#ffffff", "#6878c8"), ("bishop", "#f9f8f6", "#cfcfbc", "#aaaa96", "#ffffff", "#96967c"),
        ("pawn", "#a8b0da", "#6c78c6", "#dfe3fa", "#ffffff", "#34437a"), ("king", "#34437a", "#171f38", "#a3b4f4", "#f1f2ff", "#7f95f0"), ("knight", "#f9f8f6", "#a8b0da", "#a9abb8", "#ffffff", "#6878c8"))
def solos():
    """Six boards of five squares by five that join into one; js/chess-guide.js lights the squares a piece can reach and moves it."""
    return '<div class="ch-bleed ch-solos" data-tone="#34437a" data-ink="#f1f2ff">' + "".join(
        f'<button type="button" class="ch-solo" data-p="{k}" aria-label="Move the {k}" style="--l:{l};--d:{d};--edge-c:{e};--core:{c};--go:{g}"><svg viewBox="-420 -620 840 1160" aria-hidden="true"><defs>{blur("cs-" + k)}</defs>{piece("cs-" + k, k)}</svg></button>'
        for k, l, d, e, c, g in SOLO) + "</div>"

def guide(r, ver):
    # logo: twelve columns, the board longer than the window by a square on every side so it can move one square any way
    bd = board(-500, -500, 16, 11)
    logo = (f'<svg class="ch-logo" viewBox="-250 -187.5 1500 750" preserveAspectRatio="xMidYMid slice" role="img" aria-label="chess.irl №4, the letters white on blue squares and blue on white squares">'
            f'<defs><clipPath id="ch-lc"><path class="ch-step" d="{bd}"/></clipPath></defs><rect x="-700" y="-700" width="2400" height="2000" fill="#f9f8f6"/><path class="ch-step" fill="#a8b0da" d="{bd}"/>'
            f'{letters("is-blue")}<g clip-path="url(#ch-lc)">{letters("is-white")}</g></svg>')
    pcs = "".join(f'<svg viewBox="-420 -620 840 1160" data-p="{k}" aria-hidden="true"><defs>{blur("cp-" + k)}</defs>{piece("cp-" + k, k)}</svg>' for k in PIECES)
    title = (f'<div class="ch-tb"><p class="ts-l"><span>Panell Compressed Bold</span><span></span></p>'
             f'<svg class="ch-word" viewBox="58 13 879 183" role="img" aria-label="CHESS.IRL">{"".join(f"<path d={chr(34)}{d}{chr(34)}/>" for d in A["title"])}</svg></div>')
    return f"""<section class="sec ch-book" aria-label="Brand guidelines">{specimen.links(r, ver)}
<div class="ch-bleed ch-logo-w" data-tone="#a8b0da" data-ink="#34437a">{logo}</div>
<div class="ch-bleed ch-moves" data-tone="#34437a" data-ink="#f1f2ff">
  <div class="ch-board" style="--edge-c:#a3b4f4;--core:#f1f2ff"><div class="ch-sqs"></div>{pcs}</div><p class="vh" role="status"></p></div>
{solos()}
<div class="ch-bleed ch-type" data-tone="#ffffff" data-ink="#34437a"><div class="ts">{title}</div>{specimen.html(FACES, TYPE)}</div>
<script src="{r}js/chess-guide.js?v={ver}" defer></script></section>"""

PART = {"chposters": posters, "chmotion": motion, "chguide": guide}

def tile():
    """Front page and Work page: the title on the board, which moves one square."""
    bd = board(-250, -375, 12, 9)
    return (f'<svg viewBox="0 -187.5 1000 750" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><defs><clipPath id="lg-chc"><path class="lg-sq" d="{bd}"/></clipPath></defs>'
            f'<path class="lg-sq" fill="#a8b0da" d="{bd}"/><g fill="#a8b0da">{letters("")}</g><g clip-path="url(#lg-chc)" fill="#fff">{letters("")}</g></svg>')
