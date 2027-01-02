(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const reduced = false;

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

  /* Front page: type sets itself letter by letter, in hard steps, the way a type foundry's specimens write themselves.
     The letters are all in place from the start (hidden), so no line moves; at the end the text is whole again. */
  const typeOn = (el, ms = 16, again) => {
    if (reduced || !el || el.typing || (el.dataset.typed && !again)) return;
    el.dataset.typed = 1; el.typing = true;
    const w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT), nodes = [], chs = [];
    while (w.nextNode()) nodes.push(w.currentNode);
    nodes.forEach(n => {
      const f = document.createDocumentFragment();
      [...n.data].forEach(c => { const sp = document.createElement("span"); sp.textContent = c; sp.style.visibility = "hidden"; f.append(sp); chs.push(sp); });
      n.replaceWith(f);
    });
    let t0 = 0, k = 0;
    const step = t => {
      t0 = t0 || t; const to = Math.min(chs.length, Math.floor((t - t0) / ms) + 1);
      for (; k < to; k++) chs[k].style.visibility = "";
      if (k < chs.length) return requestAnimationFrame(step);
      chs.forEach(sp => sp.replaceWith(sp.textContent)); el.normalize(); el.typing = false;
    };
    requestAnimationFrame(step);
  };
  const home = $(".hero");
  if (home) {
    typeOn($(".hero-h"), 14);
    if (!reduced && "IntersectionObserver" in window) {
      const tio = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { tio.unobserve(e.target); typeOn(e.target, 26); } }), { rootMargin: "0px 0px -8% 0px" });
      $$(".section-head h2, .card-title").forEach(h => tio.observe(h));
    }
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
      slides.forEach((s, k) => $(".lg", s)?.classList.toggle("play", k === i));
      typeOn($(".hero-tag", slides[i]), 30, true);   // each name writes itself as its slide comes up
    };
    typeOn($(".hero-tag", slides[0]), 30);
    $(".lg", slides[0])?.classList.add("play");
    const play = () => { if (!reduced) timer = setInterval(() => go(i + 1), 3600); };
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
      /* on phones the filters are one hand-scrolled row: bring the chosen one into it */
      const on = filters.find(f => f.dataset.filter === key), row = on && on.parentElement;
      if (row && row.scrollWidth > row.clientWidth) row.scrollTo({ left: on.getBoundingClientRect().left - row.getBoundingClientRect().left + row.scrollLeft - (row.clientWidth - on.offsetWidth) / 2 });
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

  /* Project sections: every themed carousel works on its own; arrow keys drive the one in view */
  const decks = $$(".deck");
  let activeDeck = null;
  const decksIO = "IntersectionObserver" in window ? new IntersectionObserver(es => es.forEach(e => {
    if (e.isIntersecting && e.intersectionRatio > .5) activeDeck = e.target;
  }), { threshold: [.5] }) : null;
  decks.forEach(deck => {
    const slides = $$(".slide", deck), thumbs = $$(".thumb", deck), total = slides.length;
    const n = $(".deck-n", deck), cap = $(".deck-cap", deck), bar = $(".deck-progress span", deck), st = $(".deck-stage", deck);
    const strip = $(".deck-thumbs", deck);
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
      const t = thumbs[i];
      strip.scrollTo({ left: t.offsetLeft - (strip.clientWidth - t.offsetWidth) / 2, behavior: reduced ? "auto" : "smooth" });
      slides.forEach((sl, k) => { const v = sl.querySelector("video"); if (v) k === i ? v.play().catch(() => {}) : v.pause(); });
      [1, 2].forEach(d => { const im = slides[(i + d) % total]?.querySelector("img"); if (im) im.loading = "eager"; });
    };
    deck._show = d => show(i + d, d);
    if (total) show(0, 1);
    $(".deck-next", deck).onclick = $(".hit-next", deck).onclick = () => show(i + 1, 1);
    $(".deck-prev", deck).onclick = $(".hit-prev", deck).onclick = () => show(i - 1, -1);
    thumbs.forEach((t, k) => t.onclick = () => show(k, k > i ? 1 : -1));
    deck.addEventListener("pointerenter", () => activeDeck = deck);
    deck.addEventListener("focusin", () => activeDeck = deck);
    if (decksIO) decksIO.observe(deck);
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
  });
  if (decks.length) document.addEventListener("keydown", e => {
    const d = activeDeck || decks[0];
    if (!d || d.classList.contains("is-all") || /INPUT|TEXTAREA|IFRAME/.test(document.activeElement.tagName)) return;
    if (e.key === "ArrowRight") { d._show(1); e.preventDefault(); }
    if (e.key === "ArrowLeft") { d._show(-1); e.preventDefault(); }
  });

  /* Website prototypes: a 1440x900 desktop (or data-h, where the original screens are another shape) in a browser window beside a 390x844 phone, both scaled to fit */
  $$(".site").forEach(site => {
    const stage = $(".site-stage", site), browser = $(".site-browser", site), phone = $(".site-phone", site);
    const bView = $(".site-view", browser), pView = $(".site-view", phone);
    const C = 36, B = 6, SAFE = 54, GAP = 40, DR = (+$(".site-frame", bView).dataset.h || 900) / 1440, PR = 390 / 844, PH = 0.92;
    const scale = view => {
      const f = $(".site-frame", view), w = +f.dataset.w, k = view.clientWidth / w;
      // on the phone the page starts below the status bar, as in Safari, so the Dynamic Island sits clear of it
      const top = view === pView ? SAFE * k : 0;
      f.style.top = top + "px";
      f.style.width = w + "px"; f.style.height = ((view.clientHeight - top) / k) + "px"; f.style.transform = `scale(${k})`;
    };
    const fit = () => {
      const cs = getComputedStyle(stage);
      const W = stage.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight);
      const maxH = Math.max(360, innerHeight - 220);
      // .site-tall: desktop 15% larger and centred, phone underneath, at every width
      const tall = site.classList.contains("site-tall");
      const stacked = tall || W < 640;
      stage.classList.toggle("is-stacked", stacked);
      let bw, ph;
      if (tall && W >= 640) {
        const a = PH * DR * PR, c0 = PR * (PH * C - 2 * B) + 2 * B;
        const base = Math.min((W - GAP - c0) / (1 + a), (maxH - C) / DR);
        ph = PH * (C + base * DR);
        bw = Math.min(W, base * 1.15);
        // .site-wide: as wide as the page while the window still fits the screen, the phone larger with it
        if (site.classList.contains("site-wide")) { bw = Math.max(bw, Math.min(W, (innerHeight - 40 - C) / DR)); ph = Math.max(ph, Math.min(856, innerHeight - 90)); }
      }
      else if (stacked) { bw = W; ph = Math.min(640, maxH); }
      else {
        // the phone is PH of the browser's height; solve browser + gap + phone = W
        const a = PH * DR * PR, c0 = PR * (PH * C - 2 * B) + 2 * B;
        bw = Math.min((W - GAP - c0) / (1 + a), (maxH - C) / DR);
        ph = PH * (C + bw * DR);
      }
      bView.style.width = bw + "px"; bView.style.height = bw * DR + "px";
      pView.style.height = (ph - 2 * B) + "px"; pView.style.width = (ph - 2 * B) * PR + "px";
      phone.style.setProperty("--pw", (ph - 2 * B) * PR + "px");
      scale(bView); scale(pView);
    };
    const lib = $("[data-page]", site), ifrs = $$("iframe", site);
    // the prototype still scrolls, but without a scrollbar, which would show as a stripe down the frame
    const noBar = f => { try {
      const d = f.contentDocument; if (!d || d.getElementById("no-bar")) return;
      const st = d.createElement("style"); st.id = "no-bar";
      st.textContent = "html,body{scrollbar-width:none}html::-webkit-scrollbar,body::-webkit-scrollbar{display:none}";
      d.head.appendChild(st);
    } catch (e) {} };
    ifrs.forEach(f => { f.addEventListener("load", () => noBar(f)); noBar(f); });
    if (lib) lib.addEventListener("click", () => {
      const on = lib.getAttribute("aria-pressed") !== "true";
      lib.setAttribute("aria-pressed", on); lib.classList.toggle("is-on", on);
      // where the phone already rests on that page, the two trade places
      const swap = h => h.endsWith("/" + lib.dataset.page) ? h.replace(/[^/]+$/, "index.html") : h.replace(/index\.html$/, lib.dataset.page);
      ifrs.forEach(f => f.src = on ? swap(f.dataset.home) : f.dataset.home);
    });
    addEventListener("resize", fit); fit();
  });

  /* Typeface: glyph grid preview */
  $$(".type").forEach(t => {
    const big = $(".glyph-big", t), cells = $$(".glyph", t);
    const pick = c => { cells.forEach(x => x.classList.toggle("is-on", x === c)); big.textContent = c.textContent; };
    cells.forEach(c => { c.addEventListener("mouseenter", () => pick(c)); c.addEventListener("focus", () => pick(c)); c.addEventListener("click", () => pick(c)); });
    if (cells[0]) pick(cells[0]);
  });

  /* Reveal cards as they enter */
  if (!reduced && "IntersectionObserver" in window) {
    const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } }), { rootMargin: "0px 0px -8% 0px" });
    $$(".card, .case-pn, .about-grid, .sec").forEach(el => { el.classList.add("reveal"); io.observe(el); });
  }
  /* The page takes the ground and ink of whichever section is crossing the middle of the screen.
     Panels say so with data-tone / data-ink; the other bands are read from their own colours, then let the page show through
     (.on-page), so the ground runs edge to edge and turns slowly from one section's colour to the next. */
  const BANDS = ".vg-hero, .vg-band, .vg-book, .vu-wall, .vs-ch, .fg-hero, .fg-band, .hb-top, .hb-band, .hb-motion, .cg-band, .cg-cover, .fl-ch, .fl-book, "
    + ".va-logo > div, .va-event, .va-price, .em-row, .si-title, .si-wall, .si-draw, svg.si-lb, .acg-ground, .acg-pillars, .dd-cover, .fd-stage, .fd-signs, .fd-strat";
  // the guides' stylesheets sit in the page body and can land after this script: read no colour before they have
  const sheets = $$('link[rel="stylesheet"]').filter(l => !l.sheet).map(l => new Promise(ok => { l.addEventListener("load", ok); l.addEventListener("error", ok); }));
  const tones = () => {
  $$(BANDS).filter(b => !b.dataset.tone).map(b => [b, getComputedStyle(b).backgroundColor, getComputedStyle(b).color]).forEach(([b, g, k]) => {
    const m = g.match(/[\d.]+/g).map(Number);
    if (m[3] === 0) return;
    b.dataset.tone = g; b.dataset.ink = b.matches(".si-title, .si-wall, .si-draw, .si-lb, .em-row") ? (m[0] * .299 + m[1] * .587 + m[2] * .114 > 140 ? "#000" : "#fff") : k;
    b.classList.add("on-page");
  });
  const toned = $$("[data-tone][data-ink]").reverse(); // the innermost band wins over the book it sits in
  if (toned.length) {
    const root = document.documentElement; root.classList.add("tones");
    let q = 0, was = null;
    const read = () => {
      q = 0; const mid = innerHeight * .5;
      const t = toned.find(e => { const r = e.getBoundingClientRect(); return r.top <= mid && r.bottom >= mid; });
      const k = t ? t.dataset.tone + t.dataset.ink : "";
      if (k === was) return; was = k;
      if (t) { root.style.setProperty("--bg", t.dataset.tone); root.style.setProperty("--fg", t.dataset.ink); }
      else { root.style.removeProperty("--bg"); root.style.removeProperty("--fg"); }
      root.classList.toggle("is-toned", !!t);
    };
    const ask = () => q || (q = requestAnimationFrame(read));
    addEventListener("scroll", ask, { passive: true }); addEventListener("resize", ask); addEventListener("tone", ask); read();
  }
  };
  if (sheets.length) Promise.all(sheets).then(tones); else tones();
  /* Logo tiles play as they arrive and again under the pointer; in the hero, each time their slide comes up */
  const lgs = $$(".card .lg");
  const play = e => { e.classList.remove("play"); void e.offsetWidth; e.classList.add("play"); };
  if (lgs.length && !reduced) {
    const lio = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add("play"); lio.unobserve(e.target); } }), { threshold: .1 });
    lgs.forEach(l => { lio.observe(l); l.closest("a").addEventListener("mouseenter", () => play(l)); });
  }
  /* A cover that is a moving poster: the still one until it comes near, then the animation in its place */
  if (!reduced) $$("[data-poster]").forEach(h => {
    const base = h.dataset.poster, load = f => new Promise((ok, no) => { const s = document.createElement("script"); s.src = base + f; s.onload = ok; s.onerror = no; document.head.append(s); });
    const pio = new IntersectionObserver(es => {
      if (!es.some(e => e.isIntersecting)) return; pio.disconnect();
      load("poster-data.js").then(() => load("poster.js?v=4")).then(() => { window.LPPoster.mount(h, base, true); h.classList.add("is-live"); }).catch(() => {});
    }, { rootMargin: "300px" });
    pio.observe(h);
  });
  // slideshow frames inside the stacked case-study layout
  document.querySelectorAll(".show").forEach(sh => {
    const slides = [...sh.querySelectorAll(".show-slide")], total = slides.length;
    const n = sh.querySelector(".show-n"), cap = sh.querySelector(".show-cap");
    const plain = sh.classList.contains("is-plain");
    let i = 0;
    // a long book names its pictures in data-src: the open one and its neighbours are fetched, the rest wait
    const fetchNear = () => [0, 1, -1, 2].forEach(d => {
      const im = slides[(i + d + total) % total].querySelector("img[data-src]");
      if (im) { im.srcset = im.dataset.srcset; im.src = im.dataset.src; im.removeAttribute("data-src"); }
    });
    if (sh.querySelector("img[data-src]")) new IntersectionObserver((es, io) => { if (es.some(e => e.isIntersecting)) { io.disconnect(); fetchNear(); } }, { rootMargin: "600px" }).observe(sh);
    // the outgoing slide drifts out one way while the next comes in from the other
    const go = d => {
      const out = slides[i];
      i = (i + d + total) % total;
      const inn = slides[i];
      fetchNear();
      if (!reduced) {
        inn.style.transition = "none"; inn.style.transform = `translateX(${d * 4}%)`;
        void inn.offsetWidth; inn.style.transition = "";
        out.style.transform = `translateX(${-d * 4}%)`;
      }
      out.classList.remove("is-on");
      inn.classList.add("is-on"); inn.style.transform = "";
      n.textContent = plain ? (i + 1) + "/" + total : String(i + 1).padStart(2, "0") + " / " + String(total).padStart(2, "0");
      sh.style.setProperty("--on", (i + 1) / total);
      cap.textContent = slides[i].dataset.cap;
    };
    // data-auto: step forward slowly on its own while on screen; a click restarts the wait,
    // hovering holds it, and reduced motion turns it off
    let timer = 0, seen = false, held = false;
    const wait = () => { clearTimeout(timer); if (sh.hasAttribute("data-auto") && !reduced && seen && !held) timer = setTimeout(() => { go(1); wait(); }, 6000); };
    const step = d => { go(d); wait(); };
    sh.querySelector(".show-next").onclick = sh.querySelector(".hit-next").onclick = () => step(1);
    sh.querySelector(".show-prev").onclick = sh.querySelector(".hit-prev").onclick = () => step(-1);
    // a sideways swipe steps the plain carousel by hand
    if (plain) {
      sh.addEventListener("keydown", e => { const d = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (d && !e.metaKey && !e.altKey && !e.ctrlKey) { e.preventDefault(); step(d); } });
      const fr = sh.querySelector(".show-frame"); let x = 0, y = 0;
      fr.addEventListener("touchstart", e => { x = e.touches[0].clientX; y = e.touches[0].clientY; }, { passive: true });
      fr.addEventListener("touchend", e => {
        const dx = e.changedTouches[0].clientX - x, dy = e.changedTouches[0].clientY - y;
        if (Math.abs(dx) > 40 && Math.abs(dx) > Math.abs(dy)) step(dx < 0 ? 1 : -1);
      }, { passive: true });
    }
    if (sh.hasAttribute("data-auto") && "IntersectionObserver" in window) {
      new IntersectionObserver(es => { seen = es[0].isIntersecting; seen ? wait() : clearTimeout(timer); }, { threshold: 0.4 }).observe(sh);
      sh.addEventListener("mouseenter", () => { held = true; clearTimeout(timer); });
      sh.addEventListener("mouseleave", () => { held = false; wait(); });
    }
  });
  // a video is fetched while it is still below the screen, so it plays the moment it arrives
  if (!reduced && "IntersectionObserver" in window) {
    const near = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { near.unobserve(e.target); e.target.preload = "auto"; } }), { rootMargin: "800px" });
    document.querySelectorAll("video[preload=none]").forEach(v => near.observe(v));
  }
  // videos in the stacked layout run while they are on screen
  const vids = [...document.querySelectorAll(".stack video")];
  if (vids.length && "IntersectionObserver" in window) {
    const vio = new IntersectionObserver(es => es.forEach(e => e.isIntersecting && !reduced ? e.target.play().catch(() => {}) : e.target.pause()), { threshold: 0.1 });
    vids.forEach(v => vio.observe(v));
  }
  /* phones: the logo takes a ground once the page has moved under it */
  const root0 = document.documentElement, mark = () => root0.classList.toggle("is-scrolled", scrollY > 24);
  addEventListener("scroll", mark, { passive: true }); mark();
})();
