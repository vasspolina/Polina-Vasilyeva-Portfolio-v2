/* Spiritual Labour: the large letter follows the grid. Until someone picks one it walks the alphabet, only while on screen. */
(() => {
  const set = document.querySelector(".sl-set"); if (!set) return;
  const one = set.querySelector(".sl-one span"), cells = [...set.querySelectorAll(".sl-all button")];
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  let at = 0, timer = 0, touched = false;
  const pick = i => {
    cells[at].classList.remove("is-on"); at = i; cells[i].classList.add("is-on");
    one.textContent = cells[i].textContent; one.style.cssText = cells[i].style.cssText; one.classList.remove("is-new"); void one.offsetWidth; one.classList.add("is-new");
  };
  const mine = i => { touched = true; clearInterval(timer); if (i !== at) pick(i); };
  cells.forEach((c, i) => ["mouseenter", "focus", "click"].forEach(e => c.addEventListener(e, () => mine(i))));
  cells[0].classList.add("is-on");
  if (!still) new IntersectionObserver(([e]) => {
    clearInterval(timer);
    if (e.isIntersecting && !touched) timer = setInterval(() => pick((at + 1) % 26), 1100);
  }, { threshold: .3 }).observe(set);
  /* typed or pasted, a line stays plain text, and wraps once it is longer than the page */
  document.querySelectorAll(".sl-line span").forEach(s => {
    s.addEventListener("keydown", e => { if (e.key === "Enter") { e.preventDefault(); s.blur(); } });
    s.addEventListener("input", () => s.classList.add("is-typed"));
    s.addEventListener("paste", e => { e.preventDefault(); document.execCommand("insertText", false, e.clipboardData.getData("text/plain").replace(/\s+/g, " ")); });
  });
})();
