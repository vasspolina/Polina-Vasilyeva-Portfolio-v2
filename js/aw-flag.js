/* Alexander Wang flagship guidelines: tap a photo for its color, retype and reweight the type line, copy a color. Videos run only in view. */
(() => {
  const book = document.querySelector(".fl-book");
  if (!book) return;
  const $ = s => book.querySelector(s), $$ = s => [...book.querySelectorAll(s)];

  $$(".fl-ph").forEach(b => b.addEventListener("click", () => b.setAttribute("aria-pressed", b.getAttribute("aria-pressed") !== "true")));

  const line = $(".fl-try"), weights = $$(".fl-w button");
  if (line.contentEditable !== "plaintext-only") line.contentEditable = "true";   // older Firefox
  line.addEventListener("keydown", e => { if (e.key === "Enter") e.preventDefault(); });
  weights.forEach(b => b.addEventListener("click", () => { line.style.fontWeight = b.dataset.w; weights.forEach(x => x.setAttribute("aria-pressed", x === b)); }));

  const say = $(".fl-say"), first = say.textContent; let t;
  $$(".fl-c").forEach(b => b.addEventListener("click", async () => {
    let ok = true; try { await navigator.clipboard.writeText(b.dataset.hex); } catch (e) { ok = false; }
    say.textContent = ok ? b.dataset.hex + " copied" : b.dataset.hex;
    clearTimeout(t); t = setTimeout(() => { say.textContent = first; }, 2200);
  }));

  if (!matchMedia("(prefers-reduced-motion: reduce)").matches) {
    const io = new IntersectionObserver(es => es.forEach(e => { e.isIntersecting ? e.target.play().catch(() => {}) : e.target.pause(); }), { rootMargin: "100px" });
    $$("video").forEach(v => io.observe(v));
  }
})();
