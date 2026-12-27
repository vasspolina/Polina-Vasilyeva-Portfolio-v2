// The bodywear display units, modelled from the store photographs and the first 3D views: the tiered platform, one tray, the refrigerated case. One unit is one inch.
import * as T from 'three';
import * as K from './kit.js';
const {tex,put,V,mesh}=K, WHITE='#f4f4f3', PI=Math.PI;
export const lacquer=(o={})=>new T.MeshPhysicalMaterial({color:'#f1f1ef',roughness:.32,clearcoat:.6,clearcoatRoughness:.12,side:T.DoubleSide,...o});
export const paint=(o={})=>new T.MeshPhysicalMaterial({color:'#efefee',roughness:.38,clearcoat:.25,clearcoatRoughness:.25,side:T.DoubleSide,...o});
// ---------- shapes ----------
export function rbox(w,h,d,r=.1,seg=3){const s=seg*2+1;r=Math.min(r,w/2-1e-3,h/2-1e-3,d/2-1e-3);const g=new T.BoxGeometry(1,1,1,s,s,s).toNonIndexed(),p=g.attributes.position,n=g.attributes.normal,B=[w/2-r,h/2-r,d/2-r],e=.5/s,q=new T.Vector3();
  for(let i=0;i<p.count;i++){q.fromBufferAttribute(p,i);const S=[Math.sign(q.x),Math.sign(q.y),Math.sign(q.z)];q.x-=S[0]*e;q.y-=S[1]*e;q.z-=S[2]*e;q.normalize();p.setXYZ(i,B[0]*S[0]+q.x*r,B[1]*S[1]+q.y*r,B[2]*S[2]+q.z*r);n.setXYZ(i,q.x,q.y,q.z)}return g}
// a closed outline with its outward normals: a stadium of straight length 2a and radius R (R2: the back radius side stays straight when cut)
export function stadium(a,R,n=120){const P=[];for(let i=0;i<=n;i++){const t=PI/2-i/n*PI;P.push([a+R*Math.cos(t),R*Math.sin(t),Math.cos(t),Math.sin(t)])}for(let i=0;i<=n;i++){const t=-PI/2-i/n*PI;P.push([-a+R*Math.cos(t),R*Math.sin(t),Math.cos(t),Math.sin(t)])}P.push(P[0]);return P}
// a solid with softly rounded top and bottom edges, its normals exact so gloss runs smoothly round the curve
export function slab(P,y0,y1,r=.35){const rows=[],k=8;for(let i=0;i<=k;i++){const t=i/k*PI/2;rows.push([r*(1-Math.sin(t)),y0+r*(1-Math.cos(t)),Math.sin(t),-Math.cos(t)])}for(let i=0;i<=k;i++){const t=i/k*PI/2;rows.push([r*(1-Math.cos(t)),y1-r*(1-Math.sin(t)),Math.cos(t),Math.sin(t)])}
  const p=[],n=[],u=[],ix=[],N=P.length;rows.forEach(([d,y,a,b])=>P.forEach(q=>{p.push(q[0]-q[2]*d,y,q[1]-q[3]*d);n.push(q[2]*a,b,q[3]*a);u.push(0,0)}));
  for(let j=0;j<rows.length-1;j++)for(let i=0;i<N-1;i++){const a=j*N+i,b=a+1,c=a+N,e=c+1;ix.push(a,b,e,a,e,c)}
  for(const[y,s,d]of[[y1,1,r],[y0,-1,r]]){const c=p.length/3;p.push(0,y,0);n.push(0,s,0);u.push(0,0);P.forEach(q=>{p.push(q[0]-q[2]*d,y,q[1]-q[3]*d);n.push(0,s,0);u.push(0,0)});for(let i=0;i<N-1;i++)s>0?ix.push(c,c+1+i,c+2+i):ix.push(c,c+2+i,c+1+i)}
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('normal',new T.Float32BufferAttribute(n,3));g.setAttribute('uv',new T.Float32BufferAttribute(u,2));g.setIndex(ix);return g}
class Line extends T.Curve{constructor(P,closed){super();this.P=P;this.L=[0];for(let i=1;i<P.length;i++)this.L.push(this.L[i-1]+P[i].distanceTo(P[i-1]))}
  getPoint(t,o=new T.Vector3()){const s=t*this.L.at(-1);let a=0,b=this.L.length-1;while(b-a>1){const m=(a+b)>>1;this.L[m]<=s?a=m:b=m}return o.copy(this.P[a]).lerp(this.P[b],(s-this.L[a])/(this.L[b]-this.L[a]||1))}}
export const rod=(a,b,r,m,seg=32)=>{const d=b.clone().sub(a),g=new T.LatheGeometry([[0,-.5],[r-.08,-.5],[r-.02,-.5+.02/d.length()],[r,-.5+.09/d.length()],[r,.5-.09/d.length()],[r-.02,.5-.02/d.length()],[r-.08,.5],[0,.5]].map(q=>new T.Vector2(q[0],q[1]*d.length())),seg);const o=mesh(g,m);o.position.copy(a).addScaledVector(d,.5);o.quaternion.setFromUnitVectors(V(0,1,0),d.normalize());return o};
// ---------- packs: each made once, then placed many times. lite: the ones behind, seen only from above or the side ----------
const memo={};const once=(k,f)=>memo[k]||(memo[k]=f());
const TS=o=>o||3072;
export const box=(g,w)=>once('b'+g,async()=>K.box(await tex('box-'+g,TS(w)),8.25,2.69,9.75));
export const brick=(g,w)=>once('k'+g,async()=>K.brick(await tex('brick-'+g,TS(w)),5.45,2.7,6.5));
export const carton=(g,w)=>once('c'+g,async()=>K.carton(await tex('carton-'+g,TS(w)),await tex('roof-flash',1024)));
export const boxLite=(g,w)=>once('lb'+g,async()=>{const o=new T.Group();o.add(mesh(K.wrap(8.25,2.69,9.75,.055),K.card(await tex('box-'+g,TS(w)))),mesh(K.cap(8.25,2.69,9.75,.055),K.card(null)));return o});
export const brickLite=(g,w)=>once('lk'+g,async()=>{const o=new T.Group(),m=K.card(null);o.add(mesh(K.wrap(5.45,2.7,6.5,.09),K.card(await tex('brick-'+g,TS(w)))),mesh(K.cap(5.45,2.7,6.5,.09,.05),m));const f=mesh(new T.BoxGeometry(5.29,.03,.5),m);f.position.set(0,6.56,-.1);o.add(f);return o});
export const cartonLite=(g,w)=>once('lc'+g,async()=>{const o=(await carton(g,w)).clone();o.children[0]=mesh(K.wrap(3.75,3.75,7.75,.06),o.children[0].material);o.children[0].parent=o;const n=o.children.length;for(const k of[n-1,n-2]){const q=mesh(new T.BoxGeometry(3.72,.55,.034),o.children[k].material);q.position.set(0,7.75+2.2+.265,k===n-1?.018:-.018);q.parent=o;o.children[k]=q}return o});
const front=()=>tex('pouch-front',3000);
export const leaning=(p,st=1,lean=-.22)=>{const g=new T.Group();p.rotation.x=lean;p.position.set(0,.02,0);g.add(p);if(st){const s=K.stand();s.position.set(0,0,.66);s.rotation.x=lean;g.add(s)}return g};
export const pouch=()=>once('p',async()=>leaning(K.pouch(await front(),null,{sim:{crease:1.5,cap:.6},mat:{roughness:.22}})));
export const pouchLite=()=>once('lp',async()=>leaning(K.pouch(await front(),null,{sim:{crease:1.6,cap:.45,nx:44},nozip:1,mat:{roughness:.22}}),0));
const at=async(o,x,y,z,ry=0)=>put((await o).clone(),x,y,z,ry);
// ---------- one tray as it stood in the store: tall box behind, carton at the right, a pouch or a small box in front ----------
const TW=20,TD=15;let rnd=(s=>()=>(s=(s*16807)%2147483647)/2147483647)(41);const j=k=>(rnd()-.5)*2*k;
export async function served({b='classic tanks',c='briefs',f=null}){const g=new T.Group(),y=.1;g.add((await once('tray',async()=>K.tray(TW,TD))).clone());
  g.add(await at(box(b),-2.9,y,-2.95,.06+j(.03)));g.add(await at(carton(c),5.05,y,-1.9,-.1+j(.05)));
  g.add(f?await at(brick(f),.6+j(.3),y,2.75,.04+j(.05)):await at(pouch(),.2+j(.3),y,2.35,.03+j(.05)));return g}
// ---------- pipe scaffold ----------
function screw(m,dark){const g=new T.Group();const a=mesh(new T.CylinderGeometry(.34,.34,.16,24).rotateX(PI/2),m),b=mesh(new T.CylinderGeometry(.17,.17,.02,6).rotateX(PI/2),dark);a.position.z=.06;b.position.z=.145;g.add(a,b);return g}
const block=rbox(3,2.9,5.1,.22,3);
// P: leg position, a: the way outward. The upper block carries the pipe running inward, the lower one the long pipe
function joint(g,m,dark,x,z,a,top,out,inn){const q=new T.Group(),R=.95;q.position.set(x,0,z);q.rotation.y=a;   // local +z points outward
  q.add(rod(V(0,0,0),V(0,top,0),R,m),rod(V(0,0,0),V(0,.35,0),R+.35,m));
  const u=mesh(block,m);u.rotation.y=PI/2;u.position.set(-1.02,8.9,0);q.add(u);const l=mesh(block,m);l.position.set(0,5.7,1.02);q.add(l);
  q.add(rod(V(-2.05,8.9,2.9),V(-2.05,8.9,-inn),R,m));
  for(const[X,Y,Z,r]of[[.2,8.9,1.5,0],[1.53,8.9,0,PI/2],[-1.5,5.7,.1,-PI/2],[1.5,5.7,.1,PI/2],[0,5.7,3.57,0]]){const s=screw(m,dark);s.position.set(X,Y,Z);s.rotation.y=r;q.add(s)}
  g.add(q)}
export function floor(az=null){const f=mesh(new T.PlaneGeometry(6000,6000),new T.MeshStandardMaterial({color:'#f4f4f4',roughness:.9}));f.rotation.x=-PI/2;if(az===null)return f;
  const g=new T.Group(),w=mesh(new T.PlaneGeometry(4000,2000),f.material);w.rotation.y=az;w.position.set(-Math.sin(az)*900,900,-Math.cos(az)*900);g.add(f,w);return g}   // az: a wall behind, facing the camera, where the horizon would show
// ---------- letters ----------
export async function word(h,depth,m){const t=await fetch('tex/label-main.svg').then(r=>r.text()),d=[...t.matchAll(/ d="([^"]+)"/g)][1][1],s=new T.ShapePath();let x=0,y=0;   // bodywear, from the woven label
  for(const[,c,a]of d.matchAll(/([MLHVQZ])([^MLHVQZ]*)/g)){const n=(a.match(/-?[\d.]+/g)||[]).map(Number);if(c==='M'){[x,y]=n;s.moveTo(x,-y);for(let i=2;i<n.length;i+=2){[x,y]=n.slice(i);s.lineTo(x,-y)}}else if(c==='L')for(let i=0;i<n.length;i+=2){[x,y]=n.slice(i);s.lineTo(x,-y)}else if(c==='H'){for(x of n)s.lineTo(x,-y)}else if(c==='V'){for(y of n)s.lineTo(x,-y)}else if(c==='Q')for(let i=0;i<n.length;i+=4){x=n[i+2];y=n[i+3];s.quadraticCurveTo(n[i],-n[i+1],x,-y)}}
  const g=new T.ExtrudeGeometry(s.toShapes(false),{depth:1,bevelEnabled:false,curveSegments:10});g.computeBoundingBox();const b=g.boundingBox,k=h/(b.max.y-b.min.y);g.translate(-(b.min.x+b.max.x)/2,-(b.min.y+b.max.y)/2,0);g.scale(k,k,depth);return mesh(g,m)}
// ---------- the case ----------
const shape=P=>{const s=new T.Shape();P.forEach((p,i)=>i?s.lineTo(...p):s.moveTo(...p));s.closePath();return s};
function post(p,h){const s=[],gr=[-.95,0,.95],a=.17,d=.2,q=p/2;const side=(rot)=>{const c=Math.cos(rot),n=Math.sin(rot),A=(x,y)=>s.push([x*c-y*n,x*n+y*c]);A(-q+.18,-q);for(const g of gr){A(g-a,-q);A(g-a+.05,-q+d);A(g+a-.05,-q+d);A(g+a,-q)}A(q-.18,-q);A(q-.05,-q+.05)};for(let i=0;i<4;i++)side(i*PI/2);
  const g=new T.ExtrudeGeometry(shape(s),{depth:h,bevelEnabled:true,bevelSize:.03,bevelThickness:.03,bevelSegments:1});g.rotateX(-PI/2);return g}
function hanger(wood,wire){const g=new T.Group(),n=40,top=[],bot=[];for(let i=0;i<=n;i++){const x=(i/n-.5)*2,X=x*8.1,a=Math.abs(x),y=-3.6*Math.pow(a,1.25)-.35*Math.max(0,a-.8)/.2;top.push([X,y+.15*Math.exp(-((a/.12)**2))]);bot.push([X,y-1.5+.55*a**3])}
  const s=new T.Shape();s.moveTo(...top[0]);s.splineThru(top.slice(1).map(p=>new T.Vector2(...p)));bot.reverse();s.lineTo(...bot[0]);s.splineThru(bot.slice(1).map(p=>new T.Vector2(...p)));s.closePath();
  const e=new T.ExtrudeGeometry(s,{depth:.2,bevelEnabled:true,bevelSize:.16,bevelThickness:.2,bevelSegments:5,curveSegments:60});e.translate(0,0,-.1);g.add(mesh(e,wood));
  const P=[V(0,-.4,0),V(0,.9,0),V(0,1.35,0),V(.55,1.75,0)];for(let i=0;i<=10;i++){const t=-.55+i/10*3.9;P.push(V(.98*Math.cos(t),2.55+.98*Math.sin(t),0))}g.add(mesh(new T.TubeGeometry(new T.CatmullRomCurve3(P,false,'centripetal'),70,.085,10),wire));g.userData.rail=2.55+.98-.085;return g}
async function bay(s,bx,o){const W=48,H=86,D=30,p=3.6,B=19.5,HB=74.5,g=new T.Group(),{pm,dark,red,glass,wood,wire,rail,lit}=o,iw=W-2*p,add=(w,h,d,x,y,z,m=pm,r=.12)=>{const q=mesh(rbox(w,h,d,r),m);q.position.set(x,y,z);g.add(q);return q};
  for(const x of[-1,1])for(const z of[-p/2,-D+p/2])g.add(put(mesh(o.post,pm),x*(W/2-p/2),0,z));
  // header: a deep box with the light behind its front board
  add(iw+.6,H-HB,1.5,0,(H+HB)/2-.35,-1.5);add(iw+.6,1.2,D-3,0,H-1.1,-D/2);add(iw+.6,1,D-4,0,HB+3.2,-D/2);add(iw+.6,H-HB,1.2,0,(H+HB)/2-.35,-D+1.4);for(const x of[-1,1])add(1.2,H-HB,D-2*p+.6,x*(W/2-1.4),(H+HB)/2-.35,-D/2);
  const w=await word(4.3,.16,red);w.position.set(0,(H+HB)/2-.3,-.75);g.add(w);
  // base: a sill board, two plain panels, the vent between them
  const VW=22,VX=-.5,vy0=2.4,vy1=13.6,fz=-1.3,L=-iw/2,R=iw/2,vl=VX-VW/2,vr=VX+VW/2,gp=.07;
  add(iw+.4,B-14.1+.9,1.4,0,(B+.9+14.1)/2,fz);add(vl-L-gp,13.9,1.2,(L+vl)/2-gp/2,7.05,fz);add(R-vr-gp,13.9,1.2,(R+vr)/2+gp/2,7.05,fz);add(VW,vy0-.1,1.2,VX,vy0/2+.05,fz);add(VW,.4,1.2,VX,vy1+.2,fz);
  add(iw,B-.6,.3,0,B/2,-5.2,dark,.02);add(.5,14,4,vl-.6,7,-3.6,dark,.02);add(.5,14,4,vr+.6,7,-3.6,dark,.02);add(iw,.3,4,0,13.95,-3.6,dark,.02);
  for(const[a,b,c,d]of[[VW+.9,.5,VX,vy1+.05],[VW+.9,.5,VX,vy0-.05]])add(a,b,.5,c,d,fz+.62);for(const x of[vl-.2,vr+.2])add(.5,vy1-vy0+.6,.5,x,(vy0+vy1)/2,fz+.62);
  const n=7,ph=(vy1-vy0-.5)/n;for(let i=0;i<n;i++){const q=add(VW-.1,1.22,.16,VX,vy0+.25+ph*(i+.5),fz+.1,pm,.07);q.rotation.x=-.42}add(.45,vy1-vy0,.3,VX,(vy0+vy1)/2,fz-.35);
  add(iw+1,.5,D-3,0,B-.25,-D/2);for(const x of[-1,1])add(1.2,B,D-2*p+.4,x*(W/2-1.4),B/2+.1,-D/2);add(iw+1,B,1.2,0,B/2+.1,-D+1.4);
  // shelves: a thin deck on side arms, a square rail along the front
  const S1=34.2,S2=48.9;for(const y of[S1,S2]){add(iw+1.2,.3,24,0,y-.15,-15.4);add(iw+1.4,1.25,.7,0,y-.45,-3.2,pm,.1);add(iw+1.4,.35,.5,0,y+.3,-3.15,pm,.1);for(const x of[-1,1])add(.35,1.6,23,x*(iw/2+.45),y-1,-15.4,rail,.08)}
  for(const x of[-1,1])for(const y of[(B+HB)/2])if(o.side[x])g.add(put(mesh(new T.BoxGeometry(.24,HB-B+1,D-2*p+1),glass),x*(W/2-1.3),y,-D/2));
  // light: one tube under the header
  const tb=mesh(new T.CylinderGeometry(.62,.62,iw-3,24).rotateZ(PI/2),lit);tb.position.set(0,HB+1.6,-6.5);g.add(tb);const la=new T.RectAreaLight('#ffffff',o.light,iw-3,2.2);la.position.set(0,HB+2.4,-6.5);la.lookAt(bx,0,-9);la.position.set(0,HB+.8,-6.5);la.rotation.set(-PI/2+.12,0,0);g.add(la);
  // rail and hangers
  g.add(rod(V(-iw/2-2.2,71.4,-14),V(iw/2+2.2,71.4,-14),.5,rail));const hg=await once('hang',async()=>hanger(wood,wire));for(let i=0;i<11;i++){const q=hg.clone();q.position.set((i-5)*3.45+j(.25),71.9-hg.userData.rail+.02,-14);q.rotation.y=PI/2-.32+j(.12);g.add(q)}
  // stock
  const BX=['short sleeve crewnecks','classic racer tanks','short sleeve crewnecks','long sleeve crewnecks','classic tanks'],BY=['long sleeve crewnecks','classic tanks','short sleeve crewnecks','long sleeve crewnecks','classic racer tanks'],C=['briefs','briefs','thongs','thongs','boxer briefs','boxer briefs'],bs=bx<0?BX:BY,a=(q)=>g.add(q);
  for(let i=0;i<5;i++)for(let k=0;k<8;k++)a(await at((k?boxLite:box)(bs[i],o.ts),(i-2)*8.31+j(.02),B,-4.1-k*2.78,k?0:j(.006)));
  for(let i=0;i<10;i++)for(let k=0;k<5;k++)a(await at((k?cartonLite:carton)(C[(i>>1)%3*2],o.ts),(i-4.5)*4.02+j(.03),S1,-5.6-k*3.95,j(.012)));
  for(let i=0;i<3;i++)for(let k=0;k<7;k++)a(await at(k?pouchLite():pouch(),-16+i*8.45+(k?j(.12):0),S2,-5.1-k*2.1,k?j(.01):0));
  for(let i=0;i<3;i++)for(let k=0;k<7;k++)a(await at((k?brickLite:brick)(i<2?'v-neck bralettes':'triangle bralettes',o.ts),8.2+i*5.75,S2,-4.9-k*2.95,k?0:j(.02)));
  g.position.x=bx;s.add(g)}
// open, even light: a broad soft key at the left of the camera, a front fill so the printed faces stay white, a high strip for the gloss
const studio=(k=1,o={})=>K.env([[o.az??-46,o.el??44,o.w??40,o.h??30,(o.key??4.6)*k],[4,24,46,26,1.25*k],[74,32,24,34,1.7*k],[-6,86,70,10,1.4*k]],(o.base??.7)*k,.6*k);
// for the white furniture: the key well to the side, little fill, so every face has its own gray
const shaped=(az,el,k=1)=>K.env([[az,el,34,30,7*k],[10,30,40,20,.7*k],[80,30,20,30,.5*k],[-10,86,80,12,1.6*k]],.3*k,.36*k);
export const scenes={
 async tiers(s){s.add(floor());const a=43,lac=lacquer(),m=paint(),dark=new T.MeshStandardMaterial({color:'#8d8d8c',roughness:.7}),Y=[19,36,53],R=[53,35,17.6];
  s.add(mesh(slab(stadium(a,R[0]),Y[0]-5.2,Y[0],.4),lac),mesh(slab(stadium(a,R[1]),Y[0]-.3,Y[1],.4),lac),mesh(slab(stadium(a,R[2]),Y[1]-.3,Y[2],.4),lac));
  const g=new T.Group(),r=R[0]-6,top=Y[0]-5.1;for(const x of[-a,-a/3,a/3,a]){joint(g,m,dark,x,r,0,top,0,r);joint(g,m,dark,x,-r,PI,top,0,r)}
  for(const s1 of[1,-1])for(const t of[45,90,135]){const A=s1*t*PI/180;joint(g,m,dark,s1*a+r*Math.sin(A),r*Math.cos(A),A,top,0,r-3)}
  const L=stadium(a,r+2.05,90).map(q=>V(q[0],5.7,q[1]));g.add(mesh(new T.TubeGeometry(new Line(L),700,.95,28,true),m));
  s.add(g);
  const bx=[['classic tanks','classic tanks','classic racer tanks','classic tanks'],['short sleeve crewnecks','classic racer tanks','short sleeve crewnecks','long sleeve crewnecks'],['classic tanks','classic racer tanks','classic tanks','short sleeve crewnecks']],ct=['briefs','thongs','boxer briefs'],z=[R[0]-9.4,R[1]-8.9,R[2]-8.7];
  for(let k=0;k<3;k++)for(let i=0;i<4;i++)s.add(put(await served({b:bx[k][i],c:ct[(i+k)%3],f:i%2?(k===1?'v-neck bralettes':'triangle bralettes'):null}),(i-1.5)*21.6,Y[k],z[k],j(.012)));
  return{env:shaped(-78,46),cam:[-150,96,262],at:[-6,21,0],fov:20.3,size:[3200,1720],exp:.56,bg:'#ffffff',ts:3072,bounces:7}},
 async tray(s){s.add(floor());const g=new T.Group(),y=.1;g.add(K.tray(TW,TD));
  g.add(await at(box('classic racer tanks',6144),-3.1,y,-3.2,.05));g.add(await at(brick('triangle bralettes',6144),-2.6,y,2.7,.1));g.add(await at(carton('thongs',6144),5.0,y,-.2,-.06));s.add(put(g,0,0,0,.42));
  return{env:studio(),cam:[0,27,46],at:[.4,4.2,0],fov:29.5,size:[2400,2400],exp:.58,bg:'#ffffff',ts:4096,bounces:8}},
 async case(s){s.add(floor(Math.atan2(-147,262)));const o={pm:paint(),dark:new T.MeshStandardMaterial({color:'#3a3a3b',roughness:.8}),red:new T.MeshPhysicalMaterial({color:'#d9160f',roughness:.4,side:T.DoubleSide}),glass:new T.MeshPhysicalMaterial({color:'#e4f2ec',roughness:.02,transparent:true,opacity:.1}),wood:new T.MeshPhysicalMaterial({color:'#d3a548',roughness:.4,clearcoat:.4,clearcoatRoughness:.2}),wire:new T.MeshPhysicalMaterial({color:'#d4d4d4',metalness:1,roughness:.2}),rail:paint({color:'#e6e6e5'}),lit:new T.MeshStandardMaterial({color:'#fff',emissive:'#fff',emissiveIntensity:4}),light:5,post:post(3.6,86),ts:2048};o.glass.userData.glass=1;
  await bay(s,-24.1,{...o,side:{'-1':1,1:1}});await bay(s,24.1,{...o,side:{'-1':0,1:1}});
  return{env:shaped(-60,38,.98),cam:[-150,72,250],at:[-3,41,-12],fov:20,size:[2800,2700],exp:.62,bg:'#ffffff',ts:2048,bounces:8}},
};
