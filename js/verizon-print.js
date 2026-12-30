/* Verizon, two pieces that run while they are on screen: the charcoal cards and the voice symbol. */
(() => {
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  const clamp = v => Math.min(1, Math.max(0, v)), TAU = Math.PI * 2;
  const snap = v => v <= 0 ? 0 : v >= 1 ? 1 : v < .5 ? 16 * v ** 5 : 1 - 16 * (1 - v) ** 5;   // waits, then goes at once
  const out = v => 1 - (1 - clamp(v)) ** 4;
  const run = (el, draw) => {
    let raf = 0, last = 0, t = 0;
    const tick = now => { t += Math.min(.05, (now - last) / 1000); last = now; draw(t); raf = requestAnimationFrame(tick); };
    draw(0);
    new IntersectionObserver(es => { cancelAnimationFrame(raf); if (es[es.length - 1].isIntersecting) { last = performance.now(); raf = requestAnimationFrame(tick); } }, { threshold: .05 }).observe(el);
    el.seek = v => { cancelAnimationFrame(raf); draw(v); };
  };

  /* the cards: each a beat after the one before. The words come in once; the data draws, holds, clears and draws again */
  const dash = document.querySelector(".vp-dash");
  if (dash) {
    const CYCLE = 6, IN = 1.5, OUT = .5;
    const cards = [...dash.querySelectorAll(".d-card")].map((g, k) => {
      const all = s => [...g.querySelectorAll(s)], line = all(".d-line"), dot = g.querySelector(".d-dot");
      return { at: k * .11, g, line, up: all(".d-up").map(e => [e, +e.style.getPropertyValue("--i")]), num: all("[data-n]").map(e => [e, e.textContent]),
        words: all("text:not([data-n]), :scope > rect:not(:first-child):not(.d-up), :scope > circle:not(.d-dot)"), dot, way: dot && line[0], long: dot && line[0].getTotalLength() };
    });
    run(dash, time => cards.forEach(c => {
      const t = time - c.at, first = out(t / .7), u = t < 0 ? 0 : t % CYCLE, gone = clamp((u - CYCLE + OUT) / OUT) ** 3, p = d => out((u - d) / IN) * (1 - gone);
      c.g.style.opacity = clamp(t / .2); c.g.style.transform = first < 1 ? `translateY(${(40 * (1 - first)).toFixed(1)}px)` : "";
      c.words.forEach((e, i) => { const v = out((t - .15 - i * .07) / .6); e.style.opacity = v; e.style.transform = v < 1 ? `translateY(${(22 * (1 - v)).toFixed(1)}px)` : ""; });
      c.line.forEach((e, i) => { const v = p(i * .12); e.style.strokeDashoffset = 1.05 * (1 - v); e.style.opacity = v < .004 ? 0 : 1; });
      c.up.forEach(([e, i]) => { e.style.transform = `scaleY(${p(i * .06).toFixed(4)})`; });
      c.num.forEach(([e, s]) => { const n = String(Math.round(s * p(0))).padStart(s[0] === "0" ? 2 : 1, "0"); if (e.textContent !== n) e.textContent = n; });
      if (c.dot) { const v = p(0) * .56, q = c.way.getPointAtLength(c.long * (v + .1 * Math.sin(Math.max(0, u - IN) * 1.4) * (1 - gone))); c.dot.setAttribute("cx", q.x.toFixed(1)); c.dot.setAttribute("cy", q.y.toFixed(1)); c.dot.style.opacity = clamp(v * 8); }
    }));
  }

  /* the voice symbol: twelve strokes, six checkmarks. One move a state, quick between long holds, after the kinetic type of holographik.co */
  const list = document.querySelector(".vp-states");
  if (!list) return;
  const P = (q, d) => [q * Math.cos(d * TAU / 360), -q * Math.sin(d * TAU / 360)], lerp = (a, b, v) => a.map((x, i) => x + (b[i] - x) * v);
  const vee = (i, turn = 0, r0 = 27, r1 = 86, open = 1) => { const a = 90 - (i >> 1) * 60 - turn; return [...P(r0, a), ...P(r1, a + (i % 2 ? -16.5 : 16.5) * open)]; };
  const ring = i => { const b = 90 - (i >> 1) * 60 + (i % 2 ? -16.5 : 16.5); return [...P(54.3, b), ...P(86, b)]; };
  const order = [...Array(12).keys()].sort((a, b) => vee(a)[2] - vee(b)[2]);
  const flat = i => { const k = order.indexOf(i); return [-85 + k * 170 / 12 - (k ? 2 : 0), 0, -85 + (k + 1) * 170 / 12, 0]; };
  const there = (t, len, go, stay) => { const u = t % len; return u < go + stay ? snap(u / go) : 1 - snap((u - go - stay) / go); };
  const MOVES = {
    // the six pass on one place, one checkmark after another
    idle: (t, i) => { const L = 1.8, k = Math.floor(t / L), u = t - k * L; return vee(i, 60 * (k + snap((u - (i >> 1) * .07) / .8))); },
    // a wave goes round the ends of the strokes
    waiting: (t, i) => { const w = .5 + .5 * Math.cos(TAU * (t / 1.5 - i / 12)); return vee(i, 0, 27 + 14 * w ** 3, 86 - 34 * w ** 2); },
    // every stroke answers a voice that rises and falls
    listening: (t, i) => { const loud = .45 + .55 * Math.abs(Math.sin(t * 2.3) * Math.sin(t * .9 + 1)), n = Math.abs(Math.sin(t * (7 + i % 5) + i * 2.4) * Math.cos(t * (3.1 + i % 3) + i)); return vee(i, 0, 27, 36 + 56 * loud * n); },
    // each checkmark shuts and opens in turn while the whole goes round
    thinking: (t, i) => { const u = ((t / 1.5 - (i >> 1) / 6) % 1 + 1) % 1, s = Math.sin(Math.PI * clamp(u / .5)) ** 2; return vee(i, t * 50, 27, 86 - 30 * s, 1 - s); },
    // the checkmarks burst into the ring
    done: (t, i) => { const v = there(t, 3.4, .9, 1.6); return lerp(vee(i, 60 * v), ring(i), v); },
    // everything falls onto one line, which shakes its head
    error: (t, i) => { const v = there(t, 3.4, .8, 1.8), u = t % 3.4 - .6, k = u > 0 && u < 1.2 ? 9 * Math.sin(u * 26) * Math.exp(-u * 4) : 0, q = lerp(vee(i), flat(i), v); q[0] += k; q[2] += k; return q; }
  };
  const all = [...list.querySelectorAll("li")].map(li => {
    const svg = li.querySelector("svg"), name = li.textContent.trim().toLowerCase(); svg.innerHTML = '<path/>'.repeat(12);
    return [[...svg.children], MOVES[name]];
  });
  run(list, t => all.forEach(([ps, f]) => ps.forEach((p, i) => { const q = f(t, i); p.setAttribute("d", `M${q[0].toFixed(2)} ${q[1].toFixed(2)}L${q[2].toFixed(2)} ${q[3].toFixed(2)}`); })));
})();
