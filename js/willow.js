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

  const mix = (a, b, v) => a + (b - a) * v, io = v => { v = clamp(v); return v < .5 ? 8 * v ** 4 : 1 - 8 * (1 - v) ** 4; };
  /* R rows in a height H, top and height of each: the first fills it all, the rest push in and a swell runs down them */
  const swell = (R, H, gap, t) => {
    const w = [...Array(R)].map((_, i) => ease((t - .55 - i * .13) / .8) * (.1 + ((1 + Math.cos(2 * Math.PI * (i / R - (t - .9) / 2.3))) / 2) ** 3)); w[0] = mix(1, w[0], io(t - .5));
    const g = w.map(v => gap * clamp(v * 10)), free = H - g.slice(1).reduce((a, v) => a + v, 0), sum = w.reduce((a, v) => a + v, 0), k = ease(t / .7); let y = 0;
    return w.map((v, i) => { if (i) y += g[i]; const q = [y * k, v / sum * free * k]; y += v / sum * free; return q; });
  };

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
    /* WILLOW / AND WU, twice: typed in a falling diagonal, then emptied from the left */
    stack(h) {
      const s = svg(h, 100, 100), R = 4, z = 88 / (CAP + 296.4 * (R - 1)), rows = [...Array(R)].map((_, i) => word(s, 6, 6 + i * 296.4 * z, z, i % 2 * 6, i % 2 ? N : 6));
      return [5, t => rows.forEach((w, i) => { const v = (t - .1 - i * .22) * 9, n = w.n; t < 3.2 ? w.show(0, clamp(Math.floor(v), 0, n), v > 0 && v < n) : w.show(clamp(Math.floor((t - 3.2 - (R - 1 - i) * .18) * 9), 0, n), n, false); }), 2.6];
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
    /* the movie titles: one WILLOW fills the screen, rows push in under it and a swell runs down them, two rows push the rest away
       and become the title; it steps up, and the credits come under it line by line */
    reel(h) {
      const W = h.clientWidth, H = h.clientHeight, s = svg(h, W, H), R = 6, TW = G[5][0] + G[5][2], TH = 549.5, gap = H * .02;
      const rows = [...Array(R)].map((_, i) => { const o = word(s, 0, 0, 1, i % 2 * 6, i % 2 ? N : 6); o.show(0, 9, false); return o; });
     
      /* the title set to a height: rows 2 and 3 are its lines, the others lie shut above and below */
      const set = (top, hh) => { const z = Math.min(hh / TH, W / TW), y = top + (hh - TH * z) / 2; return rows.map((_, i) => i < 2 ? [0, 0, W] : i > 3 ? [H, 0, W] : [y + (i - 2) * 296.4 * z, CAP * z, TW * z]); };
      const cw = Math.min(W, H * 1.15), ch = cw * 297 / 1882, big = set(0, H), th = Math.min(H * .66, W / TW * TH), block = th + H * .09 + ch, small = set((H - block) / 2, th);
      const cy = (H + block) / 2 - ch, cut = [0, 73, 148, 223, 297], id = "wkc", defs = el("defs", {}, s);
      const clips = cut.slice(1).map((b, i) => el("rect", { x: (W - cw) / 2, y: cy + cut[i] / 297 * ch, height: (b - cut[i]) / 297 * ch, width: 0 }, el("clipPath", { id: id + i }, defs)));
      const lines = clips.map((_, i) => el("image", { href: h.dataset.credits, x: (W - cw) / 2, y: cy, width: cw, height: ch, "clip-path": `url(#${id + i})` }, s));
      const wave = t => swell(R, H, gap, t).map(q => [...q, W]);
      const blend = (a, b, v) => a.map((q, i) => q.map((n, j) => mix(n, b[i][j], v)));
      return [14, t => {
        let P = t < 4.3 ? wave(t) : t < 6.8 ? blend(wave(Math.min(t, 5.6)), big, io((t - 4.3) / 1.3)) : blend(big, small, io((t - 6.8) / 1.1));
        if (t > 12.4) P = P.map(([y, hh, w], i) => { const v = io((t - 12.4 - (i - 2) * .12) / .8); return [y, hh * (1 - v), w]; });
        rows.forEach((o, i) => { const [y, hh, w] = P[i]; o.g.style.display = hh < .6 ? "none" : ""; o.g.setAttribute("transform", `translate(${(W - w) / 2} ${y}) scale(${w / TW} ${hh / CAP})`); });
        clips.forEach((c, i) => c.setAttribute("width", cw * (t > 12.4 ? 1 - io((t - 12.4 - i * .08) / .6) : io((t - 7.6 - i * .28) / 1))));
      }, 11];
    },
    /* the phone: an Instagram ad in three parts. The poster builds; the title swells; the other two stills, with the credits.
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
      const cw = W * 1882 / 1911, cy = y3 + PH + 6, ch = cw * 297 / 1882, cut = [0, 73, 148, 223, 297];
      const cr = cut.slice(1).map((v, i) => { const q = el("rect", { x: X - 2, y: cy + cut[i] / 297 * ch, width: 0, height: (v - cut[i]) / 297 * ch }, el("clipPath", { id: "wac" + i }, L)); el("image", { href: A + "credits-k.webp", x: X - 1.7, y: cy, width: cw, height: ch, "clip-path": `url(#wac${i})` }, c); return q; });
      const R = 6, rows = [...Array(R)].map((_, i) => { const o = word(b, 0, 0, 1, i % 2 * 6, i % 2 ? N : 6); o.show(0, 9, false); return o; }), TW = G[5][0] + G[5][2];
      return [D * 3, t => {
        const k = Math.floor(t / D), u = t - k * D, out = 1 - io((u - D + .55) / .5);
        bars.forEach(([r, w], i) => r.setAttribute("width", w * clamp(t / D - i)));
        [a, b, c].forEach((g, i) => g.style.display = i === k ? "" : "none");
        if (k === 1) swell(R, 400, 6, u).forEach(([y, hh], i) => { hh *= out; y *= out; rows[i].g.style.display = hh < .5 ? "none" : ""; rows[i].g.setAttribute("transform", `translate(${X} ${top + y}) scale(${W / TW} ${hh / CAP})`); });
        else {
          const [p, q, l] = k ? [c1, c2, ct] : [a1, a2, at], v = u > D - .6 ? N - Math.floor((u - D + .6) * 24) : Math.floor((u - .6) * 11);
          p(io((u - .05) / .9) * out); q(io((u - 1.2) / .9) * out); l.show(clamp(v, 0, N), v > 0 && v < N);
          if (k) cr.forEach((r, i) => r.setAttribute("width", (cw + 4) * io((u - 1.9 - i * .16) / .7) * out));
        }
      }, D * 3 - .8];
    },
    /* once, as it arrives */
    line(h) { const s = svg(h, LINE, 257), w = word(s, 0, 2, 1); return [Infinity, t => w.show(0, clamp(Math.floor((t - .3) * 10), 0, N), t > .3 && t < .3 + N / 10), 9]; }
  };

  const parts = [...document.querySelectorAll("[data-wk]")].filter(h => make[h.dataset.wk]).map((h, i) => ({ h, t: h.dataset.wk === "title" ? i * .7 : 0, on: false, w: 0 }));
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
