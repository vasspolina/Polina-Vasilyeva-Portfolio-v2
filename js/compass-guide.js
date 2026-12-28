/* Compass Campaign Style Guide 2018: pick a format or layout, switch white and black, turn the dashes like compass
   needles, single out a stat or a city, sort the tables. Nothing moves until the visitor does something. */
(() => {
  const site = document.querySelector(".cg-site");
  if (!site) return;
  const $$ = (s, r = site) => [...r.querySelectorAll(s)];
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  site.classList.add("is-live");

  /* tabs: the ad formats */
  const pick = tab => {
    $$("[role=tab]", tab.closest("[role=tablist]")).forEach(t => {
      const on = t === tab; t.setAttribute("aria-selected", on); t.tabIndex = on ? 0 : -1;
      document.getElementById(t.getAttribute("aria-controls")).classList.toggle("on", on);
    });
  };
  $$("[role=tablist]").forEach(l => {
    const tabs = $$("[role=tab]", l); pick(tabs[0]);
    tabs.forEach((t, i) => {
      t.addEventListener("click", () => pick(t));
      t.addEventListener("keydown", e => {
        const d = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key]; if (!d) return;
        e.preventDefault(); const n = tabs[(i + d + tabs.length) % tabs.length]; pick(n); n.focus();
      });
    });
  });
  /* galleries: the arrows go back and forth, a click on the layout itself goes on; both run round */
  $$(".cg-gal").forEach(g => {
    const band = g.closest(".cg-band"), views = $$(".cg-view", g), count = $$(".cg-count span", band); let at = 0;
    const go = d => { at = (at + d + views.length) % views.length; [views, count].forEach(l => l.forEach((e, i) => e.classList.toggle("on", i === at))); };
    go(0);
    $$(".cg-go", band).forEach(b => b.addEventListener("click", () => go(+b.dataset.go)));
    if (g.classList.contains("is-click")) g.querySelector(".cg-views").addEventListener("click", e => { if (!e.target.closest("button,.cg-seg")) go(1); });
  });
  $$(".cg-toc a").forEach(a => a.addEventListener("click", e => {
    const id = a.hash.slice(1), tab = document.getElementById("cg-tab-" + id.slice(3)); if (tab) pick(tab);
    e.preventDefault(); (tab ? tab.closest(".cg-band") : document.getElementById(id)).scrollIntoView({ behavior: still ? "auto" : "smooth" });
  }));

  /* white and black versions, and the two numeral faces */
  const toggle = (box, key) => $$("button[data-" + key + "]", box).forEach(b => b.addEventListener("click", () => {
    box.dataset[key] = b.dataset[key]; $$("button[data-" + key + "]", box).forEach(o => o.setAttribute("aria-pressed", o === b));
  }));
  toggle(site.querySelector(".cg-formats"), "tone");
  $$(".cg-face").forEach(f => toggle(f, "face"));

  /* needles: at rest every dash keeps the angle it has in the book; close to the pointer it turns to point at it */
  $$(".cg-ad").forEach(ad => {
    const path = ad.querySelector(".cg-dash"), d0 = path.getAttribute("d"), w = ad.viewBox.baseVal.width, h = ad.viewBox.baseVal.height;
    let seg = null, px = 0, py = 0, on = false, raf = 0;
    const load = () => seg = d0.slice(1).split("M").map(s => {
      const [a, b] = s.split("L").map(p => p.split(" ").map(Number)), dx = b[0] - a[0], dy = b[1] - a[1];
      return { x: (a[0] + b[0]) / 2, y: (a[1] + b[1]) / 2, l: Math.hypot(dx, dy) / 2, a: Math.atan2(dy, dx), t: 0 };
    });
    const tick = () => {
      raf = 0; let busy = false, out = ""; const R = Math.sqrt(w * h) * .42;
      for (const s of seg) {
        let want = 0;
        if (on) {
          const dx = px - s.x, dy = py - s.y, k = Math.max(0, 1 - Math.hypot(dx, dy) / R);
          if (k) { let r = Math.atan2(dy, dx) - s.a; r -= Math.PI * Math.round(r / Math.PI); want = r * Math.min(1, k * 2.2); }
        }
        const gap = want - s.t; if (Math.abs(gap) > .004) { s.t += still ? gap : gap * .14; busy = true; } else s.t = want;
        const c = Math.cos(s.a + s.t) * s.l, n = Math.sin(s.a + s.t) * s.l;
        out += "M" + (s.x - c).toFixed(1) + " " + (s.y - n).toFixed(1) + "L" + (s.x + c).toFixed(1) + " " + (s.y + n).toFixed(1);
      }
      if (!busy && !on) { path.setAttribute("d", d0); return; }
      path.setAttribute("d", out); if (busy) ask();
    };
    const ask = () => { raf = raf || requestAnimationFrame(tick); };
    const move = e => { if (!seg) load(); const b = ad.getBoundingClientRect(); px = (e.clientX - b.left) / b.width * w; py = (e.clientY - b.top) / b.height * h; on = true; ask(); };
    const leave = () => { on = false; if (seg) ask(); };
    ["pointermove", "pointerdown"].forEach(t => ad.addEventListener(t, move));
    ["pointerleave", "pointercancel"].forEach(t => ad.addEventListener(t, leave));
  });

  /* one stat, row or listing at a time: the others fade back */
  $$(".cg-view").forEach(v => {
    const show = g => {
      const k = g && g.dataset.k, scope = $$(".cg-six,.cg-trio,.cg-s", v);
      scope.forEach(s => s.classList.toggle("has", !!g && s.contains(g)));
      $$(".cg-g", v).forEach(o => o.classList.toggle("on", !!g && (o === g || (!!k && o.dataset.k === k))));
    };
    v.addEventListener("pointerover", e => show(e.target.closest(".cg-g")));
    v.addEventListener("pointerleave", () => show(null));
    v.addEventListener("focusin", e => { const g = e.target.closest(".cg-g"); if (g) show(g); });
    v.addEventListener("focusout", () => show(null));
  });

  /* tables: a heading sorts its column, a second press turns it round, a third returns to the book's order */
  $$(".is-table").forEach(t => {
    const rows = $$(".cg-row", t).map(el => ({ el, y: +el.dataset.y, v: JSON.parse(el.dataset.v) })), ys = rows.map(r => r.y), heads = $$(".cg-sort", t);
    let col = -1, dir = 1;
    const sort = i => {
      if (col !== i) { col = i; dir = 1; } else if (dir === 1) dir = -1; else col = -1;
      const s = col < 0 ? rows : [...rows].sort((a, b) => dir * (typeof a.v[col] === "string" ? a.v[col].localeCompare(b.v[col], "en", { numeric: true }) : a.v[col] - b.v[col]) || a.y - b.y);
      s.forEach((r, k) => { r.el.style.transform = `translateY(${ys[k] - r.y}px)`; });
      heads.forEach((h, k) => { if (k === col) h.dataset.on = dir; else delete h.dataset.on; });
    };
    heads.forEach((h, i) => {
      h.addEventListener("click", () => sort(i));
      h.addEventListener("keydown", e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); sort(i); } });
    });
  });

  /* map: point at a city, or press its name to keep it */
  const map = site.querySelector(".cg-map"), art = map.querySelector(".cg-s"), chips = $$(".cg-chips button", map); let kept = null;
  const city = k => {
    art.classList.toggle("has", !!k); chips[0].parentElement.classList.toggle("has", !!k);
    $$(".cg-g", art).forEach(g => g.classList.toggle("on", g.dataset.k === k)); chips.forEach(c => c.setAttribute("aria-pressed", c.dataset.k === k));
  };
  $$("[data-k]", map).forEach(e => {
    e.addEventListener("pointerenter", ev => { if (ev.pointerType === "mouse") city(e.dataset.k); });
    e.addEventListener("pointerleave", ev => { if (ev.pointerType === "mouse") city(kept); });
    e.addEventListener("click", () => { kept = kept === e.dataset.k ? null : e.dataset.k; city(kept); });
  });
})();
