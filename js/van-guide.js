/* Van Meekren brand book: the wordmark changes ground, colours copy. The type specimen: js/specimen.js. */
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
})();
