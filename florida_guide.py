"""Florida Blue concept deck, digitised: live screens and text on the Florida Blue page, in place of the flat slides.

Every word here is on a slide of the deck (assets/florida-blue/drop*.webp); add nothing that is not.
Sizes and positions are in pixels of the 2400 wide slide (--u is one of them, css/florida-guide.css).
The screens' serif is set in FB Loom, a small font traced from the slides' own lettering; the ribbons, marks and
three heavier headlines are traced too (florida_shapes.json). Only photographs are pictures.
Slide 13 shows the same two screens as slide 17, cropped, so it is not repeated.

    import florida_guide; florida_guide.html("../", VER, "loom")
"""
import json, os
SH = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "florida_shapes.json")))
BLUE, SKY, INK = "#3a77cf", "#dff3f3", "#444"

def st(**k): return ";".join(f"--{a}:{v}" for a, v in k.items())
ASC = {"sf": (.9, .3), "av": (1, .366)}
def T(x, base, lines, s, l=0, f="sf", cls="", c="", al=""):
    """lines of lettering hung from the baseline of the first one; al: c centred on x, r ends at x"""
    if isinstance(lines, str): lines = [lines]
    l = l or round(s * 1.2, 1); a, d = ASC[f]
    y = round(base - (l - (a + d) * s) / 2 - a * s, 1)
    return (f'<p class="fb-t {f} {cls}{" is-" + al if al else ""}" style="{st(x=x, y=y, s=s, l=l)}{";color:" + c if c else ""}">'
            + "<br>".join(lines) + "</p>")
def shape(k, w, h, cls="", fill="currentColor", x=None, y=None, vb=None):
    pos = f' style="{st(x=x, y=y, w=w, h=h)}"' if x is not None else f' style="{st(w=w, h=h)}"'
    return f'<svg class="fb-v {cls}{" is-at" if x is not None else ""}"{pos} viewBox="{vb or f"0 0 {w} {h}"}" aria-hidden="true"><path fill="{fill}" d="{SH[k]}"/></svg>'
def line(x, y, w, c="#555"): return f'<i class="fb-hr" style="{st(x=x, y=y, w=w)};background:{c}"></i>'

# line icons, 24 unit grid
ICON = {
    "bookmark": '<path d="M19 21l-7-5-7 5V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2z"/>',
    "people": '<circle cx="8" cy="11" r="4"/><circle cx="16.5" cy="7" r="4"/><path d="M1.5 21c0-4 3-6 6.5-6s6.500 2 6.500 6M14.500 13.200c4-1 8 .8 8 5.300"/>',
    "pulse": '<path d="M22 12h-4l-3 9L9 3l-3 9H2"/>',
    "pill": '<path d="m10.500 20.500 10-10a4.950 4.950 0 1 0-7-7l-10 10a4.950 4.950 0 1 0 7 7ZM8.500 8.500l7 7"/>',
    "star": '<path d="M12 2l3.090 6.260L22 9.270l-5 4.870 1.180 6.880L12 17.770l-6.180 3.250L7 14.140 2 9.270l6.910-1.010z"/>',
    "book": '<path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2zM22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"/>',
    "dollar": '<path d="M12 1v22M17 5H9.500a3.500 3.500 0 0 0 0 7h5a3.500 3.500 0 0 1 0 7H6"/>',
    "tube": '<path d="M16.500 2.500l5 5M17.500 3.500 3.200 17.800a2.500 2.500 0 0 0 3.500 3.500L20.500 6.500M10.500 10.500l2.800 2.800M13.500 7.500l1.700 1.700M7.800 13.200l1.700 1.700"/>',
    "case": '<rect x="2" y="6.500" width="20" height="14.500" rx="2"/><path d="M9 6.500V4.200h6v2.300M2 15h20M7.500 14v2M16.500 14v2"/>',
    "apple": '<path d="M12 20.940c1.500 0 2.750 1.060 4 1.060 3 0 6-8 6-12.220A4.910 4.910 0 0 0 17 5c-2.220 0-4 1.440-5 2-1-.560-2.780-2-5-2a4.900 4.900 0 0 0-5 4.780C2 14 5 22 8 22c1.250 0 2.500-1.060 4-1.060ZM10 2c1 .5 2 2 2 5"/>',
    "home": '<path d="M3 9.500l9-7 9 7V22H3zM8.500 22V13h7v9"/>',
    "phone": '<path d="M22 16.920v3a2 2 0 0 1-2.180 2 19.790 19.790 0 0 1-8.630-3.070 19.500 19.500 0 0 1-6-6 19.790 19.790 0 0 1-3.070-8.670A2 2 0 0 1 4.110 2h3a2 2 0 0 1 2 1.720c.130.960.360 1.900.7 2.810a2 2 0 0 1-.450 2.110L8.090 9.910a16 16 0 0 0 6 6l1.270-1.270a2 2 0 0 1 2.110-.450c.910.340 1.850.570 2.810.7A2 2 0 0 1 22 16.920z"/>',
    "page": '<rect x="3" y="3" width="18" height="18" rx="1"/><path d="M3 9h18M9 21V9"/>',
    "clock": '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>',
    "down": '<path d="M5 9l7 7 7-7"/>', "up": '<path d="M5 15l7-7 7 7"/>',
    "check": '<path d="M22 11.080V12a10 10 0 1 1-5.930-9.140M22 4 12 14.010l-3-3"/>',
    "info": '<circle cx="12" cy="12" r="10"/><path d="M12 16v-5M12 8h.01"/>',
    "rise": '<path d="M23 6l-9.500 9.500-5-5L1 18M17 6h6v6"/>', "fall": '<path d="M23 18l-9.500-9.500-5 5L1 6M17 18h6v-6"/>',
    "double": '<path d="M7 5l5 5 5-5M7 13l5 5 5-5"/>', "arrow": '<path d="M2 12h19M13 4l8 8-8 8"/>',
    "cross": '<path d="M3 3l18 18M21 3 3 21"/>',
    "mic": '<rect x="9" y="1" width="6" height="13" rx="3"/><path d="M19 10v2a7 7 0 0 1-14 0v-2M12 19v4M8 23h8"/>',
}
def ic(k, s=30, w=2, cls=""): return f'<svg class="fb-i {cls}" style="{st(i=s)}" viewBox="0 0 24 24" stroke-width="{w}" aria-hidden="true">{ICON[k]}</svg>'
def at(x, y, inner, cls=""): return f'<span class="fb-at {cls}" style="{st(x=x, y=y)}">{inner}</span>'
def mark(s=52):   # the drawn lines, and the faint ends of them
    return (f'<svg class="fb-v fb-mark" style="{st(w=s, h=round(s * 64 / 67))}" viewBox="0 0 67 64" fill="{BLUE}" aria-hidden="true"><use href="#fb-mark"/></svg>')
def sprite(): return f'<svg width="0" height="0" style="position:absolute" aria-hidden="true"><symbol id="fb-mark" viewBox="0 0 67 64"><path opacity=".45" d="{SH["mark"]}"/><path d="{SH["mark2"]}"/></symbol></svg>' 

# ---------- slides ----------
def slide(inner, cls=""): return f'<div class="fb-s {cls}"><div class="fb-in">{inner}</div></div>'
def side(label, title, date="", head="", text="", feats=(), cls=""):
    b = (f'<div class="fb-b"><h4>{head}</h4><p>{text}</p><h4>Key Features</h4><p>{"<br>".join(feats)}</p></div>' if head else "")
    return (f'<div class="fb-side {cls}">' + (f'<p class="fb-lab">{label}</p>' if label else "") + f"<h3>{title}</h3>"
            + (f'<p class="fb-date">{date}</p>' if date else "") + b + "</div>")
def name(t): return f'<div class="fb-side fb-name"><h3>{t}</h3></div>'
def phone(x, y, w, h, pad, r, inner, bg="#fff", cls=""):
    return (f'<div class="fb-ph {cls}" style="{st(x=x, y=y, w=w, h=h, pad=pad, r=r)}"><div class="fb-scr" style="background:{bg}">{inner}</div></div>')
def ground(w, h, d, c): return f'<svg class="fb-g" viewBox="0 0 {w} {h}" preserveAspectRatio="none" aria-hidden="true"><path fill="{c}" d="{d}"/></svg>'
def ribbons(a, b): return f'<svg class="fb-g" viewBox="0 0 557 1187" aria-hidden="true"><path fill="{BLUE}" d="{SH[a]}"/><path fill="{BLUE}" d="{SH[b]}"/></svg>'
def pill(x, y, w, h, t): return f'<span class="fb-pill av" style="{st(x=x, y=y, w=w, h=h)}">{t}</span>'

def concept():
    row = lambda art, n, t: f'<div class="fb-is"><div>{art}<p>{n}</p></div><p class="fb-def">{t}</p></div>'
    card = ('<svg class="fb-v" style="--w:140;--h:104" viewBox="0 0 92 68" fill="none" stroke="#555" stroke-width="3.500" aria-hidden="true"><rect x="2" y="2" width="88" height="64" rx="7"/>'
            '<path fill="#555" stroke="none" d="M2 17h88v14H2z"/><rect x="13" y="40" width="14" height="14" rx="5"/><path d="M34 43h47M34 50h38"/></svg>')
    return slide('<h3 class="fb-lab">How it comes to life</h3>'
                 + row(shape("loom", 176, 174, "fb-blob", "#555", vb="8 6 172 174"), "Loom", "<b>Loom</b> is an on-the-go tool for Members to <b>engage</b> with and <b>take action</b> on their healthcare world.")
                 + row(card, "Promise Card", "<b>Promise Card</b> is a payment card that <b>activates</b> and <b>rewards</b> Member health activity beyond the clinic."), "is-concept")

STAGES = [("Product", "Enable me to use insurance easily", 516, 760, 799, [("Enhance Care Navigation", 194, 1113, 77, 54), ("Improve Plan Knowledge and Utilization", 194, 1019, 83, 54), ("Simplify and Contextualize Content", 506, 925, 83, 33)]),
          ("Service", "Enable me to own my healthcare journey", 1148, 569, 618, [("Optimize Care Costs", 829, 829, 83, 39), ("Activate the Community", 1126, 733, 83, 34)]),
          ("Experience", "Empower me to live holistically", 1848, 475, 525, [("Foster Proactive Health Management", 1514, 633, 83, 35)])]
def roadmap():
    g = ""
    for n, t, x, y1, y2, bars in STAGES:
        g += (f'<div class="fb-stage">{T(x, y1, n, 25, f="av", cls="fb-lab", al="c")}{T(x, y2, f"<em>{t}</em>", 30, f="av", al="c")}'
              + "".join(f'<p class="fb-bar" style="{st(x=a, y=b, h=h, q=q)}">{s}</p>' for s, a, b, h, q in bars) + "</div>")
    ax = ('<svg class="fb-ax" viewBox="0 0 2400 1350" aria-hidden="true"><path d="M180 1211V486M185 1209H2182" stroke="#000" stroke-width="4" fill="none"/>'
          '<path d="M172 489l8-17 8 17zM2178 1201l17 8-17 8z"/><path d="M808 604v296M1492 416v296" stroke="#bbb" stroke-width="2.500" stroke-dasharray="6 5" fill="none"/></svg>')
    return slide('<div class="fb-side is-wide"><p class="fb-lab">Roadmap prioritization</p><h3>These experience objectives<br>can be mapped over time:</h3></div>'
                 f'{ax}<div class="fb-road">{g}</div><p class="fb-axis is-y">Value</p><p class="fb-axis is-x">Time</p>', "is-road")

def formula():
    f = lambda o, n, d: f'<div class="fb-f"><p>({o})</p><p><b>{n}</b></p><p class="fb-d">{d}</p></div>'
    x = '<b class="fb-x">x</b>'
    top = x.join([f("out of 5", "Customer Reach", "Population of people expected to impact"), f("out of 5", "Impact on Retention", "Overall anticipated retention potential"),
                  f("out of 5", "Workshop Priority", "Feature priority in urgency x impact"), f("out of 100%", "Confidence", "Anticipated capability to build feature")])
    return slide('<div class="fb-side is-wide"><p class="fb-lab">Roadmap prioritization</p><h3>A new priority score was<br>used to further quantify<br>which features should be<br>developed first:</h3></div>'
                 f'<div class="fb-form"><div class="fb-top">{top}</div>{f("out of 5", "Effort to Build", "Engineering and development capability")}</div>', "is-form")

def dash(date, head, tiles, strip, bg="#fff", foot=""):
    t = "".join(f'<div class="fb-tile{" is-main" if i == 0 else " is-mid" if i == 1 else ""}"><p class="av">{ic(k, 30)}{n}</p><p class="sf">{x}</p></div>' for i, (k, n, x) in enumerate(tiles))
    bars = "".join(f'<i style="background:{c}"></i>' for c in strip)
    return (f'<div class="fb-tab"><div class="fb-dash" style="background:{bg}"><div class="fb-strip" aria-hidden="true">{bars}</div>'
            f'<div class="fb-tools" aria-hidden="true">{mark()}<i class="fb-dots"></i></div><p class="fb-day av">{date}</p><p class="fb-hi sf">{head}</p><div class="fb-tiles">{t}</div>{foot}</div></div>')
GREY = ["#4580d3", "#a4a4a4", "#646464", "#bbb", "#696969"]
def carmen():
    return slide(side("Scenario 01", "Carmen enters her Health Hub, where she sees her healthcare, <br>all in one view.", "January 2024", "A Full Healthcare Snapshot",
        "Carmen is presented with updates and highlights most relevant to her and her healthcare. She learns about her plan utilization from the previous year to guide her decision-making this year. On her dashboard, she can view all notifications, key activities, and interactions with Florida Blue over time.",
        ["Health Hub - Historical Trends", "Health Hub - Contextual Insights"])
        + dash("January 2, 2024", "Hola, Carmen!<br>Thanks for staying blue.", [("bookmark", "Your Benefits", "Let’s make sure you get the most out of your benefits this year."), ("people", "Family", "Last year around this time you booked Tommy’s Annual Physical."),
            ("pulse", "Smart Tech Monitoring", "Omron heart rate monitor detected an abnormal rate."), ("pill", "Prescriptions", "Lisinopril has been added to your active medications list. Take 40 mg once per day with food."), ("star", "Healthy Habits", "You have earned $5 off your next Walgreens purchase.")], GREY), "is-dash")
def john():
    return slide(side("Scenario 02", "John sees his lab notification, and also a reminder to check in on his employees.", "March 2024", "Relevant Insights and Notifications",
        "John’s dashboard highlights information that is relevant to him now. Each piece of information populated within his timeline dashboard documents all past and future interactions with both Florida Blue and his holistic healthcare ecosystem.",
        ["Health Hub - Historical Trends", "Health Hub - Contextual Insights", "Rightsizer - Preference Aggregator"])
        + dash("March 5, 2024", "Hi there, John.<br>Your latest lab work is in.", [("tube", "Lab Work", "Insulin Tolerance Test (ITT) results are now available."), ("case", "Your Group Plan", "Check in on your group insurance utilization and preferences."),
            ("pill", "Prescriptions", "Metformin has been added to your active medications list. Take 50 mg once per day with food."), ("pulse", "Smart Tech Monitoring", "Your last recorded blood glucose level was 97 mg/L at 5:00 pm EST."), ("apple", "Healthy Eating", "Your Plan offers you access to a nutritionist to help you build healthy habits.")], GREY), "is-dash")
def allison():
    foot = '<div class="fb-time av"><span>Your History</span><span>Now</span><span>What’s Next</span></div>'
    return slide(name("Health Hub<br>Dashboard") + dash("Tuesday, June 19", "Good morning, Allison!<br><span>Your recent claim is being processed.</span>",
        [("book", "Review Plan Details", "Your out-of-network claim from your June 1 Chiropractic appointment with Dr. Wong is currently being reviewed."), ("bookmark", "Plan Use", "There’s more you can do to get the most from your plan benefits."),
         ("pill", "Prescriptions", "Azithromycin has been added to your temporary medication list. Take one per day for 7 days with a meal."), ("dollar", "Deductible", "You have paid $150 towards your $500 deductible."), ("star", "Rewards and Offerings", "You have earned $5 off your next Walgreen purchase.")],
        ["#f19fa0", "#23406d", "#ec6f39", "#498064", "#e09949"], "#fbfaf3", foot), "is-dash is-sun")

def quote():
    return slide(f'<div class="fb-q"><p class="fb-lab"><span>Concept 02</span> Health Hub</p>{shape("quote", 88, 82, "", "#fff", vb="8 3 88 82")}<blockquote>I’m always open to getting information - I believe information is power.</blockquote><p class="fb-lab">Nancy, Member</p></div>'
                 '<div class="fb-why"><h3 class="fb-lab">Core need</h3><p>Members view themselves as the stewards of their own health. Physicians, friends and family play supporting roles - but in the end, the Member remains the hero of their story.</p>'
                 '<h3 class="fb-lab">Why it matters</h3><p><b>Health Hub</b> is a centralized platform to help Members’ manage and understand their health &amp; wellness. Intelligent, contextualized guidance makes it easier to act against the key decision points across claims, prescriptions, connected devices, etc.</p></div>', "is-quote")

def rewards(r):
    p = ('<svg class="fb-v is-at" style="--x:246;--y:961;--w:105;--h:105" viewBox="0 0 105 105" aria-hidden="true"><circle cx="52.500" cy="52.500" r="52.500" fill="#42902b"/>'
         '<path fill="#fff" fill-rule="evenodd" d="M32 87V50a22.700 22.700 0 1 1 10.500 19.300V87zM54.700 62.500a12.300 12.300 0 1 0 0-24.600 12.300 12.300 0 0 0 0 24.600z"/></svg>')
    return slide(name("Rewards and<br>Discounts") + phone(1141, 131, 640, 1310, 22.5, 104,
        f'<img class="fb-peas" src="{r}assets/florida-blue/peas.webp" width="888" height="1058" alt="Hands shelling peas over a picnic table" loading="lazy" decoding="async">'
        + ground(595, 1265, "M0 696Q297 526 595 696V1265H0Z", "#fef8f1") + T(298, 685, "Rewards", 26, f="av", cls="is-b", c=INK, al="c")
        + T(298, 760, ["Save on healthy", "foods at the", "Publix near you."], 72, 79.7, c=INK, al="c") + p + pill(86, 1109, 422, 77, "Redeem Coupon"), "#fef8f1", "is-cut"), "is-sun is-phones is-one")

def profile():
    chips = "".join(f"<span>{c}</span>" for c in ("Joint Replacement", "Rehabilitation", "Joint Replacement", "Joint Replacement", "Musculoskeletal Oncology", "Reconstructive Surgery", "+1 more"))
    rows = "".join(f'<div class="fb-r"><span>{a}</span><small>{m}</small><span>{b}</span></div>' for a, m, b in (("$100", "Cost", "$100"), ("Now", "Available", "Tue. Jul 2"), ("60 Min", "Takes", "60 Min")))
    book = (f'<div class="fb-book av" data-on="1">{shape("book", 232, 37, "", "#26241e")}<p class="fb-ok">{ic("check", 18)}Your insurance is accepted</p>'
            f'<p class="fb-ref">{ic("info", 17)}<span>A referral is needed to see this type of provider. <u>Learn more</u></span></p>'
            f'<div class="fb-sw" role="group" aria-label="Book Appointment"><button type="button" aria-pressed="false">Virtual</button><button type="button" aria-pressed="true">In-Person</button></div>{rows}<p class="fb-call">{ic("phone", 17)}Call 888-888-8888</p></div>')
    v = "<u>St. Vincent’s Medical Center Riverside</u>"
    return slide('<div class="fb-side is-big"><p class="fb-lab">Find care</p><h3>Profile</h3><p class="fb-note"><b>Enhance Care Navigation</b> by improving search relevance and increasing Member knowledge for determining provider fit.</p></div>'
        f'<div class="fb-tab is-site"><div class="fb-page av"><div class="fb-info"><div class="fb-2"><p>{ic("home", 18)}<b>Lopez Orthopedics</b><br>1658 St Vincent St, Suite 230<br>Jacksonville, Florida 32068<br><u>View All Locations</u></p>'
        f'<div><p>{ic("phone", 18)}<b>(503) 538-4898</b></p><p>{ic("page", 18)}<b>www.lopezorthopedics.com</b></p><p>{ic("clock", 18)}<b class="is-open">Open</b> Until 7:00PM</p></div></div>'
        f'<div class="fb-2 is-hosp"><p><b>Hospital<br>Affiliations</b></p><p>{v}<br>{v}<br>{v}</p></div><div class="fb-known"><p><b>Known for</b></p><div class="fb-chips">{chips}</div></div></div>'
        f'<div class="fb-rev"><p class="sf">People like Dr. Carlos Nunez, MD because they’re friendly, clean, and good with kids.</p><div class="fb-2"><p><b>Most Positive Review</b>{ic("rise", 20, 1.5)}<br>They were fast and efficient. I really liked my doctor and felt they were looking after my needs.</p>'
        f'<p><b>Most Negative Review</b>{ic("fall", 20, 1.5)}<br>Dr. Lopez found a way to adjust my lifestyle to minimize the need for surgery. Saving me thousands!</p></div><p class="fb-all"><b>Read All Reviews</b>{ic("double", 16, 2.5)}</p></div>{book}</div></div>', "is-prof")

def meal(r):
    k = "#222"
    m = lambda y, t, o=0: line(50, y, 414) + (T(50, y + 29, t, 18.5, f="av", cls="is-m", c=k) + at(442, y + 12, ic("up", 20)) if not o else "")
    a = (T(50, 66, "Meal Planning", 25.5, f="av", cls="is-b", c="#111") + T(50, 142, ["Here’s your diabetes-", "friendly meal plan."], 43.5, 48, cls="is-tr", c=k)
         + T(50, 278, "Monday", 21, f="av", cls="fb-lab") + m(302, "Breakfast") + m(379, "Lunch") + m(449, "Dinner", 1)
         + f'<div class="fb-meal av"><button type="button" aria-expanded="true" aria-controls="fb-dinner">Dinner{ic("down", 20)}</button><div id="fb-dinner"><p>5 oz baked fish with lemon, garlic powder, salt, pepper</p><p>1 tsp olive oil</p><p>1.5 cups steamed spinach</p></div></div>'
         + f'<div class="fb-snack">{line(0, 0, 414)}{T(0, 29, "Snack", 18.5, f="av", cls="is-m", c=k)}{at(392, 12, ic("up", 20))}</div>'
         + ground(521, 1112, "M0 768Q260.500 902 521 768V1112H0Z", "#373737") + T(50, 905, ["We’ve turned your", "grocery list into a", "Publix cart."], 44.7, 47.7, cls="is-tr", c="#eee")
         + T(422, 1063, "View cart", 20, f="av", cls="fb-lab", c="#fff", al="r") + at(438, 1039, ic("arrow", 32, 1.6), "is-w"))
    def food(n, x, y, w, h, alt): return f'<img class="fb-food" style="{st(x=x, y=y, w=w, h=h)}" src="{r}assets/florida-blue/cart-{n}.webp" alt="{alt}" loading="lazy" decoding="async">'
    def price(x, y, a, b): return T(x, y, f'<s>{a}</s>{"&ensp;" + b if b else ""}', 16, f="av", c=k)
    c = (T(50, 66, "Your Cart", 25.5, f="av", cls="is-b", c="#111") + T(50, 142, "Publix", 43, cls="is-tr", c=k) + T(471, 141, "$32.86", 44, c="#111", al="r") + line(50, 184, 424)
         + f'<svg class="fb-v is-at" style="--x:55;--y:201;--w:21;--h:21" viewBox="0 0 24 24" aria-hidden="true">{ICON["star"]}</svg>' + T(98, 217, ["You opted in to round your charges to the", "nearest dollar to support the Miami Heart", "Research Institute. Thanks for giving back!"], 17.3, 23, f="av", cls="is-m", c="#111") + line(50, 287, 424)
         + T(50, 346, "Vegetables", 19.5, f="av", cls="fb-lab") + T(50, 521, "Fruits", 19.5, f="av", cls="fb-lab") + T(50, 692, "Protein", 19.5, f="av", cls="fb-lab")
         + food("broccoli", 59, 361, 70, 67, "Broccoli") + food("beans", 209, 370, 72, 56, "Green beans") + food("asparagus", 359, 346, 42, 82, "Asparagus") + food("tomato4", 495, 348, 25, 80, "")
         + price(50, 452, "$2.80", "$2.30") + price(196, 452, "$3.00", "$2.60") + price(337, 452, "$2.20", "$1.65") + price(477, 452, "$2.60", "")
         + food("banana", 51, 536, 86, 52, "Banana") + food("tomato", 207, 526, 64, 72, "Tomato") + food("cherries", 337, 526, 78, 58, "Cherries") + food("orange", 489, 526, 31, 64, "")
         + price(50, 621, "$1.46", "$0.65") + price(196, 621, "$1.95", "$1.60") + price(337, 621, "$4.20", "$2.20") + price(484, 621, "$2.20", "")
         + food("fish1", 53, 706, 72, 42, "Fish fillet") + food("fish2", 205, 706, 68, 46, "Fish fillet") + price(50, 781, "$6.96", "$5.96") + price(197, 781, "$8.99", "$6.99")
         + ground(521, 1112, "M0 860Q260.500 772 521 860V1112H0Z", "#373737") + T(50, 899, "Pickup location", 20, f="av", cls="fb-lab", c="#eee")
         + T(50, 944, ["Publix at Riverside", "2033 Riverside Ave,", "Jacksonville"], 22, 27.700, f="av", cls="is-tr", c="#eee") + T(470, 945, ".04 mi", 22, f="av", cls="is-tr", c="#eee", al="r")
         + T(422, 1063, "Reserve for pickup", 20, f="av", cls="fb-lab", c="#fff", al="r") + at(438, 1039, ic("arrow", 32, 1.6), "is-w"))
    return slide(side("Scenario 02", "John uses his Promise Card to save on items recommended by his Nutritionist.", "March 2024", "Meal Plan Follow-up and Partnership Discounts",
        "John’s Nutritionist was notified about his struggles managing his condition, and sends him a personalized meal plan with foods low on the glycemic index. When shopping at Publix using his Promise Card, John can save money on the foods that are best for him and his goals.",
        ["Loom x Promise Card - Personalized Meal Plan", "Promise Card - Integrated Partner Rewards"]) + phone(1062, 112, 560, 1150, 19.5, 88, a) + phone(1672, 112, 560, 1150, 19.5, 88, c), "is-phones")

def voice():
    rings = "".join(f'<circle cx="120" cy="{240 - q}" r="{q}"/>' for q in (119, 84, 64, 52, 43))
    mic = f'<svg viewBox="0 0 64 64" aria-hidden="true"><circle cx="32" cy="32" r="31" fill="#fff" stroke="#222" stroke-width="1.500"/><rect x="27" y="19" width="10" height="19" rx="5" fill="#111"/><path d="M22 32v1.500a10 10 0 0 0 20 0V32M32 44v6" fill="none" stroke="#111" stroke-width="2.200"/></svg>'
    foot = at(62, 1026, ic("cross", 34, 1.1), "is-x")
    a = (T(44, 87, ["Tell me a bit more", "about what’s going", "on, John."], 42.5, 45.5, cls="is-tr", c="#333") + at(231, 155, mark(66)) + T(469, 458, ["My lips and", "fingers are", "starting to feel", "numb"], 56, 62.7, cls="is-tr", c="#111", al="r")
         + foot + f'<svg class="fb-rings" viewBox="0 0 240 241" aria-hidden="true">{rings}</svg><button type="button" class="fb-mic" aria-label="Play the voice rings">{mic}</button>')
    b = (T(469, 87, ["My lips and", "fingers are", "starting to feel", "numb"], 56, 62.7, cls="is-tr", c="#c9c9c9", al="r") + T(43, 383, ["Okay, don’t worry.", "I recommend you", "video chat with", "your virtual nurse,", "Andrea."], 43, 45.3, cls="is-tr", c="#333") + at(208, 531, mark(66))
         + T(41, 690, "Connect now", 19.5, f="av", cls="fb-lab", c="#111") + at(218, 664, ic("arrow", 34, 1.6), "is-k") + foot + f'<span class="fb-mic">{mic}</span>')
    return slide(side("Scenario 02", "John triggers Loom,<br>and it quickly assesses the urgency of his tone.", "March 2024", "Loom is able to detect John’s crisis mode",
        "Florida Blue knows about John’s newly diagnosed condition, recognizes his tone and symptoms, and redirects him to his Care Team Nurse for an assessment before making a care decision.", ["Loom - NLU and Sentiment Analysis", "Loom - Strategic Triage"])
        + phone(1062, 112, 560, 1150, 19.5, 88, a, cls="is-voice") + phone(1672, 112, 560, 1150, 19.5, 88, b), "is-phones")

GREEN = "#285c5d"
def sentiment():
    a = (T(278, 221, ["How are you", "feeling?"], 67, 74, c=BLUE, al="c") + ground(557, 1187, "M0 795Q278.500 637 557 795V1187H0Z", "#06193e")
         + f'<button type="button" class="fb-talk" aria-label="Play the voice ring">{shape("voice", 194, 192, "", BLUE)}{ic("mic", 38, 2)}</button>' + T(517, 959, ["I feel dizzy and", "nauseous"], 54.5, 62, c="#fff", al="r"))
    b = (ground(557, 1187, "M0 0H557V808Q278.500 946 0 808Z", GREEN) + ribbons("r2a", "r2b") + T(278, 226, ["Carmen, this", "sounds", "important, so", "we've provided", "some options for", "immediate care."], 68, 74.4, c=SKY, al="c")
         + pill(79, 943, 396, 72, "Uber to an Urgent Care") + pill(79, 1038, 396, 72, "Virtual Care Appointment"))
    return slide(name("Sentiment<br>Recognition") + phone(868, 54, 600, 1229, 21.5, 92, a, "#fbfaf3") + phone(1522, 54, 600, 1229, 21.5, 92, b, "#fbfaf3"), "is-sun is-phones")
def prescription():
    a = ribbons("r1a", "r1b") + T(278, 434, ["Hi Carmen, it’s", "been a few days", "since you’ve", "been on a new", "prescription."], 68, 83.5, c=SKY, al="c")
    b = (ground(557, 1187, "M0 0H557V810Q278.500 946 0 810Z", GREEN) + ribbons("r2a", "r2b") + T(278, 396, ["How are you", "feeling?"], 67, 74, c=SKY, al="c") + pill(79, 942, 396, 72, "Great!") + pill(79, 1037, 396, 72, "Connect to Care Team"))
    return slide(name("Prescription<br>Awareness") + phone(873, 61, 600, 1229, 21.5, 92, a, GREEN) + phone(1524, 61, 600, 1229, 21.5, 92, b, "#fef8f1"), "is-sun is-phones")

def marketing(r):
    pics = "".join(f'<img src="{r}assets/florida-blue/{n}.webp" width="602" height="492" alt="{a}" loading="lazy" decoding="async">' for n, a in (("tennis", "Tennis racket and two balls"), ("journal", "Laughing woman in a striped sweater, hand over her eyes"), ("egg", "Boiled egg, cut open")))
    return slide('<div class="fb-side is-big"><p class="fb-lab">Executing on the vision</p><h3>Marketing<br>Site</h3><div class="fb-note"><p><b>Delivered</b></p><p>Related Experience Objectives:</p><ul><li>Enhance Care Navigation</li><li>Simplify and Contextualize Content</li></ul></div></div>'
        f'<div class="fb-tab is-site"><div class="fb-page av is-mkt"><div class="fb-got"><p role="img" aria-label="Got a plan? Get started before Jan. 1">{shape("got", 1015, 72, "", "#26241e")}</p><p class="fb-how">Show me how</p><p>Already a member? <u>Sign up</u> for an account.<br>Just need to renew? <u>Log in</u> now.</p></div>'
        f'<div class="fb-jo"><p role="img" aria-label="Health Journal">{shape("journal", 418, 65, "", "#26241e")}</p><p class="fb-see"><b>See all Posts</b>{ic("arrow", 16, 2.5)}</p><div class="fb-pics">{pics}</div></div>'
        '<svg class="fb-curve" viewBox="0 0 300 890" aria-hidden="true"><path d="' + SH["curve"] + '" fill="none" stroke="#3a77cf" stroke-width="2.500"/></svg></div></div>', "is-prof")

PARTS = {"loom": ("Loom, the concept", lambda r: concept() + roadmap() + formula()),
         "hub": ("Health Hub", lambda r: carmen() + quote() + allison() + rewards(r) + profile() + john()),
         "card": ("Promise Card", meal), "voice": ("Voice and sentiment", lambda r: voice() + sentiment() + prescription()),
         "site": ("Marketing site", marketing)}
def html(r, ver, key):
    title, f = PARTS[key]
    link = f'<link rel="stylesheet" href="{r}css/florida-guide.css?v={ver}">' if key == "loom" else ""
    js = f'<script src="{r}js/florida-guide.js?v={ver}" defer></script>' if key == "site" else ""
    return f'<section class="sec stack fb" aria-label="{title}">{link}<h2 class="sec-h">{title}</h2>{sprite() if key == "loom" else ""}{f(r)}{js}</section>'
