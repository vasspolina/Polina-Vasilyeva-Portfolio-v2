"""Isaac Howell's printed sheets, cleaned from the scans: straight trims, even paper, sharper ink.
Usage: howell_scans.py OUTDIR (writes full-size PNGs; the web sizes are cut from those)."""
import sys,cv2,numpy as np
S=sys.argv[1]
def rd(n): return cv2.imread(f"assets/isaac-howell/{n}.webp").astype(np.float32)/255
def basis(x,y,d=6): return np.stack([x**i*y**j for i in range(d+1) for j in range(d+1-i)],-1)
def even(L,t):
    """Smooth paper brightness, fitted to the clean paper only, so the print showing through stays."""
    h,w=L.shape; P=[]
    for y in range(0,h-t//2,t):
        for x in range(0,w-t//2,t):
            c=L[y:y+t,x:x+t]; P.append(((x+c.shape[1]/2)/w*2-1,(y+c.shape[0]/2)/h*2-1,np.percentile(c,80)))
    P=np.array(P); P=P[P[:,2]>.70]; B=basis(P[:,0],P[:,1]); k=np.ones(len(P))
    for _ in range(40):
        co=np.linalg.lstsq(B*k[:,None],P[:,2]*k,rcond=None)[0]; r=P[:,2]-B@co
        k=np.where(r>0,1,.25)*1/np.sqrt(1+(r/.03)**2)
    gx,gy=np.meshgrid(np.linspace(-1,1,120),np.linspace(-1,1,84))
    s=(basis(gx.ravel(),gy.ravel())@co).reshape(gx.shape).astype(np.float32)
    print("paper before",s.min().round(3),s.max().round(3)); return L/cv2.resize(s,(w,h),interpolation=cv2.INTER_CUBIC)
def go(im,crop,up,passes,paper,ink):
    t,b,l,r=crop; im=im[t:-b,l:-r]
    lab=cv2.cvtColor(im,cv2.COLOR_BGR2LAB); L=even(lab[...,0]/100,40 if im.shape[1]>2000 else 18)
    d=np.percentile(L,1.0); L=np.clip((L-d)/(1-d),0,None); L=ink+L*(paper-ink)
    if up>1: L=cv2.resize(L,None,fx=up,fy=up,interpolation=cv2.INTER_LANCZOS4)
    src=L.copy()
    for s,a in passes: L=L+a*(L-cv2.GaussianBlur(L,(0,0),s))
    k=np.ones((3,3),np.uint8); L=np.clip(L,cv2.erode(src,k)-.06,cv2.dilate(src,k)+.012)
    # quiet the paper grain that sharpening lifts; ink and lines untouched
    q=cv2.GaussianBlur(src,(0,0),1.2); m=np.clip((cv2.erode(q,np.ones((7,7),np.uint8))-.80)/.07,0,1); L=L*(1-m)+q*m
    L=np.clip(L,0,.985)
    o=np.zeros(L.shape+(3,),np.float32); o[...,0]=L*100; o[...,1]=.2; o[...,2]=1.0  # one near-neutral tone: no yellow, pink or green patches
    return np.clip(cv2.cvtColor(o,cv2.COLOR_LAB2BGR),0,1)
A=go(rd("drop02-3564"),(4,26,24,24),1,[(2.4,.3),(1.0,.8)],.95,.10)
B=go(rd("drop01-1481"),(8,8,7,7),2,[(2.4,.35),(1.3,.5)],.95,.12)
for n,i in(("A",A),("B",B)): cv2.imwrite(f"{S}/{n}.png",(i*255+.5).astype(np.uint8)); print(n,i.shape)

# Quite an Afternoon: both sides of one sheet folded in three. Paper colour from the folded copies in the
# still life photo; the scanned creases are set on exact thirds and drawn crisp.
PAPER,INK=np.array([246,230,217.])[::-1]/255,np.array([34,29,27.])[::-1]/255
def leaf(im,crop,folds):
    t,b,l,r=crop; im=im[t:b,l:r]; h,w=im.shape[:2]
    L=even(cv2.cvtColor(im,cv2.COLOR_BGR2LAB)[...,0]/100/.88,18)
    d=np.percentile(L,1.5); L=np.clip((L-d)/(.985-d),0,1.02)
    W,H=2928,1404; xs=np.interp(np.arange(W),[0,W/3,W*2/3,W-1],[0,folds[0]-l,folds[1]-l,w-1]).astype(np.float32)
    ys=(np.arange(H)*(h-1)/(H-1)).astype(np.float32)
    L=cv2.remap(L.astype(np.float32),np.tile(xs,(H,1)),np.tile(ys[:,None],(1,W)),cv2.INTER_LANCZOS4)
    src=L.copy()
    for s,a in[(2.4,.4),(1.2,.6)]: L=L+a*(L-cv2.GaussianBlur(L,(0,0),s))
    k=np.ones((3,3),np.uint8); L=np.clip(L,cv2.erode(src,k)-.08,cv2.dilate(src,k)+.01)
    q=cv2.GaussianBlur(src,(0,0),1.6); m=np.clip((cv2.erode(q,np.ones((7,7),np.uint8))-.80)/.08,0,1); L=L*(1-m)+q*m
    L=np.clip(L,0,1)[...,None]; o=INK+(PAPER-INK)*L
    x=np.arange(W,dtype=np.float32); f=np.ones(W,np.float32)
    for c,sg in((W/3,1),(W*2/3,-1)):   # a valley and a ridge: shade on one side, light on the other, a hairline between
        u=(x-c)*sg
        f*=1-.10*np.exp(-np.abs(u)/38)*(u<0)+.030*np.exp(-np.abs(u)/22)*(u>=0)
        f*=1-.30*np.exp(-(u/1.5)**2)
    return np.clip(o*f[None,:,None],0,1)
C=leaf(rd("drop08-1473"),(2,701,3,1470),(492,983))
D=leaf(rd("drop14-1459"),(2,695,3,1456),(485,971))
# The poster's back: the same print seen through the sheet, mirrored and soft.
p=rd("drop07-1500")[:,::-1]; g=p[1400,-100].copy(); E=g+(cv2.GaussianBlur(p,(0,0),1.3)-g)*.34
for n,i in(("C",C),("D",D),("E",E)): cv2.imwrite(f"{S}/{n}.png",(i*255+.5).astype(np.uint8)); print(n,i.shape)
