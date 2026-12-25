(() => {
  const V = window.LP_VEG, by = Object.fromEntries(V.map(v => [v.id, v])), $ = s => document.querySelector(s);
  const esc = s => s.replace(/&/g, "&amp;").replace(/</g, "&lt;");
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches;

  // A form and its text. Every printed line keeps its own start, slope and length.
  let n = 0;
  const forms = v => v.parts.map(p => p.ell
    ? `<ellipse rx="${p.ell[2]}" ry="${p.ell[3]}" transform="translate(${p.ell[0]} ${p.ell[1]}) rotate(${p.ell[4]})" fill="${p.c}"/>`
    : `<path d="${p.d}" fill="${p.c}" fill-rule="evenodd"${p.t ? ` transform="translate(${p.t})"` : ""}/>`).join("");
  const lines = v => v.text.map(b => {
    const st = `font-size="${b.s}" fill="${b.c}" font-weight="${b.w || 400}"`;
    if (b.path) { const id = `lp${++n}`; return `<path id="${id}" d="${b.path}" fill="none"/><text ${st}><textPath href="#${id}">${esc(b.l[0][0])}</textPath></text>`; }
    return b.l.map(([t, x, y, x1, y1]) => {
      if (x1 === undefined) return `<text ${st} x="${x}" y="${y}" xml:space="preserve">${esc(t)}</text>`;
      const w = Math.hypot(x1 - x, y1 - y), a = Math.atan2(y1 - y, x1 - x) * 180 / Math.PI;
      return `<text ${st} transform="translate(${x} ${y}) rotate(${a.toFixed(1)})" textLength="${w.toFixed(0)}" lengthAdjust="spacingAndGlyphs">${esc(t)}</text>`;
    }).join("");
  }).join("");
  const draw = v => `<svg viewBox="${v.box.join(" ")}" width="${v.box[2]}" height="${v.box[3]}">${v.text.length ? "" : `<title>${esc(v.alt)}</title>`}${forms(v)}${lines(v)}</svg>`;

  // Intro. id, left and top in % of the screen, height in vmax
  const wide = [["contents", 36, -9, 58], ["issue", -5, 2, 58], ["gourd", 82, 6, 54], ["potato", 25, 47, 40], ["cookbook", 20, -24, 38], ["horoscope", 52, 58, 44], ["cookies", 1, 62, 44]];
  const tall = [["contents", 10, 22, 48], ["issue", -34, -5, 44], ["gourd", 46, 56, 50], ["cookbook", 44, -8, 36], ["potato", -24, 58, 38], ["horoscope", -6, 82, 32]];
  const patch = $(".patch");
  const lay = () => {
    const vm = Math.max(innerWidth, innerHeight) / 100;
    patch.innerHTML = (innerWidth < innerHeight ? tall : wide).map(([id, x, y, h], i) => {
      const v = by[id], H = h * vm;
      return `<svg viewBox="${v.box.join(" ")}" style="left:${x}%;top:${y}%;height:${H}px;width:${H * v.box[2] / v.box[3]}px"><g style="--i:${i}">${forms({ parts: v.parts.filter(p => !p.t) })}</g></svg>`;
    }).join("");
  };
  lay();
  let w0 = innerWidth; addEventListener("resize", () => { if (innerWidth !== w0) { w0 = innerWidth; lay(); } });
  // the forms can be pushed around by hand
  patch.addEventListener("pointerdown", e => {
    const s = e.target.closest("svg"); if (!s || e.pointerType === "touch") return;
    e.preventDefault(); patch.append(s); s.classList.add("is-held"); s.querySelector("g").style.animation = "none";
    const x = e.clientX - (s._x || 0), y = e.clientY - (s._y || 0);
    const mv = m => { s._x = m.clientX - x; s._y = m.clientY - y; s.style.setProperty("--x", s._x + "px"); s.style.setProperty("--y", s._y + "px"); };
    const up = () => { s.classList.remove("is-held"); removeEventListener("pointermove", mv); removeEventListener("pointerup", up); };
    addEventListener("pointermove", mv); addEventListener("pointerup", up);
  });

  // The row
  const size = { issue: 76, gourd: 76, cookbook: 74, cookies: 78, kafka: 40, "bd-09": 58, cabbage: 56, horoscope: 70, cucumber: 54, garlic: 52, potato: 70 };
  $(".row").innerHTML = V.filter(v => v.id !== "contents").map(v => `<figure class="item" style="--h:${size[v.id]}vh"><button type="button" data-id="${v.id}" aria-haspopup="dialog">${draw(v)}</button><figcaption><span>${esc(v.cap)}</span>${v.by ? `<span>${esc(v.by === "Polina and Jacob" ? v.by : "by " + v.by)}</span>` : ""}</figcaption></figure>`).join("");
  $("#contents").innerHTML = draw(by.contents);
  // on a phone the drawing is cut to its own edge, so the margin is the same 16px for all
  if (matchMedia("(max-width: 760px)").matches) document.querySelectorAll(".item svg").forEach(s => { const b = s.getBBox(); s.setAttribute("viewBox", `${b.x} ${b.y} ${b.width} ${b.height}`); s.setAttribute("width", b.width); s.setAttribute("height", b.height); });

  // Opened large
  const big = $(".big");
  $(".row").addEventListener("click", e => {
    const b = e.target.closest("button"); if (!b) return; const v = by[b.dataset.id];
    // small print comes out at about 18px on a desk screen and 15px on a phone
    const s = Math.min(...v.text.map(t => t.s), 40), k = v.text.length ? s : 0;
    $(".big-in").innerHTML = draw(v); $(".big-in").style.cssText = `--w:${k ? v.box[2] * 19 / k : 760}px;--m:${k ? v.box[2] * 15 / k : 0}px`;
    big.showModal(); big.scrollTo(0, 0);
  });
  $(".shut").addEventListener("click", () => big.close());
  big.addEventListener("click", e => { if (!e.target.closest("svg")) big.close(); });

  new IntersectionObserver(e => document.body.classList.toggle("is-about", e[e.length - 1].isIntersecting), { rootMargin: "0px 0px -88% 0px" }).observe($(".about"));
  new IntersectionObserver(e => document.body.classList.toggle("is-past", !e[e.length - 1].isIntersecting), { threshold: .25 }).observe($(".intro"));
})();
