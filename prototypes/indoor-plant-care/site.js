(function(){
  var g=document.querySelector('.giant'),gs=g&&g.querySelector('span');
  // on phones the letters themselves, not their side bearings, reach both margins
  function fit(){if(!gs)return;g.style.fontSize='';var m=innerWidth<=768,cs=getComputedStyle(g.parentNode),cur=parseFloat(getComputedStyle(g).fontSize),
    w=m?g.parentNode.clientWidth-parseFloat(cs.paddingLeft)-parseFloat(cs.paddingRight):g.clientWidth;
    g.style.fontSize=(cur*w/(gs.offsetWidth-(m?cur*.02:0))).toFixed(2)+'px'}
  fit();addEventListener('resize',fit);if(document.fonts)document.fonts.ready.then(fit);
  var els=document.querySelectorAll('.rv');
  if(!('IntersectionObserver' in window)||matchMedia('(prefers-reduced-motion: reduce)').matches){els.forEach(function(e){e.classList.add('in')});return}
  var vh=window.innerHeight||800;
  els=Array.prototype.filter.call(els,function(e){if(e.getBoundingClientRect().top<vh*.9){e.classList.add('in');return false}return true});
  var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{rootMargin:'0px 0px -6% 0px'});
  els.forEach(function(e){io.observe(e)});
})();
