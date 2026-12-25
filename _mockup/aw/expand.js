// Identity expansion: the bodywear packs in one color at a time, artwork pressed into the board. One unit is one inch.
import * as T from 'three';
import * as K from './kit.js';
const {tex,put,V,mesh}=K, RED='#d3140d', BLUE='#0a4fb0', WHITE='#f5f4f1';
const hex=c=>{const n=parseInt(c.slice(1),16);return[n>>16,n>>8&255,n&255]};
// one relief drawing (white art on black) to a pressed board: art a touch deeper in color and smoother, its edge a small step down
const memo={};
async function press(name,color,o={}){const key=name+color+(o.ink||'')+(o.up||'')+(o.print||'');if(memo[key])return memo[key];
  const src=(await tex(name,o.w||4096)).image,w=src.width,h=src.height,d=src.getContext('2d').getImageData(0,0,w,h).data;let a=new Float32Array(w*h);for(let i=0;i<w*h;i++)a[i]=d[i*4]/255;
  const sharp=a.slice();for(let r=0;r<(o.soft??3);r++){const b=a.slice();for(let y=1;y<h-1;y++)for(let x=1;x<w-1;x++){const k=y*w+x;a[k]=(b[k]*2+b[k-1]+b[k+1]+b[k-w]+b[k+w])/6}}
  let s=7;const J=Float32Array.from({length:w*h},()=>(s=(s*16807)%2147483647)/2147483647-.5);
  const A=(x,y)=>a[Math.min(h-1,Math.max(0,y))*w+(x+w)%w],C=hex(color),I=o.ink?hex(o.ink):C.map(v=>v*(o.dark??.8)),up=(o.up??-1)*260;
  const paint=(f,srgb)=>K.canvasTex(w,h,c=>{const q=c.createImageData(w,h);for(let y=0;y<h;y++)for(let x=0;x<w;x++){const k=y*w+x,v=f(x,y,k);q.data[k*4]=v[0];q.data[k*4+1]=v[1];q.data[k*4+2]=v[2];q.data[k*4+3]=255}c.putImageData(q,0,0)},srgb);
  const pr=o.print&&(await tex(o.print,o.w||4096)).image.getContext('2d').getImageData(0,0,w,h).data;   // a printed line on top of the pressed art
  const map=paint((x,y,k)=>{const c=C.map((v,i)=>v+(I[i]-v)*sharp[k]);if(!pr)return c;const m=Math.min(1,(255-Math.min(pr[k*4],pr[k*4+1],pr[k*4+2]))/200);return c.map((v,i)=>v+(pr[k*4+i]-v)*m)},1),normalMap=paint((x,y,k)=>[128+(A(x-1,y)-A(x+1,y))*up+J[k]*9,128+(A(x,y+1)-A(x,y-1))*up+J[(k+977)%(w*h)]*9,235]);
  const roughnessMap=paint((x,y,k)=>{const v=255*(1-.42*sharp[k]);return[v,v,v]});
  map.anisotropy=16;const m={map,normalMap,roughnessMap,color:'#ffffff'};if(o.glow){m.emissiveMap=paint((x,y,k)=>{const v=255*sharp[k];return[v,v,v]},1);m.emissive=new T.Color(o.glow,o.glow,o.glow)}return memo[key]=m}
// the kit's packs take one material setting for every board, so the plain boards get the color and the wrap gets the pressed art
const board=(c,o={})=>({color:c,roughness:.52,...o});
function dress(g,m,c){let first=true;g.traverse(x=>{if(!x.isMesh)return;if(first){first=false;x.material=K.card(null,{normalScale:new T.Vector2(.8,.8),roughness:.62,...m});return}x.material=K.card(null,board(c))});return g}
const packs={
  carton:async c=>dress(K.carton(null,null),await press('x-carton-briefs',c),c),
  box:async c=>dress(K.box(null,8.25,2.69,9.75),await press('x-box-short-sleeve-crewnecks',c),c),
  brick:async(c,n='x-brick-v-neck-bralettes',o)=>dress(K.brick(null,5.45,2.7,6.5),await press(n,c,o),c)};
const stage=(floor,wall,z=-13)=>K.room(floor,wall,z);
const sun=(az=-56,el=42,f=1)=>K.env([[az,el,13,13,44],[72,26,30,34,1.2*f],[-8,84,50,12,1.1]],.4*f,.28*f);
const soft=(k=1)=>K.env([[-62,46,30,22,11*k],[70,34,16,30,2.2*k],[-10,82,60,14,1.4*k]],.32*k,.26*k);
// one wall of the crate, moulded: a hand hole, a solid plate for the logo, open squares around it
function crateWall(w,h,t,plate){const s=new T.Shape(),r=.14;const rr=(p,x,y,a,b,q)=>{p.moveTo(x+q,y);p.lineTo(x+a-q,y);p.absarc(x+a-q,y+q,q,-Math.PI/2,0);p.lineTo(x+a,y+b-q);p.absarc(x+a-q,y+b-q,q,0,Math.PI/2);p.lineTo(x+q,y+b);p.absarc(x+q,y+b-q,q,Math.PI/2,Math.PI);p.lineTo(x,y+q);p.absarc(x+q,y+q,q,Math.PI,Math.PI*1.5);return p};
  rr(s,-w/2,0,w,h,r);const cell=1.06,gap=.26,n=Math.floor((w-1.1)/(cell+gap)),x0=-(n*(cell+gap)-gap)/2,rows=3,y0=.62;
  for(let j=0;j<rows;j++)for(let i=0;i<n;i++){const x=x0+i*(cell+gap),y=y0+j*(cell+gap);if(plate&&Math.abs(x+cell/2)<plate/2+.5)continue;s.holes.push(rr(new T.Path(),x,y,cell,cell,.16))}
  const g=new T.ExtrudeGeometry(s,{depth:t,bevelEnabled:true,bevelSize:.035,bevelThickness:.035,bevelSegments:3,curveSegments:8});g.translate(0,0,-t/2);return g}
async function crate(w,d,h){const g=new T.Group(),t=.2,m=new T.MeshPhysicalMaterial({color:BLUE,roughness:.36,clearcoat:.15,clearcoatRoughness:.3});
  for(const s of[1,-1]){g.add(put(mesh(crateWall(w,h,t,8.6),m),0,0,s*d/2,s>0?0:Math.PI));g.add(put(mesh(crateWall(d,h,t,0),m),s*w/2,0,0,s*Math.PI/2))}
  const rim=(L,x,z,ry)=>{const b=mesh(new T.CapsuleGeometry(.17,L,6,16).rotateZ(Math.PI/2),m);g.add(put(b,x,h-.02,z,ry))};
  for(const s of[1,-1]){rim(w,0,s*(d/2+.03),0);rim(d,s*(w/2+.03),0,Math.PI/2);for(const q of[1,-1]){const c=mesh(new T.CapsuleGeometry(.24,h-.5,6,20),m);g.add(put(c,s*w/2,h/2,q*d/2))}}
  const b=mesh(new T.BoxGeometry(w,.2,d),m);b.position.y=.16;g.add(b);
  const lt=await tex('x-crate',3000),pl=new T.PlaneGeometry(8.2,2.3),lm=new T.MeshPhysicalMaterial({map:lt,roughness:.36,clearcoat:.15,clearcoatRoughness:.3});g.add(put(mesh(pl,lm),0,2.42,d/2+t/2+.0365));return g}
// paper shopper: creased sides that fold in a little, an open mouth with a turned hem, two cords
async function shopper(name,c,w,d,h){const g=new T.Group(),m=await press(name,c,{w:4096,soft:4}),pm=K.card(null,{normalScale:new T.Vector2(.8,.8),roughness:.6,...m}),im=K.card(null,board(c,{roughness:.7}));
  const per=2*(w+d),wv=(x,y,s)=>.05*Math.sin(x*.55+y*.31+s)+.03*Math.sin(x*1.1-y*.5+s*2);
  const P=(s,y)=>{const v=y/h,ins=.62*Math.pow(v,1.5)*(d/4.8),q=((s%per)+per)%per;   // s runs front, right, back, left
    const side=(t,sg)=>{const k=1-Math.abs(t-.5)*2;return[sg*(w/2-ins*k),d/2-t*d]};
    if(q<w){const x=q-w/2,e=Math.sin(q/w*Math.PI);return[x,y,d/2+e*wv(x,y,1)*v]}if(q<w+d){const[X,Z]=side((q-w)/d,1);return[X,y,Z]}
    if(q<2*w+d){const x=w/2-(q-w-d),e=Math.sin((q-w-d)/w*Math.PI);return[x,y,-d/2+e*wv(x,y,4)*v]}const[X,Z]=side(1-(q-2*w-d)/d,-1);return[X,y,Z]};
  const face=(a,b,nu,mat,inn=0,y0=0)=>mesh(K.sheet(nu,60,(u,v)=>{const s=a+(b-a)*u,p=P(s,y0+(h-y0)*v);const k=inn?1-inn/(w/2):1;return[p[0]*k,p[1],p[2]*(inn?1-inn/(d/2):1),s/per,(y0+(h-y0)*v)/h]}),mat);
  for(const[a,b,n]of[[0,w,80],[w,w+d/2,12],[w+d/2,w+d,12],[w+d,2*w+d,80],[2*w+d,2*w+1.5*d,12],[2*w+1.5*d,per,12]]){g.add(face(a,b,n,pm));g.add(face(a,b,n,im,.03,h*.2))}
  const fl=mesh(new T.PlaneGeometry(w-.05,d-.05),im);fl.rotation.x=-Math.PI/2;fl.position.y=.03;g.add(fl);
  const cm=new T.MeshStandardMaterial({color:c,roughness:.85}),x=w*.2,H=h+w*.36;
  for(const s of[1,-1]){const z=s*(d/2+.02),pts=[V(-x,h-1.15,z+s*.02),V(-x,h-.4,z+s*.13),V(-x*.98,h+w*.12,z*.93),V(-x*.72,H-.35,z*.8),V(0,H,z*.76),V(x*.72,H-.35,z*.8),V(x*.98,h+w*.12,z*.93),V(x,h-.4,z+s*.13),V(x,h-1.15,z+s*.02)];
    g.add(mesh(new T.TubeGeometry(new T.CatmullRomCurve3(pts,false,'centripetal'),220,.085,12),cm));for(const q of[-1,1]){const e=mesh(new T.TorusGeometry(.13,.035,10,28),cm);e.position.set(q*x,h-1.15,z+s*.03);g.add(e)}}
  return g}
export const scenes={
 // the tray from the opening picture, all of it in one red
 async xred(s){s.add(stage(RED,RED));const f=.1,tm={map:null,color:RED,roughness:.3,roughnessMap:null};s.add(put(K.tray(26,14,1.15,tm),0,0,0,.012));
  s.add(put(await packs.box(RED),-5.3,f,-2.9,.16));s.add(put(await packs.carton(RED),8.7,f,-1.1,-.5));s.add(put(await packs.brick(RED),-7.7,f,2.3,.3));
  const m=await press('x-pouch-front',RED,{soft:4}),p=K.pouch(null,null,{sim:{crease:2.5,cap:.6},m:K.poly(null,{...m,roughness:.42,normalScale:new T.Vector2(.5,.5)}),mb:K.poly(null,{color:RED}),zm:K.poly(null,{color:RED})}),g=new T.Group();
  p.rotation.x=-.22;p.position.y=.02;g.add(p);const st=K.stand();st.position.z=.66;st.rotation.x=-.22;g.add(st);s.add(put(g,2.5,f,1.5,-.05));
  return{env:sun(-62,34,.6),cam:[-1.2,12.4,46],at:[.3,4.9,0],fov:22.4,size:[2400,1350],exp:.8,bounces:8}},
 // one wordmark, five packs
 async xshelf(s){s.add(stage(RED,RED,-9));const w=5.45;for(let i=0;i<5;i++)s.add(put(await packs.brick(RED,'x-shelf-'+i,{ink:'#fbfaf8',glow:.34}),(i-2)*(w+.14),0,[.0,.05,-.03,.04,0][i],[.006,-.008,.004,.007,-.006][i]));
  return{env:sun(-62,38,.6),cam:[0,6.4,52],at:[0,3.5,0],fov:18.4,size:[2400,1350],exp:.8,bounces:8}},
 async xcrate(s){s.add(stage(BLUE,BLUE,-15));const g=new T.Group(),w=16.6,d=8.5,h=4.9;g.add(await crate(w,d,h));const N=['briefs','thongs','boxer briefs','briefs','boxer briefs','briefs','thongs','briefs'];
  const roof=await tex('roof-flash',1024);let i=0;for(const z of[2.02,-2.02])for(let x=0;x<4;x++){const c=K.carton(await tex('carton-'+N[i],4096),roof);g.add(put(c,-6.06+x*4.04,.27,z,[.03,-.02,.015,-.03,.02,-.02,.03,0][i]));i++}
  s.add(put(g,-2.2,0,0,.2));s.add(put(K.carton(await tex('carton-thongs',4096),roof),12.2,0,2.6,-.42));
  return{env:sun(-56,40),cam:[0,13,50],at:[1.2,4.7,0],fov:22,size:[2400,1350],exp:.72,bounces:7}},
 async xbag(s){s.add(stage(BLUE,BLUE,-14));s.add(put(await shopper('x-bag',BLUE,11,4.8,13),-2.3,0,-1.2,-.26));s.add(put(await shopper('x-bag-s',BLUE,7,3.4,8.2),5.7,0,5.0,-.42));
  return{env:sun(-60,38),cam:[0,11,58],at:[.75,7.9,0],fov:25,size:[1440,1800],exp:.86,bounces:8}},
 // folded boxes lying down, one on another, each a little off the one below
 async xwhite(s){s.add(K.cyc(WHITE,-14));const o=n=>press('x-tower-'+n,WHITE,{dark:.95,print:'x-tower-lines',soft:4}),A=await o('a'),B=await o('b');let y=0;
  for(const[i,[x,r]]of[[0,.12],[.3,-.1],[-.35,.2],[.2,-.04],[-.15,.3],[.25,-.16]].entries()){s.add(put(dress(K.box(null,6.5,5.45,2.7),i%2?B:A,WHITE),x,y,i*.03,r));y+=2.755}
  return{env:sun(-60,38,.8),cam:[0,13,60],at:[.1,8.3,0],fov:21.5,size:[1440,1800],exp:.62,bounces:7}},
};
