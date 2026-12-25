/* alexanderwang vault, website prototype.
   Nothing here is sent anywhere: any email and password open the vault, and the demo login is made up.
   Order of the visit: countdown, login, shop. tour.js plays it until the visitor clicks. */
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
      d: 'flat flip flop with a logo jacquard nylon strap and logo-printed sole.', sizes: ['38', '39', '40', '41', '42', '43'], out: [] }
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
  var busy = false, mailed = /[?&]from=newsletter/.test(location.search);

  /* ---------- before it goes live: the countdown ---------- */
  var soon = $('.soon-t'), SOON = 8, soonT = 0;
  function face(s) { return ['0', '0', ':', '0', '0', ':', '0', String(s)]; }
  soon.innerHTML = face(SOON).map(function (f) { return f === ':' ? '<i>:</i>' : '<span class="soon-d"><b>' + f + '</b></span>'; }).join('');
  function setSoon(s, still) {
    var d = $$('.soon-d', soon).pop(), old = $('b:last-child', d), nu = document.createElement('b');
    if (old.textContent === String(s)) return;
    nu.textContent = s;
    d.innerHTML = '';
    if (!still) { old.className = 'out'; nu.className = 'in'; d.appendChild(old); }
    d.appendChild(nu);
  }
  function openGate() { body.classList.remove('is-timer'); }
  // a visitor who takes over during the countdown still sees it run out
  function finishSoon() {
    clearInterval(soonT);
    soonT = setInterval(function () {
      if (soonLeft > 0) setSoon(--soonLeft); else { clearInterval(soonT); openGate(); }
    }, 1000);
  }
  var soonLeft = SOON;
  function countDown(t) {
    if (!body.classList.contains('is-timer')) return t.wait(900);
    function next() {
      return t.wait(1000).then(function () {
        if (soonLeft > 0) { setSoon(--soonLeft); return next(); }
        openGate();
        return t.wait(1500);
      });
    }
    return next();
  }

  /* ---------- the walkthrough: countdown, login, shop, bag, log out, and again ---------- */
  var tour = window.Tour({
    scrolls: function () { return body.classList.contains('is-gone'); },
    onTake: function () {
      em.classList.remove('is-typing'); pw.classList.remove('is-typing');
      if (!busy && !body.classList.contains('is-open')) { em.value = ''; pw.value = ''; }
      if (body.classList.contains('is-timer')) finishSoon();
    }
  });
  var card = function (id) { return $('.card[data-id="' + id + '"]'); };
  var top = function (el, gap) { return el.getBoundingClientRect().top + window.scrollY - gap; };
  async function visit(t) {
    var hd = $('.hd').offsetHeight, bar = $('#bar').offsetHeight;
    await countDown(t);
    t.show();
    await t.wait(350);
    await t.move(em, .3, .55); await t.type(em, DEMO_EMAIL, 60);
    await t.move(pw, .3, .55); await t.type(pw, DEMO_PW, 85);
    await t.tap(btn, .62, .6);
    await t.until(function () { return body.classList.contains('is-gone'); });
    await t.wait(1500);
    await t.scroll(top($('#bar'), hd), 1300);
    await t.wait(300);
    var first = card('moto');
    await t.tap($('.card-img', first), .55, .5);
    await t.wait(1100);
    await t.tap($('[data-size="m"]', pv));
    await t.wait(300);
    await t.tap($('#pv-add'), .6, .5);
    await t.until(function () { return pv.hidden; });
    await t.wait(500);
    await t.tap($('.bar-f [data-filter="accessories"]'));
    await t.wait(700);
    if (t.touch) {
      await t.tap($('.card-img', card('pouch-crystal')), .55, .5);
      await t.wait(900);
      await t.tap($('#pv-add'), .6, .5);
      await t.until(function () { return pv.hidden; });
    } else {
      await t.move($('.card-img', card('pouch-crystal')), .6, .6);
      await t.wait(500);
      await t.tap($('.card-add', card('pouch-crystal')));
    }
    await t.wait(900);
    await t.tap(t.touch ? $('.hd-bag') : $('.hd-util .js-bag'));
    await t.wait(2600);
    await t.tap($('.bag-hd button'));
    await t.wait(400);
    if (t.touch) { await t.tap(menuBtn); await t.wait(500); await t.tap($('.menu .js-account')); }
    else await t.tap($('.hd-util .js-account'));
    t.hide();
  }
  function play() { if (!reduce) tour.play(visit); }

  function unlock() {
    if (busy) return;
    busy = true;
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
        bag = []; renderBag(); filter('all');
        note.textContent = 'you are logged out';
        setTimeout(function () {
          note.textContent = '';
          // the phone in the portfolio goes back to the email it came from
          if (window.self !== window.top && mailed) { location.replace('newsletter.html'); return; }
          if (reduce || busy || body.classList.contains('is-open')) return;
          soonLeft = SOON; setSoon(SOON, true);
          body.classList.add('is-timer');
          play();
        }, 1800);
      }, reduce ? 0 : 1000);
    });
  }

  form.addEventListener('submit', function (e) { e.preventDefault(); unlock(); });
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

  // the newsletter links straight to the login; everyone else meets the countdown first
  if (reduce || mailed) openGate();
  play();

  renderBag();
  filter('all');
})();
