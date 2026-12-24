(() => {
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const css = getComputedStyle(document.documentElement), col = n => css.getPropertyValue('--' + n).trim();
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  const rng = seed => () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  document.documentElement.classList.add('js');

  /* ---- menu: opens on hover with a mouse, on press with anything ---- */
  const nav = $('#nav'), all = $('.all'), dds = $$('.dd'), fine = matchMedia('(hover:hover) and (min-width:901px)');
  const open = (d, on) => { d.classList.toggle('open', on); $('button', d).setAttribute('aria-expanded', on); };
  const shut = except => dds.forEach(d => d !== except && open(d, false));
  const closeAll = () => { shut(); nav.classList.remove('menu'); all.setAttribute('aria-expanded', false); };
  let pointer = false;
  dds.forEach(d => {
    d.addEventListener('pointerenter', e => { if (fine.matches && e.pointerType === 'mouse') { pointer = true; shut(d); open(d, true); } });
    $('button', d).addEventListener('click', () => {
      if (pointer && fine.matches) { pointer = false; return; }   // the hover already opened it
      const on = !d.classList.contains('open'); shut(d); open(d, on);
    });
  });
  nav.addEventListener('pointerleave', () => { pointer = false; if (fine.matches) shut(); });
  all.addEventListener('click', () => { const on = nav.classList.toggle('menu'); all.setAttribute('aria-expanded', on); shut(); if (on) { const d = dds.find(d => d.classList.contains('here')); if (d) open(d, true); } });
  nav.addEventListener('click', e => { if (e.target.closest('a')) closeAll(); });
  addEventListener('keydown', e => { if (e.key === 'Escape') closeAll(); });
  document.addEventListener('pointerdown', e => { if (!nav.contains(e.target)) closeAll(); });

  /* ---- accordions ---- */
  $$('.acc').forEach(a => a.addEventListener('click', e => {
    const b = e.target.closest('h3 button'); if (!b) return;
    const it = b.closest('.it'), was = b.getBoundingClientRect().top, on = it.classList.contains('on');
    const narrow = innerWidth <= 900;
    if (on && !narrow) return;                       // one item always holds the figure
    $$('.it', a).forEach(x => { const y = x === it && !on; x.classList.toggle('on', y); $('h3 button', x).setAttribute('aria-expanded', y); });
    scrollBy({ top: b.getBoundingClientRect().top - was, behavior: 'instant' });   // the pressed row stays under the pointer
  }));

  /* ---- grid over finished artwork ---- */
  $$('.gb').forEach(b => b.addEventListener('click', () => b.setAttribute('aria-pressed', b.parentNode.classList.toggle('show'))));

  /* ---- copy a colour ---- */
  const live = $('.live'); let t;
  $$('.sw').forEach(b => b.addEventListener('click', async () => {
    try { await navigator.clipboard.writeText(b.dataset.hex); }
    catch { // clipboard API is refused inside embeds
      const f = document.createElement('textarea'); f.value = b.dataset.hex; f.style.cssText = 'position:fixed;opacity:0';
      document.body.append(f); f.select(); const ok = document.execCommand('copy'); f.remove(); b.focus({ preventScroll: true });
      if (!ok) return;
    }
    live.textContent = b.dataset.hex; live.classList.add('on'); clearTimeout(t); t = setTimeout(() => live.classList.remove('on'), 1400);
  }));

  /* ---- current chapter in the bar, current section in the menu ---- */
  const chs = $$('.ch'), links = $$('.mega a').map(a => ({ a, el: $(a.getAttribute('href')) })).filter(l => l.el);
  let queued = false, here = null;
  const tick = () => {
    queued = false; const line = innerHeight * .4;
    let cur = ''; chs.forEach(c => { if (c.getBoundingClientRect().top < line) cur = c.dataset.ch; });
    if (nav.dataset.ch !== cur) {
      nav.dataset.ch = cur; dds.forEach(d => d.classList.toggle('here', d.dataset.ch === cur));
    }
    let at = null, best = -Infinity;
    links.forEach(l => { const t = l.el.getBoundingClientRect().top; if (t < line && t > best) { best = t; at = l; } });
    if (at && at.a.closest('.dd').dataset.ch !== cur) at = null;   // on a chapter opening, before its first section
    if (at !== here) {
      if (here) here.a.removeAttribute('aria-current');
      if (at) at.a.setAttribute('aria-current', 'location');
      here = at;
    }
  };
  const ask = () => { if (!queued) { queued = true; requestAnimationFrame(tick); } };
  addEventListener('scroll', ask, { passive: true }); addEventListener('resize', ask); tick();

  /* ---- opening: the idea radiates. Drawn still; the rays only answer the pointer ---- */
  const cv = $('.hero canvas'), g = cv.getContext('2d'), R = rng(2019);
  const pal = ['terra', 'terra', 'terra', 'bcream', 'bcream', 'cream', 'dim', 'dim', 'dim'].map(n => n === 'dim' ? '#4A5266' : col(n));
  const rays = Array.from({ length: 250 }, (_, n) => {
    const d = Math.pow(R(), .8);
    return { a: n * 2.39996, d, l: .05 + R() * .13, w: .4 + R() * R() * 1.7, c: pal[R() * pal.length | 0], k: 0 };
  }).sort((a, b) => a.d - b.d);
  let W, H, mx = null, my = 0, raf = 0;
  const size = () => { const q = Math.min(2, devicePixelRatio || 1); W = cv.clientWidth; H = cv.clientHeight; cv.width = W * q; cv.height = H * q; g.setTransform(q, 0, 0, q, 0, 0); };
  const draw = () => {
    raf = 0; let busy = false;
    g.clearRect(0, 0, W, H);
    const rx = W * .36, ry = Math.max(150, H * .23), far = Math.hypot(W, H) / 2, u = Math.max(W, 700) / 1000;
    for (const r of rays) {
      const cx = Math.cos(r.a), sy = Math.sin(r.a);
      const inner = 1 / Math.hypot(cx / rx, sy / ry), from = inner + r.d * (far - inner);
      const x = W / 2 + cx * from, y = H / 2 + sy * from;
      const near = mx === null ? 0 : clamp(1 - Math.hypot(x - mx, y - my) / 240);
      r.k += (near - r.k) * (still ? 1 : .16); if (Math.abs(near - r.k) > .004) busy = true;
      const len = r.l * far * (1 + r.k * 1.1) * (.5 + r.d), w = (3 + r.d * 20) * r.w * u;
      g.save(); g.translate(x, y); g.rotate(r.a); g.fillStyle = r.c; g.fillRect(0, -w / 2, len, w); g.restore();
    }
    if (busy) raf = requestAnimationFrame(draw);
  };
  const go = () => { if (!raf) raf = requestAnimationFrame(draw); };
  size(); draw(); addEventListener('resize', () => { size(); draw(); });
  $('.hero').addEventListener('pointermove', e => { mx = e.clientX; my = e.clientY - cv.getBoundingClientRect().top; go(); });
  $('.hero').addEventListener('pointerleave', () => { mx = null; go(); });
})();
