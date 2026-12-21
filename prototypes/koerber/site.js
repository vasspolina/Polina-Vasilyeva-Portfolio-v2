(function(){
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // mobile menu
  var tg = document.querySelector('.menu-toggle'), mm = document.querySelector('.mobile-menu');
  if (tg && mm) {
    tg.addEventListener('click', function(){
      var open = !mm.classList.contains('open');
      mm.classList.toggle('open', open);
      document.body.classList.toggle('menu-open', open);
      tg.setAttribute('aria-expanded', open);
      tg.querySelector('.i-open').style.display = open ? 'none' : '';
      tg.querySelector('.i-close').style.display = open ? '' : 'none';
    });
    mm.querySelectorAll('a').forEach(function(a){ a.addEventListener('click', function(){ if (mm.classList.contains('open')) tg.click(); }); });
  }

  // reveal on scroll
  var rv = document.querySelectorAll('.rv');
  if ('IntersectionObserver' in window && !reduce) {
    var io = new IntersectionObserver(function(es){
      es.forEach(function(e){ if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
    }, {rootMargin:'0px 0px -8% 0px', threshold:0.08});
    rv.forEach(function(el){ io.observe(el); });
  } else rv.forEach(function(el){ el.classList.add('in'); });

  // horizontal carousels: [data-track] with prev/next buttons in [data-for]
  document.querySelectorAll('[data-track]').forEach(function(track){
    var id = track.getAttribute('data-track');
    var cards = Array.prototype.slice.call(track.children);
    var prev = document.querySelector('[data-prev="'+id+'"]'), next = document.querySelector('[data-next="'+id+'"]');
    var bar = document.querySelector('[data-progress="'+id+'"] i');
    function step(){ return cards.length > 1 ? cards[1].offsetLeft - cards[0].offsetLeft : track.clientWidth; }
    function current(){ return Math.round(track.scrollLeft / step()); }
    function go(i){ i = Math.max(0, Math.min(cards.length - 1, i)); track.scrollTo({left: i * step(), behavior: reduce ? 'auto' : 'smooth'}); }
    if (prev) prev.addEventListener('click', function(){ go(current() - 1); });
    if (next) next.addEventListener('click', function(){ go(current() + 1); });
    function sync(){
      var i = current();
      if (track.hasAttribute('data-active')) cards.forEach(function(c, k){ c.classList.toggle('is-active', k === i); });
      if (bar) { var max = Math.max(1, track.scrollWidth - track.clientWidth); var w = Math.max(20, 100 * track.clientWidth / track.scrollWidth); bar.style.width = w + '%'; bar.style.left = ((100 - w) * track.scrollLeft / max) + '%'; }
    }
    track.addEventListener('scroll', function(){ window.requestAnimationFrame(sync); }, {passive:true});
    window.addEventListener('resize', sync); sync();

    // autoplay with play/pause
    var play = document.querySelector('[data-play="'+id+'"]');
    if (play) {
      var timer = null;
      function setIcon(on){ play.querySelector('.i-play').style.display = on ? 'none' : ''; play.querySelector('.i-pause').style.display = on ? '' : 'none'; play.setAttribute('aria-label', on ? 'Pause carousel' : 'Play carousel'); }
      function start(){ timer = setInterval(function(){ var i = current() + 1; if (track.scrollLeft + track.clientWidth >= track.scrollWidth - 4) i = 0; go(i); }, 3500); setIcon(true); }
      function stop(){ clearInterval(timer); timer = null; setIcon(false); }
      play.addEventListener('click', function(){ timer ? stop() : start(); });
      setIcon(false);
    }
  });

  // logo marquees pause
  document.querySelectorAll('[data-marquee-toggle]').forEach(function(b){
    var m = document.getElementById(b.getAttribute('data-marquee-toggle'));
    if (reduce) m.classList.add('paused');
    function ic(){ var p = m.classList.contains('paused'); b.querySelector('.i-play').style.display = p ? '' : 'none'; b.querySelector('.i-pause').style.display = p ? 'none' : ''; b.setAttribute('aria-label', p ? 'Play logos' : 'Pause logos'); }
    b.addEventListener('click', function(){ m.classList.toggle('paused'); ic(); }); ic();
  });

  // solution chips (tabs)
  document.querySelectorAll('.chips').forEach(function(g){
    g.querySelectorAll('button.chip').forEach(function(c){
      c.addEventListener('click', function(){
        g.querySelectorAll('.chip').forEach(function(o){ o.setAttribute('aria-selected', o === c); });
      });
    });
  });

  // sub navigation: highlight section in view
  var sub = document.querySelectorAll('.subnav a.lnk[href^="#"]');
  if (sub.length && 'IntersectionObserver' in window) {
    var map = {};
    sub.forEach(function(a){ var s = document.querySelector(a.getAttribute('href')); if (s) map[s.id] = a; });
    var so = new IntersectionObserver(function(es){
      es.forEach(function(e){ if (e.isIntersecting) { sub.forEach(function(a){ a.classList.remove('on'); }); map[e.target.id].classList.add('on'); } });
    }, {rootMargin:'-40% 0px -55% 0px'});
    Object.keys(map).forEach(function(k){ so.observe(document.getElementById(k)); });
  }
})();
