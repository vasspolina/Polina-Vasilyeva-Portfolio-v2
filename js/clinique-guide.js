/* clinique iD guidelines: build a bottle, open and copy a colour, try the layout in each format. */
(function(){
  var book=document.querySelector('.cg-book');if(!book)return;
  var GL=book.dataset.gl;
  // names, claims and bases are the ones on the packs and in the campaign; colours are sampled from the campaign photography
  var CARE={
    irritation:{t:'irritation',c:'#11852D',l:'Calm + comfort skin\nwith Lactobacillus\nProbiotics.'},
    pores:{t:'pores & uneven texture',c:'#5594D3'},
    tone:{t:'uneven skin tone',c:'#FFFFFF',light:1},
    lines:{t:'lines & wrinkles',c:'#5A3DB2',l:'Smooth lines\n+ re-plump with\nWhey Protein.'},
    fatigue:{t:'fatigue',c:'#E45D1F',l:'Energise + revive\nglow with Taurine.'}};
  var BASE={jelly:{t:'jelly'},gel:{t:'gel'},lotion:{t:'lotion+'}};
  var S={base:'jelly',care:'fatigue'},$=function(q,e){return [].slice.call((e||book).querySelectorAll(q))};
  function el(t,c,h){var e=document.createElement(t);if(c)e.className=c;if(h!=null)e.textContent=h;return e}
  function rgb(h){return [1,3,5].map(function(i){return parseInt(h.substr(i,2),16)}).join(' ')}
  function cmyk(h){var a=rgb(h).split(' ').map(function(v){return v/255}),k=1-Math.max.apply(0,a);return a.map(function(v){return k==1?0:Math.round((1-v-k)/(1-k)*100)}).concat(Math.round(k*100)).join(' ')}

  $('.cg-opts').forEach(function(o){var set=o.dataset.set,D=set=='base'?BASE:CARE;
    Object.keys(D).forEach(function(k){var b=el('button','',D[k].t);b.type='button';b.dataset.k=k;b.addEventListener('click',function(){auto=0;S[set]=k;draw(set)});o.appendChild(b)})});

  $('.cg-bottle').forEach(function(b){var m=el('div','cg-mirror');[b,m].forEach(function(p){['cg-cart','cg-glass','cg-fill'].forEach(function(c){var i=el('img',c);i.alt='';p.appendChild(i)})});b.appendChild(m);b.setAttribute('role','img')});

  var ad=book.querySelector('.cg-ad');
  var copy=ad.querySelector('.cg-ad-copy'),set='',turn=0;
  // the ad's words, each in its own span with its place in the order; line breaks stay
  function words(e,s,from,gap){e.textContent='';s.split(/(\s+)/).forEach(function(w){if(!w)return;if(/\s/.test(w)){e.appendChild(document.createTextNode(w));return}
    var i=el('i','cg-word',w);i.style.setProperty('--d',from+'ms');from+=gap;e.appendChild(i)});return from}
  function next(){if(turn)return;var k=Object.keys(CARE),go=function(){turn=0;S.care=k[(k.indexOf(S.care)+1)%k.length];draw(auto?'auto':'care')};
    if(still||!copy.classList.contains('cg-run'))return go();
    copy.classList.add('cg-out');turn=setTimeout(go,300)}
  ad.querySelector('.cg-next').addEventListener('click',function(){auto=0;next()});
  function draw(what){
    clearTimeout(turn);turn=0;copy.classList.remove('cg-out');last=Date.now();
    var c=CARE[S.care];
    $('.cg-opts').forEach(function(o){$('button',o).forEach(function(b){b.setAttribute('aria-pressed',b.dataset.k==S[o.dataset.set])})});
    $('.cg-bottle').forEach(function(b){
      $('img',b).forEach(function(i){i.src=GL+(i.className=='cg-cart'?'cart-'+S.care:'open-'+S.base)+'.webp'});
      b.classList.toggle('cg-clear',S.base=='jelly');b.setAttribute('aria-label','clinique iD '+BASE[S.base].t+' with the '+c.t+' cartridge');
      if(what&&b.dataset.live!=null){b.classList.remove('cg-drop');void b.offsetWidth;b.classList.add('cg-drop')}});
    ad.className='cg-ad is-'+S.care;
    var x=ad.querySelector('.cg-ad-tex');x.style.backgroundColor=S.care=='tone'?'#F1F1F1':c.c;x.style.backgroundImage=S.care=='tone'?'none':'url('+GL+'tex-'+S.care+'.webp)';
    if(set!=S.care){set=S.care;words(copy.querySelector('span'),c.l||'',words(copy.querySelector('b'),c.t,0,200)+100,120)}
    if(what&&what!='auto')book.querySelector('.cg-say').textContent=BASE[S.base].t+' + '+c.t;
  }
  $('.cg-ratios button').forEach(function(b){b.addEventListener('click',function(){$('.cg-ratios button').forEach(function(x){x.setAttribute('aria-pressed',x==b)});ad.style.setProperty('--r',b.dataset.r)})});

  if(book.clientWidth<=768)book.querySelector('[data-r="9/16"]').click();

  // colour: open a column, press it again to copy its value
  var col=book.querySelector('.cg-colour');
  Object.keys(CARE).forEach(function(k,n){var d=CARE[k],b=el('button',d.light?'cg-light':'');b.type='button';b.style.setProperty('--bg',d.c);b.setAttribute('aria-expanded',n==0);
    b.appendChild(el('span','cg-w',d.t));var v=el('span','cg-v',d.c);v.appendChild(el('span','','RGB '+rgb(d.c)));v.appendChild(el('span','','CMYK '+cmyk(d.c)));b.appendChild(v);
    b.addEventListener('click',function(){
      if(b.getAttribute('aria-expanded')!='true'){$('button',col).forEach(function(x){x.setAttribute('aria-expanded',x==b)});return}
      var t=v.firstChild,done=function(){t.nodeValue='Copied';book.querySelector('.cg-say').textContent='Copied '+d.c;setTimeout(function(){t.nodeValue=d.c},1200)};
      if(navigator.clipboard&&window.isSecureContext)navigator.clipboard.writeText(d.c).then(done,old);else old();
      function old(){var a=el('textarea');a.value=d.c;a.style.position='fixed';a.style.opacity=0;document.body.appendChild(a);a.select();var ok=false;try{ok=document.execCommand('copy')}catch(e){}a.remove();b.focus({preventScroll:true});if(ok)done()}
    });col.appendChild(b)});
  // the other cartridges and bases load as the guide comes near, so a choice shows at once
  function load(){Object.keys(CARE).forEach(function(k){new Image().src=GL+'cart-'+k+'.webp'});Object.keys(BASE).forEach(function(k){new Image().src=GL+'open-'+k+'.webp'})}
  if('IntersectionObserver' in window){var io=new IntersectionObserver(function(e){if(e[0].isIntersecting){io.disconnect();load()}},{rootMargin:'600px'});io.observe(book)}else load();
  draw();
  // motion: each chapter arrives once as it comes into view; until a choice is made, the cartridges take turns by themselves
  var auto=1,last=Date.now(),seen=[],still=window.matchMedia&&matchMedia('(prefers-reduced-motion:reduce)').matches;
  if(!still&&'IntersectionObserver' in window){
    book.classList.add('cg-live');
    var once=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('cg-in');once.unobserve(e.target)}})},{threshold:.12});
    $('.cg-ch,.cg-cover').forEach(function(c){once.observe(c)});
    var live=new IntersectionObserver(function(es){es.forEach(function(e){var i=seen.indexOf(e.target);if(e.isIntersecting&&i<0){if(!seen.length)last=Date.now();seen.push(e.target);if(e.target.contains(ad)&&!copy.classList.contains('cg-run')){last=Date.now();copy.classList.add('cg-run')}}if(!e.isIntersecting&&i>=0)seen.splice(i,1)})},{threshold:.3});
    $('.cg-stage,.cg-bench').forEach(function(c){live.observe(c)});
    setInterval(function(){if(auto&&seen.length&&!document.hidden&&Date.now()-last>=4200)next()},200);
  }
})();
