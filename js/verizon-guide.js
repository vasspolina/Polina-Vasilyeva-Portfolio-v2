/* Verizon design guidelines: one-time reveals, the dot-matrix checkmark, the network graphic, placement. */
(() => {
  const site = document.querySelector(".vg-dots")?.closest(".vg-site"); // the design guidelines, not the other Verizon sections
  if (!site) return;
  const $$ = (s, r = site) => [...r.querySelectorAll(s)];
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---- headlines and text rise line by line out of a mask ---- */
  // Words are measured where they wrap, grouped into lines, and put back as plain text once they
  // have arrived, so the copy reflows normally afterwards.
  const rise = el => {
    const text = el.textContent, words = text.trim().split(/[ \t\n\r]+/);
    el.innerHTML = "";
    const spans = words.map(w => { const s = document.createElement("span"); s.style.display = "inline-block"; s.textContent = w; el.append(s, " "); return s; });
    const lines = []; let top = null;
    spans.forEach(s => { if (top === null || Math.abs(s.offsetTop - top) > 4) { lines.push([]); top = s.offsetTop; } lines[lines.length - 1].push(s.textContent); });
    el.setAttribute("aria-label", text);
    el.innerHTML = "";
    lines.forEach((l, i) => {
      const o = document.createElement("span"), n = document.createElement("span");
      o.className = "vg-line"; o.style.setProperty("--n", i); o.setAttribute("aria-hidden", "true");
      n.textContent = l.join(" "); n.style.whiteSpace = "nowrap"; o.append(n); el.append(o);
    });
    el.classList.add("is-cut");
    el.getBoundingClientRect(); // start from below the mask
    el.classList.add("on");
    setTimeout(() => { el.textContent = text; el.removeAttribute("aria-label"); }, 1200 + lines.length * 90);
  };

  if (!still && "IntersectionObserver" in window) {
    site.classList.add("is-live");
    const go = el => {
      if (el.matches("[data-split]")) return rise(el);
      if (el.matches("[data-lines]")) $$(".vg-line", el).forEach((l, i) => { l.style.setProperty("--n", i); l.classList.add("is-go"); });
      el.classList.add("on");
    };
    const io = new IntersectionObserver(es => {
      es.filter(e => e.isIntersecting).forEach(e => { io.unobserve(e.target); go(e.target); });
    }, { rootMargin: "100000px 0px -12% 0px" }); // the tall top margin also reveals pieces a fast scroll jumps past
    $$(".vg-grid,.vg-sws").forEach(g => [...g.children].forEach((c, i) => c.style.setProperty("--n", i % 4)));
    $$(".vg-title,.vg-cover").forEach((t, k) => $$(".vg-line", t).forEach((l, i) => l.style.setProperty("--n", k * 5 + i)));
    const start = () => $$("[data-split],[data-lines],.vg-title,.vg-cover,.vg-rule,.vg-card,.vg-draw,.vg-versus,.vg-sws,.vg-bar").forEach(e => io.observe(e));
    // lines are measured in the real typeface
    (document.fonts ? Promise.race([Promise.all([document.fonts.load('700 40px "VZ NHG"'), document.fonts.load('400 20px "VZ NHG"')]), new Promise(r => setTimeout(r, 1500))]) : Promise.resolve()).then(start, start);
  }

  // the .com page: a click sends the diagrid through again
  $$(".vg-web button").forEach(b => b.addEventListener("click", () => {
    const w = b.closest(".vg-web"); w.classList.add("is-again"); w.getBoundingClientRect(); w.classList.remove("is-again");
  }));

  const fit = c => {
    const d = Math.min(devicePixelRatio || 1, 2), w = c.clientWidth, h = c.clientHeight;
    c.width = Math.round(w * d); c.height = Math.round(h * d);
    const x = c.getContext("2d"); x.setTransform(d, 0, 0, d, 0, 0);
    return [x, w, h];
  };
  const seen = (el, fn, opt) => new IntersectionObserver(es => fn(es[es.length - 1].isIntersecting), opt).observe(el);

  /* ---- the dot-matrix checkmark ---- */
  // The mark is written in the order a hand would: down the short stroke, then up the long one.
  // Afterwards the field rests, and only the dots near the pointer answer.
  const dots = site.querySelector(".vg-dots");
  {
    const mark = new Path2D("M0 283H88L176 472 396 0H484L220 567H132Z");
    let x, W, H, pts = [], t0 = 0, raf = 0, on = false, mx = -999, my = -999, heat = 0, want = 0;
    const build = () => {
      [x, W, H] = fit(dots); pts = [];
      const s = Math.min(H * .86 / 567, W * .86 / 484), ox = W / 2 - 242 * s, oy = H / 2 - 283 * s;
      const gx = W < 600 ? 8 : 11, gy = W < 600 ? 13 : 18;
      for (let j = 0, y = gy / 2; y < H; y += gy, j++) for (let px = (W % gx) / 2; px < W; px += gx) {
        const u = (px - ox) / s, v = (y - oy) / s;
        x.save(); x.setTransform(1, 0, 0, 1, 0, 0);
        const inside = x.isPointInPath(mark, u, v); x.restore();
        const short = u < 176 ? (v - 283) / 284 * .3 : .3 + (567 - v) / 567 * .7;
        pts.push([px, y, inside, inside ? Math.max(0, short) : Math.hypot(px - W / 2, y - H / 2) / Math.hypot(W, H)]);
      }
    };
    const paint = now => {
      raf = 0;
      const t = still ? 9 : (now - t0) / 1000;
      heat += (want - heat) * .14;
      x.clearRect(0, 0, W, H);
      for (const [px, y, inside, ord] of pts) {
        let a = Math.min(1, Math.max(0, (t - (inside ? .25 + ord * 1.3 : ord * 1.4)) / .5));
        if (!a) continue;
        const d = Math.hypot(px - mx, y - my), near = heat * Math.max(0, 1 - d / 150), r = (inside ? 1.55 : .8) + near * 1.5;
        x.globalAlpha = a * (inside ? .92 : .26 + near * .5);
        x.fillStyle = inside ? "#e00" : "#fff";
        x.beginPath(); x.arc(px, y, r, 0, 6.3); x.fill();
      }
      if (on && (t < 2.4 || Math.abs(want - heat) > .01)) ask();
    };
    const ask = () => { raf = raf || requestAnimationFrame(paint); };
    build();
    seen(dots, v => { on = v; if (v) { t0 = t0 || performance.now(); ask(); } }, { threshold: .15 });
    new ResizeObserver(() => { if (dots.clientWidth !== W || dots.clientHeight !== H) { build(); if (t0) ask(); } }).observe(dots);
    if (!still && matchMedia("(hover: hover)").matches) {
      const hero = dots.parentElement;
      hero.addEventListener("pointermove", e => { const b = dots.getBoundingClientRect(); mx = e.clientX - b.left; my = e.clientY - b.top; want = 1; ask(); });
      hero.addEventListener("pointerleave", () => { want = 0; ask(); });
    }
  }

  /* ---- the network graphic: signals travelling along diagrid lines ---- */
  $$(".vg-net").forEach((c, n) => {
    let x, W, H, L = [], on = false, raf = 0, last = 0, seed = 7 + n * 31;
    const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    const build = () => {
      [x, W, H] = fit(c); L = [];
      const step = H / 3.4, dx = step * 2 * .4656, sl = .4656, len = H / Math.cos(Math.atan(sl));
      for (let k = -4; k * dx < W + H; k++) for (const sg of [1, -1]) if (rnd() > .42) {
        const b = k * dx + dx * .3; // where the line meets the bottom edge
        L.push({ x0: b, y0: H, x1: b + sg * H * sl, y1: 0, len });
      }
      for (let y = step * .55; y < H; y += step) L.push({ x0: 0, y0: y, x1: W, y1: y, len: W });
      L.forEach(l => { l.p = rnd() * 1.6; l.size = .45 + rnd() * .75; l.v = (10 + rnd() * 26) / l.len; if (rnd() > .5) [l.x0, l.y0, l.x1, l.y1] = [l.x1, l.y1, l.x0, l.y0]; });
    };
    const paint = now => {
      raf = 0;
      const dt = Math.min(.05, (now - last) / 1000); last = now;
      x.clearRect(0, 0, W, H); x.strokeStyle = "rgba(255,255,255,.85)"; x.lineWidth = 1;
      for (const l of L) {
        if (!still) { l.p += l.v * dt; if (l.p - l.size > 1) l.p = 0; }
        const a = Math.max(0, l.p - l.size), b = Math.min(1, l.p);
        if (b <= a) continue;
        x.beginPath(); x.moveTo(l.x0 + (l.x1 - l.x0) * a, l.y0 + (l.y1 - l.y0) * a); x.lineTo(l.x0 + (l.x1 - l.x0) * b, l.y0 + (l.y1 - l.y0) * b); x.stroke();
      }
      if (on && !still) raf = requestAnimationFrame(paint);
    };
    build(); requestAnimationFrame(paint);
    seen(c, v => { on = v; if (v && !raf) { last = performance.now(); raf = requestAnimationFrame(paint); } });
    new ResizeObserver(() => { if (c.clientWidth !== W || c.clientHeight !== H) { build(); if (!raf) raf = requestAnimationFrame(paint); } }).observe(c);
  });

  /* ---- placement ---- */
  const place = site.querySelector(".vg-place");
  $$(".vg-spot", place).forEach((b, _, all) => b.addEventListener("click", () => {
    place.dataset.pos = b.dataset.to;
    all.forEach(o => o.setAttribute("aria-pressed", o === b));
  }));

  /* ---- sliced corners ---- */
  // Each shows itself once when it is reached; after that it answers the pointer, a tap or the keyboard.
  const once = (el, fn) => { const o = new IntersectionObserver(es => { if (es.some(e => e.isIntersecting)) { o.disconnect(); fn(); } }, { threshold: .5 }); o.observe(el); };
  const touch = matchMedia("(hover: none)").matches;
  $$(".vg-slice").forEach(b => {
    let shown = false;
    if (!still) once(b, () => setTimeout(() => { if (shown) return; b.classList.add("is-cut"); setTimeout(() => { if (!shown) b.classList.remove("is-cut"); }, 2000); }, 1500));
    b.addEventListener("pointerenter", () => { shown = true; if (!touch) b.classList.remove("is-cut"); });
    b.addEventListener("click", () => { if (touch) { shown = true; b.classList.toggle("is-cut"); } });
  });

  /* ---- the plans page: the drawn hand picks the last card, a real pointer takes over ---- */
  $$(".vg-lap").forEach(lap => {
    const plans = $$(".vg-plan", lap), scr = lap.querySelector(".vg-scr"), last = plans[plans.length - 1];
    let used = false;
    const pick = p => plans.forEach(q => q.classList.toggle("is-on", q === p));
    const hold = v => { if (v) { used = true; lap.classList.remove("is-wait"); } lap.classList.toggle("is-held", v); };
    if (!still) {
      pick(null); lap.classList.add("is-wait");
      once(lap, () => setTimeout(() => { if (used) return; lap.classList.remove("is-wait"); setTimeout(() => { if (!used) pick(last); }, 800); }, 900));
    }
    scr.addEventListener("pointerenter", e => { if (e.pointerType === "mouse") hold(true); });
    scr.addEventListener("pointerover", e => { if (e.pointerType === "mouse") pick(e.target.closest(".vg-plan")); });
    scr.addEventListener("pointerleave", e => { if (e.pointerType === "mouse") { hold(false); pick(last); } });
    plans.forEach(p => {
      p.addEventListener("click", () => { hold(true); pick(p); });
      p.addEventListener("focus", () => { if (p.matches(":focus-visible")) { hold(true); pick(p); } });
      p.addEventListener("blur", () => { if (!scr.matches(":hover")) { hold(false); pick(last); } });
    });
  });
})();
