/* Type specimen: every block says the size it is set at; a fitted line keeps filling its row while it is retyped. */
(() => {
  const blocks = [...document.querySelectorAll(".ts-b")];
  if (!blocks.length) return;
  const size = b => { const s = b.querySelector(".ts-s"); b.querySelector(".ts-px").textContent = Math.round(parseFloat(getComputedStyle(s).fontSize)) + "px"; };
  const fit = b => {
    const s = b.querySelector(".ts-s"), r = document.createRange(); r.selectNodeContents(s);
    const w = r.getBoundingClientRect().width / parseFloat(getComputedStyle(s).fontSize);
    if (w > .2) s.style.setProperty("--w", w.toFixed(3));
  };
  blocks.forEach(b => {
    const s = b.querySelector(".ts-s");
    if (s.contentEditable !== "plaintext-only") s.contentEditable = "true";   // older Firefox
    if (!b.matches(".is-stack, .is-text")) s.addEventListener("keydown", e => { if (e.key === "Enter") e.preventDefault(); });
    s.addEventListener("input", () => { if (b.matches(".is-fit")) fit(b); size(b); });
  });
  const all = () => blocks.forEach(size);
  const fits = () => { blocks.filter(b => b.matches(".is-fit")).forEach(fit); all(); };   // the real set width, kerning included
  addEventListener("resize", all); all();
  document.fonts?.ready.then(fits);
})();
