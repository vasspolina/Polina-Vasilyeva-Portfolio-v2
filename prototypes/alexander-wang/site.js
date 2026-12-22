/* alexanderwang vault, website prototype.
   Nothing here is sent anywhere: any email and password open the vault, and the demo login is made up. */
(function () {
  'use strict';
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var body = document.body;
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- the archive ---------- */
  var P = [
    { id: 'blazer', name: 'ss17 tailored wool blazer', cat: ['women'], was: 1495, tag: 'last one',
      d: 'single-breasted blazer in navy wool twill with a cinched waist, peak lapels and a gold-tone button. logo tape at the back neck.', sizes: ['0', '2', '4', '6', '8'], out: ['0', '8'] },
    { id: 'moto', name: 'fw18 leather moto jacket', cat: ['women', 'men'], was: 2295,
      d: 'classic biker in black lambskin with an asymmetric zip, belted hem and silver-tone hardware. logo tape at the back neck.', sizes: ['xs', 's', 'm', 'l'], out: ['xs'] },
    { id: 'shirtjacket', name: 'ss17 long shirt jacket', cat: ['men'], was: 695,
      d: 'oversized shirt jacket in white cotton twill with a patch pocket, curved hem and snap front.', sizes: ['xs', 's', 'm', 'l', 'xl'], out: [] },
    { id: 'denim', name: 'ss19 layered denim jacket', cat: ['men', 'women'], was: 895, tag: '3 left',
      d: 'bleached denim trucker with a zip-out heather grey fleece hood. two layers, one jacket.', sizes: ['xs', 's', 'm', 'l'], out: ['l'] },
    { id: 'pouch-crystal', name: 'heiress crystal soft clutch', cat: ['accessories', 'women'], was: 795,
      d: 'soft pouch in hot-fix crystal mesh with a leather wrist strap embossed with the logo.', sizes: ['one size'], out: [] },
    { id: 'pouch-rainbow', name: 'heiress crystal clutch, rainbow', cat: ['accessories', 'women'], was: 895, sold: true,
      d: 'soft pouch in multicolour crystal mesh with a leather wrist strap embossed with the logo.', sizes: ['one size'], out: ['one size'] },
    { id: 'flipflop-wedge', name: 'aw nylon wedge flip flop', cat: ['accessories', 'women'], was: 295,
      d: 'wedge flip flop with a logo jacquard nylon strap and logo-printed sole.', sizes: ['35', '36', '37', '38', '39', '40'], out: ['35'] },
    { id: 'flipflop-flat', name: 'aw nylon flip flop', cat: ['accessories', 'men', 'women'], was: 225,
      d: 'flat flip flop with a logo jacquard nylon strap and logo-printed sole.', sizes: ['38', '39', '40', '41', '42', '43'], out: [] },
    { id: 'briefs-bag', name: 'classic briefs, single pack', cat: ['bodywear', 'women'], was: 30,
      d: 'one pair of classic briefs in 100% organic cotton, packed in a resealable snack bag.', sizes: ['xs', 's', 'm', 'l'], out: [] },
    { id: 'briefs-carton', name: 'classic briefs, 3 pack carton', cat: ['bodywear', 'women'], was: 75, tag: 'bodywear',
      d: 'three pairs of classic briefs in a milk carton. shake well before opening.', sizes: ['xs', 's', 'm', 'l'], out: [] },
    { id: 'briefs-box', name: 'classic briefs, 5 pack box', cat: ['bodywear', 'women'], was: 110,
      d: 'five pairs of classic briefs in a cereal box. america\u2019s favourite underwear.', sizes: ['xs', 's', 'm', 'l'], out: ['xs'] },
    { id: 'midrise', name: 'micro ribbed mid-rise briefs', cat: ['bodywear', 'men'], was: 85,
      d: 'three pairs of mid-rise briefs in hi-fiber micro rib, packed with daily val-u.', sizes: ['s', 'm', 'l', 'xl'], out: [] },
    { id: 'crewneck', name: 'micro ribbed crewneck, 3 pack', cat: ['bodywear', 'men'], was: 95,
      d: 'three short sleeve crewnecks in micro rib. pre-shrunk, with a universal fit.', sizes: ['s', 'm', 'l', 'xl'], out: ['s'] },
    { id: 'zip-black', name: 'val-u pack basic briefs, black', cat: ['bodywear', 'men', 'women'], was: 60,
      d: 'a set of three basic briefs in black cotton, in a resealable zip bag.', sizes: ['xs', 's', 'm', 'l', 'xl'], out: [] },
    { id: 'zip-grey', name: 'val-u pack basic briefs, heather', cat: ['bodywear', 'men', 'women'], was: 60, sold: true,
      d: 'a set of three basic briefs in heather grey cotton, in a resealable zip bag.', sizes: ['xs', 's', 'm', 'l', 'xl'], out: ['xs', 's', 'm', 'l', 'xl'] },
    { id: 'zip-white', name: 'val-u pack basic briefs, white', cat: ['bodywear', 'men', 'women'], was: 60,
      d: 'a set of three basic briefs in white cotton, in a resealable zip bag.', sizes: ['xs', 's', 'm', 'l', 'xl'], out: [] }
  ];
  P.forEach(function (p, i) { p.i = i; p.now = Math.round(p.was * 0.25); });
  var byId = {}; P.forEach(function (p) { byId[p.id] = p; });
  var usd = function (n) { return '$' + n.toLocaleString('en-US'); };

  /* ---------- grid ---------- */
  var grid = $('#grid');
  grid.innerHTML = P.map(function (p) {
    var tag = p.sold ? '<span class="card-tag">sold out</span>' : p.tag ? '<span class="card-tag is-low">' + p.tag + '</span>' : '';
    return '<li class="card' + (p.sold ? ' is-sold' : '') + '" data-id="' + p.id + '" data-cat="' + p.cat.join(' ') + '" tabindex="0" role="button" aria-label="' + p.name + '">' +
      '<div class="card-img"><img src="img/' + p.id + '-450.webp" srcset="img/' + p.id + '-450.webp 450w, img/' + p.id + '.webp 900w" sizes="(max-width: 760px) 50vw, 25vw" width="900" height="1300" alt="" loading="lazy">' + tag + '</div>' +
      '<div class="card-cap"><b>' + p.name + '</b><s>' + usd(p.was) + '</s>' + (p.sold ? 'sold out' : usd(p.now)) +
      '<button class="card-add" type="button" data-add="' + p.id + '">add +</button></div></li>';
  }).join('');
  var cards = $$('.card', grid);

  // counts in the filter row
  $$('.bar-f button').forEach(function (b) {
    var f = b.dataset.filter;
    $('.n', b).textContent = f === 'all' ? P.length : P.filter(function (p) { return p.cat.indexOf(f) > -1; }).length;
  });

  var current = 'all';
  function filter(f) {
    current = f;
    var n = 0;
    cards.forEach(function (c) {
      var show = f === 'all' || c.dataset.cat.split(' ').indexOf(f) > -1;
      c.classList.toggle('is-out', !show);
      if (show) { n++; c.style.animation = 'none'; c.offsetWidth; c.style.animation = ''; }
    });
    $$('.bar-f button').forEach(function (b) { b.classList.toggle('is-on', b.dataset.filter === f); });
    $$('.hd-nav a').forEach(function (a) { a.classList.toggle('is-on', a.dataset.filter === f && f !== 'all'); });
    $('.bar-count').textContent = n + (n === 1 ? ' piece' : ' pieces');
  }
  $$('[data-filter]').forEach(function (el) {
    el.addEventListener('click', function (e) {
      if (!body.classList.contains('is-gone')) { e.preventDefault(); return; }
      if (el.tagName === 'A') { e.preventDefault(); closeMenu(); $('#bar').scrollIntoView({ behavior: reduce ? 'auto' : 'smooth' }); }
      filter(el.dataset.filter);
    });
  });

  var sorts = ['featured', 'price low to high', 'price high to low'];
  $('.bar-sort').addEventListener('click', function () {
    var s = (+this.dataset.sort + 1) % sorts.length;
    this.dataset.sort = s;
    this.textContent = 'sort: ' + sorts[s];
    var order = P.slice().sort(function (a, b) { return s === 0 ? a.i - b.i : s === 1 ? a.now - b.now : b.now - a.now; });
    order.forEach(function (p) { grid.appendChild(cards[p.i]); });
    filter(current);
  });

  /* ---------- bag ---------- */
  var bag = [];
  function bagCount() { return bag.length; }
  function renderBag() {
    var n = bagCount();
    $$('.bag-n').forEach(function (el) { el.textContent = n; el.hidden = !n; });
    $('.bag-hn').textContent = n ? '(' + n + ')' : '';
    $('#bag').classList.toggle('is-empty', !n);
    $('#bag-list').innerHTML = bag.map(function (b, k) {
      var p = byId[b.id];
      return '<li><img src="img/' + p.id + '-450.webp" alt=""><div><b>' + p.name + '</b>size ' + b.size + '<br><br><s>' + usd(p.was) + '</s>' + usd(p.now) + '</div><button type="button" data-rm="' + k + '">remove</button></li>';
    }).join('');
    $('#bag-sub').textContent = usd(bag.reduce(function (s, b) { return s + byId[b.id].now; }, 0));
  }
  function addToBag(id, size) {
    var p = byId[id];
    if (!p || p.sold) return;
    if (!size) size = p.sizes.filter(function (s) { return p.out.indexOf(s) < 0; })[Math.floor(p.sizes.length / 2)] || p.sizes[0];
    bag.push({ id: id, size: size });
    renderBag();
    toast('added to bag: ' + p.name + ', ' + size);
    startHold();
  }
  $('#bag-list').addEventListener('click', function (e) {
    var b = e.target.closest('[data-rm]');
    if (b) { bag.splice(+b.dataset.rm, 1); renderBag(); }
  });
  $$('.js-bag').forEach(function (a) {
    a.addEventListener('click', function (e) { e.preventDefault(); if (body.classList.contains('is-gone')) { closeMenu(); $('#bag').hidden = false; } });
  });
  $('.bag-go').addEventListener('click', function () { toast('checkout is closed in this prototype'); });

  var holdT = 0, holdEnd = 0;
  function startHold() {
    holdEnd = Date.now() + 15 * 60 * 1000;
    if (holdT) return;
    holdT = setInterval(function () {
      var s = Math.max(0, Math.round((holdEnd - Date.now()) / 1000));
      $('#bag-hold').textContent = Math.floor(s / 60) + ':' + ('0' + s % 60).slice(-2);
    }, 1000);
  }

  var toastT;
  function toast(msg) {
    var t = $('#toast');
    t.textContent = msg;
    t.classList.add('is-on');
    clearTimeout(toastT);
    toastT = setTimeout(function () { t.classList.remove('is-on'); }, 2200);
  }

  /* ---------- product view ---------- */
  var pv = $('#pv'), pvId = null, pvSize = null;
  function openProduct(id) {
    var p = byId[id];
    pvId = id; pvSize = null;
    $('#pv-img').src = 'img/' + p.id + '.webp';
    $('#pv-k').textContent = p.sold ? 'archive, sold out' : 'archive' + (p.tag ? ', ' + p.tag : '');
    $('#pv-name').textContent = p.name;
    $('#pv-p').innerHTML = '<s>' + usd(p.was) + '</s>' + usd(p.now) + '<em>75% off</em>';
    $('#pv-d').textContent = p.d;
    $('#pv-sizes').innerHTML = p.sizes.map(function (s) {
      var off = p.out.indexOf(s) > -1;
      return '<button type="button" role="radio" aria-checked="false" data-size="' + s + '"' + (off ? ' disabled' : '') + '>' + s + '</button>';
    }).join('');
    var add = $('#pv-add');
    add.disabled = !!p.sold;
    add.textContent = p.sold ? 'sold out' : p.sizes.length === 1 ? 'add to bag' : 'select a size';
    if (p.sizes.length === 1 && !p.sold) pvSize = p.sizes[0];
    pv.hidden = false;
  }
  $('#pv-sizes').addEventListener('click', function (e) {
    var b = e.target.closest('[data-size]');
    if (!b || b.disabled) return;
    $$('[data-size]', this).forEach(function (x) { x.setAttribute('aria-checked', x === b); });
    pvSize = b.dataset.size;
    $('#pv-add').textContent = 'add to bag';
  });
  $('#pv-add').addEventListener('click', function () {
    if (!pvSize) { toast('select a size'); return; }
    addToBag(pvId, pvSize);
    this.textContent = 'added';
    setTimeout(function () { pv.hidden = true; }, 500);
  });
  grid.addEventListener('click', function (e) {
    var add = e.target.closest('[data-add]');
    if (add) { e.stopPropagation(); addToBag(add.dataset.add); return; }
    var c = e.target.closest('.card');
    if (c) openProduct(c.dataset.id);
  });
  grid.addEventListener('keydown', function (e) {
    var c = e.target.closest('.card');
    if (c && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); openProduct(c.dataset.id); }
  });
  $$('[data-close]').forEach(function (el) {
    el.addEventListener('click', function () { pv.hidden = true; $('#bag').hidden = true; });
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') { pv.hidden = true; $('#bag').hidden = true; closeMenu(); }
  });

  /* ---------- mobile menu ---------- */
  var menuBtn = $('.hd-menu'), menu = $('#menu');
  function closeMenu() { menu.hidden = true; menuBtn.setAttribute('aria-expanded', 'false'); menuBtn.textContent = 'menu'; }
  menuBtn.addEventListener('click', function () {
    if (!body.classList.contains('is-gone')) return;
    var open = menu.hidden;
    menu.hidden = !open;
    menuBtn.setAttribute('aria-expanded', open);
    menuBtn.textContent = open ? 'close' : 'menu';
  });

  $$('[data-go]').forEach(function (a) {
    a.addEventListener('click', function (e) {
      e.preventDefault();
      if (!body.classList.contains('is-gone')) return;
      if (a.dataset.go === 'holding') $('#holding').scrollIntoView({ behavior: reduce ? 'auto' : 'smooth' });
      else toast(a.dataset.go + ' is not part of this prototype');
    });
  });

  /* ---------- countdown: 72 hours from the moment you log in ---------- */
  var clockEnd = 0, clockT = 0;
  function tick() {
    var s = Math.max(0, Math.floor((clockEnd - Date.now()) / 1000));
    var h = Math.floor(s / 3600), m = Math.floor(s / 60) % 60, x = s % 60;
    var el = $$('#clock span');
    el[0].textContent = ('0' + h).slice(-2);
    el[1].textContent = ('0' + m).slice(-2);
    el[2].textContent = ('0' + x).slice(-2);
  }
  function startClock() {
    clockEnd = Date.now() + (72 * 3600 - 2) * 1000;
    tick();
    clearInterval(clockT);
    clockT = setInterval(tick, 1000);
  }

  /* ---------- the gate ---------- */
  var form = $('#login'), em = $('#em'), pw = $('#pw'), btn = $('.gate-btn'), note = $('.gate-note');
  var DEMO_EMAIL = 'guest@vault.test', DEMO_PW = 'archive75';
  var demo = { on: false, timers: [] };
  var touched = false, busy = false;

  function later(fn, ms) { var t = setTimeout(fn, ms); demo.timers.push(t); return t; }
  function stopDemo() {
    demo.on = false;
    demo.timers.forEach(clearTimeout); demo.timers = [];
    em.classList.remove('is-typing'); pw.classList.remove('is-typing');
  }
  function type(input, text, speed, done) {
    input.classList.add('is-typing');
    var i = 0;
    (function step() {
      if (!demo.on) return;
      input.value = text.slice(0, ++i);
      if (i < text.length) later(step, speed + Math.random() * speed * 0.8);
      else later(function () { input.classList.remove('is-typing'); done(); }, 260);
    })();
  }
  function runDemo() {
    if (touched || busy || body.classList.contains('is-open')) return;
    demo.on = true;
    em.value = ''; pw.value = '';
    type(em, DEMO_EMAIL, 55, function () {
      type(pw, DEMO_PW, 70, function () {
        btn.classList.add('is-press');
        later(function () { btn.classList.remove('is-press'); demo.on = false; unlock(); }, 280);
      });
    });
  }

  function unlock() {
    if (busy) return;
    busy = true;
    stopDemo();
    if (!em.value) em.value = DEMO_EMAIL;
    if (!pw.value) pw.value = DEMO_PW;
    note.textContent = '';
    btn.classList.add('is-busy');
    $('span', btn).textContent = 'unlocking';
    em.blur(); pw.blur();
    var d = reduce ? 0 : 1;
    setTimeout(function () {
      body.classList.add('is-unlocking');
      window.scrollTo(0, 0);
      setTimeout(function () {
        body.classList.remove('is-locked');
        body.classList.add('is-open');
        startClock();
        setTimeout(function () { body.classList.add('is-gone'); busy = false; }, 1000 * d + 20);
      }, 520 * d);
    }, 1150 * d);
  }

  function relock() {
    pv.hidden = true; $('#bag').hidden = true; closeMenu();
    body.classList.remove('is-gone');
    window.scrollTo(0, 0);
    body.classList.add('is-locked');
    requestAnimationFrame(function () {
      body.classList.remove('is-open');
      setTimeout(function () {
        body.classList.remove('is-unlocking');
        btn.classList.remove('is-busy');
        $('span', btn).textContent = 'login';
        em.value = ''; pw.value = '';
        touched = false;
        note.textContent = 'you are logged out';
        later(function () { note.textContent = ''; runDemo(); }, 2200);
      }, reduce ? 0 : 1000);
    });
  }

  form.addEventListener('submit', function (e) { e.preventDefault(); unlock(); });
  [em, pw].forEach(function (input) {
    // the first time a visitor reaches for a field, the demo stops and its text clears
    var take = function () {
      if (touched || busy) return;
      touched = true;
      stopDemo();
      em.value = ''; pw.value = '';
    };
    input.addEventListener('pointerdown', take);
    input.addEventListener('focus', take);
    input.addEventListener('keydown', take);
  });
  $('.gate-forgot').addEventListener('click', function (e) {
    e.preventDefault();
    note.textContent = 'a reset link would be emailed to you';
  });
  $$('.js-account').forEach(function (a) {
    a.addEventListener('click', function (e) {
      e.preventDefault();
      if (body.classList.contains('is-gone')) relock();
    });
  });
  $('.hd-mark').addEventListener('click', function (e) {
    e.preventDefault();
    window.scrollTo({ top: 0, behavior: reduce ? 'auto' : 'smooth' });
  });

  // play the login when the gate comes into view (also inside the portfolio's frames)
  var started = false;
  function kick() { if (!started) { started = true; later(runDemo, 900); } }
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (en) { if (en.isIntersecting && en.intersectionRatio > 0.5) { kick(); io.disconnect(); } });
    }, { threshold: [0, 0.5, 1] });
    io.observe($('.gate-in'));
  } else kick();

  renderBag();
  filter('all');
})();
