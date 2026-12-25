(function(){
  var track=document.querySelector('.track'),slides=[].slice.call(track.children),dots=document.querySelector('.dots'),i=0;
  function go(n){i=(n+slides.length)%slides.length;track.scrollTo({left:slides[i].offsetLeft-slides[0].offsetLeft})}
  slides.forEach(function(s,k){
    var b=document.createElement('button');b.type='button';b.setAttribute('role','tab');b.setAttribute('aria-label','Slide '+(k+1)+' of '+slides.length);
    b.addEventListener('click',function(){go(k)});dots.appendChild(b);
  });
  function mark(){
    i=Math.round(track.scrollLeft/track.clientWidth);
    [].forEach.call(dots.children,function(b,k){b.setAttribute('aria-selected',k===i)});
  }
  track.addEventListener('scroll',mark,{passive:true});mark();
  document.querySelector('.prev').addEventListener('click',function(){go(i-1)});
  document.querySelector('.next').addEventListener('click',function(){go(i+1)});
  track.addEventListener('keydown',function(e){if(e.key==='ArrowLeft'){e.preventDefault();go(i-1)}if(e.key==='ArrowRight'){e.preventDefault();go(i+1)}});
  // every slide leads down to the base picker
  slides.forEach(function(s){s.addEventListener('click',function(e){e.preventDefault();var b=document.getElementById('base');window.scrollTo({top:b.offsetTop,behavior:'smooth'})})});
  var jars=[].slice.call(document.querySelectorAll('.jar'));
  jars.forEach(function(j){j.addEventListener('click',function(){jars.forEach(function(k){k.setAttribute('aria-pressed',k===j)})})});
  var burger=document.querySelector('.burger'),nav=document.querySelector('.nav');
  burger.addEventListener('click',function(){var on=nav.classList.toggle('is-open');burger.setAttribute('aria-expanded',on)});
  [].forEach.call(document.querySelectorAll('a[href="#"]'),function(a){a.addEventListener('click',function(e){e.preventDefault()})});
  var f=document.querySelector('.search');f.addEventListener('submit',function(e){e.preventDefault()});
})();
