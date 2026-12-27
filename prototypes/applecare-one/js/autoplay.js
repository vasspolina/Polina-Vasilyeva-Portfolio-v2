/* Standalone prototype pages play their own tour in a loop, as they do inside the case pages.
   Used only when the page is opened by itself (not in a frame, not ?embed). Each step gets data-t ms
   (from this script tag, default 3400) or tour.dur(k) when the prototype knows better.
   A tap or key stops the loop for good: the visitor has the prototype, and its finger only suggests each next
   tap from then on (tour.guide). Reduced motion, or Pause pressed on a case page: no autoplay, only suggestions. */
(function () {
  if (parent !== window || /[?&]embed/.test(location.search)) return;
  var calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
  try { if (localStorage.getItem("pv-motion") === "off") calm = true; } catch (e) {}   // the case pages' Pause button
  var me = document.currentScript, T0 = (+(me && me.getAttribute("data-t")) || 3400) * 1.15;   // the site's slower tempo
  var tries = 0;
  function wire() {
    var T = window.__tour;
    if (!T || !T.steps || !T.steps.length) { if (++tries < 40) setTimeout(wire, 150); return; }
    if (calm) { if (T.guide) T.guide(true); return; }
    var i = 0, timer = 0, user = false;
    var dur = function (k) { var d = T.dur && T.dur(k); return d > 0 ? d : T0; };
    // a prototype whose list of cases (#flows) has steps of its own per case: after a case's last step, open the
    // next one, so every case plays before the first comes round again
    var nextCase = function () {
      var cases = document.querySelectorAll("#flows button");
      if (i < T.steps.length - 1 || cases.length < 2 || T.steps[0] === cases[0].textContent) return false;
      var at = [].findIndex.call(cases, function (b) { return b.getAttribute("aria-pressed") === "true"; });
      cases[(at + 1) % cases.length].click();
      i = 0; timer = setTimeout(function () { i = 1; go(); }, dur(0));   // it opens on its first step
      return true;
    };
    var go = function () {
      clearTimeout(timer);
      if (user || document.hidden) return;
      T.step(i);
      timer = setTimeout(function () { if (nextCase()) return; i = (i + 1) % T.steps.length; go(); }, dur(i));
    };
    if (T.onstep) T.onstep(function (k) { if (k >= 0) i = k; });
    var took = function () {
      if (user) return;
      user = true; clearTimeout(timer);
      if (T.guide) T.guide(true);
    };
    var was = T.onuser; T.onuser = function () { if (was) was(); took(); };
    addEventListener("pointerdown", took, true);
    addEventListener("keydown", took, true);
    document.addEventListener("visibilitychange", function () { if (document.hidden) clearTimeout(timer); else if (!user) go(); });
    setTimeout(go, 600);
  }
  if (document.readyState === "complete") wire(); else addEventListener("load", wire);
})();
