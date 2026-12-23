/* Haworth Brand Guidelines, interactive edition. Vanilla JS, no libraries.
   Long sections pin a 100vh stage and play from scroll progress (smoothed), the way the
   Cash App guidelines do; the rest are tools: a dial, a logo lab, a type tester, a color
   formula, a layout sheet, a headline checker. */
(() => {
"use strict";
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const lerp = (a, b, t) => a + (b - a) * t;
const ease = t => 1 - Math.pow(1 - t, 3);
const easeIO = t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
const RM = matchMedia("(prefers-reduced-motion: reduce)").matches;
const FINE = matchMedia("(pointer: fine)").matches;
const h = (tag, cls, html) => { const e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; };
const WM = (cls = "") => `<svg class="${cls}" aria-hidden="true"><use href="#wm"/></svg>`;
const AS = "../../assets/haworth/";

/* ---------------- brand data, from the 2019 guidelines ---------------- */
const C = {
  gray:   { n: "Gray Tint", g: "Neutral", hex: "#F5F4F9", pms: "Tint 70% Cool Gray 1", cmyk: "3 2 4 0", rgb: "245 244 249" },
  cream:  { n: "Cream Tint", g: "Neutral", hex: "#F5F0DF", pms: "Tint 40% PMS 7500", cmyk: "3 3 12 0", rgb: "245 240 223" },
  petrol: { n: "Petrol Black", g: "Dark", hex: "#363D4D", pms: "PMS 303", cmyk: "100 47 22 82", rgb: "54 61 77" },
  dred:   { n: "Dark Red", g: "Dark", hex: "#8C1D29", pms: "PMS 201", cmyk: "7 100 68 32", rgb: "140 29 41" },
  terra:  { n: "Dark Terracotta", g: "Dark", hex: "#BC543B", pms: "PMS 173", cmyk: "20 78 84 8", rgb: "188 84 59" },
  dgreen: { n: "Dark Green", g: "Dark", hex: "#00534C", pms: "PMS 329", cmyk: "100 14 60 49", rgb: "0 83 76" },
  dblue:  { n: "Dark Blue", g: "Dark", hex: "#004677", pms: "PMS 2187", cmyk: "100 47 0 48", rgb: "0 70 119" },
  red:    { n: "Bright Red", g: "Bright", hex: "#F6424B", pms: "PMS 2035", cmyk: "0 97 100 3", rgb: "246 66 75" },
  bblue:  { n: "Bright Blue", g: "Bright", hex: "#00A3E1", pms: "PMS 2191", cmyk: "82 11 0 0", rgb: "0 163 225" },
  borange:{ n: "Bright Orange", g: "Bright", hex: "#FF7F41", pms: "PMS 164", cmyk: "0 59 80 0", rgb: "255 127 65" },
  bcream: { n: "Bright Cream", g: "Bright", hex: "#E7DCAF", pms: "PMS 7500", cmyk: "3 4 27 2", rgb: "231 220 175" },
  bgreen: { n: "Bright Green", g: "Bright", hex: "#1FE78F", pms: "PMS 2412", cmyk: "48 0 45 0", rgb: "31 231 143" },
};
const hex = k => C[k].hex;
const lum = hx => { const v = [1, 3, 5].map(i => parseInt(hx.slice(i, i + 2), 16) / 255).map(c => c <= .03928 ? c / 12.92 : Math.pow((c + .055) / 1.055, 2.4)); return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]; };
const contrast = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + .05) / (Math.min(x, y) + .05); };
const onColor = hx => contrast(hx, C.petrol.hex) > contrast(hx, C.cream.hex) ? C.petrol.hex : C.cream.hex;

const PHOTOS = [
  { src: "gl/p51-4.webp", g: "Natural", cap: "Natural light, conference room" },
  { src: "gl/p51-2.webp", g: "Authentic", cap: "Authentic, people at ease" },
  { src: "gl/p51-3.webp", g: "Balanced", cap: "Balanced, essential and reduced" },
  { src: "gl/p52-3.webp", g: "Spaces", cap: "Spaces, a frontal view" },
  { src: "gl/p52-5.webp", g: "Spaces", cap: "Spaces, natural colors and textures" },
  { src: "gl/p53-1.webp", g: "People", cap: "People, a stolen moment" },
  { src: "gl/p53-5.webp", g: "People", cap: "People, relaxed and in focus" },
  { src: "gl/p54-1.webp", g: "Product: Narrative", cap: "Product, materiality" },
  { src: "gl/p54-4.webp", g: "Product: Narrative", cap: "Product, foreground and background" },
  { src: "gl/p55-1.webp", g: "Product: White Sweep", cap: "Product, white sweep", sweep: 1 },
  { src: "gl/p57-3.webp", g: "Sub-Brands and Partners", cap: "From the Haworth family of brands" },
  { src: "gl/p57-7.webp", g: "Sub-Brands and Partners", cap: "From the Haworth family of brands" },
];
const PHOTO_G = {
  "Natural": ["Light changes the mood; shadows and variation reflect human presence", "Use natural light as much as possible", "Otherwise soft lighting, such as a softbox"],
  "Authentic": ["Use spaces and people we aspire to", "Work with photography partners who show quality work", "Avoid overly retouched or staged images"],
  "Balanced": ["Spaces and furniture are essential and reduced", "Reduce clutter and complexity"],
  "Spaces": ["Respect natural colors and textures", "Avoid distorted lenses and forced angles", "Frontal views usually flatter a space most", "Avoid overheads unless showing an entire space"],
  "People": ["Steal the moment rather than pose it", "Shoot as if making a film: framing and narrative in every shot", "Make people look relaxed, the focal point over the product"],
  "Product: Narrative": ["Play with foreground and background", "Don’t over-stress the depth of field", "Shoot at eye level", "Show the details that give a sense of materiality"],
  "Product: White Sweep": ["Center the product in the frame", "Essential angles: front, back, 90° side; 45° for hidden features", "Even light, no cast shadows, white with no horizon line"],
  "Sub-Brands and Partners": ["Look for natural light, authenticity and a graphic composition", "Hold partner imagery to the same standard as our own"],
};
const ILLUS = [
  { src: "gl/p60-1.webp", ar: 1.43, s: "Sketch", c: "Textured sketch", d: "Visualizes our design services for customers’ projects and spaces, from a template the interior design team can apply." },
  { src: "gl/p60-2.webp", ar: 1.43, s: "Sketch", c: "Textured sketch", d: "Collage techniques with a hand-drawn look. Avoid filters or strokes that reveal the software." },
  { src: "gl/lineart.webp", ar: 1.31, s: "Sketch", c: "Line art sketch", d: "Precise, in perspective, with size and construction details true to reality." },
  { src: "gl/p61-6.webp", ar: .8, s: "Narrative", c: "Collage", d: "Visual storytelling with a human touch: collage and gestural lines in a reduced palette, aligning the brand with journalism." },
  { src: "gl/p61-4.webp", ar: 1.41, s: "Narrative", c: "Collage", d: "Commissioned for campaigns and events, ideally as a collaboration between several illustrators." },
  { src: "gl/p61-1.webp", ar: 1, s: "Narrative", c: "Collage", d: "Collage, hand drawing and a reduced palette make a narrative style unique to Haworth." },
  { src: "gl/p61-7.webp", ar: 1.41, s: "Narrative", c: "Line art, Timo Kuilder", d: "Line art takes the same storytelling into a single gestural line." },
  { src: "gl/p61-2.webp", ar: .72, s: "Narrative", c: "Line art, Lennard Kok", d: "For special events, skilled illustrators may be commissioned for a unique look and feel." },
  { src: "gl/p61-5.webp", ar: 1.5, s: "Narrative", c: "Line art, Jonathan Calugi", d: "A human touch through gestural lines." },
  { src: "gl/p62-2.webp", ar: .76, s: "Abstract", c: "Noémie Cédille", d: "Design and art sensitivity in abstract compositions of color, shape and texture, preferably used as a background." },
  { src: "gl/p62-1.webp", ar: .75, s: "Abstract", c: "John Zabawa", d: "For invites and expressive applications when content-related illustration or photography isn’t available." },
  { src: "gl/p62-3.webp", ar: .76, s: "Abstract", c: "Ana Montiel", d: "Use the existing palette to reflect the identity and stay consistent over time." },
  { src: "gl/infographic.webp", ar: 1.32, s: "Infographics", c: "Haworth Creative Studio", d: "Bold messaging and graphics using the entire page, a mix of muted and accent colors. Use well-made infographics at a large scale." },
  { src: "gl/infographic-2.webp", ar: 1.38, s: "Infographics", c: "Haworth Creative Studio", d: "Visual support in documents, publications and presentations, never a stand-alone illustration." },
];
const ICONS = [["man","Man"],["woman","Woman"],["sitting","Sitting"],["in-motion","In motion"],["fern-front","Fern chair, front"],["fern-side","Fern chair, 90° side"],["furniture","Furniture application",1],
  ["profile","Profile"],["profile-man","Profile, man"],["profile-woman","Profile, woman"],["profile-focus","Profile, focus"],["profile-creative","Profile, creative thinking"],["profile-creative-2","Profile, creative thinking"],["profile-divergent","Profile, divergent"],["profile-convergent","Profile, convergent"],
  ["engaged","Engaged employee"],["disengaged","Disengaged employee"],["focus","Focus"],["restore","Restore"],["well-being","Well-being"],["ideas","Innovation and ideas"],["global","Global"],["network","Technology and network"],
  ["group","Group of people",1],["collaboration","Collaboration",1],["building","Building"],["trees","Trees"],["city","Buildings and trees"]];
const iconUrl = n => `url(gl/icons/${n}.png)`;
const APPS = [
  { src: "gl/p112-1.webp", g: "Website", ar: 1.83 },
  { src: "gl/p112-3.webp", g: "Website", ar: 1.43 },
  { src: "gl/p112-4.webp", g: "Website", ar: 1.43 },
  { src: "gl/p113-1.webp", g: "Social", ar: .73 },
  { src: "gl/p113-2.webp", g: "Social", ar: .52 },
  { src: "gl/p113-3.webp", g: "Social", ar: .52 },
  { src: "gl/p113-4.webp", g: "Social", ar: .52 },
  { src: AS + "drop01-1200.webp", g: "Invite", ar: 1.33 },
  { src: AS + "drop04-1200.webp", g: "Product Sheet", ar: 1.33 },
  { src: AS + "b066-931.webp", g: "White Paper", ar: .77 },
  { src: "gl/p110-1.webp", g: "Premium Products", ar: 1.08 },
  { src: "gl/p110-2.webp", g: "Premium Products", ar: 1.1 },
  { src: "gl/p110-4.webp", g: "Premium Products", ar: .48 },
  { src: "gl/p110-5.webp", g: "Premium Products", ar: 1 },
  { src: "gl/p110-6.webp", g: "Premium Products", ar: .48 },
];
const APP_G = {
  "Website": "Homepage as the central portal for brand stories. Photography, video and color convey an elevated sense of Design Intelligence.",
  "Social": "People have less time to read and more competing messages, so social is more immediate and expressive in color, photography and illustration.",
  "Invite": "Printed invites capture attention through color, imagery and headlines: text and color block, half image, or full bleed.",
  "Product Sheet": "Complements the website as a download: product in use with a succinct summary of features, on the modular grid.",
  "White Paper": "Shows our depth of research, distilling complex ideas into findings with an editorial approach.",
  "Premium Products": "Meaningful, memorable, a personal connection with the receiver. The logotype embossed or embroidered, or applied as a surface treatment.",
};

// Haworth's own photography, art directed for the brand (kept apart from the reference images above)
const SHOOT = [
  { src: AS + "b065-1-927.webp", ar: .99, cap: "Apartamento Studios, art direction", rot: -7, dy: 18 },
  { src: AS + "b064-2-782.webp", ar: .67, cap: "New York headquarters, art direction", rot: 2, dy: -10 },
  { src: AS + "b065-2-891.webp", ar: .79, cap: "Apartamento Studios, art direction", rot: 8, dy: 12 },
];

/* ---------------- cursor and trail ---------------- */
const cursor = $(".cursor"), trail = $(".trail path");
let mx = innerWidth / 2, my = innerHeight / 2, cx = mx, cy = my;
const pts = [];
if (FINE) {
  document.documentElement.classList.add("has-cursor");
  addEventListener("pointermove", e => {
    mx = e.clientX; my = e.clientY; cursor.classList.add("is-on");
    const t = e.target;
    cursor.classList.toggle("is-hover", !!t.closest("a,button,input,label,[contenteditable],.fi,.cc,.bc,.fl,.rb,.dont-t,.ic,.dial-track,.combo"));
    cursor.classList.toggle("is-dark", !!t.closest(".lab-stage,.tester,.sheet,.check-h,.bc-b,.dont-t,.fam[aria-pressed=true]"));
  }, { passive: true });
  document.addEventListener("pointerleave", () => cursor.classList.remove("is-on"));
}
function tickCursor() {
  cx = lerp(cx, mx, RM ? 1 : .32); cy = lerp(cy, my, RM ? 1 : .32);
  cursor.style.transform = `translate3d(${cx}px,${cy}px,0)`;
  pts.push([cx, cy]); if (pts.length > 16) pts.shift();
  let d = "";
  if (!RM && pts.length > 2) {
    d = `M${pts[0][0]},${pts[0][1]}`;
    for (let i = 1; i < pts.length - 1; i++) { const [x, y] = pts[i], [x2, y2] = pts[i + 1]; d += ` Q${x},${y} ${(x + x2) / 2},${(y + y2) / 2}`; }
  }
  trail.setAttribute("d", d);
}

/* ---------------- top bar: dropdowns, menu, links ---------------- */
$$(".dd").forEach(dd => {
  const b = $(".dd-b", dd);
  const set = on => { $$(".dd.is-open").forEach(o => { if (o !== dd) { o.classList.remove("is-open"); $(".dd-b", o).setAttribute("aria-expanded", "false"); } }); dd.classList.toggle("is-open", on); b.setAttribute("aria-expanded", on); };
  b.addEventListener("click", e => { e.stopPropagation(); set(!dd.classList.contains("is-open")); });
  if (FINE) { dd.addEventListener("pointerenter", () => set(true)); dd.addEventListener("pointerleave", () => set(false)); }
});
document.addEventListener("click", () => $$(".dd.is-open").forEach(o => { o.classList.remove("is-open"); $(".dd-b", o).setAttribute("aria-expanded", "false"); }));
const burger = $(".bar-burger");
burger.addEventListener("click", () => { const on = !document.body.classList.contains("menu-open"); document.body.classList.toggle("menu-open", on); burger.setAttribute("aria-expanded", on); });
document.addEventListener("click", e => {
  const a = e.target.closest('a[href^="#"]'); if (!a) return;
  const t = document.getElementById(a.getAttribute("href").slice(1)); if (!t) return;
  e.preventDefault();
  document.body.classList.remove("menu-open"); burger.setAttribute("aria-expanded", "false");
  const sub = a.dataset.sub && document.getElementById(a.dataset.sub);
  scrollTo({ top: t.getBoundingClientRect().top + scrollY + (sub ? t.offsetHeight * .4 : 0), behavior: RM ? "auto" : "smooth" });
});
addEventListener("keydown", e => { if (e.key === "Escape") { document.body.classList.remove("menu-open"); closeGrid(); } });

/* ---------------- scroll scenes ---------------- */
const scenes = {};
const toStep = (sec, j, n) => { const top = sec.getBoundingClientRect().top + scrollY, run = sec.offsetHeight - innerHeight; scrollTo({ top: top + run * (n > 1 ? j / (n - 1) : 0) + 2, behavior: RM ? "auto" : "smooth" }); };
function scene(id, opts) {
  const el = document.getElementById(id); if (!el) return;
  const s = { el, p: 0, raw: 0, vis: false, ...opts };
  scenes[id] = s; s.init && s.init(s); return s;
}
function tickScenes() {
  const vh = innerHeight;
  for (const id in scenes) {
    const s = scenes[id], r = s.el.getBoundingClientRect();
    s.vis = r.bottom > -vh * .2 && r.top < vh * 1.2;
    if (!s.vis) continue;
    const run = Math.max(1, s.el.offsetHeight - vh);
    s.raw = clamp(-r.top / run);
    const np = RM ? s.raw : lerp(s.p, s.raw, .11);
    if (Math.abs(np - s.p) > .00005 || !s.drawn) { s.p = Math.abs(np - s.raw) < .0002 ? s.raw : np; s.update && s.update(s.p, s); s.drawn = true; }
    s.always && s.always(s);
  }
}
const swap = (els, fill) => {
  els.forEach(e => e.classList.add("is-swap"));
  clearTimeout(els[0]._t);
  els[0]._t = setTimeout(() => { fill(); els.forEach(e => e.classList.remove("is-swap")); }, 260);
};

/* ---------------- 00 opening field ---------------- */
const FIELD = [
  { img: AS + "b064-2-600.webp", ar: .67, to: "shoot", l: "Photography, New York headquarters" }, { img: AS + "b068-2-600.webp", ar: .71, to: "use", l: "Invite, Hall of Fame Awards" },
  { tile: "wm", bg: "red", fg: "gray", to: "story", l: "Logotype, corporate" }, { icon: "fern-front", bg: "bblue", fg: "petrol", to: "icons", l: "Icon, Fern chair" },
  { img: "gl/p113-1.webp", ar: .73, to: "use", l: "Social, NeoCon ’19" }, { sw: "petrol", to: "color", l: "Petrol Black" },
  { img: AS + "b065-1-600.webp", ar: .99, to: "shoot", l: "Photography, Apartamento Studios" }, { aa: "xc", bg: "gray", fg: "petrol", to: "type", l: "Founders Grotesk Bold XCnd" },
  { img: AS + "b066-600.webp", ar: .77, to: "use", l: "White paper" }, { word: "Come Together", bg: "bgreen", fg: "dgreen", to: "voice", l: "Voice, warm" },
  { img: "gl/p110-1.webp", ar: 1.08, to: "use", l: "Premium products" }, { sw: "borange", to: "color", l: "Bright Orange" },
  { icon: "ideas", bg: "dgreen", fg: "bgreen", to: "icons", l: "Icon, ideas" }, { img: AS + "a059-600.webp", ar: 1.73, to: "use", l: "Haworth.com homepage" },
  { tile: "old", to: "story", l: "Logotype, 1976" }, { img: "gl/p113-3.webp", ar: .52, to: "use", l: "Social, event story" },
  { aa: "pl", bg: "bcream", fg: "petrol", to: "type", l: "Plantin MT Pro" }, { img: AS + "b065-2-600.webp", ar: .79, to: "shoot", l: "Photography, Apartamento Studios" },
  { tile: "wm", bg: "dblue", fg: "bblue", to: "story", l: "Logotype, expressive" }, { img: "gl/p113-2.webp", ar: .52, to: "use", l: "Social, story" },
  { sw: "bgreen", to: "color", l: "Bright Green" }, { img: AS + "drop04-600.webp", ar: .77, to: "use", l: "Product sheet" },
  { icon: "collaboration", bg: "cream", fg: "petrol", to: "icons", l: "Icon, collaboration", wide: 1 }, { img: "gl/p110-2.webp", ar: 1.1, to: "use", l: "Premium products, tag" },
  { img: "gl/p112-1.webp", ar: 1.83, to: "use", l: "Haworth.com" }, { tile: "wm", bg: "cream", fg: "petrol", to: "logo", l: "Logotype, standard" },
  { img: "gl/p113-4.webp", ar: .52, to: "use", l: "Social, Orgatec" }, { icon: "global", bg: "terra", fg: "bcream", to: "icons", l: "Icon, global" },
  { img: "gl/p112-3.webp", ar: 1.43, to: "use", l: "Haworth.com, workplace story" }, { sw: "cream", to: "color", l: "Cream Tint" },
  { img: "gl/p110-6.webp", ar: .48, to: "use", l: "Premium products" }, { word: "See What’s Next", bg: "dblue", fg: "bcream", to: "voice", l: "Voice, confident" },
  { img: "gl/p110-5.webp", ar: 1, to: "use", l: "Premium products, embossed" }, { icon: "well-being", bg: "dred", fg: "borange", to: "icons", l: "Icon, well-being" },
];
function fieldItem(f) {
  const el = h("button", "fi"); el.type = "button"; el.dataset.to = f.to; el.setAttribute("aria-label", f.l);
  let inner = "", w = 150, ht = 150;
  if (f.img) { w = f.ar >= 1 ? 190 : 140; ht = w / f.ar; inner = `<img src="${f.img}" alt="" decoding="async" draggable="false">`; }
  else if (f.tile === "wm") { w = 200; ht = 132; inner = `<div class="fi-tile" style="background:${hex(f.bg)};color:${hex(f.fg)};width:100%;height:100%">${WM("fi-wm")}</div>`; }
  else if (f.tile === "old") { w = 200; ht = 132; inner = `<div class="fi-tile" style="background:#fff;width:100%;height:100%"><img src="gl/logo-1976.webp" alt="" style="width:76%;height:auto;object-fit:contain;mix-blend-mode:multiply"></div>`; }
  else if (f.icon) { w = f.wide ? 230 : 130; ht = 130; inner = `<div class="fi-tile" style="background:${hex(f.bg)};color:${hex(f.fg)};width:100%;height:100%"><i class="fi-icon" style="--m:${iconUrl(f.icon)}"></i></div>`; }
  else if (f.sw) { w = 120; ht = 150; const c = C[f.sw]; inner = `<div class="fi-tile fi-sw" style="background:${c.hex};color:${onColor(c.hex)};width:100%;height:100%"><b style="font-weight:500">${c.n}</b>${c.hex}</div>`; }
  else if (f.aa) { w = 140; ht = 140; inner = `<div class="fi-tile" style="background:${hex(f.bg)};color:${hex(f.fg)};width:100%;height:100%"><span class="fi-aa" style="font-family:${f.aa === "xc" ? "var(--head);font-weight:700" : "var(--serif)"}">Aa</span></div>`; }
  else if (f.word) { w = 170; ht = 170; inner = `<div class="fi-tile fi-word" style="background:${hex(f.bg)};color:${hex(f.fg)};width:100%;height:100%">${f.word.replace(" ", "<br>")}</div>`; }
  el.innerHTML = `<div class="fi-in" style="width:${w}px;height:${ht}px">${inner}</div><span class="fi-lab">${f.l}</span>`;
  el._w = w; el._h = ht; return el;
}
const field = { ox: 0, oy: 0, tx: 0, ty: 0, vx: 0, vy: 0, items: [], intro: 0, on: false };
function buildField() {
  const box = $(".field"); box.innerHTML = ""; field.items = [];
  const k = innerWidth < 700 ? .72 : 1;
  field.cw = 250 * k; field.ch = 240 * k;
  field.cols = Math.ceil(innerWidth / field.cw) + 2; field.rows = Math.ceil(innerHeight / field.ch) + 2;
  field.W = field.cols * field.cw; field.H = field.rows * field.ch;
  let n = 0, seed = 7;
  const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  for (let r = 0; r < field.rows; r++) for (let c = 0; c < field.cols; c++) {
    const f = FIELD[(n * 7 + r * 3) % FIELD.length]; n++;
    const el = fieldItem(f); box.appendChild(el);
    el.style.width = el._w * k + "px";
    el.firstChild.style.width = el._w * k + "px"; el.firstChild.style.height = el._h * k + "px";
    const it = { el, bx: c * field.cw + (field.cw - el._w * k) / 2 + (rnd() - .5) * 46 * k, by: r * field.ch + (field.ch - el._h * k) / 2 + (rnd() - .5) * 40 * k };
    field.items.push(it);
  }
}
function drawField() {
  const { W, H, cw, ch } = field, cxm = innerWidth / 2, cym = innerHeight / 2;
  for (const it of field.items) {
    const x = ((it.bx + field.ox) % W + W) % W - cw, y = ((it.by + field.oy) % H + H) % H - ch;
    let s = 1, o = 1;
    if (field.intro < 1) {
      const dist = Math.hypot(x + 80 - cxm, y + 80 - cym) / Math.hypot(cxm, cym);
      const t = clamp((field.intro * 1.6 - dist * .6));
      s = lerp(.4, 1, ease(t)); o = t;
    }
    it.el.style.transform = `translate3d(${x}px,${y}px,0) scale(${s})`;
    it.el.style.opacity = o;
  }
}
(function fieldInput() {
  const box = $(".field"); let down = null, moved = 0;
  box.addEventListener("pointerdown", e => { down = { x: e.clientX, y: e.clientY, ox: field.tx, oy: field.ty, t: performance.now() }; moved = 0; field.vx = field.vy = 0; box.setPointerCapture(e.pointerId); });
  box.addEventListener("pointermove", e => {
    if (!down) return;
    const dx = e.clientX - down.x, dy = e.clientY - down.y; moved = Math.max(moved, Math.hypot(dx, dy));
    const ntx = down.ox + dx, nty = down.oy + dy;
    field.vx = ntx - field.tx; field.vy = nty - field.ty; field.tx = ntx; field.ty = nty;
    if (moved > 5) { box.classList.add("is-drag"); cursor.classList.add("is-drag"); }
  });
  const up = e => {
    if (!down) return;
    if (moved < 6) { const b = document.elementFromPoint(e.clientX, e.clientY)?.closest(".fi"); if (b) { const t = document.getElementById(b.dataset.to); t && scrollTo({ top: t.getBoundingClientRect().top + scrollY, behavior: RM ? "auto" : "smooth" }); } }
    down = null; box.classList.remove("is-drag"); cursor.classList.remove("is-drag");
  };
  box.addEventListener("pointerup", up); box.addEventListener("pointercancel", up);
  box.addEventListener("keydown", e => {
    const k = { ArrowLeft: [60, 0], ArrowRight: [-60, 0], ArrowUp: [0, 60], ArrowDown: [0, -60] }[e.key];
    if (k) { field.tx += k[0]; field.ty += k[1]; e.preventDefault(); }
    if (e.key === "Enter") { const b = document.activeElement.closest?.(".fi"); b && b.click(); }
  });
  box.addEventListener("click", e => { if (e.detail === 0) { const b = e.target.closest(".fi"); if (b) { const t = document.getElementById(b.dataset.to); t && t.scrollIntoView({ behavior: "smooth" }); } } });
})();
function tickField() {
  const r = $("#top").getBoundingClientRect(); if (r.bottom < 0) return;
  if (!RM && !$(".field").classList.contains("is-drag")) { field.tx += field.vx -= field.vx * .06; field.ty += field.vy -= field.vy * .06; field.tx -= .22; field.ty -= .1; }
  field.ox = lerp(field.ox, field.tx, RM ? 1 : .14); field.oy = lerp(field.oy, field.ty, RM ? 1 : .14);
  if (field.on && field.intro < 1) field.intro = Math.min(1, field.intro + (RM ? 1 : .012));
  drawField();
}

/* ---------------- loader ---------------- */
function runLoader() {
  const tile = $(".loader-tile"), num = $(".loader-n"), L = $(".loader");
  const srcs = [AS + "b064-2-600.webp", "gl/p113-1.webp", AS + "b065-1-600.webp", AS + "a059-600.webp", AS + "b068-2-600.webp", "gl/p113-3.webp", AS + "b065-2-600.webp", AS + "b066-600.webp", "gl/p110-1.webp", "gl/p113-4.webp"];
  let loaded = 0, i = 0, shown = 0; const t0 = performance.now();
  srcs.forEach(s => { const im = new Image(); im.onload = im.onerror = () => loaded++; im.src = s; });
  const step = () => {
    const el = performance.now() - t0, target = Math.min(100, Math.round(Math.min(loaded / srcs.length, el / 1600) * 100));
    shown += Math.ceil((target - shown) * .25); num.textContent = shown;
    if (el > i * 120) { tile.style.backgroundImage = `url(${srcs[i % srcs.length]})`; i++; }
    if ((shown >= 100 && el > (RM ? 200 : 1500)) || el > 3500) {
      tile.style.backgroundImage = "none"; tile.style.background = C.petrol.hex;
      tile.innerHTML = `<svg viewBox="0 0 409.6 49.51" style="width:76%;margin:0 12%;height:100%;color:${C.cream.hex}"><use href="#wm"/></svg>`;
      setTimeout(() => { L.classList.add("is-out"); document.body.classList.remove("is-loading"); document.body.classList.add("is-ready"); field.on = true; }, RM ? 0 : 380);
      return;
    }
    requestAnimationFrame(step);
  };
  step();
}

/* ---------------- 01 idea dial ---------------- */
scene("idea", {
  init(s) {
    s.dial = $(".dial", s.el); s.track = $(".dial-track", s.el); s.read = $(".dial-read", s.el);
    s.chips = $$(".persona-row span", s.el); s.manual = null; s.v = .5;
    const setFrom = x => { const r = $(".dial-rail", s.el).getBoundingClientRect(); s.manual = { v: clamp((x - r.left) / r.width, .02, .98), at: s.raw }; };
    let drag = false;
    s.track.addEventListener("pointerdown", e => { drag = true; s.track.setPointerCapture(e.pointerId); setFrom(e.clientX); });
    s.track.addEventListener("pointermove", e => drag && setFrom(e.clientX));
    s.track.addEventListener("pointerup", () => drag = false);
    s.track.addEventListener("keydown", e => { const d = { ArrowLeft: -.05, ArrowRight: .05 }[e.key]; if (d) { s.manual = { v: clamp((s.manual ? s.manual.v : s.v) + d, .02, .98), at: s.raw }; e.preventDefault(); } });
  },
  update(p, s) {
    if (s.manual && Math.abs(s.raw - s.manual.at) > .12) s.manual = null;
    const auto = .5 + .4 * Math.sin(p * Math.PI * 2.2);
    s.v = s.manual ? lerp(s.v, s.manual.v, .3) : auto;
    s.dial.style.setProperty("--v", s.v.toFixed(4)); s.dial.style.setProperty("--fl", Math.min(s.v, .5).toFixed(4)); s.dial.style.setProperty("--fw", Math.abs(s.v - .5).toFixed(4));
    s.track.setAttribute("aria-valuenow", Math.round(s.v * 100));
    const v = s.v, txt = v < .36 ? "Dialed toward Design: creative, holistic, intuitive, considered" : v > .64 ? "Dialed toward Intelligence: actionable, insightful, clear, rigorous" : "In balance, Design Intelligence is greater than the sum of its parts";
    if (s.read.textContent !== txt) s.read.textContent = txt;
    const on = Math.floor(p * 15.99) % 8;
    s.chips.forEach((c, i) => c.classList.toggle("is-on", i === on));
  },
  always(s) { if (s.manual) this.update(s.p, s); },
});

/* ---------------- 03 story rolodex ---------------- */
const ROLO = [
  { k: "1976", old: "gl/logo-1976.webp", bg: "#ffffff", fg: C.petrol.hex, h: "Our Brand Evolution", p: "The logotype has evolved organically over time, showing the shift from a furniture manufacturer to a premium solutions provider." },
  { k: "1988–2004", old: "gl/logo-1988.webp", bg: "#ffffff", fg: C.petrol.hex, h: "Our Brand Evolution", p: "The logotype has evolved organically over time, showing the shift from a furniture manufacturer to a premium solutions provider." },
  { k: "2004–2018", old: "gl/logo-2004.webp", bg: "#ffffff", fg: C.petrol.hex, h: "Our Brand Evolution", p: "The logotype has evolved organically over time, showing the shift from a furniture manufacturer to a premium solutions provider." },
  { k: "2019", bg: C.gray.hex, fg: C.petrol.hex, u: "Petrol Black on Gray Tint", h: "Our Logo", p: "The wordmark evolved the previous logo to be more legible across a range of applications and easier to use. It stands out in the global landscape of commercial interiors." },
  { k: "Corporate", bg: "#ffffff", fg: C.red.hex, u: "Bright Red on white", b: "Business cards, stationery, ID and name badges", h: "Logo Color: Corporate", p: "Signature pieces and heritage. The red logo is used in corporate communication where the main content is information about Haworth." },
  { k: "Corporate", bg: C.red.hex, fg: C.gray.hex, u: "Gray Tint on Bright Red", b: "The business card background", h: "Logo Color: Corporate", p: "Bright Red is an accent, a logo or a small callout. It is also the background of the business card." },
  { k: "Standard", bg: C.cream.hex, fg: C.petrol.hex, u: "Petrol Black on Cream Tint", b: "Marketing collateral, presentations, white papers, website", h: "Logo Color: Standard", p: "The large majority of uses. Petrol Black or the knock-out neutral logo, when the subject is products or activities, or the logo sits with photography or illustration." },
  { k: "Standard", bg: C.petrol.hex, fg: C.cream.hex, u: "Knock-out Cream Tint on Petrol Black", b: "With photography and illustration", h: "Logo Color: Standard", p: "The large majority of uses. Petrol Black or the knock-out neutral logo, when the subject is products or activities, or the logo sits with photography or illustration." },
  { k: "Expressive", bg: C.dblue.hex, fg: C.bblue.hex, u: "Bright Blue on Dark Blue", b: "Fairs, special events, social media", h: "Logo Color: Expressive", p: "For items that need more flexibility and expression in their identity. Any color in the Haworth palette can be selectively applied to the logo." },
  { k: "Expressive", bg: C.dgreen.hex, fg: C.bgreen.hex, u: "Bright Green on Dark Green", b: "Fairs, special events, social media", h: "Logo Color: Expressive", p: "For items that need more flexibility and expression in their identity. Any color in the Haworth palette can be selectively applied to the logo." },
  { k: "Expressive", bg: C.dred.hex, fg: C.borange.hex, u: "Bright Orange on Dark Red", b: "Fairs, special events, social media", h: "Logo Color: Expressive", p: "For items that need more flexibility and expression in their identity. Any color in the Haworth palette can be selectively applied to the logo." },
  { k: "Expressive", bg: C.terra.hex, fg: C.bcream.hex, u: "Bright Cream on Dark Terracotta", b: "Fairs, special events, social media", h: "Logo Color: Expressive", p: "For items that need more flexibility and expression in their identity. Any color in the Haworth palette can be selectively applied to the logo." },
];
scene("story", {
  init(s) {
    s.box = $(".rolo", s.el); s.n = $(".rolo-n", s.el); s.dh = $(".desc-h", s.el); s.dp = $(".desc-p", s.el); s.cur = -1;
    s.tiles = ROLO.map((t, i) => {
      const el = h("div", "rt"); el.style.background = t.bg; el.style.color = t.fg;
      el.innerHTML = (t.old ? `<img class="rt-old" src="${t.old}" alt="Haworth logotype, ${t.k}" loading="lazy">` : WM("rt-wm")) +
        `<span class="rt-k">${t.k}</span>${t.u ? `<span class="rt-u">${t.u}</span>` : ""}${t.b ? `<span class="rt-b">${t.b}</span>` : ""}`;
      if (t.old) el.style.color = C.petrol.hex;
      s.box.appendChild(el); return el;
    });
  },
  update(p, s) {
    const n = ROLO.length, idx = easeIO(p) * (n - 1) * 1.0;
    s.tiles.forEach((el, i) => {
      const d = i - idx;
      let tf, o = 1;
      if (d >= 0) {
        const dd = Math.min(d, 7);
        tf = `translate3d(0,${-dd * 5.2}%,${-dd * 90}px) rotateX(${dd * 2.5}deg)`;
        o = d > 6 ? 0 : 1 - Math.max(0, d - 4) * .45;
      } else {
        const t = Math.min(1, -d);
        tf = `translate3d(0,${t * 26}%,${t * 60}px) rotateX(${-t * 96}deg)`;
        o = 1 - clamp((t - .55) / .35);
      }
      el.style.transform = tf; el.style.opacity = o; el.style.zIndex = 200 - Math.round(d * 10);
      el.style.visibility = o <= 0 ? "hidden" : "visible";
      el.style.filter = d > 0 ? `brightness(${1 - Math.min(d, 6) * .07})` : "none";
    });
    const cur = clamp(Math.round(idx), 0, n - 1);
    if (cur !== s.cur) {
      const t = ROLO[cur], first = s.cur < 0; s.cur = cur;
      s.n.textContent = `${String(cur + 1).padStart(2, "0")} / ${n}`;
      const fill = () => { s.dh.textContent = t.h; s.dp.textContent = t.p; };
      if (first) fill();
      else if (s.dh.textContent === t.h) { if (s.dp.textContent !== t.p) swap([s.dp], () => s.dp.textContent = t.p); }
      else swap([s.dh, s.dp], fill);
    }
  },
});

/* ---------------- 04 logo lab and don'ts ---------------- */
(() => {
  const NOTES = {
    clear: "Allow at least twice the height of the logotype (2X) as clear space on all sides, free of other graphics and typography.",
    min: "Files come in the standard size (12 pt) and the minimum size. Most applications use the standard size; the minimum is for stated exceptions.",
    place: "The logotype is a visual anchor: always toward the top and left-aligned, in print and in digital. Margins follow the X logic, 1X, 2X or 3X by scale.",
    sub: "Sub-brands use the Haworth logotype followed by a descriptor in Plantin, on the same baseline and at the same height as the master brand. No trademark symbol on the sub-brand.",
    tm: "The registered trademark is used with the logo at least once in each application: at first or most prominent use, or in the footer with the legal text. When in doubt, over-mark.",
  };
  const stage = $(".lab-stage"), note = $(".lab-note"), sub = $(".lab-sub");
  note.textContent = NOTES.clear;
  $$(".lab-tabs button").forEach(b => b.addEventListener("click", () => {
    $$(".lab-tabs button").forEach(x => x.setAttribute("aria-selected", x === b));
    stage.dataset.mode = b.dataset.mode; note.textContent = NOTES[b.dataset.mode];
  }));
  setInterval(() => { if (stage.dataset.mode === "sub") sub.classList.toggle("is-alt"); }, 2200);

  const D = [
    ["Do not stretch the logotype", "transform:scaleX(1.5) scaleY(.7)"],
    ["Do not rotate, invert, spin or angle the logotype", "transform:rotate(-14deg)"],
    ["Do not outline the logotype", "", "outline"],
    ["Do not use drop shadows on the logotype", "filter:drop-shadow(5px 6px 0 rgba(54,61,77,.35))"],
    ["Do not use gradients in the logotype", "", "grad"],
    ["Do not enclose the logotype in a shape", "border:2px solid currentColor;padding:5% 6%;width:72%;aspect-ratio:auto"],
    ["Do not use colors outside of the Haworth palette", "color:#A45BD8"],
    ["Do not cut off the logotype", "transform:translateX(46%)"],
    ["Do not fade into the background with type on top", "opacity:.32", "fade"],
    ["Do not type the logotype", "", "typed"],
    ["Don’t use more than one logo per surface", "", "two"],
    ["Avoid a background that makes the logo illegible", "", "busy"],
  ];
  const ul = $(".donts");
  D.forEach(([t, css, kind]) => {
    const li = h("li", "dont");
    let w = `<div class="dont-w" style="${css}">${WM()}</div>`;
    if (kind === "outline") w = `<div class="dont-w">${WM().replace("<svg", '<svg style="fill:none;stroke:currentColor;stroke-width:1.1px"')}</div>`;
    if (kind === "grad") w = `<div class="dont-w">${WM().replace("<svg", '<svg style="fill:url(#bad-grad)"')}</div>`;
    if (kind === "typed") w = `<div class="dont-w" style="font:700 clamp(18px,2vw,30px)/1 Arial,sans-serif;letter-spacing:.06em">${WM().replace("<svg", '<svg style="display:none"')}<span class="dont-o" style="font:inherit">HAWORTH</span></div>`;
    li.innerHTML = `<div class="dont-t" tabindex="0" role="button" aria-label="${t}, show the correct use">${w}${kind === "fade" ? '<span class="dont-o" style="font:700 clamp(22px,2.4vw,34px)/1 var(--head)">Organic Workspace</span>' : ""}${kind === "two" ? `<span class="dont-o" style="align-content:end;padding-bottom:12%"><svg style="width:30%;aspect-ratio:409.6/49.51"><use href="#wm"/></svg></span>` : ""}<i class="dont-x"></i></div><p>${t}</p>`;
    if (kind === "busy") $(".dont-t", li).style.cssText = "background:url(gl/p52-5.webp) center/cover;color:#d9d6cf";
    if (kind === "typed") { const ws = $(".dont-w svg", li); const o = $(".dont-o", li); $(".dont-t", li).addEventListener("pointerenter", () => { ws.style.display = "block"; o.style.opacity = 0; }); $(".dont-t", li).addEventListener("pointerleave", () => { ws.style.display = "none"; o.style.opacity = 1; }); }
    const tt = $(".dont-t", li);
    tt.addEventListener("click", () => li.classList.toggle("is-fixed"));
    tt.addEventListener("keydown", e => { if (e.key === "Enter" || e.key === " ") { li.classList.toggle("is-fixed"); e.preventDefault(); } });
    if (kind === "busy") { tt.addEventListener("pointerenter", () => tt.style.background = C.gray.hex); tt.addEventListener("pointerleave", () => { if (!li.classList.contains("is-fixed")) tt.style.background = "url(gl/p52-5.webp) center/cover"; }); }
    ul.appendChild(li);
  });
})();

/* ---------------- 05 type tester ---------------- */
(() => {
  const S = [
    { id: "hl", f: "xc", n: "Headline", pt: 40, ld: 36, t: "Inspired Design", u: "Founders Grotesk Bold XCnd. Reserved for the most important item on the page. At most 24 characters a line, two lines." },
    { id: "lt", f: "fg", w: 500, n: "Large Title", pt: 22, ld: 24, t: "Leading a Culture of Well-Being", u: "Founders Grotesk Medium. Titles in publications and brochures, such as a customer story. At most 24 characters a line." },
    { id: "tt", f: "fg", w: 500, n: "Title", pt: 15, ld: 18, t: "Key Factors to Supporting Workplace Change", u: "Founders Grotesk Medium. Titles within copy, such as a white paper. At most 30 characters, on one line." },
    { id: "st", f: "fg", w: 400, n: "Standard Text", pt: 10, ld: 12, t: "Thursday, November 29, 4:30–7 pm. The Rose Club in the Plaza Hotel, 768 5th Avenue", u: "Founders Grotesk Regular. Technical body copy and pure information: when, where, how to get there." },
    { id: "sb", f: "fg", w: 400, n: "Subtext", pt: 8, ld: 10, t: "Haworth Showroom, New York. Captions, footnotes, running headers and copy within diagrams", u: "Founders Grotesk Regular. Captions, text in diagrams, running titles and short supportive copy." },
    { id: "pl", f: "pl", n: "Plantin Large", pt: 24, ld: 30, t: "We all have our own personal preferences for our ideal workspace", u: "Plantin MT Pro Regular. Pull quotes, quotes within copy and short paragraphs. Plantin is not used for headlines." },
    { id: "pm", f: "pl", n: "Plantin Medium", pt: 14, ld: 18, t: "Designing spaces for focus, rest and in-between activities builds work habits that lead to creativity.", u: "Plantin MT Pro Regular. Call outs and pull quotes." },
    { id: "ps", f: "pl", n: "Plantin Standard", pt: 9.65, ld: 12, t: "Workplace design shapes culture. Based on the science of human engineering, Zody was the first chair patented and designed for fully adjustable personal comfort, with an eye toward boardroom aesthetics and environmentally sensitive materials.", u: "Plantin MT Pro Regular. Body copy in messaging or long copy blocks over several pages. Not used for captions and subheads." },
  ];
  const FAM = { xc: "var(--head)", fg: "var(--sans)", pl: "var(--serif)" };
  const box = $(".styles"), t = $(".tester-t"), stage = $(".tester-stage"), spec = $(".tester-spec"), use = $(".tester-use");
  const rng = $(".track input"), out = $(".track output"), verdict = $(".track-v");
  let cur = S[0], edited = false;
  t.addEventListener("input", () => edited = true);
  S.forEach(s => {
    const b = h("button", "chip", s.n); b.type = "button"; b.setAttribute("role", "radio"); b.setAttribute("aria-checked", s === cur); b.dataset.id = s.id;
    b.addEventListener("click", () => pick(s)); box.appendChild(b);
  });
  const k = () => Math.min(innerWidth < 700 ? 1.5 : 3.6, (stage.clientWidth || 900) / 300);
  function pick(s, keep) {
    cur = s;
    $$(".chip", box).forEach(b => b.setAttribute("aria-checked", b.dataset.id === s.id));
    $$(".fam").forEach(f => f.setAttribute("aria-pressed", f.dataset.fam === s.f));
    if (!edited && !keep) t.textContent = s.t;
    apply();
  }
  function apply() {
    const s = cur, kk = k();
    t.style.fontFamily = FAM[s.f]; t.style.fontWeight = s.f === "xc" ? 700 : (s.w || 400);
    t.style.fontSize = s.pt * kk + "px"; t.style.lineHeight = s.ld * kk + "px";
    stage.style.setProperty("--lead", s.ld * kk + "px");
    stage.style.setProperty("--off", (parseFloat(getComputedStyle(stage).paddingTop) + s.ld * kk * .78) % (s.ld * kk) + "px");
    const tr = +rng.value; t.style.letterSpacing = tr / 1000 + "em";
    out.textContent = tr > 0 ? "+" + tr : tr;
    verdict.textContent = tr < -10 ? "Too tight" : tr > 10 ? "Too loose" : "Just right";
    verdict.classList.toggle("is-bad", Math.abs(tr) > 10);
    spec.textContent = `${s.n} · ${s.pt} pt on ${s.ld} pt leading · tracking ${tr}`;
    use.textContent = s.u + (Math.abs(tr) > 10 ? " Tracking stays between −10 and +10." : "");
  }
  rng.addEventListener("input", apply);
  $(".grid-t input", $(".tester")).addEventListener("change", e => $(".tester").classList.toggle("no-grid", !e.target.checked));
  $$(".fam").forEach(f => f.addEventListener("click", () => { edited = false; pick(S.find(s => s.f === f.dataset.fam)); }));
  addEventListener("resize", apply);
  document.fonts && document.fonts.ready.then(apply);
  pick(S[0]);
})();

/* ---------------- 06 colour deck ---------------- */
const DECK = ["gray", "cream", "petrol", "dred", "terra", "dgreen", "dblue", "red", "bblue", "borange", "bcream", "bgreen"];
const toast = (() => { const el = $(".toast"); let t; return msg => { el.textContent = msg; el.classList.add("is-on"); clearTimeout(t); t = setTimeout(() => el.classList.remove("is-on"), 1600); }; })();
const copy = txt => { (navigator.clipboard ? navigator.clipboard.writeText(txt) : Promise.reject()).then(() => toast(`Copied ${txt}`), () => toast(txt)); };
scene("color", {
  init(s) {
    s.box = $(".deck3", s.el); s.n = $(".deck-n", s.el); s.tilt = { x: 0, y: 0, tx: 0, ty: 0 };
    s.cards = DECK.map(key => {
      const c = C[key], el = h("button", "cc"); el.type = "button";
      el.style.background = c.hex; el.style.color = onColor(c.hex);
      el.setAttribute("aria-label", `${c.n}, ${c.hex}, copy`);
      el.innerHTML = `<div class="cc-top"><span class="cc-g">${c.g}</span><span class="cc-copy">Copy</span></div><div><p class="cc-n">${c.n}</p></div>
        <div class="cc-v"><span>PMS</span><span>${c.pms} U / C</span><span>CMYK</span><span>${c.cmyk}</span><span>RGB</span><span>${c.rgb}</span><span>HEX</span><span>${c.hex}</span></div>`;
      el.addEventListener("click", () => copy(c.hex));
      s.box.appendChild(el); return el;
    });
    s.el.addEventListener("pointermove", e => { s.tilt.tx = (e.clientX / innerWidth - .5) * 2; s.tilt.ty = (e.clientY / innerHeight - .5) * 2; });
    s.cur = -1;
  },
  update(p, s) {
    const n = DECK.length, idx = p * (n - 1), R = s.box.clientHeight * 2.3;
    s.tilt.x = lerp(s.tilt.x, s.tilt.tx, .08); s.tilt.y = lerp(s.tilt.y, s.tilt.ty, .08);
    s.cards.forEach((el, i) => {
      const d = i - idx, a = d * 27, f = 1 - Math.min(1, Math.abs(d));
      const tilt = f ? ` rotateY(${s.tilt.x * 10 * f}deg) rotateX(${-s.tilt.y * 8 * f}deg)` : "";
      el.style.transform = `translateZ(${-R}px) rotateX(${-a}deg) translateZ(${R}px) rotateZ(${-7 * f}deg)${tilt} scale(${.9 + .1 * f})`;
      const o = Math.abs(a) > 88 ? 0 : 1 - clamp((Math.abs(a) - 60) / 28);
      el.style.opacity = o; el.style.visibility = o <= 0 ? "hidden" : "visible";
      el.style.zIndex = 100 - Math.round(Math.abs(d) * 10);
      el.style.pointerEvents = Math.abs(d) < .5 ? "auto" : "none";
      el.tabIndex = Math.abs(d) < .5 ? 0 : -1;
    });
    const cur = Math.round(idx);
    if (cur !== s.cur) { s.cur = cur; s.n.textContent = `${C[DECK[cur]].n} · ${String(cur + 1).padStart(2, "0")} / ${n}`; }
  },
  always(s) { if (Math.abs(s.tilt.x - s.tilt.tx) > .002 || Math.abs(s.tilt.y - s.tilt.ty) > .002) this.update(s.p, s); },
});

/* ---------------- 07 colour formula ---------------- */
(() => {
  const G = { neutral: ["gray", "cream"], dark: ["petrol", "dred", "terra", "dgreen", "dblue"], bright: ["red", "bblue", "borange", "bcream", "bgreen"] };
  const MODES = {
    core: { d: "Core colors, essentially Haworth: one Neutral for the background, copy in Petrol Black, Bright Red as an accent such as the logo. Use them in corporate applications.", dark: ["petrol"], bright: ["red"] },
    standard: { d: "Standard colors, for applications about our products or activities, or where the logo sits with photography: Petrol Black and one Neutral, brights in moderation as small accents.", dark: ["petrol"], bright: G.bright.filter(b => b !== "red") },
    expressive: { d: "Expressive colors, for external applications such as social media and events: one Dark and one Bright for background or copy, Neutrals as accents. Never two Brights.", dark: G.dark, bright: G.bright },
  };
  const COMBOS = [["dblue", "bblue"], ["dgreen", "bgreen"], ["dred", "borange"], ["terra", "bcream"]];
  const st = { mode: "expressive", neutral: "cream", dark: "dblue", bright: "bblue" };
  const rows = {}; $$(".fx-row").forEach(r => rows[r.dataset.g] = $(".fx-chips", r));
  for (const g in G) G[g].forEach(k => {
    const b = h("button", "sw", `<i style="--c:${hex(k)}"></i>${C[k].n}`); b.type = "button"; b.dataset.k = k; b.setAttribute("role", "radio");
    b.addEventListener("click", () => { st[g] = k; render(); }); rows[g].appendChild(b);
  });
  const cb = $(".fx-combos>div");
  COMBOS.forEach(([d, b], i) => {
    const el = h("button", "combo", `<i style="--c:${hex(d)}"></i><i style="--c:${hex(b)}"></i>`); el.type = "button"; el.setAttribute("aria-label", `Combination ${i + 1}, ${C[d].n} and ${C[b].n}`);
    el.addEventListener("click", () => { Object.assign(st, { mode: "expressive", dark: d, bright: b }); render(); }); cb.appendChild(el);
  });
  $$(".fx-modes button").forEach(b => b.addEventListener("click", () => { st.mode = b.dataset.m; render(); }));
  const A = $(".inv-a"), B = $(".inv-b"), H = $(".inv-h"), F = $(".inv-f"), rules = $(".fx-rules");
  function render() {
    const m = MODES[st.mode];
    if (!m.dark.includes(st.dark)) st.dark = m.dark.includes("dblue") ? "dblue" : m.dark[0];
    if (!m.bright.includes(st.bright)) st.bright = m.bright.includes("bblue") ? "bblue" : m.bright[0];
    $$(".fx-modes button").forEach(b => b.setAttribute("aria-selected", b.dataset.m === st.mode));
    $(".fx-mode-d").textContent = m.d;
    $$(".sw").forEach(b => {
      const k = b.dataset.k, g = C[k].g.toLowerCase();
      const ok = g === "neutral" || (g === "dark" ? m.dark : m.bright).includes(k);
      b.disabled = !ok; b.setAttribute("aria-checked", st[g] === k);
    });
    $$(".combo").forEach((c, i) => c.classList.toggle("is-on", st.mode === "expressive" && COMBOS[i][0] === st.dark && COMBOS[i][1] === st.bright));
    const N = hex(st.neutral), Dk = hex(st.dark), Br = hex(st.bright);
    let a, ah, aw, b, bt, f;
    if (st.mode === "core") { a = N; ah = C.petrol.hex; aw = C.red.hex; b = N; bt = C.petrol.hex; f = C.petrol.hex; }
    else if (st.mode === "standard") { a = C.petrol.hex; ah = N; aw = N; b = N; bt = C.petrol.hex; f = Br; }
    else { a = Dk; ah = Br; aw = N; b = Br; bt = Dk; f = N; }
    A.style.background = a; A.style.color = ah; A.style.setProperty("--wm", aw); H.style.color = ah; F.style.color = f;
    B.style.background = b; B.style.color = bt;
    B.style.borderLeft = a === b ? `1px solid ${C.petrol.hex}22` : "0";
    const L = [];
    const out = (t, warn) => L.push(`<li class="${warn ? "is-warn" : ""}">${t}</li>`);
    if (st.mode === "core") { out("One Neutral as the background, copy in Petrol Black"); out("Bright Red only as an accent: here, the logo"); }
    if (st.mode === "standard") { out("Petrol Black and one Neutral as background or copy"); out(`${C[st.bright].n} kept to a small accent`); }
    if (st.mode === "expressive") { out("One Neutral + one Dark + one Bright"); out("Neutral used as an accent: the logo and the footer"); }
    if (st.mode === "expressive" && st.bright === "red") out("Don’t use Bright Red outside of corporate applications", 1);
    const c1 = contrast(ah, a), c2 = contrast(bt, b);
    if (c1 < 3 || c2 < 3) out(`Make sure there is enough contrast for legibility (${Math.min(c1, c2).toFixed(1)}:1 here)`, 1);
    else out(`Headline contrast ${c1.toFixed(1)}:1, copy ${c2.toFixed(1)}:1`);
    out("No transparency, no gradients, no non-brand colors");
    rules.innerHTML = L.join("");
  }
  render();
})();

/* ---------------- 08 layout system ---------------- */
(() => {
  const LAY = [
    { id: "fourths", n: "Modular fourths", on: [1, 1, 1, 1], d: "The page divided in fourths inside the margins: four columns with a 12 pt gutter, horizontal guides on the baseline grid." },
    { id: "half", n: "Half–half, with margins", on: [1, 1, 0, 0], d: "Content in two halves inside the margins. Recommended for most layouts, with 1 to 3." },
    { id: "onethree", n: "1 to 3, with margins", on: [1, 0, 0, 0], d: "The quarter module carries titles and text, the three-quarter module carries imagery. Recommended for letterhead, white papers, product sheets and presentations." },
    { id: "bleed", n: "Full bleed image", on: [1, 1, 1, 1], d: "For expressive applications. Color or image runs full bleed; type keeps to the grid." },
    { id: "halfbleed", n: "Half-half bleed", on: [1, 1, 0, 0], d: "For full bleed applications the margins are adjusted inside both halves, keeping a consistent internal margin of 36 pt." },
  ];
  const sheet = $(".sheet"), lay = $(".sys-lay"), desc = $(".sys-d");
  const B = { img: $(".blk-img"), col: $(".blk-col"), wm: $(".blk-wm"), h: $(".blk-h"), p: $(".blk-p"), s: $(".blk-s") };
  let cur = "onethree", fmt = "letter";
  LAY.forEach(l => {
    const b = h("button", "chip", `<b>${l.on.map(o => `<i class="${o ? "on" : ""}"></i>`).join("")}</b>${l.n}`); b.type = "button"; b.setAttribute("role", "radio"); b.dataset.id = l.id;
    b.addEventListener("click", () => { cur = l.id; draw(); }); lay.appendChild(b);
  });
  $$(".sys-fmt button").forEach(b => b.addEventListener("click", () => { fmt = b.dataset.f; $$(".sys-fmt button").forEach(x => x.setAttribute("aria-selected", x === b)); draw(); }));
  $(".sys-g").addEventListener("change", e => sheet.classList.toggle("no-grid", !e.target.checked));
  const set = (el, l, t, w, hh, o = 1) => { el.style.left = l + "%"; el.style.top = t + "%"; if (w != null) el.style.width = w + "%"; if (hh != null) el.style.height = hh + "%"; el.style.opacity = o; };
  function draw() {
    sheet.dataset.f = fmt; sheet.dataset.l = cur;
    const wide = fmt === "wide", mx = wide ? 3.125 : 5.88, my = wide ? 5.56 : 4.55, g = wide ? 2.5 : 1.96;
    sheet.style.setProperty("--m", `${my}% ${mx}%`);
    const W = 100 - 2 * mx, Hh = 100 - 2 * my, cw = (W - 3 * g) / 4;
    const col = k => mx + k * (cw + g), span = n => n * cw + (n - 1) * g, row = k => my + k * Hh / 4;
    $$(".chip", lay).forEach(b => b.setAttribute("aria-checked", b.dataset.id === cur));
    desc.textContent = LAY.find(l => l.id === cur).d;
    let dark = false;
    B.col.style.background = C.bblue.hex;
    switch (cur) {
      case "fourths":
        set(B.img, col(0), row(2), span(4), Hh / 2); set(B.col, col(0), row(2), span(4), Hh / 2, 0);
        set(B.wm, col(0), row(0)); set(B.h, col(0), row(1) - (wide ? 6 : 4), span(3)); set(B.p, col(3), row(1) - (wide ? 6 : 4) + 1, span(1)); set(B.s, col(0), row(0) + (wide ? 8 : 6), span(2)); break;
      case "half":
        set(B.img, col(0), row(2), span(4), Hh / 2); set(B.col, col(0), row(2), span(4), Hh / 2, 0);
        set(B.wm, col(0), row(0)); set(B.h, col(0), row(1) - 2, span(2)); set(B.p, col(2), row(1), span(2)); set(B.s, col(2), row(0), span(2)); break;
      case "onethree":
        set(B.img, col(1), row(0), span(3), Hh); set(B.col, col(1), row(0), span(3), Hh, 0);
        set(B.wm, col(0), row(0)); set(B.h, col(0), row(1) - 6, span(1) + (wide ? 0 : 4)); set(B.p, col(0), row(3) - 4, span(1)); set(B.s, col(0), row(4) - 3, span(1)); break;
      case "bleed":
        set(B.img, 0, 0, 100, 100); set(B.col, 0, 0, 100, 100, 0);
        set(B.wm, col(0), row(0)); set(B.h, col(0), row(3) - 4, span(3)); set(B.p, col(3), row(3) - 2, span(1)); set(B.s, col(0), row(4) - 3, span(2)); dark = true; break;
      case "halfbleed":
        if (wide) { set(B.img, 50, 0, 50, 100); set(B.col, 0, 0, 50, 100); set(B.wm, mx, my); set(B.h, mx, 50 - 10, 50 - 2 * mx); set(B.p, mx, 75, 22); set(B.s, mx, 100 - my - 3, 30); }
        else { set(B.img, 0, 0, 100, 50); set(B.col, 0, 50, 100, 50); set(B.wm, mx, 50 + my); set(B.h, mx, 50 + Hh / 4 - 2, span(3)); set(B.p, col(2), 75 + 4, span(2)); set(B.s, mx, 100 - my - 2, span(2)); }
        break;
    }
    const tc = dark ? C.cream.hex : C.petrol.hex;
    [B.h, B.p, B.s].forEach(e => e.style.color = tc); B.wm.style.color = tc;
    if (cur === "halfbleed") { [B.h, B.p, B.s, B.wm].forEach(e => e.style.color = C.petrol.hex); }
  }
  draw();
})();

/* ---------------- 09 photography zoom ---------------- */
scene("photo", {
  init(s) {
    s.box = $(".zoom", s.el); s.n = $(".zoom-n", s.el); s.dh = $(".desc-h", s.el); s.du = $(".desc-ul", s.el); s.g = null;
    s.layers = PHOTOS.map((ph, j) => { const el = h("div", "zl" + (ph.sweep ? " is-sweep" : ""), `<img src="${ph.src}" alt="${ph.cap}" ${j > 2 ? 'loading="lazy"' : ""} decoding="async">`); el.style.zIndex = j; s.box.appendChild(el); el._img = el.firstChild; return el; });
  },
  update(p, s) {
    const n = PHOTOS.length, i = p * (n - 1), W = innerWidth, H = innerHeight;
    const fw = Math.min(W * (W < 700 ? .5 : .2), 320), fh = fw * 1.28;
    const T = (H - fh) / 2, Lf = (W - fw) / 2;
    s.layers.forEach((el, j) => {
      const e = easeIO(clamp(i - j + 1)), a = clamp(i - j + 2), next = j + 1 < n ? clamp(i - j) : 0;
      if (a <= 0 || next >= 1) { el.style.visibility = "hidden"; return; }
      el.style.visibility = "visible";
      const k = .55 + .45 * ease(a);
      const t = lerp(T + fh * (1 - k) / 2, 0, e), l = lerp(Lf + fw * (1 - k) / 2, 0, e), r = lerp(8, 0, e);
      el.style.clipPath = `inset(${t}px ${l}px ${t}px ${l}px round ${r}px)`;
      el.style.opacity = j === 0 ? 1 : Math.min(1, a * 1.4);
      el._img.style.transform = `scale(${lerp(1.35, 1, e)})`;
    });
    const cur = clamp(Math.round(i), 0, n - 1), g = PHOTOS[cur].g;
    s.n.textContent = `${PHOTOS[cur].cap} · ${String(cur + 1).padStart(2, "0")} / ${n}`;
    if (g !== s.g) {
      const first = s.g === null; s.g = g;
      const fill = () => { s.dh.textContent = g === "Natural" ? "Photography Elevates the Brand: Natural" : g; s.du.innerHTML = PHOTO_G[g].map(x => `<li>${x}</li>`).join(""); };
      first ? fill() : swap([s.dh, s.du], fill);
    }
  },
});

/* ---------------- 10 illustration flow ---------------- */
scene("illus", {
  init(s) {
    s.box = $(".flow", s.el); s.cs = $(".flow-s", s.el); s.cc = $(".flow-c", s.el); s.cd = $(".flow-d", s.el); s.cur = -1;
    s.items = ILLUS.map((it, j) => {
      const el = h("button", "fl", `<img src="${it.src}" alt="${it.s} illustration${it.c ? ", " + it.c : ""}" loading="lazy" decoding="async">`); el.type = "button";
      el.style.setProperty("--ar", it.ar); el.addEventListener("click", () => toStep(s.el, j, ILLUS.length));
      s.box.appendChild(el); return el;
    });
  },
  update(p, s) {
    const n = ILLUS.length, i = p * (n - 1), w = s.items[0].offsetWidth || 300, sp = w * .92;
    s.items.forEach((el, j) => {
      const d = j - i, ad = Math.abs(d), sg = Math.sign(d);
      const x = sg * (ad < 1 ? ad * sp : sp + (ad - 1) * sp * .62);
      const sc = ad < 1 ? 1 - ad * .42 : .58 - Math.min(ad - 1, 3) * .07;
      const o = ad > 3.6 ? 0 : 1 - clamp(ad - 2.8);
      const hh = w / ILLUS[j].ar;
      el.style.transform = `translate3d(${x - w / 2}px,${-hh / 2}px,0) scale(${sc})`;
      el.style.opacity = o; el.style.zIndex = 100 - Math.round(ad * 10); el.style.visibility = o <= 0 ? "hidden" : "visible";
      el.tabIndex = o > 0 ? 0 : -1;
    });
    const cur = clamp(Math.round(i), 0, n - 1);
    if (cur !== s.cur) {
      const it = ILLUS[cur], first = s.cur < 0; s.cur = cur;
      const fill = () => { s.cs.textContent = it.s; s.cc.textContent = it.c; s.cd.textContent = it.d; };
      first ? fill() : swap([s.cs, s.cc, s.cd], fill);
    }
  },
});

/* ---------------- 12 our photography: prints dealt from a stack into a row ---------------- */
scene("shoot", {
  init(s) {
    s.box = $(".shoot", s.el);
    s.items = SHOOT.map(it => {
      const f = h("figure", "sh", `<img src="${it.src}" alt="${it.cap}" loading="lazy" decoding="async"><figcaption>${it.cap}</figcaption>`);
      s.box.appendChild(f); return f;
    });
  },
  update(p, s) {
    const n = SHOOT.length, W = innerWidth, H = innerHeight, small = W < 900;
    const e = easeIO(clamp(p / .55)), cap = clamp((p - .42) / .18);
    const maxH = H * (small ? .36 : .52);
    const w0 = Math.min(small ? W * .44 : W * .2, 340);
    const ws = SHOOT.map(it => Math.min(w0 * Math.sqrt(it.ar / .8), maxH * it.ar));
    const gap = small ? 10 : 34, total = ws.reduce((a, b) => a + b, 0) + gap * (n - 1);
    const fit = Math.min(1, (W - (small ? 24 : 120)) / total);
    let x = -total * fit / 2;
    s.items.forEach((el, j) => {
      const it = SHOOT[j], w = ws[j] * fit, cx = x + w / 2; x += w + gap * fit;
      const tx = lerp((j - 1) * 14, cx, e), ty = lerp(it.dy, 0, e) + (small ? -H * .1 : -H * .04), r = lerp(it.rot, 0, e);
      const drift = (p - .55) * (j - 1) * 36;
      el.style.width = w + "px";
      el.style.transform = `translate3d(${tx - w / 2 + drift}px,calc(-50% + ${ty}px),0) rotate(${r}deg) scale(${lerp(.86, 1, e)})`;
      el.style.zIndex = j === 1 ? 3 : 2;
      el.style.setProperty("--o", cap);
    });
  },
});

/* ---------------- 11 icons tunnel and grid ---------------- */
const TINTS = ["bblue", "bgreen", "borange", "bcream", "cream", "red"];
scene("icons", {
  init(s) {
    s.box = $(".tunnel", s.el); s.L = 5600;
    let seed = 11; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    s.items = [];
    for (let k = 0; k < 2; k++) ICONS.forEach(([nm, , wide], j) => {
      const el = h("div", "tn", `<i style="--m:${iconUrl(nm)};--c:${hex(TINTS[(j + k * 3) % TINTS.length])}"></i>`);
      if (wide) { el.style.width = "260px"; el.style.marginLeft = "-130px"; }
      const ang = rnd() * Math.PI * 2, rad = .22 + rnd() * .5;
      s.items.push({ el, ax: Math.cos(ang) * rad, ay: Math.sin(ang) * rad * .8, z: -((j + k * ICONS.length) / (ICONS.length * 2)) * s.L - rnd() * 120, r: (rnd() - .5) * 30 });
      s.box.appendChild(el);
    });
  },
  update(p, s) {
    const W = innerWidth, cam = p * (s.L + 700);
    for (const it of s.items) {
      const z = it.z + cam;
      const o = clamp((z + s.L * .7) / 900) * (1 - clamp((z - 160) / 420));
      if (o <= 0) { it.el.style.visibility = "hidden"; continue; }
      it.el.style.visibility = "visible";
      it.el.style.transform = `translate3d(${it.ax * W}px,${it.ay * W}px,${z}px) rotate(${it.r * (1 - p)}deg)`;
      it.el.style.opacity = o;
    }
  },
});
(() => {
  const g = $(".ic-grid"), tint = $(".ic-tint");
  ICONS.forEach(([nm, label, wide]) => { const li = h("li", "ic" + (wide ? " is-wide" : ""), `<i style="--m:${iconUrl(nm)}"></i><p>${label}</p>`); g.appendChild(li); });
  ["cream", "bblue", "bgreen", "borange", "bcream"].forEach((k, i) => {
    const b = h("button"); b.type = "button"; b.style.setProperty("--c", hex(k)); b.setAttribute("role", "radio"); b.setAttribute("aria-checked", i === 0); b.setAttribute("aria-label", C[k].n);
    b.addEventListener("click", () => { $$("button", tint).forEach(x => x.setAttribute("aria-checked", x === b)); g.style.setProperty("--ic", hex(k)); });
    tint.appendChild(b);
  });
})();

/* ---------------- 12 voice and the headline checker ---------------- */
(() => {
  const V = [
    { k: "Own Your Expertise", h: "Confident", t: "Essential, direct, actionable, expert, rigorous", bg: "dblue", fg: "bcream",
      say: ["See what’s next", "Haworth is a global leader in workplace design", "Our award-winning Zody chair is the only chair patented for dual lumbar adjustment"],
      p: "Assert a leadership role by speaking directly about our expertise and how it benefits the reader.",
      do: ["Speak with authority; our expertise makes us distinctive", "Write in an active voice, in the present tense", "Edit out unnecessary words", "Make our legacy matter for the reader"],
      dont: ["Don’t be prescriptive or too formal", "No ambiguous, empty marketing words", "Nothing sterile, default or robotic"] },
    { k: "Say It Simply", h: "Warm", t: "Collaborative, considerate, human, empathic, intuitive", bg: "terra", fg: "cream",
      say: ["How can we help you?", "We work with you to help your workplace culture evolve", "We never felt so at home"],
      p: "Be considerate. Step readers through information and ideas in ways that are straightforward and clear.",
      do: ["Invite readers in with casual, straightforward language", "Anticipate what they need next: to learn more…", "Lead with the benefit; short sentences; bullets", "Speak in first and second person"],
      dont: ["No third person; it makes us distant", "Avoid jargon, clichés and turns of phrase", "Don’t be the stock photography version of language"] },
    { k: "Showcase Deep Thinking", h: "Insightful", t: "Creative, dynamic, visionary, considered", bg: "dgreen", fg: "bgreen",
      say: ["How can culture shape space?", "When art meets science", "Inspired by nature, made for collaboration"],
      p: "Connect readers to larger ideas and inspirations to show depth of thought.",
      do: ["Pose questions and provocative statements across culture, design and engineering", "Unpack ideas with headlines and subheads", "Speak descriptively and precisely"],
      dont: ["No arcane terminology or overly scientific language"] },
  ];
  const box = $(".voices"); const cards = [];
  V.forEach((v, i) => {
    const el = h("article", "vc");
    el.style.setProperty("--vbg", hex(v.bg)); el.style.setProperty("--vfg", hex(v.fg));
    el.innerHTML = `<p class="vc-k">${v.k}</p><h3 class="vc-h">${v.h}</h3><p class="vc-t">${v.t}</p>
      <div class="vc-more"><p style="font-family:var(--serif);font-size:16px">${v.p}</p><div><b>Do</b><ul>${v.do.map(x => `<li>${x}</li>`).join("")}</ul></div><div><b>Don’t</b><ul>${v.dont.map(x => `<li>${x}</li>`).join("")}</ul></div></div>
      <p class="vc-say" aria-live="off"></p><button type="button" class="vc-btn" aria-expanded="false">Principles and tactics</button>`;
    const btn = $(".vc-btn", el);
    btn.addEventListener("click", () => { const on = !el.classList.contains("is-on"); el.classList.toggle("is-on", on); btn.setAttribute("aria-expanded", on); btn.textContent = on ? "Close" : "Principles and tactics"; });
    box.appendChild(el); cards.push({ el, v, say: $(".vc-say", el), li: 0, ch: 0, dir: 1, wait: i * 30 });
  });
  let vis = false;
  new IntersectionObserver(es => vis = es[0].isIntersecting).observe(box);
  setInterval(() => {
    if (!vis) return;
    cards.forEach(c => {
      if (c.wait > 0) { c.wait--; return; }
      const s = c.v.say[c.li];
      if (RM) { c.say.textContent = s; c.wait = 60; c.li = (c.li + 1) % c.v.say.length; return; }
      c.ch += c.dir; c.say.textContent = s.slice(0, c.ch);
      if (c.ch >= s.length) { c.dir = -1; c.wait = 55; }
      else if (c.ch <= 0) { c.dir = 1; c.li = (c.li + 1) % c.v.say.length; c.wait = 6; }
    });
  }, 45);
  cards[0].el.classList.add("is-on"); $(".vc-btn", cards[0].el).setAttribute("aria-expanded", "true"); $(".vc-btn", cards[0].el).textContent = "Close";

  const inp = $(".check-in input"), outH = $(".check-h"), outR = $(".check-r");
  const SMALL = new Set("a an the and but or nor for so yet as at by in of on to up via with from into over per".split(" "));
  function check() {
    const raw = inp.value.trim().replace(/\s+/g, " ");
    const words = raw ? raw.split(" ") : [];
    const lines = []; let line = "";
    words.forEach(w => { const t = line ? line + " " + w : w; if (t.length <= 24 || !line) line = t; else { lines.push(line); line = w; } });
    if (line) lines.push(line);
    outH.innerHTML = lines.map(l => `<span>${l.replace(/&/g, "&amp;").replace(/</g, "&lt;")}</span>`).join("") || "<span style='opacity:.3'>Your Headline</span>";
    const letters = raw.replace(/[^A-Za-z]/g, "");
    const caps = letters.length > 3 && letters === letters.toUpperCase();
    const title = words.length > 0 && words.every((w, i) => { const c = w.replace(/^[^A-Za-z]+/, ""); if (!c) return true; const sm = SMALL.has(c.toLowerCase()) && i > 0 && i < words.length - 1; return sm || c[0] === c[0].toUpperCase(); });
    const R = [
      [title && !caps, "Title case for headlines", "Capitalize the main words; small words like of, and, the stay lowercase"],
      [!/[.!]\s*$/.test(raw) && !/[.!]/.test(raw), "No period or exclamation point", "Never add either to a headline"],
      [!caps, "Never all caps", "Capitals shout; let size and weight do the work"],
      [words.every(w => w.length <= 24), "At most 24 characters a line", "Stack type rather than forcing it into one line"],
      [lines.length <= 2, "Two lines at most", `${lines.length} line${lines.length === 1 ? "" : "s"} here`],
      [raw.length <= 40, "The larger the type, the shorter the copy", raw.length > 40 ? "This may want to be a caption or body copy" : `${raw.length} characters`],
    ];
    outR.innerHTML = R.map(([ok, t, s]) => `<li class="${ok ? "" : "is-bad"}"><i aria-hidden="true"></i><div>${t}<small>${s}</small></div><span class="sr">${ok ? "passes" : "fails"}</span></li>`).join("");
  }
  inp.addEventListener("input", check); check();
})();

/* ---------------- 13 business cards ---------------- */
(() => {
  const box = $(".bcards");
  const CARDS = [
    { cap: "Standard business card", front: `<div class="bc-f" style="background:${C.red.hex};color:${C.gray.hex}">${WM()}</div>`,
      back: `<div class="bc-b"><span style="color:${C.red.hex}">${WM()}</span><p class="bc-n">Name Lastname</p><p class="bc-t">Title<br>T 000 000 0000 · M 000 000 0000<br>name.lastname@haworth.com</p></div>` },
    { cap: "Sub-brand business card", front: `<div class="bc-f" style="background:${C.petrol.hex};color:${C.cream.hex}"><div class="bc-sub">${WM()}<span>collection</span></div></div>`,
      back: `<div class="bc-b"><div class="bc-sub" style="color:${C.petrol.hex}">${WM()}<span>collection</span></div><p class="bc-n">Name Lastname</p><p class="bc-t">Title<br>T 000 000 0000 · M 000 000 0000<br>name.lastname@haworth.com</p></div>` },
    { cap: "Bilingual business card", front: `<div class="bc-f" style="background:${C.red.hex};color:${C.gray.hex}">${WM()}</div>`,
      back: `<div class="bc-b"><span style="color:${C.red.hex}">${WM()}</span><p class="bc-n"><span class="bc-zh" style="font-weight:600">姓名</span>&nbsp; Name Lastname</p><p class="bc-t"><span class="bc-zh">职位</span>&nbsp; Title<br>T 000 000 0000 · M 000 000 0000</p></div>` },
  ];
  CARDS.forEach(c => {
    const fig = h("figure"); fig.style.margin = 0;
    const el = h("div", "bc", c.front + c.back); el.tabIndex = 0; el.setAttribute("role", "button"); el.setAttribute("aria-label", c.cap + ", turn over");
    const flip = () => el.classList.toggle("is-flip");
    el.addEventListener("click", flip); el.addEventListener("keydown", e => { if (e.key === "Enter" || e.key === " ") { flip(); e.preventDefault(); } });
    if (FINE && !RM) {
      el.addEventListener("pointermove", e => { const r = el.getBoundingClientRect(); el.style.setProperty("--ry", ((e.clientX - r.left) / r.width - .5) * 22 + "deg"); el.style.setProperty("--rx", -((e.clientY - r.top) / r.height - .5) * 18 + "deg"); el.style.transition = "transform .25s ease-out"; });
      el.addEventListener("pointerleave", () => { el.style.setProperty("--rx", "0deg"); el.style.setProperty("--ry", "0deg"); el.style.transition = ""; });
    }
    fig.appendChild(el); fig.appendChild(h("figcaption", "bc-cap", c.cap)); box.appendChild(fig);
  });
})();

/* ---------------- 14 applications ribbon ---------------- */
scene("use", {
  init(s) {
    s.box = $(".ribbon", s.el); s.dh = $(".desc-h", s.el); s.dp = $(".desc-p", s.el); s.g = null;
    s.items = APPS.map((a, j) => {
      const el = h("button", "rb", `<img src="${a.src}" alt="${a.g}" loading="lazy" decoding="async">`); el.type = "button";
      el.addEventListener("click", () => toStep(s.el, j, APPS.length)); s.box.appendChild(el); el._ar = a.ar; return el;
    });
  },
  update(p, s) {
    const n = APPS.length, i = p * (n - 1), R = Math.max(520, innerWidth * .6), hh = s.items[0].offsetHeight || 400;
    s.items.forEach((el, j) => {
      const d = j - i, th = d * 17 * Math.PI / 180, w = hh * el._ar;
      const x = Math.sin(th) * R, z = (Math.cos(th) - 1) * R, y = Math.sin(th * 1.6) * hh * .12;
      const o = Math.abs(d) > 5.6 ? 0 : 1 - clamp(Math.abs(d) - 4.6);
      el.style.transform = `translate3d(${x - w / 2}px,${y - hh / 2}px,${z}px) rotateY(${-th * 180 / Math.PI * .95}deg) rotateZ(${d * 1.2}deg)`;
      el.style.opacity = o; el.style.visibility = o <= 0 ? "hidden" : "visible"; el.style.zIndex = 100 - Math.round(Math.abs(d) * 10);
      el.tabIndex = o > 0 ? 0 : -1;
    });
    const g = APPS[clamp(Math.round(i), 0, n - 1)].g;
    if (g !== s.g) { const first = s.g === null; s.g = g; const fill = () => { s.dh.textContent = g; s.dp.textContent = APP_G[g]; }; first ? fill() : swap([s.dh, s.dp], fill); }
  },
});

/* ---------------- 15 screensaver ---------------- */
function bouncer(box, el) {
  const st = { x: 40, y: 40, vx: 1.6, vy: 1.25, c: 0 };
  const BR = ["bblue", "bgreen", "borange", "bcream", "red", "cream"];
  return () => {
    const W = box.clientWidth, H = box.clientHeight, w = el.clientWidth || 200, hh = el.clientHeight || 24;
    st.x += st.vx * (RM ? .4 : 1); st.y += st.vy * (RM ? .4 : 1);
    let hit = false;
    if (st.x <= 0 || st.x + w >= W) { st.vx *= -1; st.x = clamp(st.x, 0, W - w); hit = true; }
    if (st.y <= 0 || st.y + hh >= H) { st.vy *= -1; st.y = clamp(st.y, 0, H - hh); hit = true; }
    if (hit) { st.c = (st.c + 1) % BR.length; el.style.color = hex(BR[st.c]); }
    el.style.transform = `translate3d(${st.x}px,${st.y}px,0)`;
  };
}
const endBox = $(".saver-box"), endB = bouncer(endBox, $(".dvd", endBox));
const saver = $(".saver"), saverB = bouncer(saver, $(".dvd", saver));
let idle = 0, lastAct = performance.now();
["pointermove", "pointerdown", "keydown", "wheel", "touchstart", "scroll"].forEach(ev => addEventListener(ev, () => { lastAct = performance.now(); if (saver.classList.contains("is-on")) saver.classList.remove("is-on"); }, { passive: true }));

/* ---------------- grid view ---------------- */
const GRIDS = {
  top: { h: "All Pieces, Design & Photography", items: () => FIELD.map(f => ({ th: f.img ? `<img src="${f.img}" alt="">` : f.icon ? `<i class="fi-icon" style="--m:${iconUrl(f.icon)};color:${hex(f.fg)}"></i>` : f.sw ? `<span style="width:100%;height:100%;background:${hex(f.sw)}"></span>` : f.tile === "old" ? `<img src="gl/logo-1976.webp" alt="" style="object-fit:contain;background:#fff;padding:14%">` : f.tile ? `<span style="width:100%;height:100%;display:grid;place-items:center;background:${hex(f.bg)};color:${hex(f.fg)}">${WM("fi-wm")}</span>` : `<span style="width:100%;height:100%;display:grid;place-items:center;background:${hex(f.bg)};color:${hex(f.fg)};font:700 34px/1 var(--head)">${f.word || "Aa"}</span>`, l: f.l, go: () => document.getElementById(f.to).scrollIntoView({ behavior: "smooth" }) })) },
  story: { h: "The Logotype", items: () => ROLO.map((t, j) => ({ th: t.old ? `<img src="${t.old}" alt="" style="object-fit:contain;background:#fff;padding:14%">` : `<span style="width:100%;height:100%;display:grid;place-items:center;background:${t.bg};color:${t.fg}">${WM("fi-wm")}</span>`, l: `${t.k}${t.u ? ", " + t.u : ""}`, go: () => toStep(scenes.story.el, j, ROLO.length) })) },
  color: { h: "Color Palette", items: () => DECK.map((k, j) => ({ th: `<span style="width:100%;height:100%;background:${hex(k)};display:flex;align-items:flex-end;padding:10px;color:${onColor(hex(k))};font-size:12px">${hex(k)}</span>`, l: `${C[k].n}, ${C[k].g}`, go: () => toStep(scenes.color.el, j, DECK.length) })) },
  photo: { h: "Inspiration · Photography references", items: () => PHOTOS.map((ph, j) => ({ th: `<img src="${ph.src}" alt="">`, l: ph.cap, go: () => toStep(scenes.photo.el, j, PHOTOS.length) })) },
  illus: { h: "Inspiration · Illustration references", items: () => ILLUS.map((it, j) => ({ th: `<img src="${it.src}" alt="">`, l: `${it.s}, ${it.c}`, go: () => toStep(scenes.illus.el, j, ILLUS.length) })) },
  shoot: { h: "Our Photography", items: () => SHOOT.map((it, j) => ({ th: `<img src="${it.src}" alt="">`, l: it.cap, go: () => toStep(scenes.shoot.el, j, SHOOT.length) })) },
  icons: { h: "Icons", items: () => ICONS.map(([nm, l]) => ({ th: `<i class="fi-icon" style="--m:${iconUrl(nm)};color:var(--cream)"></i>`, l, go: () => $(".sc-onegrid").scrollIntoView({ behavior: "smooth" }) })) },
  use: { h: "Applications", items: () => APPS.map((a, j) => ({ th: `<img src="${a.src}" alt="">`, l: a.g, go: () => toStep(scenes.use.el, j, APPS.length) })) },
};
const gv = $(".gv"), gd = $(".gridv"); let gvKey = null;
function openGrid() {
  if (!gvKey) return;
  const G = GRIDS[gvKey]; $(".gridv-h", gd).textContent = G.h;
  const ul = $("ul", gd); ul.innerHTML = "";
  G.items().forEach((it, i) => {
    const li = h("li"), b = h("button", "", `<div class="gi">${it.th}</div><p>${it.l}</p>`); b.type = "button";
    b.style.transitionDelay = Math.min(i * 18, 400) + "ms";
    b.addEventListener("click", () => { closeGrid(); setTimeout(it.go, 60); }); li.appendChild(b); ul.appendChild(li);
  });
  gd.hidden = false; requestAnimationFrame(() => gd.classList.add("is-open"));
  gv.setAttribute("aria-pressed", "true"); $("span", gv).textContent = "Close";
}
function closeGrid() { if (gd.hidden) return; gd.classList.remove("is-open"); setTimeout(() => gd.hidden = true, 380); gv.setAttribute("aria-pressed", "false"); $("span", gv).textContent = "Grid View"; }
gv.addEventListener("click", () => gd.hidden ? openGrid() : closeGrid());
function tickGridBtn() {
  if (!gd.hidden) return;
  const y = innerHeight / 2; let key = null;
  for (const k in GRIDS) { const el = k === "top" ? $("#top") : scenes[k] && scenes[k].el; if (!el) continue; const r = el.getBoundingClientRect(); if (r.top <= y && r.bottom >= y) { key = k; break; } }
  if (key !== gvKey) { gvKey = key; gv.classList.toggle("is-on", !!key); }
}

/* ---------------- reveals ---------------- */
$$(".chap, .infog, .head, .lab, .donts, .fams, .tester, .fx, .sys, .voices, .check-out, .bcards, .specs, .ic-grid").forEach(e => e.classList.add("rv"));
const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add("is-in"); io.unobserve(e.target); } }), { threshold: .12 });
$$(".rv, .tree").forEach(e => io.observe(e));

/* ---------------- main loop ---------------- */
function frame(t) {
  tickCursor(); tickField(); tickScenes(); tickGridBtn();
  const er = $("#end").getBoundingClientRect(); if (er.top < innerHeight && er.bottom > 0) endB();
  if (!document.hidden && performance.now() - lastAct > 45000 && !saver.classList.contains("is-on") && document.body.classList.contains("is-ready")) saver.classList.add("is-on");
  if (saver.classList.contains("is-on")) saverB();
  requestAnimationFrame(frame);
}
let rz; addEventListener("resize", () => { clearTimeout(rz); rz = setTimeout(() => { buildField(); field.intro = 1; for (const k in scenes) scenes[k].drawn = false; }, 150); });
buildField(); runLoader(); requestAnimationFrame(frame);
})();
