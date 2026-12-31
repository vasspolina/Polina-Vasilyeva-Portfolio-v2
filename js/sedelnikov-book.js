/* See you later, leafed through by hand. A click on the right page turns forward, on the left page back; the arrow
   keys, Home and End do the same. State 0 is the closed book, 1 to n are the scanned spreads. Only the spreads next
   to the open one are loaded. With reduced motion the pages change without turning. */
(() => {
  const TURN = 950, STRIPS = 10, BEND = 34, still = matchMedia("(prefers-reduced-motion: reduce)");
  const ease = t => t < .5 ? 4 * t ** 3 : 1 - (2 - 2 * t) ** 3 / 2;
  document.querySelectorAll(".sb-book").forEach(book => {
    const $ = s => book.querySelector(s), n = +book.dataset.count;
    const cover = $(".sb-cover"), leaf = $(".sb-leaf"), spreads = [...book.querySelectorAll(".sb-spread")];
    const pics = k => k ? [...spreads[k - 1].children] : [null, cover];
    let at = 0, turn = null;

    // the leaf: strips hung one from the next, each with a front and a back
    const strips = []; let host = leaf;
    for (let i = 0; i < STRIPS; i++) {
      const s = document.createElement("span"), f = document.createElement("i"), b = document.createElement("i");
      s.className = "sb-strip"; f.className = "sb-face"; b.className = "sb-face is-back";
      s.style.width = i ? "100%" : 100 / STRIPS + "%"; s.style.left = i ? "100%" : 0;
      s.append(f, b); host.append(s); host = s; strips.push({ s, f, b });
    }
    const load = k => k < 0 || k > n ? Promise.resolve() : Promise.all(pics(k).filter(Boolean).map(i => {
      if (i.dataset.src) { i.srcset = i.dataset.srcset; i.src = i.dataset.src; delete i.dataset.src; }
      i.loading = "eager";
      return i.decode().catch(() => {});
    }));
    const paint = (front, back) => strips.forEach(({ f, b }, i) => {
      [[f, front, i], [b, back, STRIPS - 1 - i]].forEach(([el, img, col]) => {
        el.style.backgroundImage = `url("${img.currentSrc || img.src}")`;
        el.style.backgroundSize = STRIPS * 100 + "% 100%"; el.style.backgroundPosition = col * 100 / (STRIPS - 1) + "% 0";
      });
    });
    const draw = p => {                     // p: 0 lies on the right, 1 lies on the left
      const base = 180 * p, bend = BEND * Math.sin(2 * Math.PI * p);
      let sum = 0;
      const lean = i => Math.min(180, Math.max(0, base + bend * (i / (STRIPS - 1) - .35)));
      const dark = i => Math.sin(lean(Math.max(0, i - .5)) * Math.PI / 180);   // shade at the seam before strip i
      strips.forEach(({ s, f, b }, i) => {  // the free edge leads on the way up and trails on the way down
        const a = lean(i);
        s.style.transform = `rotateY(${-(a - sum)}deg)`; sum = a;
        const p0 = dark(i), p1 = dark(i + 1);
        f.style.setProperty("--d0", .3 * p0); f.style.setProperty("--d1", .3 * p1);
        b.style.setProperty("--d0", .22 * p1); b.style.setProperty("--d1", .22 * p0);
      });
    };
    // which pages lie flat: the left of one spread, the right of another
    const lay = (l, r) => spreads.forEach((s, i) => {
      const k = i + 1; s.hidden = k !== l && k !== r;
      s.children[0].style.visibility = k === l ? "" : "hidden"; s.children[1].style.visibility = k === r ? "" : "hidden";
    });
    const state = k => {
      book.classList.toggle("is-closed", !k); book.classList.toggle("is-end", k === n);
      book.style.setProperty("--turned", k ? (k - .4) / n : 0);
      $(".sb-n").textContent = k ? `${k} / ${n}` : "";
      $(".sb-next").setAttribute("aria-label", k ? "Next spread" : "See inside");
      $(".sb-prev").setAttribute("aria-label", k === 1 ? "Close the book" : "Previous spread");
    };
    const land = () => { if (!turn) return; cancelAnimationFrame(turn.raf); turn = null; book.classList.remove("is-turning"); cover.style.visibility = ""; lay(at, at); };
    const go = async to => {
      to = Math.max(0, Math.min(n, to));
      land(); if (to === at) return;
      const from = at, ahead = to > from; at = to;
      const focus = document.activeElement, hold = book.contains(focus);
      await Promise.all([load(from), load(to)]);
      if (at !== to) return;                // another click came in while the pages were loading
      state(to);
      if (hold && !focus.offsetParent) (to ? to === n ? $(".sb-prev") : $(".sb-next") : $(".sb-in")).focus({ preventScroll: true });
      if (still.matches) lay(to, to);
      else {
        const [a, b] = ahead ? [from, to] : [to, from];   // the leaf carries a's right page and b's left one
        paint(pics(a)[1], pics(b)[0]); lay(a, b); if (!a) cover.style.visibility = "hidden";
        draw(ahead ? 0 : 1); book.classList.add("is-turning");
        const t0 = performance.now(), me = turn = {};
        const tick = now => {
          if (turn !== me) return;
          const t = Math.min(1, Math.max(0, (now - t0) / TURN)); draw(ahead ? ease(t) : 1 - ease(t));
          if (t < 1) me.raf = requestAnimationFrame(tick); else land();
        };
        me.raf = requestAnimationFrame(tick);
      }
      load(to + 1); load(to - 1);
    };
    const on = (s, f) => $(s).addEventListener("click", f);
    on(".sb-next", () => go(at + 1)); on(".sb-prev", () => go(at - 1)); on(".sb-in", () => go(1)); on(".sb-first", () => go(1)); on(".sb-last", () => go(n));
    book.addEventListener("keydown", e => {
      const to = { ArrowRight: at + 1, ArrowLeft: at - 1, Home: 0, End: n }[e.key];
      if (to !== undefined && !e.metaKey && !e.altKey && !e.ctrlKey) { e.preventDefault(); go(to); }
    });
    new IntersectionObserver((es, io) => { if (es.some(e => e.isIntersecting)) { io.disconnect(); load(1); } }, { rootMargin: "600px" }).observe(book);
    lay(0, 0); state(0);
  });
})();
