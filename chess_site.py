"""chess.irl: the website prototype, prototypes/chess-irl/. One page: the large piece, the poster of №4, a game of chess, nights, RSVP.

    python3 chess_site.py        # writes prototypes/chess-irl/index.html (site.css, site.js and mesh.js beside it are written by hand)

Title and number are the poster's outlines, the pieces the ones of the series (chess_guide.py). Facts about the nights are from the
Resident Advisor listings of chess.irl #4 (ra.co/events/2586720) and Chess.irl X Stop1 (ra.co/events/2552212). The form sends nothing.
"""
import json, os, chess_guide as g
HERE = os.path.dirname(os.path.abspath(__file__))
D = {"title": g.A["title"], "no": g.A["no"], "pieces": g.PIECES}
V = int(max(os.path.getmtime(os.path.join(HERE, "prototypes/chess-irl", f)) for f in ("site.css", "site.js", "mesh.js")))      # new address when they change, so no browser keeps an old game
night = lambda cls, pcs, head, line, L, foot: (f'<article class="night {cls}"><canvas></canvas>{"".join(f"<i class={chr(34)}pc{chr(34)} data-p={chr(34)}{p}{chr(34)} data-c={chr(34)}{c}{chr(34)}></i>" for p, c in pcs)}<div class="tx"><h3>{head}</h3><p class="line">{line}</p>'
    + '<ul>' + "".join(f"<li>{'<em>'+b+'</em> ' if b else ''}{a}</li>" for a, b in L) + f"</ul><p>{foot}</p></div></article>")
HTML = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>chess.irl</title><meta name="robots" content="noindex">
<link rel="stylesheet" href="site.css?v={V}"></head><body>
<header><a href="#top">chess.irl</a><nav><a href="#nights">Nights</a><a href="#play">Play</a><a href="#rsvp">RSVP</a><button type="button" id="sound" aria-pressed="false">Sound</button></nav></header>
<main>
<section id="open" data-until="2026-12-06T06:00-05:00" data-ink="#3c3c30" aria-hidden="true" hidden></section>
<section id="top" data-ink="#3c3c30"><h1 class="vh">chess.irl №4, a night of chess and deep listening</h1><svg class="hero" role="img" aria-label="CHESS.IRL №4, the letters changing color from square to square"></svg><i class="pc" data-p="queen" data-c="beige"></i>
<div class="vh">12/05/2026 at 7 PM. Live music by Anya Tran and Daren Ho. DJ sets by Iggy Nuclear and Sofiya V. RSVP for the address, Greenpoint, Brooklyn.</div></section>
<section id="play" data-ink="#171f5c"><div class="side"><h2 class="vh">Play</h2><p class="vh" id="say" role="status">White to move</p><button type="button" id="new">New game</button></div><div id="board" role="group" aria-label="Chessboard, you play white"></div></section>
<section id="nights" data-ink="#f1f2ff"><h2 class="vh">Nights</h2>
{night("n4", [("queen", "glow")], "<span>№4</span> 12/05/2026 <em>at</em> 7 PM", "A little chess, a little séance", [("Anya Tran", "Theremin"), ("Daren Ho", "Electronics"), ("Iggy Nuclear", "DJ set"), ("Sofiya V", "DJ set")], "Greenpoint, Brooklyn")}
{night("s1", [("king", "violet"), ("queen", "violet")], "<span>× Stop1</span> 10/21/2026 <em>at</em> 7 PM", "Takes two to tango", [(n, "") for n in ("Amelia Holt", "Sofiya V", "Kettle", "Rila", "Iggy Nuclear", "Conduit")], "Honey’s<br>93 Scott Avenue, Brooklyn<br><em>Chess and dancing, 21+</em>")}
</section>
<section id="rsvp" data-ink="#ffffff"><canvas></canvas><i class="pc" data-p="knight" data-c="ice"></i>
<form novalidate><h2>RSVP <em>for the address</em></h2><label><span>Name</span><input name="name" autocomplete="off" required></label><label><span>Email</span><input name="email" type="email" autocomplete="off" required></label><button>RSVP</button><p role="status"></p></form>
<p class="foot">12/05/2026 <em>at</em> 7 PM<br>Greenpoint, Brooklyn<br>All levels welcome<br>Limited capacity</p></section>
</main><script type="application/json" id="d">{json.dumps(D, separators=(",", ":"))}</script><script src="mesh.js?v={V}"></script><script src="site.js?v={V}"></script></body></html>
"""
if __name__ == "__main__": open(os.path.join(HERE, "prototypes/chess-irl/index.html"), "w").write(HTML)
