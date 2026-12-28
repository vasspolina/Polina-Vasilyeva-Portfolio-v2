/* Home, normal scroll. The front page opens once: B T S unfolds to the full name (mark.js). */
(() => {
  const root = document.documentElement, front = document.querySelector(".front"), word = front.querySelector(".front-w");
  const head = () => document.querySelector(".mobile-bar").getBoundingClientRect().bottom || document.querySelector(".site-header").offsetHeight;
  const mark = () => root.classList.toggle("is-front", front.getBoundingClientRect().bottom > head());
  addEventListener("scroll", mark, { passive: true }); addEventListener("resize", mark); mark();

  const inside = document.referrer.startsWith(new URL(".", location.href).href);   // coming back from another page of the site
  const still = inside || location.hash || scrollY > 5 || matchMedia("(prefers-reduced-motion: reduce)").matches;
  word.style.visibility = "hidden";
  document.fonts.ready.then(() => {
    try {
      const m = BTSMark(word, front, "open");
      const b = BTSBurst(front, word);   // the red lines behind the name
      if (still) { b.start(true); return m.seek(99); }   // already open, initials blue
      const see = new IntersectionObserver(([e]) => { if (e.isIntersecting) { see.disconnect(); m.play(); setTimeout(() => b.start(), 2700); setTimeout(() => { m.pause(); m.seek(99); }, 6000); } }, { threshold: .5 });
      see.observe(front);
    } finally { word.style.visibility = ""; }
  });
})();
