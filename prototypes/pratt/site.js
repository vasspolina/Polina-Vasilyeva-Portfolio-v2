(function () {
  var root = document.documentElement;
  root.classList.add('js');
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* outlines stay 1.2px on screen when the portfolio shows this page scaled down in a frame */
  try {
    var frame = window.frameElement, view = frame && frame.closest('.site-view');
    if (view) {
      var weigh = function () {
        if (view.clientWidth && frame.clientWidth) root.style.setProperty('--n', 1.2 * frame.clientWidth / view.clientWidth);
      };
      weigh();
      new ResizeObserver(weigh).observe(view);
    }
  } catch (e) {}

  /* mobile menu */
  var btn = document.querySelector('.menu-btn');
  var menu = document.getElementById('menu');
  if (btn && menu) {
    btn.addEventListener('click', function () {
      var open = menu.classList.toggle('open');
      root.classList.toggle('menu-open', open);
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
      btn.textContent = open ? 'CLOSE' : 'MENU';
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && menu.classList.contains('open')) btn.click();
    });
  }

  /* A–Z / DATE sort, remembered across pages, animated with FLIP */
  var list = document.querySelector('.shows');
  var sortBtns = document.querySelectorAll('.sort [data-sort]');
  function apply(mode, animate) {
    if (!list) return;
    var rows = Array.prototype.slice.call(list.children);
    var first = rows.map(function (r) { return r.getBoundingClientRect().top; });
    var sorted = rows.slice().sort(function (a, b) {
      var k = mode === 'date' ? 'date' : 'az';
      return a.dataset[k] < b.dataset[k] ? -1 : a.dataset[k] > b.dataset[k] ? 1 : 0;
    });
    sorted.forEach(function (r) { list.appendChild(r); });
    sortBtns.forEach(function (b) { b.setAttribute('aria-checked', b.dataset.sort === mode ? 'true' : 'false'); });
    try { sessionStorage.setItem('pratt-sort', mode); } catch (e) {}
    if (!animate || reduce) return;
    rows.forEach(function (r, i) {
      var dy = first[i] - r.getBoundingClientRect().top;
      if (!dy) return;
      r.style.transition = 'none';
      r.style.transform = 'translateY(' + dy + 'px)';
    });
    list.offsetHeight;
    list.classList.add('sorting');
    rows.forEach(function (r) { r.style.transition = ''; r.style.transform = ''; });
    setTimeout(function () { list.classList.remove('sorting'); }, 500);
  }
  sortBtns.forEach(function (b) {
    b.addEventListener('click', function () { apply(b.dataset.sort, true); });
  });
  var saved = null;
  try { saved = sessionStorage.getItem('pratt-sort'); } catch (e) {}
  if (saved === 'date') apply('date', false);

  /* home: hovering a show fills the cutout with its image */
  var layers = document.querySelectorAll('.blob--home .layer');
  if (layers.length && list) {
    var show = function (name) {
      layers.forEach(function (l) { l.classList.toggle('is-on', l.dataset.layer === name); });
    };
    var hoverable = window.matchMedia('(hover: hover)').matches;
    list.querySelectorAll('.row').forEach(function (r) {
      var a = r.querySelector('a');
      if (hoverable) {
        a.addEventListener('mouseenter', function () { show(r.dataset.img); });
        a.addEventListener('mouseleave', function () { show('lockup'); });
      }
      a.addEventListener('focus', function () { show(r.dataset.img); });
      a.addEventListener('blur', function () { show('lockup'); });
    });
  }

  /* rows and text fade in */
  var items = document.querySelectorAll('.row, .menu li, .info > *');
  if ('IntersectionObserver' in window && !reduce) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (e.isIntersecting) {
          var t = e.target; t.classList.add('in'); io.unobserve(t);
          setTimeout(function () { t.classList.remove('reveal', 'in'); t.style.transitionDelay = ''; }, 1000);
        }
      });
    }, { threshold: 0.05 });
    items.forEach(function (el, i) {
      el.classList.add('reveal');
      el.style.transitionDelay = Math.min(i, 12) * 35 + 'ms';
      io.observe(el);
    });
    setTimeout(function () {
      items.forEach(function (el) { if (el.classList.contains('reveal')) el.classList.add('in'); });
    }, 1600);
  }
})();
