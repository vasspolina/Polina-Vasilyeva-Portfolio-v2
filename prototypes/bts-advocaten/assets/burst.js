/* Front page: hairlines radiate from the wordmark. They rush out once, come to rest, and move again only when you do:
   the pointer pulls the centre and lengthens the lines it is near, the scroll drives them outward. */
window.BTSBurst = (stage, word) => {
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const cv = document.createElement("canvas"), c = cv.getContext("2d"); cv.className = "burst"; cv.setAttribute("aria-hidden", "true"); stage.prepend(cv);
  let seed = 7; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647;
  const N = 132, rays = Array.from({ length: N }, (_, i) => ({ a: (i + rnd() * .8) / N * Math.PI * 2, p: rnd(), l: .05 + rnd() * .13, s: .6 + rnd() * .8 }));
  let W, H, rx, ry, cx, cy, R, raf = 0, last = 0, speed = 0, grow = 0, on = false, seen = true;
  const lean = { x: 0, y: 0, tx: 0, ty: 0 }; let aim = null, pull = 0;
  const fit = () => {
    const s = stage.getBoundingClientRect(), w = word.getBoundingClientRect(), d = Math.min(2, devicePixelRatio || 1);
    W = s.width; H = s.height; cv.width = W * d; cv.height = H * d; c.setTransform(d, 0, 0, d, 0, 0);
    cx = w.left - s.left + w.width / 2; cy = w.top - s.top + w.height / 2;
    rx = w.width / 2 * 1.32; ry = w.height / 2 * 1.75; R = Math.hypot(W, H) / 2 * 1.1; draw();
  };
  const draw = () => {
    c.clearRect(0, 0, W, H); if (!grow) return;
    c.strokeStyle = "#ec180e"; c.lineWidth = 1;
    rays.forEach(r => {
      const co = Math.cos(r.a), si = Math.sin(r.a), e = 1 / Math.hypot(co / rx, si / ry);
      let near = 0; if (aim !== null) { const d = Math.atan2(Math.sin(r.a - aim), Math.cos(r.a - aim)); near = Math.exp(-((d / .3) ** 2)) * pull; }
      const far = q => e + (R - e) * q ** 1.5, a = far(r.p), b = far(Math.min(1.3, r.p + r.l * (.5 + r.p) * (1 + near * 2.2) * (1 + speed * 1.5)));
      c.globalAlpha = grow * Math.min(1, r.p / .12) * Math.min(1, (1 - r.p) / .06) * Math.min(1, .5 + r.p * .5 + near * .5);
      const k = 1 - r.p * .7;   // the centre moves more than the edge: depth
      const ox = cx + lean.x * k, oy = cy + lean.y * k;
      c.beginPath(); c.moveTo(ox + co * a, oy + si * a); c.lineTo(ox + co * b, oy + si * b); c.stroke();
    });
    c.globalAlpha = 1;
  };
  const tick = now => {
    const dt = Math.min(.05, (now - last) / 1000); last = now;
    grow = Math.min(1, grow + dt * 1.6); speed *= Math.exp(-dt * 1.7);
    const f = 1 - Math.exp(-dt * 5); lean.x += (lean.tx - lean.x) * f; lean.y += (lean.ty - lean.y) * f;
    const want = aim === null || !lean.over ? 0 : 1; pull += (want - pull) * f;
    rays.forEach(r => { r.p += speed * r.s * dt * .55; if (r.p > 1) r.p -= 1; });
    draw();
    const busy = grow < 1 || speed > .01 || Math.abs(lean.tx - lean.x) + Math.abs(lean.ty - lean.y) > .2 || Math.abs(want - pull) > .01;
    raf = busy && seen ? requestAnimationFrame(tick) : 0;
  };
  const wake = () => { if (on && !still && !raf && seen) { last = performance.now(); raf = requestAnimationFrame(tick); } };
  stage.addEventListener("pointermove", e => {
    if (e.pointerType !== "mouse") return;
    const s = stage.getBoundingClientRect(), x = e.clientX - s.left - cx, y = e.clientY - s.top - cy;
    aim = Math.atan2(y, x); lean.over = true; lean.tx = x * .05; lean.ty = y * .05; speed = Math.min(.5, speed + Math.hypot(e.movementX, e.movementY) * .0016); wake();
  });
  stage.addEventListener("pointerleave", () => { lean.over = false; lean.tx = lean.ty = 0; wake(); });
  let y0 = scrollY;
  addEventListener("scroll", () => { speed = Math.min(1, speed + Math.abs(scrollY - y0) * .0025); y0 = scrollY; wake(); }, { passive: true });
  new IntersectionObserver(([e]) => { seen = e.isIntersecting; wake(); }).observe(stage);
  new ResizeObserver(fit).observe(stage); fit();
  return { start(now) { if (on) return; on = true; if (now || still) { grow = 1; draw(); } else { speed = 1.5; wake(); } } };
};
