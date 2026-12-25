// Classic briefs lying flat, seen from above: one height field for the cloth, so panel, leg trim, stitches and waistband all
// sit on the same folds. The seat shows through the leg openings, as it does on the real pair.
import * as T from 'three';
import {tex,canvasTex,mesh,sheet,cloth,V} from './kit.js';
import {sm,lerp,field,ribbed,elastic,woven,threads} from './cloth.js';
const W=5.85,B=1.25,END=-8.85,dip=x=>-.5*(1-(x/W)**2);
// measured off the classic brief as sold, laid flat (11.7 in across), then 15% taller: the front scoops in high and narrow, the seat shows behind it
const FRONT=[[5.85,-2.84],[5.2,-2.86],[4.3,-2.92],[3.4,-3.04],[2.6,-3.32],[1.95,-3.86],[1.5,-4.65],[1.2,-5.6],[1.05,-6.6],[1.06,-7.6],[1.2,END]],BACK=[[5.85,-3.1],[5.35,-3.62],[4.7,-4.3],[3.9,-5.3],[3.05,-6.45],[2.2,-7.6],[1.42,END]];
function outline(back){const P=[],C=back?BACK:FRONT,y0=C[0][1];for(let i=0;i<40;i++)P.push([W-.02+.05*Math.sin(i/40*2),lerp(-.6,y0,i/40)]);
  const c=new T.CatmullRomCurve3(C.map(q=>V(q[0]+.03*(q===C[0]),q[1],0)),false,'centripetal');for(const q of c.getSpacedPoints(160))P.push([q.x,q.y]);
  let Q=P;for(let k=0;k<14;k++)Q=Q.map((p,i)=>i&&i<Q.length-1?[0,1].map(c=>(Q[i-1][c]+2*p[c]+Q[i+1][c])/4):p);
  const L=[0];for(let i=1;i<Q.length;i++)L.push(L[i-1]+Math.hypot(Q[i][0]-Q[i-1][0],Q[i][1]-Q[i-1][1]));const len=L.at(-1);
  const at=t=>{const s=Math.min(1,Math.max(0,t))*len;let i=1;while(i<L.length-1&&L[i]<s)i++;const f=(s-L[i-1])/(L[i]-L[i-1]||1);return[lerp(Q[i-1][0],Q[i][0],f),lerp(Q[i-1][1],Q[i][1],f)]};
  const norm=t=>{const a=at(t-.012),b=at(t+.012),l=Math.hypot(b[0]-a[0],b[1]-a[1]);return[(b[1]-a[1])/l,-(b[0]-a[0])/l]};   // points into the cloth
  let hip=0;while(L[hip]<len&&Q[hip][1]>y0+.05)hip++;
  const dist=(x,y)=>{x=Math.abs(x);let m=1e9,at_=0;for(let i=3;i<Q.length;i+=3){const a=Q[i-3],b=Q[i],e=b[0]-a[0],g=b[1]-a[1],t=Math.min(1,Math.max(0,((x-a[0])*e+(y-a[1])*g)/(e*e+g*g||1))),d=(a[0]+t*e-x)**2+(a[1]+t*g-y)**2;if(d<m){m=d;at_=lerp(L[i-3],L[i],t)}}return[Math.sqrt(m),at_]};
  return{at,norm,len,dist,t0:L[hip]/len}}
// how far the cloth stands up: a skin held down along its cut edges, free at waist and gusset, so it swells evenly with no ridge
function swell(half,hole,L){const h=.1,nx=126,ny=100,N=nx*ny,Z=new Float32Array(N),M=new Uint8Array(N),k=h*h/L/L;   // hole: the gap between the legs
  for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){const x=Math.abs((i-nx/2)*h),y=-j*h;M[j*nx+i]=x<half(y)&&x>=hole(y)?1:0}
  for(let t=0;t<1500;t++)for(let j=0;j<ny;j++)for(let i=1;i<nx-1;i++){const n=j*nx+i;if(!M[n])continue;const u=j?Z[n-nx]:Z[n+nx],d=j<ny-1?Z[n+nx]:Z[n-nx];Z[n]=(Z[n-1]+Z[n+1]+u+d+k)/(4+k)}
  const at=(i,j)=>Z[Math.min(ny-1,Math.max(0,j))*nx+Math.min(nx-1,Math.max(0,i))],w=t=>[(1-t)**3/6,(3*t**3-6*t*t+4)/6,(-3*t**3+3*t*t+3*t+1)/6,t**3/6];
  return(x,y)=>{const a=x/h+nx/2,b=-y/h,i=Math.floor(a),j=Math.floor(b),p=w(a-i),q=w(b-j);let z=0;for(let m=0;m<4;m++)for(let n=0;n<4;n++)z+=p[n]*q[m]*at(i+n-1,j+m-1);return z}}
// long soft folds: from, to, width, height, bow. Cloth pulls from the hips to the gusset and slackens in the middle
const FOLDS=[[-5.4,-2.3,-1.2,-3.0,.42,.07,.22],[-4.5,-3.0,-.9,-4.3,.3,.062,.22],[-3.0,-4.3,-.9,-5.0,.22,.035,.1],[5.4,-2.2,1.6,-2.75,.44,.075,-.2],[4.5,-3.0,1.0,-4.2,.32,.07,-.25],[3.0,-4.2,.7,-5.3,.22,.04,-.12],[-2.6,-1.5,-2.2,-2.7,.32,.03,.08],[2.9,-1.5,2.5,-2.6,.3,.035,-.08],[-1.0,-7.5,-.75,-5.7,.17,.035,.04],[.85,-7.5,.6,-5.9,.18,.032,-.04]];
function surface(O,back){const f=field(back?51:23),g=field(back?8:91),hw=y=>{if(y>-.6)return W;for(let i=1;i<=400;i++){const e=O.at(i/400);if(e[1]<=y)return e[0]}return O.at(1)[0]},lift=swell(hw,()=>0,1.5),soft=swell(hw,()=>0,.5);
  return(x,y)=>{const[d,s]=O.dist(x,y),in_=soft(x,y);let z=(back?.035:.13)+(back?.05:.17)*in_+(back?.1:1.05)*lift(x,y)+(back?.03:.055)*f(x*.42+3,y*.42)*in_+.012*g(x*1.3,y*1.1);
    if(!back)for(const[x0,y0,x1,y1,w,a,b]of FOLDS){const Y0=y0*1.14,dx=x1-x0,dy=(y1-y0)*1.14,l=Math.hypot(dx,dy),t=((x-x0)*dx+(y-Y0)*dy)/l/l;if(t<-.3||t>1.3)continue;let v=(-(x-x0)*dy+(y-Y0)*dx)/l-b*Math.sin(Math.PI*Math.min(1,Math.max(0,t)));const q=w*(.65+.7*Math.max(0,t));z+=a*Math.exp(-((v/(v>0?q*.85:q*1.3))**2))*sm(-.15,.25,t)*(1-sm(.5,1.2,t))}
    // eased onto the elastic: small uneven gathers that die out within the first inch
    const sd=x<0?40:0,leg=sm(O.t0,O.t0+.1,s/O.len);z+=(back?.5:1)*leg*.015*(.45+.55*g(s*.8+sd,2))*Math.sin(s*7+3*f(s*1.1+sd,5))*Math.exp(-(((d-.36)/.42)**2));
    const u=dip(Math.max(-W,Math.min(W,x)))-B-y;if(u>-.1)z+=.016*Math.sin(x*8+3*f(x*1.3,7))*(.5+.5*g(x*.9,4))*Math.exp(-u/.5);
    return z}}
const sag=(x,y)=>y-.13*sm(-6.2,END,y)*Math.max(0,1-(x/1.42)**2);
// Handled, then laid down again: the whole pair slackens a little, so no edge runs dead straight and the two sides differ.
// Elastic draws the cloth into uneven puckers, and a few creases pull from the hips toward the gusset. Every part moves by the same field.
function settle(G,o={}){const a=field(131),b=field(137),c=field(149),d=field(151),e=field(163),leg=o.leg||0,amt=o.amt??1;
    const F=(x,y)=>{const u=dip(Math.max(-W,Math.min(W,x)))-B-y;
    let z=.10*a(x*.45+2,y*.4)+.035*b(x*1.1,y*1.0+5);
    const px=x+.35*c(x*.6,y*.8+3),puck=Math.sin(px*5.2+2.6*d(x*.55,1.5))*.6+.4*Math.sin(px*9.1+3*e(x*.8,4));   // under the band, and faintly in it
    z+=.066*puck*(.35+.65*(.5+.5*b(x*.7,11)))*(u<0?.32*sm(-B,-.1,u)+.1:Math.exp(-u/.95));
    // soft pulls: broad on one side, a little tighter on the other, bent by the noise so none is a ruled line
    const side=q=>{const wx=q*x+.5*c(x*.45+3,y*.45),wy=y+.45*e(x*.4,y*.4+6),ang=leg?.34:.5,cv=wx*Math.sin(ang)-(wy+2)*Math.cos(ang),cu=wx*Math.cos(ang)+(wy+2)*Math.sin(ang),n1=d(cu*.2+q*3.3+9,cv*.75);
      return(leg?.14:.11)*n1*Math.abs(n1)**.3+(leg?.06:.05)*e(cu*.26+q*7.1+9,cv*1.35)},right=sm(-1.6,1.6,x);
    z+=sm(.1,1.1,u)*(leg?1:sm(-7.2,-5.6,y))*(side(1)*right+side(-1)*(1-right));
    if(leg)z+=.05*Math.sin(px*2.6+2*a(x*.5,8))*sm(-6.6,-9.2,y);   // the hem lifts and falls
    return z*amt};
  const X=(x,y)=>[.13*a(x*.22+5,y*.24)+.04*b(x*.6,y*.65)+.008*d(x*2.1,y*2.1)-.0035*(y+4.5)**2,.11*c(x*.24,y*.22+4)+.022*e(x*.6,y*.7)];
  const seen=new Set();G.traverse(m=>{if(!m.isMesh||seen.has(m.geometry))return;seen.add(m.geometry);const p=m.geometry.attributes.position;
    for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),z=p.getZ(i),[dx,dy]=X(x,y);p.setXYZ(i,x+dx*amt,y+dy*amt,Math.max(z*.5,z+(F(x,y)+.03)*sm(.02,.3,z)))}
    p.needsUpdate=true;m.geometry.computeVertexNormals()});return G}
export async function brief(color='#f6f5f2',o={}){const G=new T.Group(),R=ribbed();
  const kn=(n,e={})=>cloth(color,{normalMap:R.normalMap,map:R.map,normalScale:new T.Vector2(n,n),roughness:1,sheen:.35,sheenRoughness:.6,sheenColor:new T.Color(o.dark?'#8c8c8e':'#ffffff'),...e});
  const body=kn(.6),trim=kn(.24,{map:null,color:new T.Color(color).multiplyScalar(.95)}),w1=field(61),S={};
  for(const back of[true,false]){const O=outline(back),H=surface(O,back),z0=back?.0:.05,nu=back?120:300,nv=back?120:320;S[back]=H;
    G.add(mesh(sheet(nu,nv+6,(a,b)=>{const t=b*(nv+6)/nv,q=Math.min(1,t),[ex,ey]=O.at(q),u=a*2-1,r=Math.max(0,t-1)*nv/6*1.5708,x=u*(ex*.995-.07*(1-Math.cos(r)));
      let y=ey+dip(u*W)*(1-sm(-.6,-2.8,ey)),z=H(x,y);z-=.03*Math.exp(-((O.dist(x,y)[0]/.2)**2));
      const gx=x+.05*w1(x*.7,y*.5)+.18*(z-.3)*Math.sign(x||1)*0,X=[x,sag(x,y)-.17*Math.sin(r),lerp(z0,z,Math.cos(r))];return[...X,gx/1.5,(y-.1*r)/1.5]}),body));
    // leg trim: one narrow folded strip of the same knit, ribs across it
    const w=.29,n=520,st=[];for(const s of[1,-1]){const P=(t,k)=>{const q=Math.min(1,t),[ex,ey]=O.at(q),[nx,ny]=O.norm(q),d=(1-k)*w,x=ex+nx*d,y=ey+ny*d,r=Math.max(0,t-1)/.02*1.5708;
        const ro=Math.sqrt(Math.max(0,1-Math.max(0,(k-.62)/.38)**2)),lip=Math.sqrt(Math.min(1,k/.26+.01)),top=H(s*x,y)+.03*lip*(1-.6*sm(.94,1,t));const z=lerp(z0+.01,top,ro);return V(s*(x-.07*(1-Math.cos(Math.min(1.5708,r)))),sag(x,y)-.172*Math.sin(r),lerp(z0,z,Math.cos(Math.min(1.5708,r))))};
      const t0=O.t0-.01;G.add(mesh(sheet(n,18,(a,b)=>{const t=lerp(t0,1.02,a),p=P(t,b);return[p.x,p.y,p.z,t*O.len/1.5,b*w/1.5]}),trim));
      const m=Math.round((1-t0)*O.len/.105);for(const k of[.12,.36])for(let i=0;i<m;i++){const a=P(lerp(t0,1,(i+.12)/m),k),b=P(lerp(t0,1,(i+.8)/m),k);a.z+=.006;b.z+=.006;st.push([a,b,.0075])}}
    if(!back){const gy=x=>-5.3+.2*x*x;for(const e of[0,.09])for(let i=0;i<20;i++){const x=lerp(-.93,.93,i/20),b=x+.066;st.push([V(x,sag(x,gy(x)-e),H(x,gy(x)-e)+.006),V(b,sag(b,gy(b)-e),H(b,gy(b)-e)+.006),.0075])}}
    G.add(threads(st,o.dark?'#3c3c3e':'#e6e4df'))}
  await waistband(G,S[false],o);return o.worn?settle(G):G}
async function waistband(G,H,o){const cl=x=>Math.max(-W,Math.min(W,x)),f=field(77);
  // waistband: soft woven elastic lying on the cloth, the logo a smoother yarn in the same white
  const nm=await woven(210),col0=(await tex('woven',4800)).image,re=(await tex('woven-relief',4800)).image;
  const col=canvasTex(col0.width,col0.height,(c,w,h)=>{c.drawImage(col0,0,0);const d=c.getImageData(0,0,w,h),r=re.getContext('2d').getImageData(0,0,w,h).data;for(let i=0;i<w*h;i++){const k=i*4,y=(i/w|0)/h,v=(.955+.045*r[k]/255)*(1-.04*(.5+.5*Math.cos(y*30*6.283))*(1-r[k]/255));for(let c=0;c<3;c++)d.data[k+c]*=v}c.putImageData(d,0,0)},1);
  const by=(x,v)=>dip(x)-v*B+.018*f(x*.8,9),bz=(x,v)=>{const y=dip(x)-v*B;return H(x*.985,Math.min(y,-.62-.2*(1-v)))-.02+.02*f(x*.6,v+3)};
  const el=elastic();el.repeat.set(14,4);
  G.add(mesh(sheet(220,20,(u,v)=>{const x=(u*2-1)*(W-.04),q=Math.max(0,1-(x/W)**2);return[x,.05+.2*q-v*B+.03*f(x*.5,1),.03+.09*Math.sqrt(q)*Math.sqrt(Math.max(.02,1-Math.max(0,1-v/.07)**2)),x/1.2,1-v]}),new T.MeshPhysicalMaterial({color:'#eceae5',normalMap:el,normalScale:new T.Vector2(.35,.35),roughness:.9,side:T.DoubleSide})));
  G.add(mesh(sheet(460,34,(u,v)=>{const k=u*2-1,x=k*(W+.015),e=Math.pow(Math.max(0,1-Math.abs(v*2-1)**22),.5),s=Math.pow(Math.max(0,1-Math.abs(k)**60),.5);return[x,by(cl(x),v),lerp(.03,bz(cl(x),v)+.055*e,s),(o.shift??.4583)+x/24,1-v]}),new T.MeshPhysicalMaterial({map:col,normalMap:nm,normalScale:new T.Vector2(o.worn?.62:.75,o.worn?.62:.75),roughness:.85,sheen:.25,sheenRoughness:.6,sheenColor:new T.Color('#fff'),side:T.DoubleSide})));
  const st=[];for(const q of[.87,.94])for(let i=0;i<112;i++){const x=(i/112*2-1)*(W-.08),b=x+.07;st.push([V(x,by(x,q),bz(x,q)+.06),V(b,by(b,q),bz(b,q)+.06),.0075])}G.add(threads(st,'#e6e4df'));
}

// ---------- boxer briefs: two legs from one front, a contour pouch between two curved seams, turned hems ----------
const HEM=-9.3,FORK=-7.0,TF=[[-5.5,-2.4,-1.9,-4.2,.42,.075,.2],[-5.3,-4.4,-1.7,-5.9,.36,.075,.2],[-4.6,-7.9,-1.6,-6.7,.34,.06,-.15],[5.6,-2.2,2.0,-3.7,.44,.08,-.2],[5.5,-4.1,1.8,-5.6,.38,.085,-.22],[5.2,-6.3,1.5,-6.6,.36,.07,-.2],[4.7,-8.3,2.0,-7.1,.3,.055,.12],[3.6,-1.5,3.0,-2.9,.3,.035,-.08],[-3.4,-1.5,-2.9,-2.8,.3,.035,.08]];
export async function boxer(color='#2d2d2e',o={}){const G=new T.Group(),R=ribbed(),f=field(37),g=field(83),w1=field(19);
  const mat=cloth(color,{normalMap:R.normalMap,map:R.map,normalScale:new T.Vector2(.75,.75),roughness:1,sheen:.5,sheenRoughness:.5,sheenColor:new T.Color('#8c8c8e')});
  const outer=y=>W+.02-.08*sm(-3.6,-1.2,y)+.42*sm(-1.5,-8.5,y)-.05*Math.sin(Math.max(0,-y-2)*.55),inner=y=>.62*Math.pow(Math.max(0,(FORK-y)/(FORK-HEM)),.72);
  const seam=y=>{const t=Math.min(1,Math.max(0,(-1.4-y)/(-1.4-FORK)));return lerp(1.75,.12,t**2.3)+.42*Math.sin(Math.PI*t)};
  const lift=swell(y=>outer(Math.min(-.6,y)),y=>y<FORK?inner(y):0,1.5);
  const H=(x,y)=>{const a=Math.abs(x),s=x<0?40:0,d=Math.min(Math.max(0,outer(y)-a),y<FORK+.6?lerp(9,Math.max(0,a-inner(y)),sm(FORK+.6,FORK-.3,y)):9),in_=1-Math.exp(-d/.7);
    let z=.12+.17*in_+.85*lift(x,y)+.06*f(x*.4+3,y*.4)*in_+.012*g(x*1.3,y*1.1);
    for(const[x0,y0,x1,y1,w,k,b]of TF){const dx=x1-x0,dy=y1-y0,l=Math.hypot(dx,dy),t=((x-x0)*dx+(y-y0)*dy)/l/l;if(t<-.3||t>1.3)continue;const v=(-(x-x0)*dy+(y-y0)*dx)/l-b*Math.sin(Math.PI*Math.min(1,Math.max(0,t))),q=w*(.65+.7*Math.max(0,t));z+=k*in_*Math.exp(-((v/(v>0?q*.85:q*1.3))**2))*sm(-.15,.25,t)*(1-sm(.5,1.2,t))}
    if(y>FORK-.1){const e=a-seam(y),up=sm(FORK-.1,FORK+.8,y)*sm(-1.6,-2.1,y);z+=up*(.05*sm(.25,-.7,e)-.028*Math.exp(-((e/.055)**2))+.012*Math.exp(-(((e-.13)/.1)**2)))+.01*up*Math.sin(y*8+3*f(y*1.2,s))*Math.exp(-((e/.35)**2))}
    const u=dip(Math.max(-W,Math.min(W,x)))-B-y;if(u>-.1)z+=.018*Math.sin(x*8+3*f(x*1.3,7))*(.5+.5*g(x*.9,4))*Math.exp(-u/.5);
    const h=y-HEM;z+=.022*sm(.72,.64,h)+.008*Math.sin(x*6+3*f(x*1.1,s))*Math.exp(-(((h-.66)/.3)**2));return z};
  const nv=330,st=[],lay=(x,y)=>y+.05*Math.sin(x*1.1+.6)*sm(-5,HEM,y);
  for(const s of[1,-1])G.add(mesh(sheet(170,nv+6,(a,b)=>{const t=b*(nv+6)/nv,q=Math.min(1,t),r=Math.max(0,t-1)*nv/6*1.5708,k=a*1.04-.02,y0=lerp(-.6,HEM,q),A=inner(y0),C=outer(y0),kk=Math.min(1,Math.max(0,k)),x=s*lerp(A,C,kk),y=y0+dip(x)*(1-sm(0,.4,q));let z=H(x,y);
      const eo=sm(.965,1,a),ei=y0<FORK?1-sm(0,.03,a):0,e=Math.max(eo,ei);z=lerp(z,.03,1-Math.sqrt(Math.max(0,1-e*e)));z=lerp(.03,z,Math.cos(r));return[x,lay(x,y)-.12*Math.sin(r),z,(x+.05*w1(x*.7,y*.5))/1.5,(y-.1*r)/1.5]}),mat));
  const run=(p,L)=>{const n=Math.round(L/.105);for(let i=0;i<n;i++){const a=p((i+.12)/n),b=p((i+.8)/n);st.push([V(a[0],lay(...a),H(...a)+.007),V(b[0],lay(...b),H(...b)+.007),.0085])}};
  for(const s of[1,-1]){for(const d of[.09,.19])run(t=>{const y=lerp(-1.5,FORK+.15,t);return[s*(seam(y)+d),y]},6);
    for(const h of[.58,.67])run(t=>[s*lerp(inner(HEM+h)+.12,outer(HEM+h)-.14,t),HEM+h],5.4)}
  G.add(threads(st,o.thread||'#404042'));await waistband(G,H,o);return o.worn?settle(G,{leg:1}):G}
