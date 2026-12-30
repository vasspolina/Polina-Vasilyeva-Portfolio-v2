/* Malign Influence, one sheet in motion. Once: the lines slide in from the two sides of the window, the title runs in
   from the left and round its oval, the sheet turns over, the photos drop in from the sides onto the back. From then on
   the finished sheet only turns, every eight seconds. What is in the air is drawn on a canvas over the page, what has
   landed is drawn on the sheet. The pieces come from malign_motion.py. A click pauses and plays. */
(() => {
  const D = window.MALIGN, root = document.querySelector(".malign");
  if (!D || !root) return;
  const LINE = 1.5, TITLE0 = 0, RUN = 3.8, PHOTO = 1.5;                   // the arrivals, in seconds
  const FRONT = TITLE0 + RUN, T1 = FRONT + .5, TURN = 3.8, EVERY = 8, P0 = T1 + TURN * .85;
  const clamp = v => Math.min(1, Math.max(0, v));
  const ease = v => (1 - Math.cos(Math.PI * v)) / 2;
  const spin = v => ease(v ** .75);   // the turn picks up at once
  const out = (v, k) => 1 - (1 - v) ** k;

  /* The title's way: its own curve from the M on, and before the M a bend that comes level from the left.
     Distances are counted in type sizes, so the letters keep their spacing as they shrink. */
  const n = D.x.length, em = [0];
  for (let i = 1; i < n; i++) em.push(em[i - 1] + D.step * 2 / (D.size[i] + D.size[i - 1]));
  const mix = (a, i, f) => a[i] + (a[Math.min(i + 1, n - 1)] - a[i]) * f;
  const curve = e => {
    let lo = 0, hi = n - 1;
    while (hi - lo > 1) { const m = (lo + hi) >> 1; em[m] <= e ? lo = m : hi = m; }
    const f = (e - em[lo]) / (em[hi] - em[lo]);
    return { x: mix(D.x, lo, f), y: mix(D.y, lo, f), r: mix(D.rot, lo, f), k: mix(D.size, lo, f) };
  };
  const spot = l => { const i = Math.min(n - 2, Math.floor(l[8] / D.step)); return mix(em, i, l[8] / D.step - i); };
  const first = spot(D.letters[0]), last = spot(D.letters[D.letters.length - 1]), M = curve(first);
  const STEP = 20, BEND = 1700, level = Math.round(M.r / (2 * Math.PI)) * 2 * Math.PI, lead = [M];
  while (lead.length * STEP <= BEND) {
    const q = lead[lead.length - 1], v = lead.length * STEP / BEND, r = M.r + (level - M.r) * ease(v);
    lead.push({ x: q.x - STEP * Math.cos(r), y: q.y - STEP * Math.sin(r), r, k: M.k });
  }
  const place = e => {
    if (e >= first) return curve(e);
    const d = (first - e) * M.k / STEP, i = Math.floor(d), end = lead[lead.length - 1];
    if (i >= lead.length - 1) return { ...end, x: end.x - (d - lead.length + 1) * STEP };
    const a = lead[i], b = lead[i + 1], f = d - i, m = k => a[k] + (b[k] - a[k]) * f;
    return { x: m("x"), y: m("y"), r: m("r"), k: M.k };
  };
  const letters = D.letters.map(l => { const e = spot(l); return { l, e, home: curve(e) }; });

  /* the lines slide along their own slope, one from the left, the next from the right */
  const ANG = 15.6 * Math.PI / 180, ax = Math.cos(ANG), ay = Math.sin(ANG);
  let row = -1, reach = Infinity;
  const words = D.words.map(l => {
    const x = l[4] + l[6] / 2, y = l[5] + l[7] / 2, u = x * ax + y * ay;
    if (u < reach) row++;
    reach = u;
    return { l, x, y, side: row % 2 ? 1 : -1, wait: row * .07 };
  });
  const photos = D.photos.map((q, i) => {
    const x = q.reduce((s, p) => s + p[0], 0) / 4, y = q.reduce((s, p) => s + p[1], 0) / 4;
    // two pixels in from the trim, so no white of the print comes along
    const quad = q.map(p => { const d = Math.hypot(p[0] - x, p[1] - y), g = (d - 2) / d; return [(p[0] - x) * g, (p[1] - y) * g]; });
    return { quad, x, y, side: x < D.w / 2 ? -1 : 1, wait: i * .4 };
  });
  const DONE = P0 + photos[photos.length - 1].wait + PHOTO;

  const load = src => new Promise((ok, no) => { const im = new Image(); im.onload = () => ok(im); im.onerror = no; im.src = src; });

  const start = ([atlas, back, clean]) => {
    const pq = back.naturalWidth / D.w;
    const piece = (c, o, x, y) => c.drawImage(atlas, o.l[0], o.l[1], o.l[2], o.l[3], x, y, o.l[6], o.l[7]);
    const outline = (c, q) => { c.beginPath(); q.forEach((p, j) => c[j ? "lineTo" : "moveTo"](p[0], p[1])); c.closePath(); };
    const mirror = (c, s, x, y) => c.setTransform(-s, 0, 0, s, x + (D.w + D.shift) * s, y);

    /* a face with what has landed on it */
    const paint = (cv, isBack, landed) => {
      const c = cv.getContext("2d"), s = cv.width / D.w;
      c.setTransform(1, 0, 0, 1, 0, 0); c.fillStyle = "#fff"; c.fillRect(0, 0, cv.width, cv.height);
      isBack ? mirror(c, s, 0, 0) : c.setTransform(s, 0, 0, s, 0, 0);
      [...letters, ...words].forEach((o, i) => { if (isBack || landed[i]) piece(c, o, o.l[4], o.l[5]); });
      if (isBack) photos.forEach((o, i) => {
        if (!landed[i]) return;
        c.save(); c.setTransform(s, 0, 0, s, o.x * s, o.y * s); outline(c, o.quad); c.clip();
        c.drawImage(back, -o.x, -o.y, back.naturalWidth / pq, back.naturalHeight / pq); c.restore();
      });
    };

    const ground = root.querySelector(".duo-ground"), img = ground.querySelector("img");
    const box = document.createElement("span"), turn = document.createElement("span");
    box.className = "mg-sheet"; turn.className = "mg-turn"; img.replaceWith(box); box.append(img, turn);
    const faces = [0, 1].map(b => {
      const f = document.createElement("span"), cv = document.createElement("canvas"), sh = document.createElement("i");
      f.className = "mg-face" + (b ? " is-back" : ""); f.setAttribute("aria-hidden", "true"); f.append(cv, sh); turn.append(f);
      return { cv, sh, last: null };
    });
    const air = document.createElement("canvas"), ac = air.getContext("2d");
    air.className = "mg-air"; air.setAttribute("aria-hidden", "true"); document.body.append(air);

    let dpr = 1, clear = true;
    const draw = t => {
      const k = Math.max(0, Math.floor((t - T1) / EVERY)), p = clamp((t - T1 - k * EVERY) / TURN);
      turn.style.transform = `rotateY(${-180 * (k % 2 + spin(p))}deg)`;
      const dark = p < 1 ? Math.sin(Math.PI * spin(p)) ** 1.5 : 0;
      faces.forEach(f => { f.sh.style.opacity = .26 * dark; });

      const run = clamp((t - TITLE0) / RUN), wp = words.map(o => clamp((t - o.wait) / LINE)), pp = photos.map(o => clamp((t - P0 - o.wait) / PHOTO));
      [[...letters.map(() => run === 1), ...wp.map(v => v === 1)], pp.map(v => v === 1)].forEach((landed, b) => {
        const key = landed.map(Number).join("");
        if (faces[b].last !== key) { paint(faces[b].cv, !!b, landed); faces[b].last = key; }
      });

      const busy = t < FRONT || (t > P0 && t < DONE);
      if (!busy && clear) return;
      ac.setTransform(1, 0, 0, 1, 0, 0); ac.clearRect(0, 0, air.width, air.height); clear = !busy;
      if (clear) return;
      // the sheet's own units, and how far the window reaches past it on either side
      const at = box.getBoundingClientRect(), S = at.width / D.w, z = S * dpr, left = at.left / S, right = (air.width / dpr - at.right) / S;
      const base = () => ac.setTransform(z, 0, 0, z, at.left * dpr, at.top * dpr);
      const away = (o, half) => o.side < 0 ? -(o.x + left + half) : D.w - o.x + right + half;

      words.forEach((o, i) => {
        if (!wp[i] || wp[i] === 1) return;
        const d = o.side * (D.w + Math.max(left, right)) / ax * (1 - out(wp[i], 4));
        base(); piece(ac, o, o.l[4] + d * ax, o.l[5] + d * ay);
      });
      if (run && run < 1) {
        const gone = (last - first + (left + M.x) / M.k + 1) * (1 - out(run, 3));
        letters.forEach(o => {
          const q = place(o.e - gone), g = q.k / o.home.k;
          base(); ac.translate(q.x, q.y); ac.rotate(q.r - o.home.r); ac.scale(g, g); ac.translate(-o.home.x, -o.home.y);
          piece(ac, o, o.l[4], o.l[5]);
        });
      }
      photos.forEach((o, i) => {
        if (!pp[i] || pp[i] === 1) return;
        const e = 1 - out(pp[i], 3.2);
        base(); ac.translate(o.x + away(o, 480) * e, o.y - 900 * e * e); ac.rotate(o.side * .7 * e);
        ac.save(); outline(ac, o.quad); ac.clip();
        const under = i === photos.length - 1, c = D.clean;
        under ? ac.drawImage(clean, c[0] - o.x, c[1] - o.y, c[2], c[3]) : ac.drawImage(back, -o.x, -o.y, back.naturalWidth / pq, back.naturalHeight / pq);
        ac.restore();
        if (under) { mirror(ac, z, at.left * dpr, at.top * dpr); D.over.forEach(j => piece(ac, letters[j], letters[j].l[4], letters[j].l[5])); }   // it slides in under the title
      });
    };

    const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
    let now = still ? FRONT : 0, prev = 0, raf = 0, seen = false, on = !still;
    const tick = ts => { now += Math.min(.05, Math.max(0, (ts - prev) / 1000)); prev = ts; draw(now); raf = requestAnimationFrame(tick); };
    const sync = () => {
      cancelAnimationFrame(raf); raf = 0;
      if (on && seen) { prev = performance.now(); raf = requestAnimationFrame(tick); }
      air.classList.toggle("is-up", seen); ground.setAttribute("aria-pressed", !on);
    };
    const fit = () => {
      dpr = Math.min(2, devicePixelRatio || 1);
      air.width = Math.round(document.documentElement.clientWidth * dpr); air.height = Math.round(innerHeight * dpr);
      air.style.width = air.width / dpr + "px"; air.style.height = air.height / dpr + "px";
      const w = Math.round(box.clientWidth * dpr), h = Math.round(box.clientHeight * dpr);
      if (w && h) faces.forEach(f => { if (f.cv.width !== w || f.cv.height !== h) { f.cv.width = w; f.cv.height = h; f.last = null; } });
      clear = false; draw(now);
    };
    const flip = () => { on = !on; sync(); };
    ground.setAttribute("role", "button"); ground.tabIndex = 0; ground.setAttribute("aria-label", "Malign Influence, the poster turning over, front and back. Pause");
    ground.addEventListener("click", flip);
    ground.addEventListener("keydown", e => { if (e.key === " " || e.key === "Enter") { e.preventDefault(); flip(); } });
    fit(); root.classList.add("is-live");
    new ResizeObserver(fit).observe(ground); addEventListener("resize", fit);
    addEventListener("scroll", () => { if (seen && !raf) draw(now); }, { passive: true });
    // it starts once a quarter of the sheet is in view and leaves the page alone when the sheet is nearly gone
    new IntersectionObserver(es => {
      const r = es[es.length - 1].intersectionRatio, was = seen;
      seen = was ? r > .1 : r >= .25;
      if (seen !== was) sync();
    }, { threshold: [0, .1, .11, .25, .26] }).observe(ground);
    D.seek = v => { on = false; sync(); draw(now = v); };
  };

  /* nothing is fetched until the section is near */
  const io = new IntersectionObserver(es => {
    if (!es.some(e => e.isIntersecting)) return;
    io.disconnect();
    Promise.all([root.dataset.atlas, root.dataset.back, root.dataset.photo].map(load)).then(start, () => {});
  }, { rootMargin: "800px" });
  io.observe(root);
})();
