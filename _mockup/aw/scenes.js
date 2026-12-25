import * as T from 'three';
import * as K from './kit.js';
import {sewn} from './cloth.js';
const {tex,put,V}=K, SKY='#8db0dc', WHITE='#f4f4f4';
const cartonOf=async g=>K.carton(await tex('carton-'+g,4096),await tex('roof-flash',1024));
const boxOf=async g=>K.box(await tex('box-'+g,4096),8.25,2.69,9.75);
const brickOf=async g=>K.brick(await tex('brick-'+g,4096),5.45,2.7,6.5);
const pouchOf=async(sim)=>K.pouch(await tex('pouch-front',3000),null,{sim});
const leaning=(p,x,z,ry,y=0,lean=-.22,st=1)=>{const g=new T.Group();p.rotation.x=lean;p.position.set(0,.02,0);g.add(p);if(st){const s=K.stand();s.position.set(0,0,.66);s.rotation.x=lean;g.add(s)}return put(g,x,y,z,ry)};
const soft=(k=1)=>K.env([[-62,50,34,24,7.5*k],[64,34,16,30,2.6*k],[-10,82,60,14,1.6*k]],.36*k,.3*k);
const sun=(az=-56,el=42,fill=1)=>K.env([[az,el,13,13,44],[72,26,30,34,1.2*fill],[-8,84,50,12,1.1]],.4*fill,.28*fill);   // one window to the left, a white card to the right
const flat=(k=1)=>K.env([[-70,38,34,22,8*k],[90,30,22,20,1.2*k]],.42*k,.2);   // raking light for things lying down
const cotton=()=>K.env([[-64,30,22,18,13],[76,36,34,26,1.5],[0,80,60,12,1.2]],.5,.3);   // one window, low from the left, so knit and folds both read
const down={cam:[0,-.01,30],up:[0,1,0]};
const back=(c)=>K.mesh(new T.PlaneGeometry(200,200),new T.MeshStandardMaterial({color:c,roughness:.85}));
const trio=async(s,bagM,cm,bm,o={})=>{s.add(K.cyc(o.bg||SKY));const b=K.chip(bagM);s.add(put(b,-6.4,0,.4,.2,-.03));s.add(put(cm,.4,0,1.2,-.32));s.add(put(bm,7.2,0,-.2,-.24));return{env:soft(),cam:[0,9.5,46],at:[.4,5.5,0],fov:22.5,size:[2100,1400],exp:.86}};
export const scenes={
 async hero(s){s.add(K.room('#eceae6',null,-13,await tex('wall',4096)));const f=.1;s.add(put(K.tray(26,14),0,0,0,.012));
  s.add(put(await boxOf('short sleeve crewnecks'),-5.3,f,-2.9,.16));s.add(put(await cartonOf('briefs'),8.7,f,-1.1,-.5));
  s.add(put(await brickOf('v-neck bralettes'),-7.7,f,2.3,.3));s.add(leaning(await pouchOf(),2.5,1.5,-.05,f));
  return{env:sun(),cam:[-1.2,12.4,46],at:[.3,4.9,0],fov:22.4,size:[2400,1350],exp:.64,lens:.22,focus:[0,4,3]}},
 async carton(s){s.add(K.cyc(WHITE));s.add(put(await cartonOf('briefs'),0,0,0,-.5));return{env:sun(-66,46),cam:[0,10,30],at:[0,5,0],fov:25,size:[1440,1800],exp:.5}},
 async cartons(s){s.add(K.cyc(WHITE));for(const[g,x,z,r]of[['thongs',-4.7,-.6,.3],['briefs',0,.6,0],['boxer briefs',4.7,-.6,-.3]])s.add(put(await cartonOf(g),x,0,z,r));return{env:soft(),cam:[0,9,34],at:[0,4.9,0],fov:24,size:[2100,1400],exp:.86}},
 async box(s){s.add(K.cyc(WHITE));s.add(put(await boxOf('short sleeve crewnecks'),0,0,0,-.45));return{env:sun(-66,46),cam:[0,10,34],at:[0,4.6,0],fov:25,size:[1440,1800],exp:.5}},
 async brick(s){s.add(K.cyc(WHITE));s.add(put(await brickOf('triangle bralettes'),0,0,0,-.55));return{env:sun(-66,46),cam:[0,8.4,24],at:[0,3.05,0],fov:23,size:[1440,1800],exp:.5}},
 async pouch(s){s.add(K.cyc(WHITE));s.add(leaning(await pouchOf(),0,0,-.22));return{env:sun(-74,34),cam:[0,8,33],at:[0,4.5,-.6],fov:24,size:[1440,1800],exp:.5}},
 async label(s){s.add(put(back(WHITE),0,0,-.9));const nm=K.rib(512,16),W=9,m=K.cloth('#f3f2ef',{normalMap:nm});const top=x=>1.5+.075*x*x;const z=(x,y)=>.14*Math.sin(x*.7+y*.5)*Math.sin(y*.6)+.05*Math.sin(x*1.6-y);
  s.add(K.mesh(K.sheet(240,180,(u,v)=>{const x=(u-.5)*2*W,y=top(x)-v*13;return[x,y,z(x,y)-.12*Math.exp(-v*60),x/1.5,y/1.5]}),m));
  const bn=K.rib(512,16);s.add(K.mesh(K.sheet(240,12,(u,v)=>{const x=(u-.5)*2*W,y=top(x)+.06-v*.62;return[x,y,z(x,y)+.09*Math.sqrt(Math.max(0,1-(2*v-1)**4)),x/1.1,v*.4]}),K.cloth('#f3f2ef',{normalMap:bn})));
  const lab=(t,w,h,x0,y0,l)=>K.mesh(K.sheet(60,24,(u,v)=>{const x=x0+(u-.5)*w,y=y0+(v-1)*h;return[x,y,z(x,y)+.05+l*Math.sin((1-v)*1.5)+.012*Math.sin(u*9)]}),new T.MeshPhysicalMaterial({map:t,roughness:.6,side:T.DoubleSide}));
  s.add(lab(await tex('label-main',2400),2.7,1.0125,0,1.14,.05));const c=lab(await tex('label-M',900),.7,.56,0,.16,.06);s.add(c);
  const st=[];for(const sx of[-1,1])for(let i=0;i<9;i++){const x=sx*1.28,y=1.06-i*.105;st.push(K.cord([[x,y,z(x,y)+.055],[x,y-.03,z(x,y)+.085],[x,y-.06,z(x,y)+.055]],.009,'#ffffff'))}st.forEach(q=>s.add(q));
  return{env:flat(),cam:[0,-3.2,12.5],at:[0,.25,0],fov:27,size:[2100,1400],exp:1.3}},
 async band(s){s.add(put(back(WHITE),0,0,-.02));s.add(put(await sewn('trunk','#242428',{seed:12,thread:'#17171a'}),2.6,3.4,.02,0,0,.13));s.add(put(await sewn('brief','#f8f7f4',{seed:4}),-.6,-.9,.62,0,.02,-.05));
  return{env:cotton(),cam:[0,-9,21],at:[.2,-1.2,.4],fov:25,size:[2400,1350],exp:1}},
 async briefs(s){s.add(put(back('#d2130b'),0,0,-.02));s.add(put(await sewn('brief','#f8f7f4',{seed:4}),0,4.5,.02,0,0,-.035));return{env:cotton(),cam:[0,-3,46],at:[0,-.1,0],fov:21,size:[1440,1800],exp:1}},
 async rclassic(s){const m=async n=>await tex(n,4096);return trio(s,K.poly(await tex('r-classic-bag',2400)),K.carton(await m('r-classic-carton')),K.box(await m('r-classic-box'),8.25,2.69,9.75))},
 async rstripe(s){const m=async n=>await tex(n,4096);return trio(s,K.poly(await tex('r-stripe-bag',2400)),K.carton(await m('r-stripe-carton')),K.box(await m('r-stripe-box'),8.25,2.69,9.75))},
 async rfoil(s){const m=async n=>await tex(n,4096),f={metalness:1,roughness:.2,color:'#e9ebee'};const r=await trio(s,K.poly(await tex('r-foil-bag',2400),f),K.carton(await m('r-foil-carton'),null,{mat:f}),K.box(await m('r-foil-box'),8.25,2.69,9.75,{mat:f}));r.env=K.env([[-70,40,26,40,9],[40,35,12,45,5],[110,20,20,30,3],[0,10,18,12,2.2],[180,40,40,30,2]],.22,.3);r.bounces=8;return r},
 async rclear(s){s.add(K.cyc(SKY));const t=await tex('r-clear-pouch',3000);const cs=[['#111111',-8.8],['#f4f3f0',0],['#a9a9a7',8.8]];for(const[c,x]of cs){const q=K.clearPouch(t),g=new T.Group();for(const b of[q.b.front,q.b.back]){g.add(K.mesh(q.cut(b,false),b===q.b.front?q.pm:K.poly(null)));if(b===q.b.front)g.add(K.mesh(q.cut(b,true),q.clear));else g.add(K.mesh(q.cut(b,true),q.clear))}
   for(const sg of[1,-1]){const f=K.folded(c,6.7,3,.3);f.position.set(0,1.62,.0);f.scale.z=sg;g.add(f)}s.add(leaning(g,x,0,0,0,-.2,0))}
   return{env:soft(),cam:[0,8,46],at:[0,4.3,-.4],fov:23.5,size:[2100,1400],exp:.86,bounces:12}},
};
