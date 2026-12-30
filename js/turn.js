/* A printed sheet turning over: it starts turning as soon as it is seen, rests a moment on the other side, and always goes on in the same
   direction. A folded sheet (data-panels) bends along its folds on the way. While it rests the plain picture is on
   the page, so the print stays sharp. A click turns it over at once; a click on the way stops it there, and the next one lets it go on. */
(() => {
  const REST = 1.4, TURN = 3.4, still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const ease = v => (1 - Math.cos(Math.PI * v ** .75)) / 2, el = c => { const e = document.createElement("span"); e.className = c; return e; };
  document.querySelectorAll(".turn").forEach(root => {
    const sheet = root.querySelector(".turn-sheet"), pics = [...sheet.querySelectorAll("img")];
    const N = +root.dataset.panels || 1, BEND = [0, 0, 16, 30][N] * Math.PI / 180;
    const body = el("turn-body"), panels = [];
    body.setAttribute("aria-hidden", "true");
    for (let i = 0; i < N; i++) {
      const p = el("turn-panel"), faces = [0, 1].map(b => { const f = el("turn-face" + (b ? " is-back" : "")); f.append(document.createElement("i")); p.append(f); return f; });
      p.style.width = 100 / N + "%"; p.style.left = i * 100 / N + "%";
      body.append(p); panels.push({ p, faces });
    }
    sheet.append(body);

    let ready = false, loading = false, on = !still, seen = false, raf = 0, prev = 0, t = still ? 0 : REST, shown = 0;   // no rest before the first turn
    const load = () => {
      if (loading) return; loading = true;
      pics.forEach(i => { i.loading = "eager"; });
      Promise.all(pics.map(i => i.decode())).then(() => {
        panels.forEach(({ faces }, i) => faces.forEach((f, b) => {
          const at = b ? N - 1 - i : i;
          f.style.backgroundImage = `url("${pics[b].currentSrc || pics[b].src}")`;
          f.style.backgroundSize = N * 100 + "% 100%"; f.style.backgroundPosition = (N > 1 ? at * 100 / (N - 1) : 0) + "% 0";
        }));
        ready = true; root.classList.add("is-live"); sync();
      }, () => {});
    };
    const side = k => { shown = k % 2; pics[0].classList.toggle("is-hid", !!shown); pics[1].classList.toggle("is-up", !!shown); };
    const draw = () => {
      const k = Math.floor(t / (REST + TURN)), p = Math.max(0, (t - k * (REST + TURN) - REST) / TURN), moving = p > 0;
      root.classList.toggle("is-turning", moving);
      if (!moving) { if (shown !== k % 2) side(k); return; }
      const e = ease(p), s = Math.sin(Math.PI * e), a = BEND * s, w = sheet.clientWidth / N;
      body.style.transform = `rotateY(${-180 * (k % 2 + e)}deg)`;
      // the panels lean one way and the other, joined at the folds and centred on the axis
      let x = -N * w * Math.cos(a) / 2, z = 0;
      const pts = panels.map((_, i) => { const d = i % 2 ? -1 : 1, q = { x, z, d }; x += w * Math.cos(a); z += d * -w * Math.sin(a); return q; });
      const mid = pts.reduce((m, q) => m + q.z, z) / (N + 1);
      panels.forEach(({ p: el, faces }, i) => {
        const q = pts[i];
        el.style.transform = `translate3d(${q.x + N * w / 2 - i * w}px,0,${q.z - mid}px) rotateY(${q.d * a}rad)`;
        faces.forEach((f, b) => { f.firstChild.style.opacity = Math.max(0, .24 * s ** 1.5 + (N > 1 ? .22 * Math.sin(a) * q.d * (b ? -1 : 1) : 0)); });
      });
      side(p > .5 ? k + 1 : k); shown = k % 2;   // ready underneath for when it lands
    };
    const tick = ts => { t += Math.min(.25, Math.max(0, (ts - prev) / 1000)); prev = ts; draw(); raf = requestAnimationFrame(tick); };
    const sync = () => {
      cancelAnimationFrame(raf); raf = 0;
      if (ready && on && seen) { prev = performance.now(); raf = requestAnimationFrame(tick); }
    };
    const press = () => {
      if (still) { t = (Math.floor(t / (REST + TURN)) + 1) * (REST + TURN); draw(); return; }   // no motion: just the other side
      const k = Math.floor(t / (REST + TURN)), rest = k * (REST + TURN) + REST;
      if (t < rest) { t = rest; on = true; } else on = !on;
      sync();
    };
    sheet.setAttribute("role", "button"); sheet.tabIndex = 0;
    sheet.setAttribute("aria-label", (pics[0].alt || "The sheet") + ", turning over, front and back. " + (still ? "Show the other side" : "Turn it over"));
    sheet.addEventListener("click", press);
    sheet.addEventListener("keydown", e => { if (e.key === " " || e.key === "Enter") { e.preventDefault(); press(); } });
    new IntersectionObserver((es, io) => { if (es.some(e => e.isIntersecting)) { io.disconnect(); load(); } }, { rootMargin: "800px" }).observe(root);
    new IntersectionObserver(es => { const v = es[es.length - 1].intersectionRatio >= .15; if (v !== seen) { seen = v; sync(); } }, { threshold: [0, .15, .16] }).observe(sheet);
    root.seek = v => { on = false; sync(); t = v; draw(); };
  });
})();
