import * as T from 'three';
import * as K from './kit.js';
import {sewn} from './cloth.js';
import {brief,boxer} from './brief.js';
import {garments} from './garments.js';
import {care} from './care.js';
const {tex,put,V}=K, SKY='#8db0dc', WHITE='#f4f4f4';
const cartonOf=async g=>K.carton(await tex('carton-'+g,8192),await tex('roof-flash',1024));
const boxOf=async g=>K.box(await tex('box-'+g,8192),8.25,2.69,9.75);
const brickOf=async g=>K.brick(await tex('brick-'+g,8192),5.45,2.7,6.5);
const pouchOf=async(sim,mat)=>K.pouch(await tex('pouch-front',3000),null,{sim,mat});
const leaning=(p,x,z,ry,y=0,lean=-.22,st=1)=>{const g=new T.Group();p.rotation.x=lean;p.position.set(0,.02,0);g.add(p);if(st){const s=K.stand();s.position.set(0,0,.66);s.rotation.x=lean;g.add(s)}return put(g,x,y,z,ry)};
const soft=(k=1)=>K.env([[-62,50,34,24,7.5*k],[64,34,16,30,2.6*k],[-10,82,60,14,1.6*k]],.36*k,.3*k);
const sun=(az=-56,el=42,fill=1)=>K.env([[az,el,13,13,44],[72,26,30,34,1.2*fill],[-8,84,50,12,1.1]],.4*fill,.28*fill);   // one window to the left, a white card to the right
const flat=(k=1)=>K.env([[-70,38,34,22,8*k],[90,30,22,20,1.2*k]],.42*k,.2);   // raking light for things lying down
const cotton=()=>K.env([[-64,30,22,18,13],[76,36,34,26,1.5],[0,80,60,12,1.2]],.5,.3);   // one window, low from the left, so knit and folds both read
const down={cam:[0,-.01,30],up:[0,1,0]};
const back=(c)=>K.mesh(new T.PlaneGeometry(200,200),new T.MeshStandardMaterial({color:c,roughness:.85}));
const trio=async(s,bagM,cm,bm,o={})=>{s.add(K.cyc(o.bg||SKY));const b=K.chip(bagM);s.add(put(b,-6.4,0,.4,.2,-.03));s.add(put(cm,.4,0,1.2,-.32));s.add(put(bm,7.2,0,-.2,-.24));return{env:soft(),cam:[0,9.5,46],at:[.4,5.5,0],fov:22.5,size:[2100,1400],exp:.86}};
// micro rib up close: stitches as relief on a tile of eight wales, for cloth laid on modelled ribs
export function knit(n=1024){
  let q=9;const rnd=()=>(q=(q*16807)%2147483647)/2147483647,J=Float32Array.from({length:n*n},rnd),H=new Float32Array(n*n),am=Float32Array.from({length:128},()=>.82+rnd()*.36);
  for(let y=0;y<n;y++)for(let x=0;x<n;x++){const u=x/128,i=u|0,e=Math.abs(u-i-.5)*2,w=y/64+.62*e,c=Math.floor(w)&15,t=w-Math.floor(w);H[y*n+x]=am[c*8+i]*Math.pow(Math.sin(t*Math.PI),.7)*(1-e**7)*(1-.45*Math.exp(-((e/.16)**2)))}
  const S=H.slice();for(let y=0;y<n;y++)for(let x=0;x<n;x++){let v=0;for(let k=-3;k<4;k++)v+=J[((y+k*2+n)%n)*n+(x+k+n)%n];H[y*n+x]+=(v/7-.5)*.5}
  const px=(f,c)=>K.canvasTex(n,n,g=>{const d=g.createImageData(n,n);for(let y=0;y<n;y++)for(let x=0;x<n;x++){const k=y*n+x,v=f(x,y,k);d.data.set([v[0],v[1],v[2],255],k*4)}g.putImageData(d,0,0)},c),G=(x,y)=>H[((y+n)%n)*n+(x+n)%n];
  const nm=px((x,y)=>[128+(G(x-2,y)-G(x+2,y))*170,128-(G(x,y-2)-G(x,y+2))*170,225]),col=px((x,y,k)=>{const v=255*(.85+.15*Math.min(1,S[k]*1.15))*(.985+.03*J[k]);return[v,v,v*.992]},1);
  const m=K.cloth('#f5f4f1',{map:col,normalMap:nm,normalScale:new T.Vector2(.8,.8),roughness:.95});
  return{m,px}}
export const scenes={...garments,...care(knit),
 async hero(s){s.add(K.room('#eceae6',null,-13,await tex('wall',4096)));const f=.1;s.add(put(K.tray(26,14),0,0,0,.012));
  s.add(put(await boxOf('short sleeve crewnecks'),-5.3,f,-2.9,.16));s.add(put(await cartonOf('briefs'),8.7,f,-1.1,-.5));
  s.add(put(await brickOf('v-neck bralettes'),-7.7,f,2.3,.3));s.add(leaning(await pouchOf({crease:2.5,cap:.6},{roughness:.17}),2.5,1.5,-.05,f));
  return{env:sun(),cam:[-1.2,12.4,46],at:[.3,4.9,0],fov:22.4,size:[2400,1350],exp:.64,lens:.13,focus:[0,4,2.2]}},
 async carton(s){s.add(K.cyc(WHITE));s.add(put(await cartonOf('briefs'),0,0,0,-.5));return{env:sun(-66,46),cam:[0,10,30],at:[0,5,0],fov:25,size:[1440,1800],exp:.5}},
 async cartons(s){s.add(K.cyc(WHITE));for(const[g,x,z,r]of[['thongs',-4.7,-.6,.3],['briefs',0,.6,0],['boxer briefs',4.7,-.6,-.3]])s.add(put(await cartonOf(g),x,0,z,r));return{env:soft(),cam:[0,9,34],at:[0,4.9,0],fov:24,size:[3000,2000],exp:.86}},
 async box(s){s.add(K.cyc(WHITE));s.add(put(await boxOf('short sleeve crewnecks'),0,0,0,-.45));return{env:sun(-66,46),cam:[0,10,34],at:[0,4.6,0],fov:25,size:[1440,1800],exp:.5}},
 async brick(s){s.add(K.cyc(WHITE));s.add(put(await brickOf('triangle bralettes'),0,0,0,-.55));return{env:sun(-66,46),cam:[0,8.4,24],at:[0,3.05,0],fov:23,size:[1440,1800],exp:.5}},
 async pouch(s){s.add(K.cyc(WHITE));s.add(leaning(await pouchOf(),0,0,-.22));return{env:sun(-74,34),cam:[0,8,33],at:[0,4.5,-.6],fov:24,size:[1440,1800],exp:.5}},
 // the inside of a ribbed neck, close up: every wale is modelled, the stitches on it are relief, the labels are woven and sewn down
 async label(s){s.add(put(back(WHITE),0,0,-.9));const W=5.6,P=.078,n=1024;
  const{m,px}=knit(n);
  const wale=x=>{const e=Math.abs(x/P-Math.floor(x/P)-.5)*2;return .021*Math.sqrt(Math.max(0,1-e**2.6))};
  const top=x=>1.5+.075*x*x,calm=(x,y)=>1-.94*Math.exp(-((x/2.3)**4))*Math.exp(-(((y-.7)/2)**4)),z=(x,y)=>calm(x,y)*(.14*Math.sin(x*.7+y*.5)*Math.sin(y*.6)+.05*Math.sin(x*1.6-y)+.012*Math.sin(x*4.1+y*2.3));   // the knit lies flat behind the label, so the label hangs level
  const N=Math.round(2*W/P)*8;
  s.add(K.mesh(K.sheet(N,130,(u,v)=>{const x=(u-.5)*2*W,y=top(x)-.2-v*7.4,X=x+.018*Math.sin(y*1.7+x*.6);return[X,y,z(x,y)+wale(x)-.02,x/P/8,y/.8]}),m));
  // the neck binding: folded over the edge, gathered slightly by its two rows of cover stitch
  const bz=(x,v)=>z(x,top(x)-v*.62)+.035+.1*Math.pow(Math.max(0,1-Math.abs(2*v-1)**3.2),.5)-.028*Math.exp(-(((v-.74)/.045)**2))-.028*Math.exp(-(((v-.88)/.045)**2)),by=(x,v)=>top(x)+.06-v*.62+.006*Math.sin(x*9);
  s.add(K.mesh(K.sheet(N,44,(u,v)=>{const x=(u-.5)*2*W;return[x-(v-.5)*.62*-.15*x,by(x,v),bz(x,v)+wale(x)*Math.min(1,v*8,(1-v)*8),x/P/8,v*.775]}),m));
  const thr=new T.MeshStandardMaterial({color:'#fbfaf8',roughness:.7}),st=(x0,y0,z0,x1,y1,z1,r)=>{const a=V(x0,y0,z0),d=V(x1,y1,z1).sub(a),o=K.mesh(new T.CapsuleGeometry(r,d.length(),4,8),thr);o.position.copy(a.addScaledVector(d,.5));o.quaternion.setFromUnitVectors(V(0,1,0),d.clone().normalize());s.add(o)};
  for(const v of[.74,.88])for(let x=-4.9;x<4.9;x+=.118){const f=t=>[t-(v-.5)*.62*-.15*t,by(t,v),bz(t,v)+.026];st(...f(x),...f(x+.088),.0095)}
  // woven labels: a fine satin ground, ends turned under and stitched through
  const wv=px((x,y)=>{const a=x/n*64*6.283,b=y/n*64*6.283;return[128+34*Math.sin(a+b*.5),128+46*Math.sin(b+Math.floor(x/n*64)*2.51),225]});
  const lab=(t,w,h,x0,y0,cv,f)=>{const nn=wv.clone();nn.repeat.set(w,h);nn.needsUpdate=true;return K.mesh(K.sheet(120,50,(u,v)=>{const x=x0+(u-.5)*w,y=y0+cv*x*x*(.55+.45*v)-(1-v)*h,e=Math.min(u,1-u)*w,r=Math.min(1,e/.03),b=Math.min(1,v*h/.025);return[x,y,z(x,y)+f(u,v)*(.35+.65*Math.sqrt(1-(1-r)**2))*(.5+.5*Math.sqrt(1-(1-b)**2))]}),new T.MeshPhysicalMaterial({map:t,normalMap:nn,normalScale:new T.Vector2(.5,.5),roughness:.55,side:T.DoubleSide}))};
  const F=(u,v)=>{const p=Math.exp(-(((Math.min(u,1-u)*2.7-.075)/.05)**2));return .04+(.035*Math.sin(u*Math.PI)**.6+.045*(1-v)*Math.sin(u*Math.PI)**.5+.006*Math.sin(u*14+v*3))-.012*p};
  s.add(lab(await tex('label-main',2700),2.7,1.0125,0,1.04,.075,F));s.add(lab(await tex('label-M',1000),.7,.56,0,.13,0,(u,v)=>.03+.075*(1-v)**1.3+.006*Math.sin(u*5)));
  for(const sx of[-1,1])for(let y=.93;y>.1;y-=.092){const x=sx*1.275,u=.5+x/2.7,g=Y=>{const v=1-(1.04+.075*x*x*.8-Y)/1.0125;return z(x,Y)+F(u,Math.max(0,Math.min(1,v)))+.006};st(x,y+.06,g(y+.06),x,y,g(y),.0085)}
  return{env:K.env([[-62,40,24,18,10],[78,34,34,28,1.3],[0,82,60,12,1]],.44,.25),cam:[0,-3.2,12.5],at:[0,.25,0],fov:27,size:[3000,2000],exp:1.42}},
 async band(s){s.add(put(back(WHITE),0,0,-.02));s.add(put(await boxer(),2.6,3.4,.02,0,0,.13));s.add(put(await brief(),-.6,-.9,.62,0,.02,-.05));
  return{env:cotton(),cam:[0,-9,21],at:[.2,-1.2,.4],fov:25,size:[2400,1350],exp:1}},
 async boxer(s){s.add(put(back(WHITE),0,0,-.02));s.add(put(await boxer(),0,4.6,0,0,0,.03));return{env:cotton(),cam:[0,-3,46],at:[0,-.1,0],fov:21,size:[1440,1800],exp:1.1}},   // the pair on its own, to check the model
 async briefs(s){s.add(put(back('#c8140d'),0,0,-.02));s.add(put(await brief(),0,4.45,0,0,0,-.045));return{env:cotton(),cam:[0,-7,45],at:[0,-.05,.3],fov:14.6,size:[2000,1500],exp:1.16}},
 // the two halves of the underwear row, each pair on its own on white
 async underbrief(s){s.add(put(back(WHITE),0,0,-.02));s.add(put(await brief('#fbfaf8',{worn:1}),0,4.45,0,0,0,.05));return{env:cotton(),cam:[0,-7,45],at:[0,-.05,.3],fov:14.6,size:[2000,1500],exp:1}},
 async underboxer(s){s.add(put(back(WHITE),0,0,-.02));s.add(put(await boxer('#313133',{worn:1,thread:'#48484b'}),0,4.6,0,0,0,-.04));return{env:cotton(),cam:[0,-7,45],at:[0,-.05,.3],fov:14.9,size:[2000,1500],exp:1.12}},
 async rclassic(s){const m=async n=>await tex(n,4096);return trio(s,K.poly(await tex('r-classic-bag',2400)),K.carton(await m('r-classic-carton')),K.box(await m('r-classic-box'),8.25,2.69,9.75))},
 async rstripe(s){const m=async n=>await tex(n,4096);return trio(s,K.poly(await tex('r-stripe-bag',2400)),K.carton(await m('r-stripe-carton')),K.box(await m('r-stripe-box'),8.25,2.69,9.75))},
 async rfoil(s){const m=async n=>await tex(n,4096),f={metalness:1,roughness:.2,color:'#e9ebee'};const r=await trio(s,K.poly(await tex('r-foil-bag',2400),f),K.carton(await m('r-foil-carton'),null,{mat:f}),K.box(await m('r-foil-box'),8.25,2.69,9.75,{mat:f}));r.env=K.env([[-70,40,26,40,9],[40,35,12,45,5],[110,20,20,30,3],[0,10,18,12,2.2],[180,40,40,30,2]],.22,.3);r.bounces=8;return r},
 async rclear(s){s.add(K.cyc(SKY));const t=await tex('r-clear-pouch',3000);const cs=[['#111111',-8.8],['#f4f3f0',0],['#a9a9a7',8.8]];for(const[c,x]of cs){const q=K.clearPouch(t),g=new T.Group();for(const b of[q.b.front,q.b.back]){g.add(K.mesh(q.cut(b,false),b===q.b.front?q.pm:K.poly(null)));if(b===q.b.front)g.add(K.mesh(q.cut(b,true),q.clear));else g.add(K.mesh(q.cut(b,true),q.clear))}
   for(const sg of[1,-1]){const f=K.folded(c,6.7,3,.3);f.position.set(0,1.62,.0);f.scale.z=sg;g.add(f)}s.add(leaning(g,x,0,0,0,-.2,0))}
   return{env:soft(),cam:[0,8,46],at:[0,4.3,-.4],fov:23.5,size:[2100,1400],exp:.86,bounces:12}},
};
