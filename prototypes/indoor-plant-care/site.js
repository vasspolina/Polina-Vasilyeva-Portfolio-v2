(function(){
  var g=document.querySelector('.giant'),gs=g&&g.querySelector('span');
  // on phones the letters themselves, not their side bearings, reach both margins
  function fit(){if(!gs)return;g.style.fontSize='';var m=innerWidth<=768,cs=getComputedStyle(g.parentNode),cur=parseFloat(getComputedStyle(g).fontSize),
    w=m?g.parentNode.clientWidth-parseFloat(cs.paddingLeft)-parseFloat(cs.paddingRight):g.clientWidth;
    g.style.fontSize=(cur*w/(gs.offsetWidth-(m?cur*.02:0))).toFixed(2)+'px'}
  fit();addEventListener('resize',fit);if(document.fonts)document.fonts.ready.then(fit);
  var els=document.querySelectorAll('.rv,.grow');
  if(!('IntersectionObserver' in window)||matchMedia('(prefers-reduced-motion: reduce)').matches){els.forEach(function(e){e.classList.add('in')});return}
  var vh=window.innerHeight||800;
  els=Array.prototype.filter.call(els,function(e){if(e.getBoundingClientRect().top<vh*.9){e.classList.add('in');return false}return true});
  var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{rootMargin:'0px 0px -6% 0px'});
  els.forEach(function(e){io.observe(e)});
  // the leaves lean a little away from the pointer, each about its own tip
  document.querySelectorAll('.floor.grow').forEach(function(row){
    var all=[].slice.call(row.querySelectorAll('.ig-lean'));
    row.addEventListener('pointermove',function(e){
      if(e.pointerType==='touch')return;
      var at=all.map(function(g){return g.getBoundingClientRect()});
      all.forEach(function(g,i){var b=at[i],dx=b.left+b.width/2-e.clientX,dy=b.top+b.height/2-e.clientY,far=Math.max(120,b.width*2);
        g.style.setProperty('--lean',((dx<0?-1:1)*7*Math.max(0,1-Math.hypot(dx,dy)/far)).toFixed(1)+'deg')})});
    row.addEventListener('pointerleave',function(){all.forEach(function(g){g.style.setProperty('--lean','0deg')})})});
})();
