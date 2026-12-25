/* BTS Advocaten brand book: the wordmark folds to B T S and opens (mark.js), it changes ground, a selection steps through the serif words, colours copy, each typeface can be retyped and read glyph by glyph. */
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

  // each paragraph once, when it comes into view; pointing at a serif word selects it again
  if (!still) $$(".bg-read > div").forEach(box => {
    const words = $$(".bg-e", box), sel = document.createElement("span"); let timer, cur;
    sel.className = "bg-sel"; sel.setAttribute("aria-hidden", "true"); sel.innerHTML = "<i></i><i></i><i></i><i></i>"; box.append(sel);
    const pick = w => {
      cur = w;
      const a = w.getBoundingClientRect(), b = box.getBoundingClientRect(), hidden = sel.style.opacity !== "1";
      if (hidden) sel.style.transition = "opacity .3s";
      sel.style.width = a.width + 12 + "px"; sel.style.height = a.height + "px"; sel.style.transform = `translate(${a.left - b.left - 6}px,${a.top - b.top}px)`;
      if (hidden) { sel.offsetWidth; sel.style.transition = ""; }
      sel.style.opacity = "1";
    };
    const step = i => { if (i < words.length) { pick(words[i]); timer = setTimeout(step, 1500, i + 1); } else sel.style.opacity = "0"; };
    const io = new IntersectionObserver(([e]) => { if (e.isIntersecting) { io.disconnect(); timer = setTimeout(step, 300, 0); } }, { threshold: .6 });
    io.observe(box);
    new ResizeObserver(() => {   // the lines break differently: stay on the word, or fold away
      if (!cur) return;
      const shown = sel.style.opacity === "1"; sel.style.transition = "none";
      if (shown) pick(cur); else { sel.style.width = "0"; sel.style.transform = ""; }
      sel.offsetWidth; sel.style.transition = "";
    }).observe(box);
    words.forEach(w => {
      w.addEventListener("pointerenter", () => { clearTimeout(timer); pick(w); });
      w.addEventListener("pointerleave", () => { timer = setTimeout(() => { sel.style.opacity = "0"; }, 500); });
    });
  });

  const say = book.querySelector(".bg-say"), first = say.textContent; let t;
  $$(".bg-c").forEach(b => b.addEventListener("click", async () => {
    let ok = true; try { await navigator.clipboard.writeText(b.dataset.hex); } catch (e) { ok = false; }
    say.textContent = ok ? b.dataset.hex + " copied" : b.dataset.hex;
    clearTimeout(t); t = setTimeout(() => { say.textContent = first; }, 2200);
  }));

  $$(".bg-face").forEach(f => {
    const line = f.querySelector(".bg-try"), big = f.querySelector(".bg-big");
    if (line.contentEditable !== "plaintext-only") line.contentEditable = "true";   // older Firefox
    line.addEventListener("keydown", e => { if (e.key === "Enter") e.preventDefault(); });
    $$(".bg-gl button", f).forEach(b => ["pointerenter", "focus", "click"].forEach(ev => b.addEventListener(ev, () => { big.textContent = b.textContent; })));
  });
})();
