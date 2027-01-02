"""clinique iD brand guidelines, live on the Clinique project page (the framed version is prototypes/clinique/guidelines.html).

Pictures come from prototypes/clinique/gl. The choices, colours and layout tester are filled in by js/clinique-guide.js.

    import clinique_guide; clinique_guide.html("../", VER)
"""
import re
BODY = """<svg width="0" height="0" style="position:absolute" aria-hidden="true">
 <symbol id="cg-c" viewBox="0 0 164 375"><path pathLength="1" d="M50 0h64c27.6 0 50 23.300 50 52v128H90V30a8.500 8.500 0 0 0-17 0v314a8.500 8.500 0 0 0 17 0V196h74v127c0 28.700-22.400 52-50 52H50c-27.600 0-50-23.300-50-52V52C0 23.300 22.400 0 50 0z"/></symbol>
 <symbol id="cg-lockup" viewBox="0 0 478 536"><svg x="157" y="0" width="164" height="375" viewBox="0 0 164 375"><path d="M50 0h64c27.6 0 50 23.300 50 52v128H90V30a8.500 8.500 0 0 0-17 0v314a8.500 8.500 0 0 0 17 0V196h74v127c0 28.700-22.400 52-50 52H50c-27.600 0-50-23.300-50-52V52C0 23.300 22.400 0 50 0z"/></svg><path d="M10.5 397.2h457v3.7h-457zM10.5 518.8h457v3.7h-457z"/><path fill-rule="evenodd" d="M71.02 421.55C61.58 420.37 53.9 419.36 44.29 419.36C21.59 419.36 9.37 432.35 9.37 456.99C9.37 483.14 24.04 496.64 50.06 496.64C57.74 496.64 64.38 495.63 67.7 493.77C71.54 491.75 73.63 484.49 73.63 483.82C73.63 482.64 73.46 482.3 73.11 482.3C72.06 482.3 63.68 491.07 50.58 491.07C33.29 491.07 22.99 478.59 22.99 457.16C22.99 436.23 32.77 425.1 50.93 425.1C66.3 425.1 69.62 431 71.36 431C71.89 431 72.06 430.83 72.06 430.5C72.06 429.48 71.19 425.1 71.01 422.4V421.55H71.02H71.02ZM81.68 419.87C83.26 432.86 84.13 442.64 84.13 466.44C84.13 475.38 83.78 482.81 83.08 495.46V496.13C91.12 495.63 95.48 495.29 100.9 495.29C109.45 495.29 109.98 495.97 116.61 495.97C121.85 495.97 124.47 494.62 125 494.11C125.35 493.94 128.32 489.05 128.32 485.67C128.32 484.49 127.79 484.32 127.44 484.32C126.22 484.32 124.12 490.23 116.79 490.23C110.68 490.23 107.01 488.54 97.75 488.54H96.71C96.71 455.13 96.71 437.92 97.58 420.54V419.87H81.68H81.68ZM134.17 419.86C135.74 439.78 136.09 446.53 136.09 462.22C136.09 475.55 135.91 479.26 135.04 495.46V496.14H148.66C147.96 481.62 147.79 472.17 147.79 455.81C147.79 450.91 147.79 450.91 148.83 420.54V419.87H134.17V419.86ZM160.3 419.87C163.27 432.52 163.62 435.05 163.62 458.68C163.62 473.19 163.27 485.67 162.92 495.12V496.13H174.45C170.08 490.74 169.91 490.06 169.91 484.15L171.3 436.06L216.89 496.13H223.7L222.83 419.87H212.52C216.54 424.76 216.71 425.1 216.89 431.68L214.62 472.85L174.45 419.87H160.3L160.3 419.87ZM237.17 419.86C238.74 438.43 239.09 446.86 239.09 461.71C239.09 475.04 238.74 487.19 238.04 495.46V496.14H251.66C251.14 481.29 250.79 470.99 250.79 456.14C250.79 451.59 250.79 451.42 251.83 420.54V419.87H237.17V419.86ZM309.39 494.61C329.48 486.68 336.64 476.39 336.64 456.14C336.64 431.34 325.98 419.19 298.39 419.19C274.99 419.19 261.36 432.01 261.36 455.13C261.36 475.88 269.05 489.05 284.42 494.11C290.01 495.96 296.47 494.11 308.17 500.69C325.98 510.64 325.98 510.81 330.52 510.81C333.14 510.81 334.54 509.8 334.54 508.45C334.54 505.92 329.48 508.45 323.19 501.03C320.92 498.33 317.07 496.3 310.44 494.78L309.39 494.61ZM298.93 424.41C315.7 424.41 324.61 436.22 324.61 457.32C324.61 478.75 316.75 490.73 299.11 490.73C283.22 490.73 273.09 479.25 273.09 457.48C273.09 436.39 283.04 424.41 298.93 424.41H298.93ZM345.46 419.02C347.56 443.99 347.56 443.99 347.56 451.93C347.56 458.68 347.21 463.57 347.21 468.46C347.21 488.71 354.37 496.98 376.2 496.98C401 496.98 405.54 488.71 405.54 466.44V419.02H394.71C396.98 423.41 398.38 426.11 398.38 430.66L397.68 457.32C397.68 488.88 392.44 491.41 377.95 491.41C359.43 491.41 359.26 480.61 359.26 456.99C359.26 449.9 359.96 430.66 361.18 419.7V419.02H345.46H345.46ZM417.22 419.2C419.32 437.26 419.67 441.98 419.67 458.35C419.67 467.46 419.67 467.46 417.4 494.12V494.8C427.18 493.95 433.12 493.62 438.01 493.62C446.74 493.62 451.98 494.8 456.69 494.8C463.16 494.8 465.78 493.11 465.78 484.17V483.49C462.63 487.04 459.31 489.23 453.9 489.23C447.61 489.23 439.23 488.05 431.72 486.53L430.85 486.36L431.89 458.18H462.81C462.46 456.49 462.46 456.16 462.46 455.14C462.46 454.3 462.46 453.79 462.63 452.61L462.81 451.94H431.89V426.8C442.55 426.12 455.12 424.94 458.61 424.94C460.71 424.94 460.88 425.11 465.08 428.48L465.42 428.82L464.2 419.2H417.22V419.2H417.22Z"/></symbol>
</svg>

<div class="cg-cover">
 <div class="cg-cover-pic"><img loading="lazy" decoding="async" src="{G}range.webp" width="1892" height="748" alt="Five clinique iD bottles, each with a different coloured cartridge">
 <p><b>Revolutionary skin care made for you.</b> With new <b>clinique iD™</b>, you have the power to hydrate and treat skin your way. Start with a hydration base, insert one of five cartridges with concentrated actives and you're done.</p></div>
 <p class="cg-title"><span>New. clinique iD</span></p>
</div>

<div class="cg-ch"><h3>logo</h3><div class="cg-split cg-logo"> <div class="cg-half"><svg class="cg-c" role="img" aria-label="Clinique C icon"><use href="#cg-c"/></svg></div>
 <div class="cg-half cg-ink"><svg class="cg-lock" role="img" aria-label="Clinique logo"><use href="#cg-lockup"/></svg></div>
</div></div>

<div class="cg-ch"><h3>hydrate + treat</h3><div class="cg-split cg-blend">
 <div class="cg-half cg-pick">
  <h4>create your<br>custom-blend<br>hydrator</h4>
  <div role="group" aria-labelledby="cg-h1"><h5 id="cg-h1">hydrate</h5><div class="cg-opts" data-set="base"></div></div>
  <div role="group" aria-labelledby="cg-h2"><h5 id="cg-h2">treat</h5><div class="cg-opts" data-set="care"></div></div>
 </div>
 <div class="cg-half cg-stage"><div class="cg-bottle" data-live></div></div>
</div></div>

<div class="cg-ch"><h3>colour</h3><div class="cg-colour"></div></div>

<div class="cg-ch"><h3>typography</h3><div class="cg-type"> <p><span class="cg-ln">dramatically different</span><span class="cg-ln">hydrating <b>jelly</b></span></p>
 <p><span class="cg-ln">dramatically different</span><span class="cg-ln">oil-free <b>gel</b></span></p>
 <p><span class="cg-ln">dramatically different</span><span class="cg-ln">moisturizing <b>lotion+</b></span></p>
 <dl><div><dt>Helvetica Neue Light</dt><dd>Aa</dd></div><div><dt><b>Helvetica Neue Bold</b></dt><dd><b>Aa</b></dd></div></dl>
</div></div>

<div class="cg-ch"><h3>layout</h3><div class="cg-layout"> <div class="cg-ctl"><div class="cg-opts" data-set="care"></div><div class="cg-ratios" role="group" aria-label="Format"><button type="button" data-r="16/9" aria-pressed="true">16:9</button><button type="button" data-r="1/1">1:1</button><button type="button" data-r="9/16">9:16</button></div></div>
 <div class="cg-bench"><div class="cg-ad"><div class="cg-ad-tex"><div class="cg-ad-copy"><b></b><span></span></div></div><div class="cg-ad-pack"><div class="cg-bottle"></div></div><button type="button" class="cg-next" aria-label="Next skin concern"></button></div></div>
</div></div>

<div class="cg-ch cg-shots"><h3>art direction</h3>
<div class="cg-split">{pour:irritation}{liquid:irritation:irritation}</div>
<div class="cg-split">{tube:lines}{tube:fatigue}</div>
<div class="cg-split">{liquid:pores:pores &amp;<br>uneven<br>texture}{pour:pores}</div>
</div>"""

# art direction: the campaign's own liquids, cartridges and open bottle, put together live so each stays sharp and centred
COLOUR = {"irritation": "green", "pores": "blue", "lines": "purple", "fatigue": "orange"}
def pic(n, c="", alt=""):
    w, h = {"cart": (320, 1056), "open": (800, 1410)}.get(n.split("-")[0], (1306, 1046) if n == "tex-pores" else (1428, 1143))
    return f'<img class="{c}" loading="lazy" decoding="async" src="{{G}}{n}.webp" width="{w}" height="{h}" alt="{alt}">'
def shot(m):
    kind, k, *word = m[1].split(":")
    if kind == "pour":
        return (f'<div class="cg-half cg-pour"><div role="img" aria-label="A {COLOUR[k]} cartridge going down into an open clinique iD bottle">'
                f'{pic("cart-" + k, "cg-cart")}{pic("open-jelly", "cg-glass")}</div></div>')
    if kind == "tube":
        return f'<div class="cg-half cg-liquid">{pic("tex-" + k)}{pic("cart-" + k, "cg-tube", f"The {COLOUR[k]} cartridge on its own liquid")}</div>'
    return f'<div class="cg-half cg-liquid">{pic("tex-" + k)}<p>' + "".join(f'<span class="cg-ln">{w}</span>' for w in word[0].split("<br>")) + '</p></div>'

def html(r, ver):
    g = r + "prototypes/clinique/gl/"
    return (f'<section class="sec cg" aria-label="clinique iD brand guidelines"><link rel="stylesheet" href="{r}css/clinique-guide.css?v={ver}">'
            f'<h2 class="sec-h">Brand guidelines</h2><div class="cg-book" data-gl="{g}">\n' + re.sub(r"\{((?:pour|tube|liquid):[^}]*)\}", shot, BODY).replace("{G}", g)
            + f'\n<div class="cg-vh cg-say" aria-live="polite"></div></div><script src="{r}js/clinique-guide.js?v={ver}" defer></script></section>')
