/* Furniture.com prototype: menus, search, location, rails, filters and the product page. */
(() => {
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const D = JSON.parse($("#data").textContent), Q = new URLSearchParams(location.search);
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches, smooth = still ? "auto" : "smooth";
  const mem = { get: k => { try { return sessionStorage.getItem(k); } catch (e) { return null; } }, set: (k, v) => { try { sessionStorage.setItem(k, v); } catch (e) {} } };
  const el = (t, c, x) => { const n = document.createElement(t); if (c) n.className = c; if (x != null) n.textContent = x; return n; };
  const price = p => `<span class="price"><sup>$</sup>${p}<sup>.92</sup></span>`;
  const cat = n => "seating.html?c=" + encodeURIComponent(n);

  /* dialogs */
  $$("[data-open]").forEach(b => b.addEventListener("click", () => { const d = document.getElementById(b.dataset.open); d.showModal(); if (d.id === "search") { fill(""); $("input", d).focus(); } }));
  $$("dialog").forEach(d => d.addEventListener("click", e => { if (e.target === d || e.target.closest("[data-close]")) d.close(); }));

  /* location */
  const setCity = c => { $$("[data-city]").forEach(n => n.textContent = c); $$(".cities button").forEach(b => b.setAttribute("aria-pressed", b.textContent === c)); mem.set("city", c); };
  ["Atlanta", "Miami", "Dallas", "Charlotte", "Houston", "New York"].forEach(c => { const b = el("button", "", c); b.type = "button"; b.onclick = () => { setCity(c); $("#where").close(); }; $(".cities").append(b); });
  setCity(mem.get("city") || "Atlanta");

  /* mega menu: hover, click and keyboard */
  const tabs = $$(".nav-b"); let t;
  const show = b => tabs.forEach(x => x.setAttribute("aria-expanded", x === b));
  tabs.forEach(b => {
    const li = b.parentElement;
    li.addEventListener("pointerenter", e => { if (e.pointerType !== "mouse") return; clearTimeout(t); t = setTimeout(() => show(b), tabs.some(x => x.getAttribute("aria-expanded") === "true") ? 0 : 110); });
    li.addEventListener("pointerleave", e => { if (e.pointerType !== "mouse") return; clearTimeout(t); t = setTimeout(() => show(null), 180); });
    b.addEventListener("click", e => { clearTimeout(t); show(e.detail && matchMedia("(hover:hover)").matches ? b : b.getAttribute("aria-expanded") === "true" ? null : b); });
  });
  document.addEventListener("keydown", e => { if (e.key === "Escape") show(null); });
  document.addEventListener("click", e => { if (!e.target.closest(".nav")) show(null); });

  /* search */
  const res = $(".s-res");
  function fill(q) {
    q = q.trim().toLowerCase(); res.innerHTML = "";
    const has = n => !q || q.split(/\s+/).every(w => n.toLowerCase().includes(w.replace(/s$/, "")));
    const cs = D.cats.filter(c => has(c[0])), ps = Object.entries(D.prod).filter(([, p]) => has(p.n)), rs = q ? D.rooms.filter(has) : [];
    if (cs.length) { res.append(el("h2", "", "Categories")); cs.forEach(([n, i, c]) => { const a = el("a"); a.href = cat(n); a.innerHTML = `<span class="disc">${D.icons[i]}</span>`; a.append(n); res.append(a); }); }
    if (ps.length) { res.append(el("h2", "", "Products")); ps.forEach(([k, p]) => { const a = el("a"); a.href = "sofa.html?p=" + k; a.innerHTML = `<img src="img/${p.img}.webp" alt="">`; a.append(p.n); res.append(a); }); }
    if (rs.length) { res.append(el("h2", "", "Rooms")); rs.forEach(n => { const a = el("a", "", n); a.href = cat(n); res.append(a); }); }
    if (!res.children.length) res.append(el("p", "", "Nothing found. Try sofa, storage or lighting."));
  }
  $(".s-form input").addEventListener("input", e => fill(e.target.value));
  $(".s-form").addEventListener("submit", e => { e.preventDefault(); const a = $("a", res); if (a) location.href = a.href; });

  /* rails: scrolled by hand, with the deck's progress line underneath */
  $$(".rail").forEach(r => {
    const s = $(".rail-s", r), p = $(".rail-p", r), i = $("i", p);
    const sync = () => { const m = s.scrollWidth - s.clientWidth; p.style.visibility = m > 2 ? "" : "hidden"; i.style.width = Math.max(18, 100 * s.clientWidth / s.scrollWidth * .52) + "%"; i.style.transform = `translateX(${m > 0 ? s.scrollLeft / m * (p.clientWidth - i.offsetWidth) : 0}px)`; };
    s.addEventListener("scroll", sync, { passive: true }); addEventListener("resize", sync); addEventListener("load", sync); sync();
    const to = e => { const b = p.getBoundingClientRect(), w = i.offsetWidth; s.scrollLeft = (e.clientX - b.left - w / 2) / (b.width - w) * (s.scrollWidth - s.clientWidth); };
    p.addEventListener("pointerdown", e => { p.setPointerCapture(e.pointerId); s.style.scrollSnapType = "none"; to(e); p.onpointermove = to; });
    ["pointerup", "pointercancel"].forEach(n => p.addEventListener(n, () => { p.onpointermove = null; s.style.scrollSnapType = ""; }));
  });

  /* home hero */
  const hs = $(".hero-s");
  if (hs) {
    const dots = $$(".dots button"), top = $(".top"); let at = 0;
    const find = () => top.classList.toggle("show-find", at > 0 || $(".hero").getBoundingClientRect().bottom < 320);
    hs.addEventListener("scroll", () => { at = Math.round(hs.scrollLeft / hs.clientWidth); dots.forEach((d, i) => d.setAttribute("aria-current", i === at)); find(); }, { passive: true });
    dots.forEach((d, i) => d.addEventListener("click", () => hs.scrollTo({ left: i * hs.clientWidth, behavior: smooth })));
    addEventListener("scroll", find, { passive: true });
    // sofa, chair, storage: the three states of the search field in the presentation
    const word = $("[data-word]"), disc = $("[data-disc]"), S = [["sofa", "sofa", "#d58ff5", "#fff"], ["chair", "chair", "var(--navy)", "#fff"], ["storage", "sideboard", "var(--amber)", "#fff"]]; let k = 0;
    if (!still) setInterval(() => { if (document.hidden || at || $("dialog[open]")) return; k = (k + 1) % 3; word.classList.add("is-off"); setTimeout(() => { word.textContent = S[k][0]; disc.innerHTML = D.icons[S[k][1]]; disc.style.background = S[k][2]; disc.style.color = S[k][3]; word.classList.remove("is-off"); }, 800); }, 7000);
  }

  /* listing */
  const grid = $(".grid");
  if (grid) {
    const c = Q.get("c"); if (c) { $$("[data-title]").forEach(n => n.textContent = c); document.title = c + ", Furniture.com"; }
    const all = [...grid.children], form = $("#filters"), sort = $("[data-sort]"), btn = $("[data-filters]"), lab = $(".dk", btn);
    const uniq = Object.keys(D.prod).map(k => all.find(n => n.dataset.k === k));
    const lay = () => { let col = 0; [...grid.children].forEach(n => { if (n.matches(".promo")) { col = 0; return; } n.classList.toggle("is-l", col % 2 === 0); col++; }); };
    const run = () => {
      const cs = $$(".sw input:checked", form).map(i => i.value), max = +$("[name=max]:checked", form).value, by = sort.value;
      const on = cs.length || max < 9999 || by;
      let l = all;
      if (on) { l = uniq.filter(n => (!cs.length || cs.includes(n.dataset.k)) && +n.dataset.price < max); if (by) l.sort((a, b) => by === "name" ? a.dataset.name.localeCompare(b.dataset.name) : (a.dataset.price - b.dataset.price) * (by === "up" ? 1 : -1)); }
      grid.classList.toggle("is-plain", !!on); grid.replaceChildren(...(l.length ? l : [el("p", "", "No sofas match. Clear a filter to see more.")]));
      $("[data-count]").textContent = on ? l.length : 429; lay();
    };
    form.addEventListener("change", e => { if (e.target.name === "ms") sort.value = e.target.value; run(); });
    form.addEventListener("reset", () => setTimeout(() => { sort.value = ""; run(); }));
    form.addEventListener("submit", e => e.preventDefault());
    sort.addEventListener("change", run);
    btn.addEventListener("click", () => { form.hidden = !form.hidden; btn.setAttribute("aria-expanded", !form.hidden); lab.textContent = form.hidden ? "Show filters" : "Hide filters"; });
    lay();
  }
  $$("[data-quick]").forEach(b => b.addEventListener("click", () => {
    const k = b.dataset.quick, p = D.prod[k];
    $(".q-body").innerHTML = `<img src="img/${p.img}.webp" alt=""><h2>${p.n}</h2><p>Rooms To Go</p>${price(p.p)}<br><a class="btn" href="sofa.html?p=${k}">View product</a>`; $("#quick").showModal();
  }));

  /* product page */
  const gal = $(".gal");
  if (gal) {
    const k = Q.get("p"), p = D.prod[k];
    if (p && k !== "sun") {
      const w = p.n.split(" "); const h = $("[data-name]"); h.textContent = w[0]; h.append(el("br"), w.slice(1).join(" ")); document.title = p.n + ", Furniture.com";
      $("[data-was]").remove(); const pr = $("[data-price]"); pr.className = ""; pr.innerHTML = price(p.p);
      $$("figure", gal).slice(1).forEach(f => f.remove()); const im = $("img", gal); im.src = `img/${p.img}.webp`; im.alt = p.n; gal.classList.add("is-one"); $(".a-fin").remove();
      const same = $(`.r-prod .prod[data-k="${k}"]`); if (same) same.remove();
    } else { const s = $('.r-prod .prod[data-k="sun"]'); if (s) s.remove(); }
    dispatchEvent(new Event("resize"));
    const figs = $$("figure", gal), dots = $(".gal-d"); if (figs.length > 1) figs.forEach((f, i) => dots.append(el("i", i ? "" : "on")));
    gal.addEventListener("scroll", () => { const n = Math.round(gal.scrollLeft / gal.clientWidth); [...dots.children].forEach((d, i) => d.classList.toggle("on", i === n)); }, { passive: true });
    $$(".fin").forEach(b => b.addEventListener("click", () => {
      $$(".fin").forEach(x => x.setAttribute("aria-pressed", x === b)); $("[data-finname]").textContent = b.dataset.n;
      $$("img[data-base]", gal).forEach(i => { if (i.dataset.base !== "sun-room") i.src = `img/${i.dataset.base}${b.dataset.fin ? "-" + b.dataset.fin : ""}.webp`; });
      if (gal.scrollWidth > gal.clientWidth + 4) gal.scrollTo({ left: 0, behavior: smooth });
    }));
    $$(".sizes button").forEach(b => b.addEventListener("click", () => { $$(".sizes button").forEach(x => x.setAttribute("aria-pressed", x === b)); $("[data-sizename]").textContent = b.textContent; }));
    $("[data-go]").addEventListener("click", () => { $(".note").textContent = "You would finish this order at Rooms To Go. The prototype stops here."; });
  }
  $$('a[href="#"]').forEach(a => a.addEventListener("click", e => e.preventDefault()));
})();
