/* Alexander Wang bodywear guidelines: colors copy, the type line can be retyped and reweighted, any product can be put in its pack and stickered. */
(() => {
  const book = document.querySelector(".aw-book");
  if (!book) return;
  const $ = s => book.querySelector(s), $$ = s => [...book.querySelectorAll(s)];
  const one = (list, on) => list.forEach(x => x.setAttribute("aria-pressed", x === on));

  const logos = $(".aw-logos");
  if (logos && "IntersectionObserver" in window) {
    const io = new IntersectionObserver(es => es.forEach(e => {
      if (!e.isIntersecting) return;
      io.unobserve(e.target);
      const show = () => e.target.classList.add("is-in");
      e.target.querySelector("img").decode().then(show, show);   // never rise before the drawing is there
    }), { threshold: .35 });
    logos.classList.add("is-wait");
    $$(".aw-cell").forEach((c, i) => { c.style.setProperty("--d", i % 3 * .09 + "s"); io.observe(c); });
  }

  const say = $(".aw-say"), first = say.textContent; let t;
  $$(".aw-c").forEach(b => b.addEventListener("click", async () => {
    let ok = true; try { await navigator.clipboard.writeText(b.dataset.hex); } catch (e) { ok = false; }
    say.textContent = ok ? b.dataset.hex + " copied" : b.dataset.hex;
    clearTimeout(t); t = setTimeout(() => { say.textContent = first; }, 2200);
  }));

  const line = $(".aw-try"), weights = $$(".aw-w button");
  if (line.contentEditable !== "plaintext-only") line.contentEditable = "true";   // older Firefox
  line.addEventListener("keydown", e => { if (e.key === "Enter") e.preventDefault(); });
  weights.forEach(b => b.addEventListener("click", () => { line.style.fontWeight = b.dataset.w; one(weights, b); }));

  const stage = $(".aw-stage"), front = $(".aw-front"), base = front.src.replace(/pack-briefs\.svg.*/, "");
  const packs = $$(".aw-list button"), names = { carton: "milk carton", brick: "folded box", box: "cereal box", pouch: "zip bag" }; let want;
  packs.forEach(b => b.addEventListener("click", () => {
    const i = new Image(); want = i; i.src = `${base}pack-${b.dataset.p}.svg`; one(packs, b);
    const show = () => { if (want !== i) return; front.src = i.src; front.alt = `${b.textContent}, ${names[b.dataset.f]}`; stage.dataset.f = b.dataset.f; };
    i.decode().then(show, show);
  }));
  [["s", ".aw-s1"], ["k", ".aw-s2"]].forEach(([k, to]) => {
    const list = $$(`.aw-opts [data-${k}]`);
    list.forEach(b => b.addEventListener("click", () => { $(to).src = `${base}st-${b.dataset[k]}.svg`; one(list, b); }));
  });
})();
