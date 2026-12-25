/* A cursor that uses the page by itself, like a screen recording that is still live.
   It waits while the frame is out of view and hands over for good when the visitor clicks or types. */
window.Tour = function (opts) {
  'use strict';
  opts = opts || {};
  var touch = window.matchMedia('(max-width: 760px)').matches;
  var cur = document.createElement('div');
  cur.className = 'cur' + (touch ? ' is-touch' : '');
  cur.setAttribute('aria-hidden', 'true');
  if (!touch) cur.innerHTML = '<svg viewBox="0 0 24 32" width="24" height="32"><path d="M2 2v23.5l5.6-5.2 3.9 9 4.4-1.9-3.9-8.9h7.7z" fill="#000" stroke="#fff" stroke-width="2" stroke-linejoin="miter"/></svg>';
  document.body.appendChild(cur);

  var run = 0, seen = false, x = 0, y = 0, hovered = null;
  var STOP = {};
  var T = { touch: touch, on: false };

  function put() { cur.style.transform = 'translate3d(' + x + 'px,' + y + 'px,0)'; }
  function hover(el) {
    if (hovered) hovered.classList.remove('is-hover');
    hovered = el || null;
    if (hovered && !touch) hovered.classList.add('is-hover');
  }
  var ease = function (t) { return t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; };

  // runs fn(0..1) over ms, holding still while the frame is out of view
  function tween(ms, fn) {
    var id = run;
    return new Promise(function (ok, no) {
      var done = 0, last = 0;
      (function step(now) {
        if (id !== run) return no(STOP);
        if (last && seen) done += Math.min(now - last, 250);
        last = now;
        var t = Math.min(1, done / ms);
        if (fn) fn(ease(t));
        if (t < 1) requestAnimationFrame(step); else ok();
      })(0);
    });
  }
  T.wait = function (ms) { return tween(ms); };
  T.until = function (test) { return T.wait(60).then(function () { return test() ? null : T.until(test); }); };
  T.scroll = function (to, ms) {
    var a = window.scrollY, max = document.documentElement.scrollHeight - window.innerHeight;
    to = Math.max(0, Math.min(to, max));
    return tween(ms || 1200, function (t) { window.scrollTo(0, a + (to - a) * t); });
  };
  // px, py: where in the element to land, 0..1
  T.move = function (el, px, py) {
    var r = el.getBoundingClientRect(), a = x, b = y;
    var tx = r.left + r.width * (px == null ? .5 : px), ty = r.top + r.height * (py == null ? .5 : py);
    var far = Math.sqrt((tx - a) * (tx - a) + (ty - b) * (ty - b));
    hover(null);
    return tween(Math.max(380, Math.min(1000, 320 + far * .75)), function (t) { x = a + (tx - a) * t; y = b + (ty - b) * t; put(); })
      .then(function () { hover(el.closest('.card') || el); });
  };
  T.tap = function (el, px, py) {
    return T.move(el, px, py).then(function () { return T.wait(220); }).then(function () {
      cur.classList.add('is-down');
      return T.wait(130);
    }).then(function () {
      cur.classList.remove('is-down');
      el.click();
      return T.wait(120);
    });
  };
  T.type = function (input, text, speed) {
    var i = 0;
    input.classList.add('is-typing');
    function next() {
      if (i >= text.length) return T.wait(240).then(function () { input.classList.remove('is-typing'); });
      input.value = text.slice(0, ++i);
      return T.wait(speed * (.7 + Math.random() * .7)).then(next);
    }
    return next();
  };
  T.show = function () { x = window.innerWidth * .72; y = window.innerHeight * .86; put(); cur.classList.add('is-on'); };
  T.hide = function () { cur.classList.remove('is-on', 'is-down'); hover(null); };
  T.stop = function () { run++; T.on = false; T.hide(); };
  T.play = function (steps) {
    run++; T.on = true;
    var id = run;
    return steps(T).then(function () { if (id === run) T.on = false; }, function (e) { if (e !== STOP) throw e; });
  };

  // the visitor takes over with a click or a key. A touch that only scrolls the page past the frame does not count.
  function take(e) {
    if (!e.isTrusted || !T.on) return;
    if (e.type === 'pointerdown' && e.pointerType !== 'mouse') return;
    if (e.type === 'wheel' && !(opts.scrolls && opts.scrolls())) return;
    T.stop();
    if (opts.onTake) opts.onTake();
  }
  ['pointerdown', 'click', 'keydown', 'wheel'].forEach(function (n) { document.addEventListener(n, take, { capture: true, passive: true }); });

  // a sheet the size of the screen, so the frame counts as in view wherever its own page is scrolled
  var sheet = document.createElement('div');
  sheet.style.cssText = 'position:fixed;inset:0;visibility:hidden;pointer-events:none;z-index:-1';
  document.body.appendChild(sheet);
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(function (es) { seen = es[es.length - 1].intersectionRatio > .4; }, { threshold: [0, .4, .5, 1] }).observe(sheet);
  } else seen = true;
  return T;
};
