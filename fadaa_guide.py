"""Fadaa brand guidelines: a live section on the project page. The marks are the original vectors (fadaa_shapes.py), the
type is Roboto, and every line of text comes from the portfolio slides. Interaction: js/fadaa-guide.js.

    import fadaa_guide; fadaa_guide.html("../", VER)
"""
import json, os
S = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fadaa_shapes.json")))
GROUNDS = [("#EBE3CE", "#231F20"), ("#FEEA51", "#231F20"), ("#231F20", "#FEEA51"), ("#FFFFFF", "#231F20")]
STRATEGY = [("Problem", "Resources are not the problem–access is the problem."),
            ("Solution", "Re-imagine space as a reusable resource–one that can be continuously offered, traded and animated."),
            ("Mission", "FADAA creates transformative possibilities for creatives by connecting them to individual supporters of art."),
            ("Vision", "We envision a new economy based on sharing spaces. By connecting artists and FADAA patrons we increase connections, freedom and open societies. "
             "We cultivate environments where creativity thrives. Through FADAA, empty spaces around the world are reanimated by art and those who support them.")]
GLYPHS = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"

def mark(k, label=""):
    a = f'role="img" aria-label="{label}"' if label else 'aria-hidden="true"'
    return f'<svg class="fd-{k}" viewBox="0 0 {S[k]["w"]} {S[k]["h"]}" {a}><path fill="currentColor" d="{S[k]["d"]}"/></svg>'

def html(r, ver):
    sw = "".join(f'<button type="button" style="--g:{g};--i:{i}" data-g="{g}" data-i="{i}" aria-pressed="{"true" if n == 0 else "false"}">{g}</button>' for n, (g, i) in enumerate(GROUNDS))
    st = "".join(f"<div><h3>{a}</h3><p>{b}</p></div>" for a, b in STRATEGY)
    gl = "".join(f"<span>{g}</span>" for g in GLYPHS)
    ed = 'contenteditable="plaintext-only" spellcheck="false" role="textbox"'
    return f"""<section class="sec fd" aria-label="Fadaa brand guidelines"><link rel="stylesheet" href="{r}css/fadaa-guide.css?v={ver}">
<h2 class="sec-h">Brand guidelines</h2>
<div class="fd-book">
<div class="fd-stage">{mark("word", "Fadaa wordmark")}</div>
<div class="fd-sw" role="group" aria-label="Ground">{sw}</div>
<div class="fd-signs"><p>Contemporary logogram inspired by Arabic script</p><div class="fd-disc">{mark("script", "Fadaa in Arabic script")}</div><div class="fd-disc">{mark("mark", "The Fadaa logogram")}</div></div>
<div class="fd-type"><p class="fd-bold" {ed} aria-label="Roboto Medium, type to try it">Spaces activated</p>
<p class="fd-reg" {ed} aria-label="Roboto Regular, type to try it">Fadaa facilitates access to free spaces for art creation.</p>
<div class="fd-gl" aria-hidden="true"><p>{gl}</p><p>{gl}</p></div><p class="fd-n"><span>Roboto Medium</span><span>Roboto Regular</span></p></div>
<div class="fd-strat">{st}</div>
</div><script src="{r}js/fadaa-guide.js?v={ver}" defer></script></section>"""
