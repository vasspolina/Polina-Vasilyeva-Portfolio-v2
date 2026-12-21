/* Standalone prototype pages play their own tour in a loop, as they do inside the case pages.
   Used only when the page is opened by itself (not in a frame, not ?embed). Each step gets data-t ms
   (from this script tag, default 3400) or tour.dur(k) when the prototype knows better.
   A tap or key pauses the loop; eight quiet seconds later it picks the current step up again.
   Reduced motion, or Pause pressed on a case page: no autoplay. */
(function () {
  // In a frame or ?embed it plays by itself too, unless the host page takes over through the bridge (pv:"hello").
  var hosted = false;
  addEventListener("message", function (e) { if (e.data && e.data.pv === "hello") hosted = true; });
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  try { if (localStorage.getItem("pv-motion") === "off") return; } catch (e) {}   // the case pages' Pause button
  var me = document.currentScript, T0 = (+(me && me.getAttribute("data-t")) || 3400) * 1.15;   // the site's slower tempo
  var tries = 0;
  function wire() {
    if (hosted) return;
    var T = window.__tour;
    if (!T || !T.steps || !T.steps.length) { if (++tries < 40) setTimeout(wire, 150); return; }
    var n = T.steps.length, i = 0, timer = 0, back = 0, user = false;
    var dur = function (k) { return T.dur ? T.dur(k) : T0; };
    var go = function () {
      clearTimeout(timer);
      if (user || document.hidden || hosted) return;
      T.step(i);
      timer = setTimeout(function () { i = (i + 1) % n; go(); }, dur(i));
    };
    if (T.onstep) T.onstep(function (k) { if (k >= 0) i = k; });
    var took = function () {
      user = true; clearTimeout(timer); clearTimeout(back);
      back = setTimeout(function () { user = false; go(); }, 8000);
    };
    var was = T.onuser; T.onuser = function () { if (was) was(); took(); };
    addEventListener("pointerdown", took, true);
    addEventListener("keydown", took, true);
    document.addEventListener("visibilitychange", function () { if (document.hidden) clearTimeout(timer); else if (!user) go(); });
    setTimeout(go, parent !== window ? 1500 : 600);
  }
  if (document.readyState === "complete") wire(); else addEventListener("load", wire);
})();
