/* Malign Influence, the poster in motion. Front and back turn over together and trade places; as each new face
   comes round, the title runs out along its oval, the lines come in, and on the back the photos land.
   The pieces come from malign_motion.py. A click pauses and plays. */
(() => {
  const D = window.MALIGN, root = document.querySelector(".malign");
  if (!D || !root) return;
  const LEAD = 1.2, PERIOD = 6.6, TURN = 1.25, LAG = .14;                  // the turn, in seconds
  const RUN = 2.4, LINE0 = .3, LINE = .09, PHOTO0 = 1.7, PHOTO = .24;      // what happens on the new face
  const clamp = v => Math.min(1, Math.max(0, v));
  const inOut = v => v < .5 ? 8 * v ** 4 : 1 - 8 * (1 - v) ** 4;
  const out = v => 1 - (1 - v) ** 4;

  /* Along the curve, distances are counted in type sizes, so the letters keep their spacing as they shrink or grow. */
  const n = D.x.length, em = [0];
  for (let i = 1; i < n; i++) em.push(em[i - 1] + D.step * 2 / (D.size[i] + D.size[i - 1]));
  const mix = (a, i, f) => a[i] + (a[Math.min(i + 1, n - 1)] - a[i]) * f;
  const place = e => {
    let lo = 0, hi = n - 1;
    while (hi - lo > 1) { const m = (lo + hi) >> 1; em[m] <= e ? lo = m : hi = m; }
    const f = (e - em[lo]) / (em[hi] - em[lo]);
    return { x: mix(D.x, lo, f), y: mix(D.y, lo, f), r: mix(D.rot, lo, f), k: mix(D.size, lo, f) };
  };
  const letters = D.letters.map(l => {
    const i = Math.min(n - 2, Math.floor(l[8] / D.step)), e = mix(em, i, l[8] / D.step - i);
    return { l, e, home: place(e) };
  });
  const far = letters[letters.length - 1].e;

  const load = src => new Promise((ok, no) => { const im = new Image(); im.onload = () => ok(im); im.onerror = no; im.src = src; });

  const start = ([atlas, back]) => {
    const pq = back.naturalWidth / D.w;
    /* one face, t seconds after it came into view */
    const paint = (cv, isBack, t) => {
      const c = cv.getContext("2d"), s = cv.width / D.w;
      c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1;
      c.fillStyle = "#fff"; c.fillRect(0, 0, cv.width, cv.height);
      const base = () => isBack ? c.setTransform(-s, 0, 0, s, (D.w + D.shift) * s, 0) : c.setTransform(s, 0, 0, s, 0, 0);
      base();
      D.lines.forEach((l, i) => {
        const a = clamp((t - LINE0 - i * LINE) / .28);
        if (a) { c.globalAlpha = a; c.drawImage(atlas, l[0], l[1], l[2], l[3], l[4], l[5], l[6], l[7]); }
      });
      const gone = (1 - out(clamp(t / RUN))) * (far + .4);
      letters.forEach(({ l, e, home }) => {
        const at = e - gone;
        if (at <= 0) return;
        c.globalAlpha = gone ? clamp(at / .5) : 1;
        base();
        if (gone) {
          const p = place(at), k = p.k / home.k;
          // on the move the tall letters keep clear of the trim; the inset is gone by the time they settle
          const a = Math.min(1, gone / 4) * 50, dx = D.w / 2 - p.x, dy = D.h / 2 - p.y, d = Math.hypot(dx, dy);
          c.translate(p.x + dx / d * a, p.y + dy / d * a); c.rotate(p.r - home.r); c.scale(k, k); c.translate(-home.x, -home.y);
        }
        c.drawImage(atlas, l[0], l[1], l[2], l[3], l[4], l[5], l[6], l[7]);
      });
      if (isBack) D.photos.forEach((q, i) => {
        const a = clamp((t - PHOTO0 - i * PHOTO) / .3);
        if (!a) return;
        const xs = q.map(p => p[0]), ys = q.map(p => p[1]), x = Math.min(...xs), y = Math.min(...ys), w = Math.max(...xs) - x, h = Math.max(...ys) - y;
        const z = 1 + .05 * (1 - out(a)), cx = x + w / 2, cy = y + h / 2;
        c.save(); c.globalAlpha = a;
        c.setTransform(s * z, 0, 0, s * z, s * cx * (1 - z), s * cy * (1 - z));
        c.beginPath(); q.forEach((p, j) => {
          const d = Math.hypot(p[0] - cx, p[1] - cy), g = (d - 2) / d;
          c[j ? "lineTo" : "moveTo"](cx + (p[0] - cx) * g, cy + (p[1] - cy) * g);
        });
        c.clip(); c.drawImage(back, x * pq, y * pq, w * pq, h * pq, x, y, w, h); c.restore();
      });
    };

    const sheets = [...root.querySelectorAll(".duo-ground img")].map((img, j) => {
      const box = document.createElement("span"), turn = document.createElement("span");
      box.className = "mg-sheet"; turn.className = "mg-turn";
      img.replaceWith(box); box.append(img, turn);
      const faces = [0, 1].map(b => {
        const f = document.createElement("span"), cv = document.createElement("canvas"), sh = document.createElement("i");
        f.className = "mg-face" + (b ? " is-back" : ""); f.setAttribute("aria-hidden", "true"); f.append(cv, sh); turn.append(f);
        return { cv, sh, last: null };
      });
      return { j, box, turn, faces };
    });

    const draw = t => sheets.forEach(({ j, turn, faces }) => {
      const at = t - LEAD - j * LAG, k = Math.max(0, Math.floor(at / PERIOD)), u = at - k * PERIOD;
      const p = inOut(clamp(u / TURN)), past = p >= .5;
      turn.style.transform = `rotateY(${-180 * (((k + j) % 2) + p)}deg)`;
      const up = (j + k + (past ? 1 : 0)) % 2, f = faces[up];
      const age = past ? u - TURN / 2 : 99;
      const key = Math.min(age, 9);
      if (f.last !== key) { paint(f.cv, up === 1, age); f.last = key; }
      f.sh.style.opacity = past ? .3 * (2 - 2 * p) ** 2 : .62 * (2 * p) ** 1.2;
    });

    let now = 0, prev = 0, raf = 0, seen = false, on = !matchMedia("(prefers-reduced-motion: reduce)").matches;
    const tick = ts => {
      now += Math.min(.05, (ts - prev) / 1000 || 0); prev = ts;
      draw(now); raf = requestAnimationFrame(tick);
    };
    const sync = () => {
      cancelAnimationFrame(raf); raf = 0;
      if (on && seen) { prev = performance.now(); raf = requestAnimationFrame(tick); }
      ground.setAttribute("aria-pressed", !on);
    };
    const fit = () => {
      const q = Math.min(2, devicePixelRatio || 1);
      sheets.forEach(({ box, faces }) => faces.forEach(f => {
        const w = Math.round(box.clientWidth * q), h = Math.round(box.clientHeight * q);
        if (w && (f.cv.width !== w || f.cv.height !== h)) { f.cv.width = w; f.cv.height = h; f.last = null; }
      }));
      draw(now);
    };
    const ground = root.querySelector(".duo-ground");
    ground.setAttribute("role", "button"); ground.tabIndex = 0; ground.setAttribute("aria-label", "Malign Influence, the poster front and back, turning. Pause");
    ground.addEventListener("click", () => { on = !on; sync(); });
    ground.addEventListener("keydown", e => { if (e.key === " " || e.key === "Enter") { e.preventDefault(); on = !on; sync(); } });
    fit(); root.classList.add("is-live");
    new ResizeObserver(fit).observe(ground);
    new IntersectionObserver(es => { seen = es[es.length - 1].isIntersecting; sync(); }, { threshold: .25 }).observe(ground);
    D.seek = t => { on = false; sync(); draw(now = t); };
  };

  /* nothing is fetched until the section is near */
  const io = new IntersectionObserver(es => {
    if (!es.some(e => e.isIntersecting)) return;
    io.disconnect();
    Promise.all([load(root.dataset.atlas), load(root.dataset.back)]).then(start, () => {});
  }, { rootMargin: "800px" });
  io.observe(root);
})();
