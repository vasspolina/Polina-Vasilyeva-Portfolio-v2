/* Van Meekren brand book: the wordmark changes ground, colours copy, each typeface can be retyped, resized and read glyph by glyph. */
(() => {
  const book = document.querySelector(".vg-book");
  if (!book) return;
  const $$ = (s, r = book) => [...r.querySelectorAll(s)];

  const stage = book.querySelector(".vg-stage"), grounds = $$(".vg-pick button");
  grounds.forEach(b => b.addEventListener("click", () => { stage.dataset.g = b.dataset.g; grounds.forEach(x => x.setAttribute("aria-pressed", x === b)); }));

  const say = book.querySelector(".vg-say"), first = say.textContent; let t;
  $$(".vg-c").forEach(b => b.addEventListener("click", async () => {
    let ok = true; try { await navigator.clipboard.writeText(b.dataset.hex); } catch (e) { ok = false; }
    say.textContent = ok ? b.dataset.hex + " copied" : b.dataset.hex;
    clearTimeout(t); t = setTimeout(() => { say.textContent = first; }, 2200);
  }));

  $$(".vg-face").forEach(f => {
    const line = f.querySelector(".vg-try"), big = f.querySelector(".vg-big");
    if (line.contentEditable !== "plaintext-only") line.contentEditable = "true";   // older Firefox
    line.addEventListener("keydown", e => { if (e.key === "Enter") e.preventDefault(); });
    f.querySelector("input").addEventListener("input", e => line.style.setProperty("--k", e.target.value / 100));
    $$(".vg-gl button", f).forEach(b => ["pointerenter", "focus", "click"].forEach(ev => b.addEventListener(ev, () => { big.textContent = b.textContent; })));
  });
})();
