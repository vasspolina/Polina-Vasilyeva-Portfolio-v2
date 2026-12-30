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

  /* the 2 and the 8 change places, and back */
  const x = pair("mix"), wa = p("mix").dataset.w * p("mix").dataset.k;
  const mix = t => { const v = go(t, 0, 1.3) - go(t, 1.9, 1.3); x.put(x.a, x.A + (508 - wa - x.A) * v); x.put(x.b, x.B + (-8 - x.B) * v); };

  /* six, seven, eight, nine o'clock; then round to six again */
  const s = p("six").querySelector(".yp-6");
  const six = t => { const v = go(t, 0, .5) + go(t, .8, .5) + go(t, 1.6, .5) + 3 * go(t, 3, 1.1); s.setAttribute("transform", `translate(250 350) rotate(${(60 * v % 360).toFixed(2)})`); };

  const play = [[name, 3.4], [meet, 3.5], [mix, 3.3], [six, 4.2]], GAP = .5, REST = 3;
  let at = 0; for (const q of play) { q.push(at); at += q[1] + GAP; }
  const LOOP = at + REST; let time = -.8, last = 0, raf = 0, now = -1;
  const frame = ms => {
    time += Math.min(.05, (ms - last) / 1000); last = ms; if (time > LOOP) time -= LOOP;
    const i = play.findIndex(q => time >= q[2] && time < q[2] + q[1]);
    if (now >= 0 && now !== i) play[now][0](99);
    if (i >= 0) play[i][0](time - play[i][2]);
    now = i; raf = requestAnimationFrame(frame);
  };
  new IntersectionObserver(([e]) => { cancelAnimationFrame(raf); if (e.isIntersecting) { last = performance.now(); raf = requestAnimationFrame(frame); } }, { threshold: .25 }).observe(root);
  root.seek = t => { cancelAnimationFrame(raf); play.forEach(q => q[0](99)); const q = play.find(q => t >= q[2] && t < q[2] + q[1]); if (q) q[0](t - q[2]); };
})();
