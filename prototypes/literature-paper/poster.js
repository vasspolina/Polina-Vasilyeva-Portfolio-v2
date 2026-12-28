// The launch party poster, in motion. Cut paper forms flash one at a time, jump to their places,
// each line of type does the same, the small print arrives, the poster holds, then clears and starts again.
(() => {
  const P = window.LP_POSTER, NS = "http://www.w3.org/2000/svg", W = 1839, H = 2600, D = 19000;
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const OUT = "cubic-bezier(.16,1,.3,1)", IN = "cubic-bezier(.7,0,.84,0)", HOLD = "steps(1,end)";
  const el = (n, a, p) => { const e = document.createElementNS(NS, n); for (const k in a) e.setAttribute(k, a[k]); if (p) p.append(e); return e; };

  // back to front, as printed: name, forms, small print
  const PIECES = [
    ["broccoli", ["#broccoli"]], ["garlic", ["#garlic"]], ["carcass", ["carcass"], "t-carcass"], ["bottle1", ["bottle1", "bottle1cap"], "t-bottle1"],
    ["lemon", ["lemon"], "t-lemon"], ["boot", ["boot", "bootcap"], "t-boot"], ["bottle2", ["bottle2", "bottle2cap"], "t-bottle2"],
    ["bird", ["bird"], "t-bird"], ["onion", ["#onion"]], ["leek", ["#leek"]], ["cup", ["cup", "cupcap"], "t-cup"]
  ];
  const SOLO = ["boot", "lemon", "leek", "bottle2", "garlic", "cup", "carcass", "bird"], BEAT = 420;
  const LAND = ["bird", "carcass", "bottle1", "lemon", "bottle2", "boot", "broccoli", "garlic", "leek", "cup", "onion"];
  // name and color, in the order they drop
  const TYPE = [["launch", "#000"], ["party", "#000"], ["pang", "#0ff"], ["place", "#000"], ["paper", "#000"], ["date", "#000"], ["time", "#f0f"]];
  const FLY = 1300, WORDS = 5500, WORD = 520, BYE = 16700;

  // The cover's own, shorter loop: the forms come in from the corners of the tile and fill it, fly onto the poster,
  // the type follows from the corners, the poster holds, and everything leaves the way it came.
  // Where each form sits while they fill the tile: centre as a share of the tile, and size.
  const FILL = { bird: [.17, .66, 1.7], onion: [.246, .788, 1.7], broccoli: [.14, .12, 1.9], carcass: [.40, .25, 1.5], garlic: [.65, .15, 2], boot: [.92, .22, 1.7],
    lemon: [.66, .49, 1.5], leek: [.92, .60, 1.7], bottle1: [.43, .73, 1.4], bottle2: [.63, .82, 1.4], cup: [.86, .87, 2] };
  const FROM = { launch: [0, 0], party: [1, 1], pang: [1, 0], place: [0, 1], paper: [0, 1], date: [0, 0], time: [1, 1] };
  const CD = 14000, GO = 2300, TXT = 3700, LEAVE = 12300;

  // quiet: a cover on another page. It plays its own loop over the whole tile and leaves clicks to the link around it.
  function mount(host, base = "", quiet = false) {
    const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": "Launch party poster for YSoA Literature Paper No.1, páng xiè. Nov. 17th, 8.30pm, Edgewood 32 E.I.K. Space" });
    const anims = [], add = (node, frames) => {
      if (still) return;
      const k = frames.map(([t, f, e]) => ({ offset: t / (quiet ? CD : D), easing: e || "linear", ...f }));
      anims.push(node.animate(k, { duration: quiet ? CD : D, iterations: Infinity, fill: "both" }));
    };
    // the tile in poster units, its origin at the poster's top left
    let tile;
    if (quiet) {
      const t = (host.closest(".card-media") || host).getBoundingClientRect(), b = host.getBoundingClientRect(), u = Math.max(W / b.width, H / b.height);
      tile = { w: t.width * u, h: t.height * u }; tile.x = (W - tile.w) / 2; tile.y = (H - tile.h) / 2;
    }
    const put = (cx, cy, x, y, s) => ({ transform: `translate(${x - cx}px,${y - cy}px) scale(${s})` });
    // just outside a corner of the tile
    const corner = (cx, cy, w, h, s, [a, b]) => put(cx, cy, a ? tile.x + tile.w + w * s * .55 : tile.x - w * s * .55, b ? tile.y + tile.h + h * s * .55 : tile.y - h * s * .55, s);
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
      if (quiet) {
        const [fx, fy, s] = FILL[name], n = LAND.indexOf(name), out = corner(cx, cy, w, h, s, [+(fx > .5), +(fy > .5)]);
        const full = put(cx, cy, tile.x + fx * tile.w, tile.y + fy * tile.h, s), home = put(cx, cy, cx, cy, 1);
        if (small) pic(small, g);
        return add(g, [[0, out, OUT], [n * 45 + 1, out, OUT], [n * 45 + 1200, full], [GO + n * 90, full, "cubic-bezier(.7,0,.15,1)"], [GO + n * 90 + 1100, home], [LEAVE + 350 + n * 40, home, IN], [LEAVE + 1000 + n * 40, out], [CD, out]]);
      }
      const mid = s => ({ transform: `translate(${W / 2 - cx}px,${H / 2 - cy}px) scale(${s})` }), home = { transform: "translate(0px,0px) scale(1)" };
      const big = Math.min(1250 / w, 1550 / h, 3), i = SOLO.indexOf(name), last = i === SOLO.length - 1;
      const go = SOLO.length * BEAT + 120 + LAND.indexOf(name) * 110, bye = BYE + 500 + LAND.indexOf(name) * 100;
      const f = [];
      if (i >= 0) {
        const t = i * BEAT;
        if (t) f.push([0, { opacity: 0, ...mid(big * .9) }, HOLD]);
        f.push([t, { opacity: 1, ...mid(big * .9) }, OUT]);
        if (last) f.push([go, { opacity: 1, ...mid(big) }, OUT]);
        else f.push([t + BEAT - 1, { opacity: 1, ...mid(big) }, HOLD], [t + BEAT, { opacity: 0, ...mid(.35) }, HOLD], [go, { opacity: 1, ...mid(.35) }, OUT]);
      } else f.push([0, { opacity: 0, ...mid(.35) }, HOLD], [go, { opacity: 1, ...mid(.35) }, OUT]);
      f.push([go + FLY, { opacity: 1, ...home }], [bye, { opacity: 1, ...home }, IN], [bye + 260, { opacity: 1, transform: "translate(0px,0px) scale(.9)" }, HOLD], [bye + 261, { opacity: 0, transform: "translate(0px,0px) scale(.9)" }], [D, { opacity: 0, transform: "translate(0px,0px) scale(.9)" }]);
      add(g, f);
      if (small) {
        const t = pic(small, g), on = 10500 + z * 110, off = BYE - 700 + z * 40;
        add(t, [[0, { opacity: 0 }], [on, { opacity: 0 }], [on + 500, { opacity: 1 }], [off, { opacity: 1 }], [off + 260, { opacity: 0 }], [D, { opacity: 0 }]]);
      }
    });

    // a line shows large in the middle, then drops to its place, as the forms do
    TYPE.forEach(([name, fill], i) => {
      const g = el("g", { fill }, svg), L = P.L[name];
      L.forEach(l => el("path", { d: l.d, "fill-rule": "evenodd" }, g));
      const x0 = Math.min(...L.map(l => l.b[0])), y0 = Math.min(...L.map(l => l.b[1])), x1 = Math.max(...L.map(l => l.b[0] + l.b[2])), y1 = Math.max(...L.map(l => l.b[1] + l.b[3]));
      const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2, big = Math.min(1700 / (x1 - x0), 1700 / (y1 - y0), 2.4);
      g.style.transformOrigin = `${cx}px ${cy}px`;
      if (quiet) {
        const s = 1.5, out = corner(cx, cy, x1 - x0, y1 - y0, s, FROM[name]), home = put(cx, cy, cx, cy, 1), on = TXT + i * 170;
        return add(g, [[0, out], [on, out, OUT], [on + 1200, home], [LEAVE + i * 40, home, IN], [LEAVE + 650 + i * 40, out], [CD, out]]);
      }
      const at = (o, s, mid) => ({ opacity: o, transform: `translate(${mid ? W / 2 - cx : 0}px,${mid ? H / 2 - cy : 0}px) scale(${s})` });
      const on = WORDS + i * WORD, go = on + WORD, bye = BYE + i * 100;
      add(g, [[0, at(0, big * .9, 1), HOLD], [on, at(1, big * .9, 1), OUT], [go, at(1, big, 1), OUT], [go + FLY, at(1, 1)], [bye, at(1, 1), IN], [bye + 260, at(1, .9), HOLD], [bye + 261, at(0, .9)], [D, at(0, .9)]]);
    });
    host.append(svg);

    // plays while on screen; a click pauses it
    let seen = false, held = false;
    const run = () => anims.forEach(a => seen && !held ? a.play() : a.pause());
    anims.forEach(a => { a.pause(); });
    new IntersectionObserver(e => { seen = e[e.length - 1].isIntersecting; run(); }, { threshold: .15 }).observe(host);
    if (!still && !quiet) {
      host.tabIndex = 0; host.setAttribute("role", "button"); host.setAttribute("aria-label", "Pause or play the poster");
      const flip = () => { held = !held; host.setAttribute("aria-pressed", held); run(); };
      host.addEventListener("click", flip);
      host.addEventListener("keydown", e => { if (e.key === " " || e.key === "Enter") { e.preventDefault(); flip(); } });
    }
    return { seek: t => { held = true; anims.forEach(a => { a.pause(); a.currentTime = t; }); }, anims };
  }
  window.LPPoster = { mount, D };
})();
