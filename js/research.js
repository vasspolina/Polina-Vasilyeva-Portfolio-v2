/* Research: clips play only while they are on screen; the film runs the letters. */
(() => {
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const play = v => { const p = v.play(); if (p) p.catch(() => {}); };
  const clips = [...document.querySelectorAll("video[data-play]")];
  const io = new IntersectionObserver(es => es.forEach(({ target: v, isIntersecting: on }) => { if (on && !still && !v.held) play(v); else v.pause(); }), { threshold: .25 });
  clips.forEach(v => {
    io.observe(v);
    if (!v.closest("a")) v.addEventListener("click", () => { v.held = !v.paused; v.paused ? play(v) : v.pause(); });
  });

  /* the lettering of the poster: every stroke with the moments at which the brush passed, every drip with the stroke it ran from */
  const A = window.LETTERING, at = (s, t) => { let k = 0; while (k < s.t.length - 1 && t > s.t[k + 1]) k++; if (t <= s.t[0]) return 0; if (k >= s.t.length - 1) return 1; return s.u[k] + (s.u[k + 1] - s.u[k]) * (t - s.t[k]) / (s.t[k + 1] - s.t[k]); };
  const clamp = v => Math.max(0, Math.min(1, v));
  const ink = (svg, strokes, runs, id) => {                       // markup and a function that shows strokes and drips as far as they are
    const box = 'maskUnits="userSpaceOnUse" x="-60" y="-60" width="1900" height="800"';
    svg.innerHTML = strokes.map((s, k) => `<mask id="${id}m${k}" ${box}><path d="${s.d}" pathLength="1" fill="none" stroke="#fff" stroke-width="${s.w}" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="1 2"/></mask><path mask="url(#${id}m${k})" d="${s.o}"/>`).join("")
      + runs.map((r, k) => `<clipPath id="${id}c${k}"><rect x="${r.b[0]}" y="${r.b[1]}" width="${r.b[2]}" height="0"/></clipPath><path clip-path="url(#${id}c${k})" d="${r.d}"/>`).join("");
    const M = [...svg.querySelectorAll("mask path")], O = [...svg.querySelectorAll("mask + path")], C = [...svg.querySelectorAll("clipPath rect")], D = [...svg.querySelectorAll("clipPath + path")], P = [], Q = [];
    return (p, q) => {                                            // only what moved is touched, and only the stroke under the brush is masked
      O.forEach((o, k) => { const v = p[k]; if (v === P[k]) return; P[k] = v; o.style.display = v > 0 ? "" : "none"; if (v < 1) { o.setAttribute("mask", `url(#${id}m${k})`); M[k].style.strokeDashoffset = 1 - v; } else o.removeAttribute("mask"); });
      D.forEach((d, k) => { const v = q[k]; if (v === Q[k]) return; Q[k] = v; d.style.display = v > 0 ? "" : "none"; C[k].setAttribute("height", runs[k].b[3] * v); });
    };
  };
  const run = v => 1 - (1 - clamp(v)) ** 1.7;                      // a drip starts fast and slows down

  /* letter by letter: Polina, the letter, Ouliana. Each three run on the clock of their own film, over and over, while they are on screen */
  if (A) document.querySelectorAll(".rs-trio").forEach((box, i) => {
    const film = box.querySelector("video"), pen = box.querySelector(".rs-write"), wall = box.querySelector("canvas"), g2 = wall.getContext("2d"), t0 = A.c[i][0];
    const ids = A.s.map((s, k) => k).filter(k => A.s[k].l === A.k[i]), S = ids.map(k => A.s[k]), R = A.r.filter(r => ids.includes(r.p)).map(r => ({ ...r, k: ids.indexOf(r.p) })), draw = ink(pen, S, R, `rw${i}`);
    const b = [...pen.querySelectorAll("mask + path")].map(p => p.getBBox()), x0 = Math.min(...b.map(v => v.x)), y0 = Math.min(...b.map(v => v.y)), w = Math.max(...b.map(v => v.x + v.width)) - x0, h = Math.max(...b.map(v => v.y + v.height)) - y0, H = Math.max(w * 1.3, h * 1.6);
    pen.setAttribute("viewBox", `${x0 + w / 2 - H / 2} ${y0 + h * .48 - H / 2} ${H} ${H}`);
    const T = R.map(r => { const s = S[r.k]; for (let t = s.t[0]; t < s.t[s.t.length - 1]; t += .05) if (at(s, t) >= r.s) return t; return s.t[s.t.length - 1]; });      // when the brush was where the drip begins
    let held = false, on = false, raf = 0, over = 0, begun = false;                          // over: the film has ended, the paint still runs
    const frame = () => {
      const t = begun ? film.currentTime + t0 + (over ? (performance.now() - over) / 1000 : 0) : 1e9;   // until the film starts the letter stands there finished
      draw(S.map(s => at(s, t)), R.map((r, k) => run((t - T[k] - .35) / (.5 + r.h / 70))));
      if (film.readyState > 1) g2.drawImage(film, film.videoWidth - 720, 0, 720, 720, 0, 0, 720, 720);
    };
    const roll = () => { frame(); if (over && performance.now() - over > 1800) { over = raf = 0; film.currentTime = 0; if (on && !held) play(film); return; } raf = film.paused && !over ? 0 : requestAnimationFrame(roll); };
    film.addEventListener("play", () => { begun = true; if (!raf) raf = requestAnimationFrame(roll); });
    ["seeked", "pause"].forEach(e => film.addEventListener(e, frame));
    film.addEventListener("ended", () => { over = performance.now(); if (!raf) raf = requestAnimationFrame(roll); });
    box.addEventListener("click", () => { if (over) return; held = !film.paused; film.paused ? play(film) : film.pause(); });
    frame();
    new IntersectionObserver(([e]) => { on = e.isIntersecting; if (!on) film.pause(); else if (!still && !held && !over) play(film); }, { threshold: .3 }).observe(box);
  });

  /* the poster is written in the same hand, without the pauses; then the paint runs and the small letters run down with it */
  const sheet = document.querySelector(".rs-poster");
  if (sheet && A && !still) {
    const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg"), img = sheet.firstElementChild; svg.setAttribute("viewBox", A.v.join(" ")); svg.setAttribute("role", "img"); svg.setAttribute("aria-label", img.alt);
    svg.innerHTML = "<g></g><g></g>"; const [a, b] = svg.children, draw = ink(a, A.s, A.r, "rp"); let t = .3, last = 0, raf = 0, on = false;
    const P = A.s.map((s, k) => { if (k && A.s[k - 1].l !== s.l) t += .12; const d = Math.max(.1, s.n / 1250), o = [t, d]; t += d; return o; }), T = A.r.map(r => P[r.p][0] + P[r.p][1] * r.s + .25);
    const words = []; A.t.forEach(c => { const w = words[words.length - 1], l = w && w[w.length - 1]; if (l && Math.abs(l.m[2] - c.m[2]) < 14 && c.m[3] > l.m[3]) w.push(c); else words.push([c]); });
    b.innerHTML = words.flat().map(c => `<path d="${c.d}"/>`).join("");
    const F = words.flatMap(w => {                                // the lowest letter goes first, the others follow it down
      const x = w[0].m[2] + 11, i = A.r.reduce((j, r, k) => Math.abs(r.b[0] + r.b[2] / 2 - x) < 15 && r.h > 60 && (j < 0 || r.h > A.r[j].h) ? k : j, -1);
      const near = P[A.s.reduce((j, s, k) => { const m = s.d.match(/M([\d.]+)/)[1] - x; return Math.abs(m) < j[1] ? [k, Math.abs(m)] : j; }, [0, 1e9])[0]], s = i < 0 ? near[0] + near[1] + .6 : T[i] + .5;
      return w.map((c, k) => ({ c, y: w[0].m[3] - 34, t: s + (w.length - 1 - k) * .34, d: .7 + (c.m[3] - w[0].m[3] + 34) / 95 }));
    }), L = [...b.children], end = Math.max(...F.map(f => f.t + f.d), ...T) + 9;
    const paint = t => {
      draw(P.map(([s, d]) => clamp((t - s) / d)), A.r.map((r, k) => run((t - T[k]) / (.5 + r.h / 120))));
      F.forEach((f, k) => { const v = clamp((t - f.t) / f.d); if (v === f.v) return; f.v = v; const e = v * v * (3 - 2 * v), y = f.y + (f.c.m[3] - f.y) * e; L[k].setAttribute("transform", `matrix(${f.c.m[0]} 0 0 ${f.c.m[1]} ${f.c.m[2]} ${y})`); L[k].style.opacity = clamp(v * 7); });
      svg.style.opacity = clamp((end - t) / .6);
    };
    let clock = 0; const tick = s => { clock += Math.min(120, s - last) / 1000; last = s; if (clock > end) clock = 0; paint(clock); raf = on ? requestAnimationFrame(tick) : 0; };
    paint(0); img.replaceWith(svg);
    new IntersectionObserver(([e]) => { on = e.isIntersecting; last = performance.now(); if (on && !raf) raf = requestAnimationFrame(tick); }, { threshold: .25 }).observe(sheet);
  }
})();
