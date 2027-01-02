/* Furniture.com brand guidelines: one-time reveals, mark into icons, stories to tap through, campaign pieces to enlarge. */
(() => {
  const site = document.querySelector(".fg-site");
  if (!site) return;
  const $$ = (s, r = site) => [...r.querySelectorAll(s)];
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches;

  // Headlines are cut where they wrap, rise out of a mask, then go back to plain text so they reflow.
  const rise = el => {
    const text = el.textContent; el.innerHTML = "";
    const spans = text.trim().split(/\s+/).map(w => { const s = document.createElement("span"); s.style.display = "inline-block"; s.textContent = w; el.append(s, " "); return s; });
    const lines = []; let top = null;
    spans.forEach(s => { if (top === null || Math.abs(s.offsetTop - top) > 4) { lines.push([]); top = s.offsetTop; } lines[lines.length - 1].push(s.textContent); });
    el.innerHTML = "";
    lines.forEach((l, i) => { const o = document.createElement("span"), n = document.createElement("span"); o.className = "fg-line"; o.style.setProperty("--n", i); n.textContent = l.join(" ") + " "; n.style.whiteSpace = "nowrap"; o.append(n); el.append(o); });
    el.getBoundingClientRect(); el.classList.add("on");
    setTimeout(() => { el.textContent = text; }, 2600 + lines.length * 180);
  };

  /* mark into icons, played once when reached and again on request */
  const frames = $$(".fg-morph .fg-f"), last = frames.length - 1; let timers = [];
  const play = () => {
    timers.forEach(clearTimeout); timers = [];
    const order = [...frames.slice(0, last), frames[last]];
    order.forEach((f, i) => timers.push(setTimeout(() => {
      f.style.transition = "none"; f.classList.remove("on"); f.style.zIndex = i + 1; f.getBoundingClientRect(); f.style.transition = ""; f.classList.add("on");
    }, i * 2400)));
    frames.forEach(f => { if (f !== frames[last]) f.classList.remove("on"); f.style.zIndex = 0; });
  };
  site.querySelector(".fg-morph").addEventListener("click", play);

  if (!still && "IntersectionObserver" in window) {
    site.classList.add("is-live");
    const io = new IntersectionObserver(es => es.filter(e => e.isIntersecting).forEach(({ target: t }) => {
      io.unobserve(t); if (t.matches(".fg-stage")) play(); else if (t.matches("[data-split]")) rise(t); else t.classList.add("on");
    }), { rootMargin: "100000px 0px -12% 0px" });
    $$(".fg-grid,.fg-fabs").forEach(g => [...g.children].forEach((c, i) => c.style.setProperty("--n", i % 10)));
    $$(".fg-title .fg-line").forEach((l, i) => l.style.setProperty("--n", i));
    const start = () => $$("[data-split],.fg-title,.fg-card,.fg-stage").forEach(e => io.observe(e));
    Promise.race([document.fonts.load('500 40px "FG Axiforma"'), new Promise(r => setTimeout(r, 1500))]).then(start, start);
  }

  $$(".fg-disc").forEach(b => b.addEventListener("click", () => b.setAttribute("aria-pressed", b.getAttribute("aria-pressed") !== "true")));

  /* social stories: swipe, tap the screen, use the dots or the arrow keys */
  document.querySelectorAll(".fw-story").forEach(st => {
    const s = st.querySelector(".fw-screen"), dots = [...st.querySelectorAll(".fw-dots button")], n = dots.length; let at = 0;
    const go = i => s.scrollTo({ left: ((i + n) % n) * s.clientWidth, behavior: still ? "auto" : "smooth" });
    s.addEventListener("scroll", () => { const i = Math.round(s.scrollLeft / s.clientWidth); if (i === at) return; at = i; dots.forEach((d, k) => k === i ? d.setAttribute("aria-current", "true") : d.removeAttribute("aria-current")); }, { passive: true });
    s.addEventListener("click", () => go(at + 1));
    s.addEventListener("keydown", e => { const d = { ArrowRight: 1, ArrowLeft: -1, Enter: 1, " ": 1 }[e.key]; if (d) { e.preventDefault(); go(at + d); } });
    dots.forEach((d, i) => d.addEventListener("click", () => go(i)));
  });

  /* campaign pieces open large; arrow keys move between them, a click closes */
  const big = document.querySelector(".fw-big"), all = [...document.querySelectorAll(".fw-promo")]; let cur = 0;
  if (big) {
    const pic = big.querySelector("img"), show = i => { cur = (i + all.length) % all.length; pic.src = all[cur].dataset.full; pic.alt = all[cur].querySelector("img").alt; };
    all.forEach((b, i) => b.addEventListener("click", () => { show(i); big.showModal(); }));
    big.addEventListener("click", () => big.close());
    big.addEventListener("keydown", e => { const d = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (d) { e.preventDefault(); show(cur + d); } });
  }
})();
