/* BTS Advocaten brand book: the wordmark folds to B T S and opens (mark.js), it changes ground, colours copy, type tiles can be retyped or change typeface, and every glyph shows in both faces. */
(() => {
  const book = document.querySelector(".bg-book");
  if (!book) return;
  const $$ = (s, r = book) => [...r.querySelectorAll(s)];

  const stage = book.querySelector(".bg-stage"), grounds = $$(".bg-pick button");
  grounds.forEach(b => b.addEventListener("click", () => { stage.dataset.g = b.dataset.g; grounds.forEach(x => x.setAttribute("aria-pressed", x === b)); }));

  const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (!still && window.BTSMark) document.fonts.ready.then(() => {
    const m = BTSMark(stage.querySelector(".bg-word"), stage, "loop"), btn = book.querySelector(".bg-play"); let on = true, seen = false;
    const run = () => { on && seen ? m.play() : m.pause(); };
    btn.hidden = false;
    btn.addEventListener("click", () => { on = !on; btn.textContent = on ? "Pause" : "Play"; run(); });
    new IntersectionObserver(([e]) => { seen = e.isIntersecting; run(); }, { threshold: .3 }).observe(stage);
  });

  const say = book.querySelector(".bg-say"), first = say.textContent; let t;
  $$(".bg-c").forEach(b => b.addEventListener("click", async () => {
    let ok = true; try { await navigator.clipboard.writeText(b.dataset.hex); } catch (e) { ok = false; }
    say.textContent = ok ? b.dataset.hex + " copied" : b.dataset.hex;
    clearTimeout(t); t = setTimeout(() => { say.textContent = first; }, 2200);
  }));

  // type tiles: the line always fills its tile; the name swaps the typeface
  const NAMES = { sans: "PP Mori Regular", serif: "PP Eiko Regular" };
  $$(".bg-tile").forEach(t => {
    const line = t.querySelector(".bg-try"), name = t.querySelector(".bg-name");
    const fit = () => { const px = parseFloat(getComputedStyle(line).fontSize); t.style.setProperty("--w", Math.max(1.6, line.offsetWidth / px)); };
    if (line.contentEditable !== "plaintext-only") line.contentEditable = "true";   // older Firefox
    line.addEventListener("keydown", e => { if (e.key === "Enter") e.preventDefault(); });
    line.addEventListener("input", fit);
    name.addEventListener("click", () => {
      const to = t.classList.contains("is-sans") ? "serif" : "sans";
      t.classList.toggle("is-sans", to === "sans"); t.classList.toggle("is-serif", to === "serif"); name.textContent = NAMES[to]; fit();
    });
  });

  const bigs = $$(".bg-big"), keys = $$(".bg-gl button");
  const show = b => { bigs.forEach(x => { x.textContent = b.textContent; }); keys.forEach(k => k.setAttribute("aria-pressed", k === b)); };
  keys.forEach(b => ["pointerenter", "focus", "click"].forEach(ev => b.addEventListener(ev, () => show(b))));
})();
