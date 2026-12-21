/* Chobani prototype interactions */
(function(){
  var $=function(s,c){return (c||document).querySelector(s)}, $$=function(s,c){return Array.prototype.slice.call((c||document).querySelectorAll(s))};
  var reduce=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* catalog for the cart */
  var P={
    'almond-coconut':{n:'Almond Coconut Chocolate',k:'Flip® · 6oz',p:2.29,i:'img/p-almond-coconut.webp'},
    'strawberry-banana':{n:'Strawberry Banana Cashew',k:'Flip® · 6oz',p:2.29,i:'img/p-strawberry-banana.webp'},
    'mango-pineapple':{n:'Mango Pineapple',k:'Greek Yogurt Drink · 10 fl oz',p:2.99,i:'img/p-mango-pineapple.webp'},
    'peppermint-perfection':{n:'Peppermint Perfection',k:'Flip® · 4 x 4.5oz',p:6.99,i:'img/p-peppermint-perfection.webp'},
    'peppermint-mocha':{n:'Peppermint Mocha',k:'Creamer · 24 fl oz',p:5.49,i:'img/p-peppermint-mocha.webp'},
    'cookie-butter':{n:'Cookie Butter',k:'Creamer · 24 fl oz',p:5.49,i:'img/p-cookie-butter.webp'},
    'vanilla-cinnamon':{n:'Vanilla Cinnamon',k:'Zero Sugar Creamer · 24 fl oz',p:5.49,i:'img/p-vanilla-cinnamon.webp'},
    'family-pack':{n:'Family Variety Pack',k:'Greek Yogurt Drink · 8 x 10 fl oz',p:18.99,i:'img/p-family-pack.webp'},
    'greek-strawberry':{n:'Chobani® Greek Strawberry',k:'Greek · 4.5 oz',p:1.49,i:'img/p-greek-strawberry.webp'}
  };
  var FREE=23.08, KEY='chobani-proto-cart';
  var cart;
  try{cart=JSON.parse(localStorage.getItem(KEY)||'null')}catch(e){cart=null}
  if(!cart) cart={'strawberry-banana':2,'peppermint-perfection':1,'cookie-butter':1};
  function persist(){try{localStorage.setItem(KEY,JSON.stringify(cart))}catch(e){}}
  function money(v){return '$'+v.toFixed(2)}
  function renderCart(){
    var count=0,sub=0,html='',lines=0;
    Object.keys(cart).forEach(function(id){var q=cart[id],p=P[id]; if(!p||q<1) return; lines++; count+=q; sub+=q*p.p;
      html+='<div class="line"><div class="th"><img src="'+p.i+'" alt=""></div><div><b>'+p.n+'</b><small>'+p.k+'</small><div class="qty"><button data-dec="'+id+'" aria-label="Decrease">&minus;</button><span>'+q+'</span><button data-inc="'+id+'" aria-label="Increase">+</button></div></div><div class="pr">'+money(q*p.p)+'</div></div>';});
    $$('.cart-n').forEach(function(e){e.textContent=count; e.style.display=count?'':'none'});
    var L=$('#cart-lines'); if(!L) return;
    L.innerHTML=html||'<p class="empty">Your cart is empty.</p>';
    $('#cart-count').textContent='('+lines+')';
    $('#cart-sub').textContent=money(sub);
    var left=Math.max(0,FREE-sub);
    $('#ship-msg').innerHTML=left>0?'You\u2019re <b>'+money(left)+'</b> away from free shipping':'You\u2019ve unlocked free shipping';
    $('#ship-bar').style.width=Math.min(100,sub/FREE*100)+'%';
  }
  function openCart(o){$('.drawer')&&$('.drawer').classList.toggle('open',o);$('.scrim')&&$('.scrim').classList.toggle('open',o)}
  function toast(t){var e=$('.toast'); if(!e) return; e.textContent=t; e.classList.add('show'); clearTimeout(e._t); e._t=setTimeout(function(){e.classList.remove('show')},1800)}
  document.addEventListener('click',function(ev){
    var t=ev.target.closest('[data-add],[data-inc],[data-dec],[data-cart],[data-close-cart],.scrim,[data-menu],[data-toast]');
    if(!t) return;
    if(t.hasAttribute('data-add')){ev.preventDefault();var id=t.getAttribute('data-add');cart[id]=(cart[id]||0)+1;persist();renderCart();toast('Added to cart: '+P[id].n);
      t.animate&&!reduce&&t.animate([{transform:'scale(1)'},{transform:'scale(1.15)'},{transform:'scale(1)'}],{duration:300});}
    else if(t.hasAttribute('data-inc')){cart[t.getAttribute('data-inc')]++;persist();renderCart()}
    else if(t.hasAttribute('data-dec')){var d=t.getAttribute('data-dec');cart[d]--; if(cart[d]<1) delete cart[d];persist();renderCart()}
    else if(t.hasAttribute('data-cart')){ev.preventDefault();openCart(true)}
    else if(t.hasAttribute('data-close-cart')||t.classList.contains('scrim')){openCart(false)}
    else if(t.hasAttribute('data-menu')){ev.preventDefault();var m=$('.menu');var o=!m.classList.contains('open');m.classList.toggle('open',o);document.body.style.overflow=o?'hidden':''}
    else if(t.hasAttribute('data-toast')){ev.preventDefault();toast(t.getAttribute('data-toast'))}
  });
  document.addEventListener('keydown',function(e){if(e.key==='Escape'){openCart(false);var m=$('.menu');if(m&&m.classList.contains('open')){m.classList.remove('open');document.body.style.overflow=''}}});
  renderCart();

  /* newsletter */
  $$('.nl-form').forEach(function(f){f.addEventListener('submit',function(e){e.preventDefault();var ok=f.querySelector('.nl-ok'),em=f.querySelector('input[type=email]'),c=f.querySelector('input[type=checkbox]');
    if(!em.value||!/.+@.+\..+/.test(em.value)){ok.textContent='Please enter a valid email.';return}
    if(!c.checked){ok.textContent='Please confirm you are at least 18 years of age.';return}
    ok.textContent='Thanks! You\u2019re on the list.';f.reset()})});

  /* reveal */
  var rv=$$('.rv');
  if('IntersectionObserver' in window&&!reduce){var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{rootMargin:'0px 0px -8% 0px'});rv.forEach(function(e){io.observe(e)})}
  else rv.forEach(function(e){e.classList.add('in')});

  /* carousels */
  $$('.carousel').forEach(function(c){var tr=$('.track',c),nx=$('.next',c),pv=$('.prev',c);
    function step(){var k=tr.children[0];return k?k.getBoundingClientRect().width+12:300}
    function upd(){if(pv) pv.hidden=tr.scrollLeft<8; if(nx) nx.hidden=tr.scrollLeft+tr.clientWidth>=tr.scrollWidth-8}
    nx&&nx.addEventListener('click',function(){tr.scrollBy({left:step(),behavior:reduce?'auto':'smooth'})});
    pv&&pv.addEventListener('click',function(){tr.scrollBy({left:-step(),behavior:reduce?'auto':'smooth'})});
    tr.addEventListener('scroll',upd,{passive:true});window.addEventListener('resize',upd);upd();});

  /* foodservice filter */
  var fb=$('.fb');
  if(fb){var panel=$('.fpanel'),active=[];
    fb.addEventListener('click',function(){var o=!panel.classList.contains('open');panel.classList.toggle('open',o);fb.setAttribute('aria-expanded',o)});
    $$('.chip',panel).forEach(function(ch){ch.addEventListener('click',function(){var v=ch.getAttribute('data-f');
      if(v==='all'){active=[]}else{var i=active.indexOf(v); if(i>-1) active.splice(i,1); else active.push(v)}
      $$('.chip',panel).forEach(function(x){var f=x.getAttribute('data-f');x.classList.toggle('on',f==='all'?!active.length:active.indexOf(f)>-1)});
      var n=0;$$('.gcard').forEach(function(g){var tags=g.getAttribute('data-tags');var ok=active.every(function(a){return tags.indexOf(a)>-1})&&!(active.length&&g.hasAttribute('data-dup'));g.classList.toggle('hide',!ok);if(ok)n++});
      var pr=$('.promo'); if(pr) pr.style.display=active.length?'none':'';
      $('#results').textContent=n+' Results';$('.noresults').style.display=n?'none':'block';});});
    document.addEventListener('click',function(e){if(!e.target.closest('.fbar')){panel.classList.remove('open');fb.setAttribute('aria-expanded',false)}});
  }
  $$('.save').forEach(function(s){s.addEventListener('click',function(e){e.preventDefault();var on=!s.classList.contains('on');s.classList.toggle('on',on);s.lastChild.textContent=on?' Saved':' Save To Cookbook';toast(on?'Saved to your cookbook':'Removed from your cookbook')})});

  /* recipe */
  var sv=$('#serves');
  if(sv){var base=4,cur=4;
    function frac(s){s=s.replace('½',' 1/2').replace('¼',' 1/4').replace('¾',' 3/4').replace('⅓',' 1/3').replace('⅔',' 2/3').trim();var t=0;s.split(/\s+/).forEach(function(p){if(p.indexOf('/')>-1){var a=p.split('/');t+=a[0]/a[1]}else t+=parseFloat(p)});return t}
    function fmt(v){var w=Math.floor(v+1e-6),r=v-w,m=[[0,''],[.25,'¼'],[1/3,'⅓'],[.5,'½'],[2/3,'⅔'],[.75,'¾'],[1,'']],best=m[0];m.forEach(function(x){if(Math.abs(r-x[0])<Math.abs(r-best[0]))best=x});if(best[0]===1){w++;best=[0,'']}return (w?w+(best[1]?' ':''):'')+best[1]||'0'}
    $$('[data-amt]').forEach(function(e){e._v=frac(e.getAttribute('data-amt'))});
    function upd(){sv.textContent=cur;$$('[data-amt]').forEach(function(e){e.textContent=fmt(e._v*cur/base)})}
    $('#sv-dec').addEventListener('click',function(){if(cur>1){cur--;upd()}});
    $('#sv-inc').addEventListener('click',function(){if(cur<16){cur++;upd()}});
    $$('.spoon').forEach(function(s){s.addEventListener('click',function(){var d=!s.classList.contains('done');s.classList.toggle('done',d);s.querySelector('span').textContent=d?'Completed!':'Mark As Complete'})});
    var links=$$('.steps-nav a[href^="#step"]');
    if('IntersectionObserver' in window){var so=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){links.forEach(function(l){l.classList.toggle('on',l.getAttribute('href')==='#'+e.target.id)})}})},{rootMargin:'-40% 0px -55% 0px'});$$('.step').forEach(function(s){so.observe(s)})}
  }

  /* product gallery */
  var gal=$('.gal');
  if(gal){var sl=$('.slides',gal),ds=$$('.dots button',gal),gi=0;
    function go(i){gi=(i+ds.length)%ds.length;sl.style.transform='translateX('+(-100*gi)+'%)';ds.forEach(function(d,k){d.classList.toggle('on',k===gi)})}
    ds.forEach(function(d,k){d.addEventListener('click',function(){go(k)})});
    var x0=null;gal.addEventListener('pointerdown',function(e){x0=e.clientX});gal.addEventListener('pointerup',function(e){if(x0===null)return;var dx=e.clientX-x0;if(Math.abs(dx)>40)go(gi+(dx<0?1:-1));x0=null});
    $$('.flv button').forEach(function(b){b.addEventListener('click',function(){$$('.flv button').forEach(function(x){x.classList.remove('on')});b.classList.add('on');$('.flv-name').textContent=b.getAttribute('aria-label')})});
    $$('.size').forEach(function(b){b.addEventListener('click',function(){$$('.size').forEach(function(x){x.classList.remove('on')});b.classList.add('on')})});
    var nh=$('.nut-h'),nb=$('.nut-b');
    nh.addEventListener('click',function(){var o=nh.getAttribute('aria-expanded')!=='true';nh.setAttribute('aria-expanded',o);nb.style.maxHeight=o?nb.scrollHeight+'px':'0px'});
    nb.style.maxHeight=nb.scrollHeight+'px';
  }

  /* product listing chips */
  var chips=$$('.chips .chip');
  chips.forEach(function(c){c.addEventListener('click',function(){var f=c.getAttribute('data-f');chips.forEach(function(x){x.classList.toggle('on',x===c)});
    $$('.pcard').forEach(function(p){p.classList.toggle('hide',f!=='all'&&p.getAttribute('data-tags').indexOf(f)<0)})})});
  $$('.heart').forEach(function(h){h.addEventListener('click',function(e){e.preventDefault();h.classList.toggle('on');h.setAttribute('aria-pressed',h.classList.contains('on'))})});
  $$('.swatches button').forEach(function(b){b.addEventListener('click',function(){$$('button',b.parentNode).forEach(function(x){x.classList.remove('on')});b.classList.add('on')})});

  /* count up */
  var stats=$$('[data-count]');
  if(stats.length&&'IntersectionObserver' in window&&!reduce){var co=new IntersectionObserver(function(es){es.forEach(function(e){if(!e.isIntersecting)return;co.unobserve(e.target);var el=e.target,to=+el.getAttribute('data-count'),pre=el.getAttribute('data-pre')||'',suf=el.getAttribute('data-suf')||'',t0=null;
    function f(ts){if(!t0)t0=ts;var k=Math.min(1,(ts-t0)/1400),v=Math.round(to*(1-Math.pow(1-k,3)));el.textContent=pre+v+suf;if(k<1)requestAnimationFrame(f)}requestAnimationFrame(f)})},{threshold:.4});stats.forEach(function(s){co.observe(s)})}

  /* library: copy hex */
  $$('[data-hex]').forEach(function(b){b.addEventListener('click',function(){var h=b.getAttribute('data-hex');if(navigator.clipboard)navigator.clipboard.writeText(h).catch(function(){});toast('Copied '+h)})});
})();
