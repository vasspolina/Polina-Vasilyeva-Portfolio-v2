/* Home: statements slide in from the right over one another as the visitor scrolls; the wordmark settles once on arrival. */
(() => {
  const root = document.documentElement, main = document.querySelector("main"), panels = [...main.children];
  const still = matchMedia("(prefers-reduced-motion: reduce)");
  const word = document.querySelector(".front-w"), last = panels.length - 1;
  const STEP = .75, MOVE = .82;   // scroll per panel (in screens), share of it spent moving
  const stage = document.createElement("div"); stage.className = "stage";
  let on = false, vh = 0, STRIP = .1;   // STRIP: how much of the next panel shows, always inside the text margin

  function draw() {
    if (!on) return;
    const step = vh * STEP, at = scrollY / step;
    const moved = k => Math.min(1, Math.max(0, (at - k + 1) / MOVE));     // 0: waiting, 1: panel k covers the stage
    panels.forEach((p, k) => {
      if (!k) return;
      const wait = k === 1 ? 1 - STRIP : 1 - STRIP * moved(k - 1);
      p.style.transform = `translate3d(${(wait * (1 - moved(k)) * 100).toFixed(3)}%,0,0)`;
    });
    root.classList.toggle("is-front", moved(1) < 1);
    root.classList.toggle("is-end", scrollY > last * step + 1);
  }

  function set(want) {
    if (want === on) return;
    on = want; root.classList.toggle("slides", on);
    if (on) { stage.append(...panels); main.append(stage); }
    else { main.append(...panels); stage.remove(); root.classList.remove("is-front", "is-end"); panels.forEach(p => p.style.transform = ""); }
  }

  function fit() {
    set(!still.matches);
    if (!on) return;
    vh = stage.clientHeight; STRIP = innerWidth > 760 ? .1 : 10 / innerWidth;
    main.style.setProperty("--n", last); main.style.setProperty("--step", vh * STEP + "px");
    const head = document.querySelector(".mobile-bar").getBoundingClientRect().bottom || document.querySelector(".site-header").offsetHeight;
    const tall = Math.max(...panels.map(p => [...p.children].reduce((h, c) => h + c.offsetHeight, 0)));
    if (tall + 2 * head > vh) return set(false);
    draw();
  }

  const go = k => scrollTo({ top: k * vh * STEP, behavior: "smooth" });
  document.querySelector(".front-go").addEventListener("click", e => { if (on) { e.preventDefault(); go(1); } });
  main.addEventListener("focusin", e => {   // tabbing to a link brings its panel in
    if (!on || !e.target.matches(":focus-visible")) return;
    stage.scrollLeft = 0; const k = panels.indexOf(e.target.closest(".section")); if (k >= 0) go(k);
  });
  addEventListener("scroll", draw, { passive: true }); addEventListener("resize", fit); still.addEventListener("change", fit);

  /* The wordmark starts in the lockup of the third sketch round. Its serif word leaves sideways under the next panel,
     STEEG steps along and up beside TER, and the serif word returns from the right on its own line. */
  async function settle() {
    const [b, t, st, adv] = word.children, ease = "cubic-bezier(.7,0,.15,1)", box = () => [b, t, st, adv].map(s => s.getBoundingClientRect());
    const from = box();
    await adv.animate([{ transform: "none" }, { transform: `translateX(${innerWidth - from[3].left}px)` }], { duration: 520, easing: "cubic-bezier(.6,0,.9,.6)", fill: "forwards" }).finished;
    adv.getAnimations().forEach(x => x.cancel()); delete word.dataset.as;
    const to = box(), dx = i => from[i].left - to[i].left, dy = i => from[i].top - to[i].top;
    const run = (el, frames, o) => el.animate(frames, { fill: "backwards", easing: ease, ...o });
    run(b, [{ transform: `translate(${dx(0)}px,${dy(0)}px)` }, { transform: "none" }], { duration: 700 });
    run(t, [{ transform: `translate(${dx(1)}px,${dy(1)}px)` }, { transform: "none" }], { duration: 700 });
    run(st, [{ transform: `translate(${dx(2)}px,${dy(2)}px)`, easing: ease }, { transform: `translate(0,${dy(2)}px)`, offset: .55, easing: ease }, { transform: "none" }], { duration: 900, easing: "linear" });
    run(adv, [{ transform: `translateX(${innerWidth - to[3].left}px)` }, { transform: "none" }], { duration: 850, delay: 700, easing: "cubic-bezier(.2,.7,.1,1)" });
  }
  const inside = document.referrer.startsWith(new URL(".", location.href).href);
  const play = !still.matches && !inside && !location.hash && scrollY < 5;
  if (play) word.dataset.as = "sketch";
  fit();
  document.fonts.ready.then(() => {
    fit();
    if (!play) return;
    const see = new IntersectionObserver(([e]) => { if (e.isIntersecting) { see.disconnect(); setTimeout(settle, 900); } }, { threshold: .6 });
    see.observe(word);
  });
})();
