/* The Whenever. Wherever. ads: the line runs along its path and the small print runs in the waistband, only while an ad is in view.
   Markup and paths: aw_ads.py. With reduced motion the type is fitted once and stands still. */
(() => {
  const ads = [...document.querySelectorAll(".ad")];
  if (!ads.length) return;
  const still = matchMedia("(prefers-reduced-motion: reduce)"), SPEED = 62, COPY = 54, on = new Set();   // units a second, on an ad 1080 wide
  const fit = ad => {
    const line = ad.querySelector(".ad-line"), copy = ad.querySelector(".ad-copy"), q = { ad, copy };
    q.turn = copy.getComputedTextLength() / 2;
    if (!line) return q;
    const tp = line.firstElementChild, path = ad.querySelector("path"), words = "whenever. wherever. ", probe = document.createElementNS(line.namespaceURI, "text");
    probe.setAttribute("class", "ad-line"); probe.setAttribute("font-size", line.getAttribute("font-size")); probe.textContent = words + words; line.after(probe);
    let unit = probe.getComputedTextLength(); probe.textContent = words; unit -= probe.getComputedTextLength(); probe.remove();
    const all = path.getTotalLength();
    q.tp = tp;
    if ("loop" in line.dataset) {   // a whole number of lines, spaced out to meet end to end; the path runs round twice, so the type can cross the join
      const round = all / 2, n = Math.max(1, Math.floor(round / unit));
      line.style.letterSpacing = (parseFloat(getComputedStyle(line).letterSpacing) || 0) + (round - n * unit) / (n * words.length) + "px";
      tp.textContent = words.repeat(n); q.unit = round; q.from = 0;
    } else { tp.textContent = words.repeat(Math.ceil(all / unit) + 1); q.unit = unit; q.from = -unit; }
    tp.setAttribute("startOffset", q.from + (q.from ? unit * .5 : 0));
    return q;
  };
  let raf = 0, last = 0, t = 0;
  const draw = now => {
    raf = on.size && !still.matches ? requestAnimationFrame(draw) : 0;
    t += Math.min(50, now - last) / 1000; last = now;
    on.forEach(q => {
      if (q.tp) q.tp.setAttribute("startOffset", (q.from + (t * SPEED + q.unit * .5) % q.unit).toFixed(1));
      q.copy.setAttribute("transform", `translate(${(-(t * COPY) % q.turn).toFixed(1)} 0)`);
    });
  };
  const go = () => { if (!raf && on.size && !still.matches) { last = performance.now(); raf = requestAnimationFrame(draw); } };
  still.addEventListener("change", go);
  const io = new IntersectionObserver(es => { es.forEach(e => { e.target.classList.toggle("is-on", e.isIntersecting); on[e.isIntersecting ? "add" : "delete"](e.target.fit); }); go(); }, { rootMargin: "80px" });
  Promise.all([document.fonts.load('700 40px "AWG"'), document.fonts.load('500 40px "AWG"')]).catch(() => 0).then(() => ads.forEach(ad => { ad.fit = fit(ad); io.observe(ad); }));
})();
