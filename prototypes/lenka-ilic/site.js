(function () {
  var doc = document.documentElement;
  doc.classList.add('js');
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // product info paragraphs reveal one by one
  document.querySelectorAll('.info').forEach(function (info) {
    info.classList.remove('rv');
    info.querySelectorAll(':scope > p').forEach(function (p, i) {
      p.classList.add('rv');
      p.style.setProperty('--d', Math.min(i, 6) * 60 + 'ms');
    });
  });

  // landing logotype: fit the word to the full column width
  var logo = document.querySelector('.logo-t');
  if (logo) {
    var fit = function () {
      var box = logo.parentElement, cs = getComputedStyle(box);
      var avail = box.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight);
      logo.style.fontSize = '100px';
      logo.style.display = 'inline-block';
      var w = logo.getBoundingClientRect().width;
      logo.style.display = '';
      if (w) logo.style.fontSize = (100 * avail / w) + 'px';
    };
    fit();
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(fit);
    window.addEventListener('resize', fit);
    // once the wordmark has scrolled out of view it stays closed: take it out of the page
    // and shift the scroll by its height, so nothing jumps and scrolling up ends at the menu
    var box = logo.parentElement;
    var closeLogo = function () {
      if (box.hidden || box.getBoundingClientRect().bottom > 0) return;
      var h = box.offsetHeight;
      box.hidden = true;
      window.scrollTo({ top: Math.max(0, window.scrollY - h), behavior: 'instant' });
      window.removeEventListener('scroll', closeLogo);
    };
    window.addEventListener('scroll', closeLogo, { passive: true });
  }

  // scroll reveal
  var items = document.querySelectorAll('.rv');
  if (!('IntersectionObserver' in window) || reduce) {
    items.forEach(function (el) { el.classList.add('in'); });
  } else {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    items.forEach(function (el) { io.observe(el); });
  }

  // gentle parallax on the landing field (desktop only)
  var tiles = document.querySelectorAll('.tile[data-speed]');
  if (tiles.length && !reduce) {
    var mq = window.matchMedia('(min-width: 768px)');
    var ticking = false;
    var update = function () {
      ticking = false;
      var vh = window.innerHeight;
      tiles.forEach(function (t) {
        var inner = t.firstElementChild;
        if (!mq.matches) { inner.style.transform = ''; return; }
        var r = t.getBoundingClientRect();
        var off = (r.top + r.height / 2 - vh / 2) * parseFloat(t.dataset.speed);
        inner.style.transform = 'translate3d(0,' + off.toFixed(1) + 'px,0)';
      });
    };
    window.addEventListener('scroll', function () { if (!ticking) { ticking = true; requestAnimationFrame(update); } }, { passive: true });
    window.addEventListener('resize', update);
    update();
  }

  // mobile menu
  var btn = document.querySelector('.menubtn');
  var menu = document.getElementById('menu');
  function closeMenu() {
    if (!menu || menu.hidden) return;
    menu.classList.remove('open');
    btn.setAttribute('aria-expanded', 'false');
    btn.textContent = 'Menu';
    document.body.classList.remove('menu-on');
    setTimeout(function () { menu.hidden = true; }, reduce ? 0 : 300);
  }
  if (btn && menu) {
    menu.querySelectorAll('.navlist li').forEach(function (li, i) {
      li.style.transitionDelay = (40 + i * 28) + 'ms';
    });
    btn.addEventListener('click', function () {
      if (menu.hidden) {
        menu.hidden = false;
        requestAnimationFrame(function () { requestAnimationFrame(function () { menu.classList.add('open'); }); });
        btn.setAttribute('aria-expanded', 'true');
        btn.textContent = 'Close';
        document.body.classList.add('menu-on');
      } else { closeMenu(); }
    });
    menu.addEventListener('click', function (e) { if (e.target.closest('a')) closeMenu(); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') closeMenu(); });
  }

  // newsletter (prototype: no network)
  document.querySelectorAll('.news').forEach(function (f) {
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var input = f.querySelector('input');
      var msg = f.querySelector('.news-msg');
      var ok = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(input.value.trim());
      msg.textContent = ok ? 'Thank you for signing up.' : 'Please type a valid email.';
      if (ok) input.value = '';
    });
  });

  // lightbox for product photos (desktop)
  var lb = document.querySelector('.lb');
  var pics = Array.prototype.slice.call(document.querySelectorAll('img[data-lb]'));
  if (lb && pics.length) {
    var big = lb.querySelector('img'), cap = lb.querySelector('.lb-c'), idx = 0;
    var show = function (i, dir) {
      idx = (i + pics.length) % pics.length;
      var set = function () {
        big.src = pics[idx].currentSrc || pics[idx].src;
        big.alt = pics[idx].alt;
        cap.textContent = (idx + 1) + ' / ' + pics.length;
        big.classList.remove('swap');
      };
      if (dir && !reduce) {
        big.style.setProperty('--dir', dir > 0 ? '24px' : '-24px');
        big.classList.add('swap');
        setTimeout(set, 220);
      } else { set(); }
    };
    var open = function (i) {
      show(i);
      lb.hidden = false;
      requestAnimationFrame(function () { lb.classList.add('open'); });
      document.body.style.overflow = 'hidden';
    };
    var close = function () {
      lb.classList.remove('open');
      document.body.style.overflow = '';
      setTimeout(function () { lb.hidden = true; }, reduce ? 0 : 300);
    };
    pics.forEach(function (p, i) {
      p.addEventListener('click', function () { if (window.matchMedia('(min-width: 768px)').matches) open(i); });
    });
    lb.querySelector('.lb-p').addEventListener('click', function () { show(idx - 1, -1); });
    lb.querySelector('.lb-n').addEventListener('click', function () { show(idx + 1, 1); });
    // a click anywhere but the arrows closes it: the photo, the white around it, or Close
    lb.addEventListener('click', function (e) { if (!e.target.closest('.lb-p, .lb-n')) close(); });
    document.addEventListener('keydown', function (e) {
      if (lb.hidden) return;
      if (e.key === 'Escape') close();
      if (e.key === 'ArrowRight') show(idx + 1, 1);
      if (e.key === 'ArrowLeft') show(idx - 1, -1);
    });
  }

  // soft fade between pages
  document.addEventListener('click', function (e) {
    var a = e.target.closest('a');
    if (!a || reduce || e.metaKey || e.ctrlKey || e.shiftKey || a.target === '_blank') return;
    var href = a.getAttribute('href') || '';
    if (!/\.html(#.*)?$/.test(href)) return;
    var here = location.pathname.split('/').pop() || 'index.html';
    if (href.split('#')[0] === here) return;
    e.preventDefault();
    document.body.classList.add('leaving');
    setTimeout(function () { location.href = href; }, 260);
  });
  window.addEventListener('pageshow', function (e) { if (e.persisted) document.body.classList.remove('leaving'); });
})();
