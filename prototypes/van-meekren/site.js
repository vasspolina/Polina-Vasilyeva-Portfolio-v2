(function(){
  var btn=document.querySelector('.mhead button'),menu=document.querySelector('.menu');
  if(btn&&menu){btn.addEventListener('click',function(){
    var o=menu.classList.toggle('open');btn.textContent=o?'CLOSE':'MENU';btn.setAttribute('aria-expanded',o);document.body.classList.toggle('locked',o);
  });}
  document.querySelectorAll('.lang button').forEach(function(b){b.addEventListener('click',function(){
    document.querySelectorAll('.lang button').forEach(function(x){x.setAttribute('aria-pressed',x===b)});
  })});
  document.querySelectorAll('form.vm').forEach(function(f){f.addEventListener('submit',function(e){e.preventDefault();f.classList.add('sent');f.reset();})});
  var els=document.querySelectorAll('.rv');
  if(!('IntersectionObserver' in window)||matchMedia('(prefers-reduced-motion: reduce)').matches){els.forEach(function(e){e.classList.add('in')});return}
  var vh=window.innerHeight||800;els=Array.prototype.filter.call(els,function(e){if(e.getBoundingClientRect().top<vh){e.style.transition='none';e.classList.add('in');return false}return true});
  var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{rootMargin:'0px 0px -6% 0px'});
  els.forEach(function(e){io.observe(e)});
})();
