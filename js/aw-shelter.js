/* The two bus shelters play: each screen rests as photographed, then its picture closes to a strip around the eyes,
   SISTERS takes the room letter by letter, and the three sisters cut through the strip at two a second.
   The drawing is made flat (640 x 1200, the screen's own pixels from shelter-N-screen.webp) and laid back into the photograph
   through the four corners of its glass, so it keeps the perspective; black and red take the light the glass has in the picture.
   The clock's colon blinks. Runs only on screen; a click pauses. Without JS, or with reduced motion, the photographs stay. */
(() => {
  const all = [...document.querySelectorAll(".si-shelter")], box = document.querySelector(".si-letters");
  if (!all.length || !box || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  const W = 640, H = 1200, PH = 692, STRIP = 210, FOOT = 1092, TX = 51.5, TW = 547, TAU = Math.PI * 2;
  const LOOP = 12, GO = 2.2, IN = 1.3, BACK = 8.4, CUT = .5;   // seconds: rest, out, hold with cuts, home
  const mix = (a, b, k) => a + (b - a) * k, clamp = v => Math.min(1, Math.max(0, v));
  const ease = v => { v = clamp(v); return v < .5 ? 8 * v ** 4 : 1 - 8 * (1 - v) ** 4; };

  // SISTERS: its seven letters as paths, each with its own box
  const ns = "http://www.w3.org/2000/svg", ruler = document.createElementNS(ns, "svg");
  ruler.setAttribute("style", "position:absolute;width:0;height:0;visibility:hidden"); document.body.append(ruler);
  const L = JSON.parse(box.textContent).sisters.map(d => { const p = document.createElementNS(ns, "path"); p.setAttribute("d", d); ruler.append(p); const b = p.getBBox(); return { p: new Path2D(d), x: b.x, y: b.y, w: b.width, h: b.height }; });
  ruler.remove();
  const wx = L[0].x, ww = Math.max(...L.map(l => l.x + l.w)) - wx, wy = Math.min(...L.map(l => l.y)), wh = Math.max(...L.map(l => l.y + l.h)) - wy;

  // a flat rectangle w x h onto four points: the matrix3d that lays the canvas into the glass
  function lay([[x0, y0], [x1, y1], [x2, y2], [x3, y3]], w, h) {
    const dx1 = x1 - x2, dx2 = x3 - x2, sx = x0 - x1 + x2 - x3, dy1 = y1 - y2, dy2 = y3 - y2, sy = y0 - y1 + y2 - y3, d = dx1 * dy2 - dx2 * dy1;
    const g = (sx * dy2 - dx2 * sy) / d, k = (dx1 * sy - sx * dy1) / d;
    const a = [(x1 - x0 + g * x1) / w, (y1 - y0 + g * y1) / w, g / w], b = [(x3 - x0 + k * x3) / h, (y3 - y0 + k * y3) / h, k / h];
    return `matrix3d(${a[0]},${a[1]},0,${a[2]},${b[0]},${b[1]},0,${b[2]},0,0,1,0,${x0},${y0},0,1)`;
  }
  const load = src => new Promise((ok, no) => { const im = new Image(); im.onload = () => ok(im); im.onerror = no; im.src = src; });

  const on = new Set(); let raf = 0;
  function draw(now) {
    raf = on.size ? requestAnimationFrame(draw) : 0;
    on.forEach(x => {
      if (!x.held) x.time += Math.min(.05, (now - (x.last || now)) / 1000); x.last = now;
      const s = ((x.time - x.wait) % LOOP + LOOP) % LOOP, c = x.c, g = ease((s - GO) / IN) * (1 - ease((s - BACK) / IN));
      const colon = x.time % 2 < 1 ? "0" : "1"; if (x.colon.style.opacity !== colon) x.colon.style.opacity = colon;
      const show = g > 0 ? "1" : "0"; if (x.cv.style.opacity !== show) x.cv.style.opacity = show;
      if (g <= 0) return;
      const h = mix(PH, STRIP, g), top = h + 86, room = FOOT - top, t = (s - GO) / 3.4;
      c.shadowBlur = 0; c.drawImage(x.ground, 0, 0, W, H);
      c.drawImage(x.tex, 0, 1100, W, 100, 0, 1100, W, 100);                                   // the two lines at the foot stay
      const n = g === 1 ? Math.floor((s - GO - IN - .9) / CUT) : -1, face = n >= 0 && n < 6 ? x.eyes[(n + x.first) % 3] : null;
      if (face) c.drawImage(face, 8, 4, 620, STRIP - 4); else c.drawImage(x.tex, 0, mix(0, x.eye - STRIP / 2, g), W, h, 0, 0, W, h);
      c.drawImage(x.tex, 170, 722, 300, 44, 170, h + 30, 300, 44);                           // the wordmark rides on the title
      // the title: every letter stands on the same foot and reaches up in turn; its red is the glass's own
      const o = x.oc; o.globalCompositeOperation = "source-over"; o.clearRect(0, 0, W, H); o.fillStyle = "#000";
      L.forEach((l, i) => {
        const y = top + g * room * .52 * (.5 - .5 * Math.cos(TAU * (t - i / 7))), k = TW / ww;
        o.save(); o.translate(TX + (l.x - wx) * k, y); o.scale(k, (FOOT - y) / wh); o.translate(-l.x, -wy); o.fill(l.p); o.restore();
      });
      o.globalCompositeOperation = "source-in"; o.drawImage(x.red, 0, 0, W, H);
      c.shadowColor = "rgba(255, 24, 20, .5)"; c.shadowBlur = 7; c.drawImage(x.off, 0, 0); c.shadowBlur = 0;
    });
  }
  const io = new IntersectionObserver(es => es.forEach(e => {
    const x = e.target.shelter; if (e.isIntersecting) { x.last = 0; on.add(x); if (!raf) raf = requestAnimationFrame(draw); } else on.delete(x);
  }), { rootMargin: "60px" });

  async function start(el, i) {
    const img = el.querySelector("img"), at = n => img.getAttribute("src").replace(/shelter-\d(?=\.)/, n), n = el.dataset.n;
    const [tex, ground, red, ...eyes] = await Promise.all([n + "-screen", n + "-ground", n + "-red", "shelter-eyes-warrior", "shelter-eyes-mentor", "shelter-eyes-princess"].map(f => load(at(f).replace(/\.webp/, /ground|red/.test(f) ? ".png" : ".webp"))));
    const cv = document.createElement("canvas"), off = document.createElement("canvas"); cv.width = off.width = W; cv.height = off.height = H; cv.setAttribute("aria-hidden", "true");
    const quad = JSON.parse(el.dataset.quad), size = JSON.parse(el.dataset.size);
    const fit = () => { const w = el.clientWidth, h = el.clientHeight; if (w) cv.style.transform = lay(quad.map(([x, y]) => [x * w / size[0], y * h / size[1]]), w, h); };
    el.append(cv); fit(); new ResizeObserver(fit).observe(el);
    const x = el.shelter = { cv, c: cv.getContext("2d"), off, oc: off.getContext("2d"), tex, ground, red, eyes, colon: el.querySelector(".si-colon"), eye: +el.dataset.eye, first: i, wait: i * .8, time: 0 };
    el.addEventListener("click", () => { x.held = !x.held; }); io.observe(el);
  }
  const near = new IntersectionObserver((es, o) => es.forEach(e => { if (!e.isIntersecting) return; o.unobserve(e.target); start(e.target, all.indexOf(e.target)).catch(() => {}); }), { rootMargin: "500px" });
  all.forEach(el => near.observe(el));
})();
