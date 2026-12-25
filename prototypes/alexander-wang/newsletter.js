/* the vault newsletter: the door lifts on one accessory at a time, then the walkthrough follows the link to the login */
(function () {
  'use strict';
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var door = document.getElementById('door'), pic = door.querySelector('img');
  var pieces = ['pouch-crystal', 'flipflop-wedge', 'pouch-rainbow', 'flipflop-flat'], n = 0;
  pieces.forEach(function (p) { new Image().src = 'img/' + p + '.webp'; });
  // the picture changes while the door is down
  door.addEventListener('animationiteration', function () { n = (n + 1) % pieces.length; pic.src = 'img/' + pieces[n] + '.webp'; });
  door.classList.add('is-live');

  // Inside the portfolio the email plays through to the link. Opened on its own it is left for the reader.
  if (window.self === window.top || !window.Tour) return;
  var tour = window.Tour({ scrolls: function () { return true; } });
  tour.play(async function (t) {
    await t.wait(13000);
    await t.scroll(document.querySelector('.nl-grid').getBoundingClientRect().top - 40, 1800);
    await t.wait(1500);
    await t.scroll(document.documentElement.scrollHeight, 2000);
    await t.wait(1200);
    await t.scroll(0, 1800);
    if (!t.touch) return;   // the large view stays on the email; the phone goes on to the login
    t.show();
    await t.wait(300);
    await t.tap(document.getElementById('go'));
  });
})();
