(function(){
  var g=document.querySelector('.giant'),gs=g&&g.querySelector('span');
  function fit(){if(!gs||innerWidth<=768){if(g)g.style.fontSize='';return}g.style.fontSize='';var w=g.clientWidth,cur=parseFloat(getComputedStyle(g).fontSize);g.style.fontSize=(cur*w/gs.offsetWidth).toFixed(2)+'px'}
  fit();addEventListener('resize',fit);if(document.fonts)document.fonts.ready.then(fit);
  var els=document.querySelectorAll('.rv');
  if(!('IntersectionObserver' in window)||matchMedia('(prefers-reduced-motion: reduce)').matches){els.forEach(function(e){e.classList.add('in')});return}
  var vh=window.innerHeight||800;
  els=Array.prototype.filter.call(els,function(e){if(e.getBoundingClientRect().top<vh*.9){e.classList.add('in');return false}return true});
  var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{rootMargin:'0px 0px -6% 0px'});
  els.forEach(function(e){io.observe(e)});
})();
