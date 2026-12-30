/* Indoor Plant Care brand guidelines: the logo grows from a drop, colours copy, the type plays, the shirt reprints. */
(() => {
  const book = document.querySelector(".ig-book");
  if (!book) return;
  const $$ = s => [...book.querySelectorAll(s)], still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const press = (all, on) => all.forEach(b => b.setAttribute("aria-pressed", b === on));

  /* the drops lean away from the pointer, each about its own tip */
  const lean = (area, most = 16) => {
    const all = [...area.querySelectorAll(".ig-lean")];
    area.addEventListener("pointermove", e => {
      if (e.pointerType === "touch") return;
      const at = all.map(g => g.getBoundingClientRect());
      all.forEach((g, i) => {
        const b = at[i], dx = b.left + b.width / 2 - e.clientX, dy = b.top + b.height / 2 - e.clientY, reach = Math.max(120, b.width * 2);
        g.style.setProperty("--lean", (Math.sign(dx || 1) * most * Math.max(0, 1 - Math.hypot(dx, dy) / reach)).toFixed(1) + "deg");
      });
    });
    area.addEventListener("pointerleave", () => all.forEach(g => g.style.setProperty("--lean", "0deg")));
  };

  /* logo: drop, mark, then the name word by word. Plays once when reached; the buttons, or the mark itself, switch it */
  const stage = book.querySelector(".ig-stage"), steps = $$(".ig-steps button"), order = steps.map(b => b.dataset.s);
  let timers = [];
  const stop = () => { timers.forEach(clearTimeout); timers = []; };
  const set = s => { stage.dataset.s = s; press(steps, steps[order.indexOf(s)]); };
  const seed = () => { stage.classList.remove("is-up"); stage.classList.add("is-seed", "is-bare"); set("drop"); };
  const grow = () => { stage.getBoundingClientRect(); stage.classList.add("is-up"); stage.classList.remove("is-seed"); };
  const name = () => stage.classList.remove("is-bare");
  steps.forEach(b => b.addEventListener("click", () => { stop(); grow(); name(); set(b.dataset.s); }));
  stage.addEventListener("click", () => { stop(); grow(); name(); set(order[(order.indexOf(stage.dataset.s) + 1) % 2]); });
  if (!still && "IntersectionObserver" in window) {
    seed();
    const io = new IntersectionObserver(es => {
      if (!es[0].isIntersecting) return;
      io.disconnect(); timers = [setTimeout(grow, 200), setTimeout(() => set("mark"), 1500), setTimeout(name, 2800)];
    }, { threshold: .4 });
    io.observe(stage);
    lean(stage);
  }

  /* plants: the leaves open once when reached */
  const row = book.querySelector(".ig-row");
  if (!still && "IntersectionObserver" in window) {
    row.classList.add("is-seed");
    const io = new IntersectionObserver(es => {
      if (!es.some(e => e.isIntersecting)) return;
      io.disconnect(); row.classList.add("is-up"); row.classList.remove("is-seed");
    }, { threshold: .15 });
    io.observe(row); lean(row, 7);
  }

  const say = book.querySelector(".ig-say"), first = say.textContent; let t;
  $$(".ig-c").forEach(b => b.addEventListener("click", async () => {
    let ok = true; try { await navigator.clipboard.writeText(b.dataset.hex); } catch (e) { ok = false; }
    say.textContent = ok ? b.dataset.hex + " copied" : b.dataset.hex;
    clearTimeout(t); t = setTimeout(() => { say.textContent = first; }, 2200);
  }));

  /* type: Aa, the pair apart, the name, the line. Runs only while on screen; a click holds it */
  const film = book.querySelector(".ig-film"), cuts = [["aa", 1500], ["apart", 1500], ["name", 2400], ["line", 2800]];
  if (!still && "IntersectionObserver" in window) {
    let at = 0, seen = false, held = false, tick;
    const play = () => { clearTimeout(tick); if (seen && !held) { film.dataset.f = cuts[at][0]; tick = setTimeout(() => { at = (at + 1) % cuts.length; play(); }, cuts[at][1]); } };
    new IntersectionObserver(es => { const on = es[0].isIntersecting; if (on && !seen) at = 0; seen = on; play(); }, { threshold: .3 }).observe(film);
    film.addEventListener("click", () => { held = !held; film.classList.toggle("is-held", held); play(); });
  }

  const shirt = book.querySelector(".ig-shirt"), inks = $$(".ig-inks button");
  inks.forEach(b => b.addEventListener("click", () => { shirt.style.setProperty("--ink", b.dataset.hex); press(inks, b); }));
})();
