/* Pratt Young Alumni: the name made of letters you can move, turn and replace; the pattern's bars that scatter. */
(() => {
  const root = document.querySelector(".idg-ya"); if (!root) return;
  const $ = (s, r = root) => r.querySelector(s), $$ = (s, r = root) => [...r.querySelectorAll(s)], NS = "http://www.w3.org/2000/svg";
  const ABC = JSON.parse($("#ya-abc").textContent), panel = $(".ya-name"), art = $(".ya-art"), type = $(".ya-type"), first = art.innerHTML, box = art.getAttribute("viewBox");
  const S = .1245, CYCLE = ["blu", "wht", "org", "yel", "nav"], LIFT = [10, -35, 14, -26, 11, 0, 20], TURN = [0, 0, -14, 0, -6.6, 0, 16, 12, -6.6];
  const place = g => g.setAttribute("transform", `translate(${g.dataset.x} ${g.dataset.y}) rotate(${g.dataset.r})`);

  /* any name, in the spacing, turns and colour order of the T-shirt */
  const set = text => {
    const t = text.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toUpperCase().replace(/\s+/g, " ").trim();
    if (!t || t === "YOUNG ALUMNI") { art.innerHTML = first; art.setAttribute("viewBox", box); art.setAttribute("aria-label", "Young Alumni, in its turned letters"); return; }
    let i = 0, html = "", x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
    t.split(" ").forEach((word, l) => {
      const cs = [...word].filter(c => ABC[c] || c === "Q"); let x = 0;
      const row = cs.map(c => { const [w] = ABC[c === "Q" ? "O" : c], a = x + w * S / 2; x += w * S - 3; return a; });
      cs.forEach((c, n) => {
        const [w, d, e] = ABC[c === "Q" ? "O" : c], X = row[n] - x / 2, Y = l * 108 + LIFT[i % 7], r = TURN[i % 9];
        const tail = c === "Q" ? "M356 470L432 394L640 640L564 716Z" : "";
        html += `<g class="yl c-${CYCLE[(i + l) % 5]}" data-x="${X.toFixed(1)}" data-y="${Y}" data-r="${r}" transform="translate(${X.toFixed(1)} ${Y}) rotate(${r})"><path transform="matrix(${S} 0 0 ${S} ${-w / 2 * S} ${-350 * S})" stroke-width="${e}" fill-rule="evenodd" d="${d}"/>${tail ? `<path transform="matrix(${S} 0 0 ${S} ${-w / 2 * S} ${-350 * S})" d="${tail}"/>` : ""}</g>`;
        x0 = Math.min(x0, X - w * S / 2); x1 = Math.max(x1, X + w * S / 2); y0 = Math.min(y0, Y - 44); y1 = Math.max(y1, Y + 44); i++;
      });
    });
    if (!i) return;
    art.innerHTML = html; art.setAttribute("viewBox", `${x0 - 24} ${y0 - 24} ${x1 - x0 + 48} ${y1 - y0 + 48}`); art.setAttribute("aria-label", `${text.trim()}, in turned letters`);
  };
  type.addEventListener("input", () => set(type.value));

  /* drag a letter to move it, tap it to turn it */
  let held = null;
  const at = e => new DOMPoint(e.clientX, e.clientY).matrixTransform(art.getScreenCTM().inverse());
  art.addEventListener("pointerdown", e => {
    const g = e.target.closest(".yl"); if (!g) return;
    e.preventDefault(); const p = at(e); held = { g, dx: g.dataset.x - p.x, dy: g.dataset.y - p.y, sx: e.clientX, sy: e.clientY, moved: false }; art.setPointerCapture(e.pointerId);
  });
  art.addEventListener("pointermove", e => {
    if (!held) return; if (!held.moved && Math.hypot(e.clientX - held.sx, e.clientY - held.sy) < 5) return;
    held.moved = true; const p = at(e), v = art.viewBox.baseVal; held.g.dataset.x = Math.min(v.x + v.width, Math.max(v.x, p.x + held.dx)).toFixed(1); held.g.dataset.y = Math.min(v.y + v.height, Math.max(v.y, p.y + held.dy)).toFixed(1); place(held.g);
  });
  const drop = e => { if (!held) return; if (!held.moved && e.type === "pointerup") { held.g.dataset.r = +held.g.dataset.r + 15; place(held.g); } held = null; };
  art.addEventListener("pointerup", drop); art.addEventListener("pointercancel", drop);

  /* the grounds of the shirt and the pins */
  const tabs = $$(".ya-grounds button");
  tabs.forEach(b => b.addEventListener("click", () => {
    tabs.forEach(o => o.setAttribute("aria-pressed", o === b)); panel.className = panel.className.replace(/g-\w+/, "g-" + b.dataset.g);
    panel.dataset.tone = b.dataset.t; panel.dataset.ink = b.dataset.k; panel.style.setProperty("--b", b.dataset.t); panel.style.setProperty("--f", b.dataset.k); dispatchEvent(new Event("tone"));
  }));

  /* the drawing on screen, as a file */
  $(".ya-save").addEventListener("click", e => {
    const a = e.currentTarget, c = art.cloneNode(true), v = art.viewBox.baseVal, now = $$("path", art);
    $$("path", c).forEach((p, i) => { const s = getComputedStyle(now[i]); p.setAttribute("fill", s.fill); if (+p.getAttribute("stroke-width")) p.setAttribute("stroke", s.fill); });
    const bg = document.createElementNS(NS, "rect"); for (const [k, n] of [["x", v.x], ["y", v.y], ["width", v.width], ["height", v.height], ["fill", panel.dataset.tone]]) bg.setAttribute(k, n);
    c.prepend(bg); c.setAttribute("xmlns", NS); c.removeAttribute("class");
    const u = URL.createObjectURL(new Blob([new XMLSerializer().serializeToString(c)], { type: "image/svg+xml" })); a.href = u; a.download = (type.value.trim().toLowerCase().replace(/[^a-z0-9]+/g, "-") || "young-alumni") + ".svg"; setTimeout(() => { URL.revokeObjectURL(u); a.href = "#"; }, 4000);
  });

  /* the pattern: a click throws the bars again, a new place and turn for each */
  const f = $(".ya-field button"), v = $("svg", f).viewBox.baseVal, bars = $$(".yb", f);
  f.addEventListener("click", () => {
    const got = [];
    bars.forEach(b => {
      let p, n = 0; do p = [v.x + Math.random() * v.width, v.y + Math.random() * v.height]; while (++n < 30 && got.some(q => Math.hypot(q[0] - p[0], q[1] - p[1]) < 130));
      got.push(p); b.style.transform = `translate(${p[0].toFixed(1)}px,${p[1].toFixed(1)}px) rotate(${(Math.random() * 180 - 90).toFixed(1)}deg)`;
    });
  });
})();
