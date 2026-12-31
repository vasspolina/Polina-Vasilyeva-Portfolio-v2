/* Pratt Young Alumni posters: one moves at a time, then all four rest. young_alumni_posters.py draws them. */
(() => {
  const root = document.querySelector(".ya-posters"); if (!root || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  const p = n => root.querySelector(`[data-yp="${n}"]`), clamp = v => Math.min(1, Math.max(0, v));
  const ease = v => v < .5 ? 8 * v ** 4 : 1 - 8 * (1 - v) ** 4, go = (t, a, d) => ease(clamp((t - a) / d));   // from a, for d seconds
  const pair = n => {
    const s = p(n), D = s.dataset, a = s.querySelector(`#yp-${n}-a`), b = s.querySelector(`#yp-${n}-b`), put = (g, x) => g.setAttribute("transform", `translate(${x.toFixed(2)} ${D.y}) scale(${D.k})`);
    return { a, b, A: +D.a, B: +D.b, put };
  };

  /* the name: two straight rows, then the turned letters */
  const L = [...p("name").querySelectorAll(".yp-l")].map(g => [g, ...g.dataset.g.split(" ").map(Number)]);
  const name = t => L.forEach(([g, dx, dy, r, x, y, i]) => {
    const v = go(t, i * .04, .7) - go(t, 1.7 + i * .09, .55);
    g.setAttribute("transform", `translate(${(dx * v).toFixed(2)} ${(dy * v).toFixed(2)}) rotate(${(r * v).toFixed(2)} ${x} ${y})`);
  });

  /* 20, 21, 22, 23, 24: nearer at every count */
  const m = pair("meet"), N = [...m.b.children], FAR = 500 - m.B;
  const meet = t => {
    const n = t < .7 ? 4 : Math.min(4, Math.floor((t - .7) / .55));
    let v = go(t, 0, .7); for (let i = 0; i < 5; i++) v -= (i ? .22 : .12) * go(t, .7 + i * .55, .4);
    N.forEach((g, i) => i === n ? g.removeAttribute("display") : g.setAttribute("display", "none"));
    m.put(m.b, m.B + FAR * v);
  };

  /* a mixer: the 2 and the 8 trade colours from where they meet, part with them, meet again and give them back. Always 28. */
  const x = pair("mix"), svg = p("mix"), dot = svg.querySelector("clipPath circle"), base = [...svg.querySelectorAll(":scope > use")].slice(0, 2), over = [...svg.querySelectorAll("[clip-path] > use")];
  const C = base.map(u => u.getAttribute("fill")), APART = (x.A + svg.dataset.w * svg.dataset.k - x.B) / 2 + 6, FULL = 560;   // apart: just no longer touching
  const ink = (u, c) => { u.setAttribute("fill", c); u.setAttribute("stroke", c); };
  const open = v => (1 - Math.cos(Math.PI * clamp(v))) / 2;   // slow enough to see the colour travel
  let traded = false;
  const mix = t => {
    const half = t >= 1.5 && t < 4.7, r = open((t < 1.5 ? t : t - 3.3) / 1.4), v = go(t, 1.6, .8) - go(t, 2.5, .8);
    if (half !== traded) { traded = half; base.forEach((u, i) => ink(u, C[half ? 1 - i : i])); over.forEach((u, i) => ink(u, C[half ? i : 1 - i])); }
    dot.setAttribute("r", t >= 4.7 ? 0 : (FULL * r).toFixed(1));
    x.put(x.a, x.A - APART * v); x.put(x.b, x.B + APART * v);
  };

  /* six, seven, eight, nine o'clock; then round to six again */
  const s = p("six").querySelector(".yp-6");
  const six = t => { const v = go(t, 0, .5) + go(t, .8, .5) + go(t, 1.6, .5) + 3 * go(t, 3, 1.1); s.setAttribute("transform", `translate(250 350) rotate(${(60 * v % 360).toFixed(2)})`); };

  const play = [[name, 3.4], [meet, 3.5], [mix, 4.8], [six, 4.2]], GAP = .15, REST = 1;
  let at = 0; for (const q of play) { q.push(at); at += q[1] + GAP; }
  const LOOP = at + REST; let time = 0, last = 0, raf = 0, now = -1;
  const frame = ms => {
    time += Math.min(.05, (ms - last) / 1000); last = ms; if (time > LOOP) time -= LOOP;
    const i = play.findIndex(q => time >= q[2] && time < q[2] + q[1]);
    if (now >= 0 && now !== i) play[now][0](99);
    if (i >= 0) play[i][0](time - play[i][2]);
    now = i; raf = requestAnimationFrame(frame);
  };
  new IntersectionObserver(([e]) => { cancelAnimationFrame(raf); if (e.isIntersecting) { last = performance.now(); raf = requestAnimationFrame(frame); } }, { threshold: .1 }).observe(root);
  root.seek = t => { cancelAnimationFrame(raf); play.forEach(q => q[0](99)); const q = play.find(q => t >= q[2] && t < q[2] + q[1]); if (q) q[0](t - q[2]); };
})();
