/* Furniture.com brand guidelines: one-time reveals, the dot-matrix mark, mark into icons, stories to tap through, campaign pieces to enlarge. */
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
    }, 900 + i * 2400)));
    frames.forEach(f => { if (f !== frames[last]) f.classList.remove("on"); f.style.zIndex = 0; });
  };
  site.querySelector(".fg-play").addEventListener("click", play);

  if (!still && "IntersectionObserver" in window) {
    site.classList.add("is-live");
    const io = new IntersectionObserver(es => es.filter(e => e.isIntersecting).forEach(({ target: t }) => {
      io.unobserve(t); if (t.matches(".fg-stage")) play(); else if (t.matches("[data-split]")) rise(t); else t.classList.add("on");
    }), { rootMargin: "100000px 0px -12% 0px" });
    $$(".fg-grid,.fg-fabs").forEach(g => [...g.children].forEach((c, i) => c.style.setProperty("--n", i % 10)));
    $$(".fg-title .fg-line").forEach((l, i) => l.style.setProperty("--n", i));
    const start = () => $$("[data-split],.fg-title,.fg-rule,.fg-card,.fg-stage").forEach(e => io.observe(e));
    Promise.race([document.fonts.load('500 40px "FG Axiforma"'), new Promise(r => setTimeout(r, 1500))]).then(start, start);
  }

  /* the mark in dots: written outward from its eye; near the pointer the dots swell */
  const c = site.querySelector(".fg-dots"), mark = new Path2D(c.dataset.mark);
  let x, W, H, pts = [], t0 = 0, raf = 0, on = false, mx = -999, my = -999, heat = 0, want = 0;
  const build = () => {
    const d = Math.min(devicePixelRatio || 1, 2); W = c.clientWidth; H = c.clientHeight; c.width = W * d; c.height = H * d;
    x = c.getContext("2d"); x.setTransform(d, 0, 0, d, 0, 0); pts = [];
    const small = W < 700, s = (small ? Math.min(W * .84, H * .62) : H * .84) / 270, ox = small ? W / 2 : W - H * .5 - W * .03, oy = small ? H * .38 : H / 2, g = small ? 8 : 12;
    for (let py = g / 2; py < H; py += g) for (let px = (W % g) / 2; px < W; px += g) {
      const u = (px - ox) / s + 214, v = (py - oy) / s + 204;
      x.save(); x.setTransform(1, 0, 0, 1, 0, 0); const inside = x.isPointInPath(mark, u, v, "evenodd"); x.restore();
      pts.push([px, py, inside, Math.hypot(u - 309, v - 213) / 250]);
    }
  };
  const ask = () => { raf = raf || requestAnimationFrame(paint); };
  const paint = now => {
    raf = 0; const t = still ? 20 : (now - t0) / 1000; heat += (want - heat) * .06; x.clearRect(0, 0, W, H); x.fillStyle = "#fff";
    for (const [px, py, inside, o] of pts) {
      const a = Math.min(1, Math.max(0, (t - .3 - o * 3) / 1.4)); if (!a) continue;
      const near = heat * Math.max(0, 1 - Math.hypot(px - mx, py - my) / 150);
      x.globalAlpha = a * (inside ? .95 : .2 + near * .5); x.beginPath(); x.arc(px, py, (inside ? (W < 700 ? 2.1 : 3.1) : .8) + near * 1.4, 0, 6.3); x.fill();
    }
    if (on && (t < 9 || Math.abs(want - heat) > .01)) ask();
  };
  build();
  new IntersectionObserver(es => { on = es[es.length - 1].isIntersecting; if (on) { t0 = t0 || performance.now(); ask(); } }, { threshold: .15 }).observe(c);
  new ResizeObserver(() => { if (c.clientWidth !== W || c.clientHeight !== H) { build(); if (t0) ask(); } }).observe(c);
  if (!still && matchMedia("(hover: hover)").matches) {
    c.parentElement.addEventListener("pointermove", e => { const b = c.getBoundingClientRect(); mx = e.clientX - b.left; my = e.clientY - b.top; want = 1; ask(); });
    c.parentElement.addEventListener("pointerleave", () => { want = 0; ask(); });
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
