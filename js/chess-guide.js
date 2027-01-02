/* chess.irl page: films run on screen, the logo's board moves a square, pieces go where the rules let them, the poster takes another color. */
(() => {
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const seen = (el, fn, o) => new IntersectionObserver(es => es.forEach(e => fn(e.isIntersecting, e.target)), o).observe(el);
  $$(".ch-films video").forEach(v => still ? v.controls = true : seen(v, on => on ? v.play().catch(() => {}) : v.pause(), { threshold: .15 }));

  /* logo: the board slides one square under letters that stay put, so every letter changes color where the squares pass */
  const logo = $(".ch-logo"), steps = $$(".ch-step"), TURN = [[1, 0], [0, 1], [-1, 0], [0, -1]];
  let at = [0, 0], k = 0, busy = false, on = false;
  const step = () => {
    if (busy) return; busy = true;
    const a = at, [dx, dy] = TURN[k++ % 4], t0 = performance.now(), T = still ? 1 : 1300; at = [a[0] + dx, a[1] + dy];
    const f = t => { const p = Math.min(1, Math.max(0, (t - t0) / T)), e = p < .5 ? 4 * p ** 3 : 1 - (2 - 2 * p) ** 3 / 2;
      steps.forEach(s => s.setAttribute("transform", `translate(${(a[0] + dx * e) * 125} ${(a[1] + dy * e) * 125})`)); p < 1 ? requestAnimationFrame(f) : busy = false; };
    requestAnimationFrame(f);
  };
  logo.addEventListener("click", step); seen(logo, v => on = v, { threshold: .35 }); if (!still) setInterval(() => on && !document.hidden && step(), 4200);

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
  lay(); bd.classList.add("is-live"); addEventListener("resize", lay);

  /* color */
  const co = $(".ch-color"), KEYS = ["paper", "sq", "on", "off", "edge", "core", "haze", "ink"], hex = $$(".ch-hex"), word = $(".ch-say"), SAY = word.textContent;
  const dark = h => [1, 3, 5].reduce((s, i, n) => s + parseInt(h.slice(i, i + 2), 16) * [.299, .587, .114][n], 0) < 130;
  const paint = b => {
    const v = b.dataset.set.split(" "); KEYS.forEach((n, i) => co.style.setProperty("--" + n, v[i]));
    $$(".ch-pick button").forEach(x => x.setAttribute("aria-pressed", x === b)); $$(".ch-fig").forEach(g => g.classList.toggle("is-on", g.dataset.p === b.dataset.p));
    hex.forEach(h => { const c = v[KEYS.indexOf(h.dataset.k)]; h.firstChild.textContent = c; h.setAttribute("aria-label", "Copy " + c); h.classList.toggle("is-dark", dark(c)); });
    co.dataset.tone = v[0]; co.dataset.ink = v[7]; dispatchEvent(new Event("tone"));
  };
  $$(".ch-pick button").forEach(b => b.addEventListener("click", () => paint(b))); paint($(".ch-pick button"));
  hex.forEach(h => h.addEventListener("click", () => navigator.clipboard?.writeText(h.textContent).then(() => { word.textContent = h.textContent + " copied"; setTimeout(() => word.textContent = SAY, 1600); })));
})();
