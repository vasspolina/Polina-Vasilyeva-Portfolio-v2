/* Indoor Plant Care brand guidelines: the logo divides from one drop, colours copy, the type plays, the shirt reprints. */
(() => {
  const book = document.querySelector(".ig-book");
  if (!book) return;
  const $$ = s => [...book.querySelectorAll(s)], still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const press = (all, on) => all.forEach(b => b.setAttribute("aria-pressed", b === on));

  /* the drops lean away from the pointer, each about its own tip */
  const lean = (area, most = 16) => {
    const all = [...area.querySelectorAll(".ig-lean")];
    area.addEventListener("pointermove", e => {
      if (e.pointerType === "touch") return;
      const at = all.map(g => g.getBoundingClientRect());
      all.forEach((g, i) => {
        const b = at[i], dx = b.left + b.width / 2 - e.clientX, dy = b.top + b.height / 2 - e.clientY, reach = Math.max(120, b.width * 2);
        g.style.setProperty("--lean", (Math.sign(dx || 1) * most * Math.max(0, 1 - Math.hypot(dx, dy) / reach)).toFixed(1) + "deg");
      });
    });
    area.addEventListener("pointerleave", () => all.forEach(g => g.style.setProperty("--lean", "0deg")));
  };

  /* logo: one drop divides in two, then four, then the name arrives word by word. Plays once when reached; the buttons, or the
     mark itself, switch it. At rest it breathes now and then, and the drops reach for the pointer and join */
  const M = window.IndoorMark, { mix, io, seg, clamp } = M;
  const stage = book.querySelector(".ig-stage"), steps = $$(".ig-steps button"), order = steps.map(b => b.dataset.s);
  let p = 1, goal = 1, rest = 0, mouse = null;
  const pull = M.HOME.map(() => [0, 0, 0]);
  const set = s => { stage.dataset.s = s; press(steps, steps[order.indexOf(s)]); goal = s === "mark" ? 1 : 0; if (still) { p = goal; live.redraw(); } };
  const name = () => stage.classList.remove("is-bare");
  const live = M.stage(stage, (g, w, h, t, dt) => {
    p = goal > p ? Math.min(goal, p + dt / 2.6) : Math.max(goal, p - dt / 1.8);
    rest = p === 1 ? rest + dt : 0;
    if (p > .8) name();
    const small = matchMedia("(max-width: 900px)").matches, box = Math.min(w / 1009, h / 540), k = box * (small ? 4 : 2), cy = h / 2 + box * (small ? -150 : -72);
    const f = M.divide(p), breath = p === 1 ? Math.pow(Math.max(0, Math.sin((rest - 1.5) * .9)), 2) * (rest > 1.5 ? 1 : 0) : 0;
    let wet = Math.max(f.wet, breath * .8);
    f.drops.forEach((d, i) => {
      d.x *= 1 - .1 * breath; d.y = M.MID + (d.y - M.MID) * (1 - .1 * breath); d.t *= 1 - .35 * breath;
      const q = pull[i]; let tx = 0, ty = 0, near = 0;
      if (mouse && p > .5) {
        const dx = (mouse[0] - w / 2) / k - d.x, dy = (mouse[1] - cy) / k - d.y, l = Math.hypot(dx, dy) || 1;
        near = clamp(1.15 - l / 130); const go = Math.min(l, 9) * near; tx = dx / l * go; ty = dy / l * go;
      }
      const e = 1 - Math.exp(-dt * 5); q[0] = mix(q[0], tx, e); q[1] = mix(q[1], ty, e); q[2] = mix(q[2], near, e);
      d.x += q[0]; d.y += q[1]; d.t *= 1 - .5 * q[2]; wet = Math.max(wet, q[2]);
    });
    f.wet = wet;
    g.translate(w / 2, cy); g.scale(k, k); M.paint(g, f);
  }, { threshold: .15 });
  stage.classList.add("is-live");
  steps.forEach(b => b.addEventListener("click", () => { name(); set(b.dataset.s); }));
  stage.addEventListener("click", () => { name(); set(order[(order.indexOf(stage.dataset.s) + 1) % 2]); });
  if (!still) {
    p = 0; stage.classList.add("is-bare");
    stage.addEventListener("pointermove", e => { if (e.pointerType === "touch") return; const b = stage.getBoundingClientRect(); mouse = [e.clientX - b.left, e.clientY - b.top]; });
    stage.addEventListener("pointerleave", () => { mouse = null; });
  }

  /* eight animations, one for each word; a click holds one */
  $$(".ig-mo").forEach((b, i) => {
    const s = M.play(b, b.dataset.m, { ink: b.dataset.ink, shift: i % 3 * .25 });
    b.classList.add("is-live");
    b.addEventListener("click", () => { if (still) return; s.hold(!s.held); b.setAttribute("aria-pressed", s.held); });
  });

  /* variations. The mark is four drops on a diagonal grid: any neighbours on that grid may join. Each form is mirrored about its
     axis; forms give way to new ones one at a time, the drops moving along the grid */
  const ST = 47.38, at = (i, j) => [(i - j) * ST, (i + j) * ST];
  let salt = 7; const rnd = () => (salt = (salt * 16807) % 2147483647) / 2147483647;
  const made = new Set();
  const form = () => {
    for (let n = 0; n < 400; n++) {
      const cells = new Map(), put = (i, j) => { cells.set(i + "," + j, [i, j]); cells.set(j + "," + i, [j, i]); }, ok = (i, j) => i >= 0 && j >= 0 && i < 4 && j < 4 && i + j > 0 && i + j < 6;
      let a = 1 + Math.floor(rnd() * 2); put(a, a);
      const want = 5 + Math.floor(rnd() * 6);
      for (let m = 0; m < 60 && cells.size < want; m++) { const all = [...cells.values()], c = all[Math.floor(rnd() * all.length)], v = [[1, 0], [-1, 0], [0, 1], [0, -1]][Math.floor(rnd() * 4)]; if (ok(c[0] + v[0], c[1] + v[1])) put(c[0] + v[0], c[1] + v[1]); }
      const key = [...cells.keys()].sort().join(" "); if (cells.size < 5 || made.has(key)) continue; made.add(key); if (made.size > 60) made.clear();
      const list = [...cells.values()], id = new Map(list.map((c, i) => [c.join(), i])), links = new Set(), skip = new Set();
      list.forEach(([i, j], x) => [[1, 0], [0, 1]].forEach(([a, b]) => { const y = id.get([i + a, j + b].join()); if (y === undefined) return; const k = [i, j, i + a, j + b].join(), r = [j, i, j + b, i + a].join(); if (skip.has(r)) skip.add(k); else if (!links.has(k) && rnd() < .22 && ![...links].includes(r)) skip.add(k); if (!skip.has(k)) links.add(k); }));
      const pts = list.map(c => at(...c)), xs = pts.map(q => q[0]), ys = pts.map(q => q[1]), cx = (Math.min(...xs) + Math.max(...xs)) / 2, cy = (Math.min(...ys) + Math.max(...ys)) / 2 + 11.8;
      return { pts: pts.map(q => [q[0] - cx, q[1] - cy]), has: (x, y) => links.has([...list[x], ...list[y]].join()) || links.has([...list[y], ...list[x]].join()) };
    }
  };
  const first4 = { pts: M.HOME.map(q => [q[0], q[1]]), has: () => false };
  const fs = book.querySelector(".ig-fs"), forms = [];
  const fit = (A, B) => { /* every drop of the larger form starts from, or ends in, its nearest drop of the other */
    const n = Math.max(A.pts.length, B.pts.length), big = A.pts.length >= B.pts.length ? A : B, lo = big === A ? B : A, left = new Set(lo.pts.keys()), map = Array(n).fill(-1);
    const gap = (x, y) => Math.hypot(big.pts[x][0] - lo.pts[y][0], big.pts[x][1] - lo.pts[y][1]);
    const all = []; for (let x = 0; x < n; x++) lo.pts.forEach((_, y) => all.push([gap(x, y), x, y])); all.sort((a, b) => a[0] - b[0]);
    all.forEach(([, x, y]) => { if (map[x] < 0 && left.has(y)) { map[x] = y; left.delete(y); } });
    map.forEach((y, x) => { if (y < 0) map[x] = lo.pts.reduce((b, _, i) => gap(x, i) < gap(x, b) ? i : b, 0); });
    const id = [...Array(n).keys()]; return { a: big === A ? id : map, b: big === B ? id : map, n };
  };
  const cellAt = i => { const c = { c: M.COLORS[i % 5], A: i ? form() : first4, k: 1, wait: 0 }; c.B = c.A; c.m = fit(c.A, c.B); return c; };
  const next = c => { c.A = c.B; c.B = form(); c.m = fit(c.A, c.B); c.k = 0; c.c2 = M.COLORS[(M.COLORS.indexOf(c.c) + 1 + Math.floor(rnd() * 4)) % 5]; };
  let turn = 0, clock = 0, grid = [1, 1], focus = -1;
  const fsl = M.stage(fs, (g, w, h, t, dt) => {
    const cols = w > 1000 ? 6 : w > 700 ? 5 : w > 480 ? 4 : 3, rows = Math.max(2, Math.round(h / (w / cols))), cw = w / cols, ch = h / rows, k = Math.min(cw, ch) / 400;
    grid = [cols, rows]; const n = cols * rows; while (forms.length < n) forms.push(cellAt(forms.length));
    clock += dt; if (clock > .75) { clock = 0; turn = (turn + 7) % n; if (n % 7 === 0) turn = (turn + 1) % n; if (forms[turn].k >= 1 && turn !== focus) next(forms[turn]); }
    for (let i = 0; i < n; i++) {
      const c = forms[i]; if (c.k < 1) { c.k = Math.min(1, c.k + dt / 1.7); if (c.k === 1) c.c = c.c2; }
      const e = io(c.k), ink = c.c2 ? M.tint(c.c, c.c2, e) : c.c, mid = Math.sin(Math.PI * c.k), D = [], L = [];
      for (let x = 0; x < c.m.n; x++) { const a = c.A.pts[c.m.a[x]], b = c.B.pts[c.m.b[x]]; D.push(M.drop(mix(a[0], b[0], e), mix(a[1], b[1], e), ink, { t: 1 - .8 * mid })); }
      for (let x = 0; x < c.m.n; x++) for (let y = x + 1; y < c.m.n; y++) {
        const d = Math.hypot(D[x].x - D[y].x, D[x].y - D[y].y); if (d > 100) continue;
        const a = c.A.has(c.m.a[x], c.m.a[y]) ? 1 : 0, b = c.B.has(c.m.b[x], c.m.b[y]) ? 1 : 0; L.push([x, y, Math.max(mix(a, b, e), mid * clamp((66 - d) / 10))]);
      }
      g.save(); g.translate((i % cols + .5) * cw, (Math.floor(i / cols) + .5) * ch); g.scale(k, k); M.paint(g, { drops: D, links: L }); g.restore();
    }
  });
  fs.classList.add("is-live");
  if (!still) fs.addEventListener("click", e => { const b = fs.getBoundingClientRect(), i = Math.floor((e.clientX - b.left) / b.width * grid[0]) + grid[0] * Math.floor((e.clientY - b.top) / b.height * grid[1]), c = forms[i]; if (c && c.k >= 1) next(c); });

  /* pattern: the grid of the mark carried on, whole drops to every edge. A slow swell and the pointer make them grow and join */
  const fd = book.querySelector(".ig-fd"); let at2 = null, warm = [];
  M.stage(fd, (g, w, h, t, dt) => {
    const want = w < 600 ? 7 : 15, k = w / ((want - 1) * 2 * ST + 2 * M.R), rows = Math.max(3, Math.floor((h / k - M.R - 53.02) / ST) + 1), sy = (h / k - M.R - 53.02) / (rows - 1), D = [], id = {};
    if (still) t = 3;
    for (let r = 0; r < rows; r++) for (let c = 0; c < want - (r % 2); c++) {
      const x = M.R + (c * 2 + r % 2) * ST, y = M.R + r * sy, n = D.length;
      const v = Math.sin(x * .0042 + t * .55) + Math.sin(y * .0068 - t * .42 + x * .0021) + Math.sin((x + y) * .0031 - t * .33);
      let goal = clamp(v * .42 + .32);
      if (at2) goal = Math.max(goal, clamp(1.25 - Math.hypot(at2[0] / k - x, at2[1] / k - y) / 210));
      warm[n] = dt ? mix(warm[n] === undefined ? goal : warm[n], goal, 1 - Math.exp(-dt * 4)) : warm[n] === undefined ? goal : warm[n];
      const q = warm[n]; id[r + "," + c] = n;
      D.push(M.drop(x, y, "#fff", { s: mix(.3, 1, io(q)), t: 1 - .75 * io(q) }));
    }
    const L = [];
    for (let r = 0; r < rows - 1; r++) for (let c = 0; c < want - (r % 2); c++) [r % 2 ? c : c - 1, r % 2 ? c + 1 : c].forEach(c2 => { const a = id[r + "," + c], b = id[(r + 1) + "," + c2]; if (b !== undefined) L.push([a, b, clamp((Math.min(warm[a], warm[b]) - .45) * 2.4)]); });
    g.scale(k, k); M.paint(g, { drops: D, links: L });
  });
  fd.classList.add("is-live");
  if (!still) { const go = e => { const b = fd.getBoundingClientRect(); at2 = [e.clientX - b.left, e.clientY - b.top]; }; fd.addEventListener("pointermove", go); fd.addEventListener("pointerdown", go); ["pointerleave", "pointercancel"].forEach(n => fd.addEventListener(n, () => { at2 = null; })); }

  /* plants: the leaves open once when reached */
  const row = book.querySelector(".ig-row");
  if (!still && "IntersectionObserver" in window) {
    row.classList.add("is-seed");
    const io = new IntersectionObserver(es => {
      if (!es.some(e => e.isIntersecting)) return;
      io.disconnect(); row.classList.add("is-up"); row.classList.remove("is-seed");
    }, { threshold: .15 });
    io.observe(row); lean(row, 7);
  }

  const say = book.querySelector(".ig-say"), first = say.textContent; let t;
  $$(".ig-c").forEach(b => b.addEventListener("click", async () => {
    let ok = true; try { await navigator.clipboard.writeText(b.dataset.hex); } catch (e) { ok = false; }
    say.textContent = ok ? b.dataset.hex + " copied" : b.dataset.hex;
    clearTimeout(t); t = setTimeout(() => { say.textContent = first; }, 2200);
  }));

  /* type: Aa, the pair apart, the name, the line. Runs only while on screen; a click holds it */
  const film = book.querySelector(".ig-film"), cuts = [["aa", 1500], ["apart", 1500], ["name", 2400], ["line", 2800]];
  if (!still && "IntersectionObserver" in window) {
    let at = 0, seen = false, held = false, tick;
    const play = () => { clearTimeout(tick); if (seen && !held) { film.dataset.f = cuts[at][0]; tick = setTimeout(() => { at = (at + 1) % cuts.length; play(); }, cuts[at][1]); } };
    new IntersectionObserver(es => { const on = es[0].isIntersecting; if (on && !seen) at = 0; seen = on; play(); }, { threshold: .1 }).observe(film);
    film.addEventListener("click", () => { held = !held; film.classList.toggle("is-held", held); play(); });
  }

  const shirt = book.querySelector(".ig-shirt"), inks = $$(".ig-inks button");
  inks.forEach(b => b.addEventListener("click", () => { shirt.style.setProperty("--ink", b.dataset.hex); press(inks, b); }));
})();
