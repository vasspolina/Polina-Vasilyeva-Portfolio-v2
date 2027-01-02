/* Willow and Wu: the title in motion. Every frame is a function of its own time, so each can stop, start and be drawn still. */
(() => {
  const NS = "http://www.w3.org/2000/svg", still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const G = JSON.parse(document.querySelector("[data-glyphs]").dataset.glyphs), N = G.length, CAP = 253.1, LINE = G[N - 1][0] + G[N - 1][2];
  const el = (n, at, to) => { const e = document.createElementNS(NS, n); for (const k in at) e.setAttribute(k, at[k]); to && to.append(e); return e; };
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), ease = v => 1 - (1 - clamp(v)) ** 3;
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
    /* over a still: the title, typed under the faces */
    title(h) { const s = svg(h, 100, 100), L = lockup(s, 6, 94 - LH(37), 37); return [7, t => L.show(t < 5.6 ? Math.floor((t - .6) * 9) : N - Math.floor((t - 5.6) * 16), t > .6 && t < 6.4), 4]; },
    /* WU, row under row, then gone from the top */
    stack(h) {
      const s = svg(h, 100, 100), R = 6, w = G[N - 1][0] + G[N - 1][2] - G[9][0], cap = 13.1, z = cap / CAP, x = (100 - w * z) / 2, rows = [...Array(R)].map((_, i) => { const o = word(s, x, 5 + i * 15.38, z, 9, N); o.show(0, 2, false); return o; });
      return [4.6, t => rows.forEach((o, i) => o.g.style.opacity = t < 2.6 ? +(t > .2 + i * .16) : 1 - clamp((t - 2.6 - i * .16) / .5)), 2];
    },
    /* W, drawn by its edge, then filled */
    draw(h) {
      const s = svg(h, 100, 100), z = 76 / CAP, g = el("g", { transform: `translate(${50 - G[0][2] * z / 2} 12) scale(${z})` }, s), d = document.querySelector("#wk0 path").getAttribute("d");
      const p = el("path", { d, fill: "none", "stroke-width": 1.5, pathLength: 1, "stroke-dasharray": 1 }, g), f = el("path", { d, fill: "currentColor" }, g);
      p.style.vectorEffect = "none"; p.setAttribute("stroke-width", 2.4);
      return [6, t => { p.setAttribute("stroke-dashoffset", 1 - ease(t / 2.4)); f.style.display = t > 2.6 && t < 5.4 ? "" : "none"; p.style.display = t < 5.4 ? "" : "none"; }, 3];
    },
    /* one letter at a time, in reading order */
    letters(h) {
      const s = svg(h, 100, 100), z = 76 / CAP, us = G.map((q, i) => el("use", { href: "#wk" + i, transform: `translate(${50 - q[2] * z / 2} ${12 + q[1] * z}) scale(${z})` }, s));
      return [N * .42, t => us.forEach((u, i) => u.style.display = i === Math.min(N - 1, Math.floor(t / .42)) ? "" : "none"), 0];
    },
    /* the edges of a W, apart, closing into one */
    echo(h) {
      const s = svg(h, 100, 100), z = 76 / CAP, K = 5, us = [...Array(K)].map(() => el("use", { href: "#wk9", fill: "none", stroke: "currentColor", "stroke-width": 2.4 }, s));
      return [5, t => { const o = 4 * (1 - ease((t - .5) / 1.6) + ease((t - 3.6) / 1.2)); us.forEach((u, i) => u.setAttribute("transform", `translate(${50 - G[9][2] * z / 2 + (i - (K - 1) / 2) * o} 12) scale(${z})`)); }, 0];
    },
    /* the lines empty from the left, and come back */
    leave(h) {
      const s = svg(h, 100, 100), z = 88 / LINE, R = 6, rows = [...Array(R)].map((_, i) => word(s, 6, 6 + i * (88 - CAP * z) / (R - 1), z));
      return [5.4, t => rows.forEach((w, i) => { const v = (t - .1 - i * .12) * 13; t < 3.2 ? w.show(0, clamp(Math.floor(v), 0, N), v > 0 && v < N) : w.show(clamp(Math.floor((t - 3.2 - (R - 1 - i) * .12) * 13), 0, N), N, false); }), 2.6];
    },
    /* once, as it arrives */
    line(h) { const s = svg(h, LINE, 257), w = word(s, 0, 2, 1); return [Infinity, t => w.show(0, clamp(Math.floor((t - .3) * 10), 0, N), t > .3 && t < .3 + N / 10), 9]; }
  };

  const parts = [...document.querySelectorAll("[data-wk]")].filter(h => make[h.dataset.wk]).map((h, i) => ({ h, t: h.dataset.wk === "title" ? i * .7 : 0, on: false, w: 0 }));
  const set = p => { p.w = p.h.clientWidth; [p.len, p.draw, p.rest] = make[p.h.dataset.wk](p.h); p.draw(still ? p.rest : p.t %= p.len); };
  parts.forEach(set);
  addEventListener("resize", () => parts.forEach(p => { if (p.h.dataset.wk === "open" && (p.h.clientWidth !== p.w || innerWidth > 800)) set(p); }));
  if (still) return;
  let last = 0, q = 0;
  const tick = now => {
    const dt = Math.min(.1, (now - last) / 1000); last = now; q = 0;
    parts.forEach(p => { if (p.on) { p.t += dt; if (p.t >= p.len) p.t -= p.len; p.draw(p.t); } });
    if (parts.some(p => p.on)) q = requestAnimationFrame(tick);
  };
  const io = new IntersectionObserver(es => { es.forEach(e => parts.find(p => p.h === e.target).on = e.isIntersecting); if (!q) { last = performance.now(); q = requestAnimationFrame(tick); } }, { threshold: .05 });
  parts.forEach(p => io.observe(p.h));
})();
