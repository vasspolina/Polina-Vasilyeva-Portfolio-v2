/* The red lines, on every page. One hairline language, taken from the wordmark:
   a rule opens each section, a thread follows the scroll, a frame reads the serif words, two lines find the portraits and the map. */
(() => {
  const root = document.documentElement, main = document.querySelector("main");
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const line = (cls, to) => { const i = document.createElement("i"); i.className = cls; i.setAttribute("aria-hidden", "true"); to.append(i); return i; };
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  root.classList.add("lines");

  // rules: drawn from the left when the section arrives
  const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add("on"); io.unobserve(e.target); } }), { rootMargin: "0px 0px -8% 0px" });
  $$("main > :not(.front):not(:first-child), .box, .site-footer").forEach(s => { s.classList.add("ruled"); io.observe(line("rule", s)); });

  // thread: down the left margin, as far as you have read
  const thread = line("thread", main), front = document.querySelector(".front");

  // frame: one box per line of text, so a phrase that wraps stays framed
  // top and bottom are measured from the baseline (em). In running text a box is exactly one line of leading tall,
  // so the bottom of one row and the top of the next are the same hairline
  const ctx = document.createElement("canvas").getContext("2d");
  const framer = (host, n, padX, up, down) => {
    const parts = Array.from({ length: n }, () => line("frame", host)); let shown = false;
    return el => {
      if (!el) { shown = false; parts.forEach(p => { p.style.opacity = 0; }); return; }
      const h = host.getBoundingClientRect(), r = document.createRange(); r.selectNodeContents(el);
      const after = el.nextSibling, dot = after && after.nodeType === 3 && /^[.,]/.test(after.data);
      if (dot) r.setEnd(after, 1);   // the full stop goes inside
      const cs = getComputedStyle(el), px = parseFloat(cs.fontSize); ctx.font = `${cs.fontSize} ${cs.fontFamily}`;
      const base = ctx.measureText("x").fontBoundingBoxAscent;
      const rows = [];   // nested tags give several boxes on one line: join them
      [...r.getClientRects()].forEach(b => {
        const l = rows[rows.length - 1], mid = b.top + b.height / 2;
        if (b.width < 1) return;
        if (l && Math.abs(l.mid - mid) < b.height / 2) { l.a = Math.min(l.a, b.left); l.b = Math.max(l.b, b.right); } else rows.push({ a: b.left, b: b.right, mid, y: b.top + base });
      });
      const tall = down ? px * (up + down) : parseFloat(cs.lineHeight), top = b => Math.round(b.y - h.top - px * up);
      parts.forEach((p, i) => {
        const b = rows[Math.min(i, rows.length - 1)]; if (!b) return;
        if (!shown) p.style.transition = "opacity .3s";
        p.style.width = Math.round(b.b - b.a) + padX * 2 + "px"; p.style.height = (rows[i + 1] ? top(rows[i + 1]) - top(b) : Math.round(tall)) + 1 + "px";
        p.style.transform = `translate(${Math.round(b.a - h.left) - padX}px,${top(b)}px)`;
        if (!shown) { p.offsetWidth; p.style.transition = ""; }
        p.style.opacity = i < rows.length ? 1 : 0;
      });
      shown = true;
    };
  };

  // the reading line goes from the top of the screen to the bottom over the page, so every phrase gets its turn
  const words = $$(".prose .e, .list .e").filter(w => !w.matches("a, p, .u")), read = framer(main, 3, 4, 1.05);
  let hover = null, cur, queued = false;
  const scroll = force => {
    queued = false;
    const vh = innerHeight, far = Math.max(1, root.scrollHeight - vh), p = clamp(scrollY / far), at = vh * (.3 + .6 * p);
    const m = main.getBoundingClientRect(), from = front ? front.offsetHeight : 0;
    thread.style.top = from + "px";
    thread.style.transform = `scaleY(${clamp((at - m.top - from) / Math.max(1, m.height - from))})`;
    let best = hover;
    if (!best) {
      let y = -1e9;
      words.forEach(w => {
        const r = w.getClientRects()[0]; if (!r) return;
        const v = r.top + r.height * r.left / innerWidth;   // two phrases on one line: left first
        if (v <= at && v > y) { y = v; best = w; }
      });
      if (y < at - vh * .45) best = null;
    }
    if (best !== cur || force) { cur = best; read(best); }
  };
  const ask = () => { if (!queued) { queued = true; requestAnimationFrame(() => scroll()); } };
  addEventListener("scroll", ask, { passive: true });
  words.forEach(w => {
    w.addEventListener("pointerenter", () => { hover = w; ask(); });
    w.addEventListener("pointerleave", e => { if (e.pointerType === "mouse") { hover = null; ask(); } });
  });
  addEventListener("scroll", () => { if (hover && !hover.matches(":hover")) hover = null; }, { passive: true });

  // menu: the frame rests on the current page and goes where you point
  const nav = document.querySelector(".nav"), here = nav.querySelector("[aria-current]"), pick = framer(nav, 1, 7, 1.05, .55);
  $$("a", nav).forEach(a => ["pointerenter", "focus"].forEach(ev => a.addEventListener(ev, () => pick(a))));
  nav.addEventListener("pointerleave", () => pick(here));
  nav.addEventListener("focusout", () => pick(here));

  // two lines: over a portrait they follow the pointer, on the map they rest on the office
  const cross = (box, rest) => {
    const v = line("cross-v", box), h = line("cross-h", box);
    const put = (x, y, o) => { v.style.transform = `translateX(${Math.round(x)}px)`; h.style.transform = `translateY(${Math.round(y)}px)`; v.style.opacity = h.style.opacity = o; };
    const home = () => { box.classList.remove("live"); rest ? put(box.clientWidth * rest[0], box.clientHeight * rest[1], 1) : put(0, box.clientHeight - 1, 0); };
    box.addEventListener("pointermove", e => { const r = box.getBoundingClientRect(); box.classList.add("live"); put(e.clientX - r.left, e.clientY - r.top, 1); });
    box.addEventListener("pointerleave", home); box.addEventListener("pointercancel", home);
    return home;
  };
  const homes = [...$$(".portrait").map(p => cross(p)), ...$$(".map-box").map(b => cross(b, [.5, .502]))];

  const fit = () => { homes.forEach(f => f()); pick(here); scroll(true); };
  document.fonts.ready.then(() => { fit(); new ResizeObserver(fit).observe(document.body); });
})();
