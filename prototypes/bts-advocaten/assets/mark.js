/* The BTS wordmark in motion. Hairlines find the letters, corner blocks select them, the name folds to B T S and opens again.
   Used by the website's front page (OPEN, once) and by the brand book (LOOP). Every line is measured from the live type.
     const m = BTSMark(word, stage, "open" | "loop");  m.play(); m.pause(); m.seek(seconds) */
window.BTSMark = (word, stage, name) => {
  const SCORES = {
    // each track: [second, value] pairs, eased between
    loop: { end: 10, loop: true,
      lines: [[.6, 0], [1.5, 1], [7.3, 1], [8.1, 0]], frame: [[1.4, 0], [2, 1], [7.1, 1], [7.5, 0]], ink: [[0, 3]],
      fade: [[2.4, 0], [3.2, 1], [5.8, 1], [6.8, 0]], fold: [[2.9, 0], [3.8, 1], [5.3, 1], [6.2, 0]], inner: [[3.7, 0], [4.2, 1], [5, 1], [5.4, 0]] },
    open: { end: 3.9, loop: false,
      lines: [[0, 0], [.7, 1], [3.1, 1], [3.8, 0]], frame: [[.6, 0], [1, 1], [3, 1], [3.4, 0]], ink: [[.3, 0], [1.1, 3]],
      fade: [[2.2, 1], [3.1, 0]], fold: [[1.8, 1], [2.6, 0]], inner: [[1, 0], [1.3, 1], [1.6, 1], [1.9, 0]] }
  };
  const S = SCORES[name], KEY = [0, 10, 13];   // B(ektesevic) T(er) S(teeg)
  const clamp = v => Math.min(1, Math.max(0, v)), mix = (a, b, p) => a + (b - a) * p;
  const ease = p => p < .5 ? 8 * p ** 4 : 1 - (-2 * p + 2) ** 4 / 2;
  const at = (k, t) => {
    const a = S[k]; if (t <= a[0][0]) return a[0][1];
    for (let i = 1; i < a.length; i++) if (t < a[i][0]) return mix(a[i - 1][1], a[i][1], (k === "ink" ? p => p : ease)((t - a[i - 1][0]) / (a[i][0] - a[i - 1][0])));
    return a[a.length - 1][1];
  };

  // one box per letter, with the kerning of the unbroken line put back
  const nodes = [], walk = document.createTreeWalker(word, NodeFilter.SHOW_TEXT);
  while (walk.nextNode()) if (walk.currentNode.data.trim()) nodes.push(walk.currentNode);
  const left = (n, i) => { const r = document.createRange(); r.setStart(n, i); r.setEnd(n, i + 1); return r.getBoundingClientRect().left; };
  const letters = [];
  nodes.map(n => [n, [...n.data].map((c, i) => c.trim() ? left(n, i) : null)]).forEach(([n, was]) => {
    const text = n.data, frag = document.createDocumentFragment(), row = [];
    const px = parseFloat(getComputedStyle(n.parentElement).fontSize);
    [...text].forEach((c, i) => {
      if (!c.trim()) return frag.append(c);
      const el = document.createElement("span"); el.textContent = c; el.setAttribute("aria-hidden", "true");
      el.style.cssText = "display:inline-block;position:relative"; frag.append(el); row.push([el, was[i]]);
    });
    n.replaceWith(frag);
    const now = row.map(([el]) => el.getBoundingClientRect().left);
    row.forEach(([el, x], i) => { if (i) el.style.marginLeft = ((x - row[i - 1][1]) - (now[i] - now[i - 1])) / px + "em"; letters.push({ el }); });
  });

  letters.forEach((l, i) => { if (!KEY.includes(i)) l.el.style.willChange = "opacity"; });

  const rig = document.createElement("div"), part = css => { const d = document.createElement("i"); d.style.cssText = "position:absolute;left:0;top:0;background:currentColor;opacity:0;will-change:transform,opacity;" + css; rig.append(d); return d; };
  rig.setAttribute("aria-hidden", "true"); rig.className = "bts-rig";
  rig.style.cssText = "position:absolute;inset:0;overflow:hidden;pointer-events:none;color:#ec180e";
  const V = [0, 1].map(() => part("width:1px;height:100%")), H = [0, 1].map(() => part("height:1px;width:100%"));
  const I = [0, 1].map(() => part("width:1px;height:100%")), Q = [0, 1, 2, 3].map(() => part(""));
  stage.append(rig);

  const ctx = document.createElement("canvas").getContext("2d");
  let M, t = 0, last = 0, raf = 0;
  const measure = () => {
    letters.forEach(l => { l.el.style.transform = ""; });
    const s = stage.getBoundingClientRect();
    letters.forEach(l => {
      const cs = getComputedStyle(l.el), r = l.el.getBoundingClientRect(); ctx.font = `${cs.fontSize} ${cs.fontFamily}`;
      const g = ctx.measureText(l.el.textContent), up = (r.height - g.fontBoundingBoxAscent - g.fontBoundingBoxDescent) / 2 + g.fontBoundingBoxAscent;
      l.x = r.left - s.left; l.y = r.top - s.top + up;
      l.l = l.x - g.actualBoundingBoxLeft; l.r = l.x + g.actualBoundingBoxRight; l.t = l.y - g.actualBoundingBoxAscent; l.b = l.y + g.actualBoundingBoxDescent;
      l.el.style.transformOrigin = `0 ${up}px`;
    });
    const all = f => letters.map(f), full = [Math.min(...all(l => l.l)), Math.min(...all(l => l.t)), Math.max(...all(l => l.r)), Math.max(...all(l => l.b))];
    const cs = getComputedStyle(letters[0].el), em = parseFloat(cs.fontSize); ctx.font = `${cs.fontSize} ${cs.fontFamily}`;
    const w = ctx.measureText("BTS"), cap = ctx.measureText("B").actualBoundingBoxAscent, wide = w.actualBoundingBoxLeft + w.actualBoundingBoxRight;
    const k = Math.min(2.3, .62 * s.width / wide), cx = (full[0] + full[2]) / 2, cy = (full[1] + full[3]) / 2;
    const x0 = cx - wide * k / 2, base = cy + cap * k / 2, ox = x0 + w.actualBoundingBoxLeft * k;
    const go = ["", "B", "BT"].map(p => ox + ctx.measureText(p).width * k);
    letters.forEach(l => { l.n = (l.l - full[0]) / (full[2] - full[0]); });
    M = { W: s.width, H: s.height, em, full, key: [x0, cy - cap * k / 2, x0 + wide * k, base], k, go, base, pad: em * .2, q: Math.max(7, em * .15) };
  };

  const draw = () => {
    const v = {}; ["lines", "frame", "ink", "fade", "fold", "inner"].forEach(k => { v[k] = at(k, t); });
    const fx = 1 - (1 - v.fold) ** 2, fy = v.fold ** 2, fk = v.fold ** 1.5;   // the lines part before the letters spread, so none cross
    letters.forEach((l, i) => {
      const j = KEY.indexOf(i);
      if (j < 0) { l.el.style.opacity = clamp(1 - (v.fade * 1.7 - .7 * (1 - l.n))); return; }   // the far end goes first
      l.el.style.opacity = clamp(v.ink - j);
      l.el.style.transform = v.fold ? `translate(${mix(0, M.go[j] - l.x, fx)}px,${mix(0, M.base - l.y, fy)}px) scale(${mix(1, M.k, fk)})` : "";
    });
    const b = M.full.map((n, i) => mix(n, M.key[i], i % 2 ? fy : fx) + (i < 2 ? -M.pad : M.pad)), far = 1 - v.lines;
    const px = n => Math.round(n), put = (el, x, y, o) => { el.style.transform = `translate(${px(x)}px,${px(y)}px)`; el.style.opacity = o; };
    put(V[0], mix(b[0], 0, far), 0, v.lines * .55); put(V[1], mix(b[2], M.W, far), 0, v.lines * .55);
    put(H[0], 0, mix(b[1], 0, far), v.lines * .55); put(H[1], 0, mix(b[3], M.H, far), v.lines * .55);
    I.forEach((el, i) => put(el, mix(M.go[i + 1], i ? b[2] : b[0], 1 - v.inner), 0, v.inner * .55));
    Q.forEach((el, i) => {
      el.style.width = el.style.height = px(M.q) + "px";
      put(el, i % 2 ? b[2] : b[0] - M.q, i > 1 ? b[3] : b[1] - M.q, clamp(v.frame * 4 - [0, 2, 1, 3][i]));
    });
  };
  const tick = now => {
    t += Math.min(.2, (now - last) / 1000); last = now;
    if (t >= S.end) { if (S.loop) t %= S.end; else { t = S.end; draw(); raf = 0; return; } }
    draw(); raf = requestAnimationFrame(tick);
  };
  measure(); draw();
  new ResizeObserver(() => { measure(); draw(); }).observe(stage);
  return {
    play() { if (!raf) { last = performance.now(); raf = requestAnimationFrame(tick); } },
    pause() { cancelAnimationFrame(raf); raf = 0; },
    seek(s) { t = s; draw(); }
  };
};
