/* Home, normal scroll. The wordmark opens in the lockup of the third sketch round, then switches once to the final one. */
(() => {
  const root = document.documentElement, front = document.querySelector(".front"), word = front.querySelector(".front-w");
  const head = () => document.querySelector(".mobile-bar").getBoundingClientRect().bottom || document.querySelector(".site-header").offsetHeight;
  const mark = () => root.classList.toggle("is-front", front.getBoundingClientRect().bottom > head());
  addEventListener("scroll", mark, { passive: true }); addEventListener("resize", mark); mark();

  const inside = document.referrer.startsWith(new URL(".", location.href).href);   // coming back from another page of the site
  if (inside || location.hash || scrollY > 5 || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  word.dataset.as = "sketch";
  document.fonts.ready.then(() => {
    const see = new IntersectionObserver(([e]) => { if (e.isIntersecting) { see.disconnect(); setTimeout(() => { delete word.dataset.as; }, 1100); } }, { threshold: .6 });
    see.observe(word);
  });
})();
