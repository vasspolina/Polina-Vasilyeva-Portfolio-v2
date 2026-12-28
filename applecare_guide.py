"""The AppleCare brand guidelines (April 2025), digitised: live type, vector logo and icons, native cutouts.

Every line is from the document. Vector paths, taken from it as they are, sit in applecare_shapes.json.
Sizes inside a tile are its own units in the document (--u is one of them), so a tile keeps its drawing at any width.
"""
import html as H, json, os

S = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "applecare_shapes.json")))
P = lambda d, c: f'<path d="{d}" fill="{c}"/>'

def logo(cls=""):
    g = S["logo"]
    return (f'<svg class="acg-logo {cls}" viewBox="0 0 {g["w"]} {g["h"]}" role="img" aria-label="AppleCare+">'
            + "".join(P(d, "#ff1736") for d in g["red"]) + "".join(P(d, "currentColor") for d in g["blk"]) + "</svg>")

def apple():
    """The Apple mark alone, from the logo."""
    return f'<svg class="acg-apple" viewBox="0 0 150.4 175.1" aria-hidden="true">{"".join(P(d, "currentColor") for d in S["logo"]["red"])}</svg>'

def lines(*t): return "<br>".join(H.escape(x, quote=False) for x in t)

def tile(name, x, y, w, h, body):
    return f'<div class="acg-tile acg-{name}" style="--x:{x};--y:{y};--w:{w};--h:{h}"><div class="acg-in">{body}</div></div>'

def landing(img):
    # name, side it holds to, then x y width on the wide page and on the phone page (none: not on the phone page)
    dev = [("airpods-max", "l", -176, 108, 343, None), ("mac-mini", "c", -450, 187, 300, None), ("iphone", "c", -106, 225, 212, (-87, 195, 173)),
           ("homepod", "c", 139, 208, 268, (-285, 296, 208)), ("apple-tv", "r", -125, 142, 312, (88, 253, 244)), ("macbook", "l", -344, 306, 717, None),
           ("airpods", "c", -306, 501, 140, (95, 202, 108)), ("watch", "c", 171, 490, 88, (-180, 198, 72)), ("ipad", "r", -293, 374, 579, None)]
    out = ""
    for n, side, x, y, w, m in dev:
        mv = f";--mx:{m[0]};--my:{m[1]};--mw:{m[2]}" if m else ""
        out += f'<div class="acg-dev is-{side}{"" if m else " is-wide"}" style="--dx:{x};--dy:{y};--dw:{w}{mv}">{img(n, "")}</div>'
    return (f'<div class="acg-landing"><div class="acg-land-head">{logo()}<h3>Handled with <span>AppleCare.</span></h3></div>{out}'
            '<div class="acg-land-copy"><p>AppleCare gives you wraparound protection for your devices, with unlimited accidental damage cover, 24/7 support, '
            'service, repairs, and replacements. All from the people who know your products best.</p>'
            '<p class="acg-btns"><span>File a claim</span><span>Buy</span></p></div></div>')

def tiles(img):
    pod, (a, b, c, d, e, f) = S["pod"], S["pod"]["m"]
    m = " ".join(f"{v:.4f}" for v in (a / 171, b / 171, c / 237, d / 237, e - 660, f - 753))
    podsvg = ('<svg class="acg-fill" viewBox="0 0 600 287" aria-hidden="true"><defs><linearGradient id="acg-pod" gradientUnits="userSpaceOnUse" x1="352" y1="60" x2="545" y2="120">'
              '<stop offset="0" stop-color="#ffc6e6"/><stop offset="1" stop-color="#ff1736"/></linearGradient></defs>'
              + P(pod["outer"], "#f6f6f6") + P(pod["inner"], "#e4e4e4") + P(pod["ring"], "url(#acg-pod)")
              + f'<mask id="acg-in"><path d="{pod["ring"]}" fill="#fff" stroke="#000" stroke-width="24"/></mask><path d="{pod["ring"]}" fill="#fff" mask="url(#acg-in)"/>' + f'<image href="{img.src("airpod")}" width="171" height="237" transform="matrix({m})"/></svg>')
    tick = '<svg viewBox="0 0 40 40" aria-hidden="true"><circle cx="20" cy="20" r="17.5"/><path d="M12.5 21l5.2 6.2L27.5 13.5"/></svg>'
    words = "".join(f'<span style="--cx:{x};--cy:{y};--a:{r}deg;color:{c}">{w}</span>' for w, x, y, r, c in
                    [("Dropped", 286, 176, -15, "#ffc4e9"), ("Bashed", 352, 288, 10, "#feafcb"), ("Cracked", 247, 398, -10, "#fc5a7a"), ("Forgotten", 297, 556, 20, "#fb1436")])
    return '<div class="acg-ground"><div class="acg-tiles">' + "".join([
        tile("parts", 40, 37, 1220, 220, img("parts", "The parts of a Digital Crown, in a row") + "<p><i>O</i>riginal parts.</p>"),
        tile("photo", 40, 276, 600, 461, img("it-happens", "An Apple Watch slipping off an outstretched hand") + f'<p>{lines("It happens.", "Unlimited accident repairs.")}</p>'),
        tile("lock", 660, 276, 600, 461, logo() + f'<p>{lines("Handled with", "AppleCare.")}</p>'),
        tile("call", 40, 753, 600, 287, f'<svg class="acg-fill" viewBox="0 0 600 287" aria-hidden="true"><circle cx="111.7" cy="147.8" r="57.5" fill="#00dc39"/>{P(S["call"], "#fff")}</svg><p>{lines("One call solves", "most issues.")}</p>'),
        tile("lost", 660, 753, 600, 287, podsvg + f'<p><b>Lost an AirPod?</b><br>{lines("Get a new one", "the same day.")}</p>'),
        tile("fixes", 1277.4, 38, 290, 290, "<p>Damaged devices</p><ul>" + "".join(f"<li>{tick}{w}</li>" for w in ("Repaired", "Restored", "Replaced")) + "</ul>"),
        tile("low", 1587.4, 38, 290, 290, f'<p><b>Feeling low?</b><br>{lines("Free battery", "replacement.")}</p><svg class="acg-fill" viewBox="0 0 290 290" aria-hidden="true">{P(S["battery"][0], "#212121")}{P(S["battery"][1], "#ff1736")}</svg>'),
        tile("easily", 1277.4, 346, 600, 694, f'<p>Easily</p><p class="acg-words">{words}</p><p>Fixed.</p>'),
    ]) + "</div></div>"

def drivers(img):
    def one(cls, text):
        return (f'<div class="acg-driver {cls}"><div class="acg-in">{logo()}{text}'
                f'{img("airpods-max", "", "d-max")}{img("homepod", "", "d-pod")}{img("airpods-pro", "", "d-pro")}{img("ipad", "", "d-pad")}'
                f'<div class="acg-ring">{img("iphone-tile", "")}</div></div></div>')
    return ('<div class="acg-ground acg-drivers">' + one("is-head", f'<p>{lines("All your devices,", "protected by Apple.")}</p>')
            + one("is-text", f'<p>{lines("24/7 support, repairs and replacement", "for your devices, from Apple experts.")}</p>') + "</div>")

TONES = [("Efficient and easy", ("Hard drives", "fixed in a flash.")), ("Problem Solving", ("Lost iPhone?", "Get a new device", "in a day.")),
         ("Human/Warm/Insightful", ("Unlimited repairs", "for every ‘oops’,", "‘eek’ or ‘oh no’.")), ("Personal and supportive", ("Experts on call,", "whenever you", "need them.")),
         ("Hassle-free", ("Battery", "replacement", "that isn’t a drain.")), ("Reassuring", ("Whatever", "happened,", "we can help."))]
KEYS = "Reassuring Supportive Calm Confident Experienced Caring Warm Human".split()
ISNT = "Straightforward Helpful Human Honest Supportive Reassuring Caring".split()
PILLARS = [("Complete coverage.", "All-in-one protection, direct from Apple.", ["Unlimited cover for accidents and technical issues.", "24/7 support and advice, wherever you are.", "Secure data erased from lost or stolen devices and restored to new ones."]),
           ("Simple to use.", "Straightforward. With no hidden surprises.", ["Easy to purchase from your device.", "One low monthly payment.", "Effortless to access.", "As seamless as our products."]),
           ("Always helpful.", "Personal support from Apple experts.", ["Accessible help from real humans.", "Advice from the people who know your products best.", "Empathy for issues faced, with speedy resolution."])]
VOICE = [("Calm", "Be reassuring. Whatever happened, it’s not a disaster.",
          ["Reassure customers that they’re covered, whatever happens. Use language that’s understanding and straightforward – turning what seems like a disaster into an easily solvable problem. Offer solutions.",
           "Be colloquial, not technical. Build trust that we’ll handle things quickly and without fuss."],
          ["Unlimited accident repair. For drops, whacks and cracks.", "Spilt milk? Don’t cry. We’ll fix it.", "Round the clock care from Apple experts."]),
         ("Confident", "Write with authority and expertise.",
          ["Show that we know what we’re talking about. We created these products, so we’re the ones best-placed to fix them.",
           "Demonstrate this expertise with words that describe how we’ll repair or replace their device seamlessly and swiftly, while also keeping their data safe and protecting their privacy."],
          ["Back up and running, with iCloud.", "Gone in a moment. Fixed in a flash.", "Battery replacement that isn’t a drain."]),
         ("Caring", "Show that we genuinely want to solve their issue.",
          ["People should feel that we’re on their side. So when things go wrong, or people need support and advice, they know they’ll get the help they’re after.",
           "Our tone conveys genuine empathy for their issue, helping to turn around a bad day and get customers back on track. Write as one human to another, tapping into the sense of relief AppleCare brings."],
          ["And breathe. Same-day replacement for lost or stolen devices.", "We’ve got your back. And your screen.", "A breath of fresh care."])]
WATCH = [("Language", ["Avoid the cliches of the insurance industry. Speak directly, clearly and without equivocation. Get to the point and don’t hide in the small print. Also, avoid the word ‘insurance’ altogether.",
                       "AppleCare exists to solve genuine issues users may face. We want people to use the service when they need it. Take care not to imply purposeful damage is okay, or will necessarily be covered.",
                       "Avoid language that implies the products are defective. Life happens, things go wrong. But most claims are the result of external factors."]),
         ("Tone", ["Humour is fine. It adds humanity. We know accidents happen. But ensure we’re balancing the unpredictability of life with practical solutions. Underpin every ‘Oops’-style headline with a product point which resolves the problem.",
                   "Be careful not to overpromise. Many issues can be dealt with in a single call — but not everything is so easy to resolve.",
                   "In all copy aim to show through language and tone that Apple genuinely cares."])]
WHO = ["We want all our users to benefit from the cover we provide, but for many, ‘insurance’ is simply something they’d rather ignore.",
       "We’re writing for people who assume they’re already covered by their warranty. Or feel they’ve paid enough for their device. The risk-takers. And those who doubt we’ll really come through, if they do need to claim.",
       "Our job is to persuade all of the above, by proving that AppleCare+ is more than just a standard protection plan. It’s exactly what you’d expect from Apple – well-thought out, empathetic, effective and fast.",
       "That’s why the people who do buy AppleCare+ say they love it. And why we want to reach more of them."]

def html(r, ver):
    from PIL import Image
    base = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "applecare-one")
    def img(n, alt, cls=""):
        w, h = Image.open(os.path.join(base, n + ".webp")).size
        return f'<img{f" class={chr(34)}{cls}{chr(34)}" if cls else ""} src="{img.src(n)}" width="{w}" height="{h}" alt="{alt}" loading="lazy" decoding="async">'
    img.src = lambda n: f"{r}assets/applecare-one/{n}.webp?v={ver}"
    ps = lambda t: "".join(f"<p>{x}</p>" for x in t)
    li = lambda t: "<ul>" + "".join(f"<li>{x}</li>" for x in t) + "</ul>"
    photos = "".join(img(n, a) for n, a in [("under-the-table", "A person reaching under a table for something dropped"), ("spilt", "An iced drink tipping over an open laptop"), ("left-on-the-roof", "A passenger watching a laptop slide off the car roof")])
    return (f'<section class="sec acg" aria-label="AppleCare brand guidelines"><link rel="stylesheet" href="{r}css/applecare-guide.css?v={ver}">'
            f'<div class="acg-cover">{apple()}<h2>AppleCare</h2><p>April 2025</p></div>'
            + landing(img) + tiles(img) + drivers(img)
            + f'<h3 class="acg-h">Photography</h3><div class="acg-photos">{photos}</div>'
            + f'<div class="acg-cover acg-voice"><h3>Tone of Voice</h3>{li(KEYS)}</div>'
            + '<div class="acg-tones">' + "".join(f"<div><h4>{k}</h4><p>{lines(*t)}</p></div>" for k, t in TONES) + "</div>"
            + f'<div class="acg-copy"><h3 class="acg-lockup">{logo()}<span>Copy Guide</span></h3>'
            '<p class="acg-lead">This guide offers suggestions for creating impactful copy that shows how AppleCare+ offers our customers exceptional aftercare and protection for their devices.</p>'
            f'<div class="acg-row"><h4>Who are we talking to?</h4><div>{ps(WHO)}</div></div>'
            f'<div class="acg-isnt"><h3>AppleCare isn’t like insurance. It’s…</h3>{li(ISNT)}</div>'
            '<div class="acg-row"><h4>What’s the promise?</h4><div><p>AppleCare+ gives you total peace of mind for your devices.</p></div></div>'
            '<div class="acg-row"><h4>How do we say it?</h4><div><p><b>Handled with AppleCare.</b></p></div></div>'
            '<div class="acg-row"><h4>How do we back it up?</h4><div><p>We promise cover that’s straightforward, reliable and great value, from a brand that customers already trust. We break it down into three value propositions.</p></div></div>'
            '<div class="acg-pillars">' + "".join(f"<div><h4>{i}.<br>{t}</h4><p><b>{s}</b></p>{li(b)}</div>" for i, (t, s, b) in enumerate(PILLARS, 1)) + "</div>"
            '<div class="acg-row"><h4>How we craft our tone</h4><div><p>Everything we write mirrors our ‘Handled with AppleCare’ message. We do that by grounding our language in three key principles:</p></div></div>'
            '<div class="acg-three">' + "".join(f"<div><h4>{t} <span>{s}</span></h4><div>{ps(b)}</div><h5>Examples</h5>{li(e)}</div>" for t, s, b, e in VOICE) + "</div>"
            + "".join(f'<div class="acg-row"><h4>Watchouts <span>{t}</span></h4><div>{ps(b)}</div></div>' for t, b in WATCH)
            + "</div></section>")
