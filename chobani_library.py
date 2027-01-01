"""Chobani design library, set straight on the project page (no browser or phone frame).

The markup and styles come from prototypes/chobani/library.html and site.css, so the page and the prototype never drift.
Every rule is scoped under .chl in css/chobani-library.css; js/chobani-library.js runs the controls and the cart.
"""
import os, re

HERE = os.path.dirname(os.path.abspath(__file__))
PROTO = os.path.join(HERE, "prototypes", "chobani")
# classes the script adds, or writes into the cart
LIVE = {"open", "show", "on", "hide", "line", "th", "pr", "qty", "empty"}

def read(n):
    with open(os.path.join(PROTO, n), encoding="utf-8") as f: return f.read()

def markup(r):
    s = read("library.html")
    lib = re.search(r'<div class="lib">.*?(?=</main>)', s, re.S).group(0).strip()
    cart = re.search(r'<div class="scrim"></div>.*?<div class="toast" role="status"></div>', s, re.S).group(0)
    lib = lib.replace("<h1>", "<h2>").replace("</h1>", "</h2>")
    lib = re.sub(r'<a class="chip" href="index\.html">.*?</a>', "", lib)
    lib = re.sub(r'<section class="lsec" id="', '<section class="lsec" id="lib-', lib)
    lib = re.sub(r'(<a class="chip" href="#)', r'\1lib-', lib)
    lib = re.sub(r'href="([\w-]+\.html)"', rf'href="{r}prototypes/chobani/\1" target="_blank" rel="noopener"', lib)
    return lib.replace('src="img/', f'src="{r}prototypes/chobani/img/'), cart

def scope(sel):
    sel = sel.strip()
    if sel in (":root", "body"): return ".chl"
    return ".chl " + sel.replace(".lib-hd h1", ".lib-hd h2")

def rules(css, used):
    out, i = [], 0
    while True:
        j = css.find("{", i)
        if j < 0: return "\n".join(out)
        depth, k = 1, j + 1
        while depth: depth += {"{": 1, "}": -1}.get(css[k], 0); k += 1
        head, body, i = css[i:j].strip(), css[j + 1:k - 1], k
        if head.startswith("@font-face"): out.append(head + "{" + body.replace("url(", "url(../prototypes/chobani/") + "}")
        elif head.startswith("@media"):
            inner = rules(body, used)
            if inner: out.append(head + "{\n" + inner + "\n}")
        elif head.startswith("@"): out.append(css[j - len(head):k].strip())
        else:
            keep = [x for x in head.split(",") if x.strip() != "html" and "embed" not in x
                    and set(re.findall(r"\.([A-Za-z][\w-]*)", x)) <= used]
            if keep: out.append(",".join(map(scope, keep)) + "{" + body.strip() + "}")

OWN = """
/* on the portfolio page: straight on its ground, no frame, no side padding of its own */
.chl{--page:transparent;letter-spacing:normal;overflow:visible}
.chl .lib{padding:0;max-width:none}
.chl .toc{position:static}
.chl .lsec{scroll-margin-top:80px}
.chl .lsec:last-child{padding-bottom:0}
.chl .rc-g .rcard{display:flex;flex-direction:column}.chl .rc-g .lb{flex:1}
.chl .bt-g .btn{white-space:nowrap}
@media (max-width:1000px){.chl .bt-g{overflow-x:auto;scrollbar-width:none}}
@media (max-width:768px){.chl .bt-g>span:first-child{display:none}}
.chl .drawer{z-index:70}.chl .scrim{z-index:69}.chl .toast{z-index:71}
"""

def html(r, ver):
    lib, cart = markup(r)
    used = LIVE | {c for m in re.findall(r'class="([^"]*)"', lib + cart) for c in m.split()}
    css = re.sub(r"/\*.*?\*/", "", read("site.css"), flags=re.S)
    with open(os.path.join(HERE, "css", "chobani-library.css"), "w", encoding="utf-8") as f:
        f.write("/* Written by chobani_library.py from prototypes/chobani/site.css: edit there. */\n" + rules(css, used) + "\n" + OWN)
    return (f'<link rel="stylesheet" href="{r}css/chobani-library.css?v={ver}">\n'
            f'<section class="sec chl" aria-label="Chobani design library">\n{lib}\n</section>\n'
            f'<div class="chl chl-cart" data-base="{r}prototypes/chobani/">{cart}</div>\n'
            f'<script src="{r}js/chobani-library.js?v={ver}" defer></script>')
