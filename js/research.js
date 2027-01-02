/* Research: clips play only while they are on screen; the letters run the film. */
(() => {
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const play = v => { const p = v.play(); if (p) p.catch(() => {}); };
  const clips = [...document.querySelectorAll("video[data-play]")];
  const io = new IntersectionObserver(es => es.forEach(({ target: v, isIntersecting: on }) => { if (on && !still && !v.held) play(v); else v.pause(); }), { threshold: .25 });
  clips.forEach(v => {
    io.observe(v);
    if (!v.closest("a")) v.addEventListener("click", () => { v.held = !v.paused; v.paused ? play(v) : v.pause(); });
  });

  const film = document.querySelector(".rs-film video");
  if (film) {
    const ls = [...document.querySelectorAll(".rs-l")], n = +film.dataset.n, src = i => film.dataset.src + (i + 1);
    let seen = false, held = false;
    const show = (i, run = true) => {
      ls.forEach((l, k) => { l.classList.toggle("is-written", k <= i); l.toggleAttribute("aria-current", k === i); });
      film.poster = src(i) + ".webp"; film.src = src(i) + ".mp4"; film.now = i; if (run) play(film);
    };
    film.addEventListener("ended", () => show((film.now + 1) % n));
    film.addEventListener("click", () => { held = !film.paused; film.paused ? play(film) : film.pause(); });
    ls.forEach((l, i) => {
      l.addEventListener("click", () => { held = false; show(i); });
      l.addEventListener("keydown", e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); held = false; show(i); } });
    });
    new IntersectionObserver(([e]) => {
      if (!e.isIntersecting) return film.pause();
      if (!seen) { seen = true; show(0, !still); } else if (!still && !held) play(film);
    }, { threshold: .3 }).observe(film);
  }
})();
