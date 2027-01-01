/* Spiritual Labour: the large letter follows the grid. Until someone picks one it walks the alphabet, only while on screen. */
(() => {
  const set = document.querySelector(".sl-set"); if (!set) return;
  const one = set.querySelector(".sl-one span"), cells = [...set.querySelectorAll(".sl-all button")];
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  let at = 0, timer = 0, touched = false;
  /* centred by its ink, in em; anything taller or wider than the square is set a little smaller */
  const pen = document.createElement("canvas").getContext("2d");
  const centre = () => {
    pen.font = '1000px "Spiritual Labour"'; const m = pen.measureText(one.textContent), n = v => v / 1000, narrow = matchMedia("(max-width: 600px), (max-width: 900px) and (orientation: portrait)").matches;
    const l = n(-m.actualBoundingBoxLeft), r = n(m.actualBoundingBoxRight), up = n(m.actualBoundingBoxAscent), down = n(m.actualBoundingBoxDescent), wide = (narrow ? 7 / 4.5 : 8.6 / 6.5) * .724;
    one.style.setProperty("--x", (l + r) / 2); one.style.setProperty("--y", .9 + (down - up) / 2); one.style.setProperty("--k", Math.min(1, .76 / (up + down), wide / (r - l)));
  };
  const pick = i => {
    cells[at].classList.remove("is-on"); at = i; cells[i].classList.add("is-on");
    one.textContent = cells[i].textContent; centre(); one.classList.remove("is-new"); void one.offsetWidth; one.classList.add("is-new");
  };
  const mine = i => { touched = true; clearInterval(timer); if (i !== at) pick(i); };
  cells.forEach((c, i) => ["mouseenter", "focus", "click"].forEach(e => c.addEventListener(e, () => mine(i))));
  cells[0].classList.add("is-on"); centre(); addEventListener("resize", centre); document.fonts.load('20px "Spiritual Labour"').then(centre);
  if (!still) new IntersectionObserver(([e]) => {
    clearInterval(timer);
    const next = () => pick((at + 1) % 26);
    if (e.isIntersecting && !touched) { next(); timer = setInterval(next, 1100); }
  }, { threshold: .1 }).observe(set);
  /* typed or pasted, a line stays plain text, and wraps once it is longer than the page */
  document.querySelectorAll(".sl-line span").forEach(s => {
    s.addEventListener("keydown", e => { if (e.key === "Enter") { e.preventDefault(); s.blur(); } });
    s.addEventListener("input", () => s.classList.add("is-typed"));
    s.addEventListener("paste", e => { e.preventDefault(); document.execCommand("insertText", false, e.clipboardData.getData("text/plain").replace(/\s+/g, " ")); });
  });
})();
