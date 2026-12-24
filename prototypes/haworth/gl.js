/* Haworth Brand Guidelines. Vanilla JS, no libraries.
   Copy is the wording of the brand guidelines of September 24, 2019; nothing here is written for the page.
   Two sections answer page scroll (the logo colors and the palette). Card rows are scrolled by hand. */
(() => {
"use strict";
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const lerp = (a, b, t) => a + (b - a) * t;
const ease = t => 1 - Math.pow(1 - t, 3);
const easeIO = t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
const FINE = matchMedia("(pointer: fine)").matches;
const goTo = y => scrollTo({ top: y, behavior: "auto" });
const h = (tag, cls, html) => { const e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; };
const WM = (cls = "") => `<svg class="${cls}" aria-hidden="true"><use href="#wm"/></svg>`;
const AS = "../../assets/haworth/";

/* ---------------- brand data, from the 2019 guidelines ---------------- */
const C = {
  gray:   { n: "Gray Tint", g: "Neutral", hex: "#F5F4F9", pms: "Tint 70% PMS Cool Gray 1", cmyk: "3 2 4 0", rgb: "245 244 249" },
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

// Every photo here is checked: it runs in Haworth's own website, sheets or stories, was shot in the same
// session as one that does, shows Haworth's showroom or chairs, or is credited to a Haworth sub-brand.
// Photos stay with the guideline page they come from (51 to 57). No photo appears twice in this list.
const PRINCIPLES = {
  "Natural": ["Light changes the mood and light conditions reflect human presence (shadows, variation).", "Use natural light as much as possible.", "If natural light is not possible, use soft lighting (e.g., a softbox)."],
  "Authentic": ["Use spaces and people we aspire to.", "Work with photography partners that demonstrate quality work.", "Avoid overly retouched or staged images."],
  "Balanced": ["Spaces and furniture are essential and reduced.", "Reduce clutter and complexity."],
};
const PHOTOS = {
  "Spaces": [["gl/p52-4.webp", 1.757, "A social space with stools and a bookshelf"], [AS + "b064-2-782.webp", 0.67, "Haworth headquarters in New York"], ["gl/p52-3.webp", 1.534, "A showroom with arched windows"]],
  "People": [["gl/p53-1.webp", 1.743, "Two people at work"], ["gl/p53-5.webp", 0.859, "A phone call by the window"]],
  "Product: Narrative": [["gl/p54-2.webp", 1.503, "Desk with upper storage"], [AS + "b065-2-891.webp", 0.79, "An orange chair in blowing fabric"]],
  "Product: White Sweep": [["gl/p55-1.webp", 1.1, "Chair on a white sweep", 1]],
  "Selecting Imagery from Sub-Brands and Partners": [["gl/p57-3.webp", 0.804, "Lounge chairs outdoors"], ["gl/p57-7.webp", 1.625, "A curved wooden seat"]],
};
const PHOTO_G = {
  "Spaces": ["Respect natural colors and textures", "Avoid distorted lenses and forced angles", "Frontal views are usually the most flattering to spaces", "Avoid overheads unless trying to show an entire space"],
  "People": ["Steal the moment (vs posing)", "Always cast people who can be used in videos and not just still imagery", "Approach photo shoots in the same way as if you are shooting a film, considering the framing and narrative of each shot", "Make people look relaxed", "Emphasize people as focal point vs. product"],
  "Product: Narrative": ["Play with composition using foreground and background", "Don’t over-stress the depth of field", "Shoot at eye level", "Show details that give you a sense of the materiality"],
  "Product: White Sweep": ["Center product within the frame", "Shoot essential angles: front, back, 90° side", "45° angle is used to show features that are not visible in the essential angles", "Use even lighting", "Avoid drop shadows, when possible, silhouette the product", "Don’t cast shadows on product", "Background is white with no visible horizon line"],
  "Selecting Imagery from Sub-Brands and Partners": "When selecting imagery from other Haworth sub-brands and partners look for natural light, authenticity, and a graphic composition.",
};
// Outside illustrators, credited as on pages 61 and 62 of the guidelines
const ILLUS = [
  { src: "gl/p61-6.webp", ar: 0.797, by: "Mike McQuade", s: "Collage" },
  { src: "gl/p61-4.webp", ar: 1.406, by: "Cristiana Couceiro", s: "Collage" },
  { src: "gl/p61-1.webp", ar: 1.0, by: "Matthew Hancock", s: "Collage" },
  { src: "gl/p61-7.webp", ar: 1.41, by: "Timo Kuilder", s: "Line art" },
  { src: "gl/p61-2.webp", ar: 0.724, by: "Lennard Kok", s: "Line art" },
  { src: "gl/p61-5.webp", ar: 1.499, by: "Jonathan Calugi", s: "Line art" },
  { src: "gl/p62-2.webp", ar: 0.762, by: "Noémie Cédille", s: "Abstract" },
  { src: "gl/p62-1.webp", ar: 0.752, by: "John Zabawa", s: "Abstract" },
  { src: "gl/p62-3.webp", ar: 0.758, by: "Ana Montiel", s: "Abstract" },
];
const ICONS = [["man","Man"],["woman","Woman"],["sitting","Sitting"],["in-motion","In motion"],["fern-front","Fern chair front"],["fern-side","Fern chair 90° side"],["furniture","Furniture application",1],
  ["profile","Profile"],["profile-man","Profile: man"],["profile-woman","Profile: woman"],["profile-focus","Profile: focus"],["profile-creative","Profile: creative/thinking"],["profile-creative-2","Profile: creative/thinking"],["profile-divergent","Profile: divergent"],["profile-convergent","Profile: convergent"],
  ["engaged","Engaged employee"],["disengaged","Disengaged employee"],["focus","Focus"],["restore","Restore"],["well-being","Well-being"],["ideas","Innovation/Ideas"],["global","Global"],["network","Technology/Network"],
  ["group","Group of people",1],["collaboration","Collaboration",1],["building","Building"],["trees","Trees"],["city","Buildings and Trees"]];
const iconUrl = n => `url(gl/icons/${n}.png)`;
const APPS = [
  { g: "Website", site: "index.html", d: "We use photography, videos, and color to convey an elevated sense of Design Intelligence." },
  { g: "Social", set: ["work", "worker", "orgatec", "quote", "together", "organic"], d: "On social media, people have less time to read and there is much more competing messaging. Social media applications should be more immediate and expressive in color, photography, and illustration." },
  { g: "NeoCon ‘19", set: ["neocon"] },
  { g: "Invites", ht: 540, d: "Printed invites should capture the audience’s attention through color, imagery, and headlines.", items: [
    { src: "gl/invite-sunset.webp", ar: .714, cap: "Invite (Printed)" },
    { src: AS + "b068-2-1151.webp", ar: 0.713, cap: "Evite (Digital)" },
    { src: "gl/invite-miami.webp", ar: .714, cap: "Invite (Printed)" },
    { src: "gl/evite-green.webp", ar: .714, cap: "Evite (Digital)" },
    { src: "gl/invite-miami-2.webp", ar: .714, cap: "Invite (Printed)" },
    { src: "gl/evite-photo.webp", ar: .714, cap: "Evite (Digital)" },
    { src: AS + "b068-1-893.webp", ar: 0.714, cap: "Invite (Printed)" },
  ] },
  { g: "Collateral", ht: 540, d: "Customer stories bring our expertise in workplace design to life in a visual way. White papers showcase our depth of research and innovation. The product sheet shows product in use with a succinct summary of product features.", items: [
    { src: "gl/story-cover.webp", ar: .773, cap: "Customer Story" },
    { src: "gl/story-page.webp", ar: .773, cap: "Customer Story" },
    { src: "gl/story-page-2.webp", ar: .773, cap: "Customer Story" },
    { src: "gl/paper-cover.webp", ar: .773, cap: "White Paper" },
    { src: "gl/paper-page-2.webp", ar: .773, cap: "White Paper" },
    { src: "gl/paper-page.webp", ar: .773, cap: "White Paper" },
    { src: AS + "b066-931.webp", ar: 0.773, cap: "White Paper" },
    { src: "gl/sheet-zody.webp", ar: .773, cap: "Product Sheet" },
    { src: AS + "drop04-1200.webp", ar: 0.773, cap: "Product Sheet" },
    { src: AS + "drop03-1200.webp", ar: 0.773, cap: "Product Sheet" },
  ] },
  { g: "Premium Products", ht: 440, d: "When possible, choose products that are meaningful and memorable, create a personal connection with the receiver, communicate design and beauty.", items: [
    { src: "gl/p110-1.webp", ar: 1.081, cap: "Expressive" },
    { src: "gl/p110-6.webp", ar: 0.481, cap: "Neutral" },
    { src: "gl/p110-2.webp", ar: 1.093, cap: "Corporate" },
    { src: "gl/p110-4.webp", ar: 0.479, cap: "Neutral" },
    { src: "gl/p110-3.webp", ar: 1.09, cap: "Expressive" },
    { src: "gl/p110-5.webp", ar: 1, cap: "Neutral" },
  ] },
];

/* ---------------- social pieces, redrawn: live type, vector interface, sized from a 375 wide phone ---------------- */
const IOS = `<svg class="st-ui" viewBox="0 0 375 727" aria-hidden="true">
  <rect width="375" height="70" fill="url(#st-t)"/><rect y="657" width="375" height="70" fill="url(#st-b)"/>
  <g fill="#fff"><path d="M7 8h179v2.4H7zM189 8h179v2.4H189z" opacity=".38"/><path d="M7 8h68v2.4H7z"/></g>
  <circle cx="29" cy="34.5" r="16" fill="#363D4D"/><svg x="16.5" y="33" width="25" height="3.02" viewBox="0 0 409.6 49.51" color="#F5F4F9"><use href="#wm"/></svg>
  <text x="57" y="39.6" fill="#fff" font-size="14">haworthinc<tspan dx="8" fill-opacity=".72">14h</tspan></text>
  <g fill="none" stroke="#fff" stroke-linecap="round" stroke-linejoin="round">
    <path d="M349 29l13 13M362 29l-13 13" stroke-width="1.8"/>
    <circle cx="31" cy="698" r="15.5"/><rect x="57.5" y="682.5" width="272" height="31" rx="15.5"/>
    <path d="M338 690.500h21.500l-10.700 18.300-3-11.800zM345.800 697l13.700-6.500" stroke-width="1.6"/>
  </g>
  <path fill="#fff" fill-rule="evenodd" d="M25.400 692.300h2.300l1.100-1.800h4.400l1.100 1.800h2.300a1.700 1.700 0 0 1 1.700 1.700v8.300a1.700 1.700 0 0 1-1.700 1.700H25.400a1.700 1.700 0 0 1-1.700-1.700V694a1.700 1.700 0 0 1 1.700-1.700zM31 694.600a3.600 3.600 0 1 0 0 7.200 3.600 3.600 0 0 0 0-7.200zm0 1.300a2.300 2.300 0 1 1 0 4.600 2.300 2.300 0 0 1 0-4.600z"/>
  <g fill="#fff"><circle cx="294" cy="698" r="1.900"/><circle cx="301" cy="698" r="1.900"/><circle cx="308" cy="698" r="1.900"/></g></svg>`;
const STORY = {
  neocon: { l: "NeoCon ’19, June 11 to 13", html: `<img src="gl/neocon-photo.webp" alt="" draggable="false"><p class="st-a">NeoCon ‘19</p><p class="st-b">June 11-13</p>` },
  work: { l: "Instagram story, Work Socially", html: `<img src="gl/work-socially.webp" alt="" draggable="false"><p class="st-a">Work<br>Socially</p><p class="st-b">Learn More</p>${IOS}` },
  worker: { l: "Instagram story, The Worker/Workplace Relationship, Thursday, September 12", html: `<img src="gl/worker-workplace.svg" alt="" draggable="false"><p class="st-a"><b>The Worker/Workplace Relationship</b><br>Thursday, September 12<br>6–8 pm<br>The Haworth Showroom, NYC</p>${IOS}` },
  orgatec: { l: "Instagram story, Orgatec", html: `<div class="st-a">${[1, 2, 3, 4, 5, 6, 7].map(n => `<p>${"Orgatec".slice(0, n)}<i>${"Orgatec".slice(n)}</i></p>`).join("")}</div>${IOS}` },
};
Object.assign(STORY, {
  quote: { l: "Instagram, quote by Patricia Urquiola", html: `<p class="st-a">We all have our own personal preferences for our ideal workspace, but in the future, we will carry their “habitats” with us everywhere we go, to hubs both online and physical.</p><p class="st-b">— Patricia Urquiola</p>${IOS}` },
  together: { l: "Come Together", html: `<img src="gl/come-together.webp" alt="" draggable="false">${WM("st-wm")}<p class="st-a">Come<br>Together</p><p class="st-b">Flexible and communal,<br>social spaces inspire us.</p>` },
  organic: { l: "Organic Workspace", html: `<img src="gl/organic-workspace.webp" alt="" draggable="false">${WM("st-wm")}<p class="st-a">Organic<br>Workspace</p><p class="st-b">Aligning people and space<br>for optimal performance</p>` },
});
const story = (k, label) => `<div class="st st-${k}"${label ? ` role="img" aria-label="${STORY[k].l}"` : ""}><div class="st-in" aria-hidden="true">${STORY[k].html}</div></div>`;

// Haworth's own photography, art directed for the brand (kept apart from the reference images above)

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
  goTo(t.getBoundingClientRect().top + scrollY);
});
addEventListener("keydown", e => { if (e.key === "Escape") { document.body.classList.remove("menu-open"); closeGrid(); } });

/* ---------------- scroll scenes ---------------- */
const scenes = {};
const toStep = (sec, j, n) => { const top = sec.getBoundingClientRect().top + scrollY, run = sec.offsetHeight - innerHeight; goTo(top + run * (n > 1 ? j / (n - 1) : 0) + 2); };
function scene(id, opts) {
  const el = document.getElementById(id); if (!el) return;
  const s = { el, p: 0, ...opts };
  scenes[id] = s; s.init && s.init(s); return s;
}
function tickScenes() {
  const vh = innerHeight;
  for (const id in scenes) {
    const s = scenes[id], r = s.el.getBoundingClientRect();
    if (r.bottom < -vh * .2 || r.top > vh * 1.2) continue;
    const run = Math.max(1, s.el.offsetHeight - vh);
    const p = clamp(-r.top / run);
    if (p !== s.p || !s.drawn) { s.p = p; s.update(p, s); s.drawn = true; }
  }
}

/* ---------------- card rows: they move only when you scroll, swipe or press the buttons ---------------- */
function rail(box, cards, label) {
  const w = h("div", "rail-w"), r = h("div", "rail"); r.tabIndex = 0; r.setAttribute("role", "group"); r.setAttribute("aria-label", label);
  cards.forEach(x => r.appendChild(x)); w.appendChild(r);
  const nav = h("div", "rail-nav"), mk = (d, l) => { const b = h("button", "rail-b" + (d < 0 ? " is-prev" : ""), '<i class="chev"></i>'); b.type = "button"; b.setAttribute("aria-label", l); nav.appendChild(b); return b; };
  const prev = mk(-1, `Previous, ${label}`), next = mk(1, `Next, ${label}`); w.appendChild(nav); box.appendChild(w);
  const pad = () => parseFloat(getComputedStyle(r).paddingLeft);
  const step = d => {
    const at = r.scrollLeft + pad(), xs = cards.map(x => x.offsetLeft);
    const to = d > 0 ? xs.find(x => x > at + 4) : xs.filter(x => x < at - 4).pop();
    r.scrollTo({ left: (to ?? (d > 0 ? r.scrollWidth : 0)) - pad(), behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
  };
  prev.addEventListener("click", () => step(-1)); next.addEventListener("click", () => step(1));
  const sync = () => { const max = r.scrollWidth - r.clientWidth; prev.disabled = r.scrollLeft < 4; next.disabled = r.scrollLeft > max - 4; nav.classList.toggle("is-idle", max < 4); };
  r.addEventListener("scroll", sync, { passive: true }); new ResizeObserver(sync).observe(r); sync();
  return r;
}

/* ---------------- 00 opening field ---------------- */
const FIELD = [
  { img: "gl/p54-5.webp", ar: .73, to: "photo", l: "Photography" }, { img: AS + "b068-2-600.webp", ar: .71, to: "use", l: "Invite, Hall of Fame Awards" },
  { tile: "wm", bg: "red", fg: "gray", to: "story", l: "Logotype, corporate" }, { icon: "fern-front", bg: "bblue", fg: "petrol", to: "icons", l: "Icon, Fern chair" },
  { st: "neocon", ar: .73, to: "use", l: "Social, NeoCon ’19" }, { sw: "petrol", to: "color", l: "Petrol Black" },
  { aa: "xc", bg: "gray", fg: "petrol", to: "type", l: "Founders Grotesk Bold XCnd" },
  { img: AS + "b066-600.webp", ar: .77, to: "use", l: "White paper" }, { word: "Come Together", bg: "bgreen", fg: "dgreen", to: "voice", l: "Voice, warm" },
  { img: "gl/p110-1.webp", ar: 1.08, to: "use", l: "Premium products" }, { sw: "borange", to: "color", l: "Bright Orange" },
  { icon: "ideas", bg: "dgreen", fg: "bgreen", to: "icons", l: "Icon, ideas" }, { img: AS + "a059-600.webp", ar: 1.73, to: "use", l: "Haworth.com homepage" },
  { tile: "old", to: "story", l: "Logotype, 2004–2018" }, { st: "worker", ar: .516, to: "use", l: "Social, event story" },
  { aa: "pl", bg: "bcream", fg: "petrol", to: "type", l: "Plantin MT Pro" }, { img: "gl/p54-3.webp", ar: 1.5, to: "photo", l: "Photography" },
  { tile: "wm", bg: "dblue", fg: "bblue", to: "story", l: "Logotype, expressive" }, { st: "work", ar: .516, to: "use", l: "Social, story" },
  { sw: "bgreen", to: "color", l: "Bright Green" }, { img: AS + "drop04-600.webp", ar: .77, to: "use", l: "Product sheet" },
  { icon: "collaboration", bg: "cream", fg: "petrol", to: "icons", l: "Icon, collaboration", wide: 1 }, { img: "gl/p110-2.webp", ar: 1.1, to: "use", l: "Premium products" },
  { img: "gl/p112-1.webp", ar: 1.83, to: "use", l: "Haworth.com" }, { tile: "wm", bg: "cream", fg: "petrol", to: "logo", l: "Logotype, standard" },
  { st: "orgatec", ar: .516, to: "use", l: "Social, Orgatec" }, { icon: "global", bg: "terra", fg: "bcream", to: "icons", l: "Icon, global" },
  { img: "gl/p112-3.webp", ar: 1.43, to: "use", l: "Haworth.com" }, { sw: "cream", to: "color", l: "Cream Tint" },
  { img: "gl/p110-6.webp", ar: .48, to: "use", l: "Premium products" }, { word: "See What’s Next", bg: "dblue", fg: "bcream", to: "voice", l: "Voice, confident" },
  { img: "gl/p110-5.webp", ar: 1, to: "use", l: "Premium products" }, { icon: "well-being", bg: "dred", fg: "borange", to: "icons", l: "Icon, well-being" },
  { img: "gl/invite-sunset.webp", ar: .714, to: "use", l: "Invite, Sunset Celebration" }, { st: "together", ar: .516, to: "use", l: "Social, Come Together" },
  { icon: "network", bg: "cream", fg: "petrol", to: "icons", l: "Icon, technology and network" }, { sw: "bblue", to: "color", l: "Bright Blue" },
  { img: "gl/story-cover.webp", ar: .773, to: "use", l: "Customer story" }, { st: "quote", ar: .516, to: "use", l: "Social, quote" },
  { icon: "building", bg: "dblue", fg: "bblue", to: "icons", l: "Icon, building" }, { img: "gl/evite-green.webp", ar: .714, to: "use", l: "Evite, Hall of Fame Awards" },
  { sw: "terra", to: "color", l: "Dark Terracotta" }, { img: "gl/p110-3.webp", ar: 1.09, to: "use", l: "Premium products" },
  { st: "organic", ar: .516, to: "use", l: "Social, Organic Workspace" }, { icon: "furniture", bg: "gray", fg: "dred", to: "icons", l: "Icon, furniture application", wide: 1 },
  { sw: "dblue", to: "color", l: "Dark Blue" }, { img: "gl/invite-miami.webp", ar: .714, to: "use", l: "Invite, Design Miami" },
];
function fieldItem(f) {
  const el = h("button", "fi"); el.type = "button"; el.dataset.to = f.to; el.setAttribute("aria-label", f.l);
  let inner = "", w = 150, ht = 150;
  if (f.st) { w = 140; ht = w / f.ar; inner = story(f.st); }
  else if (f.img) { w = f.ar >= 1 ? 190 : 140; ht = w / f.ar; inner = `<img src="${f.img}" alt="" decoding="async" draggable="false">`; }
  else if (f.tile === "wm") { w = 200; ht = 132; inner = `<div class="fi-tile" style="background:${hex(f.bg)};color:${hex(f.fg)};width:100%;height:100%">${WM("fi-wm")}</div>`; }
  else if (f.tile === "old") { w = 200; ht = 132; inner = `<div class="fi-tile" style="background:#fff;width:100%;height:100%"><img src="gl/logo-2004.svg" alt="" style="width:76%;height:auto;object-fit:contain"></div>`; }
  else if (f.icon) { w = f.wide ? 230 : 130; ht = 130; inner = `<div class="fi-tile" style="background:${hex(f.bg)};color:${hex(f.fg)};width:100%;height:100%"><i class="fi-icon" style="--m:${iconUrl(f.icon)}"></i></div>`; }
  else if (f.sw) { w = 120; ht = 150; const c = C[f.sw]; inner = `<div class="fi-tile fi-sw" style="background:${c.hex};color:${onColor(c.hex)};width:100%;height:100%"><b style="font-weight:500">${c.n}</b>${c.hex}</div>`; }
  else if (f.aa) { w = 140; ht = 140; inner = `<div class="fi-tile" style="background:${hex(f.bg)};color:${hex(f.fg)};width:100%;height:100%"><span class="fi-aa" style="font-family:${f.aa === "xc" ? "var(--head);font-weight:700" : "var(--serif)"}">Aa</span></div>`; }
  else if (f.word) { w = 170; ht = 170; inner = `<div class="fi-tile fi-word" style="background:${hex(f.bg)};color:${hex(f.fg)};width:100%;height:100%">${f.word.replace(" ", "<br>")}</div>`; }
  el.innerHTML = `<div class="fi-in" style="width:${w}px;height:${ht}px">${inner}</div>`;
  el._w = w; el._h = ht; return el;
}
const field = { ox: 0, oy: 0, items: [] };
function buildField() {
  const box = $(".field"); box.innerHTML = ""; field.items = [];
  const k = innerWidth < 700 ? .72 : 1;
  field.cw = 250 * k; field.ch = 240 * k;
  field.cols = Math.ceil(innerWidth / field.cw) + 2; field.rows = Math.ceil(innerHeight / field.ch) + 2;
  field.W = field.cols * field.cw; field.H = field.rows * field.ch;
  // a step that shares no factor with the list walks all of it before any piece comes round again
  const gcd = (a, b) => b ? gcd(b, a % b) : a; let step = 13; while (gcd(step, FIELD.length) > 1) step++;
  let n = 0, seed = 7;
  const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  for (let r = 0; r < field.rows; r++) for (let c = 0; c < field.cols; c++) {
    const f = FIELD[(n * step) % FIELD.length]; n++;
    const el = fieldItem(f); box.appendChild(el);
    el.style.width = el._w * k + "px";
    el.firstChild.style.width = el._w * k + "px"; el.firstChild.style.height = el._h * k + "px";
    const it = { el, bx: c * field.cw + (field.cw - el._w * k) / 2 + (rnd() - .5) * 46 * k, by: r * field.ch + (field.ch - el._h * k) / 2 + (rnd() - .5) * 40 * k };
    field.items.push(it);
  }
  drawField();
}
function drawField() {
  const { W, H, cw, ch } = field;
  for (const it of field.items) {
    const x = ((it.bx + field.ox) % W + W) % W - cw, y = ((it.by + field.oy) % H + H) % H - ch;
    it.el.style.transform = `translate(${x}px,${y}px)`;
  }
}
(function fieldInput() {
  const box = $(".field"); let down = null, moved = 0;
  const open = el => { const t = el && document.getElementById(el.dataset.to); if (t) goTo(t.getBoundingClientRect().top + scrollY); };
  box.addEventListener("pointerdown", e => { down = { x: e.clientX, y: e.clientY, ox: field.ox, oy: field.oy }; moved = 0; box.setPointerCapture(e.pointerId); });
  box.addEventListener("pointermove", e => {
    if (!down) return;
    const dx = e.clientX - down.x, dy = e.clientY - down.y; moved = Math.max(moved, Math.hypot(dx, dy));
    if (moved < 6) return;
    box.classList.add("is-drag"); field.ox = down.ox + dx; field.oy = down.oy + dy; drawField();
  });
  box.addEventListener("pointerup", e => { if (down && moved < 6) open(document.elementsFromPoint(e.clientX, e.clientY).map(n => n.closest(".fi")).find(Boolean)); down = null; box.classList.remove("is-drag"); });
  box.addEventListener("pointercancel", () => { down = null; box.classList.remove("is-drag"); });
  box.addEventListener("keydown", e => {
    const k = { ArrowLeft: [60, 0], ArrowRight: [-60, 0], ArrowUp: [0, 60], ArrowDown: [0, -60] }[e.key];
    if (k && e.target === box) { field.ox += k[0]; field.oy += k[1]; drawField(); e.preventDefault(); }
  });
  box.addEventListener("click", e => { if (e.detail === 0) open(e.target.closest(".fi")); });
})();

/* ---------------- brand story: old and new logo side by side, then the logo colors wipe up ---------------- */
const ROLO = [
  { k: "Evolution", bg: "#ffffff", fg: C.petrol.hex, cols: [
    { k: "2004–2018", old: "gl/logo-2004.svg", bg: "#ffffff", h: "Our Brand Evolution", p: "The Haworth logotype and design have evolved organically over time, showing the shift from a furniture manufacturer to a premium solutions provider." },
    { k: "2019", bg: C.gray.hex, fg: C.petrol.hex, h: "Our Mark in the World", p: "Our logo stands out in the global landscape of commercial interiors. It communicates our stature as a leader in our industry and one of the largest privately owned furniture companies in the world." },
  ] },
  { k: "Corporate", bg: "#ffffff", fg: C.red.hex, u: "Bright Red on white", b: "Business cards, stationery, ID badge, name badge", h: "Logo Color Usage: Corporate", p: "The red logo is used in corporate communication where the main content is information about Haworth." },
  { k: "Corporate", bg: C.red.hex, fg: C.gray.hex, u: "Gray Tint on Bright Red", h: "Logo Color Usage: Corporate", p: "Use Bright Red as an accent (e.g., logo or small callout); note that it’s also used for the business card background." },
  { k: "Standard", bg: C.cream.hex, fg: C.petrol.hex, u: "Petrol Black on Cream Tint", b: "Marketing collateral, presentations, white papers, case studies, website", h: "Logo Color Usage: Standard", p: "The Petrol Black or knock-out neutral logo is used when the content and subject are products or activities or when the logo appears with photography or illustration." },
  { k: "Standard", bg: C.petrol.hex, fg: C.cream.hex, u: "Knock-out Cream Tint on Petrol Black", b: "Marketing collateral, presentations, white papers, case studies, website", h: "Logo Color Usage: Standard", p: "The Petrol Black or knock-out neutral logo is used when the content and subject are products or activities or when the logo appears with photography or illustration." },
  { k: "Expressive", bg: C.dblue.hex, fg: C.bblue.hex, u: "Bright Blue on Dark Blue", b: "Fairs and special events, social media", h: "Logo Color Usage: Expressive", p: "The expressive logo is applied in special cases where items require more flexibility and expression in their identity. Any color in the Haworth palette can be selectively applied to the logo." },
  { k: "Expressive", bg: C.dgreen.hex, fg: C.bgreen.hex, u: "Bright Green on Dark Green", b: "Fairs and special events, social media", h: "Logo Color Usage: Expressive", p: "The expressive logo is applied in special cases where items require more flexibility and expression in their identity. Any color in the Haworth palette can be selectively applied to the logo." },
  { k: "Expressive", bg: C.dred.hex, fg: C.borange.hex, u: "Bright Orange on Dark Red", b: "Fairs and special events, social media", h: "Logo Color Usage: Expressive", p: "The expressive logo is applied in special cases where items require more flexibility and expression in their identity. Any color in the Haworth palette can be selectively applied to the logo." },
  { k: "Expressive", bg: C.terra.hex, fg: C.bcream.hex, u: "Bright Cream on Dark Terracotta", b: "Fairs and special events, social media", h: "Logo Color Usage: Expressive", p: "The expressive logo is applied in special cases where items require more flexibility and expression in their identity. Any color in the Haworth palette can be selectively applied to the logo." },
];
scene("story", {
  init(s) {
    s.box = $(".wipe", s.el); s.ink = null;
    s.tiles = ROLO.map((t, i) => {
      const el = h("div", "wl"); el.style.background = t.bg; el.style.color = t.fg; el.style.zIndex = i;
      const text = x => `<p class="desc-h">${x.h}</p><p class="desc-p">${x.p}</p>`;
      el.innerHTML = t.cols
        ? `<div class="wl-cols">${t.cols.map(x => `<div class="wl-col" style="background:${x.bg}"><div class="wl-mark">${x.old ? `<img class="wl-old" src="${x.old}" alt="Haworth logotype, ${x.k}">` : WM("wl-new")}</div><p class="wl-n">${x.k}</p><div class="wl-t">${text(x)}</div></div>`).join("")}</div>`
        : WM("wl-wm") + `<div class="wl-d">${text(t)}</div><div class="wl-c"><p class="wl-n">${t.u}</p>${t.b ? `<p>${t.b}</p>` : ""}</div>`;
      s.box.appendChild(el); return el;
    });
  },
  update(p, s) {
    const idx = p * (ROLO.length - 1); let top = 0;
    s.tiles.forEach((el, i) => {
      const e = i === 0 ? 1 : easeIO(clamp((idx - i + 1 - .3) / .7)), r = (1 - e) * 100;
      el.style.visibility = e <= 0 ? "hidden" : "visible";
      el.style.clipPath = `inset(${r}% 0 0 0)`;
      if (e > .96) top = i;
    });
    s.light = lum(ROLO[top].bg.length === 7 ? ROLO[top].bg : "#ffffff") > .4;
  },
});

/* ---------------- 04 logo lab and don'ts ---------------- */
(() => {
  const NOTES = {
    clear: "X is defined as the area around a logotype that excludes other graphics and typography. Allow for at least double the height (x) clearspace around all sides of the logotype.",
    min: "Files will be provided of the standard logotype (12 pt) as well as the minimum size. The majority of applications require the standard logo size, with stated exceptions where a minimum size logo is appropriate.",
    place: "The logotype acts as a visual anchor and should always be placed toward the top and left-aligned in both print and digital applications. All margins should adhere to the (x) logic and apply appropriate usage (1x, 2x, 3x) depending on scale of the logotype.",
    sub: "Sub-brands like Haworth Collection and Haworth Health emphasize the Haworth logo and do not require additional design for differentiation. For sub-brand, use the Haworth logotype followed by descriptors set in Plantin.",
    tm: "A registered trademark (®) is used in conjunction with Haworth logo at least once within each application. Recommended placement: in footer with legal text at minimum height.",
  };
  const stage = $(".lab-stage"), note = $(".lab-note");
  note.textContent = NOTES.clear;
  $$(".lab-tabs button").forEach(b => b.addEventListener("click", () => {
    $$(".lab-tabs button").forEach(x => x.setAttribute("aria-selected", x === b));
    stage.dataset.mode = b.dataset.mode; note.textContent = NOTES[b.dataset.mode];
  }));

  const D = [
    ["Do not use drop shadows on the logotype", "filter:drop-shadow(5px 6px 0 rgba(54,61,77,.35))"],
    ["Do not cut off the logotype", "", "cut"],
    ["Do not rotate, invert, spin, angle, or pivot the logotype", "transform:rotate(-8deg)"],
    ["Do not stretch the logotype", "transform:scaleY(.62)"],
    ["Do not enclose the logotype in a shape", "border:2px solid currentColor;padding:5% 6%;width:72%;aspect-ratio:auto"],
    ["Do not type the logotype", "", "typed"],
    ["Do not outline the logotype", "", "outline"],
    ["Do not fade into the background with type on top", "opacity:.32", "fade"],
    ["Don’t use more than one logo per visual surface", "", "two"],
    ["Do not use gradients in the logotype", "", "grad"],
    ["Try to avoid a background that makes the logo illegible", "", "busy"],
    ["Do not use colors outside of the Haworth palette", "color:#A45BD8"],
  ];
  const ul = $(".donts");
  D.forEach(([t, css, kind]) => {
    let w = `<div class="dont-w" style="${css}">${WM()}</div>`;
    if (kind === "cut") w = `<div class="dont-w" style="overflow:hidden;place-items:start center;aspect-ratio:409.6/33">${WM()}</div>`;
    if (kind === "outline") w = `<div class="dont-w">${WM().replace("<svg", '<svg style="fill:none;stroke:currentColor;stroke-width:1.1px"')}</div>`;
    if (kind === "grad") w = `<div class="dont-w">${WM().replace("<svg", '<svg style="fill:url(#bad-grad)"')}</div>`;
    if (kind === "typed") w = `<span class="dont-o" style="font-size:clamp(20px,2.4vw,34px)">HAWORTH</span>`;
    if (kind === "fade") w += '<span class="dont-o" style="font-size:clamp(17px,1.7vw,24px)">Organic Workspace</span>';
    if (kind === "two") w = `<div class="dont-w" style="width:40%;place-self:start;margin:12% 0 0 12%">${WM()}</div><div class="dont-w" style="width:34%;position:absolute;right:8%;bottom:14%">${WM()}</div>`;
    ul.appendChild(h("li", "dont", `<div class="dont-t"${kind === "busy" ? ' style="background:url(gl/p52-2.webp) center/cover"' : ""}>${w}<i class="dont-x"></i></div><p>${t}</p>`));
  });
})();

/* ---------------- 05 type styles, letter spacing (pages 44 and 45) ---------------- */
(() => {
  const F = [
    ["xc", 40, 36, "Founders Grotesk Headline", "Founders Grotesk Bold XCnd", "Reserved for the most important item on the page. Maximum 24 characters per line composed in maximum two lines."],
    ["md", 22, 24, "Founders Grotesk Large Title", "Founders Grotesk Medium", "For titles in publications, brochures, i.e customer story. Maximum 24 characters per line."],
    ["md", 15, 18, "Founders Grotesk Medium Title", "Founders Grotesk Medium", "For titles within copy, e.g., white paper. Maximum 30 characters in a maximum of 1 line."],
    ["fg", 10, 12, "Founders Grotesk Standard Text", "Founders Grotesk Regular", "For technical body copy and information e.g. dates, time."],
    ["fg", 8, 10, "Founders Grotesk Subtext", "Founders Grotesk Regular", "For captions, texts in diagrams, running titles, and short supportive copy."],
  ], P = [
    ["pl", 24, 30, "Plantin Large Text", "Plantin MT Pro Regular", "For emphasis on messaging. Maximum 24 characters per line. Two line max. Plantin MT Pro is not used for headlines."],
    ["pl", 14, 18, "Plantin Medium Text", "Plantin MT Pro Regular", "For pull quotes and quotes within copy, and short paragraphs not spanning more than one page."],
    ["pl", 9.65, 12, "Plantin Standard Text", "Plantin MT Pro Regular", "For body copy in messaging or long copy blocks spanning multiple pages. Plantin MT Pro is not used for captions and subheads."],
  ];
  const row = ([f, pt, ld, t, n, u]) => `<div class="sp"><p class="sp-t f-${f}" style="--pt:${pt};--ld:${ld}">${t}</p><div class="sp-n"><p><b>${pt} pt</b></p><p><b>Leading ${ld} pt</b></p><p>${n}</p><p>${u}</p></div></div>`;
  $(".spec").innerHTML = [...F, ...P].map(row).join("");
  $(".ls").innerHTML = [["xc", "Founders Grotesk Bold XCnd"], ["md", "Founders Grotesk Medium"], ["fg", "Founders Grotesk Regular"], ["pl", "Plantin MT Pro Regular"]]
    .map(([f, n]) => `<div class="ls-r"><p class="sp-n"><b>${n}</b></p><p class="f-${f}"><span>Just Right</span><span style="letter-spacing:-.05em">Too Tight</span><span style="letter-spacing:.07em">Too Loose</span></p></div>`).join("");
})();

/* ---------------- 06 colour deck ---------------- */
const DECK = ["gray", "cream", "petrol", "dred", "terra", "dgreen", "dblue", "red", "bblue", "borange", "bcream", "bgreen"];
const copy = (txt, b) => {
  const done = () => { b.textContent = "Copied"; clearTimeout(b._t); b._t = setTimeout(() => b.textContent = "Copy", 1400); };
  const old = () => { const t = h("textarea"); t.value = txt; t.style.cssText = "position:fixed;top:0;opacity:0"; document.body.appendChild(t); t.select(); const ok = document.execCommand("copy"); t.remove(); b.focus({ preventScroll: true }); if (ok) done(); };
  navigator.clipboard ? navigator.clipboard.writeText(txt).then(done, old) : old();
};
scene("color", {
  init(s) {
    s.box = $(".cols", s.el);
    s.cards = DECK.map((key, j) => {
      const c = C[key], el = h("div", j ? "cc" : "cc is-open"); el.style.background = c.hex; el.style.color = onColor(c.hex);
      const codes = [["HEX", c.hex], ["RGB", c.rgb], ["CMYK", c.cmyk], ["PMS", `${c.pms} U / C`]];
      el.innerHTML = `<div class="cc-in"><h3 class="cc-n">${c.n}</h3><p class="cc-g">${c.g}</p><div class="cc-v">${codes.map(([k, v]) => `<span>${k}</span><span>${v}</span><button type="button" data-v="${v}" aria-label="Copy ${k} ${v}">Copy</button>`).join("")}</div></div><button type="button" class="cc-go" aria-label="${c.n}"></button>`;
      $$("[data-v]", el).forEach(b => b.addEventListener("click", () => copy(b.dataset.v, b)));
      // opening a color moves the page to its place in the row, so scrolling up or down carries on from there
      $(".cc-go", el).addEventListener("click", () => {
        const top = s.el.getBoundingClientRect().top + scrollY, run = s.el.offsetHeight - innerHeight;
        goTo(top + run * j / (DECK.length - 1));
      });
      s.box.appendChild(el); return el;
    });
  },
  update(p, s) {
    const at = Math.round(p * (DECK.length - 1)); // one color is always fully open
    s.cards.forEach((el, i) => el.classList.toggle("is-open", i === at));
  },
});

/* ---------------- modular layout (pages 42 and 43), drawn from the grid's own measurements ---------------- */
(() => {
  const PT = "#363D4D", WMK = (x, y, w, c) => `<svg x="${x}" y="${y}" width="${w}" height="${w * 49.51 / 409.6}" viewBox="0 0 409.6 49.51" color="${c}"><use href="#wm"/></svg>`;
  const T = (f, size, lead, x, y, c, lines, end) => `<text class="f-${f}" font-size="${size}" fill="${c}"${end ? ' text-anchor="end"' : ""}>${lines.map((l, i) => `<tspan x="${x}" y="${(y + i * lead).toFixed(1)}">${l}</tspan>`).join("")}</text>`;
  const I = (src, x, y, w, hh) => `<image href="gl/${src}.webp" x="${x}" y="${y}" width="${w}" height="${hh}" preserveAspectRatio="xMidYMid slice"/>`;
  const R = (x, y, w, hh, c) => `<rect x="${x}" y="${y}" width="${w}" height="${hh}" fill="${c}"/>`;
  const S = "Sample layout", TI = "#FFBFA0", VENUE = ["June, Thursday 6", "6–8 pm", "The Haworth Showroom", "Merchandise Mart | Suite 312"];
  const bar = (t, n) => T("md", 11, 0, 263.8, 37.8, PT, [t]) + T("md", 11, 0, 930, 37.8, PT, [n], 1);
  const F = {
    p: { w: 612, h: 792, m: 36, g: 12, items: [
      ["Half–half, with margins", "rows", R(36, 396, 540, 360, TI)],
      [S, "rows", WMK(36, 36, 102, PT) + T("xc", 40, 36, 36.6, 95.6, PT, ["Cabana Lounge"]) + T("pl", 9.65, 12, 312.4, 83.6, PT, ["The redesign organizes the floor area into three zones. A", "former porch, previously a setback space in front of the", "entrance, has been reclaimed to provide more interior square", "footage for displays but also to push the reception back,", "creating a new place for greeting visitors. A new makerspace", "highlights Haworth’s manufacturing capabilities, while an", "operational knitting machine spits out textiles used in the", "company’s furnishings. Finally, what used to be a temporary", "café is now permanent, reflecting the social-engagement", "trend in workplaces today."]) + T("md", 8, 10, 312.4, 341.9, PT, ["NeoCon 2019"]) + T("fg", 8, 10, 312.4, 351.9, PT, ["Cabana comprises a number of", "modular parts that can be pieced", "together to create a personalizable,", "cocoonlike working environment."]) + I("p52-6", 36, 396, 540, 360)],
      ["1 to 3, with margins", "rows", R(36, 216, 540, 540, TI)],
      [S, "rows", WMK(36, 36, 102, PT) + T("xc", 40, 36, 36.6, 95.6, PT, ["Active Components Upper Storage"]) + T("fg", 10, 12, 576, 47.6, PT, ["Workspaces"], 1) + I("lay-storage", 36, 216, 540, 540)],
      ["Half-half bleed color or image background", "half", R(0, 396, 612, 396, TI)],
      [S, "halves", R(0, 0, 612, 396, C.dblue.hex) + R(0, 396, 612, 396, C.bblue.hex) + WMK(36, 36, 131, C.bblue.hex) + T("xc", 81.85, 73.7, 36.5, 140.4, C.bblue.hex, ["Welcome to", "Social Spaces"]) + T("pl", 23.94, 28.7, 36.5, 302.5, C.bblue.hex, ["Social spaces are flexible, communal,", "and inspiring, so people can pause,", "gather, connect, and refresh."]) + T("md", 23.94, 28.7, 36.5, 446.9, C.dblue.hex, VENUE)],
      ["Full bleed color or image background", "cols", R(0, 0, 612, 792, TI)],
      [S, "cols", I("lay-chair", 0, 0, 612, 792) + WMK(36, 36, 131, C.bcream.hex) + T("xc", 81.85, 73.7, 36.4, 140.4, C.bcream.hex, ["Welcome to", "Social Spaces"]) + T("md", 23.94, 28.7, 36.4, 666, C.bcream.hex, VENUE)],
      ["Modular fourths, with margins", "rows"],
      ["Modular half, full bleed", "half"],
    ] },
    l: { w: 960, h: 540, m: 30, g: 24, items: [
      ["1 to 3, with margins", "cols", R(261, 30, 669, 480, TI)],
      [S, "cols", WMK(30, 30, 84, PT) + bar("What’s Your Organizational Culture?", "P. 5") + T("md", 16, 20, 30, 126, PT, ["Engagement stands out", "as a top business driver for", "leaders to address."]) + I("lay-culture", 261, 60, 669, 450)],
      [S, "cols", WMK(30, 30, 84, PT) + bar("Out Is the New In", "P. 35") + I("lay-forest", 30, 119, 207, 272) + T("pl", 24, 30, 263.8, 130.3, PT, ["“Our bodies relax in pleasant, natural", "surroundings because they evolved there.", "Our senses are adapted to interpret", "information about plants and streams,", "not traffic and high-rises.”"]) + T("fg", 16, 20, 263.8, 285.5, PT, ["National Geographic"])],
      ["1 to 3, full bleed", "bleed", R(261, 0, 699, 540, TI)],
      [S, "bleed", R(0, 0, 261, 540, PT) + I("lay-cover", 261, 0, 699, 540) + WMK(30, 30, 84, C.bcream.hex) + T("xc", 42, 38, 30, 138, C.bcream.hex, ["What’s Your", "Organizational", "Culture?"]) + T("fg", 16, 20, 30, 510, C.bcream.hex, ["Month 1, 2019"])],
      [S, "bleed", I("lay-elephant", 0, 0, 237, 540) + WMK(30, 30, 84, PT) + bar("What’s Your Organizational Culture?", "P. 36") + T("pl", 24, 30, 263.8, 130.8, PT, ["“We now regard keeping higher vertebrates in old-", "fashioned, barren cages as inhumane. We outlawed", "the old zoos and replaced them with exquisite", "reproductions of natural animal environments, but", "we keep humans in inhumane environments. We give", "them a computer with a nice screensaver and maybe", "a poster of a potted plant, and if (the building) is", "energy efficient, we call it ‘Gold’.”"]) + T("md", 16, 20, 263.8, 387.7, PT, ["Stephen Kellert"]) + T("fg", 16, 20, 263.8, 407.7, PT, ["Yale University"])],
    ] },
  };
  const lines = ({ w, h: hh, m, g }, kind) => {
    const c = (w - 2 * m - 3 * g) / 4, x1 = w - m, y1 = hh - m; let d = "", b = "";
    const box = (y, y2) => { d += `M${m} ${y}H${x1}V${y2}H${m}z`; for (let n = 0; n < 3; n++) [m + (n + 1) * c + n * g, m + (n + 1) * (c + g)].forEach(x => { const e = kind === "bleed" && n === 0 ? m : 0; d += `M${x} ${y - e}V${y2 + e}`; }); };
    if (kind === "halves") { box(m, hh / 2 - m); box(hh / 2 + m, y1); } else box(m, y1);
    if (kind === "rows") [1, 2, 3].forEach(n => d += `M${m} ${m + n * (hh - 2 * m) / 4}H${x1}`);
    if (kind === "half") d += `M0 ${hh / 2}H${w}`;
    if (w === 612) for (let y = m + 12; y < y1; y += 12) b += `M${m} ${y}H${x1}`;
    return `<path class="lay-b" d="${b}"/><path class="lay-g" d="${d}"/>`;
  };
  for (const k in F) {
    const f = F[k], box = $(`[data-lay=${k}]`);
    rail($(".lay-r", box), f.items.map(([cap, kind, art = ""]) => h("figure", "", `<svg viewBox="0 0 ${f.w} ${f.h}" role="img" aria-label="${cap}"><rect width="${f.w}" height="${f.h}" fill="#fff"/>${art}${lines(f, kind)}</svg><figcaption>${cap}</figcaption>`)), $(".h3", box).textContent);
  }
})();

/* ---------------- photography ---------------- */
const list = x => Array.isArray(x) ? `<ul class="desc-ul">${x.map(t => `<li>${t}</li>`).join("")}</ul>` : `<p class="desc-p">${x}</p>`;
$(".prin").innerHTML = Object.entries(PRINCIPLES).map(([g, x]) => `<div><h3>${g}</h3>${list(x)}</div>`).join("");
rail($("#photo .rail-here"), Object.entries(PHOTOS).map(([g, ims]) => { const el = h("article", "pc",
  `<div class="pc-i">${ims.map(([src, ar, cap, sweep]) => `<img src="${src}" alt="${cap}" style="--ar:${ar}"${sweep ? ' class="is-sweep"' : ""} loading="lazy" decoding="async">`).join("")}</div>
   <div class="pc-t"><h3>${g}</h3>${list(PHOTO_G[g])}</div>`); el.style.setProperty("--ars", ims.reduce((n, x) => n + x[1], 0)); return el; }), "photography guidelines");

/* ---------------- inspiration ---------------- */
rail($("#inspiration .rail-here"), ILLUS.map(it => h("figure", "wa", `<img src="${it.src}" alt="${it.s} by ${it.by}" style="aspect-ratio:${it.ar}" loading="lazy" decoding="async"><figcaption><b>${it.by}</b>${it.s}</figcaption>`)), "inspiration");

/* ---------------- icons ---------------- */
(() => {
  const g = $(".ic-grid");
  ICONS.forEach(([nm, label, wide]) => g.appendChild(h("li", "ic" + (wide ? " is-wide" : ""), `<i style="--m:${iconUrl(nm)}"></i><p>${label}</p>`)));
})();

/* ---------------- 12 voice (pages 70 and 71) ---------------- */
(() => {
  const V = [
    { k: "Own Your Expertise", h: "Confident", t: "Essential, Direct, Actionable, Expert, Rigorous", bg: "dblue", fg: "bcream",
      say: ["See what’s next", "Haworth is a global leader in workplace design", "Our award-winning Zody chair is the only chair patented for dual lumbar adjustment"] },
    { k: "Say It Simply", h: "Warm", t: "Collaborative, Considerate, Human, Empathic, Intuitive", bg: "terra", fg: "cream",
      say: ["We work with you to help your workplace culture evolve", "How can we help you?"] },
    { k: "Showcase Deep Thinking", h: "Insightful", t: "Creative, Dynamic, Visionary, Considered", bg: "dgreen", fg: "bgreen",
      say: ["How can culture shape space?", "When art meets science", "Inspired by nature, made for collaboration"] },
  ];
  const box = $(".voices");
  V.forEach(v => {
    const el = h("article", "vc");
    el.style.setProperty("--vbg", hex(v.bg)); el.style.setProperty("--vfg", hex(v.fg));
    el.innerHTML = `<p class="vc-k">${v.k}</p><h3 class="vc-h">${v.h}</h3><p class="vc-t">${v.t}</p>
      <div class="vc-say">${v.say.map(x => `<p>${x}</p>`).join("")}</div>`;
    box.appendChild(el);
  });
})();

/* ---------------- 13 business cards, both sides (page 77); contact details are the guidelines' own placeholders ---------------- */
(() => {
  const front = (bg, fg) => `<div class="bc" style="background:${hex(bg)};color:${hex(fg)}">${WM()}</div>`;
  const back = (c, n, t, sub) => `<div class="bc bc-b"><div class="bc-sub" style="color:${hex(c)}">${WM()}${sub ? "<span>collection</span>" : ""}</div><p class="bc-n">${n}</p><p class="bc-t">${t}<br><br>T ### ### ####<br>C ### ### ####<br><br>One Haworth Center, Holland, MI 49423-9576 USA</p></div>`;
  const N = "Name and Last Name", T = "Title/Position";
  $(".bcards").innerHTML = [
    ["Standard Business Card", front("red", "gray"), back("red", N, T)],
    ["Bilingual Business Card", back("red", N, T), back("red", '<span class="bc-zh">姓名</span>', '<span class="bc-zh">職位</span>')],
    ["Sub-Brand Business Card", front("petrol", "cream"), back("petrol", N, T, 1)],
  ].map(([c, a, b]) => `<figure>${a}${b}<figcaption>${c}</figcaption></figure>`).join("");
})();

/* ---------------- applications ---------------- */
// the Haworth website prototype itself, live and scrollable, in a browser window beside a phone
function siteMock(src) {
  const page = (w, name) => `<div class="mk-v" data-w="${w}"><iframe src="${src}" title="Haworth website, ${name}" loading="lazy"></iframe></div>`;
  const el = h("div", "mk", `<div class="mk-b"><div class="mk-c" aria-hidden="true"><i></i><i></i><i></i></div>${page(1440, "desktop")}</div><div class="mk-p">${page(390, "mobile")}</div>`);
  const fit = new ResizeObserver(es => es.forEach(({ target: v }) => {
    if (!v.clientWidth) return;
    const w = +v.dataset.w, k = v.clientWidth / w, top = w === 390 ? 54 * k : 0;
    v.firstChild.style.cssText = `top:${top}px;width:${w}px;height:${(v.clientHeight - top) / k}px;transform:scale(${k})`;
  }));
  $$(".mk-v", el).forEach(v => fit.observe(v));
  return el;
}
APPS.forEach(a => {
  const el = h("div", "ap" + (a.set ? " is-set" : ""), `<div class="ap-t"><h3 class="h3">${a.g}</h3>${a.d ? `<p>${a.d}</p>` : ""}</div>`); $(".apps").appendChild(el);
  if (a.site) el.appendChild(siteMock(a.site));
  else if (a.set) el.appendChild(h("div", "so" + (a.set.length === 1 ? " is-one" : ""), a.set.map(k => story(k, 1)).join("")));
  else { el.style.setProperty("--ht", a.ht); rail(el, a.items.map(it => h("figure", "ac", `<div class="ac-i" style="--ar:${it.ar};aspect-ratio:${it.ar}"><img src="${it.src}" alt="${a.g}: ${it.cap}" loading="lazy" decoding="async"></div><figcaption>${it.cap}</figcaption>`)), a.g.toLowerCase()); }
});

/* ---------------- infographics: each one draws itself once ---------------- */
(() => {
  const box = $(".ig"); box.classList.add("ig-js");
  const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add("is-in"); io.unobserve(e.target); } }), { rootMargin: "0px 0px -18% 0px", threshold: .15 });
  $$(".ig-f", box).forEach(x => io.observe(x));
})();

/* ---------------- the bar takes its ink from the ground under it, and marks the current chapter ---------------- */
const marks = $$(".bar-nav [data-for]"), secs = $$("main > section"), here = $(".bar-here"); let secNow = null;
function tickBar() {
  const at = y => secs.find(e => { const r = e.getBoundingClientRect(); return r.top <= y && r.bottom > y; });
  const top = at(34), sc = top && scenes[top.id];
  const light = !!top && (top.id === "inspiration" || !!(sc && sc.light));
  document.body.classList.toggle("on-light", light);
  document.body.classList.toggle("on-insp", !!top && top.id === "inspiration");
  document.body.classList.toggle("on-flat", !!top && top.id === "story");
  const cur = at(innerHeight * .4); if (cur === secNow || !cur) return; secNow = cur;
  const m = marks.find(b => b.dataset.for.split(" ").includes(cur.id));
  marks.forEach(b => b.classList.toggle("is-here", b === m)); here.textContent = m ? m.dataset.name : "";
}

/* ---------------- one pass per scroll, nothing runs while the page is still ---------------- */
let queued = false;
const draw = () => { queued = false; tickScenes(); tickBar(); };
const kick = () => { if (!queued) { queued = true; requestAnimationFrame(draw); } };
addEventListener("scroll", kick, { passive: true });
let fw = 0;
addEventListener("resize", () => { if (innerWidth !== fw) { fw = innerWidth; buildField(); } for (const id in scenes) scenes[id].drawn = false; kick(); });
fw = innerWidth; buildField(); draw();
})();
