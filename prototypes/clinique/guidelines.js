(function(){
  // names, claims and bases are the ones on the packs and in the campaign; colours are sampled from the campaign photography
  var CARE={
    irritation:{t:'irritation',c:'#11852D',l:'Calm + comfort skin\nwith Lactobacillus\nProbiotics.'},
    pores:{t:'pores & uneven texture',c:'#5594D3'},
    tone:{t:'uneven skin tone',c:'#FFFFFF',light:1},
    lines:{t:'lines & wrinkles',c:'#5A3DB2',l:'Smooth lines\n+ re-plump with\nWhey Protein.'},
    fatigue:{t:'fatigue',c:'#E45D1F',l:'Energise + revive\nglow with Taurine.'}};
  var BASE={jelly:{t:'jelly'},gel:{t:'gel'},lotion:{t:'lotion+'}};
  var S={base:'jelly',care:'fatigue'},$=function(q,e){return [].slice.call((e||document).querySelectorAll(q))};
  function el(t,c,h){var e=document.createElement(t);if(c)e.className=c;if(h!=null)e.textContent=h;return e}
  function rgb(h){return [1,3,5].map(function(i){return parseInt(h.substr(i,2),16)}).join(' ')}
  function cmyk(h){var a=rgb(h).split(' ').map(function(v){return v/255}),k=1-Math.max.apply(0,a);return a.map(function(v){return k==1?0:Math.round((1-v-k)/(1-k)*100)}).concat(Math.round(k*100)).join(' ')}

  $('.opts').forEach(function(o){var set=o.dataset.set,D=set=='base'?BASE:CARE;
    Object.keys(D).forEach(function(k){var b=el('button','',D[k].t);b.type='button';b.dataset.k=k;b.addEventListener('click',function(){S[set]=k;draw(set)});o.appendChild(b)})});

  $('.bottle').forEach(function(b){['cart','glass','fill'].forEach(function(c){var i=el('img',c);i.alt='';b.appendChild(i)});b.setAttribute('role','img')});

  var ad=document.querySelector('.ad');
  function draw(what){
    var c=CARE[S.care];
    $('.opts').forEach(function(o){$('button',o).forEach(function(b){b.setAttribute('aria-pressed',b.dataset.k==S[o.dataset.set])})});
    $('.bottle').forEach(function(b){
      b.children[0].src='gl/cart-'+S.care+'.webp';b.children[1].src=b.children[2].src='gl/open-'+S.base+'.webp';
      b.classList.toggle('clear',S.base=='jelly');b.setAttribute('aria-label','clinique iD '+BASE[S.base].t+' with the '+c.t+' cartridge');
      if(what&&b.dataset.live!=null){b.classList.remove('drop');void b.offsetWidth;b.classList.add('drop')}});
    ad.className='ad is-'+S.care;
    var x=ad.querySelector('.ad-tex');x.style.backgroundColor=S.care=='tone'?'#F1F1F1':c.c;x.style.backgroundImage=S.care=='tone'?'none':'url(gl/tex-'+S.care+'.webp)';
    x.querySelector('b').textContent=c.t;x.querySelector('span').textContent=c.l||'';
    if(what)document.getElementById('say').textContent=BASE[S.base].t+' + '+c.t;
  }
  $('.ratios button').forEach(function(b){b.addEventListener('click',function(){$('.ratios button').forEach(function(x){x.setAttribute('aria-pressed',x==b)});ad.style.setProperty('--r',b.dataset.r)})});

  if(window.matchMedia('(max-width:768px)').matches)document.querySelector('[data-r="9/16"]').click();

  // colour: open a column, press it again to copy its value
  var col=document.getElementById('colour');
  Object.keys(CARE).forEach(function(k,n){var d=CARE[k],b=el('button',d.light?'light':'');b.type='button';b.style.setProperty('--bg',d.c);b.setAttribute('aria-expanded',n==0);
    b.appendChild(el('span','w',d.t));var v=el('span','v',d.c);v.appendChild(el('span','','RGB '+rgb(d.c)));v.appendChild(el('span','','CMYK '+cmyk(d.c)));b.appendChild(v);
    b.addEventListener('click',function(){
      if(b.getAttribute('aria-expanded')!='true'){$('button',col).forEach(function(x){x.setAttribute('aria-expanded',x==b)});return}
      var t=v.firstChild,done=function(){t.nodeValue='Copied';document.getElementById('say').textContent='Copied '+d.c;setTimeout(function(){t.nodeValue=d.c},1200)};
      if(navigator.clipboard&&window.isSecureContext)navigator.clipboard.writeText(d.c).then(done,old);else old();
      function old(){var a=el('textarea');a.value=d.c;a.style.position='fixed';a.style.opacity=0;document.body.appendChild(a);a.select();var ok=false;try{ok=document.execCommand('copy')}catch(e){}a.remove();b.focus({preventScroll:true});if(ok)done()}
    });col.appendChild(b)});
  Object.keys(CARE).forEach(function(k){new Image().src='gl/cart-'+k+'.webp'});Object.keys(BASE).forEach(function(k){new Image().src='gl/open-'+k+'.webp'});
  draw();
})();
