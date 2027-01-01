/* alexanderwang vault guidelines: three moments of the sale, their clocks, and the two colors to copy.
   Clocks run only while the panel is in view. When "vault opens in" reaches zero, the vault opens. */
(() => {
  const book = document.querySelector(".va-book");
  if (!book) return;
  const ev = book.querySelector(".va-event"), tabs = [...ev.querySelectorAll(".va-tabs button")];
  const start = { soon: 9, last: 72 * 3600 - 1 };
  let left = 0, seen = false;

  function paint() {
    const p = n => String(n).padStart(2, "0"), t = p(left / 3600 | 0) + p((left / 60 | 0) % 60) + p(left % 60);
    const c = ev.querySelector(`.va-s[data-s="${ev.dataset.s}"] .va-t`);
    if (c) c.querySelectorAll("b").forEach((b, i) => { if (b.textContent !== t[i]) b.textContent = t[i]; });
  }
  function set(s) {
    ev.dataset.s = s;
    ev.dataset.tone = s === "open" ? "#fff" : "#000"; ev.dataset.ink = s === "open" ? "#000" : "#fff"; dispatchEvent(new Event("tone")); // the page opens and closes with the vault
    tabs.forEach(b => b.setAttribute("aria-pressed", b.dataset.s === s));
    if (s in start) { left = start[s]; paint(); }
  }
  tabs.forEach(b => b.addEventListener("click", () => set(b.dataset.s)));
  new IntersectionObserver(es => { seen = es[es.length - 1].isIntersecting; }).observe(ev);
  setInterval(() => {
    if (!seen || !(ev.dataset.s in start)) return;
    if (left > 0) { left--; paint(); } else set("open");
  }, 1000);

  book.querySelectorAll(".va-c").forEach(b => {
    let t;
    b.addEventListener("click", async () => {
      let ok = true; try { await navigator.clipboard.writeText(b.dataset.hex); } catch (e) { ok = false; }
      if (!ok) return;
      b.textContent = b.dataset.hex + " copied";
      clearTimeout(t); t = setTimeout(() => { b.textContent = b.dataset.hex; }, 2000);
    });
  });
})();
