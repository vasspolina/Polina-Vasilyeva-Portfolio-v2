/* Verizon, the charcoal cards: lines draw, bars stand up and the figures count, once, when they are reached. */
(() => {
  const d = document.querySelector(".vp-dash"); if (!d || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  const N = [...d.querySelectorAll("[data-n]")].map(e => [e, e.textContent]); d.classList.add("is-wait");
  new IntersectionObserver(([e], o) => {
    if (!e.isIntersecting) return; o.disconnect(); d.classList.remove("is-wait"); const t0 = performance.now();
    const step = now => { const t = Math.min(1, (now - t0) / 1400), v = 1 - (1 - t) ** 3; N.forEach(([e, s]) => { e.textContent = String(Math.round(s * v)).padStart(s[0] === "0" ? 2 : 1, "0"); }); if (t < 1) requestAnimationFrame(step); };
    requestAnimationFrame(step);
  }, { threshold: .1 }).observe(d);
})();
