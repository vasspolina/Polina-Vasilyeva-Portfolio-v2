/* The infographics draw themselves once, when they come into view. After that, point at, tap or tab to a shape
   or its figure to single it out: its pair stays, the rest fades back. The cost of a building also redraws to true
   scale when one of its parts is chosen. Loaded by the project page. */
(() => {
  const box = document.querySelector(".ig");
  if (!box) return;
  const still = matchMedia("(prefers-reduced-motion:reduce)").matches || !("IntersectionObserver" in window);
  const $ = (s, el) => el.querySelector(s), $$ = (s, el) => [...el.querySelectorAll(s)];
  box.classList.add("ig-js");

  /* ---- draw once: frame(0 to 1) while running, always ending on frame(1) ---- */
  const intro = (fig, T, frame = () => {}) => {
    let done = false, raf = 0;
    const finish = () => {
      if (done) return; done = true;
      cancelAnimationFrame(raf); frame(1); fig.classList.add("is-in", "is-done");
    };
    fig.classList.add("is-live");
    if (still) { finish(); return finish; }
    frame(0);
    const io = new IntersectionObserver(es => {
      if (!es.some(e => e.isIntersecting)) return;
      io.disconnect(); if (done) return;
      fig.classList.add("is-in");
      const t0 = performance.now(), step = t => {
        if (done) return;
        const p = Math.min(1, Math.max(0, (t - t0) / T));
        if (p === 1) return finish();
        frame(p < .5 ? 4 * p ** 3 : 1 - (2 - 2 * p) ** 3 / 2); raf = requestAnimationFrame(step);
      };
      raf = requestAnimationFrame(step);
      setTimeout(finish, T + 400); // settles even when the browser holds frames back
    }, { threshold: .35 });
    io.observe(fig);
    return finish;
  };

  /* ---- single one out. parts: {i, el, key, zone}: el fades, key is the button, zone takes the pointer ---- */
  const link = (fig, parts, finish, { stage, hit, covers = (on, i) => on === i, after = () => {}, hold = false } = {}) => {
    let hover = null, pinned = null, t = 0;
    const show = () => {
      const on = hold && pinned !== null ? pinned : hover ?? pinned; // hold: shapes move under the pointer, so the choice stays
      fig.classList.toggle("has-on", on !== null);
      parts.forEach(p => {
        p.el.classList.add("ig-part"); p.el.classList.toggle("is-on", on !== null && covers(on, p.i));
        if (p.key) p.key.setAttribute("aria-pressed", p.i === pinned);
      });
      after(on, pinned);
    };
    const point = i => { clearTimeout(t); finish(); if (i !== hover) { hover = i; show(); } };
    const leave = () => { clearTimeout(t); t = setTimeout(() => { hover = null; show(); }, 70); }; // long enough to cross a gap
    const pin = i => { pinned = pinned === i ? null : i; if (pinned === null) hover = null; show(); };
    parts.forEach(({ i, key, zone }) => {
      if (zone) {
        zone.classList.add("ig-zone");
        zone.addEventListener("pointerenter", e => { if (e.pointerType !== "touch") point(i); });
        zone.addEventListener("pointerleave", leave);
        zone.addEventListener("click", () => { finish(); pin(i); });
      }
      if (key) {
        key.tabIndex = 0; key.setAttribute("role", "button");
        key.addEventListener("focus", () => { if (!key.matches(":focus-visible")) return; if (hold && pinned !== null) pinned = i; point(i); show(); });
        key.addEventListener("blur", leave);
        key.addEventListener("keydown", e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); clearTimeout(t); hover = null; pin(i); } });
      }
    });
    if (stage) {
      stage.addEventListener("pointermove", e => { if (e.pointerType !== "touch") { const i = hit(e); stage.style.cursor = i === null ? "" : "pointer"; point(i); } });
      stage.addEventListener("pointerleave", leave);
      stage.addEventListener("click", e => { const i = hit(e); finish(); if (i !== null) pin(i); });
    }
    fig.addEventListener("keydown", e => { if (e.key === "Escape") { hover = pinned = null; show(); } });
    document.addEventListener("click", e => {
      if (pinned === null) return;
      const at = e.composedPath();
      if (!at.includes(stage) && !parts.some(p => p.zone && at.includes(p.zone))) { pinned = null; show(); }
    });
    show();
  };

  /* ---- slices: swept in by angle, and pointed at by angle ---- */
  const sweep = (arcs, pt, s) => arcs.forEach(({ el, a0, a1, r, d }) => {
    const b = Math.min(a1, s);
    el.setAttribute("d", b <= a0 ? "" : b >= a1 ? d : `M0 0L${pt(a0, r)}A${r} ${r} 0 ${+(b - a0 > 180)} 1 ${pt(b, r)}Z`);
  });
  const slices = (els, vals, unit, radii) => {
    let at = 0;
    return els.map((el, n) => { const a0 = at; at += vals[n] * unit; return { el, a0, a1: at, r: radii[n], d: el.getAttribute("d") }; });
  };
  const at = (svg, e) => new DOMPoint(e.clientX, e.clientY).matrixTransform(svg.getScreenCTM().inverse());
  const xy = (x, y) => `${x.toFixed(2)} ${y.toFixed(2)}`, rad = a => a * Math.PI / 180;

  const make = {
    time(fig) {
      const svg = $("svg", fig), els = $$("path[data-i]", svg), keys = $$(".ig-k[data-i]", fig);
      if (!els.length) return;
      const total = $("b", keys.find(k => k.dataset.i === "in")), full = total.textContent;
      const arcs = slices(els, els.map(e => +e.dataset.v), 3.6, els.map(() => 100));
      const pt = (a, r) => xy(r * Math.sin(rad(a)), -r * Math.cos(rad(a)));
      const finish = intro(fig, 1500, p => {
        const s = p * 360, v = Math.max(0, s - arcs[0].a1) / 3.6;
        sweep(arcs, pt, s);
        arcs.forEach(a => keys.find(k => k.dataset.i === a.el.dataset.i).classList.toggle("is-wait", s <= a.a0));
        total.textContent = p === 1 ? full : Math.min(parseFloat(full), v).toFixed(1) + "%"; // the Indoor total adds up
        total.parentElement.classList.toggle("is-wait", v <= 0);
      });
      link(fig, [...els.map(el => ({ i: el.dataset.i, el })), ...keys.map(k => ({ i: k.dataset.i, el: k, key: k, zone: k }))], finish, {
        stage: svg,
        hit: e => { const p = at(svg, e); if (Math.hypot(p.x, p.y) > 109) return null;
          const a = (Math.atan2(p.x, -p.y) * 180 / Math.PI + 360) % 360; return (arcs.find(s => a < s.a1) || arcs[arcs.length - 1]).el.dataset.i; },
        covers: (on, i) => i === on || (on === "in" && i !== "0") // Indoor stands for every slice but Outdoor
      });
    },

    culture(fig) {
      const svg = $(".ig-fan", fig), els = $$("path", svg), keys = $$(".ig-k", fig);
      const arcs = slices(els, keys.map(k => parseFloat($("b", k).textContent)), 1.8, [307, 374, 442]);
      const pt = (a, r) => xy(-r * Math.cos(rad(a)), -r * Math.sin(rad(a)));
      const finish = intro(fig, 1300, p => { sweep(arcs, pt, p * 180); keys.forEach((k, n) => k.classList.toggle("is-wait", p * 180 <= arcs[n].a0)); });
      link(fig, [...els.map((el, i) => ({ i, el })), ...keys.map((k, i) => ({ i, el: k, key: k, zone: k }))], finish, {
        stage: svg,
        hit: e => { const p = at(svg, e), a = Math.atan2(-p.y, -p.x) * 180 / Math.PI; if (a < 0) return null;
          const n = arcs.findIndex(s => a <= s.a1 + .01); return n < 0 || Math.hypot(p.x, p.y) > arcs[n].r ? null : n; }
      });
    },

    building(fig) {
      // The book draws the small parts wider than they are. The whole cost fills in at true scale, then opens into the
      // book's drawing. Choosing a part takes it back to true scale; choosing it again, Escape or a click away returns.
      const cols = $$(".ig-col", fig), top = $(".ig-top .ig-k", fig), keys = cols.map(c => $(".ig-k", c));
      const vals = keys.map(k => parseFloat($("b", k).textContent)), drawn = cols.reduce((s, c) => s + +c.style.getPropertyValue("--w"), 0);
      const sum = vals.reduce((a, b) => a + b, 0);
      cols.forEach((c, n) => { c.style.setProperty("--d", n * 90 + "ms"); c.style.setProperty("--t", (vals[n] / sum * drawn).toFixed(2)); });
      let wait = 0;
      const finish = intro(fig, 2400, p => fig.classList.toggle("is-fill", p < .5));
      link(fig, [{ i: "top", el: top, key: top, zone: top },
        ...cols.flatMap((c, i) => [{ i, el: $("i", c), zone: c }, { i, el: keys[i], key: keys[i] }])], finish,
        { hold: true, after: (on, pinned) => {
          fig.classList.toggle("is-strip", on === "top"); // 0.05% is the strip on the Facilities bar
          fig.classList.toggle("is-scale", pinned !== null);
          clearTimeout(wait);
          // at true scale the narrow bars have no room for every figure: only the chosen one stays, next to People
          const tight = () => keys.forEach((k, n) => k.classList.toggle("is-tight", pinned !== null && n !== pinned && n < keys.length - 1));
          if (pinned === null) wait = setTimeout(tight, 380); else tight();
        } });
    },

    benefits(fig) {
      const li = $$("li", fig);
      li.forEach((l, n) => l.style.setProperty("--d", n * 70 + "ms"));
      const finish = intro(fig, 1300);
      link(fig, li.map((l, i) => ({ i, el: l, zone: l, key: $(".ig-k", l) })), finish);
    },

    costs(fig) {
      const seg = $$(".ig-bar i", fig), lines = $$(".ig-stack path", fig), keys = $$(".ig-list .ig-k", fig);
      [seg, keys].forEach(a => a.forEach((el, n) => el.style.setProperty("--d", n * 70 + "ms")));
      const finish = intro(fig, 1700);
      link(fig, seg.flatMap((s, i) => [{ i, el: s, zone: s }, { i, el: lines[i] }, { i, el: keys[i], key: keys[i], zone: keys[i] }]), finish);
    },

    experience(fig) {
      const li = $$("li", fig), rings = li.map(l => ({ c: $(".is-v", l), b: $("b", l), v: parseInt($("b", l).textContent, 10) }));
      const finish = intro(fig, 1300, p => rings.forEach(({ c, b, v }) => { c.style.setProperty("--v", v * p); b.textContent = Math.round(v * p) + "%"; }));
      link(fig, li.map((l, i) => ({ i, el: l, zone: l, key: $("div", l) })), finish);
    },

    trillion(fig) { intro(fig, 1100); } // one figure, nothing to single out
  };
  for (const k in make) { const fig = $(".ig-" + k, box); if (fig) make[k](fig); }
})();
