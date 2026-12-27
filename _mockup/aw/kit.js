// Geometry, materials and light for the Alexander Wang bodywear mockups. One unit is one inch.
import * as T from 'three';
export const RED='#d9160f', V=(x,y,z=0)=>new T.Vector3(x,y,z);
const cache={};
export async function tex(name,w=2048){           // vector art to texture, drawn at the size it is needed
  const k=name+w; if(cache[k])return cache[k];
  const t=await fetch('tex/'+name.replaceAll(' ','-')+'.svg?'+Date.now()).then(r=>{if(!r.ok)throw Error('no '+name);return r.text()});
  const i=new Image(); i.src=URL.createObjectURL(new Blob([t],{type:'image/svg+xml'})); await i.decode();
  const c=document.createElement('canvas'); c.width=w; c.height=Math.round(w*i.height/i.width); c.getContext('2d').drawImage(i,0,0,c.width,c.height);
  const m=new T.CanvasTexture(c); m.colorSpace=T.SRGBColorSpace; m.anisotropy=16; return cache[k]=m;
}
export function canvasTex(w,h,f,srgb){const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'),w,h);const m=new T.CanvasTexture(c);m.wrapS=m.wrapT=T.RepeatWrapping;if(srgb)m.colorSpace=T.SRGBColorSpace;return m}
// slow, seeded unevenness: nothing made of board or film is ever truly flat
export const wob=(x,y,s=1)=>.5*Math.sin(x*.9+y*.5+s*1.7)+.3*Math.sin(x*.4-y*1.3+s*2.9)+.2*Math.sin(x*2.1+y*1.1+s*4.3);
const noise=(px,cells,seed)=>{let s=seed;const rnd=()=>(s=(s*16807)%2147483647)/2147483647,o=new Float32Array(px*px);for(const[n,a]of cells){const G=Float32Array.from({length:n*n},rnd);for(let y=0;y<px;y++)for(let x=0;x<px;x++){const u=x/px*n,v=y/px*n,i=u|0,j=v|0,f=u-i,g=v-j,F=f*f*(3-2*f),H=g*g*(3-2*g),q=(a,b)=>G[(b%n)*n+a%n];o[y*px+x]+=a*((q(i,j)*(1-F)+q(i+1,j)*F)*(1-H)+(q(i,j+1)*(1-F)+q(i+1,j+1)*F)*H-.5)}}return o};
const pixels=(px,f,srgb)=>canvasTex(px,px,c=>{const d=c.createImageData(px,px);for(let i=0;i<px*px;i++){const q=f(i);d.data[i*4]=q[0];d.data[i*4+1]=q[1];d.data[i*4+2]=q[2];d.data[i*4+3]=255}c.putImageData(d,0,0)},srgb);
const relief=(px,h,k)=>pixels(px,i=>{const x=i%px,y=i/px|0,a=h[y*px+(x+1)%px]-h[i],b=h[((y+1)%px)*px+x]-h[i];return[128-a*k,128+b*k,250]});
const rep=(t,x,y)=>{const c=t.clone();c.repeat.set(x,y);c.needsUpdate=true;return c};
const fibre=relief(512,noise(512,[[16,.5],[64,.4],[190,.5]],7),150);   // two inches of uncoated board
export const card=(map,o={})=>new T.MeshPhysicalMaterial({map,color:map?'#f7f6f3':'#f3f1ed',roughness:.5,normalMap:map?rep(fibre,11,5):rep(fibre,.5,.5),normalScale:new T.Vector2(.35,.35),side:T.DoubleSide,...o});
export const poly=(map,o={})=>new T.MeshPhysicalMaterial({map,color:'#fbfbfb',roughness:.24,side:T.DoubleSide,...o});
export function mesh(g,m){const x=new T.Mesh(g,m);return x}
export function geo(pos,uv,idx,smooth=true){let g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setIndex(idx);if(!smooth)g=g.toNonIndexed();g.computeVertexNormals();return g}
// a sheet through rows of points, u and v from fu/fv
export function sheet(nu,nv,f){const p=[],t=[],ix=[];for(let j=0;j<=nv;j++)for(let i=0;i<=nu;i++){const q=f(i/nu,j/nv);p.push(q[0],q[1],q[2]);t.push(q[3]??i/nu,q[4]??j/nv)}
  for(let j=0;j<nv;j++)for(let i=0;i<nu;i++){const a=j*(nu+1)+i,b=a+1,c=a+nu+1,d=c+1;ix.push(a,b,d,a,d,c)}return geo(p,t,ix)}
// rounded rectangle perimeter from the front left corner, running right; returns [x,z,s]
function loop(w,d,r,n=8,seg=1){const P=[];const c=[[w/2-r,d/2-r,Math.PI/2],[w/2-r,-d/2+r,0],[-w/2+r,-d/2+r,-Math.PI/2],[-w/2+r,d/2-r,-Math.PI]];
  // front edge begins at the middle of the front left corner
  const arc=(k,a0,a1)=>{for(let i=0;i<=n;i++){const a=a0+(a1-a0)*i/n;P.push([c[k][0]+r*Math.cos(a),c[k][1]+r*Math.sin(a)])}};
  arc(3,Math.PI*.75,Math.PI/2);arc(0,Math.PI/2,0);arc(1,0,-Math.PI/2);arc(2,-Math.PI/2,-Math.PI);arc(3,Math.PI,Math.PI*.75);
  if(seg>1)for(let i=P.length-1;i;i--){const a=P[i-1],b=P[i];if(Math.hypot(b[0]-a[0],b[1]-a[1])>r*2)P.splice(i,0,...Array.from({length:seg-1},(_,k)=>[a[0]+(b[0]-a[0])*(k+1)/seg,a[1]+(b[1]-a[1])*(k+1)/seg]))}
  let s=0;return P.map((p,i)=>{if(i)s+=Math.hypot(p[0]-P[i-1][0],p[1]-P[i-1][1]);return[...p,s]})}
export function wrap(w,d,h,r=.05,bow=0,seed=1){const L=loop(w,d,r,8,bow?28:1),S=L.at(-1)[2],p=[],t=[],ix=[],nv=bow?40:1,N=L.length;
  for(let j=0;j<=nv;j++)L.forEach(([x,z,s])=>{const v=j/nv,y=v*h,e=Math.sin(v*Math.PI)**.6,fx=Math.abs(Math.abs(z)-d/2)<1e-4,fz=Math.abs(Math.abs(x)-w/2)<1e-4;let X=x,Z=z;
    if(bow&&fx){const k=1-(x/(w/2-r))**2;Z+=Math.sign(z)*bow*e*Math.max(0,k)**.7*(1+.55*wob(x,y,seed+Math.sign(z)))}
    if(bow&&fz){const k=1-(z/(d/2-r))**2;X+=Math.sign(x)*bow*.7*e*Math.max(0,k)**.7*(1+.55*wob(z*1.4,y,seed+4+Math.sign(x)))}
    p.push(X,y,Z);t.push(s/S,v)});
  for(let j=0;j<nv;j++)for(let i=0;i<N-1;i++){const a=j*N+i,b=a+1,c=a+N,e=c+1;ix.push(a,b,e,a,e,c)}
  const g=geo(p,t,ix),q=g.attributes.normal;for(let j=0;j<=nv;j++){const a=j*N,b=a+N-1;for(const c of['X','Y','Z']){const m=(q['get'+c](a)+q['get'+c](b))/2;q['set'+c](a,m);q['set'+c](b,m)}}return g}
export function plate(w,d,t=.03,r=.05){const s=new T.Shape(),x=w/2,z=d/2;s.moveTo(-x+r,-z);s.lineTo(x-r,-z);s.absarc(x-r,-z+r,r,-Math.PI/2,0);s.lineTo(x,z-r);s.absarc(x-r,z-r,r,0,Math.PI/2);s.lineTo(-x+r,z);s.absarc(-x+r,z-r,r,Math.PI/2,Math.PI);s.lineTo(-x,-z+r);s.absarc(-x+r,-z+r,r,Math.PI,Math.PI*1.5);
  const g=new T.ExtrudeGeometry(s,{depth:t,bevelEnabled:true,bevelThickness:.008,bevelSize:.008,bevelSegments:2,curveSegments:8});g.rotateX(-Math.PI/2);return g}
const tri=(...p)=>{const u=p.flatMap(()=>[0,0]);return geo(p.flatMap(v=>[v.x,v.y,v.z]),u,p.length===3?[0,1,2]:[0,1,2,0,2,3])};
const white=card(null);
export function carton(map,roof,o={}){             // 3.75 square, crease at 7.75, 10.5 to the sealed edge
  const g=new T.Group(),w=3.75,h=7.75,R=2.2,m=card(map,o.mat),wm=card(null,o.mat),e=.012;
  g.add(mesh(wrap(w,w,h,.06,.055,3),m));
  const x=w/2-e,z=w/2-e,A=V(-x,h,z),B=V(x,h,z),C=V(x,h+R,.05),D=V(-x,h+R,.05);
  const nl=V(0,z,R).normalize(),f=sheet(30,24,(u,v)=>{const k=Math.sin(u*Math.PI)**.6*Math.sin(v*Math.PI)**.7*.05*(1+.5*wob(u*4,v*3,5)),q=A.clone().lerp(B,u).lerp(D.clone().lerp(C,u),v).addScaledVector(nl,k);return[q.x,q.y,q.z,u,v]});
  g.add(mesh(f,roof?card(roof,o.mat):wm)); const b=mesh(f,wm);b.rotation.y=Math.PI;g.add(b);
  for(const s of[1,-1]){const F=V(s*x,h,z),K=V(s*x,h,-z),t=V(s*x,h+R,.05),t2=V(s*x,h+R,-.05),c=V(s*(x-1.45),h+R*.93,0);
    g.add(mesh(tri(F,K,c),wm),mesh(tri(F,c,t),wm),mesh(tri(K,t2,c),wm))}
  // sealed edge: two boards pressed together
  for(const s of[1,-1]){const q=new T.BoxGeometry(w-2*e,.55,.034,48,14,1),P=q.attributes.position;for(let i=0;i<P.count;i++){const X=P.getX(i),Y=P.getY(i)+.275;P.setZ(i,P.getZ(i)+s*(.018+(Y>.44?.012:0))+.03*(Y/.55)*Math.sin(X*1.5+.6)+.007*Math.sin(Y*48)*(Y>.1&&Y<.42?1:0))}q.computeVertexNormals();q.translate(0,h+R+.265,0);g.add(mesh(q,wm))}
  return g}
// closed top: the wall turns over a soft fold into one flat board, so no gap can open along an edge
export function cap(w,d,h,r,e=.04){const p=[],t=[],ix=[],R=[];for(let k=0;k<=6;k++){const a=k/6*Math.PI/2;R.push([e*(1-Math.cos(a)),h+e*Math.sin(a)])}R.push([e+.02,h+e]);
  let N=0;for(const[i,y]of R){const L=loop(w-2*i,d-2*i,Math.max(r-i,.005));N=L.length;for(const[x,z]of L){p.push(x,y,z);t.push(x/w+.5,z/d+.5)}}
  for(let j=0;j<R.length-1;j++)for(let i=0;i<N-1;i++){const a=j*N+i,b=a+1,c=a+N,f=c+1;ix.push(a,b,f,a,f,c)}
  const c=p.length/3,q=(R.length-1)*N;p.push(0,h+e,0);t.push(.5,.5);for(let i=0;i<N-1;i++)ix.push(q+i,q+i+1,c);return geo(p,t,ix)}
export function box(map,w,d,h,o={}){               // straight tuck, shut: the lid folds over flush with the front
  const g=new T.Group();g.add(mesh(wrap(w,d,h,.055,.085,2),card(map,{...o.mat,normalScale:new T.Vector2(.35,.35)})),mesh(cap(w,d,h,.055),card(null,o.mat)));return g}
export function brick(map,w,d,h,o={}){             // folded like a flour bag: a flat seam along the top, ears turned down each side
  const g=new T.Group(),wm=card(null,o.mat);g.add(mesh(wrap(w,d,h,.09,.075,6),card(map,o.mat)),mesh(cap(w,d,h,.09,.05),wm));
  const f=mesh(plate(w-.16,.5,.008,.015),wm);f.position.set(0,h+.052,-.1);g.add(f);
  for(const s of[1,-1]){const t=new T.Shape(),q=d/2-.1;t.moveTo(-q,0);t.lineTo(q,0);t.lineTo(.03,-q);t.lineTo(-.03,-q);t.closePath();
    const e=new T.ExtrudeGeometry(t,{depth:.02,bevelEnabled:true,bevelSize:.008,bevelThickness:.006,bevelSegments:2}),k=mesh(e,wm),p=new T.Group();
    k.rotation.y=Math.PI/2;k.position.x=s>0?.008:-.028;p.add(k);p.position.set(s*w/2,h-.012,0);p.rotation.z=s*.045;g.add(p)}   // hinged at the fold, resting on the bowed side
  return g}
// ---------- bags: two flat sheets sealed at the edge and blown up, solved as cloth ----------
export function bag({w=8,h=9.5,nx=110,top=1.15,bot=.18,side=.2,P=.02,it=520,seed=3,bend=.12,fill=null,cap=9,crease=1}){
  const ny=Math.round(nx*h/w),N=(nx+1)*(ny+1),dx=w/nx,dy=h/ny,X=new Float32Array(N*3),Q=new Float32Array(N*3),I=new Float32Array(N*3),id=(i,j)=>j*(nx+1)+i;
  let s=seed;const rnd=()=>(s=(s*16807)%2147483647)/2147483647;const flat=new Uint8Array(N);
  const ph=[...Array(9)].map(()=>[rnd()*6,rnd()*6,rnd()*6.28]);
  for(let j=0;j<=ny;j++)for(let i=0;i<=nx;i++){const k=id(i,j)*3,x=i*dx-w/2,y=j*dy;I[k]=x;I[k+1]=y;X[k]=x;X[k+1]=y;
    const ed=x+w/2<side||w/2-x<side||y<bot||y>h-top;flat[k/3]=ed?1:0;let n=0;for(const[a,b,c]of ph)n+=Math.sin(x*a*.55+y*b*.45+c);X[k+2]=ed?0:.02+.012*Math.abs(n)}
  // film never lies dead flat: soft contents plus a few long creases running in from the corners and the zip
  const CR=[...Array(11)].map(()=>{const a=rnd()*3.14,cx=(rnd()-.5)*w*.9,cy=rnd()*h;return[Math.cos(a),Math.sin(a),cx,cy,.8+rnd()*1.8,(rnd()<.5?-1:1)*(.02+rnd()*.035),.07+rnd()*.13]});
  const capA=new Float32Array(N);for(let n=0;n<N;n++){const x=I[n*3],y=I[n*3+1],ex=1-(2*x/w)**4,ey=1-(2*y/h-.92)**4;let c=cap*(.62+.38*Math.max(0,ex)*Math.max(0,ey));for(const[a,b,cx,cy,L,A,W]of CR){const u=(x-cx)*a+(y-cy)*b,v=-(x-cx)*b+(y-cy)*a+.12*Math.sin(u*2);c+=A*crease*Math.exp(-((v/W)**2)-((u/L)**2))}
    for(const[a,b,k]of ph)c+=.012*crease*Math.sin(x*a*.35+y*b*.3+k);capA[n]=c}
  Q.set(X);const E=[];const add=(a,b,kf)=>{const p=a*3,q=b*3;E.push([p,q,Math.hypot(I[p]-I[q],I[p+1]-I[q+1]),kf])};
  for(let j=0;j<=ny;j++)for(let i=0;i<=nx;i++){if(i<nx)add(id(i,j),id(i+1,j),1);if(j<ny)add(id(i,j),id(i,j+1),1);if(i<nx&&j<ny){add(id(i,j),id(i+1,j+1),.8);add(id(i+1,j),id(i,j+1),.8)}
    if(i<nx-1)add(id(i,j),id(i+2,j),bend);if(j<ny-1)add(id(i,j),id(i,j+2),bend)}
  for(let t=0;t<it;t++){const p=P*Math.min(1,t/120),dmp=t<it*.6?.985:.93;
    const F=new Float32Array(N*3);
    for(let j=1;j<ny;j++)for(let i=1;i<nx;i++){const a=id(i-1,j)*3,b=id(i+1,j)*3,c=id(i,j-1)*3,d=id(i,j+1)*3,k=id(i,j)*3;const ux=X[b]-X[a],uy=X[b+1]-X[a+1],uz=X[b+2]-X[a+2],vx=X[d]-X[c],vy=X[d+1]-X[c+1],vz=X[d+2]-X[c+2];
      const m=p/(4*dx*dy);F[k]=(uy*vz-uz*vy)*m*.09;F[k+1]=(uz*vx-ux*vz)*m*.09;F[k+2]=(ux*vy-uy*vx)*m*.09}
    for(let n=0;n<N;n++){const k=n*3;for(let c=0;c<3;c++){const x=X[k+c],v=(x-Q[k+c])*dmp;Q[k+c]=x;X[k+c]=x+v+F[k+c]}}
    for(let q=0;q<14;q++){for(let e=q&1?E.length-1:0;q&1?e>=0:e<E.length;e+=q&1?-1:1){const[a,b,L,kf]=E[e];const x=X[b]-X[a],y=X[b+1]-X[a+1],z=X[b+2]-X[a+2],l=Math.sqrt(x*x+y*y+z*z)||1e-6;const f=.5*kf*(l-L)/l*(kf<.5&&l>L?0:1);X[a]+=x*f;X[a+1]+=y*f;X[a+2]+=z*f;X[b]-=x*f;X[b+1]-=y*f;X[b+2]-=z*f}
      for(let n=0;n<N;n++){const k=n*3+2;if(flat[n])X[k]*=.35;if(X[k]<0)X[k]=0;if(X[k]>capA[n])X[k]=capA[n]+(X[k]-capA[n])*.45;if(fill){const g=fill(I[k-2],I[k-1]);if(X[k]<g)X[k]=g}}}
  }
  const uv=new Float32Array(N*2),ix=[];for(let n=0;n<N;n++){uv[n*2]=(I[n*3]+w/2)/w;uv[n*2+1]=I[n*3+1]/h}
  // filling the bag pulls its edges in; the header is a stiff strip and the seals are welded flat, so zip, stripes and all four edges run dead straight
  {const jh=Math.round((h-top)/dy),row=j=>Float32Array.from({length:nx+1},(_,i)=>X[id(i,j)*3+1]),R=row(jh),B=row(0),avg=r=>r.reduce((a,b)=>a+b)/(nx+1),y0=avg(R),y1=avg(B),x0=X[id(0,jh)*3],x1=X[id(nx,jh)*3],ez=t=>{t=Math.max(0,t);return t*t*(3-2*t)};
    for(let j=0;j<=ny;j++){const l=x0-X[id(0,j)*3],r=x1-X[id(nx,j)*3];for(let i=0;i<=nx;i++){const k=id(i,j)*3,u=i/nx;
      if(j>=jh){X[k]=x0+(x1-x0)*u;X[k+1]=y0+(j-jh)*dy;X[k+2]=0}
      else{X[k]+=l*(1-u)+r*u;X[k+1]+=(y0-R[i])*ez(1-(jh-j)*dy/4)+(y1-B[i])*ez(1-j*dy/4)}}}}
  let mn=1e9;for(let n=0;n<N;n++)mn=Math.min(mn,X[n*3+1]);for(let n=0;n<N;n++)X[n*3+1]-=mn;
  for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){const a=id(i,j),b=a+1,c=a+nx+1,d=c+1;ix.push(a,b,d,a,d,c)}
  const make=(sg)=>{const p=new Float32Array(X);for(let n=0;n<N;n++){p[n*3+2]=sg*X[n*3+2]+sg*.006;if(n%(nx+1)===0||n%(nx+1)===nx)p[n*3+2]=0}const uu=uv.slice();if(sg<0)for(let n=0;n<N;n++)uu[n*2]=1-uu[n*2];const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(p,3));g.setAttribute('uv',new T.BufferAttribute(uu,2));g.setIndex(sg>0?ix.slice():ix.map((_,i)=>ix[i-i%3+2-i%3]));g.computeVertexNormals();return g};
  let zm=0;for(let n=0;n<N;n++)zm=Math.max(zm,X[n*3+2]);
  // half width and height at the zip after shrinkage
  const jz=Math.round((h-top)/dy),zip=[X[id(0,jz)*3],X[id(nx,jz)*3],X[id(0,jz)*3+1]];
  return{front:make(1),back:make(-1),depth:zm,zip}}
const bc={};
export function pouch(front,back,o={}){const g=new T.Group(),k=JSON.stringify(o.sim||{});const b=bc[k]||(bc[k]=bag({w:8,h:9.5,P:.005,cap:.52,nx:150,crease:1.9,...o.sim}));
  g.add(mesh(b.front,o.m||poly(front,o.mat)),mesh(b.back,o.mb||o.m||poly(back||null,o.mat)));
  if(!o.nozip)for(const s of[-.05,.05]){const c=new T.CapsuleGeometry(.028,b.zip[1]-b.zip[0]-.1,4,8);c.rotateZ(Math.PI/2);const q=mesh(c,o.zm||poly(null,o.mat));q.position.set(0,b.zip[2]+.16+s,0);g.add(q)}
  g.userData=b;return g}
// ---------- tray ----------
let gl;const fibreglass=()=>{if(gl)return gl;const n=1024,a=noise(n,[[24,.35],[90,.45],[260,.7]],5),b=noise(n,[[5,.6],[30,.4]],9);
  const map=pixels(n,i=>{const k=1+a[i]*.1+b[i]*.05;return[192*k,15*k,13*k]},1);
  const rough=canvasTex(n,n,(c)=>{const d=c.createImageData(n,n);for(let i=0;i<n*n;i++){const v=62+b[i]*30+a[i]*10;d.data.set([v,v,v,255],i*4)}c.putImageData(d,0,0);let s=77;const r=()=>(s=(s*16807)%2147483647)/2147483647;for(let i=0;i<150;i++){c.strokeStyle=`rgba(150,150,150,${.06+r()*.2})`;c.lineWidth=.6+r()*1.1;const x=r()*n,y=r()*n,q=r()*6.3,l=30+r()*230;c.beginPath();c.moveTo(x,y);c.quadraticCurveTo(x+Math.cos(q)*l/2+r()*16,y+Math.sin(q)*l/2+r()*16,x+Math.cos(q)*l,y+Math.sin(q)*l);c.stroke()}});
  for(const t of[map,rough])t.repeat.set(.12,.12);const nm=relief(512,noise(512,[[40,.5],[128,.5]],13),70);nm.repeat.set(.5,.5);
  return gl={map,color:'#ffffff',roughnessMap:rough,roughness:1,normalMap:nm,normalScale:new T.Vector2(.1,.1)}};
export function tray(w,d,h=1.15,o={}){const g=new T.Group(),L=[[-.62,0,.45],[-.05,h-.05,.8],[0,h,.85],[-.05,h+.06,.8],[-.13,h+.04,.75],[-.2,h-.04,.7],[-.74,.16,.4],[-.9,.1,.35],[-1.4,.09,.3]];
  const R=L.map(([i,y,r])=>loop(w+2*i,d+2*i,r,24).map(p=>[p[0],y,p[1],p[2]])),N=R[0].length,p=[],t=[],ix=[];let run=0;R.forEach((r,j)=>{if(j)run+=Math.hypot(L[j][0]-L[j-1][0],L[j][1]-L[j-1][1]);const S=r.at(-1)[3];r.forEach(q=>{p.push(q[0],q[1],q[2]);t.push(q[3]/S*80,run)})});
  for(let j=0;j<R.length-1;j++)for(let i=0;i<N-1;i++){const a=j*N+i,b=a+1,c=a+N,e=c+1;ix.push(a,b,e,a,e,c)}
  const m=new T.MeshPhysicalMaterial({...fibreglass(),side:T.DoubleSide,...o});g.add(mesh(geo(p,t,ix),m));
  const f=mesh(plate(w-2.78,d-2.78,.02,.3),m);f.position.y=.068;g.add(f);g.userData.floor=.1;return g}
export function stand(){const c=new T.CatmullRomCurve3([V(-1.1,0,0),V(-1.1,.8,0),V(-1.02,.95,0),V(-.9,1,0),V(.9,1,0),V(1.02,.95,0),V(1.1,.8,0),V(1.1,0,0)],false,'catmullrom',.1);return mesh(new T.TubeGeometry(c,120,.045,10),new T.MeshPhysicalMaterial({color:'#d8d8d8',metalness:1,roughness:.18}))}
// ---------- cloth ----------
export function rib(px=512,n=16,soft=1){return canvasTex(px,px,(c,w,h)=>{const d=c.createImageData(w,h);for(let y=0;y<h;y++)for(let x=0;x<w;x++){const u=x/w*n%1,a=Math.cos(u*6.283)*.55*soft,st=Math.sin((y/h*n*2.6+Math.abs(u-.5)*1.2)*6.283)*.22*soft,k=(y*w+x)*4;d.data[k]=128+a*127;d.data[k+1]=128+st*127;d.data[k+2]=225;d.data[k+3]=255}c.putImageData(d,0,0)})}
export const cloth=(color,o={})=>new T.MeshPhysicalMaterial({color,roughness:.92,side:T.DoubleSide,...o});
// ---------- light ----------
export function env(list,base=.5,floor=.35){const w=1024,h=512,d=new Float32Array(w*h*4);for(let y=0;y<h;y++)for(let x=0;x<w;x++){const az=(.75-x/w)*360,el=90-(y+.5)/h*180;let v=el>0?base:floor;for(const[a,e,aw,eh,I]of list){const da=Math.abs((((az-a)%360+540)%360)-180)/aw,de=Math.abs(el-e)/eh;const s=Math.max(da,de);if(s<1)v+=I*Math.min(1,(1-s)*5)}const k=((h-1-y)*w+x)*4;d[k]=v;d[k+1]=v*.995;d[k+2]=v*.985;d[k+3]=1}
  const t=new T.DataTexture(d,w,h,T.RGBAFormat,T.FloatType);t.mapping=T.EquirectangularReflectionMapping;t.minFilter=t.magFilter=T.LinearFilter;t.wrapS=T.RepeatWrapping;t.needsUpdate=true;return t}
export function room(floor='#f2f2f0',wall='#8fb4e0',z=-14,map=null,y=0){const g=new T.Group(),f=mesh(new T.PlaneGeometry(160,120),new T.MeshPhysicalMaterial({color:floor,roughness:.46,normalMap:rep(fibre,30,22),normalScale:new T.Vector2(.25,.25)}));f.rotation.x=-Math.PI/2;f.position.set(0,y,z+60);g.add(f);
  const W=mesh(new T.PlaneGeometry(60,40),new T.MeshStandardMaterial({color:map?'#fff':wall,map,roughness:.9,normalMap:rep(fibre,16,11),normalScale:new T.Vector2(.5,.5)}));W.position.set(0,20+y,z);g.add(W);return g}
export function cyc(color,z=-16,o={}){const r=8;return mesh(sheet(2,60,(u,v)=>{const x=(u-.5)*200,L=100,a=r*Math.PI/2,s=v*(L+a+60);let y,zz;if(s<L){y=0;zz=z+r+L-s}else if(s<L+a){const t=(s-L)/r;zz=z+r-r*Math.sin(t);y=r-r*Math.cos(t)}else{zz=z;y=r+s-L-a}return[x,y,zz]}),new T.MeshStandardMaterial({color,roughness:.75,side:T.DoubleSide,...o}))}
export const put=(o,x,y,z,ry=0,rx=0,rz=0)=>{o.position.set(x,y,z);o.rotation.set(rx,ry,rz,'YXZ');return o};
// ---------- bags for the first routes, garments, tags ----------
const cb={};
export function chip(m,o={}){const b=cb.a||(cb.a=bag({w:8.25,h:12.5,nx:104,top:.6,bot:.6,side:.02,P:.011,cap:1.55,crease:.8,seed:11,it:460}));
  if(!b.crimp){b.crimp=1;for(const g of[b.front,b.back]){const p=g.attributes.position,u=g.attributes.uv;for(let i=0;i<p.count;i++){const v=u.getY(i)*12.5;if(v<.55||v>11.95)p.setZ(i,p.getZ(i)+.022*Math.sin(u.getX(i)*8.25*38))}g.computeVertexNormals()}}
  const g=new T.Group();g.add(mesh(b.front,m),mesh(b.back,m));return g}
export function clearPouch(map,inner){const b=bc.cl||(bc.cl=bag({w:8,h:9.5,P:.005,cap:.62,seed:8,crease:.8}));const g=new T.Group(),clear=new T.MeshPhysicalMaterial({color:'#ffffff',transparent:true,opacity:.2,roughness:.08,ior:1.5,side:T.DoubleSide}),pm=poly(map);
  const cut=(q,lo)=>{const n=q.clone(),ix=q.index.array,u=q.attributes.uv,o=[];for(let i=0;i<ix.length;i+=3){const v=(u.getY(ix[i])+u.getY(ix[i+1])+u.getY(ix[i+2]))/3;if((v<.212)===false&&!lo||v<.212&&lo)o.push(ix[i],ix[i+1],ix[i+2])}n.setIndex(o);return n};
  return{b,cut,clear,pm,g}}
const fab=(n,rx,ry)=>{const t=rib(512,n);t.repeat.set(rx,ry);return t};
export function folded(color,w,h,t){const nm=fab(20,w/1.2,h/1.2);return mesh(sheet(70,50,(u,v)=>{const x=(u-.5)*2,y=(v-.5)*2,e=Math.pow(Math.max(0,1-Math.abs(x)**7),.4)*Math.pow(Math.max(0,1-Math.abs(y)**6),.45);return[x*w/2,y*h/2,t*e*(1+.08*Math.sin(x*5+y*3))]}),cloth(color,{normalMap:nm}))}
const sm=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)};
// a brief or trunk laid flat: x across, y down the front, z up
export function brief(kind,color,bandMap,trim){const g=new T.Group(),H=kind==='trunk'?10.5:8.4,W=6.3,B=1.5;
  const hw=v=>kind==='trunk'?W+.35*v+.1*Math.sin(v*3):(v<.2?W-.15*v:1.95+(W-.03-1.95)*Math.pow(1-(v-.2)/.8,1.95)+.07*sm(.75,1,v));
  const dip=x=>-.42*(1-(x/W)**2);             // the front waist falls a little lower than the back
  const wr=(x,y)=>.09*Math.exp(-(((x*.5+y+5.2+.5*Math.sin(x*.8))/.55)**2))+.08*Math.exp(-(((x*.7-y-6.4+.4*Math.sin(x))/.5)**2))-.07*Math.exp(-(((x*.2+y+3.6)/.35)**2))+.05*Math.sin(x*1.1+y*.8)*Math.sin(y*.9-x*.4)+.035*Math.sin(x*2.3-y*1.7)+.02*Math.sin(x*3.9+y*2.1);
  const zf=(x,y,k)=>.42*Math.pow(Math.max(0,1-Math.abs(k)**5),.5)+wr(x,y)*(1-k*k);
  // the crotch is a fold, not an edge: the cloth rolls under along a soft curve
  const low=(k,v)=>kind==='trunk'?0:(-.42*(1-k*k)+.2*Math.abs(k)**14)*sm(.74,1,v),roll=v=>kind==='trunk'||v<.93?1:Math.sqrt(Math.max(0,1-((v-.93)/.07)**2));
  const F=(u,v)=>{const k=(u-.5)*2,h=hw(v),x=k*h,y=dip(x)*(1-v)-B+.12-v*H+low(k,v);return[x,y,.02+(zf(x,y,k)+.1)*roll(v)-.1*roll(v)*Math.abs(k)**5,x/1.4,y/1.4]};
  const nm=rib(512,16);const m=cloth(color,{normalMap:nm,normalScale:new T.Vector2(.8,.8)});
  g.add(mesh(sheet(160,140,F),m));
  // waistband: inch and a half of elastic, art centred on the front
  const bn=canvasTex(256,256,(c,w,h)=>{const d=c.createImageData(w,h);for(let y=0;y<h;y++)for(let x=0;x<w;x++){const k=(y*w+x)*4,r=y/h*16*6.283,s=x/w*24*6.283;d.data[k]=128+34*Math.cos(s+(Math.floor(y/h*16)%2)*3.14);d.data[k+1]=128+72*Math.cos(r);d.data[k+2]=228;d.data[k+3]=255}c.putImageData(d,0,0)});bn.repeat.set(9,1.4);
  // the inside of the back waistband, seen above the front: the same elastic, plain, with a rolled top
  g.add(mesh(sheet(200,24,(u,v)=>{const x=(u-.5)*2*(W-.04),q=Math.max(0,1-(x/W)**2);return[x,.36*q-.1*Math.abs(x/W)**30-v*B,.02+(.05+.12*Math.sqrt(q))*Math.sqrt(Math.max(0,1-Math.max(0,1-v/.1)**2)),x/1.4,1-v]}),cloth(kind==='trunk'?'#141414':'#ffffff',{normalMap:bn,normalScale:new T.Vector2(.5,.5),roughness:.75})));
  g.add(mesh(sheet(260,14,(u,v)=>{const k=(u-.5)*2,x=k*(W+.02),y=dip(x)-v*B+(v-.5)*.2*Math.abs(k)**50;const pf=Math.pow(Math.max(0,1-Math.abs(k)**9),.5),e=Math.pow(Math.max(0,1-Math.abs(v*2-1)**8),.5);return[x,y,.06+(.5+.06*Math.sin(x*.9+.5)+.03*Math.sin(x*2.1))*pf*(.8+.2*e),.6+(x)/24,1-v]}),cloth('#ffffff',{map:bandMap,normalMap:bn,normalScale:new T.Vector2(.5,.5),roughness:.75})));
  if(kind!=='trunk')for(const s of[1,-1])g.add(mesh(sheet(120,8,(u,v)=>{const q=.2+u*.8,h=hw(q),dh=(hw(Math.min(1,q+.01))-hw(q-.01))/(.02*H),l=Math.hypot(1,dh),w=.42*v*sm(0,.16,u)+.001;const x=h-w/l,K=x/hw(Math.max(.2,q+w*dh/l/H)),y=dip(h)*(1-q)-B+.12-q*H+low(K,q)-w*dh/l;return[s*x,y-.03*sm(.96,1,q),.02+(.03+zf(s*x,y,K)+.1-.1*Math.abs(K)**5+.05*Math.sqrt(Math.max(0,1-(2*v-1)**4)))*roll(q),u*9,v]}),cloth(trim||color,{normalMap:bn})));
  else{g.add(mesh(sheet(8,80,(u,v)=>{const y=-1.6-v*9,x=-1.5+1.35*Math.sin(v*2)+u*.28,k=x/W;return[x,y,.03+zf(x,y,k)+.035*Math.sin(u*Math.PI),u,v*9]}),m));g.add(mesh(sheet(8,80,(u,v)=>{const y=-1.6-v*9,x=1.5-1.35*Math.sin(v*2)-u*.28,k=x/W;return[x,y,.03+zf(x,y,k)+.035*Math.sin(u*Math.PI),u,v*9]}),m))}
  return g}
export function tag(front,w,h,o={}){const g=new T.Group(),r=.12,s=new T.Shape(),x=w/2,y=h/2;s.moveTo(-x+r,-y);s.lineTo(x-r,-y);s.absarc(x-r,-y+r,r,-Math.PI/2,0);s.lineTo(x,y-r);s.absarc(x-r,y-r,r,0,Math.PI/2);s.lineTo(-x+r,y);s.absarc(-x+r,y-r,r,Math.PI/2,Math.PI);s.lineTo(-x,-y+r);s.absarc(-x+r,-y+r,r,Math.PI,Math.PI*1.5);
  const hole=new T.Path();hole.absarc(0,y-.24,.075,0,Math.PI*2,true);s.holes.push(hole);
  const e=mesh(new T.ExtrudeGeometry(s,{depth:.05,bevelEnabled:true,bevelSize:.008,bevelThickness:.008,bevelSegments:2,curveSegments:24}),card(null,{color:o.edge||'#f4f3f0'}));g.add(e);
  const f=new T.ShapeGeometry(s,24),p=f.attributes.position,u=f.attributes.uv;for(let i=0;i<p.count;i++)u.setXY(i,p.getX(i)/w+.5,p.getY(i)/h+.5);const q=mesh(f,card(front,{roughness:.5}));q.position.z=.0605;g.add(q);return g}
export function cord(pts,r=.035,color='#f4f4f2'){const c=new T.CatmullRomCurve3(pts.map(p=>V(...p)),false,'centripetal');return mesh(new T.TubeGeometry(c,260,r,10),new T.MeshStandardMaterial({color,roughness:.8}))}
export function linen(color,W,H,amp=.35,seed=1){const nm=rib(512,16);return mesh(sheet(220,180,(u,v)=>{const x=(u-.5)*W,y=(v-.5)*H,r=x*.8+y*.35;const z=amp*(.6*Math.sin(r*.55+seed)+.32*Math.sin(x*.3-y*.8+seed*2)+.12*Math.abs(Math.sin(r*.9+Math.sin(y*.5)*1.2)));return[x,y,z-amp*1.1,x/1.6,y/1.6]}),cloth(color,{normalMap:nm}))}
