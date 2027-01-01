"""The AppleCare One prototypes, each directly on its own phone.

They are made in the product portfolio. To copy them over again after a change there:

    python3 applecare_phones.py path/to/product-portfolio
"""
import html, os, re, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DST = os.path.join(HERE, "prototypes", "applecare-one")
PAGES = {"applecare-one-prototype.html": "index.html", "applecare-one-asa.html": "sheet.html", "applecare-one-checkout.html": "checkout.html"}
# page, title, phone size as drawn there, options (id, name)
PHONES = [
    ("index.html", "Purchase and device management, iOS Settings", (402, 874),
     [("buy", "Buy on a new iPhone"), ("add", "Add a device"), ("addon", "No slots left"), ("remove", "Remove a device"), ("upgrade", "Upgrade from AppleCare+"),
      ("learn", "Learn more"), ("eligible", "Eligible devices")]),
    ("sheet.html", "Which AppleCare is right for you?", (403, 840),
     [("iphone", "iPhone, with theft and loss"), ("mac", "Mac, no theft and loss"), ("plus", "Only AppleCare+ offered")]),
    ("checkout.html", "Checking out with AppleCare", (403, 840),
     [("new", "AppleCare One, new subscriber"), ("plus", "AppleCare+, paid yearly"), ("sub", "Already has AppleCare One"),
      ("guest", "Checking out as a guest"), ("order", "Cancelling coverage from an order")]),
]

def section(r, ver):
    esc, out = html.escape, ""
    for page, title, (w, h), opts in PHONES:
        flows = "&amp;flows=" + ",".join(k for k, _ in opts) if page == "index.html" else ""   # without a list it knows only the first five
        btns = "".join(f'<button type="button" data-opt="{k}" aria-pressed="{str(i == 0).lower()}">{esc(n)}</button>' for i, (k, n) in enumerate(opts))
        out += (f'<div class="acp-item"><div class="acp-phone" style="--w:{w};--h:{h}">'
                f'<iframe src="{r}prototypes/applecare-one/{page}?embed{flows}&amp;v={ver}" title="{esc(title)}, live prototype" width="{w}" height="{h}" loading="lazy" scrolling="no"></iframe></div>'
                f'<h3>{esc(title)}</h3><div class="acp-opts" role="group" aria-label="{esc(title)}">{btns}</div></div>')
    return (f'<section class="sec acp" aria-label="AppleCare One prototypes"><link rel="stylesheet" href="{r}css/applecare-phones.css?v={ver}">'
            f'<div class="acp-row">{out}</div><script src="{r}js/applecare-phones.js?v={ver}" defer></script></section>')

def sync(src):
    used = set()
    for a, b in PAGES.items():
        s = open(os.path.join(src, "projects", a)).read()
        s = re.sub(r"<!--(?! bridge).*?-->\n?", "", s, flags=re.S)
        s = re.sub(r'<link rel="icon"[^>]*>\n?', "", s).replace('<meta name="theme-color"', '<link rel="icon" href="../../favicon.svg" type="image/svg+xml">\n<meta name="theme-color"', 1)
        s = s.replace("../fonts/", "fonts/").replace("../js/", "js/").replace("../assets/applecare/", "img/")
        s = s.replace('href="applecare-one.html"', 'href="../../projects/applecare-one.html"')
        s = s.replace("--frame:#054eed", "--frame:#dcdde0")   # the silver edge the phones have on this site
        assert "nautilus" not in s.lower() and "../assets" not in s, b
        open(os.path.join(DST, b), "w").write(s)
        used |= set(re.findall(r'\["(p\d\d-\d)"', s))
    for n in sorted(used): shutil.copyfile(os.path.join(src, "assets", "applecare", n + ".webp"), os.path.join(DST, "img", n + ".webp"))
    shutil.copyfile(os.path.join(src, "js", "autoplay.js"), os.path.join(DST, "js", "autoplay.js"))
    print(len(used), "screens;", "not used:", sorted(set(f[:-5] for f in os.listdir(os.path.join(DST, "img"))) - used))

if __name__ == "__main__": sync(sys.argv[1])
