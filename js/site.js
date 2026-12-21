(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* Work mega menu: opens on hover of "Work" and stays while the pointer is in it */
  const nav = $(".nav");
  if (nav) {
    const trigger = $(".has-menu", nav), menu = $(".menu", nav), preview = $(".menu-preview img", nav);
    let t;
    const open = () => { clearTimeout(t); nav.classList.add("open"); };
    const close = () => { t = setTimeout(() => nav.classList.remove("open"), 160); };
    [trigger, menu].forEach(el => { el.addEventListener("mouseenter", open); el.addEventListener("mouseleave", close); });
    $$(".nav-pill li:not(.has-menu)", nav).forEach(li => li.addEventListener("mouseenter", () => nav.classList.remove("open")));
    trigger.addEventListener("focusin", open);
    nav.addEventListener("focusout", e => { if (!nav.contains(e.relatedTarget)) nav.classList.remove("open"); });
    document.addEventListener("keydown", e => { if (e.key === "Escape") nav.classList.remove("open"); });
    $$("[data-preview]", menu).forEach(a => a.addEventListener("mouseenter", () => {
      if (preview.getAttribute("src") === a.dataset.preview) return;
      preview.style.opacity = 0;
      const im = new Image(); im.src = a.dataset.preview;
      im.onload = () => { preview.src = a.dataset.preview; preview.style.opacity = 1; };
    }));
  }

  /* Home hero crossfade */
  const stage = $(".hero-stage");
  if (stage) {
    const slides = $$(".hero-slide", stage), dots = $$(".dot", stage);
    let i = 0, timer;
    const go = n => {
      slides[i].classList.remove("is-on"); slides[i].setAttribute("aria-hidden", "true"); dots[i].classList.remove("is-on");
      i = (n + slides.length) % slides.length;
      slides[i].classList.add("is-on"); slides[i].setAttribute("aria-hidden", "false"); dots[i].classList.add("is-on");
    };
    const play = () => { if (!reduced) timer = setInterval(() => go(i + 1), 4500); };
    dots.forEach((d, n) => d.addEventListener("click", () => { clearInterval(timer); go(n); play(); }));
    stage.addEventListener("mouseenter", () => clearInterval(timer));
    stage.addEventListener("mouseleave", play);
    play();
  }

  /* Work page filters + gallery/index switch; #brand in the URL picks a filter */
  const filters = $$(".filter");
  if (filters.length) {
    const items = $$("[data-tags]");
    const apply = key => {
      filters.forEach(f => { const on = f.dataset.filter === key; f.classList.toggle("is-on", on); f.setAttribute("aria-pressed", on); });
      items.forEach(el => el.hidden = key !== "all" && !el.dataset.tags.split(" ").includes(key));
    };
    filters.forEach(f => f.addEventListener("click", () => { apply(f.dataset.filter); history.replaceState(null, "", "#" + f.dataset.filter); }));
    const fromHash = () => { const k = location.hash.slice(1); if (filters.some(f => f.dataset.filter === k)) apply(k); };
    addEventListener("hashchange", fromHash); fromHash();
    const views = $$(".view"), grid = $(".work-grid"), list = $(".index-list");
    views.forEach(v => v.addEventListener("click", () => {
      views.forEach(x => { const on = x === v; x.classList.toggle("is-on", on); x.setAttribute("aria-pressed", on); });
      grid.hidden = v.dataset.view !== "grid"; list.hidden = v.dataset.view === "grid";
    }));
  }

  /* Project presentation: click, arrow keys, swipe, thumbnails */
  const deck = $(".deck");
  if (deck) {
    const slides = $$(".slide", deck), thumbs = $$(".thumb", deck), total = slides.length;
    const n = $(".deck-n", deck), cap = $(".deck-cap", deck), bar = $(".deck-progress span", deck), st = $(".deck-stage", deck);
    let i = 0;
    const show = (k, dir) => {
      k = (k + total) % total;
      slides[i].style.setProperty("--from", dir > 0 ? "-30px" : "30px");
      slides[i].classList.remove("is-on"); thumbs[i].classList.remove("is-on");
      i = k;
      slides[i].style.setProperty("--from", dir > 0 ? "30px" : "-30px");
      slides[i].classList.add("is-on"); thumbs[i].classList.add("is-on");
      n.textContent = String(i + 1).padStart(2, "0");
      cap.textContent = slides[i].querySelector("figcaption").textContent;
      bar.style.width = ((i + 1) / total * 100) + "%";
      thumbs[i].scrollIntoView({ block: "nearest", inline: "center", behavior: reduced ? "auto" : "smooth" });
      slides.forEach((sl, k) => { const v = sl.querySelector("video"); if (v) k === i ? v.play().catch(() => {}) : v.pause(); });
      [1, 2].forEach(d => { const im = slides[(i + d) % total]?.querySelector("img"); if (im) im.loading = "eager"; });
    };
    if (total) show(0, 1);
    $(".deck-next", deck).onclick = $(".hit-next", deck).onclick = () => show(i + 1, 1);
    $(".deck-prev", deck).onclick = $(".hit-prev", deck).onclick = () => show(i - 1, -1);
    thumbs.forEach((t, k) => t.onclick = () => show(k, k > i ? 1 : -1));
    document.addEventListener("keydown", e => {
      if (deck.classList.contains("is-all") || /INPUT|TEXTAREA/.test(document.activeElement.tagName)) return;
      if (e.key === "ArrowRight") { show(i + 1, 1); e.preventDefault(); }
      if (e.key === "ArrowLeft") { show(i - 1, -1); e.preventDefault(); }
    });
    let x0 = null;
    st.addEventListener("touchstart", e => x0 = e.touches[0].clientX, { passive: true });
    st.addEventListener("touchend", e => {
      if (x0 === null) return; const dx = e.changedTouches[0].clientX - x0; x0 = null;
      if (Math.abs(dx) > 40) show(i + (dx < 0 ? 1 : -1), dx < 0 ? 1 : -1);
    });
    const mode = $(".deck-mode", deck);
    mode.onclick = () => {
      const all = deck.classList.toggle("is-all");
      mode.setAttribute("aria-pressed", all); mode.textContent = all ? "Click through" : "View all";
      slides.forEach(s => { const v = s.querySelector("video"); if (v) all ? v.play().catch(() => {}) : v.pause(); });
      if (!all) show(i, 1);
    };
    const full = $(".deck-full", deck);
    if (!deck.requestFullscreen) full.remove();
    else full.onclick = () => document.fullscreenElement ? document.exitFullscreen() : deck.requestFullscreen();
  }

  /* Reveal cards as they enter */
  if (!reduced && "IntersectionObserver" in window) {
    const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } }), { rootMargin: "0px 0px -8% 0px" });
    $$(".card, .next-project, .about-grid").forEach(el => { el.classList.add("reveal"); io.observe(el); });
  }
})();
