/* Chobani design library on the project page: the prototype's cart, chips, hearts, swatches and copy, kept inside .chl */
(function(){
  var lib=document.querySelector('.sec.chl'), over=document.querySelector('.chl-cart'); if(!lib||!over) return;
  var $=function(s){return over.querySelector(s)||lib.querySelector(s)}, $$=function(s,c){return Array.prototype.slice.call((c||lib).querySelectorAll(s))};
  var reduce=matchMedia('(prefers-reduced-motion: reduce)').matches, base=over.dataset.base;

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
      html+='<div class="line"><div class="th"><img src="'+base+p.i+'" alt=""></div><div><b>'+p.n+'</b><small>'+p.k+'</small><div class="qty"><button data-dec="'+id+'" aria-label="Decrease">&minus;</button><span>'+q+'</span><button data-inc="'+id+'" aria-label="Increase">+</button></div></div><div class="pr">'+money(q*p.p)+'</div></div>';});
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
  [lib,over].forEach(function(root){root.addEventListener('click',function(ev){
    var t=ev.target.closest('[data-add],[data-inc],[data-dec],[data-cart],[data-close-cart],.scrim,[data-toast]'); if(!t) return;
    var d=t.dataset;
    if(d.add){cart[d.add]=(cart[d.add]||0)+1;persist();renderCart();toast('Added to cart: '+P[d.add].n)}
    else if(d.inc){cart[d.inc]++;persist();renderCart()}
    else if(d.dec){if(--cart[d.dec]<1) delete cart[d.dec];persist();renderCart()}
    else if('cart' in d) openCart(true);
    else if('closeCart' in d||t.classList.contains('scrim')) openCart(false);
    else if(d.toast){ev.preventDefault();toast(d.toast)}
  })});
  document.addEventListener('keydown',function(e){if(e.key==='Escape') openCart(false)});
  renderCart();

  $$('.toc a').forEach(function(a){a.addEventListener('click',function(e){e.preventDefault();
    lib.querySelector(a.getAttribute('href')).scrollIntoView({behavior:reduce?'auto':'smooth'})})});
  var chips=$$('.chips .chip');
  chips.forEach(function(c){c.addEventListener('click',function(){chips.forEach(function(x){x.classList.toggle('on',x===c)});
    $$('.pcard').forEach(function(p){p.classList.toggle('hide',c.dataset.f!=='all'&&p.dataset.tags.indexOf(c.dataset.f)<0)})})});
  $$('.heart').forEach(function(h){h.addEventListener('click',function(){h.setAttribute('aria-pressed',h.classList.toggle('on'))})});
  [['.swatches','button'],['.sizes','.size:not(.dis)']].forEach(function(g){$$(g[0]).forEach(function(w){var bs=$$(g[1],w);
    bs.forEach(function(b){b.addEventListener('click',function(){bs.forEach(function(x){x.classList.toggle('on',x===b)})})})})});
  $$('[data-hex]').forEach(function(b){b.addEventListener('click',function(){var h=b.dataset.hex;
    if(navigator.clipboard) navigator.clipboard.writeText(h).catch(function(){}); toast('Copied '+h)})});
})();
