/* Malign Influence, one sheet in motion. The title and the words blow in over the whole window and settle on the
   front; the sheet turns slowly over; the photos come down from the top of the window like leaves and settle on
   the back; it turns again, the wind picks the text up, and so on. What is in the air is drawn on a canvas over
   the page, what has landed is drawn on the sheet. The pieces come from malign_motion.py. A click pauses and plays. */
(() => {
  const D = window.MALIGN, root = document.querySelector(".malign");
  if (!D || !root) return;
  const TEXT = 11.5, READ = 2.6, TURN = 4.2, PHOTOS = 11.2, LOOK = 3, REST = 1;      // one round, in seconds
  const T1 = TEXT + READ, P0 = T1 + TURN * .55, T2 = P0 + PHOTOS + LOOK, ROUND = T2 + TURN + REST;
  const clamp = v => Math.min(1, Math.max(0, v));
  const ease = v => (1 - Math.cos(Math.PI * v)) / 2;
  const smooth = v => (v = clamp(v), v * v * (3 - 2 * v));
  const rnd = (i, k) => { const v = Math.sin(i * 127.1 + k * 311.7 + 7) * 43758.5453; return v - Math.floor(v); };

  const text = [...D.letters, ...D.words].map((l, i) => {
    const word = i - D.letters.length;
    return { l, i, x: l[4] + l[6] / 2, y: l[5] + l[7] / 2, axis: word < 0 ? 0 : .27, flip: word < 0 ? 2.7 : 1.2,
      wait: word < 0 ? i * .075 : 1.3 + word * .085, last: 6 + rnd(i, 1) * 1.2 };
  });
  const photos = D.photos.map((q, n) => {
    const cx = q.reduce((s, p) => s + p[0], 0) / 4, cy = q.reduce((s, p) => s + p[1], 0) / 4;
    // two pixels in from the trim, so no white of the print comes along
    const quad = q.map(p => { const d = Math.hypot(p[0] - cx, p[1] - cy), g = (d - 2) / d; return [(p[0] - cx) * g, (p[1] - cy) * g]; });
    return { i: 100 + n, n, quad, x: cx, y: cy, axis: Math.atan2(q[1][1] - q[0][1], q[1][0] - q[0][0]), flip: 1.1, wait: n * 1.15, last: 6.4 + rnd(n, 9) * .9 };
  });

  /* The way through the window, as fractions of it: in from above, or up off the sheet and once around the page. */
  const way = (o, round, lift, home, vw, vh) => {
    const r = k => rnd(o.i + round * 53, k), side = r(2) < .5 ? -1 : 1;
    if (o.quad) return [[(.08 + .84 * r(3)) * vw, -.32 * vh], [(.5 + side * (.2 + .22 * r(4))) * vw, .2 * vh],
      [(.5 - side * (.16 + .24 * r(5))) * vw, (.45 + .1 * r(6)) * vh], [home[0] + side * .1 * vw, home[1] - .13 * vh], home];
    if (!lift) return [[r(3) * vw, -(.12 + .2 * r(4)) * vh], [(.5 + side * (.12 + .34 * r(5))) * vw, (.2 + .2 * r(6)) * vh],
      [(.5 - side * (.2 + .27 * r(7))) * vw, (.55 + .35 * r(8)) * vh], home];
    const a = Math.atan2(home[1] - vh / 2, home[0] - vw / 2), out = [home];
    for (let k = 1; k < 5; k++) {
      const b = a + k * 1.25 + (r(k + 3) - .5) * .5, g = .74 + .26 * r(k + 8);
      out.push([(.5 + .46 * g * Math.cos(b)) * vw, (.5 + .45 * g * Math.sin(b)) * vh]);
    }
    return [...out, home];
  };
  const along = (P, e) => {
    const n = P.length - 1, u = e * n, i = Math.min(n - 1, Math.floor(u)), f = u - i;
    const p = k => P[Math.min(n, Math.max(0, k))];
    return [0, 1].map(c => { const a = p(i - 1)[c], b = p(i)[c], d = p(i + 1)[c], g = p(i + 2)[c];
      return b + .5 * f * (d - a + f * (2 * a - 5 * b + 4 * d - g + f * (3 * (b - d) + g - a))); });
  };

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
      text.forEach((o, i) => { if (isBack || landed[i]) piece(c, o, o.l[4], o.l[5]); });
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
    const draw = now => {
      const round = Math.floor(now / ROUND), t = now - round * ROUND, lift = round > 0;
      const p1 = clamp((t - T1) / TURN), p2 = clamp((t - T2) / TURN), p = p2 || p1;
      turn.style.transform = `rotateY(${-180 * (ease(p1) + ease(p2))}deg)`;
      const dark = p < 1 ? Math.sin(Math.PI * ease(p)) ** 1.5 : 0;
      faces.forEach(f => { f.sh.style.opacity = .26 * dark; });

      const when = (o, from) => (t - from - o.wait) / o.last;
      const tp = text.map(o => when(o, 0)), pp = photos.map(o => when(o, P0));
      [[tp.map(v => v >= 1 || (lift && v <= 0)), 0], [pp.map(v => v >= 1), 1]].forEach(([landed, b]) => {
        const key = landed.map(Number).join("");
        if (faces[b].last !== key) { paint(faces[b].cv, !!b, landed); faces[b].last = key; }
      });

      const up = [...text.map((o, i) => [o, tp[i], lift]), ...photos.map((o, i) => [o, pp[i], false])].filter(a => a[1] > 0 && a[1] < 1);
      if (!up.length && clear) return;
      ac.setTransform(1, 0, 0, 1, 0, 0); ac.clearRect(0, 0, air.width, air.height); clear = !up.length;
      if (clear) return;
      const at = box.getBoundingClientRect(), vw = air.width / dpr, vh = air.height / dpr, S = at.width / D.w;
      up.forEach(([o, v, off]) => {
        const home = [at.left + o.x * S, at.top + o.y * S];
        const e = off ? 1 - (1 - v ** 1.6) ** 1.9 : 1 - (1 - v) ** 1.6;
        const [x, y] = along(way(o, round, off, home, vw, vh), e);
        const loose = smooth(v * 5) * (1 - v) ** 1.1, beat = 2 * Math.PI * (v * (o.quad ? 2.6 : 2.1) + rnd(o.i, 20));
        const sway = Math.sin(beat) * loose, big = 1 + loose * .35 * rnd(o.i, 21);
        const spin = (rnd(o.i + round, 22) - .5) * (o.quad ? 2.4 : 4) * smooth(v * 4) * (1 - smooth(v)) + sway * .45;
        const tilt = Math.cos(beat * .8) * loose * o.flip;
        ac.setTransform(dpr, 0, 0, dpr, 0, 0);
        ac.translate(x + sway * (o.quad ? .07 : .035) * vw, y - Math.abs(sway) * .03 * vh);
        ac.rotate(spin + o.axis); ac.scale(S * big, S * big * Math.cos(tilt)); ac.rotate(-o.axis);
        if (!o.quad) return piece(ac, o, -o.l[6] / 2, -o.l[7] / 2);
        ac.save(); outline(ac, o.quad); ac.clip();
        const last = o.n === photos.length - 1, k = D.clean;
        last ? ac.drawImage(clean, k[0] - o.x, k[1] - o.y, k[2], k[3]) : ac.drawImage(back, -o.x, -o.y, back.naturalWidth / pq, back.naturalHeight / pq);
        ac.fillStyle = `rgba(0,0,0,${(.3 * (1 - Math.cos(tilt))).toFixed(3)})`; ac.fill(); ac.restore();
        if (last) { mirror(ac, S * dpr, at.left * dpr, at.top * dpr); D.over.forEach(i => piece(ac, text[i], text[i].l[4], text[i].l[5])); }   // it slides in under the title
      });
    };

    const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
    let now = still ? TEXT : 0, prev = 0, raf = 0, seen = false, on = !still;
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
    // it starts once half the sheet is in view and leaves the page alone when the sheet is nearly gone
    new IntersectionObserver(es => {
      const r = es[es.length - 1].intersectionRatio, was = seen;
      seen = was ? r > .2 : r >= .5;
      if (seen !== was) sync();
    }, { threshold: [0, .2, .21, .5, .51] }).observe(ground);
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
