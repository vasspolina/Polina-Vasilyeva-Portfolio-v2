/* The Princess posts, the story sequence and the posters, set live over their own pictures: each rests as designed, then its type goes kinetic.
   Words multiply into rows that swell and close in a wave, letters stretch, the photograph wipes. Rows keep whole words at every edge.
   The teaser on a phone and the launch email carry the same poster and move the same way, in their own black and red.
   Frames are the deck's own units (post 400 x 500, story 338.6 x 602.6). Posters move their own picture: the three faces close to strips and open again in turn, never squeezed, and SISTERS takes the room.
   Runs only on screen; a click pauses. Without JS the pictures stay. */
(() => {
  const box = document.querySelector(".si-letters");
  if (!box || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  const RED = "#ee2c2f", INK = "#231f20", TAU = Math.PI * 2;
  const mix = (a, b, k) => a + (b - a) * k, clamp = v => Math.min(1, Math.max(0, v));
  const ease = v => { v = clamp(v); return v < .5 ? 8 * v ** 4 : 1 - 8 * (1 - v) ** 4; };
  const each = (a, b, k) => a.map((v, i) => mix(v, b[i], k));   // one box into another

  // a word: its letters as paths, each with its own box
  const ns = "http://www.w3.org/2000/svg", ruler = document.createElementNS(ns, "svg");
  ruler.setAttribute("style", "position:absolute;width:0;height:0;visibility:hidden"); document.body.append(ruler);
  const word = ds => {
    const L = ds.map(d => { const p = document.createElementNS(ns, "path"); p.setAttribute("d", d); ruler.append(p); const b = p.getBBox(); return { p: new Path2D(d), x: b.x, y: b.y, w: b.width, h: b.height }; });
    const x = L[0].x, r = Math.max(...L.map(l => l.x + l.w)), y = Math.min(...L.map(l => l.y)), b = Math.max(...L.map(l => l.y + l.h));
    return { L, x, y, w: r - x, h: b - y };
  };
  const W = JSON.parse(box.textContent), PRINCESS = word(W.princess), SISTERS = word(W.sisters); ruler.remove();

  // the word in a box; per letter, by(i) may give its own [y, height]
  function set(c, w, [x, y, wd, h], by, ink = RED) {
    if (h < .4) return;
    c.fillStyle = ink;
    w.L.forEach((l, i) => {
      const [ly, lh] = by ? by(i) : [y, h]; if (lh < .4) return;
      c.save(); c.translate(x, ly); c.scale(wd / w.w, lh / w.h); c.translate(-w.x, -w.y); c.fill(l.p); c.restore();
    });
  }
  const font = (c, s) => { c.font = `400 ${s}px AWG, "Helvetica Neue", Arial, sans-serif`; c.fillStyle = RED; c.textAlign = "left"; c.textBaseline = "alphabetic"; };
  const say = (c, t, x, base, s, a = 1, w) => {   // a line centred on x, to the width it has in the deck
    if (a <= 0) return; font(c, s); const k = w ? w / c.measureText(t).width : 1;
    c.save(); c.globalAlpha = a; c.translate(x, base); c.scale(k, 1); c.fillText(t, -c.measureText(t).width / 2, 0); c.restore();
  };
  const ink = (c, t, x, base, s) => { font(c, s); const m = c.measureText(t), w = m.actualBoundingBoxRight + m.actualBoundingBoxLeft; return [x - w / 2, base - m.actualBoundingBoxAscent, w, m.actualBoundingBoxAscent + m.actualBoundingBoxDescent]; };
  const line = (c, t, [x, y, w, h], s = 18) => {   // a line stretched to fill a box
    if (h < .4) return; font(c, s); const m = c.measureText(t), iw = m.actualBoundingBoxRight + m.actualBoundingBoxLeft, ih = m.actualBoundingBoxAscent + m.actualBoundingBoxDescent;
    c.save(); c.translate(x, y); c.scale(w / iw, h / ih); c.fillText(t, m.actualBoundingBoxLeft, m.actualBoundingBoxAscent); c.restore();
  };
  // the photograph in its place, seen through a window from y to y + h
  const photo = (c, im, [x, y, w, h], [wy, wh], W) => { if (wh <= 0) return; c.save(); c.beginPath(); c.rect(0, wy, W, wh); c.clip(); c.drawImage(im, x, y, w, h); c.restore(); };
  // n rows that fill (a stack leaves and comes home as one, so its rows never touch) y to y + h; the swell travels through them
  function wave(n, y, h, gap, t) {
    const v = Array.from({ length: n }, (_, i) => .1 + (.5 + .5 * Math.cos(TAU * (i / n - t))) ** 2.4), sum = v.reduce((a, b) => a + b), room = h - gap * (n - 1);
    return v.map(a => { const r = [y, a / sum * room]; y += r[1] + gap; return r; });
  }
  const ground = (c, ...b) => { c.fillStyle = INK; c.fillRect(...(b.length > 2 ? b : [0, 0, ...b])); };

  // k(i): how far the i-th part has gone from rest (0) to motion (1); t: turns of the wave
  const SIZE = {}, SCENES = {
    "post-40"(c, k, t, im) {   // letters climb the photograph, one after another
      ground(c, 400, 500); photo(c, im, [-1, 42, 403, 459], [42, 458], 400);
      say(c, "introducing ashley wang as", 200.1, 26.9, 12, 1, 222);
      const w = k(0), x = [0, 380, mix(264.2, 400, w), 121];
      say(c, "06. 07. 2021", 331, 449, 12, 1 - w * 4, 91);
      set(c, PRINCESS, x, i => { const g = k(i * .5), top = mix(380, 50 + 190 * (.5 - .5 * Math.cos(TAU * (t - i / 8))), g); return [top, 501 - top]; });
    },
    "post-51"(c, k, t, im) {   // the name multiplies down and closes over the photograph
      ground(c, 400, 500); const n = 5, r = wave(n, 8.7, 443, 5, t), low = mix(170, 460, k(0));
      photo(c, im, [-2, mix(170, 460, k(0)), 404, 332], [low, 460 - low], 400);
      r.forEach((b, i) => { const g = k(0); set(c, PRINCESS, [7, mix(i ? 166 : 8.7, b[0], g), 334, mix(i ? 0 : 153.1, b[1], g)]); });
      c.fillStyle = INK; c.fillRect(0, 460, 400, 40); say(c, "SHE RULES THE SCHOOL AND LEADS BY EXAMPLE", 201, 484.4, 11, 1, 370);
      c.save(); c.translate(378.6, 85.7); c.rotate(-Math.PI / 2); say(c, "06. 07. 2021", 0, 0, 19, 1, 145); c.restore();
    },
    "post-72"(c, k, t, im) {   // rows rise through the photograph
      ground(c, 400, 500); photo(c, im, [-1.4, -1, 402, 503], [42, 458], 400);
      say(c, "06. 07. 2021", 200.3, 26.2, 10, 1, 80);
      const n = 4, r = wave(n, 50, 404.2, 5, -t);
      r.forEach((b, i) => { const last = i === n - 1, g = k(0); set(c, PRINCESS, [30.1, mix(298.3, b[0], g), 339.9, mix(last ? 155.9 : 0, b[1], g)]); });
      say(c, "SHE RULES THE SCHOOL AND LEADS BY EXAMPLE", 199.9, 483.7, 10, 1, 338);
    },
    "post-53"(c, k, t, im) {   // photograph and name change places, letter by letter
      ground(c, 400, 500); const p = mix(25.4, 231, k(1.2));
      photo(c, im, [-2, p, 403, 270], [p, 269.5], 400);
      const up = k(0), d = mix(493, 222, up);
      say(c, "introducing ashley wang as", 199.5, mix(17.6, -8, clamp(up * 2)), 20, 1, 375);
      set(c, PRINCESS, [13, 284.5, 374, 171.4], i => { const g = k(i * .32), s = 46 * Math.sin(TAU * (t * 2 - i / 8)) * g; return [mix(284.5, 12, g), mix(171.4, 168, g) + Math.max(0, s) - (s < 0 ? -s * .7 : 0)]; });
      say(c, "06. 07. 2021", 199, d, 33, 1 - clamp(up * 3), 248);
    },
    "story-90"(c, k, t, im) {   // the name multiplies up
      ground(c, 338.6, 602.6); const n = 6, r = wave(n, 62, 520.3, 5, -t), low = mix(428, 58.6, k(0));
      photo(c, im, [-2, low - 369.4, 342, 369.7], [58.6, low - 58.6], 338.6);
      say(c, "ashley wang as", 169.4, 42.6, 18, 1, 184);
      r.forEach((b, i) => { const last = i === n - 1, g = k(0); set(c, PRINCESS, [15.9, mix(441.7, b[0], g), 306.7, mix(last ? 140.6 : 0, b[1], g)]); });
    },
    "story-91"(c, k, t) {   // every line takes the width, the swell reads them in order
      ground(c, 338.6, 602.6); const L = [["SHE RULES", 238.3], ["THE SCHOOL", 261.3], ["AND", 307.3], ["LEADS", 353.4], ["BY EXAMPLE", 376.4]];
      wave(5, 16, 570.6, 9, t).forEach((b, i) => { const g = k(0); line(c, L[i][0], each(ink(c, L[i][0], 169.6, L[i][1], 18), [16, b[0], 306.6, b[1]], g)); });
    },
    "story-92"(c, k, t) {
      ground(c, 338.6, 602.6); const n = 5, r = wave(n, 31.5, 492, 5, t);
      c.save(); c.shadowColor = `rgba(238,44,47,${.75 * (1 - k(0))})`; c.shadowBlur = k(0) < 1 ? 4 * c.unit : 0;
      r.forEach((b, i) => { const g = k(0); set(c, SISTERS, [23.5, mix(i ? 189.7 : 31.5, b[0], g), 290.1, mix(i ? 0 : 158.2, b[1], g)]); });
      c.restore(); say(c, "06. 07. 2021", 169.5, 565.3, 18, 1, 141);
    },
    "story-93"(c, k, t) {
      ground(c, 338.6, 602.6); const L = ["written and directed", "by PAVEL BRENNER"], at = [296, 319.2], n = 6;
      wave(n, 16, 570.6, 9, -t).forEach((b, i) => {
        const g = k(0), s = L[i % 2], r = ink(c, s, 169.3, at[i % 2], 18);
        if (i < 2) r.splice(1, 3, 280, 306.6, 0); else if (i > 3) r.splice(1, 3, 326, 306.6, 0);
        if (i < 2 || i > 3) r[0] = 16;
        line(c, s, each(r, [16, b[0], 306.6, b[1]], g));
      });
    }
  };

  /* A poster as a stack from top to foot: faces are windows that close around the eyes, the title stretches, all else only moves. */
  function poster(b) {
    const [W, H] = b.s, [x0, x1] = b.x, [tx, ty, tw, th] = b.t, pad = 12, V = [...b.f.map((f, i) => ({ y: f[0], h: f[1] - f[0], face: i })), { y: ty, h: th, face: -1 }].sort((p, q) => p.y - q.y);
    const top = V[0].y, end = V[3].y + V[3].h;
    return (c, k, t, im) => {
      const g = k(0); if (g <= 0) return false;   // at rest the picture itself shows
      const size = V.map(v => v.face < 0 ? 0 : v.h * mix(1, .16 + .84 * (.5 + .5 * Math.cos(TAU * (v.face / 3 - t))) ** 1.3, g));
      const part = (sy, sh, y) => { if (sh > 0) c.drawImage(im, x0, sy, x1 - x0, sh, x0, y, x1 - x0, sh); };
      c.drawImage(im, 0, 0, W, H); ground(c, x0, top, x1 - x0, end - top); if (b.g) { c.fillStyle = b.g; c.fillRect(x0, top, x1 - x0, end - top); }
      let y = top, room = b.f.reduce((a, f) => a + f[1] - f[0], th) - size.reduce((a, v) => a + v, 0), title;
      V.forEach((v, i) => {
        if (v.face < 0) {   // credits set beside the title keep their size and stay at its top
          c.save(); c.beginPath(); c.rect(x0, y, x1 - x0, room); c.clip(); if (tx - x0 > 60) c.drawImage(im, x0, v.y, tx - pad - x0, v.h, x0, y, tx - pad - x0, v.h);
          const r = tx + tw + pad; if (x1 - r > 60) c.drawImage(im, r, v.y, x1 - r, v.h, r, y, x1 - r, v.h); c.restore(); title = [tx, y, tw, room]; y += room;
        } else { const h = size[i]; part(v.y + (v.h - h) * (b.e ? b.e[v.face] : .46), h, y); y += h; }
        if (i < 3) { const a = v.y + v.h, gap = V[i + 1].y - a; part(a, gap, y); y += gap; }
      });
      set(c, SISTERS, title, null, b.r);
    };
  }
  Object.entries(W.bands).forEach(([n, b]) => { n = b.n || "poster-" + n; SCENES[n] = poster(b); SIZE[n] = b.s; });   // b.n: the same poster in the teaser and the email

  const LOOP = 10.5, GO = 2.6, IN = 1.5, BACK = 7.6, STEP = .16;   // seconds: rest, out, motion, home
  const on = new Set(); let raf = 0;
  function draw(now) {
    raf = on.size ? requestAnimationFrame(draw) : 0;
    on.forEach(x => {
      if (!x.held) x.time += Math.min(.05, (now - (x.last || now)) / 1000); x.last = now;
      const s = ((x.time - x.wait) % LOOP + LOOP) % LOOP, r = x.el.clientWidth, dpr = Math.min(devicePixelRatio, 2), w = Math.round(r * dpr), h = Math.round(x.ratio ? w * x.ratio : x.el.clientHeight * dpr);
      if (!w) return; if (x.cv.width !== w || x.cv.height !== h) { x.cv.width = w; x.cv.height = h; }
      const c = x.c, [W, H] = x.size; c.setTransform(w / W, 0, 0, h / H, 0, 0); c.unit = w / W;
      const still = x.scene(c, i => ease((s - GO - i * STEP) / IN) * (1 - ease((s - BACK - i * STEP) / IN)), (s - GO) / 4.2, x.im);
      const o = still === false ? "0" : "1"; if (x.cv.style.opacity !== o) x.cv.style.opacity = o;
    });
  }
  const io = new IntersectionObserver(es => es.forEach(e => {
    const x = e.target.post; if (e.isIntersecting) { x.last = 0; on.add(x); if (!raf) raf = requestAnimationFrame(draw); } else on.delete(x);
  }), { rootMargin: "60px" });

  async function start(img, name, i) {
    const url = img.getAttribute("src"), im = new Image(), own = SIZE[name], has = /^post-|story-90/.test(name);
    if (has) { im.src = url.replace(/(post|story)-(\d+)/, "pic-$2"); await new Promise((ok, no) => { im.onload = ok; im.onerror = no; }); }
    if (own) { im.src = img.currentSrc || url; await im.decode(); }
    await document.fonts.load("400 18px AWG");
    const el = document.createElement("div"), cv = document.createElement("canvas"); el.className = "si-post"; cv.setAttribute("aria-hidden", "true");
    img.replaceWith(el); el.append(img, cv);
    const x = el.post = { el, cv, c: cv.getContext("2d"), im, scene: SCENES[name], ratio: own && own[1] / own[0], size: own || (name.startsWith("post-") ? [400, 500] : [338.6, 602.6]), wait: i * .55, time: 0 };
    el.addEventListener("click", () => { x.held = !x.held; }); io.observe(el);
  }
  const near = new IntersectionObserver((es, o) => es.forEach(e => { if (!e.isIntersecting) return; o.unobserve(e.target); start(e.target, e.target.dataset.post, +e.target.dataset.i).catch(() => {}); }), { rootMargin: "500px" });
  Object.keys(SCENES).forEach((n, i) => { const img = document.querySelector(`.si-g img[src*="/${n}."]`); if (img) { img.dataset.post = n; const all = [...img.parentElement.children]; img.dataset.i = all.indexOf(img); near.observe(img); } });
})();
