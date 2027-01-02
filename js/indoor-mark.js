/* Indoor Plant Care: the mark as living matter. Every drop is the exact drop of the logo; while it moves its tail can draw in
   and necks form between neighbours, stretch, pinch and part. At rest nothing is left but the logo itself.
   IndoorMark.scenes: one animation for each of the eight words on the website. */
window.IndoorMark = (() => {
  const R = 29.43, TIP = 53.02, MID = -11.8, TAU = Math.PI * 2, Q = Math.PI / 2;
  const FERN = "#027725", LEAF = "#009C1F", MOSS = "#837A02", BLOOM = "#F37702", WATER = "#0589CA";
  /* heads of the four drops, from the centre of the mark: top, bottom, left, right */
  const HOME = [[0, -59.15, MOSS], [0, 35.58, BLOOM], [-47.38, -11.8, WATER], [47.38, -11.78, LEAF]];
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), mix = (a, b, k) => a + (b - a) * k;
  const seg = (t, a, b) => clamp((t - a) / (b - a)), io = k => k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
  const out = k => 1 - Math.pow(1 - k, 3), back = k => 1 + 2.2 * Math.pow(k - 1, 3) + 1.2 * Math.pow(k - 1, 2);
  const hump = (t, a, b, c, d) => io(seg(t, a, b)) * (1 - io(seg(t, c, d)));
  const rgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
  const tint = (a, b, k) => { if (k <= 0 || a === b) return a; if (k >= 1) return b; const x = rgb(a), y = rgb(b); return "#" + x.map((v, i) => Math.round(mix(v, y[i], k)).toString(16).padStart(2, "0")).join(""); };
  const drop = (x, y, c, o) => Object.assign({ x, y, c, s: 1, a: 0, t: 1 }, o);
  const home = o => HOME.map(h => drop(h[0], h[1], h[2], o));

  /* one drop: t 1 is the drop of the logo, t 0 its round head */
  const shape = (g, d) => {
    if (d.s < .01) return;
    const t = d.t, r = R;
    g.save(); g.translate(d.x, d.y); g.rotate(d.a); g.scale(d.s, d.s); g.beginPath();
    g.moveTo(0, mix(r, TIP, t));
    g.bezierCurveTo(mix(16.25, 11.77, t), mix(r, 29.82, t), r, mix(16.25, 17.67, t), r, 0);
    g.bezierCurveTo(r, -16.27, 16.25, -29.46, 0, -29.46); g.bezierCurveTo(-16.25, -29.46, -r, -16.27, -r, 0);
    g.bezierCurveTo(-r, mix(16.25, 17.67, t), mix(-16.25, -11.77, t), mix(r, 29.46, t), 0, mix(r, TIP, t));
    g.fillStyle = d.c; g.fill();
    if (d.soak > 0) { /* a second colour spreading in from one side */
      g.clip(); g.beginPath(); g.arc(-Math.cos(d.from) * r, -Math.sin(d.from) * r, d.soak * 88, 0, TAU); g.fillStyle = d.c2; g.fill();
    }
    g.restore();
  };
  /* the colour a neck meets: the side the second colour came in by turns first, the far side last */
  const edge = (d, way) => d.soak > 0 ? tint(d.c, d.c2, clamp(Math.cos(way - d.from) < 0 ? d.soak * 6 : (d.soak - .6) * 2.5)) : d.c;

  /* the neck between two heads. gain 0 none, 1 full; it thins with distance, pinches, then draws back as two tips */
  const neck = (g, p, q, gain) => {
    const r1 = R * p.s, r2 = R * q.s, dx = q.x - p.x, dy = q.y - p.y, d = Math.hypot(dx, dy);
    if (r1 < .5 || r2 < .5 || gain <= 0 || d <= Math.abs(r1 - r2) + .5) return;
    const k = gain * clamp(1 - (d - r1 - r2) / ((r1 + r2) * .58));
    if (k <= 0) return;
    const over = d < r1 + r2, u1 = over ? Math.acos(clamp((r1 * r1 + d * d - r2 * r2) / (2 * r1 * d), -1)) : 0, u2 = over ? Math.acos(clamp((r2 * r2 + d * d - r1 * r1) / (2 * r2 * d), -1)) : 0;
    const a1 = u1 + (Q - u1) * .5 * mix(.5, 1, k), a2 = u2 + (Q - u2) * .5 * mix(.5, 1, k);
    const x1 = r1 * Math.cos(a1), y1 = r1 * Math.sin(a1), x2 = d - r2 * Math.cos(a2), y2 = r2 * Math.sin(a2);
    const m = over ? mix(r1 * Math.cos(u1), (x1 + x2) / 2, clamp(Math.abs(d) / (r1 + r2))) : r1 + (d - r1 - r2) * .5, low = over ? r1 * Math.sin(u1) : 0;
    const PINCH = .2, open = clamp((k - PINCH) / (1 - PINCH)), w = low + (Math.min(y1, y2) - low) * .72 * open;
    g.save(); g.translate(p.x, p.y); g.rotate(Math.atan2(dy, dx));
    const way = Math.atan2(dy, dx), c1 = edge(p, way), c2 = edge(q, way + Math.PI);
    if (c1 === c2) g.fillStyle = c1;
    else { const f = g.createLinearGradient(Math.min(r1, m - 1), 0, Math.max(d - r2, m + 1), 0); f.addColorStop(0, c1); f.addColorStop(1, c2); g.fillStyle = f; }
    const h1 = Math.max(0, m - x1) * .62, h2 = Math.max(0, x2 - m) * .62, t1 = [Math.sin(a1) * h1 * .8, Math.cos(a1) * h1 * .8], t2 = [Math.sin(a2) * h2 * .8, Math.cos(a2) * h2 * .8];
    g.beginPath();
    if (k > PINCH || over) {
      g.moveTo(x1, -y1); g.bezierCurveTo(x1 + t1[0], -y1 + t1[1], m - h1, -w, m, -w); g.bezierCurveTo(m + h2, -w, x2 - t2[0], -y2 + t2[1], x2, -y2);
      g.lineTo(x2, y2); g.bezierCurveTo(x2 - t2[0], y2 - t2[1], m + h2, w, m, w); g.bezierCurveTo(m - h1, w, x1 + t1[0], y1 - t1[1], x1, y1);
    } else {
      const e = k / PINCH, l = mix(r1, m, e), n = mix(d - r2, m, e);
      const b1 = (l - x1) * .62, b2 = (x2 - n) * .62, v1 = b1 / Math.tan(a1), v2 = b2 / Math.tan(a2);
      g.moveTo(x1, -y1); g.quadraticCurveTo(x1 + b1, -y1 + v1, l, 0); g.quadraticCurveTo(x1 + b1, y1 - v1, x1, y1);
      g.moveTo(x2, -y2); g.quadraticCurveTo(x2 - b2, -y2 + v2, n, 0); g.quadraticCurveTo(x2 - b2, y2 - v2, x2, y2);
    }
    g.fill(); g.restore();
  };
  /* a frame: drops, and either one gain for every pair or a list of pairs */
  const paint = (g, f) => {
    const D = f.drops;
    if (f.links) f.links.forEach(([i, j, k]) => neck(g, D[i], D[j], k));
    else if (f.wet > 0) for (let i = 0; i < D.length; i++) for (let j = i + 1; j < D.length; j++) neck(g, D[i], D[j], f.wet);
    D.forEach(d => shape(g, d));
  };

  /* one drop divides in two, then four. p 0 drop, 1 mark */
  const divide = (p, big = 1.7) => {
    const a = io(seg(p, .1, .6)), b = io(seg(p, .32, .86)), tail = 1 - hump(p, 0, .2, .66, 1), s = mix(big, 1, io(seg(p, .05, .7))), c = seg(p, .5, .82);
    return { wet: 1 - io(seg(p, .7, .97)), drops: HOME.map((h, i) => { const k = i < 2 ? b : a; return drop(h[0] * k, MID + (h[1] - MID) * k, tint(LEAF, h[2], c), { s, t: tail }); }) };
  };

  const scenes = {
    /* pushed off balance, the mark swings on its lowest tip and comes to rest */
    stabilize: { T: 6.4, still: .62, at: t => {
      const swing = u => u <= 0 ? 0 : u < .6 ? .46 * io(u / .6) : .46 * Math.exp(-(u - .6) * .6) * Math.cos((u - .6) * 4.3) * (1 - seg(u, 4.6, 5.6));
      return { wet: 0, drops: home().map(d => {
        const px = 0, py = 88.6, high = (py - d.y) / 148, a = swing(t - high * .16), x = d.x - px, y = d.y - py;
        return drop(px + x * Math.cos(a) - y * Math.sin(a), py + x * Math.sin(a) + y * Math.cos(a), d.c, { a: a + (swing(t - .22) - a) * 1.1 });
      }) };
    } },
    /* a drop of water falls in and passes from the top through the sides to the bottom */
    replenish: { T: 4.5, still: 1.5, at: t => {
      const D = home(), fall = Math.pow(seg(t, .5, 1.15), 2), sink = io(seg(t, 1.12, 1.6));
      const pulse = c => { const k = seg(t, c, c + 1.15); return Math.sin(k * Math.PI) * .24; };
      D[0].s += pulse(1.15); D[2].s += pulse(1.6); D[3].s += pulse(1.6); D[1].s += pulse(2.1);
      D[0].y += Math.sin(seg(t, 1.12, 1.9) * TAU) * 7 * (1 - seg(t, 1.12, 1.9));
      D.forEach((d, i) => { const k = (d.s - 1) / .24; d.t = 1 - .55 * k; });
      if (t > .5 && sink < 1) D.unshift(drop(0, mix(-250, -88, fall) + 26 * sink, WATER, { a: Math.PI, s: .62 * (1 - sink), t: 1 - sink }));
      return { wet: hump(t, .95, 1.5, 2.7, 3.7), drops: D };
    } },
    /* every drop moves on to the next place */
    refresh: { T: 7.2, still: .8, at: t => {
      const n = Math.floor(t / 1.8), u = t - n * 1.8, order = [0, 3, 1, 2];
      const wet = hump(u, .05, .45, .85, 1.35);
      return { wet, drops: order.map((h, i) => {
        const k = io(seg(u, .1, 1.2)), f = -Q + (i + n + k) * Q;
        return k === 0 || k === 1 ? drop(...HOME[order[(i + n + k) % 4]].slice(0, 2), HOME[h][2]) : drop(47.37 * Math.cos(f), MID + 47.37 * Math.sin(f), HOME[h][2], { t: 1 - hump(u, .05, .35, .9, 1.45), s: 1 - .1 * Math.sin(k * Math.PI) });
      }) };
    } },
    /* the mark draws into a seed, a plant comes up from it leaf by leaf, and folds back into the mark */
    rejuvenate: { T: 8.2, still: 4.4, at: t => {
      const down = io(seg(t, .5, 1.5)), fold = seg(t, 5.3, 7.3), D = [];
      const leaves = [];
      for (let i = 0; i < 7; i++) { /* leaves alternate up the stem, the last one stands upright */
        const side = i === 6 ? 0 : i % 2 ? 1 : -1, s = mix(.94, .66, i / 6), a = side * mix(1.02, .8, i / 5), ty = 112 - [0, 27, 53, 78, 102, 125, 140][i];
        leaves.push([0, 0, a, s, 1.5 + i * .27, ty]);
      }
      /* the four drops become these leaves; the others bud, and fold away into the drop of their colour */
      const from = { 0: 2, 1: 3, 2: 1, 6: 0 }, kin = [2, 3, 1, 0, 2, 3, 0];
      leaves.forEach((l, i) => {
        const g = back(seg(t, l[4], l[4] + .9)), near = kin[i], h = HOME[near], k = io(clamp(fold * 1.5 - (6 - i) * .08));
        const sway = Math.sin(t * 1.9 - i * .35) * .05 * hump(t, 3.2, 4, 4.8, 5.6), seedY = 79;
        const own = i in from, a = l[2] + sway, lx = Math.sin(a) * TIP * l[3], ly = l[5] - Math.cos(a) * TIP * l[3];
        let x, y, s, ang, tail = 1, c = h[2];
        if (i === 6) { /* the bud rides up as the stem grows */
          const up = io(seg(t, 1.5, 3.7)); x = mix(h[0], 0, down) + lx * up; y = mix(mix(h[1], seedY - 24, down), ly, up); s = mix(mix(1, .82, down), l[3], up); ang = sway * up; tail = 1 - Math.sin(down * Math.PI) * .9;
        } else if (t < l[4]) { if (!own) return; x = mix(h[0], 0, down); y = mix(h[1], seedY - 24, down); s = mix(1, near === 1 ? .9 : .82, down); ang = 0; tail = 1 - Math.sin(down * Math.PI) * .9; if (down === 1 && near !== 1) s = .8; }
        else { const q = Math.min(g, 1.06); x = lx * q; y = mix(own ? 55 : l[5], ly, q); s = own ? mix(.8, l[3], q) : l[3] * q; ang = a * q; }
        if (k > 0) { x = mix(x, h[0], k); y = mix(y, h[1], k); ang = mix(ang, 0, k); s = own ? mix(s, 1, k) : s * (1 - seg(k, .55, 1)); tail = 1 - Math.sin(k * Math.PI) * .6; }
        D.push(drop(x, y, c, { s, a: ang, t: tail }));
      });
      return { wet: Math.max(hump(t, .5, .9, 1.3, 2), hump(t, 6.3, 6.7, 6.8, 7.4)), drops: D };
    } },
    /* one colour soaks through the joined drops, then each keeps its own */
    imbue: { T: 7.6, still: 5.1, at: t => {
      const D = home(), order = [2, 0, 1, 3], dirs = { 2: 0, 0: -.79, 1: .79, 3: 0 }, lag = { 2: 0, 0: .55, 1: .55, 3: 1.1 };
      order.forEach(i => {
        const d = D[i], own = d.c, a = seg(t, .9 + lag[i], 1.9 + lag[i]), b = seg(t, 4 + lag[i] * .8, 5 + lag[i] * .8), l = Math.sin(a * Math.PI) + Math.sin(b * Math.PI);
        d.from = dirs[i]; d.s = 1 + l * .07; d.t = 1 - hump(t, .3, .9, 5.3, 6.3) * .45;
        if (b > 0) { d.c = WATER; d.c2 = own; d.soak = io(b); } else { d.c2 = WATER; d.soak = io(a); }
        if (b >= 1) { d.c = own; d.soak = 0; }
      });
      return { wet: hump(t, .3, 1, 5.6, 6.6), drops: D };
    } },
    /* in a row, each at its own pace, until they move as one */
    harmonize: { T: 8, still: 3.2, at: t => {
      const line = hump(t, .5, 1.5, 6.3, 7.4), order = [2, 0, 1, 3], amp = hump(t, 1.1, 2, 5.6, 6.5), one = io(seg(t, 3, 4.8));
      return { wet: hump(t, .6, 1.5, 6.3, 7.2), drops: order.map((h, i) => {
        const H = HOME[h], wave = Math.sin(t * 2.6 - mix([0, 2.1, 4.4, 1.2][i], i * .75, one)) * 23 * amp;
        return drop(mix(H[0], (i - 1.5) * 65, line), mix(H[1], MID, line) + wave, H[2], { t: 1 - .8 * line });
      }) };
    } },
    /* the four drops turn their tips to the middle and four more open between them */
    brighten: { T: 7, still: 3.4, at: t => {
      const k = hump(t, .5, 1.7, 5, 6.3), more = clamp(back(seg(t, 1.25, 2.2)), 0, 1.1) * (1 - io(seg(t, 4.5, 5.3))), turn = io(seg(t, 1.3, 5.2)) * Q * 1;
      const order = [0, 3, 1, 2], D = [];
      const petal = (f, rad, o) => drop(Math.cos(f) * rad, Math.sin(f) * rad, o.c, { a: Math.atan2(Math.cos(f), -Math.sin(f)), s: o.s });
      for (let i = 0; i < 4; i++) D.push(petal(-Q + (i + .5) * Q + turn, mix(34, 76, clamp(more)), { c: HOME[order[(i + 2) % 4]][2], s: .86 * more }));
      order.forEach((h, i) => {
        const f = -Q + i * Q + turn, p = petal(f, 76, { c: HOME[h][2], s: .86 }), H = HOME[h], n = HOME[order[t > 3 ? (i + 1) % 4 : i]];
        let a = [0, Q, Math.PI, -Q][i] + turn; if (t > 3) { a = [0, Q, Math.PI, -Q][i] + Q; if (a > Math.PI) a -= TAU; a += turn - Q; }
        D.push(drop(mix(n[0], p.x, k), mix(n[1], p.y, k), H[2], { a: a * k, s: mix(1, .86, k), t: 1 - Math.sin(k * Math.PI) * .5 }));
      });
      /* after the quarter turn each drop sits one place on: the colours travel home while the flower is open */
      if (t > 2.4) D.slice(4).forEach((d, i) => { d.c = tint(d.c, HOME[order[(i + 1) % 4]][2], io(seg(t, 2.6, 4.2))); });
      return { wet: hump(t, .5, 1, 1.3, 2) * .8 + hump(t, 4.9, 5.4, 5.8, 6.5) * .8, drops: D };
    } },
    /* slow breath: in until the drops join, out until they part */
    soothe: { T: 5.6, still: 2.6, at: t => {
      const b = (1 - Math.cos(t / 5.6 * TAU)) / 2, e = io(b);
      return { wet: seg(b, .12, .7), drops: home().map(d => drop(mix(d.x, d.x * .84, e), MID + mix(d.y - MID, (d.y - MID) * .84, e), d.c, { s: 1 + .1 * e, t: 1 - .96 * e })) };
    } }
  };

  /* a canvas that follows its box, and only runs while on screen */
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const stage = (box, draw, o = {}) => {
    const c = document.createElement("canvas"), g = c.getContext("2d"); c.setAttribute("aria-hidden", "true"); box.append(c);
    let w = 0, h = 0, t = 0, last = 0, seen = false, held = false, raf = 0;
    const once = dt => { const k = Math.min(2, devicePixelRatio || 1); g.setTransform(k, 0, 0, k, 0, 0); g.clearRect(0, 0, w, h); if (w && h) draw(g, w, h, t, dt); };
    const loop = now => { raf = 0; const dt = Math.min(.05, (now - last) / 1000); last = now; t += dt; once(dt); run(); };
    const run = () => { if (seen && !held && !still && !raf) raf = requestAnimationFrame(loop); };
    const start = () => { last = performance.now(); run(); };
    new ResizeObserver(() => { const k = Math.min(2, devicePixelRatio || 1); w = box.clientWidth; h = box.clientHeight; c.width = Math.round(w * k); c.height = Math.round(h * k); once(0); }).observe(box);
    new IntersectionObserver(e => { const on = e[e.length - 1].isIntersecting; if (on && !seen && o.enter) o.enter(); seen = on; if (on) start(); }, { threshold: o.threshold || 0 }).observe(box);
    return { hold(v) { held = v; if (!v) start(); }, get held() { return held; }, redraw: () => once(0), seek(v) { t = v; once(0); } };
  };
  /* one scene in a box, span = units of the mark across the box. ink: one colour instead of four */
  const play = (box, name, { span = 330, ink, shift = 0 } = {}) => {
    const s = scenes[name];
    const st = stage(box, (g, w, h, t) => {
      const f = s.at(still ? s.still : (t + shift) % s.T), k = Math.min(w, h) / span;
      if (ink) f.drops.forEach(d => { d.c = d.c2 = ink; });
      g.translate(w / 2, h / 2); g.scale(k, k); paint(g, f);
    });
    return st;
  };
  return { R, HOME, MID, COLORS: [FERN, LEAF, MOSS, BLOOM, WATER], scenes, paint, neck, shape, drop, divide, stage, play, io, seg, mix, clamp, tint, still };
})();
