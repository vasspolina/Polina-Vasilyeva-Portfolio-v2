"""clinique iD brand guidelines, live on the Clinique project page (the framed version is prototypes/clinique/guidelines.html).

Pictures come from prototypes/clinique/gl. The choices, colours and layout tester are filled in by js/clinique-guide.js.

    import clinique_guide; clinique_guide.html("../", VER, carousel)
"""
BODY = """<svg width="0" height="0" style="position:absolute" aria-hidden="true">
 <symbol id="cg-c" viewBox="0 0 164 375"><path d="M50 0h64c33 0 50 18 50 52v128H90V30a8.500 8.500 0 0 0-17 0v314a8.500 8.500 0 0 0 17 0V196h74v127c0 34-17 52-50 52H50c-33 0-50-18-50-52V52C0 18 17 0 50 0z"/></symbol>
 <symbol id="cg-lockup" viewBox="0 0 478 536"><svg x="157" y="0" width="164" height="375" viewBox="0 0 164 375"><path d="M50 0h64c33 0 50 18 50 52v128H90V30a8.500 8.500 0 0 0-17 0v314a8.500 8.500 0 0 0 17 0V196h74v127c0 34-17 52-50 52H50c-33 0-50-18-50-52V52C0 18 17 0 50 0z"/></svg><path d="M11 396h456v4H11zM11 517h456v4H11z"/><path fill-rule="evenodd" transform="translate(0 404)" d="M72.49 25.53C66.84 21.54 59.19 19.55 51.22 19.55C34.93 19.55 23.63 33.84 23.63 53.12C23.63 73.06 34.93 88.68 51.88 88.68C59.86 88.68 67.50 85.36 74.81 79.04C74.81 85.03 73.82 87.68 69.83 89.35C63.18 92.34 55.87 94.00 48.22 94.00C25.96 94.00 11.00 76.38 11.00 53.78C11.00 30.85 24.96 14.56 44.90 14.56C54.54 14.56 60.85 16.89 71.82 17.22C72.82 19.88 72.82 22.87 72.49 25.53ZM83.45 16.89C88.11 16.23 93.76 16.23 98.08 16.23C98.41 41.15 98.08 62.76 96.75 84.03C99.41 86.02 104.06 85.69 109.05 86.35C117.02 87.35 123.67 85.36 129.65 80.04C129.65 85.03 128.32 88.35 125.00 91.34L84.78 91.01C86.11 66.08 86.11 41.15 83.45 16.89ZM135.30 16.56L149.93 16.89C147.93 41.15 147.93 67.74 149.26 91.34C145.27 92.00 140.95 92.00 136.97 91.34C137.30 67.74 137.30 41.15 135.30 16.56ZM161.89 16.56C166.21 16.23 170.87 16.23 175.52 16.56L214.41 66.08C215.40 68.07 216.40 67.74 216.73 65.42C218.06 52.79 219.06 39.49 219.06 26.20C219.06 21.88 217.40 19.88 214.74 16.56C217.73 16.23 220.72 16.23 223.71 16.56C224.38 18.55 224.38 20.55 224.38 22.87L224.38 87.68C224.38 91.01 223.71 92.00 221.05 92.00C218.73 92.00 217.06 90.01 215.40 87.68C202.11 68.41 188.81 50.46 174.85 35.84C173.52 34.51 172.53 35.50 172.20 37.83C170.87 52.79 170.20 66.08 170.20 77.71C170.20 83.70 171.20 87.68 174.19 91.01C171.20 92.00 167.87 92.00 164.88 91.67C164.88 66.08 165.55 41.15 161.89 16.56ZM238.00 16.56L252.63 16.89C250.63 41.15 250.63 67.74 251.96 91.34C247.97 92.00 243.65 92.00 239.66 91.34C240.00 67.74 240.00 41.15 238.00 16.56ZM299.82 13.90C323.09 13.90 339.04 30.19 339.04 50.79C339.04 68.41 329.40 84.36 309.79 91.34C311.79 93.00 315.11 92.34 317.77 93.00C323.42 94.66 327.41 102.31 335.38 103.64L336.05 106.30C332.39 107.96 328.74 107.29 325.08 105.63C314.45 99.32 301.82 95.66 290.18 92.00C271.90 86.35 260.60 72.06 260.60 53.78C260.60 31.18 276.56 13.90 299.82 13.90ZM299.49 19.55C283.87 19.55 273.90 33.18 273.90 54.12C273.90 74.72 284.53 88.02 301.15 88.02C317.10 88.02 326.41 74.06 326.41 54.45C326.41 34.17 315.78 19.55 299.49 19.55ZM345.36 15.89L360.31 15.89C359.65 34.51 359.31 49.46 359.31 64.42C359.31 79.71 366.63 88.02 379.26 88.02C392.55 88.02 400.20 78.71 400.20 63.75C400.20 49.46 400.20 37.17 399.53 30.52C399.20 24.54 397.87 19.88 395.54 16.23C399.20 15.23 402.85 15.23 406.18 15.89C405.51 34.51 406.18 47.80 407.17 63.75C407.17 82.70 395.54 94.66 376.60 94.66C358.32 94.66 347.35 83.36 347.35 66.08C348.35 47.80 348.68 34.51 345.36 15.89ZM417.48 15.89C433.10 15.23 448.06 15.89 464.67 15.23L464.34 22.54C460.69 21.21 459.02 19.22 454.70 19.55C449.05 20.21 444.73 20.88 438.75 20.88C433.43 21.21 431.44 23.87 431.44 28.52L431.77 47.47C441.41 48.13 451.38 47.80 462.68 48.13C463.68 50.13 463.68 51.79 462.68 53.78C451.38 53.45 440.74 52.79 431.44 55.11L431.10 83.36C434.10 85.69 440.74 85.03 446.39 86.02C454.70 87.02 460.69 85.69 466.34 80.37C467.00 85.69 465.34 90.34 458.69 91.01C446.39 91.01 432.10 90.01 418.81 90.68C420.14 64.42 419.80 39.49 417.48 15.89Z"/></symbol>
</svg>

<div class="cg-cover">
 <div class="cg-cover-pic"><img loading="lazy" decoding="async" src="{G}range.webp" width="1892" height="748" alt="Five clinique iD bottles, each with a different coloured cartridge">
 <p><b>Revolutionary skin care made for you.</b> With new <b>clinique iD™</b>, you have the power to hydrate and treat skin your way. Start with a hydration base, insert one of five cartridges with concentrated actives and you're done.</p></div>
 <p class="cg-title">New. clinique iD</p>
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

<div class="cg-ch"><h3>typography</h3><div class="cg-type"> <p>dramatically different<br>hydrating <b>jelly</b></p>
 <p>dramatically different<br>oil-free <b>gel</b></p>
 <p>dramatically different<br>moisturizing <b>lotion+</b></p>
 <dl><div><dt>Helvetica Neue Light</dt><dd>Aa</dd></div><div><dt><b>Helvetica Neue Bold</b></dt><dd><b>Aa</b></dd></div></dl>
</div></div>

<div class="cg-ch"><h3>layout</h3><div class="cg-layout"> <div class="cg-ctl"><div class="cg-opts" data-set="care"></div><div class="cg-ratios" role="group" aria-label="Format"><button type="button" data-r="16/9" aria-pressed="true">16:9</button><button type="button" data-r="1/1">1:1</button><button type="button" data-r="9/16">9:16</button></div></div>
 <div class="cg-bench"><div class="cg-ad"><div class="cg-ad-tex"><div class="cg-ad-copy"><b></b><span></span></div></div><div class="cg-ad-pack"><div class="cg-bottle"></div></div></div></div>
</div></div>

<div class="cg-ch"><h3>photography</h3><div class="cg-photo"> <img loading="lazy" decoding="async" src="{G}face-irritation.webp" width="946" height="762" alt="A woman holding a clinique iD bottle with a green cartridge towards the camera">
 <img loading="lazy" decoding="async" src="{G}face-lines.webp" width="946" height="762" alt="A smiling woman holding a clinique iD bottle with a purple cartridge">
 <img loading="lazy" decoding="async" src="{G}face-fatigue.webp" width="946" height="762" alt="A woman holding a clear clinique iD bottle with an orange cartridge next to her face">
</div></div>"""

def html(r, ver, campaign):
    """campaign: the carousel of campaign pictures, made by build.show_html."""
    g = r + "prototypes/clinique/gl/"
    return (f'<section class="sec cg" aria-label="clinique iD brand guidelines"><link rel="stylesheet" href="{r}css/clinique-guide.css?v={ver}">'
            f'<h2 class="sec-h">Brand guidelines</h2><div class="cg-book" data-gl="{g}">\n' + BODY.replace("{G}", g)
            + f'\n<div class="cg-ch"><h3>campaign</h3><div class="cg-campaign">{campaign}</div></div>'
            + f'\n<div class="cg-vh cg-say" aria-live="polite"></div></div><script src="{r}js/clinique-guide.js?v={ver}" defer></script></section>')
