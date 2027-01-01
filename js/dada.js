/* The Dada page. The cover catches the drawn letters one by one; posters and wallpapers are redrawn by one WebGL context,
   copied to a canvas over each still picture, and only while it is on screen. Each poster comes back to rest in between. */
(() => {
  const here = document.currentScript.src;
  const $$ = (q, r = document) => [...r.querySelectorAll(q)], calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
  // switch, glyphs
  $$(".dd-sw").forEach(b => b.onclick = () => { const on = b.getAttribute("aria-checked") !== "true"; b.setAttribute("aria-checked", on); b.closest(".dd-tile").querySelector("[data-ss]").classList.toggle("is-n", on); });
  const one = document.querySelector(".dd-one span"), G = $$(".dd-g");
  const show = g => { G.forEach(x => x.classList.toggle("is-on", x === g)); one.textContent = g.textContent; };
  G.forEach(g => { g.onmouseenter = g.onfocus = g.onclick = () => show(g); }); if (G[0]) show(G[0]);
  $$(".dd-try").forEach(t => t.addEventListener("paste", e => { e.preventDefault(); document.execCommand("insertText", false, e.clipboardData.getData("text/plain")); }));
  if (calm) return;
  // plain letters, infected one at a time, then cured: the cover, and every title on its own clock while it is on screen
  const infect = (letters, first, rest = 4200, gap = 150, live = () => true) => {
    let on = true, k = 0, order = [];
    const step = () => {
      if (!live()) return setTimeout(step, 120);
      if (k === order.length) { order = letters().sort(() => Math.random() - .5); k = 0; on = !on; return setTimeout(step, on ? 900 : rest); }
      order[k++].classList.toggle("n", !on); setTimeout(step, gap);
    };
    setTimeout(step, first);
  };
  infect(() => $$(".dd-big i.x"), 200);
  // titles: letters one by one, in lines that stay as they were set, so a wider letter never moves a word down
  const T = $$(".dd-t").map(p => ({ p, text: p.textContent, w: 0, on: false }));
  const set = o => {
    o.w = o.p.clientWidth; o.p.textContent = "";
    const words = o.text.split(" ").map((t, i) => {
      const s = document.createElement("span"); if (i) o.p.append(" ");
      for (const c of t) { const l = document.createElement("i"); l.textContent = c; if (/[ACIMOPQRXY8.,:;!?]/i.test(c)) l.className = "x"; s.append(l); }
      o.p.append(s); return s;
    });
    const tops = words.map(s => s.offsetTop), lines = []; words.forEach((s, i) => { if (!i || Math.abs(tops[i] - tops[i - 1]) > 4) lines.push([]); lines[lines.length - 1].push(s); });
    o.p.replaceChildren(...lines.map(L => { const d = document.createElement("span"); d.className = "dd-row"; L.forEach((s, i) => d.append(...(i ? [" ", s] : [s]))); return d; }));
  };
  document.fonts.load('900 40px "Dada"').then(() => {
    const seen = new IntersectionObserver(es => es.forEach(e => { T.find(o => o.p === e.target).on = e.isIntersecting; }));
    T.forEach((o, i) => {
      o.p.setAttribute("role", "img"); o.p.setAttribute("aria-label", o.text); set(o); seen.observe(o.p);
      infect(() => $$("i.x", o.p), i * 90, 2400, o.p.classList.contains("dd-s") ? 60 : 150, () => o.on);
    });
    addEventListener("resize", () => T.forEach(o => { if (o.p.clientWidth !== o.w) set(o); }));
  });

  const gl = document.createElement("canvas").getContext("webgl", { preserveDrawingBuffer: true, antialias: false }); if (!gl) return;
  const FX = ["roll", "echo", "smear", "strips", "columns", "belts", "liquid", "boil", "bite", "tiles", "swirl", "arp", "collage", "can"];
  const VS = "attribute vec2 p;varying vec2 v;void main(){v=p*.5+.5;v.y=1.-v.y;gl_Position=vec4(p,0.,1.);}";
  const FS = `precision highp float;varying vec2 v;uniform sampler2D T;uniform float t,a;uniform int m;uniform vec2 q,s;
  float h(float n){return fract(sin(n*91.345)*47453.5);} float h2(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5);}
  float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}
  float e3(float x){x=clamp(x,0.,1.);return x<.5?4.*x*x*x:1.-pow(-2.*x+2.,3.)*.5;}
  vec3 P(vec2 u){return texture2D(T,fract(u)).rgb;}
  vec3 C(vec2 u){return texture2D(T,clamp(u,.003,.997)).rgb;}
  // out of rest, held away, and back again
  float env(float p){float c=mod(t,p)/p;return e3(c/.24)-e3((c-.5)/.24);}
  vec3 foil(float x){return .5+.5*cos(6.2832*(x+vec3(0.,.33,.67)));}
  void main(){vec2 u=v;vec3 c;
  if(m==0){ // a drum: the sheet rolls round, bulging where it is near
    float r=e3(mod(t,7.)/7.*1.7+.024),k=env(7.);float y=(u.y-.5)*2.;float z=mix(y,asin(clamp(y,-1.,1.))*.6366,k);u.x=.5+(u.x-.5)*mix(1.,1./(.45+.55*sqrt(max(0.,1.-y*y))),k*.8);u.y=z*.5*mix(1.,1.5,k)+.5+r;c=P(u);}
  else if(m==1){ // echo: the sheet again inside itself
    float k=env(8.);c=P(u);vec3 g=C(vec2(.02));for(int i=1;i<8;i++){float f=float(i);vec2 w=(u-vec2(.5,.44))*(1.+f*.2*k)+vec2(.5,.44)+k*vec2(sin(t*.9+f*.45),cos(t*.7+f*.4))*.022*f;if(w.x>0.&&w.x<1.&&w.y>0.&&w.y<.86){vec3 s1=C(w);float d=step(.35,distance(s1,g));c=mod(f,2.)<.5?mix(c,s1,d):mix(c,mix(c,g,step(.35,distance(c,g))),d*k);}}if(k<.01)c=P(v);}
  else if(m==2){ // smear: a line of the sheet is held and pulled down
    float k=env(8.),l=.1+.62*(.5-.5*cos(t*.785));float w=.42*k;float y=u.y;if(y>l&&y<l+w)y=l;else if(y>=l+w)y=l+(y-l-w)*(1.-l)/max(.001,1.-l-w);u.y=y;u.x+=k*.05*sin(u.y*9.+t*2.)*step(l,v.y);c=C(u);}
  else if(m==3){ // bands slide past each other
    float k=env(6.5),b=floor(u.y*26.);float f=sin(t*.9+b*.36)+.6*sin(t*1.7-b*.21);u.x+=k*f*.34;c=P(u);}
  else if(m==4){ // columns drop and climb
    float k=env(7.5),b=floor(u.x*18.);u.y+=k*(.5*sin(t*.8+b*.5)+.12*sin(t*2.+b));c=P(u);}
  else if(m==5){ // belts: lines of type run opposite ways
    float b=floor((u.y-.3555)/.1052),k=env(9.);if(b>=0.&&b<6.){float dir=mod(b,2.)<.5?1.:-1.;u.x+=dir*e3(mod(t,9.)/9.*1.6-.3)*(1.+mod(b,3.));}else u.x+=0.;c=P(u);}
  else if(m==6){ // ink in water
    float k=env(8.);vec2 w=vec2(n2(u*3.+t*.35),n2(u*3.+9.-t*.3))-.5;w+=.5*(vec2(n2(u*7.+w*3.+t*.5),n2(u*7.-w*3.-t*.4))-.5);c=C(u+w*.34*k);}
  else if(m==7){ // drawn again eight times a second
    float g=floor(t*8.),k=.35+.65*env(6.);vec2 w=vec2(n2(u*9.+g*3.7),n2(u*9.+g*5.1+4.))-.5;float b=floor(u.y*14.);w.x+=(h(b+g)-.5)*.5*step(.86,h(b*3.+g))*env(6.);c=C(u+w*.045*k);}
  else if(m==8){ // the mask bites: eyes swell, jaws shut and open
    float o=max(0.,sin(t*1.9))*env(7.);float j=.665;float d=u.y-j;u.y=d<0.?j+d*(1.-.0*o):u.y;float z=exp(-pow((v.y-.69)/.05,2.));u.y+=o*.05*z*sign(d);vec2 e1=v-vec2(.21,.473),e2=v-vec2(.84,.458);e1.y*=1.5;e2.y*=1.5;float s1=exp(-dot(e1,e1)*55.),s2=exp(-dot(e2,e2)*55.);float bl=env(7.)*(.55+.45*sin(t*2.6));u-=(v-vec2(.21,.473))*s1*.62*bl+(v-vec2(.84,.458))*s2*.62*bl;u.x+=env(7.)*.012*sin(v.y*40.+t*9.);c=C(u);}
  else if(m==9){ // tiles change places and turn over
    float k=env(7.);vec2 g=vec2(6.,9.),i=floor(u*g),f=fract(u*g);float r=h2(i+floor(t/7.));float kk=clamp(k*2.-r,0.,1.);vec2 to=floor(vec2(h2(i+3.)*6.,h2(i+8.)*9.));vec2 w=abs(f-.5)*2.;float open=abs(1.-2.*kk);f.x=(f.x-.5)/max(.02,open)+.5;c=(f.x<0.||f.x>1.)?vec3(1.):C((mix(i,to,step(.5,kk))+f)/g);}
  else if(m==10){ // down the drain
    float k=env(8.);vec2 w=(u-vec2(.5,.4))*vec2(1.,1.5);float r=length(w),g=k*4.5*exp(-r*3.2)*(1.+.25*sin(t));float cs=cos(g),sn=sin(g);w=mat2(cs,-sn,sn,cs)*w;w*=1.+.25*k*sin(r*30.-t*4.)*exp(-r*3.);c=C(w/vec2(1.,1.5)+vec2(.5,.4));}
  else { // wallpapers: a hologram, cut in strips, its colour turning with the angle
    float W=t*.22+q.x*.8+q.y*.4;float asp=s.x/s.y;vec2 g=u;float b;float ph;
    if(m==11){b=floor(u.x*90.);g.x+=.05*sin(t*.6+b*.11)*sin(t*.37)*n2(vec2(b*.2,t*.4));g.y+=.045*sin(b*.16+t*.9);}
    else if(m==12){b=floor(u.y*70.);g.x+=.07*(n2(vec2(b*.13,t*.35))-.5)+.03*step(.8,h(b+floor(t*1.5)))*sin(t*5.);g.y+=.02*sin(u.x*7.+t*.8);}
    float d=.006+.010*(.5+.5*sin(t*.7+u.y*5.));vec3 i;
    if(m==13){ // cans side by side, going round: they fill the height, their edge is the drawn silhouette, rim and foot stay metal
      float x=u.x*asp/(851./1728.)+t*.12,k=floor(x);vec2 f=vec2(fract(x),u.y);float h=min(1.,abs(f.x-.5)/.404),a=sqrt(max(0.,1.-h*h));
      float A=texture2D(T,f).a,M=max(1.-smoothstep(.013,.016,f.y-.0394*(1.-a)),smoothstep(.942,.945,f.y-.0204*a));
      float o=.03*sin(floor(f.y*60.)*.3+t*1.3)*smoothstep(.12,.2,f.y)*smoothstep(.9,.82,f.y)*smoothstep(0.,.12,f.x)*smoothstep(1.,.88,f.x);d*=(1.-M)*smoothstep(0.,.06,f.x)*smoothstep(1.,.94,f.x);
      i=vec3(texture2D(T,f+vec2(o+d,0.)).r,texture2D(T,f+vec2(o,0.)).r,texture2D(T,f+vec2(o-d,0.)).r);
      float l=dot(i,vec3(.333));vec3 F=foil(l*.9+f.y*1.3+f.x*.7+k*.21+W);c=mix(i,F*(.35+l*1.05),.72);c+=.35*pow(max(0.,1.-abs(f.x-.5-.35*sin(W*3.+k))*5.),3.)*F;
      c=mix(c,i*(.86+.28*foil(f.x*.8+k*.21+W)),M);gl_FragColor=vec4(mix(vec3(1.),c,A),1.);return;}
    i=vec3(C(g+vec2(d,0.)).r,C(g).g,C(g-vec2(d,0.)).b);float l=dot(i,vec3(.3,.55,.15));
    ph=l*1.1+dot(v*vec2(asp,1.),vec2(.45,.8))*.8+.35*n2(v*vec2(asp,1.)*3.+t*.12)+W;vec3 F=foil(ph);
    float sheen=pow(.5+.5*sin((v.x*asp+v.y*.6)*3.2-t*.9+q.x*3.),4.);float gr=.5+.5*sin((v.x*asp-v.y)*420.);
    vec3 sc=1.-(1.-i)*(1.-F*(.22+.5*sheen));c=mix(i,sc,.85);c=mix(c,F*(.3+l*1.1),.28+.34*sheen);c+=F*gr*sheen*.12;}
  gl_FragColor=vec4(c,1.);}`;
  const sh = (k, s) => { const o = gl.createShader(k); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) console.error(gl.getShaderInfoLog(o)); return o; };
  const pr = gl.createProgram(); gl.attachShader(pr, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(pr); if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) return; gl.useProgram(pr);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.bindAttribLocation(pr, 0, "p"); gl.vertexAttribPointer(gl.getAttribLocation(pr, "p"), 2, gl.FLOAT, false, 0, 0);
  const U = n => gl.getUniformLocation(pr, n), ut = U("t"), um = U("m"), uq = U("q"), us = U("s");
  const list = $$("canvas[data-fx]").map((c, i) => ({ c, x: c.getContext("2d"), im: c.previousElementSibling, m: FX.indexOf(c.dataset.fx), t0: 0, q: [0, 0], w: [0, 0], on: false }));
  list.forEach(o => o.c.parentElement.addEventListener("pointermove", e => { const r = o.c.getBoundingClientRect(); o.w = [(e.clientX - r.left) / r.width - .5, (e.clientY - r.top) / r.height - .5]; }));
  const tex = (o, h) => { // sheets of any size, filtered well; the can is first brought to the size it is shown at, so its edge does not shimmer
    let im = o.im, F = gl.RGB;
    if (o.m === 13) { F = gl.RGBA; const k = Math.min(1, h / im.naturalHeight), c = document.createElement("canvas"); c.height = Math.round(im.naturalHeight * k); c.width = Math.round(im.naturalWidth * k); const x = c.getContext("2d"); x.imageSmoothingQuality = "high"; x.drawImage(im, 0, 0, c.width, c.height); im = c; }
    const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, F, F, gl.UNSIGNED_BYTE, im);
    for (const [k, v] of [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR]]) gl.texParameteri(gl.TEXTURE_2D, k, v); return t; };
  // opened from the disk, a browser will not give the pictures to WebGL: the same pictures then come written inside a script
  let sheets = null;
  const inside = o => {
    if (o.own) { o.dead = true; return; } o.own = o.wait = true; const name = o.im.src.split("?")[0].split("/").pop();
    sheets = sheets || new Promise((ok, no) => { const s = document.createElement("script"); s.src = here.replace("dada.js", "dada-sheets.js"); s.onload = () => ok(window.DADA_SHEETS); s.onerror = no; document.head.append(s); });
    sheets.then(S => { const im = new Image(); im.onload = () => { o.im = im; o.wait = false; }; im.src = S[name]; }, () => { o.dead = true; });
  };
  let raf = 0;
  const frame = now => {
    raf = 0; let any = false;
    for (const o of list) {
      if (!o.on || o.dead) continue; any = true; if (o.wait || !o.im.complete || !o.im.naturalWidth) continue;
      const k = Math.min(devicePixelRatio || 1, 2), w = Math.min(o.m === 13 ? 2600 : 1500, Math.round(o.c.clientWidth * k)), h = Math.round(w * o.c.clientHeight / o.c.clientWidth); if (!w || !h) continue;
      if (o.c.width !== w || o.c.height !== h) { o.c.width = w; o.c.height = h; if (o.m === 13 && o.t) { gl.deleteTexture(o.t); o.t = null; } }
      if (!o.t) try { o.t = tex(o, h); } catch (e) { inside(o); continue; }
      if (gl.canvas.width < w || gl.canvas.height < h) { gl.canvas.width = Math.max(gl.canvas.width, w); gl.canvas.height = Math.max(gl.canvas.height, h); }
      o.q = o.q.map((v, i) => v + (o.w[i] - v) * .08);
      gl.viewport(0, gl.canvas.height - h, w, h); gl.bindTexture(gl.TEXTURE_2D, o.t); gl.uniform1f(ut, Math.max(0, now - o.t0) / 1000); gl.uniform1i(um, o.m); gl.uniform2f(uq, ...o.q); gl.uniform2f(us, w, h); gl.drawArrays(gl.TRIANGLES, 0, 3);
      o.x.drawImage(gl.canvas, 0, 0, w, h, 0, 0, w, h);
    }
    if (any) raf = requestAnimationFrame(frame);
  };
  const io = new IntersectionObserver(es => { es.forEach(e => { const o = list.find(o => o.c === e.target); if (e.isIntersecting && !o.on) o.t0 = performance.now(); o.on = e.isIntersecting; }); if (!raf) raf = requestAnimationFrame(frame); }, { rootMargin: "80px" });
  list.forEach(o => io.observe(o.c));
})();
