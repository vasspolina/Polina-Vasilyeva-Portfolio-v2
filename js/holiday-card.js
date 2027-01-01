/* Pratt President Holiday Card: the mirrored spheres come down on a spring into their printed places, then float there. */
(() => {
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  document.querySelectorAll(".hc").forEach(card => {
    const balls = [...card.querySelectorAll(".hc-ball")]; let raf = 0, t = -1, prev = 0, wide = card.clientWidth;
    const n = balls.length, set = () => balls.forEach((b, i) => {
      const a = Math.max(0, t - i * .13), drop = -1700 * Math.exp(-2.6 * a) * Math.cos(4.6 * a), on = Math.min(1, Math.max(0, (a - 1) / 2.5));   // thousandths of the card's width
      const x = on * 24 * Math.sin(a * (.62 + .07 * (i % 4)) + i * 2.1), y = drop + on * 17 * Math.sin(a * (.85 + .09 * (i % 3)) + i * 1.3);
      b.style.transform = `translate3d(${(x * wide / 1000).toFixed(2)}px,${(y * wide / 1000).toFixed(2)}px,0)`;
    });
    t = 0; set();
    const tick = now => { t += Math.min(.05, (now - prev) / 1000); prev = now; set(); raf = requestAnimationFrame(tick); };
    new ResizeObserver(() => { wide = card.clientWidth; set(); }).observe(card);
    new IntersectionObserver(e => {
      const see = e[e.length - 1].isIntersecting; cancelAnimationFrame(raf); raf = 0;
      if (see) { prev = performance.now(); raf = requestAnimationFrame(tick); }
    }, { threshold: .25 }).observe(card);
  });
})();
