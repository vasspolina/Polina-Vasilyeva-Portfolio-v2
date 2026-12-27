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
  return{env:K.env([[-58,44,26,24,13],[66,34,30,34,2.6],[-6,84,64,14,1.5]],.56,.42),cam:[cx,Y+D*Math.sin(e),D*Math.cos(e)],at:[cx,Y,0],fov:2*Math.atan(75/3.7/2/D)*180/Math.PI,size:[4144,1120],exp:.6,bounces:8}}};
