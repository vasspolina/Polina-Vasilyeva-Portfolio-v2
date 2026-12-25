/* Florida Blue screens: booking switch, the dinner row, and the two microphones. */
(() => {
  const $$ = s => [...document.querySelectorAll(".fb " + s)];
  $$(".fb-book").forEach(b => {
    const bs = [...b.querySelectorAll(".fb-sw button")];
    bs.forEach((x, i) => x.addEventListener("click", () => { b.dataset.on = i; bs.forEach(y => y.setAttribute("aria-pressed", y === x)); }));
  });
  $$(".fb-meal button").forEach(b => b.addEventListener("click", () => {
    b.setAttribute("aria-expanded", b.getAttribute("aria-expanded") !== "true");
  }));
  $$("button.fb-mic, .fb-talk").forEach(b => {
    const t = b.closest(".fb-scr"); let id;
    b.addEventListener("click", () => {
      t.classList.remove("is-live"); void t.offsetWidth; t.classList.add("is-live");
      clearTimeout(id); id = setTimeout(() => t.classList.remove("is-live"), 3200);
    });
  });
})();
