// The bodywear range one piece at a time, lying flat and seen from above. Patterns are measured off the garments as sold
// (about 1/34 inch to a unit, y down); every piece is cut from its outline over one height field, so seams, trims,
// stitches and elastics share the same folds. Each picture is 14.6 units square.
import * as T from 'three';
import * as K from './kit.js';
import {tex,canvasTex,mesh,geo,cloth,put,V} from './kit.js';
import {sm,lerp,field,ribbed,threads} from './cloth.js';
import {brief} from './brief.js';
const WHITE='#f6f5f2',BLACK='#2d2d2e',mir=P=>P.map(([x,y])=>[-x,y]).reverse(),half=P=>[...P,...mir(P).slice(1)];
function spline(P,n=14){const Q=[P[0].map((v,i)=>2*v-P[1][i]),...P,P.at(-1).map((v,i)=>2*v-P.at(-2)[i])],o=[];
  for(let i=1;i<Q.length-2;i++)for(let j=0;j<n;j++){const t=j/n,[a,b,c,d]=[Q[i-1],Q[i],Q[i+1],Q[i+2]];o.push([0,1].map(k=>.5*(2*b[k]+(c[k]-a[k])*t+(2*a[k]-5*b[k]+4*c[k]-d[k])*t*t+(3*b[k]-a[k]-3*c[k]+d[k])*t**3)))}
  return[...o,P.at(-1)]}
const near=(C,x,y,closed)=>{let m=1e9,q=0,s=0,L=0;for(let i=closed?0:1;i<C.length;i++){const a=C[(i||C.length)-1],b=C[i],e=b[0]-a[0],g=b[1]-a[1],l2=e*e+g*g||1e-9,t=Math.min(1,Math.max(0,((x-a[0])*e+(y-a[1])*g)/l2)),px=a[0]+t*e,py=a[1]+t*g,d=(px-x)**2+(py-y)**2;if(d<m){m=d;q=[px,py]}}return[Math.sqrt(m),q]};
const inside=(P,x,y)=>{let c=false;for(let i=0,j=P.length-1;i<P.length;j=i++){const[a,b]=P[i],[e,f]=P[j];if(b>y!==f>y&&x<(e-a)*(y-b)/(f-b)+a)c=!c}return c};
const sd=(P,x,y)=>{const d=near(P,x,y,1)[0];return inside(P,x,y)?d:-d};
const smooth=(C,n)=>{const L=[0];for(let i=1;i<C.length;i++)L.push(L[i-1]+Math.hypot(C[i][0]-C[i-1][0],C[i][1]-C[i-1][1]));const o=[];let i=1;for(let j=0;j<=n;j++){const s=j/n*L.at(-1);while(i<L.length-1&&L[i]<s)i++;const f=(s-L[i-1])/(L[i]-L[i-1]||1);o.push([lerp(C[i-1][0],C[i][0],f),lerp(C[i-1][1],C[i][1],f)])}
  return{P:o,len:L.at(-1),N:o.map((_,j)=>{const a=o[Math.max(0,j-3)],b=o[Math.min(n,j+3)],l=Math.hypot(b[0]-a[0],b[1]-a[1])||1;return[(b[1]-a[1])/l,-(b[0]-a[0])/l]})}};
const fabric=(color,o={})=>{const R=ribbed(),dark=o.dark;return cloth(color,{normalMap:o.normal||R.normalMap,map:o.map||(o.plain?null:R.map),normalScale:new T.Vector2(o.n??.6,o.n??.6),roughness:1,sheen:dark?.5:.35,sheenRoughness:.55,sheenColor:new T.Color(dark?'#8c8c8e':'#ffffff')})};
class Garment{
  constructor(ext,cy,seed=1){this.k=11.7/ext;this.cy=cy;this.g=new T.Group();this.seed=seed;this.st=[];this.f=field(seed+20);this.f2=field(seed+60)}
  at(x,y,z){return V(x*this.k,(this.cy-y)*this.k,z*this.k)}
  // cloth height over an outline: a soft fill, slow unevenness, long folds, and grooves where pieces are joined
  height(P,o={}){this.o=o;const{f,f2,k}=this,S=(o.seams||[]).map(c=>c.filter((_,i)=>i%3===0||i===c.length-1)),F=o.folds||[],b=o.base??5.5,v=o.vol??7.5;
    const box=S.map(c=>[Math.min(...c.map(p=>p[0]))-9,Math.max(...c.map(p=>p[0]))+9,Math.min(...c.map(p=>p[1]))-9,Math.max(...c.map(p=>p[1]))+9]);
    return(x,y)=>{const d=Math.max(0,sd(P,x,y)),n=1-Math.exp(-d/34),X=x*k,Y=y*k;let z=b+v*n+(o.slub??2.6)*f(X*.42+3,Y*.42)*n+.6*f2(X*1.3,Y*1.1),q=0;
      for(const[[x0,y0],[x1,y1],w,a,bow]of F){const dx=x1-x0,dy=y1-y0,l=Math.hypot(dx,dy),t=((x-x0)*dx+(y-y0)*dy)/l/l;if(t<-.3||t>1.3)continue;const u=(-(x-x0)*dy+(y-y0)*dx)/l-bow*Math.sin(Math.PI*Math.min(1,Math.max(0,t))),W=w*1.25*(.65+.7*Math.max(0,t));q+=a*(o.deep??.92)*Math.exp(-((u/(u>0?W*.85:W*1.3))**2))*sm(-.15,.25,t)*(1-sm(.5,1.2,t))}
      z+=q*sm(0,22,d+6)*(o.fade?o.fade(x,y):1);
      S.forEach((c,i)=>{const B=box[i];if(x<B[0]||x>B[1]||y<B[2]||y>B[3])return;const e=near(c,x,y)[0];z+=-1.5*Math.exp(-((e/1.6)**2))+.5*Math.exp(-(((e-4.5)/2.6)**2))});
      return z+(o.add?o.add(x,y,d):0)}}
  // cut the outline out of a fine net, clipping the last triangles to the line itself
  piece(P,H,mat,uv,o={}){const c=o.cell??1.6,xs=P.map(p=>p[0]),ys=P.map(p=>p[1]),x0=Math.min(...xs)-c,y0=Math.min(...ys)-c,nx=Math.ceil((Math.max(...xs)-x0)/c)+1,ny=Math.ceil((Math.max(...ys)-y0)/c)+1,N=(nx+1)*(ny+1),D=new Float32Array(N),id=new Int32Array(N).fill(-1),p=[],t=[],ix=[],e=o.edge??4.5,z0=o.z0??.8;
    for(let j=0;j<=ny;j++)for(let i=0;i<=nx;i++)D[j*(nx+1)+i]=sd(P,x0+i*c,y0+j*c);
    const add=(x,y,d)=>{const r=Math.min(1,Math.max(0,d/e)),z=lerp(z0,H(x,y),Math.sqrt(1-(1-r)**2)),w=this.at(x,y,z),q=uv(x,y);p.push(w.x,w.y,w.z);t.push(q[0],q[1]);return p.length/3-1};
    const vert=a=>id[a]>=0?id[a]:(id[a]=add(x0+a%(nx+1)*c,y0+(a/(nx+1)|0)*c,D[a])),cut={},edge=(a,b)=>{const k=a<b?a*N+b:b*N+a;if(k in cut)return cut[k];const s=D[a]/(D[a]-D[b]),X=x0+lerp(a%(nx+1),b%(nx+1),s)*c,Y=y0+lerp(a/(nx+1)|0,b/(nx+1)|0,s)*c,q=near(P,X,Y,1)[1];return cut[k]=add(q[0],q[1],0)};
    const tri=(a,b,d)=>{const v=[a,b,d],o_=[];for(let i=0;i<3;i++){const m=v[i],n=v[(i+1)%3];if(D[m]>0)o_.push(vert(m));if(D[m]>0!==D[n]>0)o_.push(edge(m,n))}for(let i=1;i+1<o_.length;i++)ix.push(o_[0],o_[i+1],o_[i])};
    for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){const a=j*(nx+1)+i;tri(a,a+1,a+nx+1);tri(a+1,a+nx+2,a+nx+1)}
    this.g.add(mesh(geo(p,t,ix),mat))}
  knit(ang=0,p=1){const c=Math.cos(ang)/p,s=Math.sin(ang)/p,w=field(this.seed+9),k=this.k;return(x,y)=>{const X=x*k+.05*w(x*k*.7,y*k*.5),Y=-y*k;return[(X*c+Y*s)/1.5,(-X*s+Y*c)/1.5]}}
  // a folded strip along an edge; side says which way is into the cloth
  trim(C,w,H,mat,o={}){const s=o.side??1,n=Math.max(60,Math.round(smooth(C,2).len/2.2)),{P,N,len}=smooth(C,n),m=14,p=[],t=[],ix=[],z0=o.z0??.8,up=o.up??1.6;
    const S=(j,k)=>{j=Math.min(n,Math.max(0,j));const i=Math.min(n-1,j|0),f=j-i,q=[0,1].map(c=>lerp(P[i][c],P[i+1][c],f)),r=[0,1].map(c=>lerp(N[i][c],N[i+1][c],f)),d=(1-k)*w*s,X_=q[0]+r[0]*d,x=o.half?o.half*Math.max(0,X_*o.half):X_,y=Math.max(q[1]+r[1]*d,o.cut?o.cut(x):-1e9),ro=Math.sqrt(Math.max(0,1-Math.max(0,(k-.62)/.38)**2)),lip=Math.sqrt(Math.min(1,Math.max(0,k/.26+.01)));return[x,y,lerp(z0,H(x,y)+up*lip,ro)]};
    for(let j=0;j<=n;j++)for(let i=0;i<=m;i++){const q=S(j,i/m),a=this.at(...q);p.push(a.x,a.y,a.z);t.push(j/n*len*this.k/1.5,i/m*w*this.k/1.5)}
    for(let j=0;j<n;j++)for(let i=0;i<m;i++){const a=j*(m+1)+i,b=a+m+1;ix.push(a,b,a+1,a+1,b,b+1)}
    this.g.add(mesh(geo(p,t,ix),mat));for(const k of o.rows||[.12,.36])this.rows(t=>S(t*n,k),len,.35)}
  rows(f,len,up=.35){const n=Math.round(len*this.k/.105);for(let i=0;i<n;i++){const a=f((i+.12)/n),b=f((i+.8)/n);this.st.push([this.at(a[0],a[1],a[2]+up),this.at(b[0],b[1],b[2]+up),.0078])}}
  // stitches beside a seam, at these distances from it
  sew(C,H,off,ok=()=>true){const n=240,{P,N,len}=smooth(C,n);for(const d of off){const L=[];const f=t=>{const j=Math.min(n-1,t*n|0),q=t*n-j,x=lerp(P[j][0],P[j+1][0],q)+N[j][0]*d,y=lerp(P[j][1],P[j+1][1],q)+N[j][1]*d;return[x,y,H(x,y)]};const m=Math.round(len*this.k/.105);for(let i=0;i<m;i++){const a=f((i+.12)/m),b=f((i+.8)/m);if(ok(...a)&&ok(...b))this.st.push([this.at(a[0],a[1],a[2]+.35),this.at(b[0],b[1],b[2]+.35),.0078])}}}
  // a single bad number hangs the tracer and takes the graphics context with it, so stop here instead
  done(color){this.g.add(threads(this.st,color));this.g.traverse(o=>{if(o.isMesh&&o.geometry.attributes.position.array.some(v=>!Number.isFinite(v)))throw Error('bad position in a piece')});return this.g}}
// woven elastic: rows of weft, lines and letters floated over it. Sizes in pattern units, the art read from the top left
async function elastic(w,h,k,o){const px=2600,s=px/w,H=Math.round(h*s),word=(await tex('word',2400)).image,A=document.createElement('canvas');A.width=px;A.height=H;const a=A.getContext('2d',{willReadFrequently:true});
  for(const[cx,base,wd]of o.words||[])a.drawImage(word,(cx-wd/2)*s,(base-.074*wd)*s,wd*s,.098*wd*s);
  const src=a.getImageData(0,0,px,H).data;let m=new Float32Array(px*H);for(let i=0;i<m.length;i++)m[i]=src[i*4+3]/255;const soft=m.slice();
  for(let r=0;r<3;r++){const b=soft.slice();for(let y=1;y<H-1;y++)for(let x=1;x<px-1;x++){const i=y*px+x;soft[i]=(b[i]*2+b[i-1]+b[i+1]+b[i-px]+b[i+px])/6}}
  const rgb=c=>{const q=new T.Color(c);return[q.r,q.g,q.b].map(v=>255*(v<=.0031308?v*12.92:1.055*v**(1/2.4)-.055))},G=rgb(o.ground),I=rgb(o.ink),Ln=(o.lines||[]).map(([y,t,c])=>[y,t,rgb(c)]),row=o.row??.042/k,up=o.up??200;
  const wave=(x,y)=>{const r=y/s/row;return[Math.cos(r*6.283),Math.cos(x/s/(row*1.15)*6.283+(Math.floor(r)%2)*3.1416)]};
  const map=canvasTex(px,H,c=>{const d=c.createImageData(px,H);for(let y=0;y<H;y++){const l=Ln.find(([q,t])=>Math.abs(y/s-q)<t/2);for(let x=0;x<px;x++){const i=y*px+x,[p,q]=wave(x,y),v=1-(o.shade??.05)*(.5+.5*p)*(1-m[i]*.6)-.02*(.5+.5*q);for(let e=0;e<3;e++)d.data[i*4+e]=v*lerp((l?l[2]:G)[e],I[e],m[i]);d.data[i*4+3]=255}}c.putImageData(d,0,0)},1);
  const nor=canvasTex(px,H,c=>{const d=c.createImageData(px,H),B=(x,y)=>soft[Math.min(H-1,Math.max(0,y))*px+Math.min(px-1,Math.max(0,x))];for(let y=0;y<H;y++)for(let x=0;x<px;x++){const i=y*px+x,[p,q]=wave(x,y),n=1-soft[i]*.6;d.data[i*4]=128+(B(x-1,y)-B(x+1,y))*up+n*18*q;d.data[i*4+1]=128+(B(x,y+1)-B(x,y-1))*up+n*44*p;d.data[i*4+2]=215;d.data[i*4+3]=255}c.putImageData(d,0,0)});
  for(const t of[map,nor])t.wrapS=t.wrapT=T.ClampToEdgeWrapping;
  return new T.MeshPhysicalMaterial({map,normalMap:nor,normalScale:new T.Vector2(.75,.75),roughness:.88,sheen:.3,sheenRoughness:.55,sheenColor:new T.Color(o.dark?'#8c8c8e':'#ffffff'),side:T.DoubleSide})}
function marl(){const n=1024;let s=77;const r=()=>(s=(s*16807)%2147483647)/2147483647;return canvasTex(n,n,c=>{c.fillStyle='#d9dce0';c.fillRect(0,0,n,n);for(let i=0;i<26000;i++){const x=r()*n,y=r()*n,l=14+r()*34,a=1.5708+(r()-.5)*.5,v=r();c.strokeStyle=v<.42?`rgba(138,144,154,${.25+r()*.3})`:`rgba(240,242,245,${.3+r()*.35})`;c.lineWidth=1.4+r()*2.2;for(const dx of[0,-n])for(const dy of[0,-n]){if(dx&&x<n-30||dy&&y<n-30)continue;c.beginPath();c.moveTo(x+dx,y+dy);c.lineTo(x+dx+l*Math.cos(a),y+dy+l*Math.sin(a));c.stroke()}}},1)}

async function bralette(dark){const G=new Garment(608,316,9),mat=fabric(dark?BLACK:WHITE,{dark}),tr=fabric(dark?'#29292a':'#ecebe8',{dark,n:.24,plain:1}),k=G.k,arc=x=>-8*(1-(x/296)**2),L=[];for(let i=0;i<=60;i++)L.push(lerp(296,-296,i/60));
  const neck=spline([[208,50],[203,100],[192,150],[170,212],[138,268],[100,318],[58,361],[20,396],[0,412]]),arm=spline([[260,50],[259,120],[260,190],[264,250],[273,310],[288,368],[303,410]]),side=spline([[303,410],[302,440],[298,480],[295,520]]);
  const bk=spline([[208,50],[198,110],[182,170],[160,226],[136,272],[110,310]]),bp=[...bk,[245,330],[257,200],[258,50]];
  for(const q of[bp,mir(bp)]){const H=G.height(q,{base:2,vol:1,slub:.8});G.piece(q,H,mat,G.knit())}
  for(const q of[1,-1])G.trim(q>0?bk:mir(bk).reverse(),12,()=>2.4,tr,{side:q,up:1});
  const hf=[...[...neck].reverse(),...arm.slice(1),...side.slice(1)],P=[...hf,...L.map(x=>[x,524+arc(x)]),...mir(hf).slice(0,-1)],cup=spline([[254,300],[236,307],[205,332],[172,374],[146,428],[130,512]]),cups=[cup,mir(cup),[[0,412],[0,440],[0,470],[0,512]]];
  const H=G.height(P,{seams:cups,add:(x,y)=>8*Math.exp(-(((Math.abs(x)-180)/90)**2)-(((y-415)/85)**2))+.8*Math.sin(x*.16+3*G.f(x*.02,7))*Math.exp(-Math.max(0,arc(x)+508-y)/24),folds:[[[-235,300],[-190,490],12,3.4,6],[[236,300],[186,492],12,3.6,-6],[[-280,400],[-236,500],10,3,3],[[282,400],[240,500],10,3.2,-3],[[-30,430],[-60,500],11,2.4,3],[[32,430],[66,500],11,2.6,-3],[[-232,70],[-226,260],9,1.6,3],[[232,70],[226,260],9,1.6,-3]]});
  G.piece(P,H,mat,G.knit());for(const c of cups.slice(0,2))G.sew(c,H,[-4.5,4.5]);G.sew(cups[2],H,[-4.5,4.5]);
  for(const q of[1,-1]){const vn=[...neck,[-16,427]];G.trim(q>0?vn:vn.map(([x,y])=>[-x,y]),15,H,tr,{side:q,half:q});G.trim(q>0?arm:mir(arm).reverse(),13,H,tr,{side:-q})}
  if(dark){G.g.add(threads(G.st,'#3c3c3e'));G.st=[]}   // the band stays white, and so do its stitches
  const el=await elastic(594,74,k,{ground:'#efeeec',ink:'#fbfaf8',words:[[297,45,330]],lines:[[57,3.4,'#1a4fae'],[64,3.4,'#dc2a20']]}),B=[...L.map(x=>[x,508+arc(x)]),...[...L].reverse().map(x=>[x*.997,581+arc(x)])],H0=G.height(P,{...G.o,seams:[]}),hb=(x,y)=>H0(x,Math.min(y,512))*.75+3.4+1*G.f(x*.02,y*.01+4);
  G.piece(B,hb,el,(x,y)=>[(x+297)/594,1-(y-arc(x)-507.5)/74],{edge:3});for(const d of[5,9.5])G.rows(t=>{const x=lerp(-290,290,t),y=508+arc(x)+d;return[x,y,hb(x,y)]},580);return G.done('#e6e4df')}

async function bra(gray){const G=new Garment(596,684,gray?3:6),k=G.k,C=gray?'#ffffff':BLACK,dark=!gray,body=gray?fabric(C,{map:marl(),n:.35}):fabric(C,{dark,n:.6}),tr=gray?fabric('#f4f4f4',{map:body.map,n:.2}):fabric('#29292a',{dark,n:.28,plain:1});
  const neck=spline([[148,389],[142,480],[139,545],[133,583],[124,607],[109,630],[95,648],[81,665],[64,684],[44,702],[24,714],[0,719]]),arm=spline([[178,387],[177,440],[177,500],[178,560],[183,594],[191,621],[203,648],[221,675],[240,694],[250,702]]),side=spline([[250,702],[246,712],[239,730],[234,750],[228,775],[224,800],[222,828]]);
  const bk=spline([[148,389],[141,455],[133,531],[126,580],[114,622],[98,648]]),bp=[...bk,[172,650],[175,500],[176,388]];
  for(const q of[bp,mir(bp)])G.piece(q,G.height(q,{base:2,vol:1,slub:.6}),body,G.knit());for(const q of[1,-1])G.trim(q>0?bk:mir(bk).reverse(),13,()=>2.2,tr,{side:q,up:1});
  const hf=[...[...neck].reverse(),...arm,...side.slice(1)],P=[...hf,...mir(hf).slice(0,-1)],mid=[[0,719],[0,750],[0,790],[0,828]];
  const F=[[[-150,640],[-95,830],10,3.6,6],[[-178,690],[-150,830],9,2.8,-4],[[-105,665],[-40,815],12,2.6,8],[[150,640],[66,830],11,4,-7],[[180,690],[122,835],10,3.4,4],[[108,665],[30,815],11,2.8,-6],[[205,715],[180,835],8,2.2,2],[[-213,712],[-195,830],8,2,0],[[-162,420],[-158,640],7,1.4,3],[[163,430],[155,640],7,1.4,-3]];
  const H=G.height(P,{seams:[mid],folds:F,vol:6.5,add:(x,y)=>.9*Math.sin(x*.19+3*G.f(x*.02,7))*Math.exp(-Math.max(0,818-y)/26)}),H0=G.height(P,{...G.o,seams:[]}),kL=G.knit(.62,.62),kR=G.knit(-.62,.62),kU=G.knit(0,.62);
  G.piece(P,H,body,gray?G.knit(0,.75):(x,y)=>(y<640?kU:x<0?kL:kR)(x,y));G.sew(mid,H,[-3.6,3.6]);
  for(const q of[1,-1]){if(q>0)G.trim(half(neck),14,H,tr,{side:1});G.trim(q>0?arm:mir(arm).reverse(),14,H,tr,{side:-q})}
  const bow=x=>5*(1-(x/222)**2),L=[];for(let i=0;i<=50;i++)L.push(lerp(222.5,-222.5,i/50));const yy=(x,y)=>y-bow(x)*lerp(.5,1,(y-818)/163);
  const el=await elastic(446,164,k,{dark,ground:gray?'#efeff0':BLACK,ink:gray?'#1b1b1e':'#f0f0ef',words:[[223,93,292]],lines:[gray?[8,3.4,'#17171a']:[6,5.4,'#f1f1f0']],up:110,shade:dark?.16:.05});
  const B=[...L.map(x=>[x,818+bow(x)*.5]),...[...L].reverse().map(x=>[x*.997,981+bow(x)])],HB=G.height(B,{base:8,vol:1.5,slub:3,folds:[[[-70,975],[-95,825],26,2.2,5],[[80,985],[60,825],30,2.6,-6],[[165,980],[172,840],18,2,3],[[-168,985],[-160,840],18,1.8,3]]}),hb=(x,y)=>lerp(H0(x,Math.min(y,826))+1.6,HB(x,y),sm(818,870,y));
  G.piece(B,hb,el,(x,y)=>[(x+223)/446,1-(yy(x,y)-817.5)/164],{edge:3});for(const d of[12,156])G.rows(t=>{const x=lerp(-217,217,t),y=818+d+bow(x)*lerp(.5,1,d/163);return[x,y,hb(x,y)]},434);return G.done(gray?'#e3e4e6':'#3c3c3e')}

async function scoop(){const G=new Garment(505,662,5),k=G.k,body=fabric(BLACK,{dark:1,n:.3}),tr=fabric('#2a2a2b',{dark:1,n:.16,plain:1}),arc=x=>-9*(1-(x/228)**2);
  const neck=spline([[126,441],[123,490],[120,540],[113,583],[103,615],[88,640],[68,660],[40,674],[0,680]]),arm=spline([[190,441],[187,500],[182,570],[180,612],[184,632],[192,650],[205,668],[223,684],[240,696],[252,703]]),side=spline([[252,703],[249,716],[244,755],[238,792],[234,818]]),bk=spline([[126,441],[120,500],[114,540],[104,580],[92,604],[74,624],[52,638],[28,645],[0,647]]);
  const bp=[...half(bk),[-188,441],[-178,560],[-170,700],[170,700],[178,560],[188,441]];G.piece(bp,G.height(bp,{base:1.8,vol:.8,slub:.6}),body,G.knit(0,.5));G.trim(half(bk),20,()=>2.2,tr,{side:1,up:1,rows:[.06]});
  const L=[];for(let i=0;i<=50;i++)L.push(lerp(234,-234,i/50));const hf=[...[...neck].reverse(),...arm.slice(1),...side.slice(1)],P=[...hf,...L.map(x=>[x,822+arc(x)]),...mir(hf).slice(0,-1)];
  const H=G.height(P,{vol:7,deep:1.2,folds:[[[-160,560],[-120,810],13,3.8,8],[[160,560],[112,810],13,4.2,-8],[[-208,695],[-165,810],10,3,3],[[210,695],[170,812],10,3.4,-3],[[-70,700],[-30,805],17,2.2,4],[[86,700],[40,808],16,2.4,-4],[[-158,450],[-152,600],11,1.6,3],[[158,450],[150,600],11,1.6,-3]],add:(x,y)=>.8*Math.sin(x*.18+3*G.f(x*.02,7))*Math.exp(-Math.max(0,812-y)/24)});
  G.piece(P,H,body,G.knit(0,.5));G.trim(half(neck),22,H,tr,{side:1,rows:[.06,.2]});for(const q of[1,-1])G.trim(q>0?arm:mir(arm).reverse(),20,H,tr,{side:-q,rows:[.07,.22]});
  const sx=y=>lerp(236,225.5,(y-812)/72),el=await elastic(474,73,k,{dark:1,ground:BLACK,ink:'#ecebea',words:[[237,54.5,414]],up:120,shade:.16}),B=[...L.map(x=>[x/234*sx(812),812+arc(x)]),...[...L].reverse().map(x=>[x/234*sx(884),884+arc(x)])],hb=(x,y)=>H(x,Math.min(y,816))*.8+2.6+1*G.f(x*.02,y*.01+4);
  G.piece(B,hb,el,(x,y)=>[(x+237)/474,1-(y-arc(x)-811.5)/73],{edge:3});for(const d of[4,8])G.rows(t=>{const x=lerp(-230,230,t),y=812+arc(x)+d;return[x,y,hb(x,y)]},460);return G.done('#3c3c3e')}

async function bike(){const G=new Garment(500,667,8),k=G.k,body=fabric(BLACK,{dark:1,n:.3}),dip=x=>5*(1-(x/190)**2),L=[];for(let i=0;i<=50;i++)L.push(lerp(184,-184,i/50));
  const side=spline([[184,500],[191,520],[197,545],[206,580],[213,618],[219,665],[223,710],[225,760],[226,810],[226,856]]),ins=spline([[19,870],[16,840],[11,805],[7,782],[3,764],[0,757]]),hf=[...side,...ins],P=[...L.map(x=>[-x,500+dip(x)]),...hf.slice(1),...mir(hf).slice(1,-1)];
  const sideS=spline([[142,523],[152,600],[161,690],[168,780],[173,861]]),S=[sideS,mir(sideS),[[0,526],[0,600],[0,680],[0,757]]],hem=y=>x=>lerp(870,856,(Math.abs(x)-19)/207)-y;
  const H=G.height(P,{seams:S,vol:7.5,folds:[[[6,752],[110,700],11,3.6,6],[[-6,752],[-108,696],11,3.4,-6],[[8,764],[120,770],12,3,6],[[-8,764],[-118,772],12,3,-6],[[0,745],[52,610],11,2.4,4],[[0,745],[-56,604],11,2.4,-4],[[205,600],[110,660],15,3,4],[[-207,610],[-116,660],15,3,-4],[[190,850],[150,740],17,2.8,5],[[-186,850],[-150,736],17,2.8,-5]],add:(x,y)=>1.1*sm(19,16,hem(0)(x)-y)+.8*Math.sin(x*.19+3*G.f(x*.02,7))*Math.exp(-Math.max(0,y-524)/22)});
  const bk=[...L.map(x=>[-x,461-.6*dip(x)]),[184,500],[-184,500]],in_=await elastic(368,40,k,{dark:1,ground:'#242425',ink:'#000',shade:.16});G.piece(bk,()=>3,in_,(x,y)=>[(x+184)/368,1-(y-458)/42],{edge:3});
  G.piece(P,H,body,G.knit(0,.5));for(const c of S)G.sew(c,H,[-4,4]);
  for(const q of[1,-1])for(const d of[15,18.5])G.rows(t=>{const x=q*lerp(23,221,t),y=hem(d)(x);return[x,y,H(x,y)]},198);
  const sx=y=>lerp(184,193,sm(463,524,y)),el=await elastic(388,60,k,{dark:1,ground:BLACK,ink:'#ecebea',words:[[194,42.5,338]],up:120,shade:.16}),B=[...L.map(x=>[-x,463+dip(x)]),...L.map(x=>[x/184*sx(522),522+dip(x)])],H0=G.height(P,{...G.o,seams:[]}),hb=(x,y)=>H0(x,Math.max(y,519))*.8+2.8+1*G.f(x*.02,y*.01+4);
  G.piece(B,hb,el,(x,y)=>[(x+194)/388,1-(y-dip(x)-462.5)/60],{edge:3});for(const d of[51,55])G.rows(t=>{const x=lerp(-187,187,t),y=463+dip(x)+d;return[x,y,hb(x,y)]},374);return G.done('#3c3c3e')}

async function tank(){const G=new Garment(630,678,12),k=G.k,body=fabric(BLACK,{dark:1,n:.26}),tr=fabric('#2a2a2b',{dark:1,n:.4,plain:1});
  const neck=spline([[80,364],[88,385],[90,412],[84,438],[70,460],[48,475],[24,483],[0,485]]),arm=spline([[188,405],[185,430],[181,462],[178,500],[176,535],[179,562],[187,588],[198,604],[212,619]]),side=spline([[212,619],[210,650],[205,700],[200,750],[195,810],[189,870],[184,920],[179,992]]),bk=spline([[80,364],[66,383],[40,396],[0,401]]);
  const bp=[...half(bk),[-186,405],[-170,520],[170,520],[186,405]];G.piece(bp,G.height(bp,{base:1.8,vol:.6,slub:.5}),body,G.knit(0,.42));G.trim(half(bk),13,()=>2.2,tr,{side:1,up:1,rows:[.08]});
  const lab=await elastic(94,13.5,k,{ground:'#efeeeb',ink:'#141416',words:[[47,8.8,86]],row:.6,up:0,shade:.03});G.piece([[-47,405],[47,405],[47,418.5],[-47,418.5]],()=>4,lab,(x,y)=>[(x+47)/94,1-(y-405)/13.5],{cell:.8,edge:1,z0:2.4});
  const hf=[...[...neck].reverse(),[104,371],[150,388],...arm,...side.slice(1)],P=[...hf,...mir(hf).slice(0,-1)],H=G.height(P,{vol:7.5,deep:1.5,folds:[[[-185,610],[-60,700],17,4,9],[[187,612],[66,716],17,4.4,-9],[[-190,640],[-110,830],16,3.4,8],[[190,640],[120,850],16,3.6,-8],[[-150,410],[-128,590],15,2.8,-6],[[150,412],[126,596],15,3,6],[[-60,985],[-92,780],23,2.6,6],[[88,985],[60,770],25,2.8,-6],[[10,988],[4,820],27,1.8,5],[[-100,480],[-40,570],17,1.7,4],[[102,484],[44,576],17,1.7,-4]],add:(x,y)=>.9*sm(19,16,992-y)});
  const word=(await tex('word',2048)).image,ny=(await tex('word-newyork',1024)).image;
  G.piece(P,H,body,G.knit(0,.42));
  // the print: solid letters, a skin of ink a hair above the knit
  const q=8,w=120*q,h=30*q,cv=document.createElement('canvas');cv.width=w;cv.height=h;const c=cv.getContext('2d',{willReadFrequently:true});c.drawImage(word,8*q,(12-7.7)*q,104*q,10.2*q);c.translate(60*q,20.6*q);c.rotate(Math.PI);c.drawImage(ny,-19*q,-3.8*q,38*q,7.6*q);
  const a=c.getImageData(0,0,w,h).data,ip=[],it=[],ii=[],ids={},pt=(x,y)=>{const n=y*(w+1)+x;if(n in ids)return ids[n];const X=x/q-60,Y=y/q+628,v=G.at(X,Y,H(X,Y)+.4);ip.push(v.x,v.y,v.z);it.push(0,0);return ids[n]=ip.length/3-1};
  for(let y=0;y<h;y++)for(let x=0;x<w;x++)if(a[(y*w+x)*4+3]>127){const A=pt(x,y),B=pt(x+1,y),C=pt(x,y+1),D=pt(x+1,y+1);ii.push(A,C,B,B,C,D)}
  G.g.add(mesh(geo(ip,it,ii),new T.MeshStandardMaterial({color:'#eeeeec',roughness:.8,side:T.DoubleSide})));
  G.trim(half(neck),23,H,tr,{cut:x=>364+(Math.abs(x)-80)*.3,side:1,up:2,rows:[-.09]});for(const q of[1,-1])G.sew(q>0?arm:mir(arm).reverse(),H,[-7*q,-10*q]);for(const d of[14.5,18])G.rows(t=>{const x=lerp(-176,176,t);return[x,992-d,H(x,992-d)]},352);return G.done('#3c3c3e')}

const shot=make=>async s=>{s.add(mesh(new T.PlaneGeometry(200,200),new T.MeshStandardMaterial({color:'#f4f4f4',roughness:.85})));s.children[0].position.z=-.02;s.add(await make());
  return{env:K.env([[-64,30,22,18,13],[76,36,34,26,1.5],[0,80,60,12,1.2]],.5,.3),cam:[0,-.01,46],up:[0,1,0],at:[0,0,0],fov:2*Math.atan(7.3/46)*57.2958,size:[2000,2000],exp:1.1}};
const pair=(c,o)=>async()=>{const g=new T.Group();g.add(put(await brief(c,{worn:1,...o}),0,4.4,0));return g};
export const garments={'wear-bralette-white':shot(()=>bralette()),'wear-bralette-black':shot(()=>bralette(1)),'wear-brief-white':shot(pair(WHITE)),'wear-brief-black':shot(pair(BLACK,{dark:1})),'wear-bra-grey':shot(()=>bra(1)),'wear-bike-black':shot(bike),'wear-tank-black':shot(tank),'wear-bra-black':shot(()=>bra(0)),'wear-scoop-black':shot(scoop)};
