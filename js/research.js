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
    const box = film.closest(".rs-film"), pen = box.querySelector(".rs-write"), wall = box.querySelector("canvas"), ink = wall.getContext("2d");
    const data = JSON.parse(document.getElementById("rg-data").textContent);
    let seen = false, held = false, M = [], L = [], raf = 0;
    /* the letter writes itself over the length of the piece: no brush, only the ink; Ouliana's half is the same frame of the same film */
    const letter = i => {
      const g = data[i];
      pen.innerHTML = `<g transform="translate(${g.x} 0)">${g.s.map((s, k) => `<mask id="rw-m${k}" maskUnits="userSpaceOnUse" x="-100" y="-1100" width="1300" height="1300"><path d="${s.d}" pathLength="1" stroke="#fff" stroke-width="${s.w}" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="1 1"/></mask><path mask="url(#rw-m${k})" d="${s.o}"/>`).join("")}</g>`;
      pen.setAttribute("aria-label", g.n + ", writing itself");
      M = [...pen.querySelectorAll("mask path")]; L = M.map(p => 90 + p.getTotalLength());
    };
    const frame = () => {
      let u = still && film.paused ? 1e9 : Math.min(1, Math.max(0, film.currentTime - .4) / Math.max(1, (film.duration || 15) * .88 - .4)) * L.reduce((a, b) => a + b, 0);
      L.forEach((len, k) => { const p = Math.max(0, Math.min(1, u / len)); u -= len; M[k].style.strokeDashoffset = 1 - p; M[k].style.visibility = p ? "" : "hidden"; });
      if (film.readyState > 1) { const w = film.videoWidth, h = film.videoHeight, s = w * 984 / 1988; ink.drawImage(film, w - s, 0, s, h, 0, 0, 984, 736); }
    };
    const roll = () => { frame(); raf = film.paused ? 0 : requestAnimationFrame(roll); };
    film.addEventListener("play", () => { if (!raf) raf = requestAnimationFrame(roll); });
    ["loadeddata", "seeked", "pause"].forEach(e => film.addEventListener(e, frame));
    wall.style.backgroundImage = `url(${film.poster})`;
    const show = (i, run = true) => {
      letter(i);
      ls.forEach((l, k) => { l.classList.toggle("is-written", k <= i); l.toggleAttribute("aria-current", k === i); });
      film.poster = src(i) + ".webp"; film.src = src(i) + ".mp4"; film.now = i; frame(); if (run) play(film);
    };
    film.addEventListener("ended", () => show((film.now + 1) % n));
    box.addEventListener("click", () => { held = !film.paused; film.paused ? play(film) : film.pause(); });
    ls.forEach((l, i) => {
      l.addEventListener("click", () => { held = false; show(i); });
      l.addEventListener("keydown", e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); held = false; show(i); } });
    });
    new IntersectionObserver(([e]) => {
      if (!e.isIntersecting) return film.pause();
      if (!seen) { seen = true; show(0, !still); } else if (!still && !held) play(film);
    }, { threshold: .3 }).observe(film);
  }

  /* the guide: the picked letter writes itself, one stroke after another, then the next letter does */
  const guide = document.querySelector(".rs-guide");
  if (guide) {
    const data = JSON.parse(document.getElementById("rg-data").textContent), bs = [...guide.querySelectorAll("button")];
    const fig = guide.querySelector(".rg-fig g"), svg = guide.querySelector(".rg-let"), let_ = svg.querySelector("g"), parts = guide.querySelector(".rg-parts");
    let now = -1, held = still, on = false, raf = 0, t = 0, last = 0, L = [], M = [], R = [], li = [];
    const draw = () => {
      let u = t;
      L.forEach((len, k) => { const p = Math.max(0, Math.min(1, u / len)); u -= len; M[k].style.strokeDashoffset = R[k].style.strokeDashoffset = 1 - p; M[k].style.visibility = R[k].style.visibility = p ? "" : "hidden"; li[k].classList.toggle("on", p > 0); });
      return u;                                                                              // what is left over after the last stroke
    };
    const pick = i => {
      const g = data[i]; now = i; t = still ? 1e9 : 0;
      bs.forEach((b, k) => b.setAttribute("aria-pressed", k === i));
      fig.innerHTML = `<use href="#fg${i}" transform="translate(${525 - g.f * 2.32} -923.400) scale(2.32)"/>`;
      let_.innerHTML = `<g transform="translate(${g.x} 0)">${g.s.map((s, k) => `<mask id="rg-m${k}" maskUnits="userSpaceOnUse" x="-100" y="-1100" width="1300" height="1300"><path d="${s.d}" pathLength="1" fill="none" stroke="#fff" stroke-width="${s.w}" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="1 1"/></mask><path class="rg-ink" mask="url(#rg-m${k})" d="${s.o}"/>`).join("")}`
        + `${g.s.map(s => `<path class="rg-line" d="${s.d}" pathLength="1" stroke-dasharray="1 1"/>`).join("")}</g>`;
      svg.setAttribute("aria-label", g.n + ", written stroke by stroke");
      M = [...let_.querySelectorAll("mask path")]; R = [...let_.querySelectorAll(".rg-line")]; L = M.map(p => 260 + p.getTotalLength() * .62);
      parts.innerHTML = g.s.map((s, k) => `<li><span>${k + 1}</span>${s.p}</li>`).join(""); li = [...parts.children]; draw();
    };
    const tick = s => { raf = 0; t += Math.min(50, s - last); last = s; if (draw() > 1100) { if (held) return; pick((now + 1) % data.length); } go(); };
    const go = () => { if (on && !still && !raf) raf = requestAnimationFrame(tick); };
    bs.forEach((b, i) => b.addEventListener("click", () => { held = true; pick(i); last = performance.now(); go(); }));
    pick(0);
    new IntersectionObserver(([e]) => { on = e.isIntersecting; last = performance.now(); if (on) go(); else { cancelAnimationFrame(raf); raf = 0; } }, { threshold: .3 }).observe(guide.querySelector(".rg-stage"));
  }

  /* the font has the letters of Open Studios 2016 and no others */
  document.querySelector(".rs-type .ts-s")?.addEventListener("beforeinput", e => { if (e.data && /[^openstudi2016 ]/i.test(e.data)) e.preventDefault(); });
})();
