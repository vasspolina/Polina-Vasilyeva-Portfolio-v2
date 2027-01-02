/* Research: clips play only while they are on screen; the row moves by hand, arrows or thumbnails; the letters run the film. */
(() => {
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const play = v => { const p = v.play(); if (p) p.catch(() => {}); };
  const clips = [...document.querySelectorAll("video[data-play]")];
  const io = new IntersectionObserver(es => es.forEach(({ target: v, isIntersecting: on }) => { if (on && !still && !v.held) play(v); else v.pause(); }), { threshold: .25 });
  clips.forEach(v => {
    io.observe(v);
    if (!v.closest("a")) v.addEventListener("click", () => { v.held = !v.paused; v.paused ? play(v) : v.pause(); });
  });

  const gal = document.querySelector(".rs-gal");
  if (gal) {
    const row = gal.querySelector(".rs-row"), figs = [...row.children], th = [...gal.querySelectorAll(".rs-thumbs button")], ar = [...gal.querySelectorAll(".rs-arrow")];
    const pad = () => parseFloat(getComputedStyle(row).paddingLeft), end = () => row.scrollWidth - row.clientWidth;
    let at = 0, goal = null, t;
    const mark = i => { at = i; th.forEach((b, k) => { b.classList.toggle("is-on", k === i); b.toggleAttribute("aria-current", k === i); }); const s = th[i].parentNode; s.scrollLeft = th[i].offsetLeft - s.offsetLeft - (s.clientWidth - th[i].offsetWidth) / 2; ar[0].disabled = i === 0; ar[1].disabled = i === figs.length - 1; };
    const near = () => { const x = row.scrollLeft; return figs.reduce((b, f, k) => Math.abs(Math.min(f.offsetLeft - row.offsetLeft - pad(), end()) - x) < Math.abs(Math.min(figs[b].offsetLeft - row.offsetLeft - pad(), end()) - x) ? k : b, 0); };
    const go = i => { i = Math.max(0, Math.min(figs.length - 1, i)); goal = i; mark(i); row.scrollTo({ left: figs[i].offsetLeft - row.offsetLeft - pad(), behavior: still ? "auto" : "smooth" }); };
    row.addEventListener("scroll", () => { if (goal === null) mark(near()); clearTimeout(t); t = setTimeout(() => { goal = null; }, 140); }, { passive: true });
    th.forEach((b, i) => b.addEventListener("click", () => go(i)));
    ar.forEach(b => b.addEventListener("click", () => go(at + +b.dataset.d)));
    row.addEventListener("keydown", e => { const d = { ArrowLeft: -1, ArrowRight: 1 }[e.key]; if (d) { e.preventDefault(); go(at + d); } });
    mark(0);
  }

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
