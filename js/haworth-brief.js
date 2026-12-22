// Haworth brand guidelines, in brief: logo colour, palette composition, type tester,
// illustration filter, icon tint, and the scroll reveal that brings each band in.
(() => {
  const root = document.querySelector(".hb-site");
  if (!root) return;
  const $ = (s, el = root) => el.querySelector(s), $$ = (s, el = root) => [...el.querySelectorAll(s)];
  const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
  // Pick the text colour with the better contrast: Petrol Black or Cream Tint.
  const lum = h => { const v = [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16) / 255).map(c => c <= .03928 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4); return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]; };
  const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + .05) / (Math.min(x, y) + .05); };
  const on = h => ratio(h, "#363D4D") > ratio(h, "#F5F0DF") ? "#363D4D" : "#F5F0DF";
  const radio = (btns, b) => btns.forEach(x => x.setAttribute("aria-checked", x === b));

  // 01 logo colour
  const P = {
    Corporate: "Signature pieces and heritage, used where the main content is information about Haworth.",
    Standard: "The large majority of uses, when the subject is products or activities, or the logo sits with photography or illustration.",
    Expressive: "For items that need more flexibility and expression. Any color in the Haworth palette can be selectively applied to the logo.",
  };
  const stage = $(".hb-logo-stage"), pairs = $$(".hb-pair");
  pairs.forEach(b => b.addEventListener("click", () => {
    radio(pairs, b);
    stage.style.setProperty("--lbg", b.dataset.bg);
    stage.style.setProperty("--lfg", b.dataset.fg);
    $(".hb-logo-read", stage).style.color = on(b.dataset.bg);
    $(".hb-lu").textContent = b.dataset.u;
    $(".hb-lb").textContent = b.dataset.b;
    $(".hb-lp").textContent = P[b.dataset.mode];
    stage.classList.add("is-swap"); setTimeout(() => stage.classList.remove("is-swap"), 260);
  }));

  // 02 colour: one of each group feeds the composition
  const comp = $(".hb-comp"), sws = $$(".hb-sw");
  sws.forEach(b => b.style.setProperty("--on", on(b.dataset.hex)));
  sws.forEach(b => b.addEventListener("click", () => {
    radio(sws.filter(x => x.dataset.g === b.dataset.g), b);
    comp.style.setProperty({ Neutral: "--n", Dark: "--d", Bright: "--br" }[b.dataset.g], b.dataset.hex);
  }));

  // 03 type
  const fams = $$(".hb-fam"), tester = $(".hb-tester");
  fams.forEach(b => b.addEventListener("click", () => {
    radio(fams, b);
    tester.classList.remove("hb-f-xc", "hb-f-fg", "hb-f-pl");
    tester.classList.add("hb-f-" + b.dataset.fam);
  }));
  tester.addEventListener("keydown", e => { if (e.key === "Enter") { e.preventDefault(); tester.blur(); } });
  tester.addEventListener("blur", () => { if (!tester.textContent.trim()) tester.textContent = "Inspired Design"; });

  // 04 illustration styles
  const S = {
    "": "From informational, telling a story or a specific point, to abstract, setting a mood or standing in for a concept.",
    Sketch: "Visualizes design services for customers’ projects and spaces, precise and true to reality.",
    Narrative: "Visual storytelling with a human touch: collage and gestural lines in a reduced palette.",
    Abstract: "Color, shape and texture setting a mood or standing in for a concept, preferably as a background.",
    Infographics: "Bold messaging and graphics in a mix of muted and accent colors, used at a large scale.",
  };
  const chips = $$(".hb-chip"), ils = $$(".hb-il"), sd = $(".hb-sd");
  chips.forEach(b => b.addEventListener("click", () => {
    chips.forEach(x => x.setAttribute("aria-pressed", x === b));
    const s = b.dataset.s;
    sd.textContent = S[s];
    let k = 0;
    ils.forEach(f => {
      const show = !s || f.dataset.s === s;
      f.classList.toggle("is-out", !show);
      f.classList.remove("is-pop");
      if (show && !reduced) { void f.offsetWidth; f.style.animationDelay = (k++ * 60) + "ms"; f.classList.add("is-pop"); }
    });
  }));

  // 05 icon tint
  const tints = $$(".hb-tint"), ics = $(".hb-ics");
  tints.forEach(b => b.addEventListener("click", () => { radio(tints, b); ics.style.setProperty("--ic", b.dataset.c); }));
  $$(".hb-ic").forEach((li, i) => li.style.setProperty("--i", i));

  // reveal on scroll
  if (reduced || !("IntersectionObserver" in window)) return;
  root.classList.add("hb-js");
  const io = new IntersectionObserver(es => es.forEach(e => {
    if (!e.isIntersecting) return;
    e.target.classList.add("is-in"); io.unobserve(e.target);
  }), { threshold: 0.15, rootMargin: "0px 0px -6% 0px" });
  $$(".hb-rv, .hb-ics").forEach(el => io.observe(el));
})();
