// Briefs and trunks as sewn cloth: a panel cut slightly larger than the shape it lies in, settled by a small
// simulation so the folds come from the fabric, then a woven waistband, bound legs and stitching on top.
import * as T from 'three';
import {tex,canvasTex,mesh,geo,sheet,cloth,V} from './kit.js';
export const sm=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)},lerp=(a,b,t)=>a+(b-a)*t;
const rng=s=>()=>(s=(s*16807)%2147483647)/2147483647;
// smooth value noise in inches
export function field(seed){const r=rng(seed),G=Float32Array.from({length:4096},r);const g=(i,j)=>G[((i&63)*64+(j&63))];return(x,y)=>{x+=40;y+=40;const i=Math.floor(x),j=Math.floor(y),a=sm(0,1,x-i),b=sm(0,1,y-j);return lerp(lerp(g(i,j),g(i+1,j),a),lerp(g(i,j+1),g(i+1,j+1),a),b)*2-1}}
// outline of the right half, waist to crotch: side seam, then the leg opening
const W=6,B=1.3,dip=x=>-.62*(1-(x/W)**2);
function outline(kind){const P=[];const bez=(p,n)=>{for(let i=0;i<=n;i++){const t=i/n,a=1-t;P.push([0,1].map(k=>a*a*a*p[0][k]+3*a*a*t*p[1][k]+3*a*t*t*p[2][k]+t*t*t*p[3][k]))}};
  if(kind==='trunk')for(let i=0;i<=60;i++)P.push([W-.03+.5*i/60,-.55-8.7*i/60]);
  else{const b=kind==='back';for(let i=0;i<30;i++)P.push([W-.04-.1*i/30,-.55-1.8*i/30]);bez([[W-.14,-2.35],[b?4.7:4.2,b?-4.1:-3.7],[b?2.45:1.95,-5.7],[1.55,-8.7]],90)}
  let Q=P;for(let k=0;k<26;k++)Q=Q.map((p,i)=>i&&i<Q.length-1?[(Q[i-1][0]+2*p[0]+Q[i+1][0])/4,(Q[i-1][1]+2*p[1]+Q[i+1][1])/4]:p);
  const L=[0];for(let i=1;i<Q.length;i++)L.push(L[i-1]+Math.hypot(Q[i][0]-Q[i-1][0],Q[i][1]-Q[i-1][1]));
  return t=>{const s=t*L.at(-1);let i=1;while(i<L.length-1&&L[i]<s)i++;const f=(s-L[i-1])/(L[i]-L[i-1]||1);const r=kind==='trunk'?0:Math.max(0,(t-.965)/.035);return[lerp(Q[i-1][0],Q[i][0],f)-.16*r*r,lerp(Q[i-1][1],Q[i][1],f)]}}
function panel(kind,o){const E=outline(kind),nu=kind==='back'?80:150,nv=kind==='back'?90:170,N=(nu+1)*(nv+1),id=(i,j)=>j*(nu+1)+i;
  const X=new Float32Array(N*3),R=new Float32Array(N*2),f1=field(o.seed),f2=field(o.seed+7);
  for(let j=0;j<=nv;j++){const t=j/nv,[ex,ey]=E(t);for(let i=0;i<=nu;i++){const u=i/nu*2-1,k=id(i,j),c=1-u*u;const x=u*ex,y=ey+lerp(-.62,kind==='trunk'?0:-.3,sm(0,1,t))*c;
    R[k*2]=x;R[k*2+1]=y;X[k*3]=x;X[k*3+1]=y;const pil=o.h*Math.pow(Math.max(0,1-Math.abs(u)**4),.6)*(kind==='trunk'?1:1-.35*sm(.8,1,t));X[k*3+2]=o.z+pil+.24*f1(x*.55+y*.3,y*.55-x*.25)+.03*f2(x*1.5,y*1.1)}}
  // slack: more cloth where elastic gathers it, along the legs and under the band
  const slack=(k)=>{const x=R[k*2],y=R[k*2+1],e=1-Math.abs((k%(nu+1))/nu*2-1),t=((k/(nu+1))|0)/nv;return o.slack*(.35+1.0*Math.exp(-e*7)*sm(.15,.35,t)+.7*Math.exp(-t*6)+1.5*Math.max(0,f1(x*.33+9,y*.33)))};
  const C=[];const add=(a,b,w)=>{const d=Math.hypot(R[a*2]-R[b*2],R[a*2+1]-R[b*2+1]);C.push(a,b,d*(1+(slack(a)+slack(b))/2*w))};
  for(let j=0;j<=nv;j++)for(let i=0;i<=nu;i++){const k=id(i,j);if(i<nu)add(k,id(i+1,j),1);if(j<nv)add(k,id(i,j+1),.9);if(i<nu&&j<nv){add(k,id(i+1,j+1),.6);add(id(i+1,j),id(i,j+1),.6)}}
  const S=9,Bn=[];for(let j=0;j<=nv;j++)for(let i=0;i<=nu;i++){if(i+2*S<=nu)Bn.push(id(i,j),id(i+S,j),id(i+2*S,j));if(j+2*S<=nv)Bn.push(id(i,j),id(i,j+S),id(i,j+2*S))}
  const Z0=Float32Array.from({length:N},(_,k)=>X[k*3+2]);
  for(let it=0;it<o.it;it++){
    for(let c=0;c<C.length;c+=3){const a=C[c]*3,b=C[c+1]*3,dx=X[b]-X[a],dy=X[b+1]-X[a+1],dz=X[b+2]-X[a+2],l=Math.sqrt(dx*dx+dy*dy+dz*dz)||1e-6,q=(l-C[c+2])/l*.46;X[a]+=dx*q;X[a+1]+=dy*q;X[a+2]+=dz*q;X[b]-=dx*q;X[b+1]-=dy*q;X[b+2]-=dz*q}
    const kb=it>o.it*.8?.12:.07;for(let c=0;c<Bn.length;c+=3){const a=Bn[c]*3+2,m=Bn[c+1]*3+2,b=Bn[c+2]*3+2,q=((X[a]+X[b])/2-X[m])*kb;X[m]+=q;X[a]-=q/2;X[b]-=q/2}
    for(let j=0;j<=nv;j++)for(let i=0;i<=nu;i++){const k=id(i,j),q=k*3,ed=i===0||i===nu,tp=j===0||j===nv;const w=ed||tp?.5:.012+(kind==='trunk'?0:.3*(1-sm(.1,.3,1-Math.abs(i/nu*2-1)))*sm(.12,.22,j/nv));X[q]+=(R[k*2]-X[q])*w;X[q+1]+=(R[k*2+1]-X[q+1])*w;X[q+2]-=.0012;X[q+2]+=(Z0[k]-X[q+2])*(ed||tp?.3:.0025);if(X[q+2]<o.z)X[q+2]=o.z}}
  for(let r=0;r<2;r++){const Y=X.slice();for(let j=1;j<nv;j++)for(let i=1;i<nu;i++){const k=id(i,j)*3+2;X[k]=(Y[k]*4+Y[k-3]+Y[k+3]+Y[k-(nu+1)*3]+Y[k+(nu+1)*3])/8}}
  // stitched into the leg binding: an even run from the open cloth out to the edge
  if(kind!=='trunk'){const m=Math.round(nu*.13);for(const e of[0,1]){const c=i=>e?nu-i:i;for(let j=0;j<=nv;j++){const q=id(c(m),j)*3,r=id(c(0),j)*3,g=sm(.13,.24,j/nv);for(let i=1;i<m;i++){const k=id(c(i),j)*3,t=i/m;for(let d=0;d<3;d++)X[k+d]=lerp(X[k+d],lerp(X[r+d],X[q+d],d===2?Math.sin(t*1.5708):t),g)}}}
    for(let r=0;r<12;r++)for(let j=Math.round(nv*.2);j<nv-1;j++)for(const e of[0,1])for(let i=0;i<=m;i++){const k=id(e?nu-i:i,j)*3+2;X[k]=(X[k-(nu+1)*3]+2*X[k]+X[k+(nu+1)*3])/4}}
  // sewn under the band: the cloth lies beneath it and comes up to full height just below
  if(o.under)for(let k=0;k<N;k++){const x=X[k*3],d=dip(x)-B+.1-X[k*3+1],top=o.under(Math.max(-W,Math.min(W,x)));if(X[k*3+2]>top)X[k*3+2]=lerp(top,X[k*3+2],sm(-.02,.55,d))}
  const at=(u,t)=>{const a=Math.min(nu-1e-4,Math.max(0,(u+1)/2*nu)),b=Math.min(nv-1e-4,Math.max(0,t*nv)),i=a|0,j=b|0,p=a-i,q=b-j,o3=[];for(let c=0;c<3;c++)o3.push(lerp(lerp(X[id(i,j)*3+c],X[id(i+1,j)*3+c],p),lerp(X[id(i,j+1)*3+c],X[id(i+1,j+1)*3+c],p),q));return o3};
  return{at,E,nu,nv}}
// ---------- cloth surfaces ----------
let ribs;export function ribbed(){if(ribs)return ribs;const n=1024,q=18,r=rng(5),J=Float32Array.from({length:n*n},r);
  const px=(f,srgb)=>canvasTex(n,n,c=>{const d=c.createImageData(n,n);for(let y=0;y<n;y++)for(let x=0;x<n;x++){const k=y*n+x,v=f(x,y,J[k]);d.data[k*4]=v[0];d.data[k*4+1]=v[1];d.data[k*4+2]=v[2];d.data[k*4+3]=255}c.putImageData(d,0,0)},srgb);
  // a 1x1 rib: round wales, a narrow groove, and the v of every knit stitch on the wale
  const W_=(x,y)=>{const u=x/n*q%1,c=Math.abs(u-.5)*2,row=(y/n*q*1.9+c*.55)%1;return[u,c,row]};
  const nm=px((x,y,j)=>{const[u,c,w]=W_(x,y),s=Math.sin((u-.5)*3.1416),g=Math.sign(u-.5)*c**5;return[128+(s*.35+g*.5)*105+(j-.5)*26,128+Math.sin(w*6.283)*30*(1-c*c)+(j-.5)*26,220]});
  const col=px((x,y,j)=>{const[u,c,w]=W_(x,y);const v=255*(1-.16*c**6-.03*(1-Math.sin(w*3.1416))*(1-c)-.03*j);return[v,v,v*.995]},1);
  return ribs={normalMap:nm,map:col}}
export const elastic=()=>canvasTex(256,256,(c,w,h)=>{const d=c.createImageData(w,h);for(let y=0;y<h;y++)for(let x=0;x<w;x++){const k=(y*w+x)*4,a=y/h*8*6.283,s=x/w*16*6.283+(Math.floor(y/h*8)%2)*3.1416;d.data[k]=128+30*Math.cos(s);d.data[k+1]=128+58*Math.cos(a);d.data[k+2]=225;d.data[k+3]=255}c.putImageData(d,0,0)});
export async function woven(up=330){const h=260,w=4800,m=await tex('woven-relief',w),src=m.image.getContext('2d').getImageData(0,0,m.image.width,m.image.height),sw=m.image.width,sh=m.image.height;
  let a=new Float32Array(sw*sh);for(let i=0;i<sw*sh;i++)a[i]=src.data[i*4]/255;
  for(let r=0;r<3;r++){const b=a.slice();for(let y=1;y<sh-1;y++)for(let x=1;x<sw-1;x++){const k=y*sw+x;a[k]=(b[k]*2+b[k-1]+b[k+1]+b[k-sw]+b[k+sw])/6}}
  const A=(x,y)=>a[Math.min(sh-1,Math.max(0,y))*sw+((x+sw)%sw)];
  return canvasTex(sw,sh,c=>{const d=c.createImageData(sw,sh);for(let y=0;y<sh;y++)for(let x=0;x<sw;x++){const k=y*sw+x,s=a[k],row=y/sh*30*6.283,cx=x/sw*24*22*6.283+(Math.floor(y/sh*30)%2)*3.1416;
    // plain ground is a horizontal weave, the letters float over it as a smoother, raised satin
    const gx=(A(x-1,y)-A(x+1,y))*up,gy=(A(x,y+1)-A(x,y-1))*up;d.data[k*4]=128+gx+(1-s)*20*Math.cos(cx);d.data[k*4+1]=128-gy*-1+(1-s)*46*Math.cos(row)+s*12*Math.cos(cx*.5);d.data[k*4+2]=215;d.data[k*4+3]=255}c.putImageData(d,0,0)})}
export function threads(list,color){const base=new T.IcosahedronGeometry(1,1),p=base.attributes.position,P=[],U=[],I=[];const q=new T.Quaternion(),m=new T.Matrix4(),v=new T.Vector3();let n=0;
  for(const[a,b,r]of list){const d=b.clone().sub(a),l=d.length();q.setFromUnitVectors(V(1,0,0),d.normalize());m.compose(a.clone().add(b).multiplyScalar(.5),q,V(l/2,r,r*.8));for(let i=0;i<p.count;i++){v.fromBufferAttribute(p,i).applyMatrix4(m);P.push(v.x,v.y,v.z);U.push(0,0);I.push(n++)}}
  return mesh(geo(P,U,I),new T.MeshStandardMaterial({color,roughness:.8}))}
export async function sewn(kind,color,o={}){const g=new T.Group(),dark=kind==='trunk',R=ribbed();
  const mat=cloth(color,{normalMap:R.normalMap,map:R.map,normalScale:new T.Vector2(.9,.9),roughness:.95}),plain=cloth(color,{roughness:.95,normalMap:R.normalMap,normalScale:new T.Vector2(.25,.25)});
  const uv=(x,y)=>[x/1.25,y/1.25];
  const build=(p,back)=>{const{at,E,nu,nv}=p,z0=back?.0:.03;
    g.add(mesh(sheet(nu+8,nv+6,(u,v)=>{let U=(u*(nu+8)-4)/nu*2-1,t=v*(nv+6)/nv;const oe=Math.max(0,Math.abs(U)-1)*nu/2/4,ov=Math.max(0,t-1)*nv/6,c=at(Math.max(-1,Math.min(1,U)),Math.min(1,t));const d=Math.max(oe,ov);const a=d*1.5708;c[2]=lerp(z0,c[2],Math.cos(a));if(oe>0)c[0]+=Math.sign(U)*.03*Math.sin(a);if(ov>0)c[1]-=.09*Math.sin(a);const q=uv(c[0],c[1]);return[c[0],c[1],c[2],q[0],q[1]]}),mat));
    if(kind==='trunk')return;
    // leg binding: a folded strip over the raw edge, gathered a little by its elastic
    const n=back?120:260,t0=.165,w=.4,f=field(31);const st=[];
    for(const s of[1,-1]){const P=(t,k)=>{const[ex,ey]=E(t),[ax,ay]=E(Math.min(1,t+.01)),[bx,by]=E(Math.max(0,t-.01)),sn=Math.abs(ay-by)/Math.hypot(ax-bx,ay-by),tp=sm(t0-.002,t0+.07,t),in_=(1-k)*w*lerp(.12,1,tp)/Math.max(.5,sn);const c=at(s*(1-in_/ex),t);const pk=.012*Math.sin(t*150+2*f(t*20,s))*(1-k*.4);return V(c[0]+s*.045*k*tp*(1-sm(.93,1,t)),c[1],c[2]+.022*tp+.03*Math.pow(Math.max(0,1-(2*k-1)**6),.5)+pk)};
      g.add(mesh(sheet(n,14,(u,v)=>{const ov=Math.max(0,u*1.05-1)/.05,t=lerp(t0,1,Math.min(1,u*1.05)),k=Math.min(1,v*1.25),r=Math.max(0,v*1.25-1)*4,c=P(t,k);if(r>0){c.z=lerp(z0,c.z,Math.cos(r*1.5708));c.x+=s*.035*Math.sin(r*1.5708)}if(ov>0){c.z=lerp(z0,c.z,Math.cos(ov*1.5708));c.y-=.09*Math.sin(ov*1.5708);c.x-=s*.1*(1-Math.cos(ov*1.5708))}return[c.x,c.y,c.z,u*8,v*.3]}),plain));
      if(!back)for(const k of[.12,.46]){const len=9,m=Math.round(len*11);for(let i=0;i<m;i++){const a=P(lerp(t0,1,(i+.1)/m),k),b=P(lerp(t0,1,(i+.82)/m),k);a.z+=.012;b.z+=.012;st.push([a,b,.011])}}}
    if(st.length)g.add(threads(st,o.thread||'#ffffff'))};
  if(kind!=='trunk')build(panel('back',{seed:19,z:.03,h:.1,slack:.006,it:30}),true);
  const fw=field(77);
  const bz=(x,v)=>{const k=x/W;return .09+(.27+.05*fw(x*.5,3)+.035*fw(x*1.1,v*1.2))*Math.pow(Math.max(0,1-Math.abs(k)**10),.5)},by=(x,v)=>dip(x)-v*B+.1+.012*fw(x*1.6,9);
  const F=panel(kind,{under:x=>bz(x,1)*.72-.05,seed:o.seed||4,z:.12,h:.3,slack:o.slack||.05,it:o.it||420});build(F,false);
  // waistband
  const col=await tex('woven',4800),nm=await woven(),el=elastic();el.repeat.set(16,4);
  // the back of the band, seen over the front: plain elastic with a turned edge
  g.add(mesh(sheet(220,20,(u,v)=>{const x=(u*2-1)*(W-.03),q=Math.max(0,1-(x/W)**2);return[x,.12+.3*q-v*B+.02*fw(x*.9,1),.03+(.05+.1*Math.sqrt(q))*Math.sqrt(Math.max(0,1-Math.max(0,1-v/.08)**2)),x/1.2,1-v]}),new T.MeshPhysicalMaterial({color:'#efeeeb',normalMap:el,normalScale:new T.Vector2(.5,.5),roughness:.75,side:T.DoubleSide})));
  g.add(mesh(sheet(420,26,(u,v)=>{const k=u*2-1,x=k*(W+.01),e=Math.pow(Math.max(0,1-Math.abs(v*2-1)**14),.5);return[x,by(Math.max(-W,Math.min(W,x)),v),.03+(bz(Math.max(-W,Math.min(W,x)),v)+.02)*(.72+.28*e)*Math.pow(Math.max(0,1-Math.abs(k)**40),.5),(o.shift||.4583)+x/24,1-v]}),new T.MeshPhysicalMaterial({map:col,normalMap:nm,normalScale:new T.Vector2(1,1),roughness:.62,side:T.DoubleSide})));
  // two rows of cover stitch hold the band to the cloth
  const st=[];for(const q of[.86,.94])for(let i=0;i<150;i++){const x=(i/149*2-1)*(W-.12),a=V(x,by(x,q),bz(x,q)+.055),b=V(x+.056,by(x+.056,q),bz(x+.056,q)+.055);st.push([a,b,.0095])}g.add(threads(st,'#ffffff'));
  return g}
