/* Compass Campaign Style Guide 2018: go to a format, pick a layout, switch white and black, turn the dashes like compass
   needles, single out a stat or a city, sort the tables. Nothing moves until the visitor does something. */
(() => {
  const site = document.querySelector(".cg-site");
  if (!site) return;
  const $$ = (s, r = site) => [...r.querySelectorAll(s)];
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  site.classList.add("is-live");

  /* galleries: the arrows go back and forth, a click on the layout itself goes on; both run round */
  $$(".cg-gal").forEach(g => {
    const band = g.closest(".cg-band"), views = $$(".cg-view", g), count = $$(".cg-count span", band); let at = 0;
    const go = d => { at = (at + d + views.length) % views.length; [views, count].forEach(l => l.forEach((e, i) => e.classList.toggle("on", i === at))); };
    go(0);
    $$(".cg-go", band).forEach(b => b.addEventListener("click", () => go(+b.dataset.go)));
    if (g.classList.contains("is-click")) g.querySelector(".cg-views").addEventListener("click", e => { if (!e.target.closest("button,.cg-seg")) go(1); });
  });
  /* the contents: a line scrolls to its section */
  $$(".cg-toc a").forEach(a => a.addEventListener("click", e => {
    e.preventDefault(); document.getElementById(a.hash.slice(1)).scrollIntoView({ behavior: still ? "auto" : "smooth" });
    history.replaceState(null, "", a.hash);
  }));

  /* white and black versions, and the two numeral faces */
  const toggle = (box, key) => $$("button[data-" + key + "]", box).forEach(b => b.addEventListener("click", () => {
    box.dataset[key] = b.dataset[key]; $$("button[data-" + key + "]", box).forEach(o => o.setAttribute("aria-pressed", o === b));
  }));
  $$(".cg-band[data-tone]").forEach(b => toggle(b, "tone"));
  $$(".cg-face").forEach(f => toggle(f, "face"));

  /* the colors: they rise once as they come into view; a click copies the value */
  const tints = site.querySelector(".cg-color"), say = site.querySelector(".cg-say");
  if (!still && "IntersectionObserver" in window) {
    tints.classList.add("is-waiting");
    const seen = new IntersectionObserver(es => {
      if (!es.some(e => e.isIntersecting)) return;
      seen.disconnect(); tints.classList.add("is-rising", "is-in"); tints.classList.remove("is-waiting");
      setTimeout(() => tints.classList.remove("is-rising", "is-in"), 1200);
    }, { threshold: .25 });
    seen.observe(tints);
  }
  const copy = async t => {
    try { await navigator.clipboard.writeText(t); return true; } catch {
      const a = document.createElement("textarea"), was = document.activeElement; a.value = t; a.style.cssText = "position:fixed;opacity:0";
      document.body.append(a); a.select(); let ok = false; try { ok = document.execCommand("copy"); } catch {} a.remove(); was && was.focus({ preventScroll: true }); return ok;
    }
  };
  $$(".cg-tint").forEach(b => { let wait = 0; b.addEventListener("click", async () => {
    if (!await copy(b.dataset.hex)) return;
    $$(".cg-tint").forEach(o => o.classList.toggle("is-copied", o === b)); say.textContent = "Copied " + b.dataset.hex;
    clearTimeout(wait); wait = setTimeout(() => { b.classList.remove("is-copied"); say.textContent = ""; }, 1400);
  }); });

  /* the wordmark: the needle in its O points at the pointer, and goes back to its place */
  $$(".cg-ground").forEach(g => {
    const word = g.querySelector(".cg-word"), nd = g.querySelector(".cg-turns"), [cx, cy] = (word.dataset.c || "716.52 540").split(" ").map(Number); let a = 0;
    const turn = to => { a += ((to - a) % 180 + 270) % 180 - 90; nd.style.transform = `rotate(${a}deg)`; };  // a needle has two ends, so the nearer one turns
    const move = e => { const b = word.getBoundingClientRect(), v = word.viewBox.baseVal, k = b.width / v.width; turn(Math.atan2(e.clientY - b.top - (cy - v.y) * k, e.clientX - b.left - (cx - v.x) * k) * 180 / Math.PI + 45); };
    ["pointermove", "pointerdown"].forEach(t => g.addEventListener(t, move));
    ["pointerleave", "pointercancel"].forEach(t => g.addEventListener(t, () => turn(0)));
  });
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
  $$(".cg-list").forEach(t => {
    const rows = $$(".cg-row", t).map((el, i) => ({ el, i, v: JSON.parse(el.dataset.v) })), heads = $$(".cg-sort", t); let col = -1, dir = 1;
    const sort = i => {
      if (col !== i) { col = i; dir = 1; } else if (dir === 1) dir = -1; else col = -1;
      const s = col < 0 ? rows : [...rows].sort((a, b) => dir * (typeof a.v[col] === "string" ? a.v[col].localeCompare(b.v[col], "en", { numeric: true }) : a.v[col] - b.v[col]) || a.i - b.i);
      s.forEach((r, k) => { r.el.style.transform = `translateY(${(k - r.i) * 100}%)`; });
      heads.forEach((h, k) => h.parentElement.setAttribute("aria-sort", k !== col ? "none" : dir > 0 ? "ascending" : "descending"));
    };
    heads.forEach((h, i) => h.addEventListener("click", () => sort(i)));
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
