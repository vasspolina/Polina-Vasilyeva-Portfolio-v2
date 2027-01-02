/* Pratt Young Alumni: the name falls and piles up with the pieces of the stickers; any piece can be picked up and thrown.
   A small rigid-body solver: convex parts, separating axes, clipped contacts, impulses carried from step to step. */
(() => {
  const panel = document.querySelector(".yt-pile"); if (!panel) return;
  const svg = panel.querySelector("svg"), D = JSON.parse(panel.querySelector(".yt-data").textContent), els = [...svg.querySelectorAll(".yt")];
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches, name = D.b.filter(b => b.h).length;
  let W = 0, H = 0, k = 1, G = 0, B = [], pairs = new Map(), held = null, phase = "name", clock = 0, calm = 0, raf = 0, last = 0, seed = 7;
  const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647, cross = (a, b) => a[0] * b[1] - a[1] * b[0], turn = p => { let a = 0; p.forEach((v, i) => a += cross(v, p[(i + 1) % p.length])); return a; };
  const hull = P => { const S = [...P].sort((a, b) => a[0] - b[0] || a[1] - b[1]), half = Q => { const h = []; for (const p of Q) { while (h.length > 1 && (h[h.length - 1][0] - h[h.length - 2][0]) * (p[1] - h[h.length - 2][1]) - (h[h.length - 1][1] - h[h.length - 2][1]) * (p[0] - h[h.length - 2][0]) <= 0) h.pop(); h.push(p); } return h.slice(0, -1); }; return [...half(S), ...half(S.reverse())]; };

  /* a body: its parts round its centre of mass, in pixels */
  const body = (d, el) => {
    const parts = d.p.map(p => hull(p).map(([x, y]) => [x * k, y * k])); let m = 0, cx = 0, cy = 0, I = 0;
    parts.forEach(p => p.forEach((a, i) => { const b = p[(i + 1) % p.length], c = cross(a, b) / 2; m += c; cx += c * (a[0] + b[0]) / 3; cy += c * (a[1] + b[1]) / 3; })); cx /= m; cy /= m;
    parts.forEach(p => { p.forEach(v => { v[0] -= cx; v[1] -= cy; }); p.forEach((a, i) => { const b = p[(i + 1) % p.length]; I += cross(a, b) * (a[0] * a[0] + a[0] * b[0] + b[0] * b[0] + a[1] * a[1] + a[1] * b[1] + b[1] * b[1]) / 12; }); });
    return { el, parts, cx, cy, im: 1 / m, ii: 1 / I, r: Math.max(...parts.flat().map(v => Math.hypot(...v))), x: 0, y: 0, a: 0, vx: 0, vy: 0, w: 0, on: false, home: d.h };
  };
  const wall = (x, y, w, h) => ({ parts: [[[-w, -h], [w, -h], [w, h], [-w, h]]], x, y, a: 0, vx: 0, vy: 0, w: 0, im: 0, ii: 0, r: Math.hypot(w, h), on: true });
  const pose = b => { const c = Math.cos(b.a), s = Math.sin(b.a); b.P = b.parts.map(p => { const v = p.map(([x, y]) => [b.x + x * c - y * s, b.y + x * s + y * c]); let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9; for (const [x, y] of v) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); } v.box = [x0, y0, x1, y1]; return v; }); };

  /* contacts of two convex parts; the normal points from p to q */
  const normal = (p, i) => { const a = p[i], b = p[(i + 1) % p.length], x = b[0] - a[0], y = b[1] - a[1], l = Math.hypot(x, y) || 1; return [y / l, -x / l]; };
  const gap = (p, q) => { let best = -1e9, at = 0; for (let i = 0; i < p.length; i++) { const n = normal(p, i); let m = 1e9; for (const v of q) m = Math.min(m, (v[0] - p[i][0]) * n[0] + (v[1] - p[i][1]) * n[1]); if (m > best) { best = m; at = i; } } return [best, at]; };
  const meet = (p, q) => {
    if (p.box[2] < q.box[0] || q.box[2] < p.box[0] || p.box[3] < q.box[1] || q.box[3] < p.box[1]) return [];
    const A = gap(p, q); if (A[0] > 0) return []; const C = gap(q, p); if (C[0] > 0) return [];
    const f = C[0] > A[0] + .1, [R, S, e] = f ? [q, p, C[1]] : [p, q, A[1]], n = normal(R, e), a = R[e], b = R[(e + 1) % R.length], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, t = [(b[0] - a[0]) / l, (b[1] - a[1]) / l];
    let j = 0, m = 1e9; for (let i = 0; i < S.length; i++) { const o = normal(S, i), d = o[0] * n[0] + o[1] * n[1]; if (d < m) { m = d; j = i; } }
    let c = [S[j], S[(j + 1) % S.length]];
    for (const [o, g] of [[a, 1], [b, -1]]) { const d = c.map(v => ((v[0] - o[0]) * t[0] + (v[1] - o[1]) * t[1]) * g); if (d[0] < 0 && d[1] < 0) return []; if (d[0] < 0 || d[1] < 0) { const u = d[0] / (d[0] - d[1]), v = [c[0][0] + (c[1][0] - c[0][0]) * u, c[0][1] + (c[1][1] - c[0][1]) * u]; c = d[0] < 0 ? [v, c[1]] : [c[0], v]; } }
    return c.map((v, i) => ({ v, d: (v[0] - a[0]) * n[0] + (v[1] - a[1]) * n[1], n: f ? [-n[0], -n[1]] : n, id: (f ? 1e6 : 0) + e * 1e3 + j * 2 + i })).filter(o => o.d <= 0);
  };
  const push = (b, c, x, y, s) => { b.vx += x * b.im * s; b.vy += y * b.im * s; b.w += (c[0] * y - c[1] * x) * b.ii * s; };
  const step = dt => {
    const live = B.filter(b => b.on), next = new Map(), C = [];
    for (const b of live) { if (b.im) { b.vy += G * dt; b.w *= .998; } pose(b); }
    for (let i = 0; i < live.length; i++) for (let j = i + 1; j < live.length; j++) {
      const a = live[i], b = live[j]; if (!a.im && !b.im) continue; if (a.im && b.im && Math.hypot(a.x - b.x, a.y - b.y) > a.r + b.r) continue;
      a.P.forEach((p, m) => b.P.forEach((q, n) => { for (const c of meet(p, q)) {
        const key = `${B.indexOf(a)},${B.indexOf(b)},${m},${n},${c.id}`, old = pairs.get(key), ra = [c.v[0] - a.x, c.v[1] - a.y], rb = [c.v[0] - b.x, c.v[1] - b.y], t = [-c.n[1], c.n[0]];
        const mass = u => 1 / (a.im + b.im + cross(ra, u) ** 2 * a.ii + cross(rb, u) ** 2 * b.ii), o = { a, b, ra, rb, n: c.n, t, mn: mass(c.n), mt: mass(t), bias: Math.min(H, .18 / dt * Math.max(0, -c.d - .6)), pn: old ? old.pn : 0, pt: old ? old.pt : 0 };
        const x = o.n[0] * o.pn + t[0] * o.pt, y = o.n[1] * o.pn + t[1] * o.pt; push(a, ra, x, y, -1); push(b, rb, x, y, 1); next.set(key, o); C.push(o);
      } }));
    }
    const hit = held && { c: Math.cos(held.b.a), s: Math.sin(held.b.a) };
    if (hit) { const b = held.b, r = hit.r = [held.l[0] * hit.c - held.l[1] * hit.s, held.l[0] * hit.s + held.l[1] * hit.c]; let x = (held.x - b.x - r[0]) * 14, y = (held.y - b.y - r[1]) * 14, v = Math.hypot(x, y), m = H * 4; if (v > m) { x *= m / v; y *= m / v; } hit.v = [x, y]; hit.p = [0, 0]; hit.m = 1 / (b.im + (r[0] ** 2 + r[1] ** 2) * b.ii * .5); hit.max = G * dt * 30 / b.im; }
    for (let z = 0; z < 10; z++) {
      if (hit) { const b = held.b, r = hit.r, o = hit.p, x = o[0] + (hit.v[0] - b.vx + b.w * r[1]) * hit.m, y = o[1] + (hit.v[1] - b.vy - b.w * r[0]) * hit.m, s = Math.min(1, hit.max / (Math.hypot(x, y) || 1)); hit.p = [x * s, y * s]; push(b, r, hit.p[0] - o[0], hit.p[1] - o[1], 1); }
      for (const c of C) {
        const { a, b, ra, rb, n, t } = c; let x = b.vx - b.w * rb[1] - a.vx + a.w * ra[1], y = b.vy + b.w * rb[0] - a.vy - a.w * ra[0], p = Math.max(0, c.pn + (c.bias - x * n[0] - y * n[1]) * c.mn), d = p - c.pn; c.pn = p;
        push(a, ra, n[0] * d, n[1] * d, -1); push(b, rb, n[0] * d, n[1] * d, 1);
        x = b.vx - b.w * rb[1] - a.vx + a.w * ra[1]; y = b.vy + b.w * rb[0] - a.vy - a.w * ra[0]; p = Math.max(-.45 * c.pn, Math.min(.45 * c.pn, c.pt - (x * t[0] + y * t[1]) * c.mt)); d = p - c.pt; c.pt = p;
        push(a, ra, t[0] * d, t[1] * d, -1); push(b, rb, t[0] * d, t[1] * d, 1);
      }
    }
    let fast = 0; const top = H * 3.5;
    for (const b of live) if (b.im) { const v = Math.hypot(b.vx, b.vy); if (v > top) { b.vx *= top / v; b.vy *= top / v; } b.w = Math.max(-14, Math.min(14, b.w)); b.x += b.vx * dt; b.y += b.vy * dt; b.a += b.w * dt; fast = Math.max(fast, v, Math.abs(b.w) * b.r); if (b.y > H + b.r || b.x < -b.r || b.x > W + b.r) { b.x = W / 2; b.y = -b.r; b.vx = b.vy = 0; } }
    pairs = next; calm = fast < H * .02 ? calm + dt : 0;
  };

  const draw = b => b.el.setAttribute("transform", `translate(${b.x.toFixed(2)} ${b.y.toFixed(2)}) rotate(${(b.a * 180 / Math.PI).toFixed(2)}) scale(${k.toFixed(5)}) translate(${(-b.cx / k).toFixed(1)} ${(-b.cy / k).toFixed(1)})`);
  const show = () => B.forEach(b => { if (!b.el) return; b.el.setAttribute("visibility", b.on || b.home ? "visible" : "hidden"); draw(b); });
  const spot = b => { const x0 = (W - D.w * k) / 2, y0 = (H - (D.l + 700) * k) / 2; return [x0 + b.home[0] * k + b.cx, y0 + b.home[1] * k + b.cy]; };
  const stand = () => { B.forEach(b => { b.vx = b.vy = b.w = 0; if (b.home) { [b.x, b.y] = spot(b); b.a = 0; b.on = false; } else if (b.el) b.on = false; }); phase = "name"; clock = 0; pairs.clear(); show(); };
  const drop = () => {
    phase = "fall"; clock = 0; calm = 0; let y = 0;
    B.forEach((b, i) => { if (!b.el) return; b.on = true; b.w = (rnd() - .5) * 3; b.vx = (rnd() - .5) * H * .3; b.vy = 0; if (b.home) return; const q = b.r + rnd() * (W - 2 * b.r); b.x = Math.max(b.r, Math.min(W - b.r, q)); b.a = rnd() * 6.28; y -= H * .13; b.y = y - b.r; });
  };
  const back = () => { phase = "back"; clock = 0; B.forEach((b, i) => { if (!b.el) return; b.on = !b.home; b.from = [b.x, b.y, Math.atan2(Math.sin(b.a), Math.cos(b.a))]; b.to = b.home ? [...spot(b), 0] : [b.x, b.y - H - b.r * 2, b.from[2]]; b.i = i % name; }); };
  const ease = p => p < .5 ? 4 * p ** 3 : 1 - (2 - 2 * p) ** 3 / 2;
  const tick = now => {
    raf = requestAnimationFrame(tick); const dt = Math.min(.034, (now - last) / 1000 || .016); last = now; clock += dt;
    if (phase === "name") { if (clock > 1.5) drop(); return; }
    if (phase === "back") { let done = true; B.forEach(b => { if (!b.el) return; const p = Math.min(1, Math.max(0, (clock - b.i * .05) / 1.1)), e = ease(p); if (p < 1) done = false; [b.x, b.y, b.a] = b.from.map((v, i) => v + (b.to[i] - v) * e); }); show(); if (done) stand(); return; }
    if (calm > .6 && !held) { if (clock > 14) back(); return; }        // the pile rests, then stands up as the name again
    step(dt / 2); step(dt / 2); show();
  };
  const lay = () => {
    const w = panel.clientWidth, h = panel.clientHeight; if (!w || !h || w === W && Math.abs(h - H) < 90) return;
    W = w; H = h; k = Math.min(W * .92 / D.w, H * .235 / 700); G = H * 2.2; held = null; svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
    B = D.b.map((d, i) => body(d, els[i])); B.push(wall(W / 2, H + 400, W * 2, 400), wall(-400, 0, 400, H * 9), wall(W + 400, 0, 400, H * 9)); stand();
    if (still) { drop(); for (let i = 0; i < 1500 && calm < .5; i++) step(1 / 120); show(); }
  };
  new ResizeObserver(lay).observe(panel); lay();

  /* pick a piece up and throw it; a finger that moves up or down still scrolls the page */
  const at = e => { const r = svg.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };
  svg.addEventListener("pointerdown", e => {
    const g = e.target.closest(".yt"), b = g && B[els.indexOf(g)]; if (!b || phase === "back" || e.button) return; if (phase === "name") drop();
    e.preventDefault(); const [x, y] = at(e), c = Math.cos(-b.a), s = Math.sin(-b.a), u = x - b.x, v = y - b.y; held = { b, x, y, l: [u * c - v * s, u * s + v * c] }; calm = 0; clock = 0; svg.setPointerCapture(e.pointerId); svg.classList.add("is-held");
  });
  svg.addEventListener("pointermove", e => { if (held) { [held.x, held.y] = at(e); calm = 0; } });
  const let_ = () => { if (!held) return; held = null; calm = 0; clock = 0; svg.classList.remove("is-held"); if (still) { for (let i = 0; i < 900 && calm < .5; i++) step(1 / 120); show(); } };
  for (const n of ["pointerup", "pointercancel"]) svg.addEventListener(n, let_);
  if (still) svg.addEventListener("pointermove", () => { if (held) { step(1 / 120); step(1 / 120); show(); } });
  else new IntersectionObserver(e => { cancelAnimationFrame(raf); if (e[e.length - 1].isIntersecting) { last = performance.now(); raf = requestAnimationFrame(tick); } else if (phase !== "name") stand(); }, { threshold: .25 }).observe(panel);
})();
