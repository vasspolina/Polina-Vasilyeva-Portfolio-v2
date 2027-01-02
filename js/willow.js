/* Willow and Wu: the title in motion. Every frame is a function of its own time, so each can stop, start and be drawn still. */
(() => {
  const NS = "http://www.w3.org/2000/svg", still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const G = JSON.parse(document.querySelector("[data-glyphs]").dataset.glyphs), N = G.length, CAP = 253.1, LINE = G[N - 1][0] + G[N - 1][2];
  const el = (n, at, to) => { const e = document.createElementNS(NS, n); for (const k in at) e.setAttribute(k, at[k]); to && to.append(e); return e; };
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  const svg = (h, w, H) => { h.querySelector(".wk-s")?.remove(); return el("svg", { class: "wk-s", viewBox: `0 0 ${w} ${H}`, "aria-hidden": "true" }, h); };

  /* letters a to b of the line; show(from, to, cursor) */
  const word = (to, x, y, z, a = 0, b = N) => {
    const g = el("g", { transform: `translate(${x} ${y}) scale(${z})` }, to), x0 = G[a][0];
    const us = G.slice(a, b).map((q, i) => el("use", { href: "#wk" + (a + i), x: q[0] - x0, y: q[1] }, g)), c = el("rect", { y: CAP - 30, width: 96, height: 30 }, g);
    let was = "";
    return { g, n: b - a, show(from, upto, cur) {
      const k = from + "," + upto + "," + cur; if (k === was) return; was = k;
      us.forEach((u, i) => u.style.display = i >= from && i < upto ? "" : "none");
      c.style.display = cur ? "" : "none"; if (cur) c.setAttribute("x", upto ? G[a + upto - 1][0] - x0 + G[a + upto - 1][2] + 14 : 0);
    } };
  };
  /* the two lines of the lockup, set to a width */
  const lockup = (to, x, y, w) => {
    const z = w / (G[5][0] + G[5][2]), A = word(to, x, y, z, 0, 6), B = word(to, x, y + 296.4 * z, z, 6, N);
    return { show(n, cur) { A.show(0, clamp(n, 0, 6), cur && n < 6); B.show(0, clamp(n - 6, 0, 5), cur && n >= 6 && n < N); } };
  };
  const LH = w => w * 549.5 / (G[5][0] + G[5][2]);

  const mix = (a, b, v) => a + (b - a) * v, io = v => { v = clamp(v); return v < .5 ? 8 * v ** 4 : 1 - 8 * (1 - v) ** 4; };

  const make = {
    /* typed in a falling diagonal; AND WU is taken back and typed again; the rows empty from the left; the title, whole */
    open(h) {
      const W = h.clientWidth, H = h.clientHeight, pad = parseFloat(getComputedStyle(h.parentNode).paddingLeft) || 20, cols = W > 800 ? 2 : 1, top = W > 800 ? 92 : 84;
      const gap = 170, z = (W - pad * 2) / (LINE * cols + gap * (cols - 1)), cap = CAP * z, R = Math.max(1, Math.floor((H - top - pad - cap) / (cap * 1.17)) + 1), step = R > 1 ? (H - top - pad - cap) / (R - 1) : 0;
      const s = svg(h, W, H), cells = [];
      for (let r = 0; r < R; r++) for (let c = 0; c < cols; c++) cells.push([r, c, word(s, pad + c * (LINE + gap) * z, top + r * step, z)]);
      const lw = Math.min(W - pad * 2, (H - top - pad) / LH(1)), L = lockup(s, (W - lw) / 2, top + (H - top - pad - LH(lw)) / 2, lw);
      const q = .9 / R, t1 = 2.9, t2 = t1 + 1.1, t3 = t2 + 2, t4 = t3 + 2.1, end = t4 + 5;
      return [end, t => {
        for (const [r, c, w] of cells) {
          let a = 0, b = 0, cur = false;
          if (t < t1) { const v = (t - r * q - c * .3) * 13; b = clamp(Math.floor(v), 0, N); cur = v > 0 && b < N; }
          else if (t < t2) { b = clamp(N - Math.floor((t - t1) * 14), 6, N); cur = b < N && !(b === 6 && Math.floor(t * 5) % 2); }
          else if (t < t3) { b = clamp(6 + Math.floor((t - t2 - r * q * .6) * 13), 6, N); cur = b < N; }
          else if (t < t4) { a = clamp(Math.floor((t - t3 - r * q - c * .2) * 16), 0, N); b = N; }
          w.show(a, b, cur);
        }
        const v = t - t4; L.show(v < 0 ? 0 : v < 4.2 ? Math.floor(v * 13) : N - Math.floor((v - 4.2) * 18), v > 0 && v < 4.9);
      }, t1 - .2];
    },
    /* the film titles: every letter turns over in its own slot. WILLOW and AND WU slide apart,
       and the credits roll through the gap between them one at a time; the cast takes turns in one place */
    reel(h) {
      const W = h.clientWidth, H = h.clientHeight, s = svg(h, W, H), TW = [G[5][0] + G[5][2], LINE - G[6][0]], small = W < 800;
      if (still) { const th = Math.min(H * .6, LH(W)), cw = Math.min(W, H * 1.15), ch = cw * 297 / 1882, y = (H - th * 1.12 - ch) / 2; lockup(s, (W - th / 549.5 * TW[0]) / 2, y, th / 549.5 * TW[0]).show(N, false); el("image", { href: h.dataset.credits, x: (W - cw) / 2, y: y + th * 1.12, width: cw, height: ch }, s); return [1, () => {}, 0]; }
      const defs = el("defs", {}, s), slot = (id, y, hh) => { el("rect", { x: -400, width: 30000, y, height: hh }, el("clipPath", { id }, defs)); return `url(#${id})`; };
      const z = Math.min(H * (small ? .27 : .34) / CAP, W * .8 / TW[0]), S = CAP * 1.16, set = (n, y) => n.setAttribute("transform", `translate(0 ${y.toFixed(1)})`);
      const T = JSON.parse(h.dataset.type), hold = [2.3, 2.7, 5.7, 2.6, 2.5], t1 = 2, at = hold.map((_, k) => t1 + hold.slice(0, k).reduce((a, b) => a + b, 0)), t2 = at[4] + hold[4], t3 = t2 + 2.2;
      const rows = [[0, 6], [6, N]].map(([a, b], r) => {
        const g = el("g", {}, s), c = el("g", { "clip-path": slot("wkr" + r, -7, CAP + 14) }, g), w = TW[r] * z, mid = (W - TW[0] * z) / 2, y0 = (H - LH(TW[0] * z)) / 2 + r * 296.4 * z;
        const us = G.slice(a, b).map((q, i) => [0, 1].map(() => el("use", { href: "#wk" + (a + i), x: q[0] - G[a][0], y: q[1] }, el("g", {}, c))).map(u => u.parentNode));
        return t => {
          let x = mid; at.forEach((v, k) => x = mix(x, (k + r) % 2 ? W - w : 0, io((t - v) / .9))); x = mix(x, mid, io((t - t2) / .9));
          const y = mix(y0, r ? H - CAP * z : 0, io((t - t1) / .9) - io((t - t2) / .9));
          g.setAttribute("transform", `translate(${x.toFixed(2)} ${y.toFixed(2)}) scale(${z})`);
          us.forEach(([p, q], i) => {
            const d = (a + i) * .035, turn = v => io((t - v - d) / .75), f = [...at, t2].reduce((n, v) => n + turn(v), 0) % 1, e = turn(.2), o = turn(t3);
            set(p, e < 1 ? S * (1 - e) : o ? -S * o : -S * f); q.style.display = f && e >= 1 && !o ? "" : "none"; set(q, S * (1 - f));
          });
        };
      });
      /* a credit: letters and spaces as set on the poster, a thousand units to the size */
      const gap = H - CAP * z * 2, sp = 228, one = Math.max(...T.c.map(([r, n]) => r[0] + sp + Math.max(...n.map(v => v[0])))), two = Math.max(...T.c.flatMap(([r, n]) => [r[0], ...n.map(v => v[0])]));
      const k = Math.min(W / (small ? two : one), gap * (small ? .3 : .42) / 800), cs = slot("wkc", -260, 1100), D = 1120;
      const run = ([w, ls], x, y, from, to) => {
        const g = el("g", { transform: `translate(${x} ${y}) scale(${k} ${-k})`, "clip-path": cs }, s), ps = ls.map(([c, dx]) => el("path", { d: T.g[c], transform: `translate(${dx} 0)` }, el("g", {}, g)).parentNode);
        return t => {
          const on = t > from && t < to + 1.3; g.style.display = on ? "" : "none"; if (!on) return;
          ps.forEach((p, i) => set(p, -D * (1 - io((t - from - i * .022) / .65)) + D * io((t - to - i * .022) / .65)));
        };
      };
      const runs = T.c.flatMap(([role, names], i) => {
        const a = at[i] + .3, end = at[i] + hold[i] - .25, right = i % 2, base = H / 2 + 800 * k / 2, lead = 1080 * k / 2, each = (end - a) / names.length;
        const x = w => right ? W - w * k : 0;
        return [run(role, small ? x(role[0]) : x(role[0] + sp + names[0][0]), small ? base - lead : base, a, end),
          ...names.map((n, j) => run(n, small ? x(n[0]) : x(role[0] + sp + n[0]) + (role[0] + sp) * k, small ? base + lead : base, a + .12 + j * each, j < names.length - 1 ? a + (j + 1) * each : end))];
      });
      return [t3 + 1.5, t => { rows.forEach(f => f(t)); runs.forEach(f => f(t)); }, 0];
    },
    /* the phone: an Instagram ad in three parts. The poster builds; the title is typed three times down the page; the other two stills, with the credits.
       Every still has the shape of the main poster's pictures, 1911 by 658 */
    ad(h) {
      const s = h.querySelector(".wk-ad"); s.querySelector(".wk-live")?.remove();
      const A = h.dataset.a, L = el("g", { class: "wk-live", fill: "#000" }, s), X = 40.8, W = 204.4, PH = W * 658 / 1911, Z = W / (G[5][0] + G[5][2]), TH = 549.5 * Z, D = 4.6, gap = 29, top = 112, y2 = top + PH + gap, y3 = y2 + TH + gap;
      const txt = (x, y, t, at) => { const e = el("text", { x, y, "font-family": "-apple-system, 'SF Pro Text', 'Helvetica Neue', sans-serif", ...at }, L); e.textContent = t; };
      const bars = [0, 1, 2].map(i => { const w = (236 - 8) / 3, x = 25 + i * (w + 4), q = { x, y: 52, height: 1.8, rx: .9 }; el("rect", { ...q, width: w, "fill-opacity": .2 }, L); return [el("rect", { ...q, width: 0 }, L), w]; });
      el("circle", { cx: 36, cy: 72, r: 11 }, L); el("use", { href: "#wk0", fill: "#fff", transform: `translate(${36 - G[0][2] * .022} ${72 - CAP * .022}) scale(.044)` }, L);
      txt(53, 70.5, "Willow and Wu", { "font-size": 10, "font-weight": 600 }); txt(53, 81.5, "Ad", { "font-size": 9 });
      [0, 1, 2].forEach(i => el("circle", { cx: 232 + i * 4, cy: 72, r: 1.1 }, L)); el("path", { d: "M252 67.5l9 9M261 67.5l-9 9", stroke: "#000", "stroke-width": 1.3 }, L);
      el("rect", { x: 93, y: 536, width: 100, height: 27, rx: 13.5 }, L); txt(143, 553.2, "Learn more", { "font-size": 10.5, "font-weight": 600, fill: "#fff", "text-anchor": "middle" });
      const shut = (id, x, y, w, hh) => { const c = el("rect", { x, y, width: w, height: 0 }, el("clipPath", { id }, L)); return v => { c.setAttribute("height", hh * v); c.setAttribute("y", y + hh * (1 - v) / 2); }; };
      const pic = (to, id, src, y, at) => { const f = shut(id, X, y, W, PH); const fh = W * at[1] / at[0]; el("image", { href: A + src, x: X, y: y - (fh - PH) * at[2], width: W, height: fh, "clip-path": `url(#${id})` }, to); return f; };   /* at: its own size, and where the strip is cut from it, 0 top to 1 foot */
      const a = el("g", {}, L), b = el("g", {}, L), c = el("g", {}, L);
      const a1 = pic(a, "wa1", "film-girl-960.webp", top, [1911, 658, 0]), a2 = pic(a, "wa2", "film-man-960.webp", y3, [1911, 687, 1]), at = lockup(a, X, y2, W);
      const c1 = pic(c, "wa3", "film-desk-full.webp", top, [955, 652, .07]), c2 = pic(c, "wa4", "film-tunnel-full.webp", y3, [956, 696, 1]), ct = lockup(c, X, y2, W);
      const cw = W * 1882 / 1878, cy = y3 + PH + 6, ch = cw * 297 / 1882, cut = [0, 73, 148, 223, 297];
      const cr = cut.slice(1).map((v, i) => { const q = el("rect", { x: X - 2, y: cy + cut[i] / 297 * ch, width: 0, height: (v - cut[i]) / 297 * ch }, el("clipPath", { id: "wac" + i }, L)); el("image", { href: A + "credits-k.webp", x: X - W * 4 / 1878, y: cy, width: cw, height: ch, "clip-path": `url(#wac${i})` }, c); return q; });
      const R = 6, rows = [...Array(R)].map((_, i) => word(b, X, top + i * 296.4 * Z, Z, i % 2 * 6, i % 2 ? N : 6));
      return [D * 3, t => {
        const k = Math.floor(t / D), u = t - k * D, out = 1 - io((u - D + .55) / .5);
        bars.forEach(([r, w], i) => r.setAttribute("width", w * clamp(t / D - i)));
        [a, b, c].forEach((g, i) => g.style.display = i === k ? "" : "none");
        if (k === 1) rows.forEach((w, i) => { const v = (u - .1 - i * .2) * 9, n = w.n; u < 3.2 ? w.show(0, clamp(Math.floor(v), 0, n), v > 0 && v < n) : w.show(clamp(Math.floor((u - 3.2 - (R - 1 - i) * .1) * 11), 0, n), n, false); });
        else {
          const [p, q, l] = k ? [c1, c2, ct] : [a1, a2, at], v = u > D - .6 ? N - Math.floor((u - D + .6) * 24) : Math.floor((u - .6) * 11);
          p(io((u - .05) / .9) * out); q(io((u - 1.2) / .9) * out); l.show(clamp(v, 0, N), v > 0 && v < N);
          if (k) cr.forEach((r, i) => r.setAttribute("width", (cw + 4) * io((u - 1.9 - i * .16) / .7) * out));
        }
      }, D * 3 - .8];
    }
  };

  const parts = [...document.querySelectorAll("[data-wk]")].filter(h => make[h.dataset.wk]).map(h => ({ h, t: 0, on: false, w: 0 }));
  const set = p => { p.w = p.h.clientWidth; [p.len, p.draw, p.rest] = make[p.h.dataset.wk](p.h); p.draw(still ? p.rest : p.t %= p.len); };
  parts.forEach(set);
  addEventListener("resize", () => parts.forEach(p => { if (/open|reel/.test(p.h.dataset.wk) && (p.h.clientWidth !== p.w || innerWidth > 800)) set(p); }));
  if (still) return;
  let last = 0, q = 0;
  const tick = now => {
    const dt = Math.min(.1, (now - last) / 1000); last = now; q = 0;
    parts.forEach(p => { if (p.on) { p.t += dt; if (p.t >= p.len) p.t -= p.len; p.draw(p.t); } });
    if (parts.some(p => p.on)) q = requestAnimationFrame(tick);
  };
  const seen = new IntersectionObserver(es => { es.forEach(e => parts.find(p => p.h === e.target).on = e.isIntersecting); if (!q) { last = performance.now(); q = requestAnimationFrame(tick); } }, { threshold: .05 });
  parts.forEach(p => seen.observe(p.h));
})();
