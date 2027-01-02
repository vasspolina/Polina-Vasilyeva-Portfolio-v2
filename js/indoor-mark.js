/* Indoor Plant Care: the mark as living matter. Every drop is the exact drop of the logo at every moment: it moves, turns and
   grows, but is never redrawn, and nothing ever connects one drop to another.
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
  const drop = (x, y, c, o) => Object.assign({ x, y, c, s: 1, a: 0 }, o);
  const home = o => HOME.map(h => drop(h[0], h[1], h[2], o));

  /* one drop, the drop of the logo */
  const shape = (g, d) => {
    if (d.s < .01) return;
    const r = R;
    g.save(); g.translate(d.x, d.y); g.rotate(d.a); g.scale(d.s, d.s); g.beginPath();
    g.moveTo(0, TIP);
    g.bezierCurveTo(11.77, 29.82, r, 17.67, r, 0);
    g.bezierCurveTo(r, -16.27, 16.25, -29.46, 0, -29.46); g.bezierCurveTo(-16.25, -29.46, -r, -16.27, -r, 0);
    g.bezierCurveTo(-r, 17.67, -11.77, 29.46, 0, TIP);
    g.fillStyle = d.c; g.fill();
    if (d.soak > 0) { /* a second colour spreading in from one side */
      g.clip(); g.beginPath(); g.arc(-Math.cos(d.from) * r, -Math.sin(d.from) * r, d.soak * 88, 0, TAU); g.fillStyle = d.c2; g.fill();
    }
    g.restore();
  };
  /* a frame: the drops, each on its own, never joined */
  const paint = (g, f) => f.drops.forEach(d => shape(g, d));

  /* one large drop takes its place on the right and the other three come up beside it. p 0 drop, 1 mark */
  const divide = (p, big = 1.7) => {
    const k = io(seg(p, .05, .6)), from = [.52, .68, .6];
    return { drops: HOME.map((h, i) => i === 3 ? drop(h[0] * k, mix(MID, h[1], k), h[2], { s: mix(big, 1, k) }) : drop(h[0], h[1], h[2], { s: out(seg(p, from[i], from[i] + .3)) })) };
  };

  const scenes = {
    /* pushed off balance, the mark swings on its lowest tip and comes to rest */
    stabilize: { T: 6.4, still: .62, at: t => {
      const swing = u => u <= 0 ? 0 : u < .6 ? .46 * io(u / .6) : .46 * Math.exp(-(u - .6) * .6) * Math.cos((u - .6) * 4.3) * (1 - seg(u, 4.6, 5.6));
      return { drops: home().map(d => {
        const px = 0, py = 88.6, high = (py - d.y) / 148, a = swing(t - high * .07), x = d.x - px, y = d.y - py;
        return drop(px + x * Math.cos(a) - y * Math.sin(a), py + x * Math.sin(a) + y * Math.cos(a), d.c, { a: a + (swing(t - .1) - a) });
      }) };
    } },
    /* a drop of water falls in and passes from the top through the sides to the bottom */
    replenish: { T: 4.5, still: 1.5, at: t => {
      const D = home(), fall = Math.pow(seg(t, .5, 1.15), 2), sink = io(seg(t, 1.12, 1.6));
      const pulse = c => { const k = seg(t, c, c + 1.15); return Math.sin(k * Math.PI) * .13; };
      D[0].s += pulse(1.15); D[2].s += pulse(1.6); D[3].s += pulse(1.6); D[1].s += pulse(2.1);
      D[0].y += Math.sin(seg(t, 1.12, 1.9) * TAU) * 3 * (1 - seg(t, 1.12, 1.9));
      if (t > .5 && sink < 1) D.unshift(drop(0, mix(-250, -114, fall) + 18 * sink, WATER, { a: Math.PI, s: .62 * (1 - sink) }));
      return { drops: D };
    } },
    /* every drop moves on to the next place */
    refresh: { T: 7.2, still: .8, at: t => {
      const n = Math.floor(t / 1.8), u = t - n * 1.8, order = [0, 3, 1, 2];
      return { drops: order.map((h, i) => {
        const k = io(seg(u, .1, 1.2)), f = -Q + (i + n + k) * Q, r = 47.37 + 14 * Math.sin(k * Math.PI); /* the ring opens so the drops pass clear of each other */
        return k === 0 || k === 1 ? drop(...HOME[order[(i + n + k) % 4]].slice(0, 2), HOME[h][2]) : drop(r * Math.cos(f), MID + r * Math.sin(f), HOME[h][2], { s: 1 - .1 * Math.sin(k * Math.PI) });
      }) };
    } },
    /* the drops go one by one, a plant comes up leaf by leaf, each leaf a drop, and gives way to the mark again */
    rejuvenate: { T: 8.2, still: 4.4, at: t => {
      const D = [], kin = [2, 3, 1, 0, 2, 3, 0];
      [1, 2, 3, 0].forEach((h, i) => { const s = 1 - hump(t, .4 + i * .14, .9 + i * .14, 6.5 + i * .14, 7.2 + i * .14); D.push(drop(HOME[h][0], HOME[h][1], HOME[h][2], { s })); });
      for (let i = 0; i < 7; i++) { /* leaves alternate up the stem, the last one stands upright */
        const way = i === 6 ? 0 : i % 2 ? 1 : -1, size = mix(.74, .6, i / 6), up = [0, 27, 53, 79, 104, 129, 150][i];
        const s = size * clamp(back(seg(t, 1.5 + i * .27, 2.4 + i * .27)), 0, 1.06) * (1 - io(seg(t, 5.5 + (6 - i) * .07, 6.1 + (6 - i) * .07)));
        const a = way * 1.05 + Math.sin(t * 1.9 - i * .35) * .04 * hump(t, 3.2, 4, 4.8, 5.6), l = TIP * s + 6;
        D.push(drop(Math.sin(a) * l, 116 - up - Math.cos(a) * l, HOME[kin[i]][2], { s, a }));
      }
      return { drops: D };
    } },
    /* one colour soaks from drop to drop, then each keeps its own */
    imbue: { T: 7.6, still: 5.1, at: t => {
      const D = home(), order = [2, 0, 1, 3], dirs = { 2: 0, 0: -.79, 1: .79, 3: 0 }, lag = { 2: 0, 0: .55, 1: .55, 3: 1.1 };
      order.forEach(i => {
        const d = D[i], own = d.c, a = seg(t, .9 + lag[i], 1.9 + lag[i]), b = seg(t, 4 + lag[i] * .8, 5 + lag[i] * .8), l = Math.sin(a * Math.PI) + Math.sin(b * Math.PI);
        d.from = dirs[i]; d.s = 1 + l * .07;
        if (b > 0) { d.c = WATER; d.c2 = own; d.soak = io(b); } else { d.c2 = WATER; d.soak = io(a); }
        if (b >= 1) { d.c = own; d.soak = 0; }
      });
      return { drops: D };
    } },
    /* in a row, each at its own pace, until they move as one */
    harmonize: { T: 8, still: 3.2, at: t => {
      const side = hump(t, .4, 1.3, 6.6, 7.5), across = hump(t, .8, 1.5, 6.4, 7.2), level = hump(t, 1.3, 2, 5.9, 6.6), order = [2, 0, 1, 3], amp = hump(t, 1.5, 2.4, 5.3, 6.2), one = io(seg(t, 3, 4.8));
      return { drops: order.map((h, i) => {
        const H = HOME[h], wave = Math.sin(t * 2.6 - mix([0, 2.1, 4.4, 1.2][i], i * .75, one)) * 23 * amp, go = i % 3 ? across : side;
        return drop(mix(H[0], (i - 1.5) * 65, go), mix(H[1], MID, level) + wave, H[2]);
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
        D.push(drop(mix(n[0], p.x, k), mix(n[1], p.y, k), H[2], { a: a * k, s: mix(1, .86, k) }));
      });
      /* after the quarter turn each drop sits one place on: the colours travel home while the flower is open */
      if (t > 2.4) D.slice(4).forEach((d, i) => { d.c = tint(d.c, HOME[order[(i + 1) % 4]][2], io(seg(t, 2.6, 4.2))); });
      return { drops: D };
    } },
    /* slow breath: the drops draw close without touching, and open again */
    soothe: { T: 5.6, still: 2.6, at: t => {
      const b = (1 - Math.cos(t / 5.6 * TAU)) / 2, e = mix(1.2, .94, b);
      return { drops: home().map(d => drop(d.x * e, MID + (d.y - MID) * e, d.c)) };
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
  return { R, HOME, MID, COLORS: [FERN, LEAF, MOSS, BLOOM, WATER], scenes, paint, shape, drop, divide, stage, play, io, seg, mix, clamp, tint, still };
})();
