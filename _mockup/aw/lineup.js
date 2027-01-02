// Everything the bodywear ships in, on one surface at one scale, seen square on through a very long lens. One unit is one inch.
import * as T from 'three';
import * as K from './kit.js';
import {shopper,crate} from './expand.js';
const {tex,put}=K, RED='#d3140d', BLUE='#0a4fb0';
export const lineup={async xscale(s){
  s.add(K.cyc('#f4f4f4',-20));
  const roof=await tex('roof-flash',2048),made={},carton=async n=>(made[n]??=K.carton(await tex('carton-'+n,8192),roof)).clone();
  const all=[
    ['bag',await shopper('x-bag',BLUE,11,4.8,13,1),-27.6,0,-2,-.24],['bag-s',await shopper('x-bag-s',RED,7,3.4,8.2,5),-19.4,0,3.4,-.3],
    ['carton',await carton('thongs'),-11.8,0,1.5,-.34]];
  // the red tray and the four packs
  const t=new T.Group(),f=.1;t.add(K.tray(25,13.5));
  t.add(put(K.box(await tex('box-short-sleeve-crewnecks',8192),8.25,2.69,9.75),-4.7,f,-2.9,.12));
  t.add(put(K.brick(await tex('brick-v-neck-bralettes',8192),5.45,2.7,6.5),-7.3,f,2.1,.2));
  t.add(put(await carton('briefs'),8.5,f,-1.3,-.4));
  const p=K.pouch(await tex('pouch-front',4096),null,{sim:{crease:2.5,cap:.6},mat:{roughness:.17}}),g=new T.Group();p.rotation.x=-.22;p.position.y=.02;g.add(p);const st=K.stand();st.position.z=.66;st.rotation.x=-.22;g.add(st);t.add(put(g,2.5,f,1.5,-.05));
  all.push(['tray',t,5.4,0,0,0]);
  const c=new T.Group(),N=['briefs','thongs','boxer-briefs','briefs','boxer-briefs','briefs','thongs','briefs'];c.add(await crate(16.6,8.5,4.9));let i=0;
  c.traverse(o=>{if(o.isMesh)o.material.clearcoat=0});   // the coat turns black this far from the lens
  for(const z of[2.02,-2.02])for(let x=0;x<4;x++){c.add(put(await carton(N[i]),-6.06+x*4.04,.27,z,[.03,-.02,.015,-.03,.02,-.02,.03,0][i]));i++}
  all.push(['crate',c,28.5,0,0,.13]);
  for(const[n,o,...q]of all){o.name=n;s.add(put(o,...q))}
  const D=300,e=.15,Y=7.9,cx=2.0;
  return{env:K.env([[-58,44,26,24,13],[66,34,30,34,2.6],[-6,84,64,14,1.5]],.56,.42),cam:[cx,Y+D*Math.sin(e),D*Math.cos(e)],at:[cx,Y,0],fov:2*Math.atan(75/3.7/2/D)*180/Math.PI,size:[4144,1120],exp:.6,bounces:8}},
 // the same things closer together: one box on top of the others, two kinds of roof taking turns
 async xmilk(s){
  s.add(K.cyc('#f4f4f4',-20));
  const roofs=[await tex('roof-flash',2048),await tex('roof-slogan',2048)],carton=async(n,r=0)=>K.carton(await tex('carton-'+n,4096),roofs[r]);
  s.add(put(await shopper('x-bag-s',RED,7,3.4,8.2,5),-29.6,0,3.2,.26));s.add(put(await shopper('x-bag',BLUE,11,4.8,13,1),-21.6,0,-2.4,-.2));
  s.add(put(await carton('thongs',1),-12.9,0,-1.2,-.42));s.add(put(await carton('boxer-briefs'),-8.5,0,1.8,.2));
  const t=new T.Group(),f=.1;t.add(K.tray(25,13.5));
  t.add(put(K.box(await tex('box-short-sleeve-crewnecks',4096),8.25,2.69,9.75),-5.6,f,-2.9,.14));
  t.add(put(K.brick(await tex('brick-v-neck-bralettes',4096),5.45,2.7,6.5),-6.9,f,2.2,.24));
  t.add(put(K.brick(await tex('brick-triangle-bralettes',4096),5.45,2.7,6.5),-5.1,f+9.8,-2.9,-.1));
  const p=K.pouch(await tex('pouch-front',4096),null,{sim:{crease:2.5,cap:.6},mat:{roughness:.17}}),g=new T.Group();p.rotation.x=-.22;p.position.y=.02;g.add(p);const st=K.stand();st.position.z=.66;st.rotation.x=-.22;g.add(st);t.add(put(g,1.4,f,1.7,-.05));
  t.add(put(await carton('briefs',1),8.9,f,.6,-.46));s.add(put(t,7,0,0,0));
  const c=new T.Group(),N=['briefs','thongs','boxer-briefs','briefs','boxer-briefs','briefs','thongs','briefs'];c.add(await crate(16.6,8.5,4.9));c.traverse(o=>{if(o.isMesh)o.material.clearcoat=0});let i=0;
  for(const z of[2.02,-2.02])for(let x=0;x<4;x++){c.add(put(await carton(N[i],(x+(z<0))%2),-6.06+x*4.04,.27,z,[.03,-.02,.015,-.03,.02,-.02,.03,0][i]));i++}
  s.add(put(c,29.4,0,0,.16));return view()},
 // the second packaging on the same models: red and blue print, blue tray, red crate
 async xscale2(s){
  s.add(K.cyc('#f4f4f4',-20));const x=(n,w=4096)=>tex('v2-'+n,w),o={fin:await x('fin',1024),gable:RED},roof=await x('roof',2048),carton=async()=>K.carton(await x('carton'),roof,o);
  s.add(put(await shopper('v2-bag',RED,11,4.8,13,1,true),-27.6,0,-2,-.24));s.add(put(await shopper('v2-bag-s',RED,7,3.4,8.2,5,true),-19.4,0,3.4,-.3));
  s.add(put(await carton(),-11.8,0,1.5,-.34));
  const t=new T.Group(),f=.1;t.add(K.tray(25,13.5,1.15,{map:null,color:BLUE,roughness:.3,roughnessMap:null}));
  t.add(put(K.box(await x('crew'),8.25,2.69,9.75,{top:await x('crew-top',2048)}),-6.2,f,-3,.12));
  t.add(put(K.brick(await x('vneck'),5.45,2.7,6.5,{top:await x('vneck-top',2048)}),-7.9,f,2.3,.2));
  const p=K.pouch(await x('pouch'),null,{sim:{crease:2.5,cap:.6},mat:{roughness:.17}}),g=new T.Group();p.rotation.x=-.22;p.position.y=.02;g.add(p);const st=K.stand();st.position.z=.66;st.rotation.x=-.22;g.add(st);t.add(put(g,2,f,1.3,-.05));
  t.add(put(K.brick(await x('tri'),5.45,2.7,6.5,{top:await x('tri-top',2048)}),9.1,f,2.7,-.2));
  s.add(put(t,5.4,0,0,0));
  const c=new T.Group();c.add(await crate(16.6,8.5,4.9,RED,'v2-crate'));c.traverse(o=>{if(o.isMesh)o.material.clearcoat=0});let i=0;
  for(const z of[2.02,-2.02])for(let q=0;q<4;q++)c.add(put(await carton(),-6.06+q*4.04,.27,z,[.03,-.02,.015,-.03,.02,-.02,.03,0][i++]));
  s.add(put(c,28.5,0,0,.13));return view()}};
function view(){const D=300,e=.15,Y=7.9,cx=2;return{env:K.env([[-58,44,26,24,13],[66,34,30,34,2.6],[-6,84,64,14,1.5]],.56,.42),cam:[cx,Y+D*Math.sin(e),D*Math.cos(e)],at:[cx,Y,0],fov:2*Math.atan(75/3.7/2/D)*180/Math.PI,size:[4144,1120],exp:.6,bounces:8}}
