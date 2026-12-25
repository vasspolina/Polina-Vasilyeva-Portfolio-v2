(function () {
  var reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  var $$ = function (s) { return Array.prototype.slice.call(document.querySelectorAll(s)); };

  // hero: photo settles and the headline rises once fonts are in
  var hero = document.querySelector(".hero, .p-head");
  var start = function () { requestAnimationFrame(function () { document.body.classList.add("is-in"); }); };
  (document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve()).then(start);
  setTimeout(start, 900);

  // quote: words light up one after another
  $$(".quote blockquote").forEach(function (q) {
    q.innerHTML = q.textContent.trim().split(/\s+/).map(function (w) { return '<span class="w">' + w + "</span>"; }).join(" ");
  });

  // scroll reveals
  if ("IntersectionObserver" in window && !reduce) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!e.isIntersecting) return;
        var el = e.target;
        el.classList.add("in");
        if (el.matches(".quote blockquote")) {
          el.querySelectorAll(".w").forEach(function (w, i) { setTimeout(function () { w.classList.add("on"); }, 60 * i); });
        }
        io.unobserve(el);
      });
    }, { rootMargin: "0px 0px -10% 0px", threshold: 0.05 });
    $$(".rv, .wipe, .quote blockquote").forEach(function (el) { io.observe(el); });
  } else {
    $$(".rv, .wipe").forEach(function (el) { el.classList.add("in"); });
    $$(".quote .w").forEach(function (w) { w.classList.add("on"); });
  }

  // header: shadow once scrolled, tucks away going down, returns going up
  var top = document.querySelector(".top"), last = 0, ticking = false;
  var heroImg = document.querySelector(".hero-img"), settled = false;
  var drift = $$("[data-speed]");
  var onScroll = function () {
    var y = window.scrollY;
    top.classList.toggle("is-shadow", y > 4);
    if (!document.body.classList.contains("menu-open")) top.classList.toggle("is-hidden", y > 400 && y > last);
    last = y;
    if (reduce) return;
    if (heroImg && settled && y < 1000) heroImg.style.transform = "translateY(" + (y * 0.18).toFixed(1) + "px)";
    var vh = window.innerHeight;
    drift.forEach(function (el) {
      var r = el.getBoundingClientRect();
      if (r.bottom < -200 || r.top > vh + 200) return;
      var d = (r.top + r.height / 2 - vh / 2) * parseFloat(el.dataset.speed);
      el.style.transform = "translateY(" + d.toFixed(1) + "px)";
    });
  };
  window.addEventListener("scroll", function () {
    if (!ticking) { ticking = true; requestAnimationFrame(function () { onScroll(); ticking = false; }); }
  }, { passive: true });
  // the hero photo's scale settles first, then hands over to the parallax
  if (heroImg) heroImg.addEventListener("transitionend", function () { heroImg.style.transition = "none"; settled = true; onScroll(); }, { once: true });

  // phone menu
  var burger = document.querySelector(".burger");
  if (burger) burger.addEventListener("click", function () {
    var open = document.body.classList.toggle("menu-open");
    burger.setAttribute("aria-expanded", open);
    top.classList.remove("is-hidden");
  });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && document.body.classList.contains("menu-open")) burger.click();
  });
})();
