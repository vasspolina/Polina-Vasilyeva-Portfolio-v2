"""alexanderwang vault: brand guidelines for the 72-hour archive sale, live on the project page under its website.

One rule carries it: closed is black, open is white. Every word and price is the vault website's own.
Interaction: js/aw-vault.js. The section is complete without it.
"""
def clock(t):
    return '<span class="va-t" role="img" aria-label="' + t + '">' + "".join("<i>:</i>" if c == ":" else f"<b>{c}</b>" for c in t) + "</span>"

def html(r, ver):
    mark = '<span class="va-mark"><span>alexanderwang</span> <span>vault</span></span>'
    color = lambda h: f'<button type="button" class="va-c" data-hex="{h}" aria-label="Copy {h}">{h}</button>'
    lines = lambda *a: "".join(f'<span class="va-ln"><span>{x}</span></span>' for x in a)
    states = (("soon", "vault opens in"), ("open", "vault is open"), ("last", "the vault closes in"))
    tabs = "".join(f'<button type="button" data-s="{k}" aria-pressed="{"true" if k == "open" else "false"}">{t}</button>' for k, t in states)
    prices = "".join(f"<li><span>{n}</span><s>{a}</s><b>{b}</b></li>" for n, a, b in (
        ("ss17 tailored wool blazer", "$1,495", "$374"), ("fw18 leather moto jacket", "$2,295", "$574"),
        ("ss17 long shirt jacket", "$695", "$174"), ("ss19 layered denim jacket", "$895", "$224")))
    return f"""<section class="sec va" aria-label="alexanderwang vault brand guidelines"><link rel="stylesheet" href="{r}css/aw-vault.css?v={ver}">
<h2 class="sec-h">Vault brand guidelines</h2>
<div class="va-book">
<div class="va-logo"><div class="is-k">{mark}{color("#000000")}</div><div class="is-w">{mark}{color("#FFFFFF")}</div></div>
<div class="va-event" data-s="open"><h3>Sale event</h3>
  <div class="va-stage">
    <p class="va-s" data-s="soon">{lines("vault opens in", clock("00:00:09"))}</p>
    <p class="va-s" data-s="open">{lines("vault is open", "archive sale", "login to shop")}</p>
    <p class="va-s" data-s="last">{lines("the vault closes in", clock("71:59:59"))}</p>
  </div>
  <div class="va-tabs" role="group" aria-label="Sale event">{tabs}</div></div>
<div class="va-type is-k"><h3>Type</h3><p class="va-fig" aria-label="Figures and signs">0123456789<br>$ % : ( ) +</p><p class="va-face">AW Chinatown Grotesque, Bold</p></div>
<div class="va-price is-w"><h3>Price</h3><p class="va-off">75% off</p><ul>{prices}</ul>
  <p class="va-tags"><span class="is-line">last one</span><span class="is-line">3 left</span><span>sold out</span></p></div>
<div class="va-fmt"><h3 class="vh">Digital</h3>
  <div class="is-w"><div class="va-story is-k"><p class="va-step"><span>vault is open</span><span>archive sale</span><span>login to shop</span></p>{mark}</div><div class="va-post is-k"><p class="va-big">75% off</p>{mark}</div></div>
  <div class="is-k"><div class="va-post is-w"><p class="va-big">72 hours</p>{mark}</div><div class="va-story is-w"><p class="va-step is-clock"><span>the vault closes in</span>{clock("71:59:59")}</p>{mark}</div></div></div>
</div><script src="{r}js/aw-vault.js?v={ver}" defer></script></section>"""
