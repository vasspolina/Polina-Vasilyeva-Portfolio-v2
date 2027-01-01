/* Verizon Ultra: the four marks light up once, when the lockup is reached. */
(() => {
  const root = document.querySelector(".vu"), lock = root && root.querySelector(".vu-lock");
  if (!lock || !("IntersectionObserver" in window) || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  root.classList.add("vu-live");
  const io = new IntersectionObserver(es => { if (es.some(e => e.isIntersecting)) { lock.classList.add("on"); io.disconnect(); } }, { rootMargin: "100000px 0px -20% 0px" });
  io.observe(lock);
  // the screens in the store photographs play only while they are in view
  const vx = new IntersectionObserver(es => es.forEach(e => e.target.classList.toggle("on", e.isIntersecting)), { threshold: .25 });
  root.querySelectorAll(".vx").forEach(s => vx.observe(s));
})();
