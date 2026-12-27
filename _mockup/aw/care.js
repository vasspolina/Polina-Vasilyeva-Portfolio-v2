// The care label (WL001) sewn into a side seam, seen from the inside: ribs run across, the overlocked seam holds the label. One unit is one inch.
import * as T from 'three';
import * as K from './kit.js';
const {V}=K;
export const care=knit=>({async care(s){
  s.add(K.put(K.mesh(new T.PlaneGeometry(60,60),new T.MeshStandardMaterial({color:'#f4f4f4',roughness:.85})),0,0,-.9));
  const {m,px}=knit(),n=1024,P=.078,W=2.9,w=1.34,h=w*1273/472,top=2.02;
  const wale=y=>{const e=Math.abs(y/P-Math.floor(y/P)-.5)*2;return .02*Math.sqrt(Math.max(0,1-e**2.6))};
  const calm=(x,y)=>1-.9*Math.exp(-((x/1.15)**4))*Math.exp(-(((y-.4)/2.1)**4));
  const z=(x,y)=>calm(x,y)*(.11*Math.sin(x*.9+y*.6+.4)*Math.sin(y*.7+1)+.045*Math.sin(x*1.8-y*1.1)+.01*Math.sin(x*4.3+y*2.1))-.035*Math.exp(-(((y-2.2)/.3)**2));
  const cloth=(y0,y1,dz)=>K.mesh(K.sheet(260,Math.round((y0-y1)/P)*9,(u,v)=>{const x=(u-.5)*2*W,y=y0+(y1-y0)*v,Y=y+.014*Math.sin(x*1.9+y*.5);return[x,y,z(x,y)+wale(Y)-.02+dz,Y/P/8,x/.8]}),m);
  s.add(cloth(3.7,-3.7,0));
  // the seam allowance: both layers turned down together, soft and full, its edge gathered a little by the thread
  const y0=2.36,y1=1.98,gat=x=>.012*Math.sin(x*38)+.006*Math.sin(x*91+1),sz=(x,v)=>z(x,y0+(y1-y0)*v)+.035+.075*Math.pow(Math.max(0,1-Math.abs(2*v-1)**3),.5)-.022*Math.exp(-(((v-.2)/.07)**2));
  s.add(K.mesh(K.sheet(1100,40,(u,v)=>{const x=(u-.5)*2*W,y=y0+(y1-y0)*v+gat(x)*v;return[x,y,sz(x,v)+wale(y*1.02+.01)*.5*Math.min(1,v*6,(1-v)*6),y/P/8,x/.8]}),m));
  const thr=new T.MeshStandardMaterial({color:'#fdfcfa',roughness:.72}),line=(p,r)=>s.add(K.mesh(new T.TubeGeometry(new T.CatmullRomCurve3(p),p.length*3,r,7),thr));
  const at=(x,v,d=.012)=>V(x,y0+(y1-y0)*v+gat(x)*v,sz(x,v)+d);
  for(let x=-W;x<W;x+=.066){const j=.006*Math.sin(x*57);   // looper threads cross the edge, the needle thread runs behind them
    line([at(x,.24),at(x+.012+j,.5),at(x+.03,.8),at(x+.036,.97,.004),V(x+.04,y1-.018+gat(x),sz(x,1)-.02)],.0085);
    line([at(x+.03,.98,.01),at(x+.066,1.03,.006),at(x+.09,.96,.012)],.0085)}
  for(let x=-W;x<W;x+=.118)line([at(x,.2,.002),at(x+.02,.2,.014),at(x+.075,.2,.014),at(x+.095,.2,.002)],.0095);
  // the label: printed satin, heat-cut edges, held along the top and lifting toward the foot
  const wv=px((x,y)=>{const a=x/n*64*6.283,b=y/n*64*6.283;return[128+22*Math.sin(a+b*.5),128+30*Math.sin(b+Math.floor(x/n*64)*2.51),232]});wv.repeat.set(w*1.4,h*1.4);
  const lz=(u,v)=>{const f=1-v,c=(u-.5)*2;return .035+.24*f**2.1-.07*f*c*c+.03*Math.sin(f*5.2+.4)*f+.012*Math.sin(u*7+f*4)*f+.05*Math.exp(-(((f-.02)/.03)**2))*0};
  const mat=o=>new T.MeshPhysicalMaterial({normalMap:wv,normalScale:new T.Vector2(.35,.35),roughness:.46,sheen:.5,sheenRoughness:.4,sheenColor:new T.Color('#ffffff'),side:T.DoubleSide,...o});
  const map=await K.tex('care',1500);map.anisotropy=16;
  const lab=(dz,o)=>K.mesh(K.sheet(90,220,(u,v)=>{const x=(u-.5)*w+.02*(1-v)**2,y=top-(1-v)*h*(1-.012*(1-v));return[x,y,z(x,Math.max(y,-1.2))+lz(u,v)+dz,u,v]}),mat(o));
  s.add(lab(0,{map}));s.add(lab(-.007,{color:'#f4f3f0'}));
  return{env:K.env([[-64,38,22,18,11],[74,34,34,28,1.4],[0,82,60,12,1]],.46,.25),cam:[1.1,-2.1,14.2],at:[.03,.3,0],fov:17.4,size:[1680,2100],exp:1.36}}});
