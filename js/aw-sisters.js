/* SISTERS title and story frames: the type builds, photographs cut through it, and it settles back to white on red.
   Runs only on screen; a click on the title pauses it. Cuts stay near two a second. */
// the film loads from Vimeo only once it is asked for
document.querySelectorAll("[data-film]").forEach(a => a.addEventListener("click", e => {
  if (e.metaKey || e.ctrlKey || e.shiftKey) return;
  e.preventDefault();
  const box = document.createElement("div"), f = document.createElement("iframe");
  box.className = "si-film"; f.title = "SISTERS, the film"; f.allow = "autoplay; fullscreen; picture-in-picture";
  f.src = `https://player.vimeo.com/video/${a.dataset.film}?autoplay=1&dnt=1`;
  box.append(f); a.replaceWith(box); f.focus();
}));
(() => {
  const card = document.querySelector(".si-title"), row = document.querySelector(".si-row");
  if (!card || matchMedia("(prefers-reduced-motion: reduce)").matches) { if (card) card.disabled = true; return; }

  // runs an endless list of [step, milliseconds] while its element is on screen
  function reel(el, steps, rest) {
    let k = 0, t = 0, seen = false, held = false;
    const go = () => { const [f, ms] = steps[k]; f(); k = (k + 1) % steps.length; t = setTimeout(go, ms); };
    const stop = () => { clearTimeout(t); t = 0; k = 0; rest(); };
    const sync = () => { const on = seen && !held; if (on && !t) go(); else if (!on && t) stop(); };
    new IntersectionObserver(es => { seen = es[es.length - 1].isIntersecting; sync(); }, { threshold: .35 }).observe(el);
    document.addEventListener("visibilitychange", () => { if (document.hidden) { if (t) stop(); } else sync(); });
    return () => { held = !held; sync(); };
  }

  const load = new IntersectionObserver((es, o) => { if (es.some(e => e.isIntersecting)) { o.disconnect(); card.querySelectorAll("image").forEach(i => i.setAttribute("href", i.dataset.href)); } }, { rootMargin: "600px" });
  load.observe(card);

  const cut = (name, red) => () => { card.dataset.cut = name; card.classList.toggle("is-red", !!red); };
  const plain = () => { delete card.dataset.cut; card.classList.remove("is-red", "is-down", "is-up"); };
  const flip = reel(card, [
    [() => { plain(); card.classList.add("is-down"); card.getBoundingClientRect(); }, 60],
    [() => card.classList.remove("is-down"), 1900],
    [cut("in-warrior"), 480], [cut("full-bikes"), 560],
    [cut("in-mentor"), 480], [cut("full-table", true), 560],
    [cut("in-princess"), 480], [cut("full-squad"), 560],
    [cut("full-warrior", true), 480], [cut("full-mentor"), 480], [cut("full-princess", true), 480],
    [plain, 2600],
    [() => card.classList.add("is-up"), 750]
  ], plain);
  card.addEventListener("click", flip);

  if (!row) return;
  const fr = [...row.children], close = n => () => fr.forEach((f, i) => f.classList.toggle("is-close", i === n));
  const whole = () => fr.forEach(f => f.classList.remove("is-close", "is-off"));
  reel(row, [
    [() => { whole(); fr.forEach(f => f.classList.add("is-off")); row.getBoundingClientRect(); }, 250],
    ...fr.map(f => [() => f.classList.remove("is-off"), 520]),
    [() => {}, 900],
    [close(0), 520], [close(1), 520], [close(2), 520],
    [whole, 3600]
  ], whole);
})();
