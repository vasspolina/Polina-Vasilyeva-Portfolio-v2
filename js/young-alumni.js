/* Pratt Young Alumni: the name made of letters you can move, turn and replace; the pattern's bars that scatter. Both move by themselves while they are on screen. */
(() => {
  const root = document.querySelector(".idg-ya"); if (!root) return;
  const $ = (s, r = root) => r.querySelector(s), $$ = (s, r = root) => [...r.querySelectorAll(s)], NS = "http://www.w3.org/2000/svg";
  const ABC = JSON.parse($("#ya-abc").textContent), panel = $(".ya-name"), art = $(".ya-art"), type = $(".ya-type"), first = art.innerHTML, box = art.getAttribute("viewBox");
  const S = .1245, CYCLE = ["blu", "wht", "org", "yel", "nav"], LIFT = [10, -35, 14, -26, 11, 0, 20], TURN = [0, 0, -14, 0, -6.6, 0, 16, 12, -6.6];
  const ZERO = { x: 0, y: 0, r: 0 }, off = new WeakMap(); let quiet = 0;      // how far each letter is from its own place, and until when they rest
  const place = g => { const o = off.get(g) || ZERO, d = g.dataset; g.setAttribute("transform", `translate(${(+d.x + o.x).toFixed(2)} ${(+d.y + o.y).toFixed(2)}) rotate(${(+d.r + o.r).toFixed(2)})`); };
  const keep = g => { const o = off.get(g) || ZERO, d = g.dataset; d.x = +d.x + o.x; d.y = +d.y + o.y; d.r = +d.r + o.r; off.set(g, ZERO); };

  /* any name, in the spacing, turns and colour order of the T-shirt */
  const set = text => {
    const t = text.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toUpperCase().replace(/\s+/g, " ").trim();
    if (!t || t === "YOUNG ALUMNI") { art.innerHTML = first; art.setAttribute("viewBox", box); art.setAttribute("aria-label", "Young Alumni, in its turned letters"); return; }
    let i = 0, html = "", x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
    t.split(" ").forEach((word, l) => {
      const cs = [...word].filter(c => ABC[c] || c === "Q"); let x = 0;
      const row = cs.map(c => { const [w] = ABC[c === "Q" ? "O" : c], a = x + w * S / 2; x += w * S - 3; return a; });
      cs.forEach((c, n) => {
        const [w, d, e] = ABC[c === "Q" ? "O" : c], X = row[n] - x / 2, Y = l * 108 + LIFT[i % 7], r = TURN[i % 9];
        const tail = c === "Q" ? "M356 470L432 394L640 640L564 716Z" : "";
        html += `<g class="yl c-${CYCLE[(i + l) % 5]}" data-x="${X.toFixed(1)}" data-y="${Y}" data-r="${r}" transform="translate(${X.toFixed(1)} ${Y}) rotate(${r})"><path transform="matrix(${S} 0 0 ${S} ${-w / 2 * S} ${-350 * S})" stroke-width="${e}" fill-rule="evenodd" d="${d}"/>${tail ? `<path transform="matrix(${S} 0 0 ${S} ${-w / 2 * S} ${-350 * S})" d="${tail}"/>` : ""}</g>`;
        x0 = Math.min(x0, X - w * S / 2); x1 = Math.max(x1, X + w * S / 2); y0 = Math.min(y0, Y - 44); y1 = Math.max(y1, Y + 44); i++;
      });
    });
    if (!i) return;
    art.innerHTML = html; art.setAttribute("viewBox", `${x0 - 24} ${y0 - 24} ${x1 - x0 + 48} ${y1 - y0 + 48}`); art.setAttribute("aria-label", `${text.trim()}, in turned letters`);
  };
  type.addEventListener("input", () => { quiet = performance.now() + 2500; set(type.value); });

  /* drag a letter to move it, tap it to turn it */
  let held = null;
  const at = e => new DOMPoint(e.clientX, e.clientY).matrixTransform(art.getScreenCTM().inverse());
  art.addEventListener("pointerdown", e => {
    const g = e.target.closest(".yl"); if (!g) return;
    e.preventDefault(); keep(g); const p = at(e); held = { g, dx: g.dataset.x - p.x, dy: g.dataset.y - p.y, sx: e.clientX, sy: e.clientY, moved: false }; art.setPointerCapture(e.pointerId);
  });
  art.addEventListener("pointermove", e => {
    if (!held) return; if (!held.moved && Math.hypot(e.clientX - held.sx, e.clientY - held.sy) < 5) return;
    held.moved = true; const p = at(e), v = art.viewBox.baseVal; held.g.dataset.x = Math.min(v.x + v.width, Math.max(v.x, p.x + held.dx)).toFixed(1); held.g.dataset.y = Math.min(v.y + v.height, Math.max(v.y, p.y + held.dy)).toFixed(1); place(held.g);
  });
  const drop = e => { if (!held) return; if (!held.moved && e.type === "pointerup") { held.g.dataset.r = +held.g.dataset.r + 15; place(held.g); } held = null; quiet = performance.now() + 4000; };
  art.addEventListener("pointerup", drop); art.addEventListener("pointercancel", drop);

  /* the grounds of the shirt and the pins */
  const tabs = $$(".ya-grounds button");
  tabs.forEach(b => b.addEventListener("click", () => {
    tabs.forEach(o => o.setAttribute("aria-pressed", o === b)); panel.className = panel.className.replace(/g-\w+/, "g-" + b.dataset.g);
    panel.dataset.tone = b.dataset.t; panel.dataset.ink = b.dataset.k; panel.style.setProperty("--b", b.dataset.t); panel.style.setProperty("--f", b.dataset.k); dispatchEvent(new Event("tone"));
  }));

  /* the drawing on screen, as a file */
  $(".ya-save").addEventListener("click", e => {
    const a = e.currentTarget, c = art.cloneNode(true), v = art.viewBox.baseVal, now = $$("path", art);
    $$("path", c).forEach((p, i) => { const s = getComputedStyle(now[i]); p.setAttribute("fill", s.fill); if (+p.getAttribute("stroke-width")) p.setAttribute("stroke", s.fill); });
    const bg = document.createElementNS(NS, "rect"); for (const [k, n] of [["x", v.x], ["y", v.y], ["width", v.width], ["height", v.height], ["fill", panel.dataset.tone]]) bg.setAttribute(k, n);
    c.prepend(bg); c.setAttribute("xmlns", NS); c.removeAttribute("class");
    const u = URL.createObjectURL(new Blob([new XMLSerializer().serializeToString(c)], { type: "image/svg+xml" })); a.href = u; a.download = (type.value.trim().toLowerCase().replace(/[^a-z0-9]+/g, "-") || "young-alumni") + ".svg"; setTimeout(() => { URL.revokeObjectURL(u); a.href = "#"; }, 4000);
  });

  /* the name leaves its arrangement letter by letter and comes back to it; it waits while someone moves a letter or types */
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches, ease = p => p < .5 ? 4 * p ** 3 : 1 - (2 - 2 * p) ** 3 / 2;
  const REST = 1700, AWAY = 500, MOVE = 1000, STEP = 55, rnd = m => (Math.random() * 2 - 1) * m;
  let away = false, start = 0, plan = [], raf = 0;
  const go = (now, home) => {
    away = !home; start = now + (home ? AWAY : REST);
    plan = $$(".yl", art).map((g, i) => ({ g, i, from: off.get(g) || ZERO, to: home ? ZERO : { x: rnd(13), y: rnd(15), r: (Math.random() < .5 ? -1 : 1) * (14 + Math.random() * 26) } }));
  };
  const tick = now => {
    raf = requestAnimationFrame(tick);
    if (held || now < quiet) { start = 0; return; }
    if (!start) { go(now - REST, true); start = now; }
    let done = true;
    plan.forEach(({ g, i, from, to }) => {
      const p = Math.min(1, Math.max(0, (now - start - i * STEP) / MOVE)), e = ease(p); if (p < 1) done = false;
      off.set(g, { x: from.x + (to.x - from.x) * e, y: from.y + (to.y - from.y) * e, r: from.r + (to.r - from.r) * e }); place(g);
    });
    if (done) go(now, away);
  };
  const seen = (el, on, off) => new IntersectionObserver(e => e[e.length - 1].isIntersecting ? on() : off(), { threshold: .2 }).observe(el);
  if (!still) seen(panel, () => { cancelAnimationFrame(raf); start = 0; quiet = Math.max(quiet, performance.now() + 900); raf = requestAnimationFrame(tick); }, () => cancelAnimationFrame(raf));

  /* the pattern: as many whole names as the panel holds, never cut at an edge; the bars keep moving to new places between them */
  const f = $(".ya-field button"), svg = $("svg", f), names = $(".ya-names", f), bars = $$(".yb", f), LEN = bars.map(b => +b.getAttribute("width"));
  const CX = 241.5, CY = 171.65; let v = { w: 1204, h: 690 }, spots = [];
  const hit = (a, b) => { const d = (p, q, r) => (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0]); return d(a[0], a[1], b[0]) * d(a[0], a[1], b[1]) < 0 && d(b[0], b[1], a[0]) * d(b[0], b[1], a[1]) < 0; };
  const near = (p, [a, b]) => { const x = b[0] - a[0], y = b[1] - a[1], t = Math.min(1, Math.max(0, ((p[0] - a[0]) * x + (p[1] - a[1]) * y) / (x * x + y * y))); return Math.hypot(p[0] - a[0] - t * x, p[1] - a[1] - t * y) < 24; };
  const free = (s, m, set) => {
    if (s.some(p => p[0] < 12 || p[1] < 12 || p[0] > v.w - 12 || p[1] > v.h - 12)) return false;
    for (let i = 0, n = Math.ceil(m / 6); i <= n; i++) {
      const x = s[0][0] + (s[1][0] - s[0][0]) * i / n, y = s[0][1] + (s[1][1] - s[0][1]) * i / n;
      if (spots.some(c => Math.abs(x - c[0]) < 102 && Math.abs(y - c[1]) < 54)) return false;
    }
    return !set.some(o => hit(s, o) || near(s[0], o) || near(s[1], o) || near(o[0], s) || near(o[1], s) || Math.hypot((s[0][0] + s[1][0] - o[0][0] - o[1][0]) / 2, (s[0][1] + s[1][1] - o[0][1] - o[1][1]) / 2) < 46);
  };
  const scatter = () => {
    const set = [], most = Math.round(spots.length * 1.6);
    bars.map((b, i) => i).sort((a, b) => LEN[b] - LEN[a]).forEach(i => {
      const b = bars[i]; let k = 1, s = null, x, y, r;
      if (set.length < most) for (let n = 0; n < 500 && !s; n++) {
        if (n && n % 125 === 0) k *= .75;
        const m = LEN[i] * k, a = (r = Math.random() * 180 - 90) * Math.PI / 180, c = Math.cos(a) * m / 2, q = Math.sin(a) * m / 2; x = Math.random() * v.w; y = Math.random() * v.h;
        const t = [[x - c, y - q], [x + c, y + q]]; if (free(t, m, set)) s = t;
      }
      b.style.opacity = s ? 1 : 0; if (!s) return;
      set.push(s); b.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px) rotate(${r.toFixed(1)}deg) scaleX(${k.toFixed(3)})`;
    });
  };
  bars.forEach((b, i) => { b.style.transitionDelay = `${i % 8 * 60}ms`; });
  let size = "";
  const lay = () => {
    const W = f.clientWidth, H = f.clientHeight; if (!W || !H || size === W + "x" + H) return; size = W + "x" + H;
    const cols = W < 700 ? 2 : W < 1100 ? 3 : 4; v = { w: cols * 301, h: cols * 301 * H / W };
    const rows = Math.max(1, Math.floor(v.h / 165)), dy = v.h / rows; spots = [];
    svg.setAttribute("viewBox", `0 0 ${v.w} ${v.h.toFixed(1)}`); names.innerHTML = "";
    for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) {
      const u = document.createElementNS(NS, "use"), c = [301 * (i + .5), dy * (j + .5)]; u.setAttribute("href", "#ya-cell"); u.setAttribute("x", c[0] - CX); u.setAttribute("y", (c[1] - CY).toFixed(1)); names.append(u); spots.push(c);
    }
    scatter();
  };
  new ResizeObserver(lay).observe(f); lay();
  let clock = 0;
  const run = () => { clearInterval(clock); if (!still) clock = setInterval(scatter, 2600); };
  f.addEventListener("click", () => { scatter(); if (clock) run(); });
  if (!still) seen(f, () => { scatter(); run(); }, () => { clearInterval(clock); clock = 0; });
})();
