/* chess.irl website: boards on a grid of squares, letters that change color where squares pass, blurred pieces, and a game of chess against the site. */
(() => {
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)], D = JSON.parse($("#d").textContent), still = matchMedia("(prefers-reduced-motion: reduce)").matches, root = document.documentElement;
  const phone = () => innerWidth <= 760, ease = p => p < .5 ? 4 * p ** 3 : 1 - (2 - 2 * p) ** 3 / 2;
  /* pieces: edge, core, haze */
  const COL = { ice: ["#b9bbc6", "#fff", "#fff"], glow: ["#a3b4f4", "#f1f2ff", "#fff"], violet: ["#6a57f0", "#dcd6ff", "#2e2380"], w: ["#dfe3fa", "#fff", "#fff"], b: ["#0b0a14", "#3a2fa0", "#171250"] };
  const made = {}, img = (p, c, soft = 1) => made[p + c] ||= "data:image/svg+xml," + encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="-420 -620 840 1160" width="504" height="696"><defs><filter id="h" x="-50%" y="-50%" width="200%" height="200%" color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="${40 * soft}"/></filter><filter id="f" x="-50%" y="-50%" width="200%" height="200%" color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="${24 * soft}"/></filter><radialGradient id="r" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="560" gradientTransform="translate(0 70) scale(.78 1)"><stop offset=".12" stop-color="${COL[c][1]}"/><stop offset=".78" stop-color="${COL[c][0]}"/></radialGradient></defs><path filter="url(#h)" fill="${COL[c][2]}" transform="scale(1.09 1.05)" d="${D.pieces[p]}"/><path filter="url(#f)" fill="url(#r)" d="${D.pieces[p]}"/></svg>`);
  $$(".pc").forEach(e => { e.innerHTML = `<img alt="" src="${img(e.dataset.p, e.dataset.c)}">`; });

  /* hero: the poster, as wide as the window */
  const hero = $(".hero"), LINES = [[["12/05/2026", 0, 1, 1], [" at ", 1, .74], ["7 PM", 0, 1]], [["A night of chess", 1, 1.22]], [["and deep listening", 1, 1.22]], [["Live music by  ", 1, .74], ["Anya Tran", 0, 1.36]], [["and  ", 1, .74], ["Daren Ho", 0, 1.36]], [["DJ sets by  ", 1, .74], ["Iggy Nuclear", 0, 1.36]], [["and  ", 1, .74], ["Sofiya V", 0, 1.36]], [["RSVP for the address", 0, 1]], [["Greenpoint, Brooklyn", 0, 1]]];
  let U = 125, at = [0, 0], turn = 0, busy = false;
  const lay = () => {
    const n = phone() ? 6 : 12, rows = phone() ? 9 : 7, W = n * U, H = rows * U; root.style.setProperty("--hr", rows); hero.setAttribute("viewBox", `0 0 ${W} ${H}`);
    let bd = ""; for (let r = -2; r < rows + 2; r++) for (let c = -2; c < n + 2; c++) if ((r + c) % 2) bd += `M${c * U} ${r * U}h${U}v${U}h${-U}z`;
    const k = W * .955 / 879, y0 = phone() ? 62 : 66, x0 = (W - 879 * k) / 2 - 58 * k, fs = phone() ? 38 : 42, lead = phone() ? 62.5 : 50, x = W - (phone() ? 28 : 40), top = H - (LINES.length - 1) * lead - (phone() ? 26 : 36);
    const t = `<g transform="translate(${x0} ${y0 - 13 * k}) scale(${k})">${D.title.map(d => `<path d="${d}"/>`).join("")}</g>`, no = `<g transform="translate(${phone() ? 24 - 380 * k * 1.4 : W * .5 - 497 * k} ${y0 + (phone() ? 20 : 12) - (phone() ? 13 * k + 60 : 13 * k)}) scale(${phone() ? k * 1.4 : k})">${D.no.map(d => `<path d="${d}"/>`).join("")}</g>`;
    const info = LINES.map((l, i) => `<text x="${x}" y="${top + i * lead}" text-anchor="end" xml:space="preserve">${l.map(([s, it, z, u]) => `<tspan font-size="${fs * z}"${it ? ' font-style="italic"' : ""}${u ? ' text-decoration="underline"' : ""}>${s}</tspan>`).join("")}</text>`).join("");
    hero.innerHTML = `<defs><clipPath id="c"><path class="sh" d="${bd}"/></clipPath></defs><rect width="${W}" height="${H}" fill="#f9f8f6"/><path class="sh" fill="#a8b0da" d="${bd}"/><g fill="#a8b0da">${t}${no}<g fill="#7480c4">${info}</g></g><g clip-path="url(#c)" fill="#fff">${t}${no}${info}</g>`; at = [0, 0]; boards();
  };
  const slide = () => { if (busy) return; busy = true; const a = at, [dx, dy] = [[1, 0], [0, 1], [-1, 0], [0, -1]][turn++ % 4], t0 = performance.now(), els = $$(".sh", hero); at = [a[0] + dx, a[1] + dy];
    const f = t => { const p = still ? 1 : Math.min(1, Math.max(0, (t - t0) / 1300)), e = ease(p); els.forEach(s => s.setAttribute("transform", `translate(${(a[0] + dx * e) * U} ${(a[1] + dy * e) * U})`)); p < 1 ? requestAnimationFrame(f) : busy = false; }; requestAnimationFrame(f); };
  hero.addEventListener("click", slide); let heroOn = true; new IntersectionObserver(e => heroOn = e[0].isIntersecting).observe(hero); if (!still) setInterval(() => heroOn && !document.hidden && slide(), 4200);

  /* boards behind the nights and the form, with the night poster's light */
  const PAL = { n4: ["#34437a", "rgb(7 9 12 / .6)", [[.08, .04, .6, "#9fb1f2"], [1, .4, .5, "#3d7bea"], [.3, 1.05, .6, "#9fb1f2"]]], s1: ["#2e2380", "#0b0a14", []], rsvp: ["#3d7bea", "rgb(10 24 78 / .62)", [[.75, .7, .6, "#9fb1f2"], [0, 0, .5, "#34437a"]]] };
  const boards = () => $$("canvas").forEach(c => {
    const box = c.parentElement, [g, d, L] = PAL[box.id || box.classList[1]], w = box.clientWidth, h = box.clientHeight, r = Math.min(2, devicePixelRatio), s = innerWidth / (phone() ? 6 : 12), x = c.getContext("2d"), off = Math.round(box.offsetLeft / s); c.width = w * r; c.height = h * r; x.scale(r, r); x.fillStyle = g; x.fillRect(0, 0, w, h);
    L.forEach(([a, b, q, k]) => { const G = x.createRadialGradient(a * w, b * h, 0, a * w, b * h, q * w); G.addColorStop(0, k); G.addColorStop(1, k + "00"); x.fillStyle = G; x.fillRect(0, 0, w, h); });
    x.fillStyle = d; for (let i = 0; i * s < w; i++) for (let j = 0; j * s < h; j++) if ((i + j + off) % 2) x.fillRect(i * s, j * s, s + .5, s + .5);
  });
  lay(); let was = innerWidth; addEventListener("resize", () => { if (innerWidth !== was) { was = innerWidth; lay(); } });
  const ink = () => { const s = $$("main section").findLast(s => s.getBoundingClientRect().top <= 40); if (s) root.style.setProperty("--ink", phone() && s.id === "top" ? "#34437a" : s.dataset.ink); }; addEventListener("scroll", ink, { passive: true }); ink();

  /* links scroll this page only, also when it stands in a frame */
  $$('a[href^="#"]').forEach(a => a.addEventListener("click", e => { e.preventDefault(); scrollTo({ top: $(a.getAttribute("href")).offsetTop, behavior: still ? "auto" : "smooth" }); }));

  /* sound, off until asked for: every move is a slow glide between two tones */
  let au = null; const snd = $("#sound"); snd.addEventListener("click", () => { const on = snd.getAttribute("aria-pressed") !== "true"; snd.setAttribute("aria-pressed", on); if (on) { au ||= new AudioContext(); au.resume(); tone(27, 36); } });
  const hz = i => 110 * 2 ** ([0, 2, 4, 7, 9, 12, 14, 16][i % 8] / 12 + (7 - (i >> 3)) / 4);
  const tone = (a, b) => { if (!au || snd.getAttribute("aria-pressed") !== "true") return; const t = au.currentTime, g = au.createGain(), v = au.createOscillator(), vg = au.createGain(); v.frequency.value = 5.5; vg.gain.value = 3; v.connect(vg); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(.12, t + .35); g.gain.exponentialRampToValueAtTime(.0005, t + 3.2); g.connect(au.destination);
    for (const m of [1, 1.5]) { const o = au.createOscillator(); o.frequency.setValueAtTime(hz(a) * m, t); o.frequency.exponentialRampToValueAtTime(hz(b) * m, t + .9); vg.connect(o.frequency); o.connect(g); o.start(t); o.stop(t + 3.3); } v.start(t); v.stop(t + 3.3); };

  /* ---- chess: squares 0 to 63 from a8; pieces are two letters, color and kind ---- */
  const KIND = { K: "king", Q: "queen", R: "rook", B: "bishop", N: "knight", P: "pawn" }, VAL = { P: 100, N: 300, B: 320, R: 500, Q: 900, K: 0 }, DG = [[1, 1], [1, -1], [-1, 1], [-1, -1]], ST = [[1, 0], [-1, 0], [0, 1], [0, -1]], KN = [[1, 2], [2, 1], [-1, 2], [-2, 1], [1, -2], [2, -1], [-1, -2], [-2, -1]], other = c => c === "w" ? "b" : "w";
  const fresh = () => ({ b: [..."RNBQKBNR"].map(k => "b" + k).concat(Array(8).fill("bP"), Array(32).fill(""), Array(8).fill("wP"), [..."RNBQKBNR"].map(k => "w" + k)), t: "w", c: "KQkq", e: -1, h: 0 });
  const hit = (b, s, by) => { const x = s % 8, y = s >> 3, on = (u, v) => u >= 0 && v >= 0 && u < 8 && v < 8 ? b[u + v * 8] : null, p = by === "w" ? 1 : -1; if (on(x - 1, y + p) === by + "P" || on(x + 1, y + p) === by + "P" || KN.some(([a, c]) => on(x + a, y + c) === by + "N") || [...DG, ...ST].some(([a, c]) => on(x + a, y + c) === by + "K")) return true;
    for (const [L, k] of [[DG, "B"], [ST, "R"]]) for (const [a, c] of L) for (let i = 1, q; (q = on(x + a * i, y + c * i)) !== null; i++) if (q) { if (q === by + k || q === by + "Q") return true; break; } return false; };
  const pseudo = (g, caps) => { const { b, t } = g, o = other(t), M = []; b.forEach((p, s) => { if (p[0] !== t) return; const x = s % 8, y = s >> 3, k = p[1], add = (to, f) => M.push({ s, to, f });
    if (k === "P") { const d = t === "w" ? -1 : 1, f = to => to < 8 || to > 55 ? "q" : ""; if (!caps && !b[s + 8 * d]) { add(s + 8 * d, f(s + 8 * d)); if (y === (t === "w" ? 6 : 1) && !b[s + 16 * d]) add(s + 16 * d, "2"); } for (const a of [-1, 1]) if (x + a >= 0 && x + a < 8) { const to = s + 8 * d + a; if (b[to][0] === o) add(to, f(to)); else if (to === g.e) add(to, "e"); } return; }
    for (const [a, c] of k === "N" ? KN : k === "B" ? DG : k === "R" ? ST : [...DG, ...ST]) for (let i = 1; i < (k === "N" || k === "K" ? 2 : 8); i++) { const u = x + a * i, v = y + c * i; if (u < 0 || v < 0 || u > 7 || v > 7) break; const to = u + v * 8; if (b[to]) { if (b[to][0] === o) add(to, ""); break; } if (!caps) add(to, ""); }
    if (k === "K" && !caps && !hit(b, s, o)) { const [A, B] = t === "w" ? "KQ" : "kq"; if (g.c.includes(A) && !b[s + 1] && !b[s + 2] && !hit(b, s + 1, o)) add(s + 2, "c"); if (g.c.includes(B) && !b[s - 1] && !b[s - 2] && !b[s - 3] && !hit(b, s - 1, o)) add(s - 2, "c"); } }); return M; };
  const LOSE = { 60: "KQ", 63: "K", 56: "Q", 4: "kq", 7: "k", 0: "q" };
  const move = (g, m) => { const b = g.b.slice(), p = b[m.s], took = b[m.to]; b[m.to] = m.f === "q" ? g.t + "Q" : p; b[m.s] = ""; if (m.f === "e") b[m.to + (g.t === "w" ? 8 : -8)] = ""; if (m.f === "c") { const r = m.to > m.s; b[m.s + (r ? 1 : -1)] = b[r ? m.s + 3 : m.s - 4]; b[r ? m.s + 3 : m.s - 4] = ""; } let c = g.c; for (const q of [m.s, m.to]) for (const l of LOSE[q] || "") c = c.replace(l, ""); return { b, t: other(g.t), c, e: m.f === "2" ? (m.s + m.to) / 2 : -1, h: took || p[1] === "P" ? 0 : g.h + 1 }; };
  const safe = (g, c) => !hit(g.b, g.b.indexOf(c + "K"), other(c)), legal = (g, caps) => pseudo(g, caps).filter(m => safe(move(g, m), g.t));
  const score = g => { let v = 0; g.b.forEach((p, s) => { if (!p) return; const x = s % 8, y = s >> 3, mid = 7 - Math.abs(x - 3.5) - Math.abs(y - 3.5), k = p[1], q = VAL[k] + (k === "P" ? (p[0] === "w" ? 6 - y : y - 1) * 6 + mid * 3 : k === "K" ? -mid * 4 : mid * (k === "Q" ? 1 : 5)); v += p[0] === g.t ? q : -q; }); return v; };
  const order = (g, L) => L.sort((a, b) => (g.b[b.to] ? VAL[g.b[b.to][1]] * 10 - VAL[g.b[b.s][1]] : 0) - (g.b[a.to] ? VAL[g.b[a.to][1]] * 10 - VAL[g.b[a.s][1]] : 0));
  const find = (g, d, a, b) => { if (d <= 0) { const v = score(g); if (v >= b || d < -3) return v; a = Math.max(a, v); } const L = order(g, legal(g, d <= 0)); if (!L.length) return d <= 0 ? a : safe(g, g.t) ? 0 : -9e4 - d; for (const m of L) { const v = -find(move(g, m), d - 1, -b, -a); if (v >= b) return v; a = Math.max(a, v); } return a; };
  const best = g => { let top = -1e9, pick = null; for (const m of order(g, legal(g).map(m => [Math.random(), m]).sort((a, b) => a[0] - b[0]).map(a => a[1]))) { const v = -find(move(g, m), 1, -1e9, -top); if (v > top) { top = v; pick = m; } } return pick; };
  window.chessTest = d => { const n = (g, d) => d ? legal(g).reduce((a, m) => a + n(move(g, m), d - 1), 0) : 1; return n(fresh(), d); };      // counts positions, to check the rules

  const bd = $("#board"), say = $("#say"), sq = Array.from({ length: 64 }, (_, i) => { const b = document.createElement("button"); b.type = "button"; if ((i % 8 + (i >> 3)) % 2) b.className = "d"; bd.append(b); return b; });
  let G, men, sel = -1, wait = false, round = 0, lastM = null;
  const place = (e, s) => { e.style.setProperty("--x", s % 8); e.style.setProperty("--y", s >> 3); e.style.zIndex = (s >> 3) + 2; };
  const man = (p, s) => { const e = new Image(); e.alt = ""; e.src = img(KIND[p[1]], p[0], .72); place(e, s); bd.append(e); return e; };
  const paint = () => { const L = sel < 0 || wait ? [] : legal(G).filter(m => m.s === sel), chk = safe(G, G.t) ? -1 : G.b.indexOf(G.t + "K"); sq.forEach((b, i) => { const p = G.b[i], go = L.some(m => m.to === i); b.classList.toggle("go", go); b.classList.toggle("chk", i === chk); b.classList.toggle("was", !!lastM && (lastM.s === i || lastM.to === i)); b.classList.toggle("has", p[0] === "w" && !wait); b.setAttribute("aria-label", "abcdefgh"[i % 8] + (8 - (i >> 3)) + (p ? ` ${p[0] === "w" ? "white" : "black"} ${KIND[p[1]]}` : "") + (go ? ", can move here" : "")); }); men.forEach((e, i) => e && e.classList.toggle("sel", i === sel)); };
  const tell = () => { const L = legal(G), c = !safe(G, G.t), who = G.t === "w" ? "White" : "Black"; const few = G.b.filter(Boolean).every(p => p[1] === "K"); wait = !L.length || few || G.h >= 100; say.textContent = !L.length ? c ? `Checkmate, ${G.t === "w" ? "black" : "white"} wins` : "Stalemate" : wait ? "Draw" : `${who} to move${c ? ", check" : ""}`; return !wait; };
  const play = m => { const took = m.f === "e" ? m.to + (G.t === "w" ? 8 : -8) : m.to; if (men[took]) { const e = men[took]; e.classList.add("out"); setTimeout(() => e.remove(), 600); men[took] = null; } const shift = (a, b) => { men[b] = men[a]; men[a] = null; place(men[b], b); }; shift(m.s, m.to); if (m.f === "c") m.to > m.s ? shift(m.s + 3, m.s + 1) : shift(m.s - 4, m.s - 1); if (m.f === "q") { const e = men[m.to]; setTimeout(() => e.src = img("queen", e.dataset.c, .72), 500); e.dataset.c = G.t; } tone(m.s, m.to); G = move(G, m); lastM = m; sel = -1; };
  const start = () => { round++; bd.querySelectorAll("img").forEach(e => e.remove()); G = fresh(); men = G.b.map((p, s) => p ? man(p, s) : null); sel = -1; wait = false; lastM = null; tell(); paint(); };
  bd.addEventListener("click", e => { const i = sq.indexOf(e.target.closest("button")); if (i < 0 || wait) return; const m = sel >= 0 && legal(G).find(m => m.s === sel && m.to === i);
    if (m) { play(m); const on = tell(); wait = true; paint(); if (on) { const r = round; setTimeout(() => { if (r !== round) return; play(best(G)); wait = false; tell(); paint(); }, 900); } return; }
    sel = G.b[i][0] === "w" && sel !== i ? i : -1; paint(); });
  $("#new").addEventListener("click", start); start();

  /* the form answers on the page and sends nothing */
  const form = $("form"); form.addEventListener("submit", e => { e.preventDefault(); const bad = $$("input", form).find(i => !i.checkValidity()), out = $("[role=status]", form); if (bad) { bad.focus(); out.textContent = bad.name === "name" ? "Name" : "Email"; out.textContent += " is missing or not complete"; return; } out.textContent = `RSVP received, ${form.elements.name.value.trim()}`; form.querySelector("button").hidden = true; });
})();
