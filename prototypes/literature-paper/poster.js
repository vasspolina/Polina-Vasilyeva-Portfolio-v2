// The launch party poster, in motion. Cut paper forms flash one at a time, jump to their places,
// the type grows from its baseline, the small print arrives, the poster holds, then clears and starts again.
(() => {
  const P = window.LP_POSTER, NS = "http://www.w3.org/2000/svg", W = 1839, H = 2600, D = 11200;
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const OUT = "cubic-bezier(.16,1,.3,1)", IN = "cubic-bezier(.7,0,.84,0)", HOLD = "steps(1,end)";
  const el = (n, a, p) => { const e = document.createElementNS(NS, n); for (const k in a) e.setAttribute(k, a[k]); if (p) p.append(e); return e; };

  // back to front, as printed: name, forms, small print
  const PIECES = [
    ["broccoli", ["#broccoli"]], ["garlic", ["#garlic"]], ["carcass", ["carcass"], "t-carcass"], ["bottle1", ["bottle1", "bottle1cap"], "t-bottle1"],
    ["lemon", ["lemon"], "t-lemon"], ["boot", ["boot", "bootcap"], "t-boot"], ["bottle2", ["bottle2", "bottle2cap"], "t-bottle2"],
    ["bird", ["bird"], "t-bird"], ["onion", ["#onion"]], ["leek", ["#leek"]], ["cup", ["cup", "cupcap"], "t-cup"]
  ];
  const SOLO = ["boot", "lemon", "leek", "bottle2", "garlic", "cup", "carcass", "bird"], BEAT = 230;
  const LAND = ["bird", "carcass", "bottle1", "lemon", "bottle2", "boot", "broccoli", "garlic", "leek", "cup", "onion"];
  // name, color, slope, start, step between letters
  const TYPE = [
    ["launch", "#000", -8.6, 2650, 60], ["party", "#000", 7.7, 2950, 60], ["pang", "#0ff", -13, 3300, 40], ["place", "#000", -2.4, 3400, 20],
    ["paper", "#000", 31, 3500, 24], ["date", "#000", -101, 3800, 30], ["time", "#f0f", 7.5, 3850, 45]
  ];

  function mount(host, base = "") {
    const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": "Launch party poster for YSoA Literature Paper No.1, páng xiè. Nov. 17th, 8.30pm, Edgewood 32 E.I.K. Space" });
    const anims = [], add = (node, frames) => {
      if (still) return;
      const k = frames.map(([t, f, e]) => ({ offset: t / D, easing: e || "linear", ...f }));
      anims.push(node.animate(k, { duration: D, iterations: Infinity, fill: "both" }));
    };
    const pic = (n, p) => { const [x, y, w, h] = P.R[n]; return el("image", { href: `${base}img/${n}.webp`, x, y, width: w, height: h }, p); };

    PIECES.forEach(([name, forms, small], z) => {
      const g = el("g", {}, svg); let x0 = 1e9, y0 = 1e9, x1 = 0, y1 = 0;
      forms.forEach(f => {
        const raster = f[0] === "#", b = raster ? P.R[f.slice(1)] : P.S[f].box;
        x0 = Math.min(x0, b[0]); y0 = Math.min(y0, b[1]); x1 = Math.max(x1, b[0] + b[2]); y1 = Math.max(y1, b[1] + b[3]);
        if (raster) return pic(f.slice(1), g);
        const s = P.S[f];
        if (s.ell) el("ellipse", { rx: s.ell[2], ry: s.ell[3], transform: `translate(${s.ell[0]} ${s.ell[1]}) rotate(${s.ell[4]})`, fill: s.c }, g);
        else el("path", { d: s.d, fill: s.c, "fill-rule": "evenodd" }, g);
      });
      const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2, w = x1 - x0, h = y1 - y0;
      g.style.transformOrigin = `${cx}px ${cy}px`;
      const mid = s => ({ transform: `translate(${W / 2 - cx}px,${H / 2 - cy}px) scale(${s})` }), home = { transform: "translate(0px,0px) scale(1)" };
      const big = Math.min(1250 / w, 1550 / h, 3), i = SOLO.indexOf(name), last = i === SOLO.length - 1;
      const go = SOLO.length * BEAT + 120 + LAND.indexOf(name) * 55, bye = 10050 + LAND.indexOf(name) * 62;
      const f = [];
      if (i >= 0) {
        const t = i * BEAT;
        if (t) f.push([0, { opacity: 0, ...mid(big * .9) }, HOLD]);
        f.push([t, { opacity: 1, ...mid(big * .9) }, OUT]);
        if (last) f.push([go, { opacity: 1, ...mid(big) }, OUT]);
        else f.push([t + BEAT - 1, { opacity: 1, ...mid(big) }, HOLD], [t + BEAT, { opacity: 0, ...mid(.35) }, HOLD], [go, { opacity: 1, ...mid(.35) }, OUT]);
      } else f.push([0, { opacity: 0, ...mid(.35) }, HOLD], [go, { opacity: 1, ...mid(.35) }, OUT]);
      f.push([go + 800, { opacity: 1, ...home }], [bye, { opacity: 1, ...home }, IN], [bye + 150, { opacity: 1, transform: "translate(0px,0px) scale(.9)" }, HOLD], [bye + 151, { opacity: 0, transform: "translate(0px,0px) scale(.9)" }], [D, { opacity: 0, transform: "translate(0px,0px) scale(.9)" }]);
      add(g, f);
      if (small) {
        const t = pic(small, g), on = 4450 + z * 70, off = 9150 + z * 25;
        add(t, [[0, { opacity: 0 }], [on, { opacity: 0 }], [on + 320, { opacity: 1 }], [off, { opacity: 1 }], [off + 160, { opacity: 0 }], [D, { opacity: 0 }]]);
      }
    });

    TYPE.forEach(([name, fill, slope, start, step]) => {
      const g = el("g", { fill }, svg), n = P.L[name].length;
      P.L[name].forEach((l, i) => {
        const p = el("path", { d: l.d, "fill-rule": "evenodd" }, g), [x, y, w, h] = l.b, r = slope * Math.PI / 180;
        // foot of the letter, on its own sloping baseline
        const k = Math.abs(slope) > 60 ? w / 2 : h / 2;
        p.style.transformOrigin = `${x + w / 2 - Math.sin(r) * k}px ${y + h / 2 + Math.cos(r) * k}px`;
        const at = s => ({ transform: `rotate(${slope}deg) scale(1,${s}) rotate(${-slope}deg)` });
        const on = start + i * step, off = 9350 + i * Math.min(step, 26);
        add(p, [[0, { opacity: 0, ...at(0) }, HOLD], [on, { opacity: 1, ...at(0) }, OUT], [on + 620, { opacity: 1, ...at(1) }], [off, { opacity: 1, ...at(1) }, IN], [off + 300, { opacity: 1, ...at(0) }, HOLD], [off + 301, { opacity: 0, ...at(0) }], [D, { opacity: 0, ...at(0) }]]);
      });
    });
    host.append(svg);

    // plays while on screen; a click pauses it
    let seen = false, held = false;
    const run = () => anims.forEach(a => seen && !held ? a.play() : a.pause());
    anims.forEach(a => a.pause());
    new IntersectionObserver(e => { seen = e[e.length - 1].isIntersecting; run(); }, { threshold: .15 }).observe(host);
    if (!still) {
      host.tabIndex = 0; host.setAttribute("role", "button"); host.setAttribute("aria-label", "Pause or play the poster");
      const flip = () => { held = !held; host.setAttribute("aria-pressed", held); run(); };
      host.addEventListener("click", flip);
      host.addEventListener("keydown", e => { if (e.key === " " || e.key === "Enter") { e.preventDefault(); flip(); } });
    }
    return { seek: t => { held = true; anims.forEach(a => { a.pause(); a.currentTime = t; }); }, anims };
  }
  window.LPPoster = { mount, D };
})();
