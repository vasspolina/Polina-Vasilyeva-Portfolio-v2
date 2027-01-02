/* chess.irl page: films run on screen, the logo's board moves a square, one poster turns into the next and pieces go where the rules let them. */
(() => {
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const seen = (el, fn, o) => new IntersectionObserver(es => es.forEach(e => fn(e.isIntersecting, e.target)), o).observe(el);
  $$(".ch-films video").forEach(v => still ? v.controls = true : seen(v, on => on ? v.play().catch(() => {}) : v.pause(), { threshold: .15 }));

  /* a board slides one square under letters that stay put, so every letter changes color where the squares pass */
  const TURN = [[1, 0], [0, 1], [-1, 0], [0, -1]];
  const slider = (els, u, k = 0, ms = 1300) => {
    let at = [0, 0], busy = false;
    return () => {
      if (busy) return false; busy = true;
      const a = at, [dx, dy] = TURN[k++ % 4], t0 = performance.now(), T = still ? 1 : ms; at = [a[0] + dx, a[1] + dy];
      const f = t => { const p = Math.min(1, Math.max(0, (t - t0) / T)), e = p < .5 ? 4 * p ** 3 : 1 - (2 - 2 * p) ** 3 / 2;
        els.forEach(s => s.setAttribute("transform", `translate(${(a[0] + dx * e) * u} ${(a[1] + dy * e) * u})`)); p < 1 ? requestAnimationFrame(f) : busy = false; };
      requestAnimationFrame(f); return true;
    };
  };
  const play = (el, fn, ms = 4200) => { let on = false; seen(el, v => on = v, { threshold: .35 }); if (!still) setInterval(() => on && !document.hidden && fn(), ms); };
  const logo = $(".ch-logo"), step = slider($$(".ch-step"), 125); logo.addEventListener("click", step); play(logo, step);
  /* one poster that turns into the next: the board slides a square while the colors, the piece and the page's ground change */
  const row = $(".ch-posters"), sheet = $(".ch-live", row), looks = JSON.parse(sheet.dataset.looks), pcs = $$(".ch-pc", sheet), slide = slider($$(".ch-sh", sheet), +sheet.dataset.u, 0, 2600);
  let look = 0;
  const turn = () => {
    if (!slide()) return; look = (look + 1) % looks.length; const l = looks[look];
    for (const k in l.css) sheet.style.setProperty(k, l.css[k]);
    pcs.forEach((p, i) => p.classList.toggle("is-on", i === look)); sheet.setAttribute("aria-label", `Poster for chess.irl №4, ${l.name}. Next poster`);
    document.body.classList.add("is-turning"); setTimeout(() => document.body.classList.remove("is-turning"), 2700);      // the page keeps the poster's pace
    row.dataset.tone = l.tone; row.dataset.ink = l.ink; dispatchEvent(new Event("tone"));
  };
  sheet.addEventListener("click", turn); play(row, turn, 5400);

  /* pieces */
  const bd = $(".ch-board"), sqs = $(".ch-sqs"), P = $$(".ch-board > svg"), say = $(".ch-moves [role=status]");
  const START = { 12: { queen: [2, 4], king: [9, 5], rook: [11, 2], bishop: [6, 2], knight: [4, 1], pawn: [8, 3] }, 6: { queen: [1, 6], king: [4, 8], rook: [5, 3], bishop: [3, 4], knight: [1, 2], pawn: [4, 5] } };
  const D = [[1, 1], [1, -1], [-1, 1], [-1, -1]], S = [[1, 0], [-1, 0], [0, 1], [0, -1]];
  const RULE = { queen: [[...D, ...S], 99], king: [[...D, ...S], 1], rook: [S, 99], bishop: [D, 99], knight: [[[1, 2], [2, 1], [-1, 2], [-2, 1], [1, -2], [2, -1], [-1, -2], [-2, -1]], 1], pawn: [[[0, -1]], 1] };
  let N, M, pos, cur = "queen";
  const who = (x, y) => Object.keys(pos).find(p => pos[p][0] === x && pos[p][1] === y);
  const moves = p => { const out = [], [dirs, far] = RULE[p]; dirs.forEach(([dx, dy]) => { let [x, y] = pos[p]; for (let i = 0; i < far; i++) { x += dx; y += dy; if (x < 0 || y < 0 || x >= N || y >= M || who(x, y)) break; out.push(x + y * N); } }); return out; };
  const draw = () => {
    P.forEach(s => { const [x, y] = pos[s.dataset.p]; s.style.setProperty("--x", x); s.style.setProperty("--y", y); s.style.zIndex = y + 1; s.classList.toggle("is-on", s.dataset.p === cur); });
    const go = new Set(moves(cur));
    [...sqs.children].forEach((b, i) => { const p = who(i % N, i / N | 0), g = go.has(i); b.classList.toggle("go", g || !!p && p !== cur); b.classList.toggle("has", !!p); b.disabled = !g && !p; b.setAttribute("aria-label", p || `${String.fromCharCode(97 + i % N)}${M - (i / N | 0)}`); });
  };
  const lay = () => {
    const n = innerWidth <= 760 ? 6 : 12; if (n === N) return; N = n; M = n === 12 ? 6 : 9; pos = JSON.parse(JSON.stringify(START[n]));
    sqs.innerHTML = Array.from({ length: N * M }, (_, i) => `<button type="button" class="${(i % N + (i / N | 0)) % 2 ? "d" : ""}"></button>`).join(""); draw();
  };
  sqs.addEventListener("click", e => { const b = e.target.closest("button"); if (!b) return; const i = [...sqs.children].indexOf(b), p = who(i % N, i / N | 0);
    if (p) cur = p; else if (moves(cur).includes(i)) { pos[cur] = [i % N, i / N | 0]; say.textContent = `${cur} ${b.getAttribute("aria-label")}`; } draw(); });
  /* a board for every piece: the squares it can reach light up from the piece outwards, then it goes to one of them */
  $$(".ch-solo").forEach((b, n) => {
    const p = b.dataset.p, s = $("svg", b), [dirs, far] = RULE[p], lamps = Array.from({ length: 25 }, (_, i) => { const l = document.createElement("i"); if ((i % 5 + (i / 5 | 0) + n) % 2) l.className = "d"; l.style.left = i % 5 * 20 + "%"; l.style.top = (i / 5 | 0) * 20 + "%"; b.insertBefore(l, s); return l; });
    let x = 2, y = p === "pawn" ? 4 : 3, last = -1, busy = false;
    const reach = () => { const out = []; dirs.forEach(([dx, dy]) => { for (let i = 1; i <= far; i++) { const u = x + dx * i, v = y + dy * i; if (u < 0 || v < 0 || u > 4 || v > 4) break; out.push([u, v, i]); } }); return out; };
    const put = () => { s.style.setProperty("--x", x); s.style.setProperty("--y", y); };
    const light = () => reach().forEach(([u, v, i]) => { const l = lamps[u + v * 5]; l.style.setProperty("--wait", `${i * 110}ms`); l.classList.add("go"); });
    const go = () => {
      if (busy) return; busy = true; const to = reach().filter(([u, v]) => u + v * 5 !== last), t = to[Math.random() * to.length | 0];
      lamps.forEach(l => { l.style.setProperty("--wait", "0ms"); l.classList.toggle("go", !!t && l === lamps[t[0] + t[1] * 5]); });
      if (t) { last = x + y * 5; [x, y] = t; put(); setTimeout(() => { lamps.forEach(l => l.classList.remove("go")); light(); busy = false; }, 1100); return; }
      s.classList.add("is-out");                     // the pawn has crossed the board and starts again
      setTimeout(() => { s.classList.add("is-set"); y = 4; x = Math.random() * 5 | 0; put(); s.getBoundingClientRect(); s.classList.remove("is-out"); setTimeout(() => { s.classList.remove("is-set"); light(); busy = false; }, 550); }, 550);
    };
    put(); light(); b.addEventListener("click", go); play(b, () => setTimeout(go, n * 420));
  });
  lay(); bd.classList.add("is-live"); addEventListener("resize", lay);
})();
