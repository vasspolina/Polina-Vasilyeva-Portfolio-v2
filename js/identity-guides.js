/* Live brand guidelines: panel arrivals and the one thing each identity does. Page colour is in site.js (data-tone). */
(() => {
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const panels = $$(".ip"), on = new Set(), beats = new Map();
  const io = new IntersectionObserver(es => es.forEach(e => {
    const p = e.target, v = e.isIntersecting;
    if (e.intersectionRatio > .12) p.classList.add("is-in");
    p.classList.toggle("on", v);
    if (v && !on.has(p)) { on.add(p); (beats.get(p) || []).forEach(b => b.go()); }
    else if (!v) { on.delete(p); (beats.get(p) || []).forEach(b => clearTimeout(b.t)); }
  }), { threshold: [0, .13] });
  panels.forEach(p => io.observe(p));
  /* run fn every ms while its panel is on screen, the first time soon after it arrives */
  const every = (p, ms, fn) => {
    if (still) return; const b = { t: 0, go: (wait = Math.min(ms, 500)) => { clearTimeout(b.t); b.t = setTimeout(() => { if (!document.hidden) fn(); b.go(ms); }, wait); } };
    beats.set(p, [...(beats.get(p) || []), b]);
  };
  const tone = (p, t, k) => { p.dataset.tone = t; if (k) p.dataset.ink = k; p.style.setProperty("--b", t); if (k) p.style.setProperty("--f", k); dispatchEvent(new Event("tone")); };
  const press = (bs, b) => bs.forEach(x => x.setAttribute("aria-pressed", x === b));

  /* copy a colour */
  $$(".idg [data-copy]").forEach(b => b.addEventListener("click", () => {
    const s = b.lastElementChild, t = b.dataset.copy; navigator.clipboard?.writeText(t).then(() => { s.textContent = "Copied"; setTimeout(() => s.textContent = b.closest(".ko-ramp") ? t.slice(1) : t, 1100); }).catch(() => {});
  }));

  /* tabs that step on by themselves until one is chosen */
  const tabs = (p, bs, ms, fn) => {
    let i = Math.max(0, bs.findIndex(b => b.getAttribute("aria-pressed") === "true")), hold = false;
    const go = n => { i = n; press(bs, bs[n]); if (bs[n].dataset.t) tone(p, bs[n].dataset.t, bs[n].dataset.k); fn(n, bs[n]); };
    bs.forEach((b, n) => b.addEventListener("click", () => { hold = true; go(n); }));
    every(p, ms, () => hold || go((i + 1) % bs.length));
  };

  /* WSJ */
  $$("[data-roll]").forEach(r => {
    const f = [...r.children], u = $$(".ws-under p", r.closest(".ip")); let i = 0;
    every(r.closest(".ip"), 2800, () => {
      const o = f[i], n = f[i ^= 1]; o.className.baseVal = "ws-fig is-out"; n.style.transition = "none"; n.className.baseVal = "ws-fig"; n.getBoundingClientRect(); n.style.transition = ""; n.className.baseVal = "ws-fig is-on";
      u.forEach((x, k) => x.classList.toggle("is-on", k === i));
    });
  });
  $$("[data-bits]").forEach(b => {
    const p = b.closest(".ip"), printed = "0011000010110110010011"; let us = [];
    const NS = "http://www.w3.org/2000/svg";
    const make = () => {
      const R = innerWidth < 800 ? 5 : 3, C = Math.max(4, Math.round(b.clientWidth / ((b.clientHeight - 176) / R * .56)));
      if (us.length === R * C) return; us.forEach(u => u.s.remove()); us = []; b.style.setProperty("--r", R); b.style.setProperty("--c", C);
      for (let i = 0; i < R * C; i++) {
        const s = document.createElementNS(NS, "svg"), u = document.createElementNS(NS, "use"); s.append(u); b.append(s);
        const o = { s, v: +printed[i % printed.length], set(v) { this.v = v; u.setAttribute("href", "#ws-" + v); } }; o.set(o.v);
        s.addEventListener("pointerenter", () => o.set(o.v ^ 1)); us.push(o);
      }
    };
    make(); addEventListener("resize", make);
    every(p, 110, () => { for (let k = 0; k < 2; k++) { const o = us[Math.random() * us.length | 0]; o.set(o.v ^ 1); } });
  });
  $$("[data-shows]").forEach(p => { const t = $$(".ws-t", p); tabs(p, $$(".ws-tabs button", p), 2900, n => t.forEach((x, k) => x.classList.toggle("is-on", k === n))); });
  $$("[data-scatter]").forEach(s => {
    const ls = $$("path", s), sv = $("svg", s), W = sv.viewBox.baseVal.width;
    const seed = ls.map((_, i) => [((i * 37) % 11 - 5) * 90, ((i * 53) % 9 - 4) * 90]);
    const home = v => ls.forEach((l, i) => { l.style.setProperty("--dx", v ? 0 : seed[i][0] + "px"); l.style.setProperty("--dy", v ? 0 : seed[i][1] + "px"); });
    if (still) return; home(false);
    new IntersectionObserver(es => { if (es[0].intersectionRatio > .2) home(true); else if (!es[0].isIntersecting) home(false); }, { threshold: [0, .21] }).observe(s);
    s.addEventListener("pointermove", e => {
      const r = sv.getBoundingClientRect(), k = W / r.width, x = (e.clientX - r.left) * k, y = (e.clientY - r.top) * k;
      ls.forEach(l => { const m = l.parentNode.transform.baseVal[0].matrix, b = l.getBBox(), dx = m.e + b.width / 2 - x, dy = m.f + b.height / 2 - y, d = Math.hypot(dx, dy) || 1, f = Math.max(0, 1 - d / 330) * 90; l.style.setProperty("--dx", dx / d * f + "px"); l.style.setProperty("--dy", dy / d * f + "px"); });
    });
    s.addEventListener("pointerleave", () => home(true));
  });

  /* Willow and Wu: the title on each of the three comes up letter by letter when it is in view */
  if (!still) $$(".wi-series").forEach(w => {
    w.classList.add("wi-anim");
    const t = new IntersectionObserver(es => { if (es[0].isIntersecting) w.classList.add("is-up"); }, { threshold: .4 }), o = new IntersectionObserver(es => { if (!es[0].isIntersecting) w.classList.remove("is-up"); });
    t.observe($(".wi-over", w)); o.observe(w);
  });

  /* Körber: the semantic colours re-point themselves in every mode */
  $$("[data-modes]").forEach(p => {
    const li = $$(".ko-sem li", p).map(l => [l, JSON.parse(l.dataset.v)]);
    tabs(p, $$(".ko-tabs button", p), 3200, n => li.forEach(([l, v]) => { l.children[1].style.background = v[n][1]; l.children[2].textContent = v[n][0]; }));
  });
  $$(".ko-fnd").forEach(p => { const c = $(".ko-cols", p); tabs(p, $$(".ko-bps button", p), 1500, (n, b) => c.dataset.n = b.dataset.n); });

  /* Pratt: three colourways; the form as a window */
  /* Pratt Shows specimen: each line says its letter height */
  const prSize = () => $$(".pr-lab").forEach(l => { l.querySelector(".pr-px").textContent = Math.round(l.nextElementSibling.querySelector("svg").getBoundingClientRect().height * 700 / 748) + "px"; });
  prSize(); addEventListener("resize", prSize);
  $$("[data-pratt]").forEach(p => { const s = $(".pr-svg", p), c = $("span[data-cap]", p); tabs(p, $$(".pr-tabs button", p), 3000, (n, b) => { s.style.setProperty("--form", b.dataset.form); s.style.setProperty("--let", b.dataset.let); c.style.visibility = n ? "hidden" : ""; }); });
  $$("[data-cycle]").forEach(g => { const f = [...g.children]; let i = 0; every(g.closest(".ip"), 2600, () => { f[i].classList.remove("is-on"); f[i = (i + 1) % f.length].classList.add("is-on"); }); });

  /* Lenka Ilic: light on pressed metal */
  $$("[data-light]").forEach(l => l.parentNode.addEventListener("pointermove", e => { const r = l.getBoundingClientRect(); l.style.setProperty("--lx", ((e.clientX - r.left) / r.width * 2 - 1).toFixed(2) * -1.4); l.style.setProperty("--ly", ((e.clientY - r.top) / r.height * 2 - 1).toFixed(2) * -1.4); }));

  /* Literature Paper: words are placed in whatever the paper leaves free, line by line */
  $$("[data-wrap]").forEach(st => {
    const p = $(".li-text", st), fs = $$(".li-form", st), pn = st.closest(".ip"); if (!st.clientWidth) return;
    const words = p.textContent.trim().split(/\s+/); p.setAttribute("aria-label", p.textContent);
    p.innerHTML = words.map(w => `<span aria-hidden="true"></span>`).join(""); const sp = [...p.children]; sp.forEach((s, i) => s.textContent = words[i]); p.classList.add("is-set"); st.classList.add("is-live");
    const paths = fs.map(f => $("path", f)); let ws = [], lh = 0, gap = 0, W = 0, H = 0, F = [];
    /* each form as spans per scan row, in its own 0..1 height */
    const scan = paths.map((q, n) => {
      const vb = fs[n].viewBox.baseVal, c = document.createElement("canvas"), k = 160 / vb.height; c.width = Math.ceil(vb.width * k); c.height = 160;
      const x = c.getContext("2d", { willReadFrequently: true }); x.scale(k, k); x.fill(new Path2D(q.getAttribute("d"))); const d = x.getImageData(0, 0, c.width, 160).data;
      return { ar: vb.width / vb.height, rows: Array.from({ length: 160 }, (_, y) => { let o = [], a = -1; for (let i = 0; i <= c.width; i++) { const v = i < c.width && d[(y * c.width + i) * 4 + 3] > 90; if (v && a < 0) a = i; if (!v && a >= 0) { o.push([a / 160, i / 160]); a = -1; } } return o; }) };
    });
    const lay = () => {
      let i = 0; const pad = gap * 1.1;
      for (let y = 0; y + lh <= H + 2 && i < words.length; y += lh) {
        const cut = [];
        F.forEach((f, n) => { const a = Math.floor((y - f.y) / f.h * 160), b = Math.ceil((y + lh - f.y) / f.h * 160); for (let r = Math.max(0, a); r < Math.min(160, b); r += 2) scan[n].rows[r].forEach(s => cut.push([f.x + s[0] * f.h - pad, f.x + s[1] * f.h + pad])); });
        cut.sort((a, b) => a[0] - b[0]); let x = 0; const free = [];
        cut.forEach(c => { if (c[0] > x) free.push([x, c[0]]); x = Math.max(x, c[1]); }); if (x < W) free.push([x, W]);
        for (const [a, b] of free) { let u = a; while (i < words.length && u + ws[i] <= b) { sp[i].style.transform = `translate(${u}px,${y}px)`; sp[i].style.visibility = ""; u += ws[i] + gap; i++; } }
      }
      for (; i < words.length; i++) sp[i].style.visibility = "hidden";
      F.forEach((f, n) => fs[n].style.transform = `translate(${f.x}px,${f.y}px)`);
    };
    const size = () => {
      const first = !F.length, w0 = W, h0 = H; W = st.clientWidth; H = st.clientHeight; const cs = getComputedStyle(p), z = parseFloat(cs.fontSize); lh = z * 1.08; gap = z * .24; ws = sp.map(s => s.offsetWidth);
      const m = Math.min(1, W / 1000);
      F = fs.map((f, n) => { const h = +f.dataset.h * H * Math.max(.5, m), o = F[n]; f.style.height = h + "px"; f.style.width = h * scan[n].ar + "px"; return { h, x: first ? +f.dataset.x * W : o.x / w0 * W, y: first ? +f.dataset.y * H : o.y / h0 * H, vx: (n % 2 ? -1 : 1) * .22, vy: (n % 3 ? 1 : -1) * .16 }; });
      lay();
    };
    size(); addEventListener("resize", size); document.fonts?.ready.then(size);
    let held = -1, last = 0;
    fs.forEach((f, n) => {
      let ox, oy; f.addEventListener("pointerdown", e => { held = n; ox = e.clientX - F[n].x; oy = e.clientY - F[n].y; f.setPointerCapture(e.pointerId); f.classList.add("is-held"); });
      f.addEventListener("pointermove", e => { if (held !== n) return; F[n].x = e.clientX - ox; F[n].y = e.clientY - oy; lay(); });
      ["pointerup", "pointercancel"].forEach(t => f.addEventListener(t, () => { held = -1; f.classList.remove("is-held"); }));
      f.addEventListener("keydown", e => { const d = { ArrowLeft: [-20, 0], ArrowRight: [20, 0], ArrowUp: [0, -20], ArrowDown: [0, 20] }[e.key]; if (d) { F[n].x += d[0]; F[n].y += d[1]; lay(); e.preventDefault(); } });
    });
    if (!still) requestAnimationFrame(function step(t) {
      if (on.has(pn) && t - last > 30) { last = t; F.forEach((f, n) => { if (n === held) return; const w = f.h * scan[n].ar; f.x += f.vx; f.y += f.vy; if (f.x < -w * .15 && f.vx < 0 || f.x + w * .85 > W && f.vx > 0) f.vx *= -1; if (f.y < -f.h * .1 && f.vy < 0 || f.y + f.h * .9 > H && f.vy > 0) f.vy *= -1; }); lay(); }
      requestAnimationFrame(step);
    });
  });
  /* Literature Paper: the spreads on the table; the one picked up comes to the top */
  $$("[data-table]").forEach(tb => {
    let top = 9; tb._w = tb.clientWidth; const fs = $$("figure", tb), up = f => f.style.zIndex = ++top;
    fs.forEach(f => {
      let x = 0, y = 0, ox, oy, held = false; f._home = () => { x = y = 0; at(); }; const at = () => { f.style.setProperty("--dx", x + "px"); f.style.setProperty("--dy", y + "px"); };
      f.addEventListener("pointerdown", e => { if (e.button) return; held = true; up(f); ox = e.clientX - x; oy = e.clientY - y; f.setPointerCapture(e.pointerId); f.classList.add("is-held"); });
      f.addEventListener("pointermove", e => { if (!held) return; const t = tb.getBoundingClientRect(), cx = f.offsetLeft + f.offsetWidth / 2, cy = f.offsetTop + f.offsetHeight / 2; x = Math.max(-cx, Math.min(t.width - cx, e.clientX - ox)); y = Math.max(-cy, Math.min(t.height - cy, e.clientY - oy)); at(); });
      ["pointerup", "pointercancel"].forEach(t => f.addEventListener(t, () => { held = false; f.classList.remove("is-held"); }));
      f.addEventListener("keydown", e => { const d = { ArrowLeft: [-20, 0], ArrowRight: [20, 0], ArrowUp: [0, -20], ArrowDown: [0, 20], Enter: [0, 0] }[e.key]; if (d) { up(f); x += d[0]; y += d[1]; at(); e.preventDefault(); } });
    });
    addEventListener("resize", () => { if (tb.clientWidth !== tb._w) { tb._w = tb.clientWidth; fs.forEach(f => f._home()); } });
  });
  $$("[data-forms]").forEach(p => { const w = $(".li-forms", p); $$("button", w).forEach(b => { b.addEventListener("pointerenter", () => { b.classList.add("is-hot"); w.classList.add("is-tone"); tone(p, b.dataset.t); }); b.addEventListener("pointerleave", () => { b.classList.remove("is-hot"); w.classList.remove("is-tone"); tone(p, "#FFFFFF"); }); }); });

  /* Sarah Crowner: the cover's herringbone, and totems that trade colours with their ground */
  $$("[data-tiles]").forEach(p => {
    const s = $(".cr-tiles", p), blues = ["#0A73A2", "#0E7DAE", "#086692", "#1287B8"]; let ps = [], w0 = 0;
    const draw = () => {
      const W = p.clientWidth, H = p.clientHeight; if (Math.abs(W - w0) < 4) return; w0 = W; const c = Math.max(150, W / 7), h = c * .32, k = c * .42; let d = "", n = 0;
      for (let x = -1; x * c < W + c; x++) for (let y = -3; y * h < H + k * 2; y++) { const X = x * c, Y = y * h, a = x & 1 ? k : 0, b = x & 1 ? 0 : k; d += `<path style="fill:${blues[(n * 7 + x) % 4 & 3]}" d="M${X} ${Y + a}L${X + c} ${Y + b}V${Y + b + h}L${X} ${Y + a + h}Z"/>`; n++; }
      s.setAttribute("viewBox", `0 0 ${W} ${H}`); s.innerHTML = d; ps = [...s.children];
    };
    draw(); addEventListener("resize", draw);
    every(p, 260, () => { for (let k = 0; k < 4; k++) ps[Math.random() * ps.length | 0].style.fill = blues[Math.random() * 4 | 0]; });
  });
  $$("[data-totem]").forEach(p => {
    const c = $$(".cr-p", p), swap = e => { const b = e.style.background, f = e.style.color; e.style.background = f; e.style.color = b; }; let i = 0;
    c.forEach(e => { e.addEventListener("pointerenter", () => swap(e)); e.addEventListener("click", () => swap(e)); }); every(p, 2200, () => swap(c[i++ * 2 % c.length]));
  });
})();
