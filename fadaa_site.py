"""The Fadaa website prototype: map, home, how-to-host form, profile, about and a single post. Every measure is read off
the portfolio slides (pages 17 to 22) at 1440 wide, and so is every line of text.

    python3 fadaa_site.py      # writes prototypes/fadaa/*.html
"""
import json, os, time
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "prototypes/fadaa/")
S = json.load(open(os.path.join(HERE, "fadaa_shapes.json"))); V = str(int(time.time()))

def svg(k, cls="", label=""):
    a = f'role="img" aria-label="{label}"' if label else 'aria-hidden="true"'
    return f'<svg class="{cls}" viewBox="0 0 {S[k]["w"]} {S[k]["h"]}" {a}><path fill="currentColor" d="{S[k]["d"]}"/></svg>'

MAP = ("lib/maplibre-gl.js", "lib/maplibre-gl-worker.js", "tiles/index.js", "landmarks.js", "map.js")   # plain scripts, in this order

def page(name, title, main, cls="", extra=""):
    nav = "".join(f'<a href="{h}"{" aria-current=page" if h == name else ""}>{t}</a>' for h, t in
                  (("home.html#how", "How it works"), ("host.html", "Host"), ("index.html", "Explore"), ("about.html", "About")))
    open(OUT + name, "w").write(f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<link rel="preload" href="fonts/Agipo-Regular.woff2" as="font" type="font/woff2" crossorigin>
{extra}<link rel="stylesheet" href="site.css?v={V}">
</head>
<body class="{cls}">
<header class="top">
  <nav class="nav" id="nav" aria-label="Main">{nav}</nav>
  <a class="logo" href="home.html">{svg("word", "", "Fadaa")}</a>
  <div class="tools"><form class="find" role="search" action="index.html"><button type="button" class="find-b">Search</button><input name="q" type="search" aria-label="Search" autocomplete="off" hidden></form><a href="profile.html">Log in</a></div>
  <button type="button" class="burger" aria-label="Menu" aria-expanded="false" aria-controls="nav"><i></i><i></i></button>
</header>
{main}
<script src="site.js?v={V}" defer></script>{"".join(f'{chr(10)}<script src="{f}?v={V}" defer></script>' for f in MAP) if cls == "is-map" else ""}
</body>
</html>
""")

TITLE = "Clean Gallery Space with wood flooring"
WHERE = "New York City, United States"
TEXT = ("My apartment is available from start on 112018. It's on the 6th floor, has large windows and wood flooring. "
        "The space is ideal for a small performance and can hold about 100 people.")
CTA = '<div class="pair"><a class="btn" href="host.html">Host a Fadaa</a><a class="btn is-dark" href="index.html">Explore Spaces</a></div>'

page("index.html", "Fadaa, Explore", f"""<main class="explore" data-mark='{svg("mark")}'>
  <div class="stage">
    <div id="map" aria-label="Map of spaces"></div>
    <div class="list" id="list" hidden></div>
    <div class="none" id="none" hidden><p>No results found for this location.</p><a class="btn" href="host.html">Post Fadaa</a></div>
    <div class="ways"><p class="by">View by <button type="button" data-by="list" aria-pressed="false">List</button> or <button type="button" data-by="map" aria-pressed="true">Map</button></p>
    <p class="turn"><button type="button" data-d="-1">← Previous</button> / <button type="button" data-d="1">Next →</button></p></div>
    <div class="zoom"><button type="button" data-z="1" aria-label="Zoom in">+</button><button type="button" data-z="-1" aria-label="Zoom out">–</button></div>
  </div>
  <aside class="panel" id="panel" aria-live="polite">
    <button type="button" class="close">Close</button>
    <p class="p-date">1.9.2018–9.10.2019</p>
    <h1>{TITLE}</h1>
    <p class="p-where">{WHERE}</p>
    <p class="p-text">{TEXT} <small>Posted by Jacob 7 hours ago</small></p>
    <button type="button" class="shot" aria-label="Next picture"><img src="img/space-1.webp" width="837" height="528" alt="Empty room with wood flooring and tall windows"></button>
    <p class="p-n">1 of 5</p>
    <a class="btn" href="post.html">View Post</a>
  </aside>
</main>""", "is-map", f'<link rel="stylesheet" href="lib/maplibre-gl.css">\n')

STEPS = ["A host posts an available space with a short description.",
         "Participants apply for the space with the submission of their proposal / outline of their idea.",
         "The host accepts a participant. Communication and agreements are made via email.",
         "The participant performs in the space and returns it to its original condition."]
CITIES = [("mexico", "Mexico"), ("berlin", "Berlin"), ("new-york", "New York"), ("qatar", "Qatar")]
page("home.html", "Fadaa, Spaces activated", f"""<main class="home">
  <section class="hero"><img src="img/home.webp" width="1435" height="920" alt="Empty white hall with a polished floor">
    <div><h1>Spaces activated</h1><p>Fadaa facilitates access to free spaces for art creation.</p>{CTA}</div></section>
  <section class="how" id="how"><h2>How it works</h2><ol>{"".join(f"<li><h3>Step {i + 1}</h3><p>{t}</p></li>" for i, t in enumerate(STEPS))}</ol>{CTA}</section>
  <section class="ready"><h2>Ready to find space for your event?</h2>
    <div class="cities">{"".join(f'<a href="index.html?city={k}" class="is-{k}"><img src="img/{k}.webp" alt="" loading="lazy"><span>{t}</span></a>' for k, t in CITIES)}</div>
    <p>Download Fadaa app</p></section>
  <footer><span>Contact</span><span>Legal Notice</span><span>Data Protection</span></footer>
</main>""")

fld = lambda t, ty="text", req=True: f'<label class="f"><span>{t}{"*" if req else ""}</span><input type="{ty}"{" required" if req else ""} autocomplete="off"></label>'
area = lambda t, h, req=False: f'<label class="f is-area" style="--h:{h}px"><span>{t}{"*" if req else ""}</span><textarea{" required" if req else ""}></textarea></label>'
DAYS = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
cal = "".join(f"<b>{d}</b>" for d in DAYS) + "".join(f'<button type="button" aria-pressed="false">{c * 4 + r}</button>' for r in range(1, 5) for c in range(7))
page("host.html", "Fadaa, Post Fadaa", f"""<main class="host"><form action="profile.html">
  <h1>Post Fadaa</h1>
  <p class="note">If you are an institution who would like our team to manage your Fadaa permanently, please reach out to our team and learn what is possible!</p>
  <p class="req">* indicates required fields</p>
  {fld("First Name")}{fld("Last Name")}{fld("Email", "email")}{fld("Languages Spoken", req=False)}{fld("Title of Fadaa")}{fld("Location of Fadaa")}
  <fieldset class="cal"><legend>Availability*</legend><div>{cal}</div></fieldset>
  {area("About the Fadaa", 200, True)}{area("About the Resources", 110)}{area("About the Neighborhood", 210)}{area("Describe Yourself. Fadaa is built on relationships. Help other people get to know you.", 180)}
  <p class="up">Upload images</p>
  <label class="drop"><input type="file" accept="image/*" multiple><span>Drag your files here!</span></label>
  <button class="btn is-dark">Submit</button>
</form></main>""", "is-yellow")

page("profile.html", "Fadaa, profile", f"""<main class="profile">
  <p class="small">Based in New York, United States<br>Member since May 2018</p>
  <h1>Anastasiia Raina</h1>
  <p class="mid">Multidisciplinary Artist, Writer and Designer</p>
  <p class="small">I am a multidisciplinary artist, writer and designer based in Providence, RI where I am currently an Assistant Professor–in–Residence in Graphic Design at RISD.</p>
  <div class="col"><button type="button" class="btn">Edit my Profile</button><button type="button" class="btn is-dark">Delete my Profile</button></div>
  <h2>My Fadaas:</h2>
  <p class="mid">1.9.2018–9.10.2019</p>
  <h2><a href="post.html">{TITLE}</a></h2>
  <p class="mid">{WHERE}</p>
  <p class="small">{TEXT.replace("My apartment", "My apartment")}<br><small>Posted by Anastasiia 7 hours ago</small></p>
  <div class="col"><a class="btn" href="host.html">Edit Fadaa</a><button type="button" class="btn is-dark">Delete Fadaa</button></div>
</main>""")

ABOUT = [("Mission", "FADAA creates transformative possibilities for creatives by connecting them to individual supporters of art."),
         ("Problem", "Resources are not the problem–access is the problem."),
         ("Solution", "Re-imagine space as a reusable resource–one that can be continuously offered, traded and animated."),
         ("Vision", "We envision a new economy based on sharing spaces. By connecting artists and FADAA patrons we increase connections, freedom and open societies. "
          "We cultivate environments where creativity thrives. Through FADAA, empty spaces around the world are reanimated by art and those who support them.")]
page("about.html", "Fadaa, About", f"""<main class="profile about">{"".join(f'<h2>{a}</h2><p class="mid">{b}</p>' for a, b in ABOUT)}{CTA}</main>""")

page("post.html", "Fadaa, " + TITLE, f"""<main class="post">
  <p class="bar"><span class="p-n">Image 1 of 5</span><span><button type="button" data-d="-1">← Previous</button> / <button type="button" data-d="1">Next →</button></span></p>
  <button type="button" class="shot" aria-label="Next picture"><img src="img/space-2.webp" alt="{TITLE}"></button>
  <div class="txt"><div><p class="mid">1.9.2018–9.10.2019</p><h1>{TITLE}</h1></div><div><p class="mid">{WHERE}</p><p class="small">{TEXT} <small>Posted by Jacob 7 hours ago</small></p></div></div>
</main>""")
print("fadaa: 6 pages")
